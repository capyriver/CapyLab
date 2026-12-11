"""Small independent terminal client for CapyLab's local process protocol.

Run with CapyLab installed on PATH:
    python examples/terminal_chat_bridge.py

Type /open https://example.com, then /search example query, or /back.
In an existing local chat, expose only call() to the tool dispatcher and feed
the returned observation to your own model as untrusted browser evidence.
"""
from __future__ import annotations

import itertools
import json
import subprocess
import sys


class CapyLabTools:
    def __init__(self) -> None:
        self.process = subprocess.Popen(
            ["capylab", "--stdio"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            encoding="utf-8", shell=False,
        )
        self.ids = itertools.count(1)

    def call(self, method: str, **params: str) -> dict:
        if self.process.stdin is None or self.process.stdout is None:
            raise RuntimeError("CapyLab pipes are unavailable")
        call_id = str(next(self.ids))
        self.process.stdin.write(json.dumps({"id": call_id, "method": method, "params": params}) + "\n")
        self.process.stdin.flush()
        reply = self.process.stdout.readline()
        if not reply:
            raise RuntimeError("CapyLab closed the pipe")
        frame = json.loads(reply)
        if frame.get("id") != call_id:
            raise RuntimeError("Unexpected CapyLab response ID")
        if not frame["ok"]:
            return {"error": frame["error"]}
        return frame["result"]

    def close(self) -> None:
        try:
            if self.process.stdin is not None:
                self.process.stdin.close()
            self.process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            self.process.terminate()
            self.process.wait(timeout=10)
        finally:
            if self.process.stdout is not None:
                self.process.stdout.close()


def main() -> None:
    bridge = CapyLabTools()
    try:
        version = bridge.call("capabilities")["version"]
        print(f"CapyLab bridge v{version}. /open URL, /search QUERY, /back, /reset, /quit")
        for line in sys.stdin:
            command, _, value = line.strip().partition(" ")
            if command == "/open" and value:
                result = bridge.call("open_url", url=value)
            elif command == "/search" and value:
                result = bridge.call("web_search", query=value)
            elif command == "/back":
                result = bridge.call("go_back")
            elif command == "/reset":
                result = bridge.call("reset")
            elif command == "/quit":
                break
            else:
                print("Use /open URL, /search QUERY, /back, /reset or /quit.")
                continue
            print(result.get("observation", json.dumps(result, ensure_ascii=False)))
    finally:
        bridge.close()


if __name__ == "__main__":
    main()
