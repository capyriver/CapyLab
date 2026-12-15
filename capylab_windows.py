"""Interactive Windows adapter. Imported only in the opt-in desktop mode."""
from __future__ import annotations

import base64
import ctypes as C
from ctypes import wintypes as W
from contextlib import contextmanager
from dataclasses import dataclass
import io
import json
import ntpath
import os
import subprocess
import time

from capylab_desktop import APPS, TAB_KEYS, DesktopError, DesktopStopped
from capylab_activity import CONFIRM_TITLE, DesktopActivity


@dataclass(frozen=True)
class Window:
    hwnd: int
    pid: int
    app: str
    title: str


class MOUSEINPUT(C.Structure):
    _fields_ = [("dx", W.LONG), ("dy", W.LONG), ("mouseData", W.DWORD),
                ("dwFlags", W.DWORD), ("time", W.DWORD), ("extra", C.c_size_t)]


class KEYBDINPUT(C.Structure):
    _fields_ = [("wVk", W.WORD), ("wScan", W.WORD), ("dwFlags", W.DWORD),
                ("time", W.DWORD), ("extra", C.c_size_t)]


class INPUT_UNION(C.Union):
    _fields_ = [("mouse", MOUSEINPUT), ("key", KEYBDINPUT)]


class INPUT(C.Structure):
    _fields_ = [("kind", W.DWORD), ("data", INPUT_UNION)]


