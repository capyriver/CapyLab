# CapyLab for Codex and Claude Code

This skill connects the agent to a separate Chromium browser on the machine
where its terminal runs. The host model interprets observations; CapyLab does
not train it, install a local model, connect to MCP, or reuse your browser profile.

## Install both skills with one command

Run on the computer where you use Codex or Claude Code. The installer command
requires [uv](https://docs.astral.sh/uv/) and CapyLab 3.0.0.3 or later on PyPI:

```sh
uvx capylab --install-skill
```

If uv is still using an older release, use `uvx capylab@3.0.0.3 --install-skill`.
To test an unpublished local checkout, use `uv run capylab --install-skill`
and keep the checkout in place.

CapyLab installs into the user's Codex and Claude Code skills directories and
does not overwrite customized skills. The unchanged GitHub preview skill is
updated in place by the PyPI installer. Start a new local agent session if the
skill does not appear immediately.

To browse, install any one of Chrome, Edge, Brave, or Chromium if you do not
already have one. Try: **Use CapyLab to open https://example.com/ and tell me
its heading.** Expect “Example Domain.”

Codex can explicitly select `$capylab`; Claude Code can use `/capylab`. The
browser opens locally if the agent's terminal is local and can start Chromium.
This version reads pages and searches. It does not click, fill forms, handle
CAPTCHAs, or connect to a regular browser-only ChatGPT conversation by itself.
The user's cloud model may receive page excerpts. Use public pages only.
