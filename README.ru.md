<p align="center"><a href="README.md">English</a> &nbsp;·&nbsp; <a href="README.zh.md">简体中文</a> &nbsp;·&nbsp; <b>Русский</b> &nbsp;·&nbsp; <a href="README.kk.md">Қазақша</a></p>

<p align="center">
  <img src="assets/capylab-logo.jpg" width="200" alt="CapyLab logo" />
</p>

<p align="center">
  <img src="assets/banner-classic-browser.svg" width="100%" alt="CapyLab: Give your local model a real browser" />
</p>

<h1 align="center">CapyLab</h1>

<p align="center">
  <b>Дай локальной модели настоящий браузер.</b><br />
  Подойдёт любой из четырёх: Chrome, Edge, Brave или Chromium. Одна команда, без MCP и коннекторов.
</p>

<p align="center">
  <a href="#быстрый-старт"><img src="assets/icons/capy-rocket.svg" width="22" height="22" alt="" /> Быстрый старт</a>
  &nbsp;·&nbsp;
  <a href="#что-нового"><img src="assets/icons/capy-window.svg" width="22" height="22" alt="" /> Что нового</a>
  &nbsp;·&nbsp;
  <a href="https://github.com/capyriver/CapyLab/blob/main/docs/capylab-setup.md"><img src="assets/icons/capy-plug.svg" width="22" height="22" alt="" /> Настройка</a>
  &nbsp;·&nbsp;
  <a href="#частые-вопросы"><img src="assets/icons/capy-question.svg" width="22" height="22" alt="" /> Частые вопросы</a>
  &nbsp;·&nbsp;
  <a href="#демонстрации-браузера">Демонстрации браузера</a>
  &nbsp;·&nbsp;
  <a href="#дополнительные-команды-и-примеры-задач">Команды</a>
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

[CapyLab для Codex и Claude Code](docs/agent-skill.md)

CapyLab даёт локальной модели браузер. Работает напрямую с Chrome, Edge, Brave или Chromium, без MCP и коннекторов.

