<p align="center"><a href="README.md">English</a> &nbsp;·&nbsp; <a href="README.zh.md">简体中文</a> &nbsp;·&nbsp; <a href="README.ru.md">Русский</a> &nbsp;·&nbsp; <b>Қазақша</b></p>

<p align="center">
  <img src="https://raw.githubusercontent.com/capyriver/Capy/main/assets/capy.gif" width="100%" alt="Capy — animated capybara at sunset" />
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

---

CapyLab жергілікті модельге нағыз браузер береді. Chrome, Edge, Brave немесе Chromium браузерін MCP не қосқыштарсыз тікелей басқарады.

[Жылдам бастау](#жылдам-бастау) · [Жаңалықтар](#жаңалықтар) · [Мүмкіндіктері](#мүмкіндіктері) · [Баптау және ақауларды түзету](#баптау-және-ақауларды-түзету) · [Жиі қойылатын сұрақтар](#жиі-қойылатын-сұрақтар) · [Пәрмендер](#қосымша-пәрмендер-мен-тапсырма-үлгілері) · [Жұмыс істеу тәсілі](#жұмыс-істеу-тәсілі)

## Жылдам бастау

<img src="assets/icons/capy-rocket.svg" width="28" height="28" alt="" /> [uv](https://docs.astral.sh/uv/) орнатыңыз. **Бір браузер жеткілікті**: Chrome, Edge, Brave немесе Chromium. Біреуі орнатылған болса, басқасын жүктеудің қажеті жоқ. Осы компьютерде алдын ала орнатылған модельмен Ollama іске қосып, мына пәрменді орындаңыз:

```sh
uvx capylab
```

Сұрау жолына тапсырма жазыңыз. Мысалы: **https://example.com/ бетін ашып, тақырыбын ата.** Күтілетін жауап: **Example Domain**.

## Жаңалықтар

**3.1.0.0** әдепкіде фондық режимде жұмыс істейді. Браузер терезесін көру үшін `--show-browser` қолданыңыз. [Жеке жергілікті чат](docs/custom-local-chats.md) модель серверінсіз stdin/stdout арқылы қосылады.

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

[Толық баптау нұсқаулығы](docs/capylab-setup.md) · [Жеке жергілікті чатты қосу](docs/custom-local-chats.md).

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