class WindowsDesktop:
    def __init__(self, *, vision=False, preview_shutdown=False, allow_shutdown=False, mode=1):
        self.vision = vision
        self.mode = mode
        self.allow_shutdown = allow_shutdown
        self.preview_shutdown = preview_shutdown
        self.registry = {}
        self.ids = {}
        self.snapshot = None
        self.next_image = None
        self._activity = None
        self.activity_stopped = False
        self.user = C.WinDLL("user32", use_last_error=True)
        self.kernel = C.WinDLL("kernel32", use_last_error=True)
        self.enum_cb = C.WINFUNCTYPE(W.BOOL, W.HWND, W.LPARAM)
        self._bind()
        if C.WinDLL("shell32").IsUserAnAdmin():
            raise DesktopError("Start CapyLab as a regular user, not as administrator.")
        dpi_set = self.user.SetProcessDpiAwarenessContext(C.c_void_p(-4))
        if vision and not dpi_set:
            raise DesktopError("Could not establish consistent Windows DPI coordinates for vision.")
        buf = C.create_unicode_buffer(32768)
        size = self.kernel.GetSystemDirectoryW(buf, len(buf))
        if not 0 < size < len(buf):
            raise DesktopError("Could not locate Windows system applications.")
        self.system = buf.value
        self.require_desktop()

    def _bind(self):
        def bind(library, name, result, *args):
            f = getattr(library, name)
            f.restype, f.argtypes = result, args
        u, k = self.user, self.kernel
        bind(u, "SetProcessDpiAwarenessContext", W.BOOL, C.c_void_p)
        bind(u, "OpenInputDesktop", W.HANDLE, W.DWORD, W.BOOL, W.DWORD)
        bind(u, "CloseDesktop", W.BOOL, W.HANDLE)
        bind(u, "GetUserObjectInformationW", W.BOOL, W.HANDLE, C.c_int, C.c_void_p, W.DWORD, C.POINTER(W.DWORD))
        bind(u, "EnumWindows", W.BOOL, self.enum_cb, W.LPARAM)
        bind(u, "IsWindowVisible", W.BOOL, W.HWND)
        bind(u, "IsIconic", W.BOOL, W.HWND)
        bind(u, "GetWindowRect", W.BOOL, W.HWND, C.POINTER(W.RECT))
        bind(u, "GetWindowThreadProcessId", W.DWORD, W.HWND, C.POINTER(W.DWORD))
        bind(u, "GetWindowTextW", C.c_int, W.HWND, W.LPWSTR, C.c_int)
        bind(u, "GetForegroundWindow", W.HWND)
        bind(u, "ShowWindowAsync", W.BOOL, W.HWND, C.c_int)
        bind(u, "SetForegroundWindow", W.BOOL, W.HWND)
        bind(u, "MessageBoxW", C.c_int, W.HWND, W.LPCWSTR, W.LPCWSTR, W.UINT)
        bind(u, "GetAsyncKeyState", C.c_short, C.c_int)
        bind(u, "GetCursorPos", W.BOOL, C.POINTER(W.POINT))
        bind(u, "SetCursorPos", W.BOOL, C.c_int, C.c_int)
        bind(u, "WindowFromPoint", W.HWND, W.POINT)
        bind(u, "GetAncestor", W.HWND, W.HWND, W.UINT)
        bind(u, "GetSystemMetrics", C.c_int, C.c_int)
        bind(u, "SendInput", W.UINT, W.UINT, C.POINTER(INPUT), C.c_int)
        bind(k, "OpenProcess", W.HANDLE, W.DWORD, W.BOOL, W.DWORD)
        bind(k, "CloseHandle", W.BOOL, W.HANDLE)
        bind(k, "QueryFullProcessImageNameW", W.BOOL, W.HANDLE, W.DWORD, W.LPWSTR, C.POINTER(W.DWORD))
        bind(k, "GetSystemDirectoryW", W.UINT, W.LPWSTR, W.UINT)
        bind(k, "GetWindowsDirectoryW", W.UINT, W.LPWSTR, W.UINT)

    @contextmanager
    def activity(self, on_cancel):
        tracker = DesktopActivity(self, on_cancel)
        self._activity = tracker
        self.activity_stopped = False
        try:
            with tracker:
                yield
        finally:
            self.activity_stopped = tracker.stopped.is_set()
            self._activity = None
            self.snapshot = self.next_image = None

    def check_running(self):
        tracker = self._activity
        if tracker is not None and (tracker.stopped.is_set() or self.user.GetAsyncKeyState(0x1B) & 0x8000):
            raise DesktopStopped()

    def require_desktop(self):
        self.check_running()
        desk = self.user.OpenInputDesktop(0, False, 1)
        if not desk:
            raise DesktopError("Unlock the interactive Windows desktop first.")
        try:
            name, size = C.create_unicode_buffer(128), W.DWORD()
            ok = self.user.GetUserObjectInformationW(desk, 2, name, C.sizeof(name), C.byref(size))
            if not ok or name.value.casefold() != "default":
                raise DesktopError("The secure or locked desktop is not supported.")
        finally:
            self.user.CloseDesktop(desk)

    def identify(self, hwnd):
        pid = W.DWORD()
        if not self.user.IsWindowVisible(hwnd) or not self.user.GetWindowThreadProcessId(hwnd, C.byref(pid)):
            return None
        if pid.value == os.getpid():
            return None
        handle = self.kernel.OpenProcess(0x1000, False, pid.value)
        if not handle:
            return None
        try:
            image = C.create_unicode_buffer(32768)
            size = W.DWORD(len(image))
            if not self.kernel.QueryFullProcessImageNameW(handle, 0, image, C.byref(size)):
                return None
        finally:
            self.kernel.CloseHandle(handle)
        title = C.create_unicode_buffer(257)
        if not self.user.GetWindowTextW(hwnd, title, len(title)):
            return None
        safe_title = "".join(c if c.isprintable() else " " for c in title.value)
        return Window(hwnd, pid.value, ntpath.basename(image.value).casefold(), safe_title)

    def list_windows(self):
        self.require_desktop()
        entries = {}

        @self.enum_cb
        def add(hwnd, _):
            win = self.identify(hwnd)
            if win is not None and len(entries) < 70:
                key = (win.hwnd, win.pid, win.app)
                if key not in self.ids:
                    self.ids[key] = len(self.ids) + 1
                entries[self.ids[key]] = win
            return True

        if not self.user.EnumWindows(add, 0):
            raise DesktopError("Could not enumerate windows.")
        self.registry = entries
        return [{"window": n, "app": w.app, "title": w.title} for n, w in entries.items()]

    def resolve(self, number):
        self.require_desktop()
        win = self.registry.get(number)
        if win is None or self.identify(win.hwnd) != win:
            raise DesktopError("Window changed. Run windows again.")
        return win

    def approve(self, action, data, target):
        self.require_desktop()
        if action == "shutdown":
            message = ("Dry run only. Windows will NOT power off."
                       if self.preview_shutdown else
                       "Shut down this computer now? Save your work first. Apps will not be force-closed.")
        else:
            details = json.dumps(data, ensure_ascii=False)
            message = f"Allow {action}?\n{details}"
            if target:
                message += f"\nApp: {target.app}\nWindow title (untrusted): {target.title}"
            if action == "observe":
                message += "\nThe visible window area will be shown to your local model."
        # OK/Cancel (default Cancel) accepts WM_CLOSE during the global Esc cancellation.
        self.check_running()
        response = self.user.MessageBoxW(None, message, CONFIRM_TITLE, 1 | 0x100 | 0x10000 | 0x40000)
        self.check_running()
        return response == 1

    def shutdown(self):
        self.require_desktop()
        if self.preview_shutdown:
            return
        if not self.allow_shutdown:
            raise DesktopError("Shutdown is disabled.")
        self.check_running()
        result = subprocess.run([os.path.join(self.system, "shutdown.exe"), "/s", "/t", "0"],
                                shell=False, timeout=10, capture_output=True)
        if result.returncode:
            raise DesktopError("Windows rejected the shutdown request.")

    def focus(self, target):
        self.require_desktop()
        if self.identify(target.hwnd) != target:
            raise DesktopError("The approved window changed.")
        if self.user.IsIconic(target.hwnd):
            self.check_running()
            self.user.ShowWindowAsync(target.hwnd, 9)
        self.check_running()
        self.user.SetForegroundWindow(target.hwnd)
        for _ in range(10):
            self.check_running()
            if self.user.GetForegroundWindow() == target.hwnd:
                return
            time.sleep(.025)
        raise DesktopError("Windows did not activate that window. Focus it manually and retry.")

    def screen_size(self):
        return self.user.GetSystemMetrics(0), self.user.GetSystemMetrics(1)

    def stop_corner(self):
        point = W.POINT()
        w, h = self.screen_size()
        if not self.user.GetCursorPos(C.byref(point)) or (
                point.x in (0, w - 1) and point.y in (0, h - 1)):
            raise DesktopError("Pointer stop corner: session stopped.")

    def rect(self, target):
        r = W.RECT()
        if not self.user.GetWindowRect(target.hwnd, C.byref(r)):
            raise DesktopError("Could not read the approved window rectangle.")
        w, h = self.screen_size()
        box = max(0, r.left), max(0, r.top), min(w, r.right), min(h, r.bottom)
        if box[2] <= box[0] or box[3] <= box[1]:
            raise DesktopError("Move the selected window onto the primary monitor.")
        return box

    def send(self, events):
        arr = (INPUT * len(events))(*events)
        self.check_running()
        if self.user.SendInput(len(arr), arr, C.sizeof(INPUT)) != len(arr):
            raise DesktopError("Windows blocked or interrupted the input.")

    @staticmethod
    def key(vk, scan=0, flags=0):
        return INPUT(1, INPUT_UNION(key=KEYBDINPUT(vk, scan, flags, 0, 0)))

    def apply(self, action, data, target):
        self.require_desktop()
        if action == "open_app":
            path = self.system
            if data["app"] == "explorer":
                root = C.create_unicode_buffer(32768)
                if not 0 < self.kernel.GetWindowsDirectoryW(root, len(root)) < len(root):
                    raise DesktopError("Could not locate Explorer.")
                path = root.value
            self.check_running()
            subprocess.Popen([os.path.join(path, APPS[data["app"]])], shell=False)
            return "Asked Windows to open " + data["app"]
        if action == "open_tab":
            self.check_running()
            os.startfile(data["url"])
            return "Sent URL to the default browser; check the resulting window."
        self.stop_corner()
        self.focus(target)
        if action == "focus":
            return "Window is foreground."
        if action == "observe":
            from PIL import ImageGrab
            box = self.rect(target)
            pic = ImageGrab.grab(bbox=box, all_screens=False)
            if pic.size != (box[2] - box[0], box[3] - box[1]) or self.user.GetForegroundWindow() != target.hwnd:
                raise DesktopError("Window changed during capture.")
            pic.thumbnail((1280, 800))
            mem = io.BytesIO()
            pic.convert("RGB").save(mem, format="JPEG", quality=78)
            self.next_image = base64.b64encode(mem.getvalue()).decode("ascii")
            self.snapshot = target, box, pic.size, time.monotonic()
            return {"image_size": pic.size, "click_coordinates": "relative to this image, expires in 120 seconds"}
        if action == "click":
            snap, self.snapshot = self.snapshot, None
            if snap is None or snap[0] != target or snap[1] != self.rect(target) or time.monotonic() - snap[3] > 120:
                raise DesktopError("Observe the same foreground window before clicking.")
            _, (l,t,r,b), (w,h), _ = snap
            if not (data["x"] < w and data["y"] < h):
                raise DesktopError("Click is outside the approved window image.")
            point = W.POINT(l + data["x"]*(r-l)//w, t + data["y"]*(b-t)//h)
            under = self.user.WindowFromPoint(point)
            if not under or self.user.GetAncestor(under, 2) != target.hwnd:
                raise DesktopError("Another window covers the approved click point.")
            self.check_running()
            if not self.user.SetCursorPos(point.x, point.y):
                raise DesktopError("Could not position the pointer.")
            if self.user.GetForegroundWindow() != target.hwnd:
                raise DesktopError("Window lost focus before click.")
            self.send([INPUT(0, INPUT_UNION(mouse=MOUSEINPUT(0,0,0,flags,0,0))) for flags in (2,4)])
            return "Click sent to the foreground desktop."
        if self.user.GetForegroundWindow() != target.hwnd:
            raise DesktopError("Window lost focus before keyboard input.")
        if action == "browser_tab":
            keys = {"ctrl":0x11, "shift":0x10, "tab":9, "t":0x54, "w":0x57}
            vk = [keys[k] for k in TAB_KEYS[data["operation"]]]
            self.send([self.key(k) for k in vk] + [self.key(k, flags=2) for k in reversed(vk)])
            return "Browser shortcut sent. Refresh windows to check the result."
        if action == "type_text":
            raw = data["text"].encode("utf-16-le")
            units = [int.from_bytes(raw[i:i + 2], "little") for i in range(0, len(raw), 2)]
            self.send([self.key(0, unit, flag) for unit in units for flag in (4,6)])
            return "Text input sent to Notepad."
        raise DesktopError("Action unavailable.")
