import http.server
from pathlib import Path
import json
import os
import subprocess
import sys
import threading

import pytest

from capylab_cli import main
from capylab_skill import OFFICIAL_REPO, install_skill, skill_command


def test_skill_install_is_repeatable_and_keeps_user_edits(tmp_path):
    cmd = ["uv", "run", "--project", "path with spaces", "capylab"]
    assert install_skill(tmp_path, cmd) == {"codex": "installed", "claude-code": "installed"}
    codex = tmp_path / ".codex/skills/capylab/SKILL.md"
    claude = tmp_path / ".claude/skills/capylab/SKILL.md"
    assert codex.read_bytes() == claude.read_bytes()
    assert json.dumps(cmd) in codex.read_text()
    assert set(install_skill(tmp_path, cmd).values()) == {"already installed"}
    codex.write_text("custom")
    assert install_skill(tmp_path, cmd)["codex"].startswith("conflict:")
    assert codex.read_text() == "custom"


def test_verified_git_install_pins_commit(tmp_path):
    commit = "a" * 40
    metadata = {"url": OFFICIAL_REPO + ".git", "vcs_info": {"vcs": "git", "commit_id": commit}}
    assert skill_command(tmp_path, json.dumps(metadata)) == ["uvx", "--from", f"git+{OFFICIAL_REPO}@{commit}", "capylab"]
    metadata["url"] = "https://github.com/example/capylab"
    assert skill_command(tmp_path, json.dumps(metadata)) == ["uvx", "capylab"]


def test_invalid_protocol_fails_before_launch(capsys):
    with pytest.raises(SystemExit) as exc:
        main(["--read-url", "file:///private.txt"])
    assert exc.value.code == 1
    assert json.loads(capsys.readouterr().err)["ok"] is False


def test_cli_browses_fixture():
    chrome = os.environ.get("TEST_CHROMIUM")
    if not chrome:
        pytest.skip("set TEST_CHROMIUM to run the real Chromium smoke test")

    class Fixture(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(b"<title>CapyLab fixture</title><h1>Plum 642</h1>")

    with http.server.ThreadingHTTPServer(("127.0.0.1", 0), Fixture) as server:
        worker = threading.Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            url = f"http://127.0.0.1:{server.server_port}/"
            result = subprocess.run(
                [sys.executable, "-c", "from capylab_cli import main; main()",
                 "--read-url", url, "--headless", "--browser", chrome],
                cwd=Path(__file__).resolve().parents[1], capture_output=True, text=True, timeout=60, check=True,
            )
        finally:
            server.shutdown()
            worker.join()
    assert "Plum 642" in json.loads(result.stdout)["observation"]
