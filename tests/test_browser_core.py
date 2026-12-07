"""Browser-engine regression checks migrated from CapyLab 2.0."""
import os
import random
import re

import pytest

import capylab_browser_core as bm

@pytest.mark.parametrize("mc", [1, 10, 200, 3500])
def test_compose_never_exceeds_limit(mc):
    r = random.Random(mc)
    for _ in range(300):
        data = {"url": "u" * r.randint(0, 900), "title": "t" * r.randint(0, 500), "text": "x " * r.randint(0, 5000),
                "elements": [f'[{j}] link "{"y" * r.randint(0, 200)}"' for j in range(1, r.randint(0, 200))],
                "more": r.randint(0, 9), "scrollY": 0, "viewport": 800, "height": r.choice([0, 50000])}
        out = bm.compose(data, mc, r.choice(["", "note " * 50]))
        assert len(out) <= mc
        ids = [int(x) for x in re.findall(r"^\[(\d+)\] ", out.split("--- ELEMENTS", 1)[-1], re.M)]
        assert ids == list(range(1, len(ids) + 1))


def test_compose_distinguishes_scroll_progress_from_extracted_text():
    page = {"url": "https://example.test/", "scrollY": 0, "viewport": 1000, "height": 4000,
            "text": "Visible heading\nText extracted further down the page"}
    out = bm.compose(page)
    assert "Scroll progress: 25% (viewport position)" in out
    assert "Text extracted further down the page" in out
    assert "Only 25% of the page shown" not in out
    assert "scroll('down')" in out


def test_compose_handles_garbage():
    for data in (None, [], "x", 5, {"elements": [None, 3, {"a": 1}], "more": "x", "status": "500"}):
        assert isinstance(bm.compose(data, 3500), str)


@pytest.mark.parametrize("url", ["example.com", "https://example.com", "localhost:8080", "127.0.0.1:5000/x", "пример.рф",
                                 "about:blank", "data:text/html,hi", "<https://example.com>"])
def test_normalize_url_good(url):
    assert bm.normalize_url(url)


@pytest.mark.parametrize("url", ["", "   ", None, 5, "javascript:alert(1)", "chrome://settings", "ftp://x.com", "not a url",
                                 "https://exa mple.com", "https://example.com:99999", "file:///etc/passwd", "x" * 9000])
def test_normalize_url_bad(url):
    with pytest.raises(ValueError):
        bm.normalize_url(url)


def test_file_urls_need_opt_in():
    assert bm.normalize_url("file:///tmp/x.html", allow_files=True) == "file:///tmp/x.html"


@pytest.mark.parametrize("value,expected", [(5, 5), ("5", 5), ("[5]", 5), (3.0, 3)])
def test_parse_id_good(value, expected):
    assert bm.parse_id(value) == expected


@pytest.mark.parametrize("value", [None, "", "abc", True, 2.5, []])
def test_parse_id_bad(value):
    with pytest.raises(ValueError):
        bm.parse_id(value)


@pytest.mark.parametrize("value,expected", [("ru_RU.UTF-8", "ru-RU"), ("de", "de"), ("es_419", "es-419"),
                                            ("POSIX", None), ("C.UTF-8", None), ("Russian_Russia", None), (None, None)])
def test_normalize_lang(value, expected):
    assert bm.normalize_lang(value) == expected


def test_accept_language():
    assert bm.accept_language("ru-RU") == "ru-RU,ru,en"
    assert bm.accept_language("en-US") == "en-US,en"


def test_clip():
    assert bm.clip("abc", 10) == "abc"
    assert len(bm.clip("x" * 100, 7)) <= 7


def test_pid_alive():
    assert bm._pid_alive(os.getpid())

