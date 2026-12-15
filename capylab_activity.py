"""Non-activating Windows desktop indicator and session-scoped Escape."""

from __future__ import annotations

import ctypes as C
from ctypes import wintypes as W
from threading import Event, Thread

from capylab_desktop import DesktopError

BANNER = "Local model is using your computer • Esc to cancel"
# The three stops of CapyLab's original Prism pointer palette.
PRISM = ((186, 135, 255), (255, 184, 203), (140, 227, 255))
CONFIRM_TITLE = "CapyLab: confirm local action"
WM_HOTKEY = 0x0312
HOTKEY_ID = 1


class Message(C.Structure):
    _fields_ = [*W.MSG._fields_, ("private", W.DWORD)]


def color_at(fraction):
    a, b, t = ((PRISM[0], PRISM[1], fraction / .49) if fraction < .49 else
               (PRISM[1], PRISM[2], (fraction - .49) / .51))
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b, strict=True))


def layout(width, height, dpi):
    def px(value):
        return max(1, round(value * dpi / 96))
    edge = min(px(5), (width - 1) // 2, (height - 1) // 2)
    span = min(max(1, width - 2 * max(edge + 1, px(12))), px(405))
    tall = min(height - 2*edge, px(38))
    left = (width - span) // 2
    top = min(px(15), height - edge - tall)
    font = max(1, min(px(14), span * 14 // 365))
    return edge, W.RECT(left, top, left + span, top + tall), px(18), font


class DesktopActivity:
    def __init__(self, desktop, on_cancel):
        self.desktop = desktop
        self.on_cancel = on_cancel
        self.windows = {}
        self.ready = Event()
        self.stopped = Event()
        self.closed = Event()
        self.error = None
        self.thread = Thread(target=self._run, name="CapyLab indicator", daemon=True)
        self.thread_id = None
        self.owner_thread = None

    def __enter__(self):
        # The owner thread may temporarily be inside a native approval dialog.
        kernel = self.desktop.kernel
        kernel.GetCurrentThreadId.restype = W.DWORD
        kernel.GetCurrentThreadId.argtypes = []
        self.owner_thread = kernel.GetCurrentThreadId()
        self.thread.start()
        try:
            if not self.ready.wait(5):
                raise DesktopError("Windows did not start the desktop indicator.")
            if self.error is not None:
                raise DesktopError(f"Desktop control did not start: {self.error}") from self.error
        except BaseException:
            self.__exit__()
            raise
        return self

    def __exit__(self, *_):
        self.closed.set()
        self.thread.join(3)

    def cancel(self):
        if not self.stopped.is_set():
            self.stopped.set()
            self.on_cancel()

    def _bind(self):
        self.u = u = self.desktop.user
        self.g = g = C.WinDLL("gdi32", use_last_error=True)
        self.result = C.c_ssize_t
        self.proc_type = C.WINFUNCTYPE(self.result, W.HWND, W.UINT, W.WPARAM, W.LPARAM)
        self.monitor_type = C.WINFUNCTYPE(W.BOOL, W.HANDLE, W.HDC, C.POINTER(W.RECT), W.LPARAM)
        P = C.POINTER(W.RECT)
        H = W.HANDLE

        def bind(lib, name, ret, *args):
            f = getattr(lib, name)
            f.restype, f.argtypes = ret, args

        bind(u, "RegisterClassW", W.ATOM, C.c_void_p)
        bind(u, "UnregisterClassW", W.BOOL, W.LPCWSTR, W.HINSTANCE)
        bind(u, "DefWindowProcW", self.result, W.HWND, W.UINT, W.WPARAM, W.LPARAM)
        bind(u, "RegisterHotKey", W.BOOL, W.HWND, C.c_int, W.UINT, W.UINT)
        bind(u, "UnregisterHotKey", W.BOOL, W.HWND, C.c_int)
        bind(u, "EnumDisplayMonitors", W.BOOL, W.HDC, P, self.monitor_type, W.LPARAM)
        bind(u, "EnumThreadWindows", W.BOOL, W.DWORD, self.desktop.enum_cb, W.LPARAM)
        bind(u, "GetClassNameW", C.c_int, W.HWND, W.LPWSTR, C.c_int)
        bind(u, "PostMessageW", W.BOOL, W.HWND, W.UINT, W.WPARAM, W.LPARAM)
        bind(u, "CreateWindowExW", W.HWND, W.DWORD, W.LPCWSTR, W.LPCWSTR, W.DWORD,
             C.c_int, C.c_int, C.c_int, C.c_int, W.HWND, H, W.HINSTANCE, C.c_void_p)
        bind(u, "SetLayeredWindowAttributes", W.BOOL, W.HWND, W.DWORD, W.BYTE, W.DWORD)
        bind(u, "SetWindowPos", W.BOOL, W.HWND, W.HWND, C.c_int, C.c_int, C.c_int, C.c_int, W.UINT)
        bind(u, "UpdateWindow", W.BOOL, W.HWND)
        bind(u, "SetWindowRgn", C.c_int, W.HWND, H, W.BOOL)
        bind(u, "DestroyWindow", W.BOOL, W.HWND)
        bind(u, "GetDpiForWindow", W.UINT, W.HWND)
        bind(u, "PeekMessageW", W.BOOL, C.POINTER(Message), W.HWND, W.UINT, W.UINT, W.UINT)
        bind(u, "DispatchMessageW", self.result, C.POINTER(Message))
        bind(u, "BeginPaint", W.HDC, W.HWND, C.c_void_p)
        bind(u, "EndPaint", W.BOOL, W.HWND, C.c_void_p)
        bind(u, "FillRect", C.c_int, W.HDC, P, H)
        bind(u, "DrawTextW", C.c_int, W.HDC, W.LPCWSTR, C.c_int, P, W.UINT)
        bind(g, "CreateRectRgn", H, C.c_int, C.c_int, C.c_int, C.c_int)
        bind(g, "CreateRoundRectRgn", H, C.c_int, C.c_int, C.c_int, C.c_int, C.c_int, C.c_int)
        bind(g, "CombineRgn", C.c_int, H, H, H, C.c_int)
        bind(g, "CreateSolidBrush", H, W.DWORD)
        bind(g, "DeleteObject", W.BOOL, H)
        bind(g, "SelectObject", H, W.HDC, H)
        bind(g, "SetTextColor", W.DWORD, W.HDC, W.DWORD)
        bind(g, "SetBkMode", C.c_int, W.HDC, C.c_int)
        bind(g, "CreateFontW", H, *([C.c_int] * 5), *([W.DWORD] * 8), W.LPCWSTR)
        bind(self.desktop.kernel, "GetModuleHandleW", W.HINSTANCE, W.LPCWSTR)

    def _run(self):
        registered = atom = False
        try:
            self._bind()
            u = self.u
            msg = Message()
            # Create the thread message queue before reserving Esc.
            u.PeekMessageW(C.byref(msg), None, 0, 0, 0)
            self.thread_id = self.desktop.kernel.GetCurrentThreadId()
            if not u.RegisterHotKey(None, HOTKEY_ID, 0x4000, 0x1B):
                raise DesktopError("Esc could not be reserved; close the other control session and try again.")
            registered = True
            instance = self.desktop.kernel.GetModuleHandleW(None)
            class_name = f"CapyLabDesktopActivity{self.thread_id}"

            class WindowClass(C.Structure):
                _fields_ = [("style", W.UINT), ("proc", self.proc_type), ("class_extra", C.c_int),
                            ("window_extra", C.c_int), ("instance", W.HINSTANCE), ("icon", W.HANDLE),
                            ("cursor", W.HANDLE), ("background", W.HANDLE), ("menu", W.LPCWSTR), ("name", W.LPCWSTR)]

            proc = self.proc_type(self._wndproc)
            atom = u.RegisterClassW(C.byref(WindowClass(0, proc, 0, 0, instance, None, None, None, None, class_name)))
            if not atom:
                raise C.WinError(C.get_last_error())
            monitors = []

            @self.monitor_type
            def add(_monitor, _dc, rect, _param):
                r = rect.contents
                monitors.append((r.left, r.top, r.right - r.left, r.bottom - r.top))
                return True

            if not u.EnumDisplayMonitors(None, None, add, 0) or not monitors:
                raise DesktopError("No visible Windows display was found.")
            for x, y, w, h in monitors:
                if self.closed.is_set():
                    return
                # Layered + transparent lets mouse input pass to the actual desktop.
                ex_style = 0x8 | 0x20 | 0x80 | 0x80000 | 0x8000000
                hwnd = u.CreateWindowExW(ex_style, class_name, BANNER, 0x80000000,
                                         x, y, w, h, None, None, instance, None)
                if not hwnd:
                    raise C.WinError(C.get_last_error())
                self.windows[hwnd] = w, h, *layout(w, h, u.GetDpiForWindow(hwnd) or 96)
                self._shape(hwnd)
                if not u.SetLayeredWindowAttributes(hwnd, 0, 255, 2):
                    raise C.WinError(C.get_last_error())
                if not u.SetWindowPos(hwnd, W.HWND(-1), 0, 0, 0, 0, 0x1 | 0x2 | 0x10 | 0x40):
                    raise C.WinError(C.get_last_error())
                u.UpdateWindow(hwnd)
            self._drain(msg)
            if self.error is not None:
                raise self.error
            self.ready.set()
            while not self.closed.wait(.012):
                self._drain(msg)
                if self.stopped.is_set():
                    self._destroy()
                    if registered:
                        u.UnregisterHotKey(None, HOTKEY_ID)
                        registered = False
                    self._dismiss_approval()
        except Exception as exc:
            self.error = exc
            if self.ready.is_set() and not self.closed.is_set():
                self.cancel()
                self._dismiss_approval()
        finally:
            self._destroy()
            if registered:
                u.UnregisterHotKey(None, HOTKEY_ID)
            if atom:
                u.UnregisterClassW(class_name, instance)
            self.ready.set()

    def _drain(self, msg):
        while self.u.PeekMessageW(C.byref(msg), None, 0, 0, 1):
            if msg.message == WM_HOTKEY and msg.wParam == HOTKEY_ID:
                self.cancel()
            elif msg.message == 0x0012:  # WM_QUIT
                self.cancel()
            else:
                self.u.DispatchMessageW(C.byref(msg))

    def _destroy(self):
        for hwnd in list(self.windows):
            self.u.DestroyWindow(hwnd)
            self.windows.pop(hwnd, None)

    def _dismiss_approval(self):
        @self.desktop.enum_cb
        def close(hwnd, _):
            kind, title = C.create_unicode_buffer(32), C.create_unicode_buffer(80)
            self.u.GetClassNameW(hwnd, kind, len(kind))
            self.u.GetWindowTextW(hwnd, title, len(title))
            if kind.value == "#32770" and title.value == CONFIRM_TITLE:
                self.u.PostMessageW(hwnd, 0x0010, 0, 0)  # WM_CLOSE, never approve.
            return True

        self.u.EnumThreadWindows(self.owner_thread, close, 0)

    def _shape(self, hwnd):
        w, h, edge, rect, radius, _ = self.windows[hwnd]
        g = self.g
        region = g.CreateRectRgn(0, 0, w, edge)
        if not region:
            raise C.WinError(C.get_last_error())
        try:
            for geom in ((0, 0, edge, h), (w-edge, 0, w, h), (0, h-edge, w, h)):
                other = g.CreateRectRgn(*geom)
                if not other:
                    raise C.WinError(C.get_last_error())
                try:
                    if not g.CombineRgn(region, region, other, 2):
                        raise C.WinError(C.get_last_error())
                finally:
                    g.DeleteObject(other)
            other = g.CreateRoundRectRgn(rect.left, rect.top, rect.right, rect.bottom, radius, radius)
            if not other:
                raise C.WinError(C.get_last_error())
            try:
                if not g.CombineRgn(region, region, other, 2):
                    raise C.WinError(C.get_last_error())
            finally:
                g.DeleteObject(other)
            if not self.u.SetWindowRgn(hwnd, region, False):
                raise C.WinError(C.get_last_error())
            region = None  # Ownership transferred to Windows.
        finally:
            if region:
                g.DeleteObject(region)

    def _wndproc(self, hwnd, message, wp, lp):
        try:
            if message == 0x0084:  # WM_NCHITTEST
                return -1  # HTTRANSPARENT
            if message == 0x0021:  # WM_MOUSEACTIVATE
                return 3  # MA_NOACTIVATE
            if message in (0x0010, 0x007E, 0x02E0) and hwnd in self.windows:
                # Close or a display geometry/DPI change stops this session safely.
                if self.ready.is_set():
                    self.cancel()
                return 0
            if message == 0x000F and hwnd in self.windows:
                self._paint(hwnd)
                return 0
        except Exception as exc:
            self.error = exc
            if self.ready.is_set():
                self.cancel()
        return self.u.DefWindowProcW(hwnd, message, wp, lp)

    def _paint(self, hwnd):
        class Paint(C.Structure):
            _fields_ = [("dc", W.HDC), ("erase", W.BOOL), ("rect", W.RECT),
                        ("restore", W.BOOL), ("update", W.BOOL), ("reserved", W.BYTE * 32)]

        ps = Paint()
        dc = self.u.BeginPaint(hwnd, C.byref(ps))
        if not dc:
            raise C.WinError(C.get_last_error())
        try:
            w, h, edge, pill, _, text_size = self.windows[hwnd]

            def fill(rect, rgb):
                r, g, b = rgb
                brush = self.g.CreateSolidBrush(r | (g << 8) | (b << 16))
                if not brush:
                    raise C.WinError(C.get_last_error())
                try:
                    self.u.FillRect(dc, C.byref(rect), brush)
                finally:
                    self.g.DeleteObject(brush)

            fill(W.RECT(0, 0, w, edge), PRISM[0])
            fill(W.RECT(0, h-edge, w, h), PRISM[-1])
            bands = min(h, 48)
            for i in range(bands):
                color = color_at(i / max(1, bands - 1))
                top, bottom = i*h//bands, (i+1)*h//bands
                fill(W.RECT(0, top, edge, bottom), color)
                fill(W.RECT(w-edge, top, w, bottom), color)
            fill(pill, (40, 25, 62))
            self.g.SetBkMode(dc, 1)
            self.g.SetTextColor(dc, 0xFFF4FF)
            font = self.g.CreateFontW(-text_size, 0, 0, 0, 600, 0, 0, 0, 1, 0, 0, 5, 0, "Segoe UI")
            old = self.g.SelectObject(dc, font) if font else None
            try:
                self.u.DrawTextW(dc, BANNER, -1, C.byref(pill), 0x1 | 0x4 | 0x20 | 0x800 | 0x8000)
            finally:
                if old:
                    self.g.SelectObject(dc, old)
                if font:
                    self.g.DeleteObject(font)
        finally:
            self.u.EndPaint(hwnd, C.byref(ps))
