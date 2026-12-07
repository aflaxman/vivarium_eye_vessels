"""Try the reading on the made-up records, case by case.

    try_the_cases.py [CASE ...]

For every case of ``reading/records/cases.json`` (or those named) the made-up runs
directory is written into ``tried/<case>`` beside this file, the reading is run on it as
the harness runs a making (a process of its own, started in this folder, at nice 15), what
it gave is kept as ``out/<case>.json``, and the made-up folder goes again. It holds that
the reading left every file of the made-up folder, of the records and of this folder with
the bytes it had, but for the file of ``--out``. One line a case is printed: its words.
"""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
RECORDS = HERE.parent / "records"
PYTHON = "/opt/vev/bin/python"
SECONDS = 300


# Not opened here: the made-up folders of other cases, and the answers of the cases, which
# are for the comparison of the two makings and are read by neither maker.
NOT_OPENED = ("tried", "answers")


def digests(folder: Path, but: Path | None = None) -> dict[str, str]:
    """The SHA-256 of every file under a folder, by its path below it."""
    found = {}
    for path in sorted(folder.rglob("*")):
        below = path.relative_to(folder)
        if path.is_file() and path != but and below.parts[0] not in NOT_OPENED:
            found[below.as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    return found


def tried(case: str) -> dict[str, str]:
    """Make the records of one case, read them, and give the word of every row."""
    runs, out = HERE / "tried" / case, HERE / "out" / f"{case}.json"
    out.parent.mkdir(exist_ok=True)
    made = [
        "nice",
        "-n",
        "15",
        PYTHON,
        "-B",
        str(RECORDS / "make_records.py"),
        case,
        str(runs),
    ]
    subprocess.run(made, check=True, capture_output=True, timeout=SECONDS, cwd=RECORDS)
    before = digests(runs), digests(HERE, out), digests(RECORDS)
    command = ["nice", "-n", "15", PYTHON, "-B", str(HERE / "read.py")]
    command += ["--runs", str(runs), "--out", str(out)]
    ended = subprocess.run(command, cwd=HERE, capture_output=True, timeout=SECONDS, text=True)
    if ended.returncode != 0:
        raise RuntimeError(
            f"{case}: the reading ended with {ended.returncode}: {ended.stderr}"
        )
    after = digests(runs), digests(HERE, out), digests(RECORDS)
    if before != after:
        raise RuntimeError(f"{case}: the reading changed a file that is not its --out.")
    shutil.rmtree(runs)
    return {row: entry["word"] for row, entry in json.loads(out.read_text()).items()}


def main() -> int:
    cases = sys.argv[1:] or list(json.loads((RECORDS / "cases.json").read_text())["cases"])
    for case in cases:
        words = tried(case)
        print(f"{case}: " + " | ".join(f"{row} {word}" for row, word in words.items()))
        sys.stdout.flush()
    return 0


if __name__ == "__main__":
    sys.exit(main())
