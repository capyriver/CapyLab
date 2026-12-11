"""Repeatable contract matrix. Uses fixtures, not a model or network traffic."""
import argparse
import asyncio
from collections import Counter
import io
import json
from pathlib import Path
import random

from capylab_agent import AgentError, run_agent
from capylab_stdio import MAX_OBSERVATION, serve

FAMILIES = (
    "capability_discovery", "invalid_envelope", "unicode_search", "missing_browser",
    "session_reset", "invalid_parameters", "recover_after_failure", "bounded_evidence",
    "planner_uses_observation", "planner_rejects_stale_control",
)


class BrowserFixture:
    def __init__(self):
        self.closed = False
        self.marker = None

    async def call(self, method, params):
        if method == "open_url":
            self.marker = params["url"].rsplit("/", 1)[-1]
        elif method == "web_search":
            self.marker = params["query"]
        if self.marker and self.marker.startswith("long-"):
            return "Title: " + self.marker + "\n" + "readable text " * 1000
        return f"Title: {self.marker}; {method}"

    async def close(self):
        self.closed = True


def frame(id_, method, **params):
    return {"id": id_, "method": method, "params": params}


def wire(requests):
    sessions = []

    def make():
        sessions.append(browser := BrowserFixture())
        return browser

    source = io.BytesIO(b"".join((json.dumps(x, ensure_ascii=False) + "\n").encode() for x in requests))
    sink = io.BytesIO()
    serve(source, sink, make, allow_loopback=True)
    replies = [json.loads(line) for line in sink.getvalue().splitlines()]
    assert len(replies) == len(requests)
    assert all(browser.closed for browser in sessions)
    assert all(response["id"] == request.get("id") for response, request in zip(replies, requests, strict=True))
    return replies, sessions


async def planner(token, fail):
    url = f"https://example.com/{token}"
    expected = f"Found source {token}"
    calls = []

    async def complete(_messages, _choices, observation):
        if not observation:
            return json.dumps({"action": "open_url", "url": url})
        if fail:
            return json.dumps({"action": "click", "element_id": 300})
        assert expected in observation
        return json.dumps({"action": "answer", "text": expected})

    async def call(action, params):
        calls.append((action, params))
        return f"URL: {url}\nTitle: Fixture\n--- TEXT ---\n{expected}\n--- ELEMENTS (use the [id] with click/type_text) ---\n[1] link \"Next\""

    try:
        actual = await run_agent(f"Read the paragraph at {url}", complete, call, max_steps=4)
    except AgentError:
        assert fail
    else:
        assert not fail and actual == expected
    assert calls == [("open_url", {"url": url})]


def case(family, token):
    url = f"http://127.0.0.1:8080/{token}"
    if family == "capability_discovery":
        (reply,), sessions = wire([frame(token, "capabilities")])
        assert reply["ok"] and not sessions and "open_url" in reply["result"]["methods"]
    elif family == "invalid_envelope":
        invalid = frame(token, "capabilities")
        invalid["extra"] = token
        (reply,), sessions = wire([invalid])
        assert reply["error"]["code"] == "invalid_request" and not sessions
    elif family == "unicode_search":
        query = f"Капибара қазақша 日本語 {token}"
        (reply,), sessions = wire([frame(token, "web_search", query=query)])
        assert query in reply["result"]["observation"] and len(sessions) == 1
    elif family == "missing_browser":
        (reply,), sessions = wire([frame(token, "scroll", direction="down")])
        assert reply["error"]["code"] == "no_browser" and not sessions
    elif family == "session_reset":
        replies, sessions = wire([frame("open", "open_url", url=url), frame(token, "reset"),
                                  frame("later", "go_back")])
        assert replies[0]["ok"] and replies[1]["result"] == {}
        assert replies[2]["error"]["code"] == "no_browser" and len(sessions) == 1
    elif family == "invalid_parameters":
        (reply,), sessions = wire([frame(token, "open_url", url=url, invalid_option=token)])
        assert reply["error"]["code"] == "invalid_params" and not sessions
    elif family == "recover_after_failure":
        replies, sessions = wire([frame("bad", "scroll", direction=token), frame(token, "open_url", url=url)])
        assert replies[0]["error"]["code"] == "invalid_params"
        assert token in replies[1]["result"]["observation"] and len(sessions) == 1
    elif family == "bounded_evidence":
        (reply,), sessions = wire([frame(token, "open_url", url=url.replace("/" + token, "/long-" + token))])
        assert len(reply["result"]["observation"]) == MAX_OBSERVATION and len(sessions) == 1
        assert token in reply["result"]["observation"]
    elif family == "planner_uses_observation":
        asyncio.run(planner(token, False))
    else:
        asyncio.run(planner(token, True))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases-per-family", type=int, default=1000)
    parser.add_argument("--seed", type=int, default=3100)
    parser.add_argument("--json", type=Path)
    opt = parser.parse_args()
    if not 1 <= opt.cases_per_family <= 10000:
        parser.error("--cases-per-family must be between 1 and 10000")
    rng = random.Random(opt.seed)
    passed = Counter()
    failures = []
    for family in FAMILIES:
        for i in range(opt.cases_per_family):
            token = f"{i:05d}-{rng.getrandbits(64):016x}"
            try:
                case(family, token)
            except Exception as exc:
                failures.append(dict(family=family, case=token, error=type(exc).__name__ + ": " + str(exc)))
            else:
                passed[family] += 1
    result = {"seed": opt.seed, "evidence_kind": "deterministic fixtures; no model or network",
              "total": len(FAMILIES) * opt.cases_per_family, "passed": sum(passed.values()),
              "passed_by_family": dict(passed), "failure_count": len(failures), "first_failures": failures[:20]}
    rendered = json.dumps(result, indent=2)
    if opt.json:
        opt.json.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)
    return int(bool(failures))


if __name__ == "__main__":
    raise SystemExit(main())