[Быстрый старт](#быстрый-старт) · [Что нового](#что-нового) · [Что умеет](#что-умеет) · [Настройка и ошибки](#настройка-и-ошибки) · [Частые вопросы](#частые-вопросы) · [Команды](#дополнительные-команды-и-примеры-задач) · [Как это работает](#как-это-работает)

## Быстрый старт

<img src="assets/icons/capy-rocket.svg" width="28" height="28" alt="" /> Установи [uv](https://docs.astral.sh/uv/). Нужен **только один браузер**: Chrome или Edge или Brave или Chromium. Если один из них уже есть, ничего дополнительно скачивать не нужно. Запусти Ollama с уже установленной моделью на этом же компьютере, затем выполни:

```sh
uvx capylab
```

Введи задачу в приглашении. Например: **Открой https://example.com/ и назови заголовок страницы.** Ожидаемый ответ: **Example Domain**.

## Что нового

В **3.0.0.3** добавлен локальный установщик навыка для Codex и Claude Code (`uvx capylab --install-skill`). Возможности навыка уже, чем у CLI: см. [руководство](docs/agent-skill.md).

<img src="assets/icons/capy-window.svg" width="28" height="28" alt="" /> В **3.0.0.2** та же команда открывает отдельное окно браузера со стеклянным курсором, кольцами клика и индикатором прокрутки. Обычные вкладки, личный профиль и история не затрагиваются. На Linux без графического рабочего стола браузер работает в фоне. Поисковик получает запрос; если он требует проверку, CapyLab останавливается.

## Что умеет

Открывает страницы, читает видимый текст, нажимает кнопки и ссылки, заполняет поля без отправки при вводе, прокручивает и возвращается назад. CapyLab проверяет действия и текущие номера элементов. Результат зависит от модели.

## Как это работает

- CapyLab запускает браузер семейства Chromium с отдельным профилем и подключается к нему по Chrome DevTools Protocol (CDP) через локальный адрес.
- Из DOM он считывает видимый текст и интерактивные элементы, а затем передаёт модели компактный снимок страницы с номерами элементов.
- CLI разбирает по одному JSON-действию, сверяет его название и номер элемента с последним снимком и выполняет его по CDP. Сервер MCP не нужен.

## Настройка и ошибки

<img src="assets/icons/capy-plug.svg" width="28" height="28" alt="" /> Если в Ollama одна модель, она выбирается автоматически; если несколько, можно выбрать в меню. CapyLab не скачивает веса или адаптеры. Для локального сервера с OpenAI-совместимым API укажи его порт и точное имя модели:

```sh
uvx capylab --backend openai --base-url http://127.0.0.1:8080 --model MODEL_ID
```

Для ChatGPT или Codex с терминалом на компьютере модели есть [AGENTS.md](AGENTS.md). [Полная настройка](docs/capylab-setup.md).

### Дополнительные команды и примеры задач

Начни с `uvx capylab`. Если нужны настройки, добавь нужный параметр:

| Зачем | Команда |
| --- | --- |
| Узнать версию | `uvx capylab --version` |
| Посмотреть доступные параметры | `uvx capylab --help` |
| Указать установленную модель | `uvx capylab --model MODEL_NAME` |
| Видеть названия вызванных инструментов в терминале | `uvx capylab --trace` |
| Ограничить запуск шестью шагами | `uvx capylab --max-steps 6` |
| Указать путь к установленному браузеру | `uvx capylab --browser "PATH_TO_BROWSER"` |

Если локальный OpenAI-совместимый сервер не поддерживает режим ответа JSON, добавь `--plain-json` к команде настройки выше.

Попробуй ввести:
- Открой https://example.com/ и назови главный заголовок.
- Открой https://docs.python.org/3/, прокрути до конца и кратко перескажи последний видимый раздел.
- Открой https://docs.python.org/3/, перейди по одной ссылке, затем вернись назад и назови заголовок исходной страницы.
- Найди в интернете официальную документацию Python.

## Частые вопросы

- **CapyLab сам установит модель?** Нет. Он подключается к модели, которую ты уже запустил локально.
- **Нужен ли MCP?** Нет.
- **Фоновый браузер анонимный?** Нет. Отдельный профиль не скрывает процесс браузера или его сетевой трафик.
- **Что делать, если браузер или модель не найдены?** В [руководстве](docs/capylab-setup.md) есть настройка пути к браузеру, адреса локального сервера и режима JSON.

[История изменений](CHANGELOG.md) · [Лицензия MIT](LICENSE)

---

## Демонстрации браузера

**Живой сайт · Qwen3 4B через llama.cpp.** CapyLab открывает [страницу IANA Example Domains](https://www.iana.org/help/example-domains), а локальная модель выводит в терминал заголовок и два домена. Прогон занял 34,9 с; в 12-секундном ролике паузы сокращены.

<p align="center">
  <a href="assets/readme/demos/capylab-live-iana.mp4"><img src="assets/readme/demos/capylab-live-iana.gif" width="640" alt="Живой прогон CapyLab на сайте IANA с локальной моделью Qwen3 4B" /></a><br />
  <sub><a href="assets/readme/demos/capylab-live-iana.mp4">Смотреть живое демо (12 с, MP4)</a></sub>
</p>

<details>
<summary>Сценарное демо на локальной странице</summary>

<p align="center">
  <a href="https://github.com/capyriver/CapyLab/blob/main/assets/readme/demos/capylab-orange-demo.mp4"><img src="assets/readme/demos/capylab-orange-demo.gif" width="640" alt="CapyLab в Chromium: клик по ссылке, прокрутка до источника и ввод без отправки" /></a><br />
  <sub><a href="https://github.com/capyriver/CapyLab/blob/main/assets/readme/demos/capylab-orange-demo.mp4">Полное видео (15 с, MP4)</a></sub>
</p>

Клик, прокрутка и ввод без отправки. Запись из Chromium на локальной странице; действия заданы сценарием.

</details>
