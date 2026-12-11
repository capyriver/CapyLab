"""Model-independent, opt-in browser evidence over private stdin/stdout pipes.

The caller supplies requests; there is no listener, shell, or model connection.
"""
from __future__ import annotations

import argparse
import asyncio
from collections.abc import Callable
import contextlib
import ipaddress
import json
import re
import socket
import sys
from typing import BinaryIO
import unicodedata
from urllib.parse import urlsplit

from capylab_browser import BrowserActionError, BrowserSession, _action_parameters, read_only_observation

VERSION = 1
MAX_INPUT = 8192
MAX_OBSERVATION = 6000
ACTIONS = frozenset({"open_url", "web_search", "scroll", "go_back"})
METHODS = ACTIONS | {"capabilities", "reset"}
NO_ARGUMENTS = frozenset({"capabilities", "reset"})
ID = re.compile(r"[ -~]{1,64}\Z")
LABEL = re.compile(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\Z")
PROXY_FAKE_POOL = ipaddress.ip_network("198.18.0.0/15")
PRIVATE_SUFFIXES = (".local", ".localhost", ".internal", ".test", ".invalid", ".home.arpa", ".onion")


def _safe_text(value: str, limit: int) -> str:
    return "".join(ch for ch in value[:limit] if ch in "\n\t" or unicodedata.category(ch) not in {"Cc", "Cf", "Cs"})



def _unique_pairs(pairs: list[tuple]) -> dict:
    result: dict = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate field")
        result[key] = value
    return result


def _invalid_constant(_: str) -> None:
    raise ValueError("Invalid JSON number")


def _error(request_id: str | None, code: str, message: str) -> dict:
    return {"id": request_id, "ok": False, "error": {"code": code, "message": message}}


def _success(request_id: str, result: dict) -> dict:
    return {"id": request_id, "ok": True, "result": result}


def _as_address(host: str) -> ipaddress.IPv4Address | ipaddress.IPv6Address | None:
    try:
        address = ipaddress.ip_address(host)
    except ValueError:
        return None
    if isinstance(address, ipaddress.IPv6Address) and address.ipv4_mapped:
        return address.ipv4_mapped
    return address


def _public_address(address: ipaddress.IPv4Address | ipaddress.IPv6Address) -> bool:
    return address.is_global and not (address.is_multicast or address.is_reserved)


def _proxy_origin(value: str) -> tuple[str, str, int]:
    """Parse an explicit launch-time HTTPS origin; never accept IP literals or a wildcard."""
    try:
        parts = urlsplit(value)
        host = (parts.hostname or "").rstrip(".").encode("idna").decode("ascii").lower()
        labels = host.split(".")
        if (parts.scheme != "https" or parts.username is not None or parts.password is not None
                or parts.path not in {"", "/"} or parts.query or parts.fragment
                or not all(LABEL.fullmatch(label) for label in labels) or len(labels) < 2
                or _as_address(host) is not None or host.endswith(PRIVATE_SUFFIXES)
                or re.fullmatch(r"(?:[0-9]+|0x[0-9a-f]+)", labels[-1])
                or any(ord(char) <= 32 or ord(char) == 127 for char in value) or "\\" in value):
            raise ValueError
        return parts.scheme, host, parts.port or 443
    except (ValueError, UnicodeError):
        raise argparse.ArgumentTypeError("expected an exact public HTTPS origin, with no path or credentials") from None


async def _check_address(
    url: str, allow_loopback: bool, proxy_origins: frozenset[tuple[str, str, int]] = frozenset(),
) -> None:
    """Check explicit targets; this isn't a browser-level egress or redirects policy."""
    if len(url) > 2048 or any(ord(char) <= 32 or ord(char) == 127 for char in url) or "\\" in url:
        raise ValueError("Expected an HTTP(S) URL of at most 2048 characters without whitespace or backslashes")
    parts = urlsplit(url)
    host = (parts.hostname or "").rstrip(".")
    if "%" in host:
        raise ValueError("Encoded hosts and scoped IP addresses are not allowed")
    host = host.encode("idna").decode("ascii").lower()
    port = parts.port or (443 if parts.scheme == "https" else 80)
    if host in {"localhost", "127.0.0.1", "::1"} and allow_loopback:
        return
    address = _as_address(host)
    if address is not None:
        if not _public_address(address):
            raise ValueError("Private and special-use IP addresses are disabled")
        return
    labels = host.split(".")
    if (len(labels) < 2 or len(host) > 253 or not all(LABEL.fullmatch(label) for label in labels)
            or host.endswith(PRIVATE_SUFFIXES) or re.fullmatch(r"(?:[0-9]+|0x[0-9a-f]+)", labels[-1])):
        raise ValueError("Expected a public hostname")
    try:
        records = await asyncio.wait_for(
            asyncio.get_running_loop().getaddrinfo(host, port, type=socket.SOCK_STREAM), 5,
        )
    except (socket.gaierror, TimeoutError, asyncio.TimeoutError):
        raise ValueError("Could not resolve the public hostname") from None
    addresses = [_as_address(record[4][0]) for record in records]
    if (parts.scheme, host, port) in proxy_origins and addresses and all(
        isinstance(address, ipaddress.IPv4Address) and address in PROXY_FAKE_POOL for address in addresses
    ):
        return
    if not addresses or any(address is None or not _public_address(address) for address in addresses):
        raise ValueError("The hostname resolves to a private or special-use address")


class _Bridge:
    def __init__(self, factory: Callable[[], BrowserSession], allow_loopback: bool,
                 proxy_origins: frozenset[tuple[str, str, int]]):
        self.factory = factory
        self.allow_loopback = allow_loopback
        self.proxy_origins = proxy_origins
        self.session: BrowserSession | None = None

    async def close(self) -> None:
        session, self.session = self.session, None
        if session is not None:
            await session.close()

    async def dispatch(self, frame: bytes) -> dict:
        try:
            request = json.loads(frame.decode("utf-8"), object_pairs_hook=_unique_pairs, parse_constant=_invalid_constant)
        except (UnicodeError, ValueError, RecursionError):
            return _error(None, "invalid_request", "Expected one UTF-8 JSON object")
        request_id = request.get("id") if isinstance(request, dict) else None
        if not isinstance(request_id, str) or not ID.fullmatch(request_id):
            return _error(None, "invalid_request", "Expected a printable ASCII id of 1–64 characters")
        if (set(request) != {"id", "method", "params"} or not isinstance(request.get("method"), str)
                or not isinstance(request.get("params"), dict)):
            return _error(request_id, "invalid_request", "Expected only id, method and params")
        method, params = request["method"], request["params"]
        if method not in METHODS:
            return _error(request_id, "unsupported_method", "Unknown method; call capabilities for the list")
        if method in NO_ARGUMENTS and params:
            return _error(request_id, "invalid_params", "This method does not accept parameters")
        if method == "capabilities":
            return _success(request_id, {"version": VERSION, "methods": sorted(METHODS), "max_input_bytes": MAX_INPUT,
                                         "max_observation_chars": MAX_OBSERVATION})
        if method == "reset":
            await self.close()
            return _success(request_id, {})

        try:
            _action_parameters(method, params)
            if method == "open_url":
                await _check_address(params["url"], self.allow_loopback, self.proxy_origins)
        except (ValueError, UnicodeError) as exc:
            return _error(request_id, "invalid_params", _safe_text(str(exc), 300))
        if self.session is None:
            if method not in {"open_url", "web_search"}:
                return _error(request_id, "no_browser", "Open a URL or run a search before using this action")
            self.session = self.factory()
        try:
            observation = await asyncio.wait_for(self.session.call(method, params), 60)
        except (TimeoutError, asyncio.TimeoutError):
            await self.close()
            return _error(request_id, "timeout", "The browser timed out; its session was reset")
        except BrowserActionError as exc:
            return _error(request_id, "browser_error", _safe_text(str(exc), 400))
        return _success(request_id, {"observation": _safe_text(read_only_observation(observation), MAX_OBSERVATION)})


def serve(
    source: BinaryIO, sink: BinaryIO, factory: Callable[[], BrowserSession], *, allow_loopback: bool = False,
    proxy_origins: frozenset[tuple[str, str, int]] = frozenset(),
) -> None:
    """Handle sequential requests; EOF or an oversized frame closes the browser."""
    bridge = _Bridge(factory, allow_loopback, proxy_origins)
    loop = asyncio.new_event_loop()
    try:
        while frame := source.readline(MAX_INPUT + 1):
            oversized = len(frame) > MAX_INPUT
            response = (_error(None, "frame_too_large", "Request exceeded the byte limit; connection closed")
                        if oversized else loop.run_until_complete(bridge.dispatch(frame)))
            sink.write((json.dumps(response, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8"))
            sink.flush()
            if oversized:
                break
    finally:
        try:
            loop.run_until_complete(bridge.close())
            loop.run_until_complete(loop.shutdown_asyncgens())
        finally:
            loop.close()


def main(argv: list[str]) -> None:
    parser = argparse.ArgumentParser(prog="capylab --stdio", description="Read browser evidence via JSON lines on stdin/stdout.")
    parser.add_argument("--browser", metavar="PATH", help="Chromium-compatible executable path")
    parser.add_argument("--allow-loopback", action="store_true", help="allow explicit loopback development URLs")
    parser.add_argument("--proxy-origin", action="append", type=_proxy_origin, default=[], metavar="HTTPS_ORIGIN",
                        help="allow this exact origin when a trusted local proxy returns fake-IP DNS")
    args = parser.parse_args(argv)
    with contextlib.suppress(BrokenPipeError):
        serve(sys.stdin.buffer, sys.stdout.buffer, lambda: BrowserSession(args.browser, show_browser=False),
              allow_loopback=args.allow_loopback, proxy_origins=frozenset(args.proxy_origin))
