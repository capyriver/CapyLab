<!-- Keep the classic banner, capybara navigation, and all four languages. For each release, update only what changed and remove features no longer shipped. -->
<p align="center">
  <img src="assets/banner-classic-browser.svg" width="100%" alt="CapyLab: Give your local model a real browser" />
</p>

<h1 align="center">CapyLab</h1>

<p align="center">
  <b>Give your local model a real browser.</b><br />
  Chrome / Edge / Brave / Chromium. One command. No MCP or connectors.
</p>

<p align="center">
  <a href="#quick-start"><img src="assets/icons/capy-rocket.svg" width="30" height="30" alt="" /> Quick start</a>
  &nbsp;·&nbsp;
  <a href="#whats-new"><img src="assets/icons/capy-window.svg" width="30" height="30" alt="" /> What's new</a>
  &nbsp;·&nbsp;
  <a href="docs/browser-only.md"><img src="assets/icons/capy-plug.svg" width="30" height="30" alt="" /> Setup</a>
  &nbsp;·&nbsp;
  <a href="#faq"><img src="assets/icons/capy-question.svg" width="30" height="30" alt="" /> FAQ</a>
  &nbsp;·&nbsp;
  <a href="https://github.com/capyriver"><img src="assets/icons/capy-heart.svg" width="30" height="30" alt="" /> CapyRiver</a>
  &nbsp;·&nbsp;
  <a href="https://t.me/CapyRiver"><img src="assets/icons/capy-plane.svg" width="30" height="30" alt="" /> Telegram</a>
</p>

<p align="center">
  <img src="assets/icons/capy-globe.svg" width="30" height="30" alt="" /> <a href="#english"><b>English</b></a> &nbsp;·&nbsp;
  <a href="#简体中文"><b>简体中文</b></a> &nbsp;·&nbsp;
  <a href="#русский"><b>Русский</b></a> &nbsp;·&nbsp;
  <a href="#қазақша"><b>Қазақша</b></a>
</p>

<p align="center">
  <a href="https://github.com/capyriver/CapyLab/releases/latest"><img src="https://img.shields.io/github/v/release/capyriver/CapyLab?style=flat-square&amp;color=C97752" alt="Latest GitHub release" /></a>
  <a href="https://pypi.org/project/capylab/"><img src="https://img.shields.io/pypi/v/capylab?style=flat-square&amp;color=C97752" alt="PyPI version" /></a>
  <img src="https://img.shields.io/badge/CI-Windows%20%C2%B7%20macOS%20%C2%B7%20Linux-C97752?style=flat-square" alt="CI on Windows, macOS and Linux" />
  <img src="https://img.shields.io/badge/python-3.10%2B-C97752?style=flat-square" alt="Python 3.10+" />
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-C97752?style=flat-square" alt="MIT License" /></a>
</p>

---

## English

### Quick start

