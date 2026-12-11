# Install CapyLab for a local model

Use this checklist when the user asks you to connect a local model to CapyLab. CapyLab gives the model a local Chromium browser. It does not install anything into the model, change its weights, or need an MCP server or connectors.

1. Work in a terminal **on the computer running the model**. If your terminal is elsewhere, say so and provide the commands in [the setup guide](docs/capylab-setup.md). Do not try to make the user's model server public.
2. Check `uv --version` and that Chrome, Chromium, Edge, or Brave is installed. If either is missing, ask before installing it. Reuse an existing model; ask before pulling or downloading a model.
3. Identify the runtime and address. The default is Ollama on loopback. CapyLab automatically uses the only installed Ollama model; with several it offers an interactive choice. When scripting with several models, pass the intended exact name via `--model` or `CAPYLAB_MODEL`. Use `ollama list` to check installed models. For OpenAI-compatible runtimes, pass `--backend openai`, the local `--base-url`, and the exact `--model` shown by the runtime. Do not download weights as part of this setup or attach an unverified adapter.
4. For this checkout, verify the CLI with `uv run capylab --help` and run the matching command in [the setup guide](docs/capylab-setup.md). Use `uvx capylab` only after verifying that browser-only CapyLab 3.0.0 (or a newer browser-only release) is published on PyPI; an older package may launch something different.
5. Check the browser using a harmless, read-only page and confirm the model's answer against the actual page. Report the model and command you verified. If you only reached a prompt or a setup check, report that rather than claiming the browser test passed.

For a custom local chat, implement the subprocess protocol in [Custom local chats](docs/custom-local-chats.md). The app keeps its own model and history. Do not silently attach to processes or intercept conversation data.
