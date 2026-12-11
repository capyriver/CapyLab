import argparse
import asyncio
import builtins

import capylab_agent as agent


def test_visible_browser_waits_for_enter_before_closing_and_prints_result(monkeypatch, capsys):
    events = []

    class Browser:
        def __init__(self, path, show_browser):
            assert show_browser

        async def close(self):
            events.append("closed")

    async def run(*_args):
        return "observed title"

    def press_enter(prompt):
        assert "Enter" in prompt
        assert not events
        events.append("enter")
        return ""

    monkeypatch.setattr(agent, "BrowserSession", Browser)
    monkeypatch.setattr(agent, "run_agent", run)
    monkeypatch.setattr(builtins, "input", press_enter)
    args = argparse.Namespace(backend="openai", base_url="http://127.0.0.1:8080", model="model",
                              browser=None, show_browser=True, trace=False, task="read",
                              max_steps=2, keep_open=True)
    assert asyncio.run(agent.connect(args)) is None
    assert capsys.readouterr().out == "observed title\n"
    assert events == ["enter", "closed"]

    events.clear()
    args.keep_open = False
    assert asyncio.run(agent.connect(args)) == "observed title"
    assert events == ["closed"]
