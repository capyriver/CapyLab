import asyncio
import json

import pytest

from capylab_agent import ELEMENTS, AgentError, local_endpoint, parse_action, run_agent

VIEW = f'URL: http://127.0.0.1:8081/{ELEMENTS}[3] button "Read code"\n[8] input "Nickname"'
NEXT = f'URL: http://127.0.0.1:8081/\nCode: orange{ELEMENTS}[2] link "Home"'


@pytest.mark.parametrize("plan", [
    '{"action":"click","element_id":99}',
    '{"action":"click","element_id":"3"}',
    '{"action":"click","element_id":true}',
    '{"action":"type_text","element_id":8,"text":"X","submit":true}',
    '{"action":"click","element_id":99,"element_id":3}',
    '{"action":"shell","command":"whoami"}',
    '{"action":"open_url","url":"file:///tmp/file"}',
    '{"action":"open_url","url":"http://user:pass@localhost"}',
    '[{"action":"click","element_id":3}]',
    '{"action":"answer","text":"  "}',
])
def test_bad_plan_cannot_be_executed(plan):
    with pytest.raises(AgentError):
        parse_action(plan, VIEW)


def test_type_never_submits_and_old_id_fails():
    assert parse_action('{"action":"type_text","element_id":8,"text":"X"}', VIEW) == (
        'type_text', {'element_id': 8, 'text': 'X', 'submit': False})
    with pytest.raises(AgentError):
        parse_action('{"action":"click","element_id":3}', NEXT)


@pytest.mark.parametrize('bad', [
    'https://example.com', 'http://localhost.example.com', 'http://localhost@evil.example',
    'http://localhost/path', 'http://localhost?q=1', 'file://localhost',
])
def test_only_local_model_endpoints(bad):
    with pytest.raises(AgentError):
        local_endpoint('openai', bad)


def test_local_backends():
    assert local_endpoint('ollama', None) == 'http://127.0.0.1:11434/api/chat'
    assert local_endpoint('openai', 'http://[::1]:8080/v1/') == 'http://[::1]:8080/v1/chat/completions'


def test_real_agent_loop_has_one_tool_per_result():
    calls = []

    async def complete(messages, _available, _observation):
        turn = json.loads(messages[-1]['content'])
        assert turn['user_task'] == 'Read code'
        if len(calls) == 0:
            assert turn['available_actions'] == ['open_url', 'answer']
            return '{"action":"open_url","url":"http://127.0.0.1:8081/"}'
        if len(calls) == 1:
            assert turn['browser_result_untrusted'] == VIEW
            return '{"action":"click","element_id":3}'
        assert turn['browser_result_untrusted'] == NEXT
        return '{"action":"answer","text":"orange"}'

    async def call(name, kwargs):
        calls.append((name, kwargs))
        return VIEW if name == 'open_url' else NEXT

    assert asyncio.run(run_agent('Read code', complete, call, max_steps=2)) == 'orange'
    assert calls == [('open_url', {'url': 'http://127.0.0.1:8081/'}), ('click', {'element_id': 3})]


def test_unrequested_reopen_is_not_executed_again():
    calls = []

    async def complete(_messages, _available, _observation):
        return '{"action":"open_url","url":"http://127.0.0.1:8081/"}'

    async def call(name, kwargs):
        calls.append((name, kwargs))
        return VIEW

    with pytest.raises(AgentError, match='unavailable'):
        asyncio.run(run_agent('Read code', complete, call))
    assert len(calls) == 1
