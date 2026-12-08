# CapyLab Setup

CapyLab connects to a model already running on your computer. It opens a local Chromium browser and lets the model use it through a browser-only interface. No MCP server, connector setup, or change to model weights is needed.

## Before you start

- Check `uv --version` and make sure Chrome, Chromium, Edge, or Brave is installed.
- Start your model's local runtime. Use an installed model; CapyLab does not pull model weights for you.
- Run the commands on the same computer as the model server. Supported local addresses use `127.0.0.1`, `localhost`, or `[::1]`.

## Ollama

With Ollama running and a model already installed, start CapyLab from PyPI:

```sh
uvx capylab
```

If you cloned the repository and want to run that checkout, use `uv run capylab` instead.

If Ollama has one installed model, CapyLab selects it automatically. If there are several, choose one at the prompt. Noninteractive runs with several models need an explicit selection. Use `ollama list` to check exact names, then pass `--model MODEL_NAME` or set the `CAPYLAB_MODEL` environment variable.

If Ollama has no installed models, install one separately before running CapyLab. CapyLab does not automatically download models or adapters.

## OpenAI-compatible local server

Start the server and use the exact model ID it exposes. For a server on port 8080:

```sh
uvx capylab --backend openai --base-url http://127.0.0.1:8080 --model MODEL_ID
```

If the server does not support JSON response mode, try `--plain-json`. A local endpoint alone does not guarantee that the model can follow the browser action format.

## Verify it works

The bare command opens a prompt. Type: `Open https://example.com/ and tell me the page heading.` The expected heading is **Example Domain**. A prompt alone only verifies the launcher; a correct response verifies the browser round trip for that model and task.

If the command is missing, install `uv` or reopen the terminal after installation. If the endpoint is unreachable, verify the server is running on the expected port. If the model is missing, double-check its exact name before choosing another or pulling any weights. For a supported browser the CLI cannot find, pass `--browser` with the executable path.
