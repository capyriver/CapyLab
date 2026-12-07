# Install CapyLab for a local model

Use this checklist when the user asks you to connect a local model to CapyLab. CapyLab gives the model a local Chromium browser. It does not install anything into the model, change its weights, or need an MCP server or connectors.

1. Work in a terminal **on the computer running the model**. If your terminal is elsewhere, say so and provide the commands in [the setup guide](docs/browser-only.md). Do not try to make the user's model server public.
2. Check `uv --version` and that Chrome, Chromium, Edge, or Brave is installed. If either is missing, ask before installing it. Reuse an existing model; ask before pulling or downloading a model.
3. Identify the runtime, address, and exact model name. For Ollama, `ollama list` shows installed names. For an OpenAI-compatible runtime, check its local `/v1/models` endpoint or the runtime's model list. Ask only if you cannot identify the intended model from what the user gave you and what the terminal can verify.
4. For this checkout, verify the CLI with `uv run capylab --help` and run the matching command in [the setup guide](docs/browser-only.md). Use `uvx capylab` only after verifying that the browser-only build is published on PyPI; an older package may launch something different.
5. Check the browser using a harmless, read-only page and confirm the model's answer against the actual page. Report the model and command you verified. If you only reached a prompt or a setup check, report that rather than claiming the browser test passed.
