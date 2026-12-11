<p align="center"><b>English</b> &nbsp;·&nbsp; <a href="README.zh.md">简体中文</a> &nbsp;·&nbsp; <a href="README.ru.md">Русский</a> &nbsp;·&nbsp; <a href="README.kk.md">Қазақша</a></p>

<p align="center">
  <img src="assets/capylab-logo.jpg" width="200" alt="CapyLab logo" />
</p>

<p align="center">
  <img src="assets/banner-classic-browser.svg" width="100%" alt="CapyLab: Give your local model a real browser" />
</p>

<h1 align="center">CapyLab</h1>

<p align="center">
  <b>Give your local model a real browser.</b><br />
  Use any one: Chrome, Edge, Brave, or Chromium. One command. No MCP or connectors.
</p>

<p align="center">
  <a href="#quick-start"><img src="assets/icons/capy-rocket.svg" width="22" height="22" alt="" /> Quick start</a>
  &nbsp;·&nbsp;
  <a href="#whats-new"><img src="assets/icons/capy-window.svg" width="22" height="22" alt="" /> What's new</a>
  &nbsp;·&nbsp;
  <a href="https://github.com/capyriver/CapyLab/blob/main/docs/capylab-setup.md"><img src="assets/icons/capy-plug.svg" width="22" height="22" alt="" /> Setup</a>
  &nbsp;·&nbsp;
  <a href="#faq"><img src="assets/icons/capy-question.svg" width="22" height="22" alt="" /> FAQ</a>
  &nbsp;·&nbsp;
  <a href="#browser-demos">Browser demos</a>
  &nbsp;·&nbsp;
  <a href="#extra-commands-and-practice-tasks">Commands</a>
  <br />
  <a href="https://github.com/capyriver/CapyLab/releases">Releases</a>
  &nbsp;·&nbsp;
  <a href="https://pypi.org/project/capylab/">PyPI</a>
  &nbsp;·&nbsp;
  <a href="https://github.com/capyriver">CapyRiver</a>
  &nbsp;·&nbsp;
  <a href="https://t.me/CapyRiver">Telegram</a>
</p>

<p align="center">
  <a href="https://github.com/capyriver/CapyLab/releases/latest"><img src="https://img.shields.io/github/v/release/capyriver/CapyLab?label=release&amp;logo=github&amp;style=flat&amp;color=9b452d" height="22" alt="Latest GitHub release" /></a>
  <a href="https://pypi.org/project/capylab/"><img src="https://img.shields.io/pypi/v/capylab?label=PyPI&amp;logo=pypi&amp;style=flat&amp;color=9b452d" height="22" alt="Latest PyPI version" /></a>
  <a href="https://github.com/capyriver/CapyLab/actions/workflows/ci.yml?query=branch%3Amain"><img src="https://img.shields.io/github/actions/workflow/status/capyriver/CapyLab/ci.yml?branch=main&amp;label=CI&amp;logo=githubactions&amp;style=flat" height="22" alt="CI status on main" /></a>
  <br />
  <a href="https://github.com/capyriver/CapyLab/blob/main/pyproject.toml"><img src="https://img.shields.io/badge/Python-3.10%2B-8f4529?logo=python&amp;logoColor=white&amp;style=flat" height="22" alt="Python 3.10 or later" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-8f4529?style=flat" height="22" alt="MIT License" /></a>
  <a href="https://github.com/capyriver/CapyLab/blob/main/docs/capylab-setup.md"><img src="https://img.shields.io/badge/browser%20only-no%20MCP-8f4529?style=flat" height="22" alt="Browser only; no MCP required" /></a>
</p>

<!-- Project verification cards, not third-party awards. Keep their links pinned to the evidence. -->
<p align="center">
  <a href="https://github.com/capyriver/CapyLab/pull/7"><img src="assets/readme/qa-cursor.svg" width="314" alt="Prism cursor: 10,000 Chromium hit-test checks that verify the overlay does not intercept the page" /></a>
  <br />
  <a href="https://github.com/capyriver/CapyLab/actions/runs/48017302590"><img src="assets/readme/qa-desktop.svg" width="314" alt="3.0.0.2 release CI: 6 jobs passed across Windows, macOS and Linux" /></a>
</p>

---

[CapyLab for Codex & Claude Code](docs/agent-skill.md)

CapyLab gives a local model a real browser. It works directly with Chrome, Edge, Brave, or Chromium, without MCP or connectors.

