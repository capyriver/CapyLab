"""Packaged entry point for the browser-only version of CapyLab."""
from __future__ import annotations

import atexit
import signal
import sys

from capylab_agent import main as agent_main
from capylab_browser_core import __version__, cleanup_all, cleanup_stale_dirs
from capylab_skill import FLAGS as SKILL_FLAGS, main as skill_main


def _shutdown(signum, _frame):
    cleanup_all()
    raise SystemExit(128 + signum)


def main(argv: list[str] | None = None) -> None:
    args = list(sys.argv[1:] if argv is None else argv)
    if args == ["--version"]:
        print(f"capylab {__version__}")
        return
    if args and args[0] == "agent":
        args.pop(0)
    elif args and args[0] in {"mcp", "ui", "init", "check"}:
        sys.exit(f"capylab: {args[0]} is not available in the browser-only edition. Run capylab --help.")
    if argv is None:
        cleanup_stale_dirs()
        atexit.register(cleanup_all)
        for sig in (signal.SIGTERM, getattr(signal, "SIGHUP", None)):
            if sig is not None:
                signal.signal(sig, _shutdown)
    if args and args[0].split("=", 1)[0] in SKILL_FLAGS:
        skill_main(args)
    else:
        agent_main(args)
