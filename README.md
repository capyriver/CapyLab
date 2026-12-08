<!-- Keep the classic banner, capybara navigation, and all four languages. For each release, update only what changed and remove features no longer shipped. -->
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
  <a href="https://github.com/capyriver/CapyLab/blob/main/pyproject.toml"><img src="https://img.shields.io/badge/Python-3.10%2B-5c4689?logo=python&amp;logoColor=white&amp;style=flat" height="22" alt="Python 3.10 or later" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-5c4689?style=flat" height="22" alt="MIT License" /></a>
  <a href="https://github.com/capyriver/CapyLab/blob/main/docs/capylab-setup.md"><img src="https://img.shields.io/badge/browser%20only-no%20MCP-5c4689?style=flat" height="22" alt="Browser only; no MCP required" /></a>
</p>

<!-- Project verification cards, not third-party awards. Keep their links pinned to the evidence. -->
<p align="center">
  <a href="https://github.com/capyriver/CapyLab/pull/7"><img src="assets/readme/qa-cursor.svg" width="314" alt="Prism cursor: 10,000 Chromium hit-test checks that verify the overlay does not intercept the page" /></a>
  <br />
  <a href="https://github.com/capyriver/CapyLab/actions/runs/48017302590"><img src="assets/readme/qa-desktop.svg" width="314" alt="3.0.0.2 release CI: 6 jobs passed across Windows, macOS and Linux" /></a>
</p>

<p align="center">
  <img src="assets/icons/capy-globe.svg" width="26" height="26" alt="" /> <a href="#english"><b>English</b></a> &nbsp;·&nbsp;
  <a href="#简体中文"><b>简体中文</b></a> &nbsp;·&nbsp;
  <a href="#русский"><b>Русский</b></a> &nbsp;·&nbsp;
  <a href="#қазақша"><b>Қазақша</b></a>
</p>

---

## English

CapyLab gives a local model a real browser. It works directly with Chrome, Edge, Brave, or Chromium, without MCP or connectors.

