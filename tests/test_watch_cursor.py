"""Regression tests for the opt-in spectator mode."""
import asyncio
import os
import re
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from capylab_browser import BrowserSession
from capylab_browser_core import CDP, find_browser


def test_watch_is_explicit_and_never_uses_personal_profile():
    default = BrowserSession()
    watched = BrowserSession(watch=True)
    assert not default._browser.headed and not default._browser.watch
    assert watched._browser.headed and watched._browser.watch
    assert watched._browser.profile_dir is None


def test_default_does_not_evaluate_overlay(monkeypatch):
    core = BrowserSession()._browser

    async def unexpected(*_args, **_kwargs):
        pytest.fail("Headless default injected an overlay")

    monkeypatch.setattr(core, "eval", unexpected)
    asyncio.run(core.show_watch("click", 25, 30))


def test_overlay_failure_does_not_break_actions(monkeypatch):
    core = BrowserSession(watch=True)._browser
    from capylab_browser_core import CDPError

    async def rejected(*_args, **_kwargs):
        raise CDPError("Page navigation replaced the execution context")

    monkeypatch.setattr(core, "eval", rejected)
    asyncio.run(core.show_watch("click", 25, 30))


def test_real_chromium_watch_does_not_intercept_actions(monkeypatch):
    chrome = os.environ.get("CAPYLAB_TEST_BROWSER") or (find_browser() if os.environ.get("CI") else None)
    if not chrome:
        pytest.skip("Requires a real Chromium executable")
    import capylab_browser

    send = CDP.send
    delay_click = False

    async def slow_pointer_down(self, method, params=None, *args, **kwargs):
        if delay_click and method == "Input.dispatchMouseEvent" and (params or {}).get("type") == "mousePressed":
            await asyncio.sleep(0.55)  # Simulate a busy OS/CDP input queue.
        return await send(self, method, params, *args, **kwargs)

    monkeypatch.setattr(CDP, "send", slow_pointer_down)

    class Fixture(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def do_GET(self):
            if self.path.startswith("/search"):
                body = '''<title>Search</title><main style="padding:48px">
<a class="result__a" href="/page">Demo results</a></main>
<script>window.events=[]; for (const n of ['pointermove','pointerdown','pointerup','click'])
document.addEventListener(n,e=>window.events.push([n,e.target.tagName,e.clientX,e.clientY]),true);</script>'''
            else:
                body = """<title>Demo</title><h1>Test page</h1>
<button onpointerdown="const h=document.querySelector('[data-capylab-watch]'); const ui=h?._capylabWatchUI;
window.tap=[Boolean(ui?.cursor.style.opacity === '1'),ui?.shadow.textContent,document.elementFromPoint(event.clientX,event.clientY)===this,ui?.cursor.dataset.shape,ui?.cursor.offsetWidth,
ui?.shadow.querySelector('[data-capylab-pulse=click]')?.children.length];"
onclick="this.textContent='Clicked!'">Do it</button>
<input placeholder="Nickname" aria-label="Nickname">
<div style="height:3000px"></div><p>Bottom stamp</p>"""
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.send_header("Content-Security-Policy", "img-src 'none'")
            self.end_headers()
            self.wfile.write(body.encode())

    with ThreadingHTTPServer(("127.0.0.1", 0), Fixture) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{server.server_port}"
        monkeypatch.setattr(capylab_browser, "SEARCH_URL", base + "/search")

        async def exercise():
            nonlocal delay_click
            watcher = BrowserSession(path=chrome, watch=True)
            plain = BrowserSession(path=chrome)
            b = watcher._browser
            b.headed = bool(os.environ.get("CAPYLAB_TEST_HEADED"))
            try:
                obs = await watcher.call("web_search", {"query": "example fixture"})
                assert "Demo results" in obs and "CapyLab Watch" not in obs
                assert await b.eval("""(() => {
                    const ui=document.querySelector('[data-capylab-watch]')._capylabWatchUI;
                    return ui.cursor.dataset.shape==='arrow' && ui.x>=0 && ui.y>=0 &&
                        ui.arrow.getContext('2d').getImageData(0,0,32,32).data.some((v,i)=>i%4===3 && v>150);
                })()""")
                key = int(re.search(r'\[(\d+)\] link "Demo results"', obs)[1])
                obs = await watcher.call("click", {"element_id": key})
                if "Test page" not in obs:
                    actual = await b.eval("({href:location.href,focus:document.hasFocus(),events:window.events||[]})")
                    assert actual["href"] == base + "/page", (obs, actual)
                    obs = await b.snapshot()
                assert "Test page" in obs
                assert await b.eval("""(() => {
                    const host=document.querySelector('[data-capylab-watch]');
                    const ui=host._capylabWatchUI;
                    return host.dataset.capylabWatch==='click' && ui.cursor.dataset.shape==='arrow'
                        && ui.cursor.style.opacity==='1' && ui.shadow.childElementCount===1
                        && !ui.shadow.textContent.trim();
                })()""")
                assert await b.eval("getComputedStyle(document.querySelector('[data-capylab-watch]')).pointerEvents") == "none"
                key = int(re.search(r'\[(\d+)\] button "Do it"', obs)[1])
                # Exercise a slow click separately from navigation, so the failure
                # points at the feedback timing, not startup/activation of Chrome.
                delay_click = True
                try:
                    obs = await watcher.call("click", {"element_id": key})
                finally:
                    delay_click = False
                assert "Clicked!" in obs and "CapyLab Watch" not in obs
                cursor, label, intended_target, kind, size, rings = await b.eval("window.tap")
                assert cursor and label == "" and intended_target
                assert (kind, size, rings) == ("hand", 32, 2)
                key = int(re.search(r'\[(\d+)\].*Nickname', obs)[1])
                await watcher.call("type_text", {"element_id": key, "text": "friend"})
                assert await b.eval("document.querySelector('input').value") == "friend"
                assert await b.eval("!document.querySelector('[data-capylab-watch]')._capylabWatchUI.shadow.textContent.trim()")
                assert await b.eval("document.querySelector('[data-capylab-watch]').dataset.capylabWatch") == "type_text"
                assert await b.eval("document.querySelector('[data-capylab-watch]')._capylabWatchUI.cursor.dataset.shape") == "text"
                await watcher.call("scroll", {"direction": "bottom"})
                assert await b.eval("window.scrollY") > 1000
                assert await b.eval("document.querySelector('[data-capylab-watch]').dataset.capylabWatch") == "scroll"
                assert await b.eval("document.querySelector('[data-capylab-watch]')._capylabWatchUI.cursor.dataset.direction") == "down"
                await watcher.call("scroll", {"direction": "up"})
                assert await b.eval("document.querySelector('[data-capylab-watch]')._capylabWatchUI.cursor.dataset.direction") == "up"
                await watcher.call("go_back", {})
                assert await b.eval("location.pathname") == "/search"
                assert await b.eval("document.querySelector('[data-capylab-watch]').dataset.capylabWatch") == "go_back"
                await plain.call("open_url", {"url": base + "/page"})
                assert await plain._browser.eval("!document.querySelector('[data-capylab-watch]')")
                assert plain._browser.user_data_dir != b.user_data_dir
                if b.headed:
                    assert "--headless=new" not in b.proc.args
                    window = await b.cdp.send("Browser.getWindowForTarget", {"targetId": b.target_id})
                    assert window["windowId"] and window["bounds"]["windowState"] != "minimized"
            finally:
                await watcher.close()
                await plain.close()

        try:
            asyncio.run(exercise())
        finally:
            server.shutdown()


def test_watch_requires_a_linux_display(monkeypatch, capsys):
    import capylab_agent

    monkeypatch.setattr(capylab_agent.sys, "platform", "linux")
    monkeypatch.delenv("DISPLAY", raising=False)
    monkeypatch.delenv("WAYLAND_DISPLAY", raising=False)
    with pytest.raises(SystemExit) as exc:
        capylab_agent.main(["--watch", "open https://example.com/"])
    assert exc.value.code == 2
    assert "--watch needs a graphical desktop" in capsys.readouterr().err
