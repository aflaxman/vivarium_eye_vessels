"""Write ``reading/fixed.json``: what was found when the reading of experiment 3D-1 was
fixed. The counts are read from the files of this folder; the answer of the harness is
handed over as it was given.

    write_result.py <what places.reading_refusal() answered> <the time by the clock>
"""

from __future__ import annotations

import json
import re
import sys
from typing import Any

import tools

TARGET = tools.EXPERIMENT / "harness" / "reading.sha256"
RESULT = tools.READING / "fixed.json"
FIXED = "fixed: the digest file stands and the harness takes it"


def below(path: Any) -> str:
    return str(path.relative_to(tools.EXPERIMENT))


def main() -> int:
    answer, clock = sys.argv[1], sys.argv[2]
    gathered = json.loads((tools.FIX / "gathered.json").read_text())
    silences = json.loads((tools.FIX / "silences_in_short.json").read_text())
    twice = json.loads((tools.FIX / "twice.json").read_text())
    kept = json.loads((tools.FIX / "caught_nine_in_ten.json").read_text())
    text = TARGET.read_text() if TARGET.exists() else ""
    named = dict(
        (path, digest) for digest, path in re.findall(r"^([0-9a-f]{64})  (\S.*)$", text, re.M)
    )
    written = re.search(r"^# Written (\S+) ", text, flags=re.M)
    in_place = gathered["as_the_harness_runs_a_making_where_they_stand"]
    logs = tools.FIX / "logs"
    tests = {
        "making a (106 tests in one call)": (logs / "tests_of_a.log")
        .read_text()
        .split("\n")[-2],
        "making b (230 tests in three calls)": [
            (logs / f"tests_of_b_part_{part}.log").read_text().split("\n")[-2]
            for part in (0, 1, 2)
        ],
        "the records (27 tests)": (logs / "tests_of_the_records.log")
        .read_text()
        .split("\n")[-2],
        "that a making leaves everything as it was (one test a case)": [
            line.split(": ", 1)[1]
            for line in (logs / "chain_2.log").read_text().splitlines()
            if " part " in line or "alone" in line
        ],
    }
    taken = (
        answer == "None"
        and gathered["no_difference_anywhere"]
        and bool(named)
        and written is not None
    )
    own = tools.sha256_of(TARGET) if TARGET.exists() else None
    main_files = [
        "reading/a/read.py",
        "reading/b/read.py",
        "protocol/power_of_the_rule.py",
        "reading/a/test_read.py",
        "reading/a/conftest.py",
        "reading/a/try_the_cases.py",
        "reading/a/SILENCES.md",
        "reading/b/test_read.py",
        "reading/b/SILENCES.md",
        "reading/records/make_records.py",
        "reading/records/write_cases.py",
        "reading/records/cases.json",
        "reading/records/digests_of_the_cases.json",
        "reading/records/answers/work.py",
        "reading/records/answers/WORKED.md",
        "reading/records/FORMAT.md",
        "reading/records/SILENCES.md",
        "reading/records/CHANGED_BY_A26.md",
        "reading/records/test_records.py",
        "reading/records/conftest.py",
    ]
    counts = {
        "reading/a": sum(path.startswith("reading/a/") for path in named),
        "reading/a/out": sum(path.startswith("reading/a/out/") for path in named),
        "reading/b": sum(path.startswith("reading/b/") for path in named),
        "reading/b/out": sum(path.startswith("reading/b/out/") for path in named),
        "protocol": sum(path.startswith("protocol/") for path in named),
        "reading/records": sum(path.startswith("reading/records/") for path in named),
        "reading/records/answers": sum(
            path.startswith("reading/records/answers/") for path in named
        ),
    }
    result: dict[str, Any] = {
        "what": "the reading of the scores of experiment 3D-1, stage S, fixed by digests",
        "written": clock,
        "result_file": str(RESULT),
        "verdict": FIXED if taken else "not fixed",
        "digest_file": str(TARGET),
        "written_utc": written.group(1) if written else None,
        "sha256_of_the_digest_file": own,
        "what_the_harness_said": {
            "asked": "from three_d/exp1/harness: PYTHONPATH=../src_octa/src /opt/vev/bin/python -B "
            '-c "import places; print(repr(places.reading_refusal()))"',
            "answer_word_for_word": answer,
            "means": "the file is taken" if answer == "None" else "the file is not taken",
        },
        "makings": {
            "making 1": "reading/a/read.py",
            "making 2": "reading/b/read.py",
            "how_a_making_is_called": "/opt/vev/bin/python -B <its file> --runs <the runs "
            "directory> --out <a file>, by print_scores.py of the harness, in a process of its "
            "own that is started in the folder of its file, at nice 15 with two threads",
        },
        "digests": {
            "files_named": len(named),
            "by_folder": counts,
            "order": "making 1, making 2; then every file of reading/a, of reading/b, the "
            "helper, every file of reading/records; each part in the order of its paths",
            "of_the_main_files": {path: named.get(path) for path in main_files},
            "every_file": named,
        },
        "from_clean_copies": gathered["clean_copies"],
        "as_the_harness_runs_a_making_where_they_stand": in_place,
        "twice": {"found": gathered["twice"], "cases": twice},
        "no_difference_anywhere": gathered["no_difference_anywhere"],
        "the_helper": {
            "distinct_calls_on_the_cases": len(kept),
            "largest_spread_among_them": max(float(key.split("|")[0]) for key in kept),
        },
        "tests": tests,
        "silences_for_the_report": {
            "file": str(tools.READING / "SILENCES.md"),
            "sha256": tools.sha256_of(tools.READING / "SILENCES.md"),
            "places": len(silences),
            "in_short": silences,
        },
        "readme": {
            "file": str(tools.READING / "README.md"),
            "sha256": tools.sha256_of(tools.READING / "README.md"),
        },
        "the_test_of_a25_point_2": {
            "file": str(tools.FIX / "test_a_making_leaves_everything_as_it_was.py"),
            "sha256": tools.sha256_of(
                tools.FIX / "test_a_making_leaves_everything_as_it_was.py"
            ),
        },
    }
    result.update(json.loads((tools.FIX / "texts_of_the_result.json").read_text()))
    RESULT.write_text(json.dumps(result, indent=1) + "\n")
    print(result["verdict"], len(named), own)
    return 0 if taken else 1


if __name__ == "__main__":
    sys.exit(main())
