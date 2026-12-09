# CapyLab for Codex and Claude Code

This skill connects the agent to a separate Chromium browser on the machine
where its terminal runs. The host model interprets observations; CapyLab does
not train it, install a local model, connect to MCP, or reuse your browser profile.

From this CapyLab checkout, install the same skill for both hosts with one command:

```sh
uv run capylab --install-skill
```

Requires [uv](https://docs.astral.sh/uv/) and any one of Chrome, Edge, Brave, or
Chromium. Keep the checkout in place; the installed skill points to it. The
installer never replaces an existing skill. Start a new local session if a
running agent does not discover it. Try: **Use CapyLab to open https://example.com/
and tell me its heading.** Expect “Example Domain.”

Codex can explicitly select `$capylab`; Claude Code can use `/capylab`. The
browser opens locally if the agent's terminal is local and can start Chromium.
This version reads pages and searches. It does not click, fill forms, handle
CAPTCHAs, or connect to a regular browser-only ChatGPT conversation by itself.
The user's cloud model may receive page excerpts. Use public pages only.
