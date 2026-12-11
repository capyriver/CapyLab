"""Regressions for stale evidence and unresponsive browser transports."""
import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from capylab_browser import BrowserActionError, BrowserSession
from capylab_browser_core import CDP, CDPTimeout
from capylab_stdio import serve


def test_navigation_timeout_cannot_turn_previous_page_into_answer(monkeypatch):
    async def exercise():
        session = BrowserSession()
        browser = session._browser
        waiter = SimpleNamespace(cancel=lambda: None)

        async def send(method, *_args, **_kwargs):
            if method == "Page.navigate":
                raise CDPTimeout("simulated navigation acknowledgement timeout")
            return {}

        browser.cdp = SimpleNamespace(waiter=lambda *_args: waiter, send=send)
        monkeypatch.setattr(browser, "ensure", AsyncMock(return_value=False))
        monkeypatch.setattr(browser, "_settle", AsyncMock())
        monkeypatch.setattr(browser, "eval", AsyncMock(return_value="https://example.com/previous"))

        async def previous_snapshot(note="", **_kwargs):
            return (note + "\n" if note else "") + "URL: https://example.com/previous\nTitle: Old page"

        monkeypatch.setattr(browser, "snapshot", previous_snapshot)
        with pytest.raises(BrowserActionError, match="timed out") as err:
            await session.call("open_url", {"url":"https://example.com/new"})
        assert "Old page" not in str(err.value)
        assert browser.failed_url == "https://example.com/new"

    asyncio.run(exercise())


def test_cdp_timeout_includes_send_and_cleans_up_pending_request():
    async def exercise():
        class StalledSocket:
            async def send(self, _):
                await asyncio.Event().wait()

        cdp = object.__new__(CDP)
        cdp.closed = False
        cdp._id = 0
        cdp._pending = {}
        cdp.ws = StalledSocket()
        with pytest.raises(CDPTimeout):
            await asyncio.wait_for(cdp.send("Page.getFrameTree", timeout=0.01), 0.12)
        assert not cdp._pending

    asyncio.run(exercise())


def test_restart_for_explicit_navigation_does_not_reload_previous_page(monkeypatch):
    async def exercise():
        session = BrowserSession()
        b = session._browser
        b.launches = 1
        b.last_url = "https://example.com/old"
        monkeypatch.setattr(b, "alive", lambda: False)
        monkeypatch.setattr(b, "close", AsyncMock())
        monkeypatch.setattr(b, "launch", AsyncMock())
        navigation = AsyncMock(return_value=None)
        monkeypatch.setattr(b, "navigate", navigation)
        monkeypatch.setattr(b, "snapshot", AsyncMock(return_value="URL: https://example.com/new\nTitle: New page"))
        assert "New page" in await session.call("open_url", {"url":"https://example.com/new"})
        navigation.assert_awaited_once_with("https://example.com/new")

    asyncio.run(exercise())


def test_stdio_evidence_does_not_suggest_unsupported_clicks_or_hide_page_text():
    import io
    import json

    class Fixture:
        async def call(self, *_):
            return ("URL: https://example.com/\nTitle: Test page\n"
                    "Actions: click buttons/links; type_text for fields/selects. Use an ID from this view.\n"
                    "--- TEXT ---\nThe page itself discusses click buttons.\n"
                    "--- ELEMENTS (use the [id] with click/type_text) ---\n[1] link \"Next\"")

        async def close(self):
            pass

    src = io.BytesIO(b'{"id":"a","method":"open_url","params":{"url":"http://127.0.0.1:8080/"}}\n')
    dst = io.BytesIO()
    serve(src,dst,Fixture,allow_loopback=True)
    view = json.loads(dst.getvalue())["result"]["observation"]
    assert "Actions: click" not in view
    assert "use the [id] with click/type_text" not in view
    assert "The page itself discusses click buttons." in view
