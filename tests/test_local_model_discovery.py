"""Integration and agent-selection tests for read-only local model discovery."""

import asyncio
import builtins
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import threading
from types import SimpleNamespace

import pytest

import capylab_agent
from capylab_models import ModelDiscoveryError, discover_models


@pytest.fixture
def model_server():
    """A real loopback endpoint with configurable JSON responses and redirects."""
    routes = {}
    seen = []

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            seen.append(self.path)
            status, headers, payload = routes.get(self.path, (404, {}, {}))
            body = json.dumps(payload).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            for key, value in headers.items():
                self.send_header(key, value)
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *_):
            pass

    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        origin = f"http://127.0.0.1:{server.server_port}"
        try:
            yield SimpleNamespace(origin=origin, routes=routes, seen=seen)
        finally:
            server.shutdown()
            thread.join()


@pytest.mark.parametrize(
    "backend, chat_path, list_path, payload, expected",
    [
        (
            "ollama", "/api/chat", "/api/tags",
            {"models": [{"name": "qwen:0.5b"}, {"model": "gemma:2b"},
                        {"name": "qwen:0.5b"}, {"name": "unsafe\nlabel"}, {}, "junk"]},
            ["qwen:0.5b", "gemma:2b"],
        ),
        (
            "openai", "/v1/chat/completions", "/v1/models",
            {"data": [{"id": "local-model"}, {"id": "model/quant"}, {"id": "local-model"},
                      {"id": " padded "}, {"id": "x" * 513}, None]},
            ["local-model", "model/quant"],
        ),
    ],
)
def test_supported_backends_read_only_model_listing(model_server, backend, chat_path, list_path, payload, expected):
    model_server.routes[list_path] = (200, {}, payload)
    result = asyncio.run(discover_models(model_server.origin + chat_path, backend))
    assert result == expected
    assert model_server.seen == [list_path]


def test_model_discovery_never_follows_redirects(model_server):
    model_server.routes["/api/tags"] = (302, {"Location": model_server.origin + "/redirect-target"}, {})
    model_server.routes["/redirect-target"] = (200, {}, {"models": [{"name": "must-not-read"}]})
    with pytest.raises(ModelDiscoveryError, match="HTTP 302"):
        asyncio.run(discover_models(model_server.origin + "/api/chat", "ollama"))
    assert model_server.seen == ["/api/tags"]


@pytest.mark.parametrize("endpoint", [
    "https://example.com/api/chat",
    "http://127.0.0.1:99/another-path",
    "http://user@127.0.0.1:99/api/chat",
    "http://127.0.0.1:99/api/chat?redirect=example.com",
])
def test_bad_endpoint_rejected_before_http_client(monkeypatch, endpoint):
    def no_client(*args, **kwargs):
        pytest.fail("Invalid or non-loopback endpoint must not reach the HTTP client")

    monkeypatch.setattr("capylab_models.httpx.AsyncClient", no_client)
    with pytest.raises(ModelDiscoveryError, match="loopback"):
        asyncio.run(discover_models(endpoint, "ollama"))


def test_resolve_model_uses_only_installed_model(model_server):
    model_server.routes["/api/tags"] = (200, {}, {"models": [{"name": "only-installed-model"}]})
    args = SimpleNamespace(backend="ollama", model=None)
    assert asyncio.run(capylab_agent.resolve_model(args, model_server.origin + "/api/chat")) == "only-installed-model"
    assert model_server.seen == ["/api/tags"]


def test_explicit_model_skips_discovery(monkeypatch):
    async def no_discovery(*_):
        pytest.fail("Explicit model ID must avoid model discovery")

    monkeypatch.setattr(capylab_agent, "discover_models", no_discovery)
    assert asyncio.run(capylab_agent.resolve_model(
        SimpleNamespace(backend="openai", model="selected-by-owner"), "http://localhost:9000/v1/chat/completions",
    )) == "selected-by-owner"


def test_noninteractive_ambiguity_fails_without_reading_stdin(monkeypatch):
    async def discover(*_):
        return ["one", "two"]

    def no_input(_):
        pytest.fail("Piped launch must not ask the user to select a model")

    monkeypatch.setattr(capylab_agent, "discover_models", discover)
    monkeypatch.setattr(capylab_agent.sys, "stdin", SimpleNamespace(isatty=lambda: False))
    monkeypatch.setattr(builtins, "input", no_input)
    with pytest.raises(capylab_agent.AgentError, match="--model or CAPYLAB_MODEL"):
        asyncio.run(capylab_agent.resolve_model(SimpleNamespace(backend="ollama", model=None), "unused"))


def test_interactive_ambiguity_prompts_then_selects(monkeypatch, capsys):
    async def discover(*_):
        return ["first-model", "chosen-model"]

    monkeypatch.setattr(capylab_agent, "discover_models", discover)
    monkeypatch.setattr(capylab_agent.sys, "stdin", SimpleNamespace(isatty=lambda: True))
    monkeypatch.setattr(builtins, "input", lambda prompt: "2")
    result = asyncio.run(capylab_agent.resolve_model(SimpleNamespace(backend="ollama", model=None), "unused"))
    assert result == "chosen-model"
    assert "1. first-model" in capsys.readouterr().err
