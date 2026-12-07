# CapyLab

**Give a local chat model a real browser.** CapyLab talks to an existing local model and drives a separate Chromium browser directly. No MCP server, connectors, or model fine-tuning.

## Run

With [uv](https://docs.astral.sh/uv/), Chrome/Chromium/Edge/Brave, and Ollama already set up, run:

```sh
uvx capylab
```

This short command requires **CapyLab 3.0 or later** on PyPI. From this checkout, use `uv run capylab` instead. Type a task at the prompt, for example: `Open https://example.com/ and tell me the page heading.`

CapyLab discovers installed models in Ollama. It uses the only model automatically, or asks you to choose if several are available. Set `CAPYLAB_MODEL` or pass `--model MODEL_NAME` to use an existing model without a selection prompt. For a local OpenAI-compatible server use `--backend openai --base-url http://127.0.0.1:8080 --model MODEL_ID`. CapyLab does not download the model for you.

- [Setup and troubleshooting](https://github.com/capyriver/CapyLab/blob/main/docs/browser-only.md)
- [Install CapyLab for a local model from a coding assistant](https://github.com/capyriver/CapyLab/blob/main/AGENTS.md)

## Для ChatGPT и Codex

Когда у помощника есть доступ к терминалу **на компьютере с моделью**, можно написать: «Вот моя локальная модель. Открой репозиторий CapyLab, прочитай [AGENTS.md](https://github.com/capyriver/CapyLab/blob/main/AGENTS.md), подключи модель и проверь чтение заголовка страницы». Если терминал работает на другой машине, помощник не сможет подключиться к твоему локальному серверу напрямую.

## Background search (3.0.0.1)

Try: “Search the web for the official Python documentation.” CapyLab opens public DuckDuckGo
results in its own headless Chromium session. Nothing is opened in your personal Chrome or Edge
tabs; your regular profile and history are not used. The search provider receives the query.
This does not hide the browser process or its network traffic.

## Scope

The model can open a page, read the current view, click a control, fill/select a field, scroll, and go back. The runner validates action names and current control IDs, does not submit as part of typing, and uses a temporary browser profile. Model results still vary; verify before relying on an action on a real site.

If you depend on the legacy MCP server or its control panel, [CapyLab 2.0.0](https://pypi.org/project/capylab/2.0.0/) remains available under its original version. That functionality is not part of this package.

[MIT license](LICENSE).

### Manual recovery (interactive terminal)

CapyLab starts in the background. If a site asks for human verification, CapyLab pauses and opens a separate Chromium window with a diagnostic and a link to the interrupted page. Open that link yourself, complete verification yourself, then type `continue` in the terminal. CapyLab checks the original page again and resumes with a fresh observation, without replaying the previous browser action. You can cancel instead. The visible window uses CapyLab's disposable profile and remains visible until the task ends.

HTTP 429 and access denials stop the task; the diagnostic has no retry link. A network failure is reported separately. In a non-interactive process or on a machine without a graphical desktop, CapyLab reports the error and stops instead of opening a window. Sites can still block requests.
