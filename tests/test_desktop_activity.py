import asyncio
from contextlib import contextmanager
import ctypes
from threading import Event, Thread
from types import SimpleNamespace
import sys
import time

import pytest

from capylab_activity import BANNER, HOTKEY_ID, PRISM, WM_HOTKEY, color_at, layout
from capylab_desktop import DesktopStopped, run_local


def test_prism_border_and_centered_banner():
    assert BANNER == "Local model is using your computer • Esc to cancel"
    assert (color_at(0), color_at(.49), color_at(1)) == PRISM
    for width, height, dpi in ((1920, 1080, 96), (3840, 2160, 192), (480, 640, 144)):
        edge, rect, radius, font = layout(width, height, dpi)
        assert edge < rect.left < rect.right < width - edge
        assert abs(rect.left - (width - rect.right)) <= 1
        assert edge < rect.top < rect.bottom < height
        assert 0 < radius < rect.bottom - rect.top
        assert font > 0


def test_escape_cancels_the_model_connection_not_only_its_output():
    started = Event()
    disconnected = Event()
    cleaned = Event()

    class FakeDesktop:
        activity_stopped = False
        next_image = None
        vision = False

        @contextmanager
        def activity(self, cancel):
            def press_escape():
                if started.wait(3):
                    self.activity_stopped = True
                    cancel()

            thread = Thread(target=press_escape, daemon=True)
            thread.start()
            try:
                yield
            finally:
                cleaned.set()
                thread.join(3)

        def check_running(self):
            if self.activity_stopped:
                raise DesktopStopped()

        def apply(self, *_):
            pytest.fail("No desktop action should run after cancellation")

    async def run():
        async def hold(reader, writer):
            try:
                header = await reader.readuntil(b"\r\n\r\n")
                length = next(int(line.split(b":", 1)[1]) for line in header.split(b"\r\n")
                              if line.lower().startswith(b"content-length:"))
                await reader.readexactly(length)
                started.set()
                if not await reader.read():
                    disconnected.set()
            finally:
                writer.close()
                await writer.wait_closed()

        async with await asyncio.start_server(hold, "127.0.0.1", 0) as server:
            port = server.sockets[0].getsockname()[1]
            args = SimpleNamespace(backend="ollama", base_url=f"http://127.0.0.1:{port}", model="fake",
                                   task="Open Notepad", model_timeout=15, max_steps=2, trace=False, language="en")
            with pytest.raises(DesktopStopped):
                await asyncio.wait_for(run_local(args, FakeDesktop()), 5)
            assert started.is_set() and cleaned.is_set()
            assert await asyncio.to_thread(disconnected.wait, 2)

    asyncio.run(run())


@pytest.mark.skipif(sys.platform != "win32", reason="requires actual Win32 windows")
def test_native_overlay_is_destroyed_after_hotkey_message():
    from ctypes import wintypes as W
    from capylab_desktop import DesktopError
    from capylab_windows import WindowsDesktop

    # Test the indicator on hosted Windows too, without starting the elevated
    # runner's real desktop automation backend or using any input API.
    desktop = WindowsDesktop.__new__(WindowsDesktop)
    desktop.user = ctypes.WinDLL("user32", use_last_error=True)
    desktop.kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    desktop.enum_cb = ctypes.WINFUNCTYPE(W.BOOL, W.HWND, W.LPARAM)
    desktop._activity = None
    desktop._bind()
    try:
        desktop.require_desktop()
    except DesktopError as exc:
        pytest.skip(str(exc))
    cancelled = Event()
    post = desktop.user.PostThreadMessageW
    post.argtypes = [W.DWORD, W.UINT, W.WPARAM, W.LPARAM]
    post.restype = W.BOOL
    exists = desktop.user.IsWindow
    exists.argtypes = [W.HWND]
    exists.restype = W.BOOL
    with desktop.activity(cancelled.set):
        tracker = desktop._activity
        windows = tuple(tracker.windows)
        assert windows and all(desktop.user.IsWindowVisible(w) for w in windows)
        # Drive the native Win32 message path without injecting keystrokes or moving the pointer.
        assert post(tracker.thread_id, WM_HOTKEY, HOTKEY_ID, 0)
        assert cancelled.wait(2)
        deadline = time.monotonic() + 2
        while any(exists(w) for w in windows) and time.monotonic() < deadline:
            time.sleep(.01)
        assert not any(exists(w) for w in windows)
        with pytest.raises(DesktopStopped):
            desktop.check_running()
    assert desktop.activity_stopped

    assert not tracker.thread.is_alive()
    with desktop.activity(lambda: pytest.fail("Normal exit must not cancel")):
        normal_windows = tuple(desktop._activity.windows)
        assert normal_windows and all(exists(w) for w in normal_windows)
    assert not any(exists(w) for w in normal_windows)
    assert not desktop.activity_stopped
