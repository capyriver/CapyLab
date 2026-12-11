"""Regression tests for cursor-free background and visible browser sessions."""
import asyncio
import os
import re
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from capylab_browser import BrowserSession
from capylab_browser_core import find_browser


def test_browser_is_hidden_by_default_and_visible_only_on_request():
    background = BrowserSession()
    visible = BrowserSession(show_browser=True)

    assert not background._browser.headed
    assert visible._browser.headed
    assert background._browser.profile_dir is visible._browser.profile_dir is None


def test_cli_accepts_explicit_visible_mode_without_enabling_it_by_default(monkeypatch, capsys):
    import capylab_agent
    import capylab_cli

    monkeypatch.setattr(capylab_agent.sys, "platform", "win32")

    async def connect(args):
        return "visible" if args.show_browser else "hidden"

    monkeypatch.setattr(capylab_agent, "connect", connect)
    capylab_cli.main(["Read the heading"])
    capylab_cli.main(["--show-browser", "Read the heading"])
    capylab_cli.main(["--watch", "Read the heading"])
    assert capsys.readouterr().out.splitlines() == ["hidden", "visible", "visible"]


def test_visible_mode_rejects_missing_graphical_display(monkeypatch, capsys):
    import capylab_agent
    import capylab_cli

    monkeypatch.setattr(capylab_agent.sys, "platform", "linux")
    monkeypatch.delenv("DISPLAY", raising=False)
    monkeypatch.delenv("WAYLAND_DISPLAY", raising=False)

    with pytest.raises(SystemExit) as stopped:
        capylab_cli.main(["--show-browser", "Read the heading"])
    assert stopped.value.code == 2
    assert "--show-browser needs a graphical desktop" in capsys.readouterr().err


def test_browser_actions_without_page_overlays():
    chrome = os.environ.get("CAPYLAB_TEST_BROWSER") or (find_browser() if os.environ.get("CI") else None)
    if not chrome:
        pytest.skip("Set CAPYLAB_TEST_BROWSER to a real Chromium executable")
    show_browser = os.environ.get("CAPYLAB_TEST_HEADED") == "1"

    class Fixture(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def do_GET(self):
            if self.path == "/second":
                body = "<title>Second page</title><p>Second page loaded.</p>"
            else:
                body = """<title>Private browsing fixture</title><h1>Test page</h1>
<button onclick="this.textContent=event.isTrusted && event.target===this ? 'Clicked!' : 'Bad click'">Do it</button>
<input placeholder="Nickname" aria-label="Nickname">
<a href="/second">Second page</a>
<div style="height:3000px"></div><p>Bottom stamp</p>"""
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            self.wfile.write(body.encode())

    with ThreadingHTTPServer(("127.0.0.1", 0), Fixture) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        base = f"http://127.0.0.1:{server.server_port}"

        async def exercise():
            session = BrowserSession(path=chrome, show_browser=show_browser)
            browser = session._browser
            undecorated = """(() => {
                const children = [...document.documentElement.children];
                return children.length === 2 && children[0] === document.head && children[1] === document.body
                    && !document.querySelector('[data-capylab-watch]') && getComputedStyle(document.body).cursor !== 'none';
            })()"""
            try:
                obs = await session.call("open_url", {"url": base})
                assert "Test page" in obs
                assert (("--headless=new" not in browser.proc.args) == show_browser)
                assert await browser.eval(undecorated)

                button = int(re.search(r'\[(\d+)\] button "Do it"', obs)[1])
                obs = await session.call("click", {"element_id": button})
                assert "Clicked!" in obs
                assert await browser.eval(undecorated)

                field = int(re.search(r'\[(\d+)\] input "Nickname"', obs)[1])
                await session.call("type_text", {"element_id": field, "text": "Test"})
                assert await browser.eval("document.querySelector('input').value") == "Test"
                assert await browser.eval(undecorated)

                await session.call("scroll", {"direction": "bottom"})
                assert await browser.eval("window.scrollY > 0")
                assert await browser.eval(undecorated)

                obs = await session.call("scroll", {"direction": "top"})
                link = int(re.search(r'\[(\d+)\] link "Second page"', obs)[1])
                obs = await session.call("click", {"element_id": link})
                assert "Second page loaded." in obs
                assert await browser.eval(undecorated)

                obs = await session.call("go_back", {})
                assert "Test page" in obs
                assert await browser.eval(undecorated)
            finally:
                await session.close()

        try:
            asyncio.run(exercise())
        finally:
            server.shutdown()
            thread.join()
