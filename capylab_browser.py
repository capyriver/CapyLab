"""Direct, browser-only action transport for the CapyLab agent."""
from __future__ import annotations

from html import escape
import re
from urllib.parse import quote, urlencode, urlsplit

from capylab_browser_core import Browser, CDPError, clip, mask_secrets, normalize_url


SEARCH_URL = "https://html.duckduckgo.com/html/"
_PAGE_STATE = r"""(() => {
    const status = performance.getEntriesByType('navigation')[0]?.responseStatus || 0;
    const captcha = Boolean(document.querySelector(
        '#challenge-form,#anomaly-modal,.anomaly-modal,#cf-challenge-running,' +
        '#challenge-running,#cf-please-wait,form#captcha-form,[data-sitekey],.g-recaptcha,.h-captcha,.cf-turnstile'
    ));
    const state = document.querySelector('a.result__a') ? 'results' :
        (document.querySelector('.no-results,.result--no-result') ? 'empty' : 'unknown');
    return {status, captcha, state, url: location.href, ready: document.readyState};
})()"""


class BrowserActionError(RuntimeError):
    """The browser did not complete the requested action."""


class ManualInterruption(BrowserActionError):
    def __init__(self, kind: str, message: str, url: str, *, search: bool = False):
        super().__init__(message)
        self.kind, self.url, self.search = kind, url, search

    @property
    def resumable(self) -> bool:
        return self.kind in {"captcha", "network", "unexpected_search"}


def _origin(raw: str) -> tuple | None:
    try:
        u = urlsplit(raw)
        if u.scheme in {"http", "https"} and u.hostname and u.username is None and u.password is None:
            return u.scheme, u.hostname, u.port or (443 if u.scheme == "https" else 80)
    except ValueError:
        pass
    return None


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


class BrowserSession:
    """One temporary Chromium browser; no connector configuration or server process."""

    def __init__(self, path: str | None = None):
        self._browser = Browser(headed=False, path=path, profile_dir=None)
        self._actions = {
            "open_url": self._browser.open_url,
            "web_search": self._search,
            "click": self._browser.click,
            "type_text": self._browser.type_text,
            "scroll": self._browser.scroll,
            "go_back": self._browser.go_back,
        }

    async def _page_status(self) -> dict:
        info = await self._browser.eval(_PAGE_STATE)
        return info if isinstance(info, dict) else {}

    def _check(self, info: dict, url: str, search: bool) -> None:
        status = info.get("status", 0)
        if status == 429:
            raise ManualInterruption("rate_limit", "Search provider rate-limited the request (HTTP 429).", url, search=search)
        if info.get("captcha") is True:
            raise ManualInterruption("captcha", "Site requires human verification.", url, search=search)
        if status in {401, 403, 407, 451}:
            raise ManualInterruption("access_denied", f"Site denied access (HTTP {status}).", url, search=search)
        if isinstance(status, int) and status >= 400:
            raise ManualInterruption("http_error", f"Site returned HTTP {status}.", url, search=search)
        if search and info.get("state") not in {"results", "empty"}:
            raise ManualInterruption("unexpected_search", "Search provider did not return recognizable results.", url, search=True)

    async def _search(self, query: str) -> str:
        # One public query only. No proxy, alternate route, CAPTCHA solving or automatic retry.
        url = SEARCH_URL + "?" + urlencode({"q": query})
        observation = await self._browser.open_url(url)
        await self._inspect(observation, url, search=True)
        return observation

    async def _inspect(self, observation: str, url: str, *, search: bool = False) -> None:
        if observation.startswith("Error: could not load"):
            match = re.search(r"net::[A-Z_]+", observation)
            reason = f" ({match[0]})" if match else ""
            raise ManualInterruption("network", f"Browser could not load the page{reason}.", url, search=search)
        if observation.startswith(("Error:", "Warning:")):
            return
        info = await self._page_status()
        actual_url = info.get("url", "")
        self._check(info, actual_url if _origin(actual_url) else url, search)

    async def show_interruption(self, issue: ManualInterruption) -> None:
        if not _origin(issue.url):
            raise BrowserActionError("No safe HTTP(S) page is available for manual recovery.")
        was_headed = self._browser.headed and self._browser.alive()
        await self._browser.open_manual_window()
        if not was_headed or not issue.resumable:
            # Do not generate any site requests on switching to the human window.
            # The operator explicitly opens the link in this tab, if appropriate.
            link = (f'<p><a rel="noreferrer" href="{escape(issue.url, quote=True)}">Open the page manually</a></p>'
                    if issue.resumable else '<p>Automatic browsing stopped. Follow the site rules and try another time.</p>')
            panel = '<meta charset="utf-8"><title>CapyLab: human step</title><h1>CapyLab paused</h1><p>' + escape(str(issue)) + '</p>' + link
            error = await self._browser.navigate("data:text/html;charset=utf-8," + quote(panel))
            if error:
                raise BrowserActionError("Could not display the CapyLab diagnostic page.")

    async def resume_interruption(self, issue: ManualInterruption) -> str:
        if not issue.resumable or not self._browser.alive():
            raise BrowserActionError("This interruption cannot be resumed.")
        info = await self._page_status()
        url = info.get("url", "")
        if not _origin(url) or _origin(url) != _origin(issue.url) or info.get("ready") != "complete":
            raise BrowserActionError("Return to the original site in the CapyLab tab and wait for it to load.")
        if urlsplit(url).path != urlsplit(issue.url).path:
            raise BrowserActionError("Return to the interrupted page before continuing.")
        if urlsplit(url).query != urlsplit(issue.url).query:
            raise BrowserActionError("Return to the interrupted query or page before continuing.")
        if not isinstance(info.get("status"), int) or not 200 <= info["status"] < 300:
            self._check(info, url, issue.search)
            raise BrowserActionError("The page did not confirm a successful HTTP response.")
        self._check(info, url, issue.search)
        observation = await self._browser.snapshot()
        observed_url = re.search(r"^URL: (.+)$", observation.split("\n--- TEXT ---\n", 1)[0], re.M)
        if observation.startswith(("Error:", "Warning:")) or not observed_url or observed_url[1] != url:
            raise BrowserActionError("Browser evidence changed while checking the interrupted page.")
        # Revalidate after taking the snapshot before making it available to the model.
        if await self._page_status() != info:
            raise BrowserActionError("The page changed while being checked. Wait for it to finish loading.")
        self._browser.manual_control = False
        return clip(mask_secrets(observation), self._browser.max_chars)

    async def close(self) -> None:
        await self._browser.close()

    async def call(self, name: str, arguments: dict) -> str:
        try:
            values = _action_parameters(name, arguments)
            if name in {"open_url", "web_search"}:
                await self._browser.ensure()
            elif not self._browser.alive():
                # Do not replay actions tied to a stale observation after a browser crash.
                raise ValueError("The browser session stopped; start a new task")
            observation = await self._actions[name](*values)
            if name != "web_search":
                await self._inspect(observation, values[0] if name == "open_url" else self._browser.last_url or "")
        except ManualInterruption:
            raise
        except (ValueError, CDPError, ConnectionError, OSError, RuntimeError) as exc:
            detail = mask_secrets(str(exc))
            raise BrowserActionError(clip(detail, 400) or "The browser did not respond") from None
        if not observation:
            raise BrowserActionError("The browser returned no observation")
        observation = clip(mask_secrets(observation), self._browser.max_chars)
        if observation.startswith(("Error:", "Warning:")):
            raise BrowserActionError(clip(observation.splitlines()[0], 400))
        return observation
