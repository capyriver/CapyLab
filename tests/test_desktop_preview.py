import asyncio
import json
from types import SimpleNamespace

import pytest

from capylab_desktop import DesktopError, execute, model_loop, owner_asked_shutdown, parse
from capylab_setup import browser_permission, choose


class Fake:
    def __init__(self, mode=3, approve=True, app="chrome.exe"):
        self.mode = mode
        self.approved = approve
        self.allow_shutdown = True
        self.preview_shutdown = False
        self.vision = False
        self.next_image = None
        self.app = app
        self.events = []

    def list_windows(self):
        self.events.append("listed")
        return [{"window":1,"app":self.app,"title":"Test"}]

    def resolve(self, window):
        assert window == 1
        return SimpleNamespace(app=self.app)

    def approve(self, action, data, target):
        self.events.append(("approve", action))
        return self.approved

    def apply(self, action, data, target):
        self.events.append(action)
        return "accepted"

    def shutdown(self):
        self.events.append("dry-run backend" if self.preview_shutdown else "shutdown backend")


def test_language_then_permission_then_task():
    entries = iter(["5", "2", "0", "3", "выключи компьютер"])
    output = []
    assert choose(lambda _: next(entries), output.append) == ("ru", 3, "выключи компьютер")
    assert "中文" in output[0] and "Қазақша" in output[0]
    assert "без вопросов" in output[1]


@pytest.mark.parametrize("mode,approvals",[ (1,["windows","open_tab"]), (2,[]), (3,[]) ])
def test_window_list_and_url_policy(mode, approvals):
    adapter = Fake(mode)
    execute('{"action":"windows"}', adapter)
    execute('{"action":"open_tab","url":"https://example.com/"}', adapter)
    assert [entry[1] for entry in adapter.events if isinstance(entry, tuple)] == approvals


def test_mode_two_gates_tab_close_and_mode_three_never_asks():
    cmd = '{"action":"browser_tab","window":1,"operation":"close_tab"}'
    adapter = Fake(2, approve=False)
    with pytest.raises(DesktopError, match="declined"):
        execute(cmd, adapter)
    assert adapter.events == [("approve", "browser_tab")]
    auto = Fake(3)
    with pytest.raises(DesktopError, match="manual"):
        execute(cmd, auto)
    assert auto.events == []


@pytest.mark.parametrize("mode", [1,2,3])
def test_shutdown_only_explicit_owner_command_and_no_second_mode_three_prompt(mode):
    adapter = Fake(mode)
    with pytest.raises(DesktopError, match="direct command"):
        execute('{"action":"shutdown"}', adapter)
    assert adapter.events == []
    async def never(_):
        pytest.fail("A direct shutdown must not ask the model.")
    result = asyncio.run(model_loop("выключи компьютер", 3, never, adapter))
    assert "accepted" in result
    assert adapter.events == ([("approve","shutdown")] if mode != 3 else []) + ["shutdown backend"]


def test_qualified_or_quoted_shutdown_is_not_a_command():
    for value in ['Что значит «выключи компьютер»?', '"выключи компьютер"', "выключи компьютер завтра"]:
        assert not owner_asked_shutdown(value)


def test_preview_does_not_report_power_off():
    adapter = Fake(3)
    adapter.preview_shutdown = True
    assert execute('{"action":"shutdown"}',adapter,owner_shutdown=True) == (
        True, "Shutdown preview confirmed. No power action was taken.")
    assert adapter.events == ["dry-run backend"]


@pytest.mark.parametrize("raw",[
    '{"action":"shell","command":"anything"}',
    '{"action":"shutdown","force":true}',
    '{"action":"windows","action":"shutdown"}',
    '{"action":"focus","window":true}',
    '{"action":"type_text","window":1,"text":"not\\nallowed"}',
    '{"action":"open_app","app":"powershell"}',
    '{"action":"open_tab","url":"file:///local"}',
    '{"action":"open_tab","url":"https://example.com@127.0.0.1/"}',
    '{"action":"open_tab","url":"http://127.0.0.1/"}',
    '{"action":"open_tab","url":"http://[::1]/"}',
])
def test_invalid_action_fails_before_backend(raw):
    with pytest.raises(DesktopError):
        parse(raw)


def test_mock_model_opens_app_and_lists_it(monkeypatch):
    adapter = Fake(3,app="notepad.exe")
    replies = iter([{"action":"open_app","app":"notepad"},{"action":"windows"},
                    {"action":"type_text","window":1,"text":"Привет"},{"action":"finish","answer":"Готово"}])
    async def complete(messages):
        assert all("images" not in msg for msg in messages)
        return json.dumps(next(replies))
    assert asyncio.run(model_loop("Открой блокнот и напиши Привет",6,complete,adapter)) == "Готово"
    assert adapter.events == ["open_app","listed","type_text"]


def test_browser_third_mode_never_asks_for_ambiguous_button(monkeypatch):
    from capylab_agent import AgentError
    monkeypatch.setattr("builtins.input", lambda *_: pytest.fail("Mode 3 must never prompt for approval."))
    browser_permission(3,"ru","scroll",{"direction":"bottom"})
    with pytest.raises(AgentError, match="manual"):
        browser_permission(3,"ru","click",{"element_id":1})


def test_cli_dispatches_wizard_on_interactive_windows(monkeypatch):
    import os
    from capylab_cli import main
    sent = []
    monkeypatch.setattr("sys.stdin.isatty", lambda: True)
    monkeypatch.setattr("sys.stdout.isatty", lambda: True)
    with monkeypatch.context() as m:
        m.setattr("capylab_setup.choose", lambda: ("ru",3,"выключи компьютер"))
        m.setattr("capylab_desktop.main", sent.append)
        m.setattr(os, "name", "nt")
        main([])
    assert sent == [["--language","ru","--permission-mode","3","--","выключи компьютер"]]


def test_windows_native_adapter_abi_and_dry_run(monkeypatch):
    import ctypes
    import os
    from unittest.mock import Mock

    if os.name != "nt":
        pytest.skip("native Windows ABI")
    from capylab_windows import INPUT, WindowsDesktop

    assert ctypes.sizeof(INPUT) == (40 if ctypes.sizeof(ctypes.c_void_p) == 8 else 28)
    desktop = WindowsDesktop.__new__(WindowsDesktop)
    desktop.preview_shutdown = True
    desktop.allow_shutdown = False
    desktop.require_desktop = Mock()
    monkeypatch.setattr("capylab_windows.subprocess.run", Mock(side_effect=AssertionError("Must not shut down")))
    desktop.shutdown()
    desktop.require_desktop.assert_called_once_with()
