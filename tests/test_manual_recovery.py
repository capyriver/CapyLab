import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from capylab_agent import recover_in_terminal, run_agent
from capylab_browser import BrowserActionError, BrowserSession, ManualInterruption

URL = "https://example.test/task?q=ok"


@pytest.mark.parametrize(("status", "captcha", "expected"), [
    (200, True, "captcha"), (429, True, "rate_limit"), (403, False, "access_denied"),
    (503, False, "http_error"),
])
def test_distinct_classes(status, captcha, expected):
    with pytest.raises(ManualInterruption) as e:
        BrowserSession()._check({"status": status, "captcha": captcha}, URL, False)
    assert e.value.kind == expected


def test_recovery_continues_same_task_with_fresh_evidence_only():
    b = BrowserSession()
    b._browser = SimpleNamespace(alive=lambda: True, manual_control=True, max_chars=500, snapshot=AsyncMock(return_value=f"URL: {URL}\n--- TEXT ---\nRecovered"))
    state = {"url": URL, "status": 200, "captcha": False, "ready": "complete"}
    b._page_status = AsyncMock(side_effect=[{**state, "captcha": True}, state, state])
    b.show_interruption = AsyncMock()
    read, seen, actions = AsyncMock(side_effect=["continue", "continue"]), [], []

    async def complete(messages, available, observation):
        if not observation:
            return '{"action":"open_url","url":"' + URL + '"}'
        seen.append(observation)
        return '{"action":"answer","text":"Recovered"}'

    async def call(name, args):
        actions.append(name)
        return await recover_in_terminal(b, ManualInterruption("captcha", "verification", URL), read, lambda _: None)

    assert asyncio.run(run_agent("Open " + URL, complete, call)) == "Recovered"
    assert actions == ["open_url"]
    assert seen == [f"URL: {URL}\n--- TEXT ---\nRecovered"]
    assert read.await_count == 2 and b.show_interruption.await_count == 1
    assert b._browser.snapshot.await_count == 1 and not b._browser.manual_control


@pytest.mark.parametrize("target", [
    "https://other.test/task?q=ok", "https://example.test/other?q=ok",
    "https://example.test/task?q=changed", "chrome-error://chromewebdata/",
])
def test_resume_blocks_wrong_page(target):
    b = BrowserSession()
    b._browser = SimpleNamespace(alive=lambda: True, snapshot=AsyncMock())
    b._page_status = AsyncMock(return_value={"url": target, "ready": "complete", "status": 200})
    with pytest.raises(BrowserActionError):
        asyncio.run(b.resume_interruption(ManualInterruption("captcha", "verification", URL)))
    b._browser.snapshot.assert_not_awaited()


def test_diagnostics_do_not_automatically_revisit_target():
    b = BrowserSession()
    b._browser = SimpleNamespace(headed=False, alive=lambda: True, open_manual_window=AsyncMock(), navigate=AsyncMock(return_value=None))
    asyncio.run(b.show_interruption(ManualInterruption("captcha", "verification", URL)))
    assert b._browser.navigate.await_args.args[0].startswith("data:text/html;")
    assert b._browser.navigate.await_count == 1


def test_real_chromium_pauses_and_revalidates_current_document():
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
    import os
    from threading import Thread

    chrome = os.environ.get("CAPYLAB_TEST_BROWSER")
    if not chrome:
        pytest.skip("set CAPYLAB_TEST_BROWSER to a test Chromium")
    visits = []
    solved = False

    class Fixture(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path != "/test":
                self.send_error(404)
                return
            visits.append(self.path)
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            self.wfile.write(b'<p>Local proof 419</p>' if solved else b'<form id="challenge-form">LOCAL CHALLENGE</form>')

        def log_message(self, *_):
            pass

    async def verify(target):
        nonlocal solved
        b = BrowserSession(path=chrome)
        try:
            with pytest.raises(ManualInterruption) as stopped:
                await b.call("open_url", {"url": target})
            assert stopped.value.kind == "captcha" and visits == ["/test"]
            with pytest.raises(ManualInterruption, match="human verification"):
                await b.resume_interruption(stopped.value)
            assert visits == ["/test"]  # pressing continue never refreshes
            solved = True
            # This simulates the test operator navigating; no real CAPTCHA is solved.
            assert await b._browser.navigate(target) is None
            result = await b.resume_interruption(stopped.value)
            assert "Local proof 419" in result and "LOCAL CHALLENGE" not in result
            assert visits == ["/test", "/test"]
        finally:
            await b.close()

    with ThreadingHTTPServer(("127.0.0.1", 0), Fixture) as server:
        Thread(target=server.serve_forever, daemon=True).start()
        try:
            asyncio.run(verify(f"http://127.0.0.1:{server.server_port}/test"))
        finally:
            server.shutdown()


def test_visible_switch_reuses_only_owned_profile(monkeypatch, tmp_path):
    from capylab_browser_core import Browser

    b = Browser()
    profile = str(tmp_path / "owned")
    b.tmp = profile
    monkeypatch.setenv("DISPLAY", ":test")
    started = []

    async def closing():
        assert b.tmp is None and b.profile_dir == profile

    async def launching():
        assert b.headed and b.manual_control and b.profile_dir == profile
        started.append(True)

    b.close, b.launch = closing, launching
    asyncio.run(b.open_manual_window())
    assert b.profile_dir is None and b.tmp == profile and started == [True]


def test_visible_chromium_shows_one_local_diagnostic_without_retry():
    import os
    from pathlib import Path
    from threading import Thread
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

    if os.environ.get("CAPYLAB_TEST_VISIBLE_HANDOFF") != "1":
        pytest.skip("requires full Chrome and a display; CI runs via xvfb-run")
    visits = []

    class Site(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path != "/test":
                self.send_error(404)
                return
            visits.append(self.headers.get("Cookie", ""))
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            if len(visits) == 1:
                self.send_header("Set-Cookie", "profile-proof=419; Max-Age=120; Path=/")
            self.end_headers()
            self.wfile.write(b'<form id="challenge-form">Fixture verification</form>' if len(visits) == 1 else b'Fixture recovered')

        def log_message(self, *_):
            pass

    async def verify(target):
        b = BrowserSession()
        profile = None
        try:
            with pytest.raises(ManualInterruption) as stopped:
                await b.call("open_url", {"url": target})
            profile = Path(b._browser.user_data_dir)
            await b.show_interruption(stopped.value)
            assert b._browser.headed and b._browser.manual_control
            assert Path(b._browser.user_data_dir) == profile
            assert "--headless=new" not in b._browser.proc.args
            assert await b._browser.eval("document.title") == "CapyLab: human step"
            assert visits == [""]  # opening the window did not reissue the request
            assert await b._browser.eval("document.querySelector('a').href") == target
            with pytest.raises(BrowserActionError, match="original site"):
                await b.resume_interruption(stopped.value)
            assert visits == [""]
            # Simulate the fixture operator opening the link; no real verifier is used.
            assert await b._browser.navigate(target) is None
            assert "Fixture recovered" in await b.resume_interruption(stopped.value)
            assert visits == ["", "profile-proof=419"]
        finally:
            await b.close()
            if profile:
                assert not profile.exists()

    with ThreadingHTTPServer(("127.0.0.1", 0), Site) as server:
        Thread(target=server.serve_forever, daemon=True).start()
        try:
            asyncio.run(verify(f"http://127.0.0.1:{server.server_port}/test"))
        finally:
            server.shutdown()
