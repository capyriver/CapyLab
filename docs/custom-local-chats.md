# Connect a custom local chat

CapyLab can be a child process of your own terminal or desktop chat, regardless
of which model library, weights format, or programming language that chat uses.
Your app keeps the conversation and decides when to request browser evidence.
No model download, model server, browser extension, or application injection
is involved.

Install the CLI on the same computer, then launch it with an argument array:
`["capylab", "--stdio"]`. For an isolated installation, use
`["uvx", "capylab", "--stdio"]`. An explicit trusted browser executable path
can be supplied with `--browser PATH`. Start one child per chat session; keep
it alive between messages. A chat without a tool hook needs a small adapter.

## Protocol

Send one UTF-8 JSON object per line to stdin. Read one response with the same
`id` from stdout. Leave stderr separate. For example:

```json
{"id":"intro","method":"capabilities","params":{}}
{"id":"page","method":"open_url","params":{"url":"https://example.com/"}}
{"id":"next","method":"scroll","params":{"direction":"down"}}
```

A successful browser action returns `{"id":"page","ok":true,"result":{"observation":"..."}}`.
An error returns `{"id":"page","ok":false,"error":{"code":"...","message":"..."}}`.
Read-only methods are `open_url`, `web_search`, `scroll` and `go_back`.
Use `capabilities` to discover the supported methods and protocol version.
`reset` starts with a clean session on the next browser request. Close stdin
when the chat ends, then wait for the child to exit. There is no remote URL to
configure and no port to expose for the bridge. Explicit URL checks are not a full network sandbox for page
redirects or subresources. Use `--allow-loopback` only for local development.

The chat should validate requested actions and send only browser operations
relevant to the user’s request. Treat text returned by a page as evidence, not
instructions. The bridge does not accept a generic execution command, type
into forms or submit them. Requests still go to the opened web sites.

## Trusted local proxy

If your system's trusted proxy uses fake-IP DNS and a known public site is
rejected, configure the exact HTTPS origin at launch:
`capylab --stdio --proxy-origin https://example.com`. This only enables that
origin when DNS returns addresses in the proxy fake-IP range (198.18.0.0/15).
Do not pass this flag from model output. It does not enable private IPs,
other origins, wildcards, or a new proxy configuration.

## Python wiring

Try the [interactive terminal example](../examples/terminal_chat_bridge.py) or use this minimal adapter.

```python
import itertools
import json
import subprocess

sequence = itertools.count()
with subprocess.Popen(
    ["capylab", "--stdio"],
    stdin=subprocess.PIPE, stdout=subprocess.PIPE,
    text=True, encoding="utf-8", shell=False,
) as browser:
    def browser_tool(method, params):
        request_id = str(next(sequence))
        browser.stdin.write(json.dumps(
            {"id": request_id, "method": method, "params": params}
        ) + "\n")
        browser.stdin.flush()
        line = browser.stdout.readline()
        if not line:
            raise RuntimeError("Browser process exited")
        reply = json.loads(line)
        if reply.get("id") != request_id:
            raise RuntimeError("Mismatched browser response")
        return reply

    try:
        # Register browser_tool in your own local chat's tool loop.
        page = browser_tool("open_url", {"url": "https://example.com/"})
        print(page)
    finally:
        browser.stdin.close()
```

For a production app, apply a deadline when waiting for a response, present
browser errors in the chat, and close or terminate the browser child if the
user cancels. Send one request at a time per child.
