"""For the tests of the reading: every folder that a test makes lies below this folder
and goes when that test has ended, and no bytecode is written anywhere."""

from __future__ import annotations

import shutil
import sys
from collections.abc import Iterator
from pathlib import Path

import pytest

sys.dont_write_bytecode = True
SCRATCH = Path(__file__).resolve().parent / "scratch_of_the_tests"


def pytest_configure(config: pytest.Config) -> None:
    if not config.option.basetemp:
        config.option.basetemp = str(SCRATCH)


@pytest.fixture(autouse=True)
def the_folder_of_a_test_goes_with_it(tmp_path: Path) -> Iterator[None]:
    """The planted records of one test at a time lie on the disk, not those of all."""
    yield
    shutil.rmtree(tmp_path, ignore_errors=True)


def pytest_sessionfinish(session: pytest.Session) -> None:
    shutil.rmtree(SCRATCH, ignore_errors=True)