[Quick start](#quick-start) · [What's new](#whats-new) · [What it can do](#what-it-can-do) · [Setup and troubleshooting](#setup-and-troubleshooting) · [FAQ](#faq)

### Quick start

<img src="assets/icons/capy-rocket.svg" width="28" height="28" alt="" /> Install [uv](https://docs.astral.sh/uv/). You only need **one browser**: Chrome or Edge or Brave or Chromium. If you already have one, skip the browser install. Start Ollama on this computer with a model already installed, then run:

```sh
uvx capylab
```

Enter a task at the prompt. Try: **Open https://example.com/ and tell me the page heading.** Expect **Example Domain**.

### What's new

<img src="assets/icons/capy-window.svg" width="28" height="28" alt="" /> In **3.0.0.2**, the same command opens a separate desktop browser window with a glass cursor, click rings, and scroll cues. It uses no regular tabs, personal profile, or history. On Linux without a graphical desktop it runs in the background. DuckDuckGo receives the query; if verification is required, CapyLab stops.

### What it can do

Open pages, read visible content, click buttons and links, fill fields without submitting as part of typing, scroll, and go back. CapyLab validates action names and current control IDs. Results depend on the model.

### Setup and troubleshooting

<img src="assets/icons/capy-plug.svg" width="28" height="28" alt="" /> With one Ollama model, selection is automatic; with several, choose at the prompt. CapyLab does not download weights or adapters. For a local OpenAI-compatible server use the actual port and model ID:

```sh
uvx capylab --backend openai --base-url http://127.0.0.1:8080 --model MODEL_ID
```

For ChatGPT or Codex with a terminal on the model's computer, see [AGENTS.md](AGENTS.md). [Full setup guide](docs/capylab-setup.md).

### FAQ

- **Does CapyLab install my model?** No. It connects to a model you already run locally.
- **Is MCP required?** No.
- **Is background browsing anonymous?** No. A separate profile does not hide the browser process or its network traffic.
- **What if it can't find the browser or model?** See the [setup guide](docs/capylab-setup.md) for executable paths, local endpoints, and JSON mode.

[Changelog](CHANGELOG.md) · [MIT License](LICENSE)

---

## 简体中文

CapyLab 为本地模型接入真实浏览器，直接操控 Chrome、Edge、Brave 或 Chromium，无需 MCP 或连接器。

[快速开始](#快速开始) · [新功能](#新功能) · [功能](#功能) · [设置与故障排查](#设置与故障排查) · [常见问题](#常见问题)

### 快速开始

<img src="assets/icons/capy-rocket.svg" width="28" height="28" alt="" /> 安装 [uv](https://docs.astral.sh/uv/)。浏览器**只需一个**：Chrome、Edge、Brave 或 Chromium。已有其中一个就不用再安装。在这台电脑上启动 Ollama，并准备一个已安装的模型，然后运行：

```sh
uvx capylab
```

在提示符中输入任务，例如：**打开 https://example.com/ 并告诉我页面标题。** 预期标题为 **Example Domain**。

### 新功能

<img src="assets/icons/capy-window.svg" width="28" height="28" alt="" /> **3.0.0.2** 使用同一条命令打开独立浏览器窗口，显示玻璃光标、点击波纹和滚动提示，不使用日常浏览器的标签页、个人配置或历史记录。没有图形桌面的 Linux 自动在后台运行。DuckDuckGo 会收到查询；如果需要验证，CapyLab 会停止。

### 功能

模型可以打开网页、读取可见内容、点击按钮和链接、填写表单字段（输入时不提交）、滚动和返回。CapyLab 会校验操作和当前控件编号；效果因模型而异。

### 设置与故障排查

<img src="assets/icons/capy-plug.svg" width="28" height="28" alt="" /> Ollama 只有一个模型时会自动选用，有多个时可按提示选择。CapyLab 不会自动下载权重或适配器。对于兼容 OpenAI 接口的本地服务，使用实际端口和模型 ID：

```sh
uvx capylab --backend openai --base-url http://127.0.0.1:8080 --model MODEL_ID
```

如果 ChatGPT 或 Codex 能访问模型所在电脑的终端，请参阅 [AGENTS.md](AGENTS.md)。[完整设置指南](docs/capylab-setup.md)。

### 常见问题

- **CapyLab 会安装模型吗？** 不会。它连接到你已经在本机运行的模型。
- **必须使用 MCP 吗？** 不需要。
- **后台浏览是匿名的吗？** 不是。独立配置不会隐藏浏览器进程或网络流量。
- **找不到浏览器或模型怎么办？** 请查看[设置指南](docs/capylab-setup.md)，了解可执行文件路径、本地服务地址和 JSON 模式。

[更新日志](CHANGELOG.md) · [MIT 许可证](LICENSE)

---

## Русский

CapyLab даёт локальной модели браузер. Работает напрямую с Chrome, Edge, Brave или Chromium, без MCP и коннекторов.

[Быстрый старт](#быстрый-старт) · [Что нового](#что-нового) · [Что умеет](#что-умеет) · [Настройка и ошибки](#настройка-и-ошибки) · [Частые вопросы](#частые-вопросы)

### Быстрый старт

<img src="assets/icons/capy-rocket.svg" width="28" height="28" alt="" /> Установи [uv](https://docs.astral.sh/uv/). Нужен **только один браузер**: Chrome или Edge или Brave или Chromium. Если один из них уже есть, ничего дополнительно скачивать не нужно. Запусти Ollama с уже установленной моделью на этом же компьютере, затем выполни:

```sh
uvx capylab
```

Введи задачу в приглашении. Например: **Открой https://example.com/ и назови заголовок страницы.** Ожидаемый ответ: **Example Domain**.

### Что нового

<img src="assets/icons/capy-window.svg" width="28" height="28" alt="" /> В **3.0.0.2** та же команда открывает отдельное окно браузера со стеклянным курсором, кольцами клика и индикатором прокрутки. Обычные вкладки, личный профиль и история не затрагиваются. На Linux без графического рабочего стола браузер работает в фоне. Поисковик получает запрос; если он требует проверку, CapyLab останавливается.

### Что умеет

Открывает страницы, читает видимый текст, нажимает кнопки и ссылки, заполняет поля без отправки при вводе, прокручивает и возвращается назад. CapyLab проверяет действия и текущие номера элементов. Результат зависит от модели.

### Настройка и ошибки

<img src="assets/icons/capy-plug.svg" width="28" height="28" alt="" /> Если в Ollama одна модель, она выбирается автоматически; если несколько, можно выбрать в меню. CapyLab не скачивает веса или адаптеры. Для локального сервера с OpenAI-совместимым API укажи его порт и точное имя модели:

```sh
uvx capylab --backend openai --base-url http://127.0.0.1:8080 --model MODEL_ID
```

Для ChatGPT или Codex с терминалом на компьютере модели есть [AGENTS.md](AGENTS.md). [Полная настройка](docs/capylab-setup.md).

### Частые вопросы

- **CapyLab сам установит модель?** Нет. Он подключается к модели, которую ты уже запустил локально.
- **Нужен ли MCP?** Нет.
- **Фоновый браузер анонимный?** Нет. Отдельный профиль не скрывает процесс браузера или его сетевой трафик.
- **Что делать, если браузер или модель не найдены?** В [руководстве](docs/capylab-setup.md) есть настройка пути к браузеру, адреса локального сервера и режима JSON.

[История изменений](CHANGELOG.md) · [Лицензия MIT](LICENSE)

---

## Қазақша

CapyLab жергілікті модельге нағыз браузер береді. Chrome, Edge, Brave немесе Chromium браузерін MCP не қосқыштарсыз тікелей басқарады.

[Жылдам бастау](#жылдам-бастау) · [Жаңалықтар](#жаңалықтар) · [Мүмкіндіктері](#мүмкіндіктері) · [Баптау және ақауларды түзету](#баптау-және-ақауларды-түзету) · [Жиі қойылатын сұрақтар](#жиі-қойылатын-сұрақтар)

### Жылдам бастау

<img src="assets/icons/capy-rocket.svg" width="28" height="28" alt="" /> [uv](https://docs.astral.sh/uv/) орнатыңыз. **Бір браузер жеткілікті**: Chrome, Edge, Brave немесе Chromium. Біреуі орнатылған болса, басқасын жүктеудің қажеті жоқ. Осы компьютерде алдын ала орнатылған модельмен Ollama іске қосып, мына пәрменді орындаңыз:

```sh
uvx capylab
```

Сұрау жолына тапсырма жазыңыз. Мысалы: **https://example.com/ бетін ашып, тақырыбын ата.** Күтілетін жауап: **Example Domain**.

### Жаңалықтар

<img src="assets/icons/capy-window.svg" width="28" height="28" alt="" /> **3.0.0.2** нұсқасында осы пәрмен шыны меңзері, басу толқыны және айналдыру белгісі бар бөлек браузер терезесін ашады. Күнделікті қойындылар, жеке профиль мен тарих қолданылмайды. Графикалық ортасы жоқ Linux жүйесінде браузер фондық режимде жұмыс істейді. DuckDuckGo сұрауды алады; тексеру қажет болса, CapyLab тоқтайды.

### Мүмкіндіктері

Беттерді ашу, көрінетін мәтінді оқу, түймелер мен сілтемелерді басу, жібермей өрістерді толтыру, бетті айналдыру және кері қайту. CapyLab әрекеттер мен ағымдағы элемент нөмірлерін тексереді. Нәтиже модельге байланысты.

### Баптау және ақауларды түзету

<img src="assets/icons/capy-plug.svg" width="28" height="28" alt="" /> Ollama-да бір модель болса, ол автоматты таңдалады; бірнешеу болса, мәзірден таңдаңыз. CapyLab модель салмақтарын не адаптерлерді жүктемейді. OpenAI API-мен үйлесімді жергілікті сервер үшін оның нақты порты мен модель ID-сін көрсетіңіз:

```sh
uvx capylab --backend openai --base-url http://127.0.0.1:8080 --model MODEL_ID
```

ChatGPT немесе Codex моделіңіз тұрған компьютердің терминалына қол жеткізсе, [AGENTS.md](AGENTS.md) нұсқаулығын қараңыз. [Толық баптау нұсқаулығы](docs/capylab-setup.md).

### Жиі қойылатын сұрақтар

- **CapyLab модельді өзі орната ма?** Жоқ. Ол компьютеріңізде іске қосылған модельге қосылады.
- **MCP қажет пе?** Жоқ.
- **Фондық шолу анонимді ме?** Жоқ. Бөлек профиль браузер процесін де, желілік трафикті де жасырмайды.
- **Браузер не модель табылмаса не істеу керек?** Браузер файлының жолын, жергілікті сервер мекенжайын және JSON режимін [баптау нұсқаулығынан](docs/capylab-setup.md) қараңыз.

[Өзгерістер тарихы](CHANGELOG.md) · [MIT лицензиясы](LICENSE)
