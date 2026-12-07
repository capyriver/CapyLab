#!/usr/bin/env python3
"""CapyLab Colab v2.0.0: local browser QA runner."""
from __future__ import annotations

import argparse
import asyncio
import html
import json
import os
import re
import sys
import tempfile
import threading
import time
from functools import partial
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Callable

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

MODEL = "Qwen/Qwen2.5-1.5B-Instruct"
REVISION = "989aa7980e4cf806f80c7fef2b1adb7bc71aa306"
CASES = (
    ("click", "Copper"), ("click", "Amber"), ("click", "Indigo"),
    ("select", "Large"), ("select", "Small"),
    ("scroll", "bottom"), ("link", "Shipping"), ("link", "Returns"),
)
Chooses = Callable[[str, dict[str, dict], str], str]

def page_for(kind, target):
    if kind == "click":
        return "".join(
            f"""<button onclick="document.getElementById('result').innerText='Selected: {item}'">{item} sample</button>"""
            for item in ("Amber", "Copper", "Indigo")
        ) + '<div id="result">No sample selected</div>'
    if kind == "select":
        return '''<label for="size">Sample size</label><select id="size" onchange="document.getElementById('result').innerText='Size: '+this.value"><option>Pick a size</option><option>Small</option><option>Large</option></select><div id="result">No size</div>'''
    if kind == "link":
        return '<a href="/Shipping">Shipping policy</a> <a href="/Returns">Returns policy</a>'
    return '<p>Scroll the catalog to find the verification receipt.</p><div style="height:2800px"></div><p>CAPYLAB END OF LOCAL CATALOG</p>'

class Handler(BaseHTTPRequestHandler):
    def __init__(self, kind, target, *args, **kwargs):
        self.kind, self.target = kind, target
        super().__init__(*args, **kwargs)
    def log_message(self, *_):
        pass
    def do_GET(self):
        if self.path == "/demo":
            markup = page_for(self.kind, self.target)
        elif self.kind == "link" and self.path in {"/Shipping", "/Returns"}:
            markup = f"<h1>Policy: {html.escape(self.path[1:])}</h1>"
        else:
            self.send_error(404)
            return
        body = f"<!doctype html><meta charset=utf-8><title>Local CapyLab test</title>{markup}".encode()
        self.send_response(200)
        self.send_header("Content-Type","text/html; charset=utf-8")
        self.send_header("Content-Length",str(len(body)))
        self.end_headers()
        self.wfile.write(body)

def find_id(view, label):
    matches = [
        int(m.group(1)) for line in view.splitlines() if label.lower() in line.lower()
        for m in [re.search(r"\[(\d+)\]", line)] if m
    ]
    if len(matches) != 1:
        raise RuntimeError(f"Expected one fresh browser element for {label!r}; got {len(matches)}: {view}")
    return matches[0]

def candidates(kind, view):
    if kind == "click":
        return {key: {"tool":"click","element_id":find_id(view,key+" sample")}
                for key in ("Amber","Copper","Indigo")}
    if kind == "select":
        eid = find_id(view, "Sample size")
        return {key: {"tool":"type_text","element_id":eid,"text":key,"submit":False}
                for key in ("Small","Large")}
    if kind == "link":
        return {key: {"tool":"click","element_id":find_id(view,key+" policy")}
                for key in ("Shipping","Returns")}
    return {key: {"tool":"scroll","direction":key} for key in ("top","bottom")}

async def run_suite(browser, chooser: Chooses, capylab="capylab", limit=None):
    rows = []
    with tempfile.TemporaryDirectory(prefix="capylab-v2-") as work:
        cfg = Path(work) / "local-only.yaml"
        cfg.write_text("browser:\n  allow_local_files: false\nmcp_servers: {}\n")
        params = StdioServerParameters(command=capylab,
            args=["--config",str(cfg), "--browser", str(browser)],
            cwd=work, env={"PATH":os.environ["PATH"]})
        async with stdio_client(params) as (reader, writer):
            async with ClientSession(reader, writer) as session:
                await session.initialize()
                async def call(tool, **args):
                    result = await session.call_tool(tool,args)
                    if result.isError:
                        raise RuntimeError(str(result.content))
                    return "\n".join(getattr(c,"text","") for c in result.content)
                for kind, target in CASES[:limit]:
                    start = time.monotonic()
                    server = ThreadingHTTPServer(("127.0.0.1",0),partial(Handler,kind,target))
                    thread = threading.Thread(target=server.serve_forever,daemon=True)
                    thread.start()
                    try:
                        view = await call("open_url",url=f"http://127.0.0.1:{server.server_port}/demo")
                        actions = candidates(kind,view)
                        selected = chooser(view,actions,target)
                        action = dict(actions[selected]) if selected in actions else {}
                        marker = {"click":f"Selected: {target}", "select":f"Size: {target}",
                                  "link":f"Policy: {target}", "scroll":"CAPYLAB END OF LOCAL CATALOG"}[kind]
                        passed = False
                        if action:
                            updated = await call(action.pop("tool"),**action)
                            passed = marker in updated and (kind != "scroll" or selected == "bottom")
                        rows.append({"task":kind,"target":target,"chosen":selected,"pass":passed,
                                     "seconds":round(time.monotonic()-start,3)})
                    finally:
                        server.shutdown()
                        server.server_close()
                        thread.join(timeout=2)
    return rows

def gpu_chooser():
    import torch
    if not torch.cuda.is_available():
        raise RuntimeError("Enable a GPU runtime. Model inference never falls back to CPU.")
    from transformers import AutoModelForCausalLM, AutoTokenizer
    tok = AutoTokenizer.from_pretrained(MODEL, revision=REVISION, trust_remote_code=False)
    model = AutoModelForCausalLM.from_pretrained(MODEL, revision=REVISION, torch_dtype=torch.float16, use_safetensors=True,
                                                 trust_remote_code=False).to("cuda").eval()
    @torch.inference_mode()
    def choose(view, actions, target):
        number_to_key = dict(enumerate(actions, 1))
        choices = "\n".join(f"{n}: {key} {actions[key]}" for n,key in number_to_key.items())
        messages = [{"role":"system","content":"Choose the action that achieves the goal. Reply with its option number only."},
                    {"role":"user","content":f"Goal: use {target}.\nActions:\n{choices}\nCurrent page:\n{view}"}]
        prompt = tok.apply_chat_template(messages, tokenize=True, add_generation_prompt=True, return_tensors="pt").to("cuda")
        output = model.generate(prompt,max_new_tokens=8,do_sample=False,pad_token_id=tok.eos_token_id)
        answer = tok.decode(output[0,prompt.shape[1]:],skip_special_tokens=True).strip()
        return number_to_key.get(int(answer),"invalid") if re.fullmatch(r"[1-9]",answer) else "invalid"
    return choose

def print_rows(rows):
    for row in rows:
        print(json.dumps(row,ensure_ascii=False))
    score = sum(row["pass"] for row in rows)
    print(f"PASS {score}/{len(rows)}")
    return score

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--browser", required=True, help="Local Chromium or Chrome executable")
    parser.add_argument("--capylab", default="capylab", help="CapyLab executable")
    parser.add_argument("--gpu", action="store_true", help="Use Qwen 1.5B on a CUDA GPU instead of the scripted smoke test")
    args = parser.parse_args()
    choice = gpu_chooser() if args.gpu else lambda view, actions, target: target
    rows = asyncio.run(run_suite(args.browser, choice, args.capylab))
    return 0 if print_rows(rows) == len(rows) else 1

if __name__ == "__main__":
    sys.exit(main())
