<p align="center"><a href="README.md">English</a> &nbsp;·&nbsp; <a href="README.zh.md">简体中文</a> &nbsp;·&nbsp; <a href="README.ru.md">Русский</a> &nbsp;·&nbsp; <b>Қазақша</b></p>

<p align="center">
  <img src="assets/capylab-logo.jpg" width="200" alt="CapyLab logo" />
</p>

<p align="center">
  <img src="assets/banner-classic-browser.svg" width="100%" alt="CapyLab: Give your local model a real browser" />
</p>

<h1 align="center">CapyLab</h1>

<p align="center">
  <b>Жергілікті модельге нағыз браузер беріңіз.</b><br />
  Chrome, Edge, Brave немесе Chromium браузерінің біреуі жеткілікті. Бір пәрмен, MCP мен қосқыштар қажет емес.
</p>

<p align="center">
  <a href="#жылдам-бастау"><img src="assets/icons/capy-rocket.svg" width="22" height="22" alt="" /> Жылдам бастау</a>
  &nbsp;·&nbsp;
  <a href="#жаңалықтар"><img src="assets/icons/capy-window.svg" width="22" height="22" alt="" /> Жаңалықтар</a>
  &nbsp;·&nbsp;
  <a href="https://github.com/capyriver/CapyLab/blob/main/docs/capylab-setup.md"><img src="assets/icons/capy-plug.svg" width="22" height="22" alt="" /> Баптау</a>
  &nbsp;·&nbsp;
  <a href="#жиі-қойылатын-сұрақтар"><img src="assets/icons/capy-question.svg" width="22" height="22" alt="" /> Жиі қойылатын сұрақтар</a>
  &nbsp;·&nbsp;
  <a href="#браузердің-көрсетілімі">Браузердің көрсетілімі</a>
  &nbsp;·&nbsp;
  <a href="#қосымша-пәрмендер-мен-тапсырма-үлгілері">Пәрмендер</a>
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

[Codex және Claude Code үшін CapyLab](docs/agent-skill.md)

CapyLab жергілікті модельге нағыз браузер береді. Chrome, Edge, Brave немесе Chromium браузерін MCP не қосқыштарсыз тікелей басқарады.