<img src="assets/icons/capy-rocket.svg" width="28" height="28" alt="" /> Install [uv](https://docs.astral.sh/uv/) and Chrome, Edge, Brave or Chromium. Start Ollama on this computer with a model already installed, then run:

```sh
uvx capylab
```

Enter a task at the prompt. Try: **Open https://example.com/ and tell me the page heading.** Expect **Example Domain**.

### What's new

<img src="assets/icons/capy-window.svg" width="28" height="28" alt="" /> In **3.0.0.1**, CapyLab searches public DuckDuckGo results in a separate headless browser. It opens no tabs in your regular browser and does not use your personal profile or history. DuckDuckGo receives the query; if verification is required, CapyLab stops.

### What it can do

Open pages, read visible content, click buttons and links, fill fields without submitting as part of typing, scroll, and go back. CapyLab validates action names and current control IDs. Results depend on the model.

### Setup and troubleshooting

<img src="assets/icons/capy-plug.svg" width="28" height="28" alt="" /> With one Ollama model, selection is automatic; with several, choose at the prompt. CapyLab does not download weights or adapters. For a local OpenAI-compatible server use the actual port and model ID:

```sh
uvx capylab --backend openai --base-url http://127.0.0.1:8080 --model MODEL_ID
```

From a repository checkout use `uv run capylab`. For ChatGPT or Codex with a terminal on the model's computer, see [AGENTS.md](AGENTS.md). [Full setup guide](docs/browser-only.md).

---

## 简体中文

### 快速开始

<img src="assets/icons/capy-rocket.svg" width="28" height="28" alt="" /> 安装 [uv](https://docs.astral.sh/uv/) 和 Chrome、Edge、Brave 或 Chromium。在这台电脑上启动 Ollama，并准备一个已安装的模型，然后运行：

```sh
uvx capylab
```

在提示符中输入任务，例如：**打开 https://example.com/ 并告诉我页面标题。** 预期标题为 **Example Domain**。

### 新功能

<img src="assets/icons/capy-window.svg" width="28" height="28" alt="" /> **3.0.0.1** 在独立的无头浏览器中搜索 DuckDuckGo 的公开结果，不会打开日常浏览器的标签页，也不会使用个人配置或浏览历史。DuckDuckGo 会收到查询；如果需要验证，CapyLab 会停止。

### 功能

模型可以打开网页、读取可见内容、点击按钮和链接、填写表单字段（输入时不提交）、滚动和返回。CapyLab 会校验操作和当前控件编号；效果因模型而异。

### 设置与故障排查

<img src="assets/icons/capy-plug.svg" width="28" height="28" alt="" /> Ollama 只有一个模型时会自动选用，有多个时可按提示选择。CapyLab 不会自动下载权重或适配器。对于兼容 OpenAI 接口的本地服务，使用实际端口和模型 ID：

```sh
uvx capylab --backend openai --base-url http://127.0.0.1:8080 --model MODEL_ID
```

从仓库运行时请使用 `uv run capylab`。如果 ChatGPT 或 Codex 能访问模型所在电脑的终端，请参阅 [AGENTS.md](AGENTS.md)。[完整设置指南](docs/browser-only.md)。

---

## Русский

### Быстрый старт

<img src="assets/icons/capy-rocket.svg" width="28" height="28" alt="" /> Установи [uv](https://docs.astral.sh/uv/) и Chrome, Edge, Brave или Chromium. Запусти Ollama с уже установленной моделью на этом же компьютере, затем выполни:

```sh
uvx capylab
```

Введи задачу в приглашении. Например: **Открой https://example.com/ и назови заголовок страницы.** Ожидаемый ответ: **Example Domain**.

### Что нового

<img src="assets/icons/capy-window.svg" width="28" height="28" alt="" /> В **3.0.0.1** CapyLab ищет в публичном DuckDuckGo в отдельном браузере без видимых окон. В обычном браузере вкладки не открываются, личный профиль и история не используются. Поисковик получает запрос; если он требует проверку, CapyLab останавливается.

### Что умеет

Открывает страницы, читает видимый текст, нажимает кнопки и ссылки, заполняет поля без отправки при вводе, прокручивает и возвращается назад. CapyLab проверяет действия и текущие номера элементов. Результат зависит от модели.

### Настройка и ошибки

<img src="assets/icons/capy-plug.svg" width="28" height="28" alt="" /> Если в Ollama одна модель, она выбирается автоматически; если несколько, можно выбрать в меню. CapyLab не скачивает веса или адаптеры. Для локального сервера с OpenAI-совместимым API укажи его порт и точное имя модели:

```sh
uvx capylab --backend openai --base-url http://127.0.0.1:8080 --model MODEL_ID
```

Из клона репозитория запускай `uv run capylab`. Для ChatGPT или Codex с терминалом на компьютере модели есть [AGENTS.md](AGENTS.md). [Полная настройка](docs/browser-only.md).

---

## Қазақша

### Жылдам бастау

<img src="assets/icons/capy-rocket.svg" width="28" height="28" alt="" /> [uv](https://docs.astral.sh/uv/) және Chrome, Edge, Brave немесе Chromium орнатыңыз. Осы компьютерде алдын ала орнатылған модельмен Ollama іске қосып, мына пәрменді орындаңыз:

```sh
uvx capylab
```

Сұрау жолына тапсырма жазыңыз. Мысалы: **https://example.com/ бетін ашып, тақырыбын ата.** Күтілетін жауап: **Example Domain**.

### Жаңалықтар

<img src="assets/icons/capy-window.svg" width="28" height="28" alt="" /> **3.0.0.1** нұсқасы DuckDuckGo-дың ашық іздеу нәтижелерін терезесіз бөлек браузерде қарайды. Күнделікті браузерде қойынды ашылмайды, жеке профиль мен тарих қолданылмайды. DuckDuckGo сұрауды алады; тексеру қажет болса, CapyLab тоқтайды.

### Мүмкіндіктері

Беттерді ашу, көрінетін мәтінді оқу, түймелер мен сілтемелерді басу, жібермей өрістерді толтыру, бетті айналдыру және кері қайту. CapyLab әрекеттер мен ағымдағы элемент нөмірлерін тексереді. Нәтиже модельге байланысты.

### Баптау және ақауларды түзету

<img src="assets/icons/capy-plug.svg" width="28" height="28" alt="" /> Ollama-да бір модель болса, ол автоматты таңдалады; бірнешеу болса, мәзірден таңдаңыз. CapyLab модель салмақтарын не адаптерлерді жүктемейді. OpenAI API-мен үйлесімді жергілікті сервер үшін оның нақты порты мен модель ID-сін көрсетіңіз:

```sh
uvx capylab --backend openai --base-url http://127.0.0.1:8080 --model MODEL_ID
```

Репозиторий көшірмесінен `uv run capylab` пәрменін қолданыңыз. ChatGPT немесе Codex моделіңіз тұрған компьютердің терминалына қол жеткізсе, [AGENTS.md](AGENTS.md) нұсқаулығын қараңыз. [Толық баптау нұсқаулығы](docs/browser-only.md).

---

## FAQ

- **Does it install my model?** No. It connects to a model you already run locally.
- **Is MCP required?** No. The [legacy 2.0.0 package](https://pypi.org/project/capylab/2.0.0/) is separate and is the version that shipped MCP and its panel.
- **Is background browsing anonymous?** No. The separate browser profile does not hide the process or its network traffic.
- **CLI can't find the browser or model?** See the [setup guide](docs/browser-only.md) for executable paths, local endpoints, and JSON mode.

[Changelog](CHANGELOG.md) · [MIT License](LICENSE)
