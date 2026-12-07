"""Tests for explicit public search and temporary headless browser isolation."""
import asyncio
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import threading
from urllib.parse import parse_qs, urlsplit

import pytest

import capylab_agent as agent
import capylab_browser as transport
from capylab_browser_core import Browser, _http_json, find_browser


async def run_plan(task, first_action):
    calls = []

    async def complete(messages, available, observation):
        if not observation:
            return json.dumps(first_action)
        assert "web_search" not in available
        return '{"action":"answer","text":"Result"}'

    async def call(name, kwargs):
        calls.append((name, kwargs))
        return 'URL: https://example.test/'

    await agent.run_agent(task, complete, call)
    return calls


def test_explicit_search_permits_one_first_search():
    calls = asyncio.run(run_plan("Поищи документацию Python", {"action": "web_search", "query": "документация Python"}))
    assert calls == [("web_search", {"query": "документация Python"})]


@pytest.mark.parametrize("task", [
    "Explain the Pythagorean theorem.", "Search within https://example.com for a heading.",
    "Do not search the web.", "Не поищи в интернете, ответь по памяти.",
])
def test_other_tasks_cannot_start_public_search(task):
    with pytest.raises(agent.AgentError, match="unavailable"):
        asyncio.run(run_plan(task, {"action": "web_search", "query": "not requested"}))


@pytest.mark.parametrize("query", ["", " ", "\rprivate", "x" * 401, 12])
def test_bad_public_query_is_never_sent(query):
    with pytest.raises(ValueError):
        transport._action_parameters("web_search", {"query": query})


def test_background_search_does_not_touch_other_chromium_tabs(monkeypatch):
    chrome = os.environ.get("CAPYLAB_TEST_BROWSER") or (find_browser() if os.environ.get("CI") else None)
    if not chrome:
        pytest.skip("Requires a real Chromium executable")
    visits = []

    class Site(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def do_GET(self):
            path = urlsplit(self.path)
            if path.path == "/search":
                query = parse_qs(path.query)["q"][0]
                visits.append(query)
                if query == "verification":
                    body = '<title>Verify</title><form id="challenge-form">Verify</form>'
                elif query == "unknown":
                    body = '<title>Unexpected</title><a href="/elsewhere">Continue</a>'
                else:
                    body = '<title>Results</title><h1>Results</h1><a class="result__a" href="/result">Python docs</a>'
            else:
                body = "<title>Personal-like fixture</title><h1>Private fixture</h1>"
            status = {"rate limited": 429, "denied": 403, "unavailable": 503}.get(query, 200) if path.path == "/search" else 200
            self.send_response(status)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            self.wfile.write(body.encode())

    with ThreadingHTTPServer(("127.0.0.1", 0), Site) as site:
        threading.Thread(target=site.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{site.server_port}"
        monkeypatch.setattr(transport, "SEARCH_URL", base + "/search")

        async def verify():
            personal = Browser(headed=False, path=chrome)
            background = transport.BrowserSession(path=chrome)
            try:
                await personal.ensure()
                await personal.open_url(base + "/personal")
                personal_endpoint = f"http://127.0.0.1:{personal.port}/json/list"
                before = [t["url"] for t in _http_json(personal_endpoint) if t["type"] == "page"]
                results = await background.call("web_search", {"query": "python & docs"})
                assert "Python docs" in results and visits == ["python & docs"]
                scoped = background._browser
                assert not scoped.headed
                assert scoped.user_data_dir != personal.user_data_dir
                assert scoped.user_data_dir == scoped.tmp
                flags = scoped.proc.args
                assert "--headless=new" in flags
                assert f"--user-data-dir={scoped.tmp}" in flags
                after = [t["url"] for t in _http_json(personal_endpoint) if t["type"] == "page"]
                assert before == after == [base + "/personal"]
                with pytest.raises(transport.BrowserActionError, match="verification"):
                    await background.call("web_search", {"query": "verification"})
                assert visits == ["python & docs", "verification"]
                for query, error in [
                    ("rate limited", "HTTP 429"), ("denied", "HTTP 403"),
                    ("unavailable", "HTTP 503"), ("unknown", "not return recognizable results"),
                ]:
                    before = list(visits)
                    with pytest.raises(transport.BrowserActionError, match=error):
                        await background.call("web_search", {"query": query})
                    assert visits == [*before, query]
            finally:
                await background.close()
                await personal.close()

        try:
            asyncio.run(verify())
        finally:
            site.shutdown()
