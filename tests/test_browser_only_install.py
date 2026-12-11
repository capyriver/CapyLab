"""Contract tests for the standalone CapyLab distribution and short CLI."""

import builtins
from email.parser import BytesParser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import threading
import zipfile

import pytest


ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize(("platform", "display", "wayland", "headless", "watch"), [
    ("win32", None, None, None, True),
    ("darwin", None, None, None, True),
    ("linux", ":99", None, None, True),
    ("linux", None, "wayland-0", None, True),
    ("linux", None, None, None, False),
    ("linux", ":99", None, "1", False),
])
def test_short_invocation_prompts_and_uses_local_model(monkeypatch, capsys, platform, display, wayland, headless, watch):
    import capylab_agent
    import capylab_cli

    monkeypatch.setattr(capylab_agent.sys, "platform", platform)
    for name, value in (("DISPLAY", display), ("WAYLAND_DISPLAY", wayland), ("CAPYLAB_HEADLESS", headless)):
        if value is None:
            monkeypatch.delenv(name, raising=False)
        else:
            monkeypatch.setenv(name, value)
    monkeypatch.setenv("CAPYLAB_MODEL", "my-local-model")
    prompts = []

    def prompt(label):
        prompts.append(label)
        return "  Open https://example.com and read the heading.  "

    async def connect(args):
        assert args.model == "my-local-model"
        assert args.watch is watch
        assert args.backend == "ollama"
        assert args.task == "Open https://example.com and read the heading."
        return "Example Domain"

    monkeypatch.setattr(builtins, "input", prompt)
    monkeypatch.setattr(capylab_agent, "connect", connect)
    capylab_cli.main([])
    assert len(prompts) == 1
    assert capsys.readouterr().out.strip() == "Example Domain"


@pytest.mark.parametrize("leading_args", [[], ["agent"]])
def test_explicit_task_and_compatibility_alias(monkeypatch, leading_args, capsys):
    import capylab_agent
    import capylab_cli

    async def connect(args):
        assert args.model == "fixture-model"
        assert args.backend == "openai"
        assert args.base_url == "http://127.0.0.1:8080"
        assert args.task == "Find the page heading"
        return "Fixture heading"

    def should_not_prompt(_):
        pytest.fail("An explicit task must not prompt for input")

    monkeypatch.setattr(builtins, "input", should_not_prompt)
    monkeypatch.setattr(capylab_agent, "connect", connect)
    capylab_cli.main([
        *leading_args, "--model", "fixture-model", "--backend", "openai",
        "--base-url", "http://127.0.0.1:8080", "Find the page heading",
    ])
    assert capsys.readouterr().out.strip() == "Fixture heading"


@pytest.mark.parametrize("arg, expected", [("--help", "--model"), ("--version", "capylab")])
def test_loads_in_process_without_any_mcp_package(arg, expected):
    proc = _run_guarded_cli([arg])
    assert proc.returncode == 0, proc.stderr
    assert expected in proc.stdout
    if arg == "--help":
        assert "--backend" in proc.stdout
        assert "--watch" not in proc.stdout


def _run_guarded_cli(args, timeout=15, cwd=ROOT, pythonpath=None):
    guard = """
import importlib.abc
import sys

class NoMcp(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        if fullname.partition('.')[0] in {'mcp', 'browser_mcp'}:
            raise ModuleNotFoundError(f'Unexpected MCP dependency: {fullname}', name=fullname)

sys.meta_path.insert(0, NoMcp())
from capylab_cli import main
main(sys.argv[1:])
"""
    env = None if pythonpath is None else {**os.environ, "PYTHONPATH": str(pythonpath)}
    return subprocess.run(
        [sys.executable, "-c", guard, *args],
        cwd=cwd,
        env=env,
        text=True,
        capture_output=True,
        timeout=timeout,
        check=False,
    )


@pytest.mark.parametrize("legacy", ["mcp", "ui", "init", "check"])
def test_removed_commands_stop_before_contacting_model(monkeypatch, legacy):
    import capylab_agent
    import capylab_cli

    async def connect(_):
        pytest.fail("Removed commands must not call the local model")

    monkeypatch.setattr(capylab_agent, "connect", connect)
    with pytest.raises(SystemExit) as stopped:
        capylab_cli.main([legacy])
    assert stopped.value.code != 0


