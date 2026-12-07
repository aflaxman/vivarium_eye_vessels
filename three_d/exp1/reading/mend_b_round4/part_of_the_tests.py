"""A plug-in for pytest that runs one part of the tests of a file.

    pytest -p part_of_the_tests --part 0 --parts 2 test_read.py

Test i of the collection belongs to part ``i % parts``. So the tests of a making can be
run in several calls, each within the time that one run may take, and every test is in
exactly one part.
"""

from __future__ import annotations

from typing import Any


def pytest_addoption(parser: Any) -> None:
    parser.addoption("--part", type=int, default=0)
    parser.addoption("--parts", type=int, default=1)


def pytest_collection_modifyitems(config: Any, items: list[Any]) -> None:
    part, parts = config.getoption("--part"), config.getoption("--parts")
    kept = [item for index, item in enumerate(items) if index % parts == part]
    left = [item for index, item in enumerate(items) if index % parts != part]
    config.hook.pytest_deselected(items=left)
    items[:] = kept
