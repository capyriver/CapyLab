# Contributing to CapyLab

Use `uv run --extra dev ruff check .` and `uv run --extra dev pytest -q`.
When touching browser behavior, run the real Chromium tests as well.
Use only credentials-free local model APIs and explicit opt-in integration paths.
Do not add browser-profile reuse, model downloads, background chat interception, or unrequested access to user files.
Please open an issue before making large design changes.

## Repeatable QA

Run `uv run python scripts/qa_matrix.py --json qa-matrix.json` for the
10,000-case deterministic contract matrix. This uses synthetic endpoints and
does not hit live sites or run an actual model.

Run `uv run python scripts/qa_browser_fixtures.py --browser PATH --json qa-browser.json`
for real Chromium on temporary local HTML pages. Keep these results separate
from checks on a real model and public sites, and do not load public pages in
a high-volume automated loop.
