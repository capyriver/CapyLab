<p align="center"><a href="README.md">English</a> &nbsp;·&nbsp; <a href="README.zh.md">简体中文</a> &nbsp;·&nbsp; <b>Русский</b> &nbsp;·&nbsp; <a href="README.kk.md">Қазақша</a></p>

<p align="center">
  <img src="https://raw.githubusercontent.com/capyriver/Capy/main/assets/capy.gif" width="100%" alt="Capy — animated capybara at sunset" />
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

---

CapyLab даёт локальной модели браузер. Работает напрямую с Chrome, Edge, Brave или Chromium, без MCP и коннекторов.

[Быстрый старт](#быстрый-старт) · [Что нового](#что-нового) · [Что умеет](#что-умеет) · [Настройка и ошибки](#настройка-и-ошибки) · [Частые вопросы](#частые-вопросы) · [Команды](#дополнительные-команды-и-примеры-задач) · [Как это работает](#как-это-работает)

## Быстрый старт

<img src="assets/icons/capy-rocket.svg" width="28" height="28" alt="" /> Установи [uv](https://docs.astral.sh/uv/). Нужен **только один браузер**: Chrome или Edge или Brave или Chromium. Если один из них уже есть, ничего дополнительно скачивать не нужно. Запусти Ollama с уже установленной моделью на этом же компьютере, затем выполни:

```sh
uvx capylab
```

Введи задачу в приглашении. Например: **Открой https://example.com/ и назови заголовок страницы.** Ожидаемый ответ: **Example Domain**.

## Что нового

**3.1.0.0** работает в фоне по умолчанию. Для отладки можно открыть обычное окно командой с `--show-browser`. [Свой локальный чат](docs/custom-local-chats.md) можно подключить через stdin/stdout без сервера модели.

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

[Полная настройка](docs/capylab-setup.md) · [Подключить свой локальный чат](docs/custom-local-chats.md).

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
