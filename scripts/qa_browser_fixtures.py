"""Exercise a real Chromium child over stdio on ephemeral local pages."""
import argparse
import asyncio
from collections import Counter
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import sys
import threading
from urllib.parse import urlsplit


class Site(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def do_GET(self):
        parts = urlsplit(self.path).path.strip("/").split("/")
        if len(parts) != 2 or not parts[1].isdigit():
            self.send_error(404)
            return
        family, token = parts
        if family == "redirect":
            self.send_response(302)
            self.send_header("Location", f"/title/{token}")
            self.end_headers()
            return
        status = 200
        if family == "error":
            status = 404
        heading = f"Страница {token} — қазақша — 日本語" if family == "unicode" else f"Page {token}"
        body = f"<html><head><meta charset='utf-8'><title>{heading}</title></head><body><h1>{heading}</h1>"
        if family == "scroll":
            body += "<div style='height:7000px'></div><p>Bottom stamp</p>"
        if family == "control":
            body += "<button type='button'>Benign control</button>"
        body += "</body></html>"
        encoded = body.encode()
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)


async def run(browser, network_url, cases_per_family):
    proc = await asyncio.create_subprocess_exec(
        sys.executable, "-c", "from capylab_cli import main; main()", "--stdio", "--allow-loopback", "--browser", browser,
        stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE,
    )
    verified = Counter()
    failures = []
    calls = 0

    async def req(method, params):
        nonlocal calls
        calls += 1
        identifier = str(calls)
        assert proc.stdin and proc.stdout
        proc.stdin.write((json.dumps({"id": identifier, "method": method, "params": params}) + "\n").encode())
        await proc.stdin.drain()
        reply = json.loads(await asyncio.wait_for(proc.stdout.readline(), 30))
        assert reply["id"] == identifier and reply["ok"], reply
        return reply["result"]["observation"]

    try:
        for i in range(cases_per_family):
            for family in ("title", "redirect", "unicode", "error", "scroll", "control"):
                try:
                    url = f"{network_url}/{family}/{i}"
                    result = await req("open_url", {"url": url})
                    expected_title = f"Страница {i} — қазақша — 日本語" if family == "unicode" else f"Page {i}"
                    assert f"Title: {expected_title}" in result
                    expected_url = f"{network_url}/title/{i}" if family == "redirect" else url
                    assert f"URL: {expected_url}" in result
                    if family == "error":
                        assert "HTTP status: 404" in result
                    if family == "scroll":
                        assert "(end of page)" not in result
                        scrolled = await req("scroll", {"direction": "bottom"})
                        assert "(end of page)" in scrolled and "Bottom stamp" in scrolled
                    if family == "control":
                        assert "PAGE CONTROLS (read-only)" in result and "Benign control" in result
                        assert "Actions: click" not in result
                except (AssertionError, ValueError, TimeoutError, asyncio.TimeoutError) as exc:
                    failures.append({"family":family, "index":i, "error":repr(exc)})
                    if proc.returncode is not None:
                        return verified, failures, calls
                else:
                    verified[family] += 1
    finally:
        if proc.stdin:
            proc.stdin.close()
        try:
            await asyncio.wait_for(proc.wait(), 10)
        except (TimeoutError, asyncio.TimeoutError):
            if proc.returncode is None:
                proc.kill()
                await proc.wait()
    return verified, failures, calls


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--browser", required=True)
    parser.add_argument("--cases-per-family", type=int, default=5)
    parser.add_argument("--json", type=Path)
    opt = parser.parse_args()
    if not 1 <= opt.cases_per_family <= 20:
        parser.error("--cases-per-family must be between 1 and 20")
    with ThreadingHTTPServer(("127.0.0.1", 0), Site) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            verified, failures, calls = asyncio.run(run(opt.browser, f"http://127.0.0.1:{server.server_port}", opt.cases_per_family))
        finally:
            server.shutdown()
            thread.join()
    record = {"evidence_kind":"real Chromium, loopback fixture sites; model not used", "calls":calls,
              "total":6*opt.cases_per_family, "passed":sum(verified.values()),
              "passed_by_family":dict(verified), "failures":failures}
    output = json.dumps(record, indent=2)
    if opt.json:
        opt.json.write_text(output + "\n", encoding="utf-8")
    print(output)
    return int(bool(failures))


if __name__ == "__main__":
    raise SystemExit(main())
