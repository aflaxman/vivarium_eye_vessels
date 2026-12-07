"""What this round changed in the code of ``reading/a``, as one unified diff.

    what_changed.py        # writes changes.diff beside this file

The three files of code as they stood before the round are made again and each is held
against its SHA-256 in ``making_before.sha256``: ``read.py`` from the copy that was kept
(``read.py.as_it_stood.xz``), ``test_read.py`` by leaving out the part that the round
added at its end, ``conftest.py`` from its text as it stood. ``SILENCES.md`` is prose and
has no diff here; the result of the round lists its places that changed.
"""

from __future__ import annotations

import difflib
import hashlib
import lzma
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MAKING = HERE.parent / "a"
ADDED_FROM = "\n\n# ---- what the third comparison of the two makings and points 21 and 22"
CONFTEST_AS_IT_STOOD = '''"""For the tests of the reading: every folder that a test makes lies below this folder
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
'''


def main() -> int:
    digests = {}
    for line in (HERE / "making_before.sha256").read_text().splitlines():
        digest, name = line.split("  ")
        digests[name] = digest
    tests_now = (MAKING / "test_read.py").read_text()
    before = {
        "read.py": lzma.decompress((HERE / "read.py.as_it_stood.xz").read_bytes()).decode(),
        "test_read.py": tests_now[: tests_now.index(ADDED_FROM)],
        "conftest.py": CONFTEST_AS_IT_STOOD,
    }
    lines: list[str] = []
    for name, text in before.items():
        found = hashlib.sha256(text.encode()).hexdigest()
        assert found == digests[name], f"{name} as it stood is not made again: {found}"
        now = (MAKING / name).read_text()
        lines += difflib.unified_diff(
            text.splitlines(keepends=True),
            now.splitlines(keepends=True),
            f"a/{name} (as it stood, SHA-256 {digests[name]})",
            f"a/{name} (SHA-256 {hashlib.sha256(now.encode()).hexdigest()})",
        )
    (HERE / "changes.diff").write_text("".join(lines))
    print(f"{len(lines)} lines of difference in {len(before)} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
