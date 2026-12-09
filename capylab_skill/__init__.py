"""Opt-in local skill for Codex and Claude Code, with a read-only browser CLI."""
from __future__ import annotations

import argparse
import asyncio
from importlib.metadata import PackageNotFoundError, distribution
import json
import os
from pathlib import Path
import re
import sys
from tempfile import NamedTemporaryFile
import unicodedata

from capylab_browser import BrowserActionError, BrowserSession, _action_parameters

FLAGS = frozenset({"--install-skill", "--read-url", "--search-web"})


OFFICIAL_REPO = "https://github.com/capyriver/CapyLab"
PREVIEW_COMMIT = "c2c6fa7478d76454045fdb8fd7a3671782aa9d39"
PYPI_COMMAND = ["uvx", "capylab"]


def skill_command(source: Path, install_metadata: str | None) -> list[str]:
    if (source / "pyproject.toml").is_file() and (source / "capylab_cli.py").is_file():
        return ["uv", "run", "--project", str(source), "capylab"]
    try:
        direct = json.loads(install_metadata or "{}")
        url = direct.get("url", "")
        vcs = direct.get("vcs_info", {})
        commit = vcs.get("commit_id", "")
        if vcs.get("vcs") == "git" and url.removeprefix("git+").rstrip("/").removesuffix(".git") == OFFICIAL_REPO:
            if re.fullmatch(r"[a-f0-9]{40}", commit):
                return ["uvx", "--from", f"git+{OFFICIAL_REPO}@{commit}", "capylab"]
    except (AttributeError, TypeError, ValueError):
        pass
    return PYPI_COMMAND.copy()


def install_skill(home: Path, command: list[str], codex_home: Path | None = None) -> dict[str, str]:
    template = Path(__file__).with_name("SKILL.md").read_text(encoding="utf-8")
    def render(argv: list[str]) -> bytes:
        return template.replace("{{COMMAND}}", json.dumps(argv)).encode("utf-8")

    contents = render(command)
    preview = render(["uvx", "--from", f"git+{OFFICIAL_REPO}@{PREVIEW_COMMIT}", "capylab"])
    result = {}
    locations = {
        "codex": (codex_home or home / ".codex") / "skills",
        "claude-code": home / ".claude" / "skills",
    }
    for host, root in locations.items():
        folder = root / "capylab"
        folder.mkdir(parents=True, exist_ok=True)
        if folder.is_symlink() or folder.resolve().parent != root.resolve():
            result[host] = "conflict: skill folder is a link; unchanged"
            continue
        dest = folder / "SKILL.md"
        try:
            with dest.open("xb") as file:
                file.write(contents)
        except FileExistsError:
            existing = dest.read_bytes() if not dest.is_symlink() and dest.is_file() else None
            if existing == contents:
                result[host] = "already installed"
            elif existing == preview and command == PYPI_COMMAND:
                # Replace only the exact, unchanged preview and only on a stable install.
                with NamedTemporaryFile(dir=folder, delete=False) as temp:
                    tmp_path = Path(temp.name)
                    try:
                        temp.write(contents)
                        temp.close()
                        if not dest.is_symlink() and dest.is_file() and dest.read_bytes() == preview:
                            tmp_path.replace(dest)
                            result[host] = "updated preview"
                        else:
                            result[host] = "conflict: existing skill not overwritten"
                    finally:
                        temp.close()
                        tmp_path.unlink(missing_ok=True)
            else:
                result[host] = "conflict: existing skill not overwritten"
        else:
            result[host] = "installed"
    return result


async def observe(action: str, argument: dict, browser: str | None, show: bool) -> str:
    _action_parameters(action, argument)
    session = BrowserSession(browser, watch=show)
    try:
        return await asyncio.wait_for(session.call(action, argument), timeout=45)
    finally:
        await session.close()


def main(argv: list[str]) -> None:
    parser = argparse.ArgumentParser(prog="capylab", description="Install the CapyLab skill or read public web pages.")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--install-skill", action="store_true")
    mode.add_argument("--read-url", metavar="URL")
    mode.add_argument("--search-web", metavar="QUERY")
    parser.add_argument("--browser", metavar="PATH")
    parser.add_argument("--headless", action="store_true")
    args = parser.parse_args(argv)
    if args.install_skill:
        if args.browser or args.headless:
            parser.error("Browser flags are not used when installing a skill.")
        source = Path(__file__).resolve().parents[1]
        try:
            direct = distribution("capylab").read_text("direct_url.json")
        except PackageNotFoundError:
            direct = None
        command = skill_command(source, direct)
        codex_home = os.environ.get("CODEX_HOME")
        try:
            result = install_skill(Path.home(), command, Path(codex_home).expanduser() if codex_home else None)
        except OSError as exc:
            parser.exit(1, f"capylab: could not finish installing skill: {exc.strerror}\n")
        print(json.dumps(result))
        if any(state.startswith("conflict:") for state in result.values()):
            raise SystemExit(1)
        return
    desktop = not sys.platform.startswith("linux") or bool(os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY"))
    show = desktop and not args.headless and os.environ.get("CAPYLAB_HEADLESS") != "1"
    if args.read_url is not None:
        action, argument = "open_url", {"url": args.read_url}
    else:
        action, argument = "web_search", {"query": args.search_web}

    def safe_text(value: str) -> str:
        # Keep normal formatting, but prevent terminal controls and bidi overrides.
        return "".join(ch for ch in value if ch in "\n\t" or unicodedata.category(ch) not in {"Cc", "Cf"})

    try:
        result = asyncio.run(observe(action, argument, args.browser, show))
    except TimeoutError:
        parser.exit(1, json.dumps({"ok": False, "error": "CapyLab timed out."}) + "\n")
    except (BrowserActionError, ValueError, OSError) as exc:
        parser.exit(1, json.dumps({"ok": False, "error": safe_text(str(exc))}) + "\n")
    print(json.dumps({"ok": True, **argument, "observation": safe_text(result)}))
