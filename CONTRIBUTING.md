# Contributing to CapyLab

Use `uv run --extra dev ruff check .` and `uv run --extra dev pytest -q`.
When touching browser behavior, run the real Chromium tests as well.
Use only credentials-free local model APIs and explicit opt-in integration paths.
Do not add browser-profile reuse, model downloads, background chat interception, or unrequested access to user files.
Please open an issue before making large design changes.
