# CapyLab Setup

<p align="center"><img src="../assets/setup-motion/cover.gif" width="100%" alt="CapyLab flow: local model, CapyLab, Chromium" /></p>

<p align="center">
  <img src="../assets/icons/capy-globe.svg" width="30" height="30" alt="" /> <a href="#english"><b>English</b></a> &nbsp;·&nbsp; <a href="#简体中文"><b>简体中文</b></a> &nbsp;·&nbsp; <a href="#русский"><b>Русский</b></a> &nbsp;·&nbsp; <a href="#қазақша"><b>Қазақша</b></a>
</p>

<p align="center">
  <img src="../assets/icons/capy-rocket.svg" width="26" height="26" alt="" />
  <a href="#demo">Demos · 动画 · Демо · Көрсетілім</a>
  &nbsp;&nbsp;·&nbsp;&nbsp;
  <a href="../README.md">CapyLab README</a>
</p>

```sh
uvx capylab
```

---

## English

**1. Prepare → 2. Connect → 3. Verify** · [🎬 Animated demos](#demo) · [↑ Languages](#capylab-setup)

CapyLab connects to a model already running on your computer. It opens a local Chromium browser and lets the model use it through a browser-only interface. No MCP server, connector setup, or change to model weights is needed.

### Before you start

- Check `uv --version` and make sure Chrome, Chromium, Edge, or Brave is installed.
- Start your model's local runtime. Use an installed model; CapyLab does not pull model weights for you.
- Run the commands on the same computer as the model server. Supported local addresses use `127.0.0.1`, `localhost`, or `[::1]`.

### Ollama

With Ollama running and a model already installed, start CapyLab from PyPI:

```sh
uvx capylab
```

If you cloned the repository and want to run that checkout, use `uv run capylab` instead.

If Ollama has one installed model, CapyLab selects it automatically. If there are several, choose one at the prompt. Noninteractive runs with several models need an explicit selection. Use `ollama list` to check exact names, then pass `--model MODEL_NAME` or set the `CAPYLAB_MODEL` environment variable.

If Ollama has no installed models, install one separately before running CapyLab. CapyLab does not automatically download models or adapters.

### OpenAI-compatible local server

Start the server and use the exact model ID it exposes. For a server on port 8080:

```sh
uvx capylab --backend openai --base-url http://127.0.0.1:8080 --model MODEL_ID
```

If the server does not support JSON response mode, try `--plain-json`. A local endpoint alone does not guarantee that the model can follow the browser action format.

### Verify it works

The bare command opens a prompt. Type: `Open https://example.com/ and tell me the page heading.` The expected heading is **Example Domain**. A prompt alone only verifies the launcher; a correct response verifies the browser round trip for that model and task.

If the command is missing, install `uv` or reopen the terminal after installation. If the endpoint is unreachable, verify the server is running on the expected port. If the model is missing, double-check its exact name before choosing another or pulling any weights. For a supported browser the CLI cannot find, pass `--browser` with the executable path.

---

## 简体中文

**1. 准备 → 2. 连接 → 3. 验证** · [🎬 动画演示](#demo) · [↑ 语言](#capylab-setup)

CapyLab 连接到已在你电脑上运行的模型，并打开独立的本地 Chromium 浏览器供模型操作。不需要 MCP 服务器、连接器配置，也不会修改模型权重。

### 开始之前

- 运行 `uv --version`，并确认已安装 Chrome、Chromium、Edge 或 Brave。
- 启动本地模型服务，使用已安装的模型。CapyLab 不会替你下载模型权重。
- 在模型服务运行的同一台电脑上执行命令。支持的本地地址包括 `127.0.0.1`、`localhost` 和 `[::1]`。

### Ollama

启动 Ollama 并确认已安装模型后，运行 PyPI 上的 CapyLab：

```sh
uvx capylab
```

如果克隆了仓库并想运行该副本，改用 `uv run capylab`。

如果 Ollama 只安装了一个模型，CapyLab 会自动选择。有多个模型时，可以在提示中选择；非交互运行时则需要明确指定。用 `ollama list` 查看准确名称，然后传入 `--model MODEL_NAME` 或设置 `CAPYLAB_MODEL` 环境变量。

如果 Ollama 还没有模型，请先单独安装一个。CapyLab 不会自动下载模型或适配器。

### 兼容 OpenAI API 的本地服务

启动服务并使用它提供的准确模型 ID。以端口 8080 为例：

```sh
uvx capylab --backend openai --base-url http://127.0.0.1:8080 --model MODEL_ID
```

如果服务不支持 JSON 响应模式，试用 `--plain-json`。服务能在本地访问，并不代表模型就能遵循浏览器操作格式。

### 验证是否可用

不带参数运行会打开输入提示。输入「打开 https://example.com/ 并告诉我页面标题」。预期标题是 **Example Domain**。只看到提示说明启动器能运行；得到正确答案才验证了这个模型和任务的完整浏览流程。

找不到命令时，请安装 `uv`；如果已安装，请重新打开终端。无法访问服务时，检查服务是否在预期端口运行。找不到模型时，先核对准确名称，再考虑选择其他模型或下载权重。如果 CLI 找不到已安装的受支持浏览器，用 `--browser` 指定其可执行文件路径。

---

## Русский

**1. Подготовка → 2. Подключение → 3. Проверка** · [🎬 Демо в GIF](#demo) · [↑ Языки](#capylab-setup)

CapyLab подключается к модели, уже запущенной на твоём компьютере, и открывает для неё отдельный локальный браузер Chromium. MCP-сервер и коннекторы не нужны, веса модели не меняются.

### Перед запуском

- Выполни `uv --version` и проверь, что установлен Chrome, Chromium, Edge или Brave.
- Запусти локальный сервер модели. Используй уже установленную модель: CapyLab сам не скачивает веса.
- Выполняй команды на том же компьютере, где работает сервер модели. Поддерживаются локальные адреса `127.0.0.1`, `localhost` и `[::1]`.

### Ollama

Запусти Ollama с установленной моделью, затем запусти CapyLab из PyPI:

```sh
uvx capylab
```

Если хочешь запустить копию из клона репозитория, используй `uv run capylab`.

Если в Ollama установлена одна модель, CapyLab выберет её автоматически. Если несколько, выбери нужную в меню. Для запуска без меню с несколькими моделями укажи её явно: проверь точное имя через `ollama list`, затем передай `--model MODEL_NAME` или задай переменную `CAPYLAB_MODEL`.

Если в Ollama ещё нет моделей, установи одну отдельно. CapyLab не загружает модели или адаптеры автоматически.

### Локальный сервер с OpenAI-совместимым API

Запусти сервер и возьми точный ID модели, который он выдаёт. Пример для порта 8080:

```sh
uvx capylab --backend openai --base-url http://127.0.0.1:8080 --model MODEL_ID
```

Если сервер не поддерживает режим ответа JSON, попробуй `--plain-json`. Доступный локальный сервер сам по себе не гарантирует, что модель сможет соблюдать формат браузерных действий.

### Проверка

Команда без аргументов откроет строку ввода. Напиши: «Открой https://example.com/ и назови заголовок страницы». Ожидаемый заголовок: **Example Domain**. Строка ввода подтверждает только запуск программы. Правильный ответ подтверждает, что эта модель справилась с этой задачей через браузер.

Если команда не найдена, установи `uv` или заново открой терминал после установки. Если сервер недоступен, проверь, запущен ли он на нужном порту. Если модель не найдена, сначала сверь точное имя. Если CLI не находит установленный поддерживаемый браузер, передай путь к его исполняемому файлу через `--browser`.

---

## Қазақша

**1. Дайындау → 2. Қосу → 3. Тексеру** · [🎬 Анимациялық демо](#demo) · [↑ Тілдер](#capylab-setup)

CapyLab компьютеріңізде іске қосылған модельге қосылып, оған бөлек жергілікті Chromium браузерін ашады. MCP сервері де, қосқыштарды баптау да қажет емес. Модельдің салмақтары өзгертілмейді.

### Бастамас бұрын

- `uv --version` пәрменін орындап, Chrome, Chromium, Edge немесе Brave орнатылғанын тексеріңіз.
- Модельдің жергілікті серверін іске қосыңыз. Алдын ала орнатылған модельді қолданыңыз: CapyLab оның салмақтарын жүктемейді.
- Пәрмендерді модель сервері жұмыс істеп тұрған компьютерде орындаңыз. Қолдау көрсетілетін жергілікті мекенжайлар: `127.0.0.1`, `localhost` және `[::1]`.

### Ollama

Ollama-ны орнатылған модельмен іске қосып, PyPI арқылы CapyLab-ты ашыңыз:

```sh
uvx capylab
```

Репозиторийдің жергілікті көшірмесін іске қосу үшін `uv run capylab` пәрменін пайдаланыңыз.

Ollama-да бір модель болса, CapyLab оны автоматты түрде таңдайды. Бірнеше модель болса, керегін мәзірден таңдаңыз. Мәзірсіз іске қосқанда модельді нақты көрсетіңіз: `ollama list` арқылы атауын тексеріп, `--model MODEL_NAME` параметрін немесе `CAPYLAB_MODEL` орта айнымалысын қолданыңыз.

Ollama-да модель жоқ болса, алдымен бір модельді бөлек орнатыңыз. CapyLab модельдер мен адаптерлерді автоматты түрде жүктемейді.

### OpenAI API-мен үйлесімді жергілікті сервер

Серверді іске қосып, ол көрсететін нақты модель ID-сін пайдаланыңыз. 8080 портына арналған мысал:

```sh
uvx capylab --backend openai --base-url http://127.0.0.1:8080 --model MODEL_ID
```

Сервер JSON жауап режимін қолдамаса, `--plain-json` параметрін қолданып көріңіз. Жергілікті сервердің қолжетімді болуы модельдің браузер әрекеттерінің пішімін сақтайтынына кепілдік бермейді.

### Жұмысын тексеру

Аргументсіз пәрмен енгізу жолын ашады. «https://example.com/ бетін ашып, тақырыбын ата» деп жазыңыз. Күтілетін тақырып: **Example Domain**. Енгізу жолының ашылуы тек бағдарламаның іске қосылғанын көрсетеді. Дұрыс жауап осы модельдің берілген тапсырманы браузер арқылы орындағанын растайды.

Пәрмен табылмаса, `uv` орнатыңыз немесе орнатқаннан кейін терминалды қайта ашыңыз. Сервер қолжетімсіз болса, оның тиісті портта іске қосылғанын тексеріңіз. Модель табылмаса, алдымен нақты атауын тексеріңіз. CLI орнатылған әрі қолдау көрсетілетін браузерді таппаса, `--browser` арқылы оның орындалатын файлының жолын көрсетіңіз.

---

## Demo

*Illustrations, not live recordings · 动画示意，非实录 · Анимации, не запись реального прогона · Анимациялық үлгі, нақты жазба емес.*

### 01 · Launch · 启动 · Запуск · Іске қосу

<p align="center"><img src="../assets/setup-motion/launch.gif" width="100%" alt="Launch illustration: type uvx capylab and wait for the task prompt" /></p>

### 02 · Browse · 浏览 · Браузер · Браузерде шолу

<p align="center"><img src="../assets/setup-motion/actions.gif" width="100%" alt="Browser illustration: open Example Domain, read and scroll" /></p>

### 03 · Verify · 验证 · Проверка · Тексеру

<p align="center"><img src="../assets/setup-motion/verify.gif" width="100%" alt="Verification illustration: open the page, read the heading, confirm Example Domain" /></p>

<p align="center"><a href="#capylab-setup">↑ Back to top · 返回顶部 · Наверх · Жоғарыға</a></p>

---

## Watch mode in development

In a checkout that includes the watch feature, run:

```sh
uv run capylab --watch
```

- **English:** Watch opens a separate Chromium window with a 32 px glass cursor, a hover hand, click ripples, and scroll direction indicators. It needs a graphical desktop. Your normal tabs and profile are not used; the window closes at task completion. Omit `--watch` for the default background mode.
- **简体中文：** 观察模式在独立的 Chromium 窗口中显示32 像素玻璃光标、链接手形、点击波纹和滚动方向。需要图形桌面，不使用日常浏览器的标签页或个人配置。任务结束即关闭窗口。不加 `--watch` 则使用默认后台模式。
- **Русский:** Режим наблюдения открывает отдельное окно Chromium с стеклянным курсором 32 px, рукой на ссылках, кольцами при клике и индикатором прокрутки. Нужен графический рабочий стол. Личный профиль не используется, окно закрывается после задачи. Без `--watch` браузер как обычно работает в фоне.
- **Қазақша:** Бақылау режимі бөлек Chromium терезесінде 32 пиксельді шыны меңзерді, сілтемедегі қол белгісін, басу толқынын және айналдыру бағытын көрсетеді. Графикалық жұмыс үстелі қажет. Жеке профиль қолданылмайды, терезе тапсырма біткенде жабылады. `--watch` болмаса браузер фондық режимде жұмыс істейді.
