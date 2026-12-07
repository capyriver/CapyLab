"""Read-only discovery for a selected local model endpoint."""
from __future__ import annotations

from urllib.parse import urlsplit, urlunsplit

import httpx


class ModelDiscoveryError(RuntimeError):
    """The selected model server's local model list could not be read."""


_ENDPOINTS = {
    "ollama": ("/api/chat", "/api/tags", "models", ("name", "model")),
    "openai": ("/v1/chat/completions", "/v1/models", "data", ("id",)),
}
_LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1"}


def _listed_name(entry: dict, fields: tuple[str, ...]) -> str | None:
    for field in fields:
        name = entry.get(field)
        if isinstance(name, str) and 0 < len(name) <= 512 and name.isprintable() and name == name.strip():
            return name
    return None


async def discover_models(chat_endpoint: str, backend: str) -> list[str]:
    """List model IDs at this backend's loopback address, without changing its state."""
    selected = _ENDPOINTS.get(backend)
    if selected is None:
        raise ModelDiscoveryError("Choose Ollama or an OpenAI-compatible local server.")
    chat_path, list_path, items_key, fields = selected
    try:
        parts = urlsplit(chat_endpoint)
        _ = parts.port
    except (TypeError, ValueError):
        raise ModelDiscoveryError("The model endpoint is not a valid loopback chat URL.") from None
    if (parts.scheme not in {"http", "https"} or parts.hostname not in _LOCAL_HOSTS or parts.path != chat_path
            or parts.username is not None or parts.password is not None or parts.query or parts.fragment):
        raise ModelDiscoveryError("The model endpoint is not a valid loopback chat URL.")
    endpoint = urlunsplit((parts.scheme, parts.netloc, list_path, "", ""))
    try:
        async with httpx.AsyncClient(timeout=5, trust_env=False, follow_redirects=False) as http:
            response = await http.get(endpoint)
            response.raise_for_status()
            payload = response.json()
    except httpx.HTTPStatusError as exc:
        raise ModelDiscoveryError(f"The local {backend} server could not list models (HTTP {exc.response.status_code}).") from None
    except httpx.RequestError:
        raise ModelDiscoveryError(f"Could not reach the local {backend} server. Start it and try again.") from None
    except ValueError:
        raise ModelDiscoveryError(f"The local {backend} server returned an invalid model list.") from None

    entries = payload.get(items_key) if isinstance(payload, dict) else None
    if not isinstance(entries, list):
        raise ModelDiscoveryError(f"The local {backend} server returned an invalid model list.")
    names: dict[str, None] = {}
    for entry in entries:
        if isinstance(entry, dict) and (name := _listed_name(entry, fields)) is not None:
            names[name] = None
    return list(names)
