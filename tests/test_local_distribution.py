import importlib.util
import subprocess
import sys

import pytest


@pytest.mark.parametrize("flag", ["--install-skill", "--read-url", "--search-web"])
def test_discontinued_modes_are_not_routed(flag):
    completed = subprocess.run(
        [sys.executable, "-c", "from capylab_cli import main; main()", flag],
        stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=10,
    )
    assert completed.returncode != 0
    assert "unrecognized arguments" in completed.stderr


def test_local_install_does_not_ship_old_skill():
    assert importlib.util.find_spec("capylab_skill") is None
