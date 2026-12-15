"""Interactive language and permission choices; never inferred from model output."""
LANGUAGES = ("en", "ru", "zh", "kk")
COPY = {
    "en": ("Choose a mode:",
           "1) Ask before each action\n2) Ask only before risky actions\n3) Run routine actions without asking",
           "Mode 3 has no approval pop-ups. Unrestricted input is not enabled. A direct shutdown command powers off Windows.",
           "Task (prefix web: for browser mode on Windows): ", "Approve {action}: {details}? [y/N] ", ("y","yes")),
    "ru": ("Выбери режим:",
           "1) Спрашивать перед каждым действием\n2) Спрашивать только перед рискованным действием\n3) Обычные действия без вопросов",
           "В режиме 3 нет окон подтверждения. Неограниченный ввод недоступен. Прямая команда выключения завершает работу Windows.",
           "Задача (для браузера на Windows начни с web:): ", "Разрешить {action}: {details}? [д/Н] ", ("д","да")),
    "zh": ("选择模式：",
           "1) 每步都询问\n2) 仅在有风险时询问\n3) 常规操作无需询问",
           "模式 3 不显示确认弹窗，不开放无限制输入。直接关机命令会关闭 Windows。",
           "任务（Windows 网页模式请以 web: 开头）：", "允许 {action}：{details}？[y/N] ", ("y","是")),
    "kk": ("Режимді таңда:",
           "1) Әр әрекет алдында сұрау\n2) Тек қауіпті әрекет алдында сұрау\n3) Қалыпты әрекеттерді сұрамай орындау",
           "3-режимде растау терезесі жоқ. Шектеусіз енгізу қолжетімсіз. Тікелей өшіру пәрмені Windows жүйесін өшіреді.",
           "Тапсырма (Windows браузер режимі үшін web: деп баста): ", "{action} әрекетіне рұқсат беру: {details}? [и/Ж] ", ("и","иә")),
}


def choose(read=input, write=print):
    write("1) English  2) Русский  3) 中文  4) Қазақша")
    while (language := read("1–4: ").strip()) not in ("1","2","3","4"):
        pass
    lang = LANGUAGES[int(language) - 1]
    title, modes, warning, prompt, _, _ = COPY[lang]
    write(title + "\n" + modes + "\n" + warning)
    while (mode := read("1–3: ").strip()) not in ("1","2","3"):
        pass
    while not (task := read(prompt).strip()):
        pass
    return lang, int(mode), task


BROWSER_SAFE = {"open_url", "web_search", "scroll", "go_back"}


def browser_permission(mode, lang, action, details):
    import json
    from capylab_agent import AgentError
    if mode is None or (mode != 1 and action in BROWSER_SAFE):
        return
    if mode == 3:
        raise AgentError("This browser action may change external data. Mode 3 leaves it for manual control.")
    template, yes = COPY[lang][4:]
    try:
        # ASCII escaping keeps any control sequences out of the terminal.
        answer = input(template.format(action=action, details=json.dumps(details, ensure_ascii=True)[:500])).strip().lower()
    except (EOFError, KeyboardInterrupt):
        answer = ""
    if answer not in yes:
        raise AgentError("Owner declined. Session stopped.")