def test_browser_only_wheel_excludes_mcp_dependencies_and_entrypoint(tmp_path):
    artifact = os.environ.get("CAPYLAB_TEST_WHEEL")
    if not artifact:
        pytest.skip("set CAPYLAB_TEST_WHEEL to verify the build artifact")

    artifact = Path(artifact).resolve()
    with zipfile.ZipFile(artifact) as wheel:
        files = wheel.namelist()
        metadata_path, = [name for name in files if name.endswith(".dist-info/METADATA")]
        entry_path, = [name for name in files if name.endswith(".dist-info/entry_points.txt")]
        metadata = BytesParser().parsebytes(wheel.read(metadata_path))
        entries = wheel.read(entry_path).decode()

    names = {
        re.match(r"[A-Za-z0-9._-]+", req).group().lower().replace("_", "-")
        for req in metadata.get_all("Requires-Dist", [])
    }
    assert metadata["Name"].casefold() == "capylab"
    assert "mcp" not in names
    assert "fastmcp" not in names
    assert re.search(r"^capylab\s*=\s*capylab_cli:main\s*$", entries, re.MULTILINE)
    assert not re.search(r"^(?:capybrowser|browser-mcp)\s*=", entries, re.MULTILINE)
    assert "capylab_cli.py" in files
    assert "capylab_browser_core.py" in files
    assert "capylab_watch_art.py" in files
    assert "browser_mcp.py" not in files
    # Import from the actual wheel outside the checkout; fail if it tries MCP.
    proc = _run_guarded_cli(["--help"], cwd=tmp_path, pythonpath=artifact)
    assert proc.returncode == 0, proc.stderr
    assert "--backend" in proc.stdout


def test_real_chromium_via_local_model_endpoint_without_mcp():
    from capylab_browser_core import find_browser

    browser = os.environ.get("CAPYLAB_TEST_BROWSER") or (find_browser() if os.environ.get("CI") else None)
    if not browser:
        pytest.skip("set CAPYLAB_TEST_BROWSER to the local Chromium executable")
    calls = []
    watched = os.environ.get("CAPYLAB_HEADLESS") != "1" and (
        not sys.platform.startswith("linux") or os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY"))
    receipt = "Receipt X47 with cursor" if watched else "Receipt X47 without cursor"

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path != "/":
                self.send_error(404)
                return
            body = b"""<title>Browser-only fixture</title><button onclick="
                const ui=document.querySelector('[data-capylab-watch]')?._capylabWatchUI;
                const visible=ui?.cursor.dataset.shape==='hand' && ui.cursor.offsetWidth===32;
                const result=document.createElement('p');
                result.textContent='Receipt X47 '+(visible?'with cursor':'without cursor');
                this.replaceWith(result);
                ">Reveal receipt</button>"""
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            self.wfile.write(body)

        def do_POST(self):
            if self.path != "/v1/chat/completions":
                self.send_error(404)
                return
            payload = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            task = json.loads(payload["messages"][-1]["content"])
            observation = task["browser_result_untrusted"]
            if not observation:
                calls.append("open")
                action = {"action": "open_url", "url": f"http://127.0.0.1:{self.server.server_port}/"}
            elif receipt in observation:
                calls.append("answer")
                action = {"action": "answer", "text": receipt}
            elif match := re.search(r'^\[(\d+)\] button "Reveal receipt"', observation, re.MULTILINE):
                calls.append("click")
                action = {"action": "click", "element_id": int(match[1])}
            else:
                self.send_error(500, "Unexpected browser observation")
                return
            body = json.dumps({"choices": [{"message": {"content": json.dumps(action)}}]}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *_):
            pass

    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        origin = f"http://127.0.0.1:{server.server_port}"
        try:
            proc = _run_guarded_cli(
                ["--browser", browser, "--backend", "openai", "--base-url", origin,
                 "--model", "fixture-model", f"Open {origin}/ and click Reveal receipt."],
                timeout=60,
            )
        finally:
            server.shutdown()
            thread.join()
    assert proc.returncode == 0, proc.stderr
    assert proc.stdout.strip() == receipt
    assert calls == ["open", "click", "answer"]


def test_real_chromium_reads_the_requested_title_once():
    from capylab_browser_core import find_browser

    browser = os.environ.get("CAPYLAB_TEST_BROWSER") or (find_browser() if os.environ.get("CI") else None)
    if not browser:
        pytest.skip("set CAPYLAB_TEST_BROWSER to the local Chromium executable")
    visits = []

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path != "/":
                self.send_error(404)
                return
            visits.append("page")
            body = b"<title>Verified page title</title><h1>Different visible heading</h1><a href='/wrong'>Don't follow</a>"
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            self.wfile.write(body)

        def do_POST(self):
            visits.append("model")
            self.send_error(500, "A direct page title should not require model output")

        def log_message(self, *_):
            pass

    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        origin = f"http://127.0.0.1:{server.server_port}"
        try:
            proc = _run_guarded_cli(
                ["--browser", browser, "--backend", "openai", "--base-url", origin,
                 "--model", "fixture-model", "--trace", f"Открой {origin}/ и скажи заголовок страницы"],
                timeout=60,
            )
        finally:
            server.shutdown()
            thread.join()
    assert proc.returncode == 0, proc.stderr
    assert proc.stdout.strip() == "Verified page title"
    assert proc.stderr.strip() == "-> open_url"
    assert visits == ["page"]
