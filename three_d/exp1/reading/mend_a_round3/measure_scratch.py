"""A plug-in for one run of the tests of ``reading/a``: how much lies on the disk in the
folder of each test when the test has ended, before that folder goes.

    PYTHONPATH=<this folder> python -B -m pytest -p measure_scratch ...

It writes one line a test, the kilobytes on the disk and the name, into the file that the
variable ``SCRATCH_SIZES`` of the environment names.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

sys.dont_write_bytecode = True


@pytest.hookimpl(tryfirst=True)
def pytest_runtest_teardown(item: pytest.Item) -> None:
    folder = getattr(item, "funcargs", {}).get("tmp_path")
    if folder is None:
        return
    blocks = sum(path.lstat().st_blocks for path in Path(folder).rglob("*"))
    with open(os.environ["SCRATCH_SIZES"], "a") as handle:
        handle.write(f"{blocks // 2}\t{item.name}\n")
