# Use a local model without native tool calling

`capylab agent` uses structured chat output to drive CapyLab's browser over MCP. The model picks one action; CapyLab validates it, executes it, and sends back the current page view. The runner is independent of model weights. Existing MCP clients and `capylab ui` do not change.

## Ollama

One-time setup: start Ollama and install the default Qwen model:

```sh
ollama pull qwen2.5:0.5b
```

Then start the agent and type your task when prompted:

```sh
uvx capylab agent
```

With a local development checkout use `uv run capylab agent`. An explicit task argument still works for scripts. Use `--model` or set `CAPYLAB_MODEL` to choose another installed model.

## Local OpenAI-compatible server (for example llama.cpp)

Start the model server, then supply the model ID it exposes:

```sh
capylab agent --backend openai --base-url http://127.0.0.1:8080 --model MODEL_ID 'Open https://example.com and tell me the heading'
```

If the server does not implement JSON schema response mode, add `--plain-json`. The model must then produce valid action JSON without constrained decoding. Add `--trace` to print tool names for troubleshooting. The model endpoint must be on loopback; a remote endpoint is not supported by this runner.

## Scope and limitations

Available actions are page navigation, clicking, filling/selecting fields, scrolling, using browser history, and replying. IDs must occur in the latest browser view. The runner never submits a form as part of typing; it has no connector calls or arbitrary code execution. It does not silently replay a failed action. Use a test profile or test site before entrusting any model with actions on a live site.

Compatibility does not guarantee accuracy. Some small models choose the wrong action or answer too soon, even when they emit valid JSON. The runner does not bundle any model or LoRA, and does not imply a benchmark score from a different model or setup.
