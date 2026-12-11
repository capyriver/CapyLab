"""Contract tests for the independent local-chat transport."""

import asyncio
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import io
import json
import os
import socket
from pathlib import Path
import subprocess
import sys
import threading

import pytest

from capylab_browser_core import find_browser
from capylab_stdio import MAX_INPUT, serve


ROOT = Path(__file__).resolve().parents[1]


def request(id_, method, params=None):
    return {"id": id_, "method": method, "params": {} if params is None else params}


def line(frame):
    return (json.dumps(frame, ensure_ascii=False) + "\n").encode()


def exchange(frames, factory):
    incoming = io.BytesIO(b"".join(frame if isinstance(frame, bytes) else line(frame) for frame in frames))
    outgoing = io.BytesIO()
    serve(incoming, outgoing, factory)
    return list(map(json.loads, outgoing.getvalue().splitlines()))


async def async_accept_url(*_):
    pass


class FakeSession:
    def __init__(self):
        self.events = []

    async def call(self, method, params):
        self.events.append((method, params))
        return {"open_url": "Observed from test", "scroll": "Lower down", "go_back": "First page"}[method]

    async def close(self):
        self.events.append("closed")


def test_keeps_one_headless_session_for_multiple_turns_and_resets_it(monkeypatch):
    monkeypatch.setattr("capylab_stdio._check_address", async_accept_url)
    instances = []

    def factory():
        instances.append(session := FakeSession())
        return session

    frames = exchange([
        request("a", "capabilities"),
        request("b", "open_url", {"url": "https://example.com"}),
        request("c", "scroll", {"direction": "down"}),
        request("d", "reset"),
        request("e", "go_back"),
        request("f", "open_url", {"url": "https://iana.org"}),
    ], factory)

    assert [r["id"] for r in frames] == list("abcdef")
    assert frames[0]["result"]["version"] == 1
    assert "type_text" not in frames[0]["result"]["methods"]
    assert frames[1] == {"id": "b", "ok": True, "result": {"observation": "Observed from test"}}
    assert frames[2]["result"]["observation"] == "Lower down"
    assert frames[4]["error"]["code"] == "no_browser"
    assert instances[0].events == [("open_url", {"url": "https://example.com"}), ("scroll", {"direction": "down"}), "closed"]
    assert instances[1].events == [("open_url", {"url": "https://iana.org"}), "closed"]


def test_rejects_bad_requests_before_starting_any_browser_and_recovers():
    def no_browser():
        pytest.fail("No browser should be started for invalid requests")

    frames = exchange([
        b"{garbled\n",
        b'{"id":"dupe","id":"other","method":"capabilities","params":{}}\n',
        b"\xff\n",
        request("a", "type_text", {"element_id": 1, "text": "move"}),
        request("b", "exec", {"command": "ignored"}),
        request("c", "open_url", {"url": "file:///test"}),
        request("d", "open_url", {"url": "https://a:b@example.com"}),
        request("e", "open_url", {"url": "https://example.com", "browser": "/x"}),
        request("f", "reset", {"a": 1}),
        request("g", "scroll", {"direction": "wrong"}),
        request("h", ["open_url"]),
        request("i", "capabilities"),
    ], no_browser)

    assert [r["error"]["code"] for r in frames[:-1]] == [
        "invalid_request", "invalid_request", "invalid_request", "unsupported_method", "unsupported_method",
        "invalid_params", "invalid_params", "invalid_params", "invalid_params", "invalid_params", "invalid_request",
    ]
    assert frames[-1]["ok"]


@pytest.mark.parametrize("host", [
    "localhost", "localhost.", "127.0.0.1", "127.1", "2130706433", "0x7f000001", "0177.1",
    "[::1]", "[::ffff:127.0.0.1]", "169.254.169.254", "192.168.1.1", "printer.local",
    "service.internal", "capylab.home.arpa", "127%2e0%2e0%2e1",
])
def test_direct_private_targets_never_start_browser(host):
    frames = exchange([request("a", "open_url", {"url": f"http://{host}/"})], lambda: pytest.fail("Started browser"))
    assert frames[0]["error"]["code"] == "invalid_params"


def test_rejects_names_with_private_dns_results(monkeypatch):
    async def lookup(self, hostname, port, **kwargs):
        assert hostname == "example.com"
        return [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("127.0.0.1", port))]

    monkeypatch.setattr(asyncio.BaseEventLoop, "getaddrinfo", lookup)
    frames = exchange([request("a", "open_url", {"url": "https://example.com/"})], lambda: pytest.fail("Started browser"))
    assert frames[0]["error"]["code"] == "invalid_params"


