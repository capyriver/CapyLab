"""Private Chromium-loopback stress runner for Watch.

Run from repository root: python tests/stress_watch_cursor.py --browser PATH.
The 10,000 checks are Chromium DOM hit-test assertions. Native interaction
and high-level end-to-end command counts are reported independently.
"""
from __future__ import annotations

import argparse
import asyncio
from collections import Counter
from hashlib import sha256
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import re
import sys
import threading
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from capylab_browser import BrowserSession  # noqa: E402


FIXTURE = b"""<!doctype html><meta charset="utf-8"><title>Prism Watch stress fixture</title>
<style>
*{box-sizing:border-box} body{margin:0;padding:16px}
#pad{display:grid;grid-template-columns:repeat(10,1fr);gap:3px;margin:12px 0}
.stress-cell{height:30px;background:#eee;border:1px solid #444}
button:hover{background:#ff6363}
</style>
<h1>Prism Watch stress fixture</h1>
<button id="primary">Reveal proof</button>
<input id="nickname" aria-label="Nickname">
<div id="pad" aria-hidden="true"></div>
<div style="height:3000px"></div><p id="proof">Bottom proof</p>
<script>
window.watchProbe = {click:0, down:0, move:0, over:0, scroll:0, pulse:false};
for (let i=0;i<100;i++) {
  const box=document.createElement('div'); box.className='stress-cell';
  box.dataset.stressCell=String(i); document.querySelector('#pad').appendChild(box);
}
const button=document.querySelector('#primary');
button.addEventListener('pointerover',e=>{if(e.isTrusted) watchProbe.over++});
button.addEventListener('pointermove',e=>{if(e.isTrusted) watchProbe.move++});
button.addEventListener('pointerdown',e=>{
  if (!e.isTrusted) return;
  watchProbe.down++;
  const host=document.querySelector('[data-capylab-watch]');
  const ui=host?._capylabWatchUI;
  watchProbe.pulse=!!ui?.shadow.querySelector('[data-capylab-pulse="click"]');
});
button.addEventListener('click',e=>{if(e.isTrusted) watchProbe.click++});
window.addEventListener('scroll',()=>watchProbe.scroll++);
</script>"""


class LoopbackPage(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/":
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; "
            "connect-src 'none'; form-action 'none'; base-uri 'none'",
        )
        self.send_header("Content-Length", str(len(FIXTURE)))
        self.end_headers()
        self.wfile.write(FIXTURE)

    def log_message(self, *_):
        pass


_ELEMENTS = re.compile(r'\[(\d+)\] button "Reveal proof"')
_HIT_TESTS = """((first, count, drawX, drawY) => {
    const host=document.querySelector('[data-capylab-watch]');
    const cells=[...document.querySelectorAll('.stress-cell')];
    const style=host&&getComputedStyle(host);
    const passive=!!host&&host.inert&&host.getAttribute('aria-hidden')==='true'
                  &&style.pointerEvents==='none';
    const ui=host?._capylabWatchUI;
    const closedShadow=!!host&&host.shadowRoot===null&&!!ui?.shadow;
    const cursor=ui?.cursor;
    const translate=new DOMMatrix(cursor?.style.transform||'none');
    const arrowVisible=cursor?.dataset.shape==='arrow'&&cursor?.style.opacity==='1'
        &&cursor.getBoundingClientRect().width===32
        &&Math.abs(translate.m41-drawX+2)<0.02&&Math.abs(translate.m42-drawY+2)<0.02;
    for(let i=0; i<count; i++){
        const key=first+i, expected=cells[(key*37+13)%cells.length];
        const bounds=expected.getBoundingClientRect();
        // Cover every element and vary the hit-point for all later passes.
        const x=bounds.left+2+(key*29%101)/101*(bounds.width-4);
        const y=bounds.top+2+(key*11%97)/97*(bounds.height-4);
        const actual=document.elementFromPoint(x,y);
        if (!passive || !closedShadow || !arrowVisible || actual!==expected) {
            return {checks:i+1, failure:{key,x,y,passive,closedShadow,arrowVisible,
              expected:expected.dataset.stressCell,actual:actual?.dataset?.stressCell??null}};
        }
    }
    return {checks:count, failure:null};
})"""


async def point(browser, fixture_selector):
    selector = json.dumps(fixture_selector)
    return await browser.eval(f"""(() => {{
      const box = document.querySelector({selector}).getBoundingClientRect();
      return {{x: box.x+box.width/2, y: box.y+box.height/2}};
    }})()""")


