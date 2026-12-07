"""For the tests of the reading: every folder that a test makes lies below this folder
and goes when the tests have ended, and no bytecode is written anywhere."""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

import pytest

sys.dont_write_bytecode = True
SCRATCH = Path(__file__).resolve().parent / "scratch_of_the_tests"


def pytest_configure(config: pytest.Config) -> None:
    if not config.option.basetemp:
        config.option.basetemp = str(SCRATCH)


def pytest_sessionfinish(session: pytest.Session) -> None:
    shutil.rmtree(SCRATCH, ignore_errors=True)