def test_observation_is_bounded_and_terminal_controls_are_removed(monkeypatch):
    monkeypatch.setattr("capylab_stdio._check_address", async_accept_url)

    class LongView(FakeSession):
        async def call(self, method, params):
            return "\x1b[31m\u202e" + "x" * 50_000

    frames = exchange([request("a", "open_url", {"url": "https://example.com"})], LongView)
    value = frames[0]["result"]["observation"]
    assert len(value) <= 6000
    assert "\x1b" not in value and "\u202e" not in value


def test_oversize_frame_closes_connection_without_processing_following_requests():
    def no_browser():
        pytest.fail("The oversized request must not launch anything")

    frames = exchange([b" " * (MAX_INPUT + 1) + b"\n", request("valid", "capabilities")], no_browser)
    assert len(frames) == 1
    assert frames[0]["error"]["code"] == "frame_too_large"


def test_bridge_is_a_subprocess_with_no_model_or_prompt_on_stdout():
    proc = subprocess.run(
        [sys.executable, "-c", "from capylab_cli import main; main()", "--stdio"],
        input=line(request("a", "capabilities")) + line(request("b", "reset")),
        cwd=ROOT, capture_output=True, timeout=15, check=False,
    )
    assert proc.returncode == 0, proc.stderr
    replies = list(map(json.loads, proc.stdout.splitlines()))
    assert [reply["id"] for reply in replies] == ["a", "b"]
    assert replies[0]["result"]["version"] == 1
    assert replies[1]["result"] == {}


def test_custom_terminal_client_uses_the_real_browser_in_multiple_turns(tmp_path):
    browser = os.environ.get("CAPYLAB_TEST_BROWSER") or (find_browser() if os.environ.get("CI") else None)
    if not browser:
        pytest.skip("Set CAPYLAB_TEST_BROWSER to a real Chromium executable")
    (tmp_path / "first.html").write_text("<title>Actual fixture one</title><p>First source text</p>", encoding="utf-8")
    (tmp_path / "second.html").write_text("<title>Actual fixture two</title><p>Second source text</p>", encoding="utf-8")
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=tmp_path))
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{server.server_port}"
    try:
        # The independent client launches CapyLab as a process and reads the evidence before the next turn.
        async def local_chat():
            proc = await asyncio.create_subprocess_exec(
                sys.executable, "-c", "from capylab_cli import main; main()", "--stdio", "--allow-loopback", "--browser", browser,
                cwd=ROOT, stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE,
            )
            assert proc.stdin and proc.stdout
            replies = []
            try:
                for frame in (
                    request("first", "open_url", {"url": f"{base}/first.html"}),
                    request("second", "open_url", {"url": f"{base}/second.html"}),
                    request("back", "go_back"),
                ):
                    proc.stdin.write(line(frame))
                    await proc.stdin.drain()
                    replies.append(json.loads(await asyncio.wait_for(proc.stdout.readline(), 60)))
                proc.stdin.close()
                await asyncio.wait_for(proc.wait(), 15)
                assert proc.returncode == 0
            finally:
                if proc.returncode is None:
                    proc.kill()
                    await proc.wait()
            return replies

        first, second, back = asyncio.run(local_chat())
        assert first["ok"], first
        assert second["ok"], second
        assert back["ok"], back
        assert "First source text" in first["result"]["observation"]
        assert "Second source text" in second["result"]["observation"]
        assert "First source text" in back["result"]["observation"]
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=3)


def test_fake_ip_requires_explicit_origin_and_other_internal_dns_stays_blocked(monkeypatch):
    from capylab_stdio import _check_address, _proxy_origin

    async def dns(loop, host, port, **kwargs):
        address = "192.168.1.1" if host == "private.example.net" else "198.18.0.10"
        return [(socket.AF_INET, socket.SOCK_STREAM, 0, "", (address, port))]

    monkeypatch.setattr(asyncio.BaseEventLoop, "getaddrinfo", dns)
    configured = frozenset({_proxy_origin("https://example.com"), _proxy_origin("https://private.example.net")})
    asyncio.run(_check_address("https://example.com/read", False, configured))
    for url, origins in (
        ("https://example.com/read", frozenset()),
        ("http://example.com/read", configured),
        ("https://example.com:8443/read", configured),
        ("https://other.example.net/read", configured),
        ("https://private.example.net/read", configured),
        ("https://198.18.0.10/read", configured),
    ):
        with pytest.raises(ValueError):
            asyncio.run(_check_address(url, False, origins))