async def visual_state(browser):
    return await browser.eval("""(() => {
        const host=document.querySelector('[data-capylab-watch]');
        const cursor=host?._capylabWatchUI.cursor;
        return {action:host?.dataset.capylabWatch,
                shape:cursor?.dataset.shape,direction:cursor?.dataset.direction,
                opacity:cursor?.style.opacity,cursorWidth:cursor?.getBoundingClientRect().width};
    })()""")


async def run(browser_path, headed, count, cycles, origin):
    watched = BrowserSession(path=browser_path, watch=True)
    stats = Counter()
    b = watched._browser
    b.headed = headed
    try:
        observation = await watched.call("open_url", {"url": origin})
        assert "Prism Watch stress fixture" in observation
        assert "CapyLab Watch" not in observation
        stats["e2e_open_url"] += 1
        assert b.cdp is not None
        for i in range(cycles):
            loc = await point(b, "#primary")
            # Move outside the control first to force a new trusted hover.
            await b.cdp.send("Input.dispatchMouseEvent", {"type": "mouseMoved", "x": 1, "y": 1})
            before = await b.eval("window.watchProbe.over")
            await b.cdp.send("Input.dispatchMouseEvent", {"type": "mouseMoved", **loc})
            native_hover = await b.eval("""({
                count:window.watchProbe.over,
                hover:document.querySelector('#primary').matches(':hover')
            })""")
            assert native_hover == {"count": before + 1, "hover": True}, (i, native_hover)
            stats["native_pointer_hover"] += 1

            observation = await watched.call("click", {"element_id": int(_ELEMENTS.search(observation)[1])})
            clicks = await b.eval("window.watchProbe")
            state = await visual_state(b)
            assert clicks["click"] == i + 1 and clicks["down"] == i + 1, (i, clicks)
            assert clicks["pulse"], (i, "click pulse missing at trusted pointerdown")
            assert state["shape"] == "hand" and state["action"] == "click", (i, state)
            assert state["opacity"] == "1" and abs(state["cursorWidth"] - 32) < 0.1, (i, state)
            assert "CapyLab Watch" not in observation
            stats["e2e_click"] += 1

            field = await point(b, "#nickname")
            await b.show_watch("type_text", **field)
            text_state = await visual_state(b)
            assert text_state["shape"] == "text", (i, text_state)
            stats["browser_visual_text_shape"] += 1

            await watched.call("scroll", {"direction": "bottom"})
            scroll_state = await visual_state(b)
            assert await b.eval("window.scrollY") > 1000
            assert scroll_state["shape"] == "scroll" and scroll_state["action"] == "scroll", (i, scroll_state)
            assert scroll_state["direction"] in ("bottom", "down"), (i, scroll_state)
            stats["e2e_scroll_bottom"] += 1
            observation = await watched.call("scroll", {"direction": "top"})
            assert await b.eval("window.scrollY") == 0
            assert (await visual_state(b))["direction"] in ("top", "up")
            stats["e2e_scroll_top"] += 1

        # Use 100 separately drawn cursor locations across a hundred-cell grid.
        # Each batch independently proves that every tested point hits the page
        # element despite the fixed, top-z-index cursor/feedback host.
        for n in range(0, count, 100):
            n_checks = min(100, count - n)
            loc = await point(b, f'[data-stress-cell="{(n // 100) % 100}"]')
            await b.show_watch("click", **loc)
            result = await b.eval(f"({_HIT_TESTS})({n},{n_checks},{loc['x']},{loc['y']})")
            assert result["checks"] == n_checks and result["failure"] is None, (n, result)
            stats["chromium_passive_hit_checks"] += n_checks
            stats["chromium_hit_batches"] += 1
        assert stats["chromium_passive_hit_checks"] == count
        return dict(stats)
    finally:
        await watched.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--browser", required=True, help="Local Chromium executable")
    parser.add_argument("--headed", action="store_true", help="Requires a graphical desktop")
    parser.add_argument("--checks", type=int, default=10_000)
    parser.add_argument("--cycles", type=int, default=12)
    args = parser.parse_args()
    if args.checks < 1 or args.cycles < 1:
        parser.error("--checks and --cycles must be positive")
    started = time.monotonic()
    with ThreadingHTTPServer(("127.0.0.1", 0), LoopbackPage) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        origin = f"http://127.0.0.1:{server.server_port}/"
        try:
            stats = asyncio.run(run(args.browser, args.headed, args.checks, args.cycles, origin))
        finally:
            server.shutdown()
            thread.join()
    code = Path(__file__).resolve().parents[1] / "capylab_browser_core.py"
    print(json.dumps({"result": "pass", "headed": args.headed, "fixture": "loopback",
                      "browser_core_sha256": sha256(code.read_bytes()).hexdigest(),
                      "seconds": round(time.monotonic() - started, 2), **stats}, sort_keys=True))


if __name__ == "__main__":
    main()
