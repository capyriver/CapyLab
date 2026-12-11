"""Direct, browser-only action transport for the CapyLab agent."""
from __future__ import annotations

from urllib.parse import urlencode, urlsplit

from capylab_browser_core import Browser, CDPError, clip, mask_secrets, normalize_url


SEARCH_URL = "https://html.duckduckgo.com/html/"
_SEARCH_STATE = r"""(() => {
    if (document.querySelector('#challenge-form,#anomaly-modal,.anomaly-modal,[id*="captcha"]')) return 'blocked';
    if (document.querySelector('a.result__a')) return 'results';
    if (document.querySelector('.no-results,.result--no-result')) return 'empty';
    return 'unknown';
})()"""


class BrowserActionError(RuntimeError):
    """The browser did not complete the requested action."""


_ACTION_FIELDS = {
    "open_url": {"url", "target_hint"},
    "web_search": {"query"},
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
    if name == "web_search":
        query = arguments.get("query")
        if not isinstance(query, str) or not query.strip() or len(query) > 400:
            raise ValueError("Search query must contain 1–400 characters")
        if any(ord(c) < 32 or ord(c) == 127 for c in query):
            raise ValueError("Search query contains control characters")
        return (query.strip(),)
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


def read_only_observation(observation: str) -> str:
    """Remove tool directions from snapshot metadata, not visible page text."""
    header, separator, body = observation.partition("\n--- TEXT ---\n")
    if not separator:
        return observation
    metadata_lines = ("Actions: click buttons/links;", "Exact target [1] is on screen.")
    header = "\n".join(line for line in header.splitlines() if not line.startswith(metadata_lines))
    text, marker, elements = body.rpartition("\n--- ELEMENTS (use the [id] with click/type_text) ---\n")
    if marker:
        body = text + "\n--- PAGE CONTROLS (read-only) ---\n" + elements
    return header + separator + body


class BrowserSession:
    """One temporary Chromium browser; no connector configuration or server process."""

    def __init__(self, path: str | None = None, *, show_browser: bool = False):
        self._browser = Browser(headed=show_browser, path=path, profile_dir=None)
        self._actions = {
            "open_url": self._browser.open_url,
            "web_search": self._search,
            "click": self._browser.click,
            "type_text": self._browser.type_text,
            "scroll": self._browser.scroll,
            "go_back": self._browser.go_back,
        }

    async def _search(self, query: str) -> str:
        # Use the normal public search page in the same private Chromium session.
        # No proxy, alternate route, challenge solving or retry.
        url = SEARCH_URL + "?" + urlencode({"q": query})
        observation = await self._browser.open_url(url)
        if observation.startswith(("Error:", "Warning:")):
            return observation
        if await self._browser.eval(_SEARCH_STATE) == "blocked":
            raise BrowserActionError("Search provider blocked this request or requires verification.")
        return observation

    async def close(self) -> None:
        await self._browser.close()

    async def call(self, name: str, arguments: dict) -> str:
        try:
            values = _action_parameters(name, arguments)
            if name in {"open_url", "web_search"}:
                started = await self._browser.ensure(restore_last_page=False)
                if started and self._browser.headed:
                    # Activate the dedicated tab; a window still in background
                    # on startup can discard its first native pointer event.
                    assert self._browser.cdp is not None
                    await self._browser.cdp.send("Page.bringToFront", timeout=3)
            elif not self._browser.alive():
                # Do not replay actions tied to a stale observation after a browser crash.
                raise ValueError("The browser session stopped; start a new task")
            observation = await self._actions[name](*values)
        except (ValueError, CDPError, ConnectionError, OSError, RuntimeError) as exc:
            detail = mask_secrets(str(exc))
            raise BrowserActionError(clip(detail, 400) or "The browser did not respond") from None
        if not observation or not observation.strip():
            raise BrowserActionError("The browser returned no observation")
        observation = clip(mask_secrets(observation), self._browser.max_chars)
        if observation.startswith(("Error:", "Warning:")):
            raise BrowserActionError(clip(observation.splitlines()[0], 400))
        return observation