[Жылдам бастау](#жылдам-бастау) · [Жаңалықтар](#жаңалықтар) · [Мүмкіндіктері](#мүмкіндіктері) · [Баптау және ақауларды түзету](#баптау-және-ақауларды-түзету) · [Жиі қойылатын сұрақтар](#жиі-қойылатын-сұрақтар) · [Пәрмендер](#қосымша-пәрмендер-мен-тапсырма-үлгілері) · [Жұмыс істеу тәсілі](#жұмыс-істеу-тәсілі)

## Жылдам бастау

<img src="assets/icons/capy-rocket.svg" width="28" height="28" alt="" /> [uv](https://docs.astral.sh/uv/) орнатыңыз. **Бір браузер жеткілікті**: Chrome, Edge, Brave немесе Chromium. Біреуі орнатылған болса, басқасын жүктеудің қажеті жоқ. Осы компьютерде алдын ала орнатылған модельмен Ollama іске қосып, мына пәрменді орындаңыз:

```sh
uvx capylab
```

Сұрау жолына тапсырма жазыңыз. Мысалы: **https://example.com/ бетін ашып, тақырыбын ата.** Күтілетін жауап: **Example Domain**.

## Жаңалықтар

**3.0.0.3** нұсқасында Codex пен Claude Code дағдысын жергілікті орнату пәрмені (`uvx capylab --install-skill`) қосылды. Дағдының браузер мүмкіндіктері шектеулі, толығырақ [нұсқаулықта](docs/agent-skill.md).

<img src="assets/icons/capy-window.svg" width="28" height="28" alt="" /> **3.0.0.2** нұсқасында осы пәрмен шыны меңзері, басу толқыны және айналдыру белгісі бар бөлек браузер терезесін ашады. Күнделікті қойындылар, жеке профиль мен тарих қолданылмайды. Графикалық ортасы жоқ Linux жүйесінде браузер фондық режимде жұмыс істейді. DuckDuckGo сұрауды алады; тексеру қажет болса, CapyLab тоқтайды.

## Мүмкіндіктері

Беттерді ашу, көрінетін мәтінді оқу, түймелер мен сілтемелерді басу, жібермей өрістерді толтыру, бетті айналдыру және кері қайту. CapyLab әрекеттер мен ағымдағы элемент нөмірлерін тексереді. Нәтиже модельге байланысты.

## Жұмыс істеу тәсілі

- CapyLab Chromium тобының браузерін бөлек профильмен іске қосып, Chrome DevTools Protocol (CDP) арқылы жергілікті мекенжайда байланысады.
- Ол DOM ішінен көрінетін мәтін мен басқару элементтерін оқып, нөмірленген ықшам бет көрінісін жергілікті модельге жібереді.
- CLI әр жолы бір JSON әрекетін оқып, оның атауы мен элемент нөмірін соңғы көрініспен салыстырады да, CDP арқылы орындайды. MCP сервері қажет емес.

## Баптау және ақауларды түзету

<img src="assets/icons/capy-plug.svg" width="28" height="28" alt="" /> Ollama-да бір модель болса, ол автоматты таңдалады; бірнешеу болса, мәзірден таңдаңыз. CapyLab модель салмақтарын не адаптерлерді жүктемейді. OpenAI API-мен үйлесімді жергілікті сервер үшін оның нақты порты мен модель ID-сін көрсетіңіз:

```sh
uvx capylab --backend openai --base-url http://127.0.0.1:8080 --model MODEL_ID
```

ChatGPT немесе Codex моделіңіз тұрған компьютердің терминалына қол жеткізсе, [AGENTS.md](AGENTS.md) нұсқаулығын қараңыз. [Толық баптау нұсқаулығы](docs/capylab-setup.md).

### Қосымша пәрмендер мен тапсырма үлгілері

Алдымен `uvx capylab` пәрменін орындаңыз. Төмендегі параметрлерді қажет кезде ғана қосыңыз:

| Мақсат | Пәрмен |
| --- | --- |
| Нұсқаны білу | `uvx capylab --version` |
| Қолжетімді параметрлерді көру | `uvx capylab --help` |
| Орнатылған модельді таңдау | `uvx capylab --model MODEL_NAME` |
| Іске қосылған құралдардың аттарын терминалда көру | `uvx capylab --trace` |
| Қадам санын алтымен шектеу | `uvx capylab --max-steps 6` |
| Орнатылған браузердің жолын көрсету | `uvx capylab --browser "PATH_TO_BROWSER"` |

OpenAI-мен үйлесімді жергілікті сервер JSON жауап режимін қолдамаса, жоғарыдағы баптау пәрменіне `--plain-json` қосыңыз.

Сұрау жолына мыналарды жазып көріңіз:
- https://example.com/ бетін ашып, негізгі тақырыбын ата.
- https://docs.python.org/3/ бетін аш, соңына дейін айналдыр және соңғы көрінетін бөлімді қысқаша түсіндір.
- https://docs.python.org/3/ бетін аш, бір сілтемеге өт, содан кейін кері қайтып, бастапқы беттің тақырыбын ата.
- Веб-іздеуді тексеру үшін ағылшынша жазыңыз: `Search the web for the official Python documentation.`

## Жиі қойылатын сұрақтар

- **CapyLab модельді өзі орната ма?** Жоқ. Ол компьютеріңізде іске қосылған модельге қосылады.
- **MCP қажет пе?** Жоқ.
- **Фондық шолу анонимді ме?** Жоқ. Бөлек профиль браузер процесін де, желілік трафикті де жасырмайды.
- **Браузер не модель табылмаса не істеу керек?** Браузер файлының жолын, жергілікті сервер мекенжайын және JSON режимін [баптау нұсқаулығынан](docs/capylab-setup.md) қараңыз.

[Өзгерістер тарихы](CHANGELOG.md) · [MIT лицензиясы](LICENSE)

---

## Браузердің көрсетілімі

**Нақты сайт · llama.cpp арқылы іске қосылған Qwen3 4B.** CapyLab [IANA-ның Example Domains бетін](https://www.iana.org/help/example-domains) ашады. Жергілікті модель терминалда бет тақырыбын және екі домен атауын көрсетеді. Орындау 34,9 секундқа созылды; 12 секундтық бейнеде күту уақыты қысқартылған.

<p align="center">
  <a href="assets/readme/demos/capylab-live-iana.mp4"><img src="assets/readme/demos/capylab-live-iana.gif" width="640" alt="IANA сайтындағы CapyLab және жергілікті Qwen3 4B көрсетілімі" /></a><br />
  <sub><a href="assets/readme/demos/capylab-live-iana.mp4">Көрсетілімді көру (12 с, MP4)</a></sub>
</p>

<details>
<summary>Жергілікті беттегі сценарийлік көрсетілім</summary>

<p align="center">
  <a href="https://github.com/capyriver/CapyLab/blob/main/assets/readme/demos/capylab-orange-demo.mp4"><img src="assets/readme/demos/capylab-orange-demo.gif" width="640" alt="CapyLab Chromium жүйесінде: сілтемені басу, бетті айналдыру және жібермей мәтін енгізу" /></a><br />
  <sub><a href="https://github.com/capyriver/CapyLab/blob/main/assets/readme/demos/capylab-orange-demo.mp4">Толық бейне (15 с, MP4)</a></sub>
</p>

Басу, айналдыру және жібермей енгізу. Chromium арқылы жергілікті бетте сценариймен жазылған.

</details>