[Quick start](#quick-start) · [What's new](#whats-new) · [What it can do](#what-it-can-do) · [Setup and troubleshooting](#setup-and-troubleshooting) · [FAQ](#faq) · [Commands](#extra-commands-and-practice-tasks) · [How it works](#how-it-works)

## Quick start

<img src="assets/icons/capy-rocket.svg" width="28" height="28" alt="" /> Install [uv](https://docs.astral.sh/uv/). You only need **one browser**: Chrome or Edge or Brave or Chromium. If you already have one, skip the browser install. Start Ollama on this computer with a model already installed, then run:

```sh
uvx capylab
```

Enter a task at the prompt. Try: **Open https://example.com/ and tell me the page heading.** Expect **Example Domain**.

## What's new

**3.0.0.3** adds a local Codex and Claude Code skill installer (`uvx capylab --install-skill`); see the [skill guide](docs/agent-skill.md) for its narrower browser capabilities.

<img src="assets/icons/capy-window.svg" width="28" height="28" alt="" /> In **3.0.0.2**, the same command opens a separate desktop browser window with a glass cursor, click rings, and scroll cues. It uses no regular tabs, personal profile, or history. On Linux without a graphical desktop it runs in the background. DuckDuckGo receives the query; if verification is required, CapyLab stops.

## What it can do

Open pages, read visible content, click buttons and links, fill fields without submitting as part of typing, scroll, and go back. CapyLab validates action names and current control IDs. Results depend on the model.

## How it works

- CapyLab launches a separate Chromium-family browser profile and connects over the Chrome DevTools Protocol (CDP) on loopback.
- It reads visible page text and interactive controls from the DOM and sends a compact, numbered snapshot to your local model.
- The CLI parses one JSON action at a time, checks the action name and control ID against the latest snapshot, then executes it over CDP. No MCP server is involved.

## Setup and troubleshooting

<img src="assets/icons/capy-plug.svg" width="28" height="28" alt="" /> With one Ollama model, selection is automatic; with several, choose at the prompt. CapyLab does not download weights or adapters. For a local OpenAI-compatible server use the actual port and model ID:

```sh
uvx capylab --backend openai --base-url http://127.0.0.1:8080 --model MODEL_ID
```

For ChatGPT or Codex with a terminal on the model's computer, see [AGENTS.md](AGENTS.md). [Full setup guide](docs/capylab-setup.md).

### Extra commands and practice tasks

Start with `uvx capylab`. Use these options only when you need them:

| Need | Command |
| --- | --- |
| Check the version | `uvx capylab --version` |
| List options | `uvx capylab --help` |
| Pick an installed model | `uvx capylab --model MODEL_NAME` |
| See tool names in the terminal | `uvx capylab --trace` |
| Limit the run to six steps | `uvx capylab --max-steps 6` |
| Point to an installed browser | `uvx capylab --browser "PATH_TO_BROWSER"` |

For a local OpenAI-compatible server without JSON response mode, add `--plain-json` to the setup command above.

Try at the prompt:
- Open https://example.com/ and read the main heading.
- Open https://docs.python.org/3/, scroll to the bottom, and summarize the last visible section.
- Open https://docs.python.org/3/, follow one link, then go back and tell me the original page title.
- Search the web for the official Python documentation.

## FAQ

- **Does CapyLab install my model?** No. It connects to a model you already run locally.
- **Is MCP required?** No.
- **Is background browsing anonymous?** No. A separate profile does not hide the browser process or its network traffic.
- **What if it can't find the browser or model?** See the [setup guide](docs/capylab-setup.md) for executable paths, local endpoints, and JSON mode.

[Changelog](CHANGELOG.md) · [MIT License](LICENSE)

---

## Browser demos

**Live website · Qwen3 4B via llama.cpp.** CapyLab opens [IANA’s Example Domains page](https://www.iana.org/help/example-domains) and the local model returns its heading and two domain names in the terminal. The run took 34.9 s; idle pauses are shortened in the 12 s clip.

<p align="center">
  <a href="assets/readme/demos/capylab-live-iana.mp4"><img src="assets/readme/demos/capylab-live-iana.gif" width="640" alt="Live CapyLab run on IANA with a local Qwen3 4B model" /></a><br />
  <sub><a href="assets/readme/demos/capylab-live-iana.mp4">Watch the live demo (12 s, MP4)</a></sub>
</p>

<details>
<summary>Scripted local clip</summary>

<p align="center">
  <a href="https://github.com/capyriver/CapyLab/blob/main/assets/readme/demos/capylab-orange-demo.mp4"><img src="assets/readme/demos/capylab-orange-demo.gif" width="640" alt="CapyLab in Chromium: click a link, scroll to a source, and type without submitting" /></a><br />
  <sub><a href="https://github.com/capyriver/CapyLab/blob/main/assets/readme/demos/capylab-orange-demo.mp4">Full video (15 s, MP4)</a></sub>
</p>

Click, scroll, and type without submitting. Recorded in Chromium on a local test page with scripted actions.

</details>
