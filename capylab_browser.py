"""Direct, browser-only action transport for the CapyLab agent."""
from __future__ import annotations

from urllib.parse import urlsplit

from capylab_browser_core import Browser, CDPError, clip, mask_secrets, normalize_url


class BrowserActionError(RuntimeError):
    """The browser did not complete the requested action."""


_ACTION_FIELDS = {
    "open_url": {"url", "target_hint"},
    "click": {"element_id"},
    "type_text": {"element_id", "text", "submit"},
    "scroll": {"direction"},
    "go_back": set(),
}


def _action_parameters(name: str, arguments: dict) -> tuple:
    if name not in _ACTION_FIELDS:
        raise ValueError("Unsupported browser action")
    if not isinstance(arguments, dict) or arguments.keys() - _ACTION_FIELDS[name]:
        raise ValueError("Unsupported browser action parameters")
    if name == "open_url":
        raw_url = arguments.get("url")
        if not isinstance(raw_url, str) or any(c in raw_url for c in "\r\n\t\x00"):
            raise ValueError("Expected an HTTP(S) URL")
        url = urlsplit(raw_url)
        if url.scheme not in {"http", "https"} or url.username is not None or url.password is not None:
            raise ValueError("Expected an HTTP(S) URL without embedded credentials")
        hint = arguments.get("target_hint")
        if hint is not None and (not isinstance(hint, str) or len(hint) > 120):
            raise ValueError("The browser control hint must be at most 120 characters")
        return normalize_url(raw_url, allow_files=False), hint.strip() if hint is not None else None
    if name == "click" or name == "type_text":
        element_id = arguments.get("element_id")
        if type(element_id) is not int or element_id < 1:
            raise ValueError("Expected a visible browser element ID")
        if name == "click":
            return (element_id,)
        s = arguments.get("text")
        if not isinstance(s, str) or len(s) > 20_000:
            raise ValueError("Text must be a string of at most 20,000 characters")
        if arguments.get("submit", False) is not False:
            raise ValueError("Submitting from a text action is disabled")
        return element_id, s.replace("\r\n", "\n"), False
    if name == "scroll":
        direction = arguments.get("direction")
        if direction not in ("down", "up", "top", "bottom"):
            raise ValueError("Expected down, up, top, or bottom")
        return (direction,)
    return ()


class BrowserSession:
    """One temporary Chromium browser; no connector configuration or server process."""

    def __init__(self, path: str | None = None):
        self._browser = Browser(path=path)
        self._actions = {
            "open_url": self._browser.open_url,
            "click": self._browser.click,
            "type_text": self._browser.type_text,
            "scroll": self._browser.scroll,
            "go_back": self._browser.go_back,
        }

    async def close(self) -> None:
        await self._browser.close()

    async def call(self, name: str, arguments: dict) -> str:
        try:
            values = _action_parameters(name, arguments)
            if name == "open_url":
                await self._browser.ensure()
            elif not self._browser.alive():
                # Do not replay actions tied to a stale observation after a browser crash.
                raise ValueError("The browser session stopped; start a new task")
            observation = await self._actions[name](*values)
        except (ValueError, CDPError, ConnectionError, OSError, RuntimeError) as exc:
            detail = mask_secrets(str(exc))
            raise BrowserActionError(clip(detail, 400) or "The browser did not respond") from None
        if not observation:
            raise BrowserActionError("The browser returned no observation")
        observation = clip(mask_secrets(observation), self._browser.max_chars)
        if observation.startswith(("Error:", "Warning:")):
            raise BrowserActionError(clip(observation.splitlines()[0], 400))
        return observation
