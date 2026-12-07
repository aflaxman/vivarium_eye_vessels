"""Made-up things for the tests of the harness: two makings of the reading with their
records and the file that names them (amendment A22, point 2), a record of the rules
whose numbers were held against both scorers (amendment A21, point 1), and a cache with
its list (amendment A22, point 3). Nothing here reads a score or a file of an eye.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

# A made-up making of the reading: it reads no score. It writes the rows that a test
# planted for it in the runs directory (``what_making_N_gives.json``), or one row. The
# planted text "an error" makes it end with an error, "nothing" makes it write no file,
# and any other text is written as it is, which is no JSON object.
MAKING = '''"""A made-up making of the reading, number NUMBER, for tests of the harness."""
import argparse
import json
import pathlib
import sys

parser = argparse.ArgumentParser()
parser.add_argument("--runs")
parser.add_argument("--out")
args = parser.parse_args()
planted = pathlib.Path(args.runs) / "what_making_NUMBER_gives.json"
rows = {"S1": {"word": "pass", "mean": 0.25}}
if planted.exists():
    rows = json.loads(planted.read_text())
if rows == "an error":
    sys.exit("a made-up error of making NUMBER")
if rows != "nothing":
    pathlib.Path(args.out).write_text(rows if isinstance(rows, str) else json.dumps(rows))
'''
MAKINGS = ("reading_1/making.py", "reading_2/making.py")
RECORDS = "records/made_up.json"
NUMBERS_OF_A_RULE = ("L.all", "L.capillary", "U.all", "U.capillary")
FILES_OF_A_CACHE = (
    "volumes/held/field6006_q0.npz",
    "volumes/held/field6007_q0.npz",
    "truth/field6006.npz",
    "truth/field6008.npz",
    "pictures/field6006_q0.npy",
    "tubes/field7001.json",
    "tubes/table.csv.gz",
)


def digest_line(root: Path, path: str) -> str:
    """One line of ``reading.sha256`` for a file below ``root``."""
    return f"{hashlib.sha256((root / path).read_bytes()).hexdigest()}  {path}\n"


def lines_of_the_makings() -> str:
    return "".join(f"making {number}: {path}\n" for number, path in enumerate(MAKINGS, 1))


def reading(root: Path) -> Path:
    """Two made-up makings of the reading, a file of made-up records and the file that
    names all three with their SHA-256, below ``root``. Returns the path of that file,
    ``root/reading.sha256``."""
    for number, path in enumerate(MAKINGS, 1):
        (root / path).parent.mkdir(parents=True, exist_ok=True)
        (root / path).write_text(MAKING.replace("NUMBER", str(number)))
    (root / RECORDS).parent.mkdir(parents=True, exist_ok=True)
    (root / RECORDS).write_text(json.dumps({"made up": True}))
    target = root / "reading.sha256"
    target.write_text(
        "# made up for a test of the harness\n"
        + "".join(digest_line(root, path) for path in MAKINGS + (RECORDS,))
        + lines_of_the_makings()
    )
    return target


def what_a_making_gives(runs: Path, number: int, rows: Any) -> None:
    """Plant what the made-up making ``number`` gives on the records of ``runs``."""
    (runs / f"what_making_{number}_gives.json").write_text(json.dumps(rows))


def record_of_the_rules(runs: Path) -> dict[str, Any]:
    """A record as the search of the rules leaves it, with made-up numbers."""
    record = {
        "field": 6006,
        "family": "held",
        "scans": [0],
        "rules": {
            "rule1": {
                name: {"numbers": {"level": 3}, "mean_score_in_the_search": 0.5}
                for name in NUMBERS_OF_A_RULE
            }
        },
    }
    (runs / "rules").mkdir(parents=True, exist_ok=True)
    (runs / "rules" / "rules.json").write_text(json.dumps(record))
    return record


def rules_held(runs: Path) -> None:
    """A made-up record of the rules and the file that says that its numbers agree with
    both scorers on the threshold eye."""
    import rules_against_the_scorers as job

    record = record_of_the_rules(runs)
    said = {"agree": True, "search_sha256": job.digest_of_the_search(record)}
    (runs / job.FILE).write_text(json.dumps(said))


def cache(root: Path) -> dict[str, str]:
    """A made-up cache: files of made-up bytes, among them two of a test eye, the counts
    of a tube field, an index and the list that names the files with their SHA-256.
    Returns what the list names."""
    files = {}
    for name in FILES_OF_A_CACHE:
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_bytes(f"made-up bytes of {name}".encode())
        files[name] = hashlib.sha256((root / name).read_bytes()).hexdigest()
    (root / "tubes" / "field7001_counts.json").write_text("{}")
    (root / "index.csv").write_text(
        "file,sha256\n"
        + "".join(f"{name},{files[name]}\n" for name in files if name.startswith("volumes/"))
    )
    (root / "digests.json").write_text(json.dumps({"files": files}))
    return files
