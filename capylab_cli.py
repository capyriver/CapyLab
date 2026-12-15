"""Packaged entry point for the browser-only version of CapyLab."""
from __future__ import annotations

import atexit
import signal
import sys

from capylab_agent import main as agent_main
from capylab_browser_core import __version__, cleanup_all, cleanup_stale_dirs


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
    if not args and sys.stdin.isatty() and sys.stdout.isatty():
        import os
        from capylab_setup import choose

        try:
            language, permission, task = choose()
        except (KeyboardInterrupt, EOFError):
            return
        flags = ["--language", language, "--permission-mode", str(permission)]
        if os.name == "nt" and not task.lower().startswith("web:"):
            from capylab_desktop import main as desktop_main

            desktop_main([*flags, "--", task])
        else:
            agent_main([*flags, "--", task[4:].strip() if task.lower().startswith("web:") else task])
        return
    if args and args[0] == "--desktop":
        from capylab_desktop import main as desktop_main

        desktop_main(args[1:])
        return
    if args and args[0] == "--stdio":
        from capylab_stdio import main as stdio_main

        stdio_main(args[1:])
        return
    agent_main(args)
