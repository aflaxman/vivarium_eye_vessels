"""List what a traced run opened: every path of an open or openat call, by place, with the
paths of closed places, of test eyes and of real data named one by one."""

from __future__ import annotations

import json
import os
import re
import sys
from collections import Counter
from pathlib import Path

SCRATCH = str(Path(__file__).resolve().parents[4])
HARNESS = SCRATCH + "/three_d/exp1/harness"
CALL = re.compile(
    r'^(\d+)\s+open(?:at)?\((?:AT_FDCWD, )?"((?:[^"\\]|\\.)*)"[^)]*\)\s+=\s+(-?\d+)'
)
OPEN_UNDER_OCTA = (
    SCRATCH + "/octa/round3/combined/networks/",
    SCRATCH + "/octa/eval/venv/",
    SCRATCH + "/octa/eval/code/models.py",
    SCRATCH + "/octa/eval/code/__pycache__/models.",
)
CLOSED = {
    "the records of the 2D experiments": SCRATCH + "/octa/eval/runs",
    "results of the 2D experiments": SCRATCH + "/octa/eval/results",
    "the larger build's results or runs": SCRATCH + "/octa/eval/larger/build/r",
    "check_protocol.py": SCRATCH + "/octa/eval/check_protocol.py",
    "round 3, nfl2": SCRATCH + "/octa/round3/nfl2",
    "real data sets": SCRATCH + "/octa/data",
    "the raw research volume": SCRATCH + "/three_d/depth_forms",
    "the cache of real data": os.path.expanduser("~/.cache/vivarium_eye_vessels"),
    "outputs of the trial of 03:58": HARNESS + "/runs_trial",
    "log of the trial of 03:58": HARNESS + "/rules_trial.log",
    "inputs of the trial of 03:58": HARNESS + "/kept_for_the_record",
}
TEST_EYE = re.compile(r"(field|eye)(6007|6008)(_|\.)")


def main(path: str, out: str) -> None:
    calls, opened, failed = 0, Counter(), Counter()
    for line in open(path, errors="replace"):
        found = CALL.match(line)
        if not found:
            continue
        calls += 1
        name = found.group(2)
        if not name.startswith("/"):
            name = os.path.normpath(os.path.join(HARNESS, name))
        (opened if int(found.group(3)) >= 0 else failed)[os.path.normpath(name)] += 1
    every = set(opened) | set(failed)
    flagged = {
        what: sorted(p for p in every if p.startswith(prefix))
        for what, prefix in CLOSED.items()
    }
    under_octa_not_open = sorted(
        p
        for p in every
        if p.startswith(SCRATCH + "/octa/") and not p.startswith(OPEN_UNDER_OCTA)
    )
    test_eye = sorted(p for p in every if TEST_EYE.search(os.path.basename(p)))
    by_place: Counter = Counter()
    for p in opened:
        if p.startswith(SCRATCH):
            parts = p[len(SCRATCH) + 1 :].split("/")
            by_place["scratchpad/" + "/".join(parts[:3])] += 1
        else:
            by_place["/".join(p.split("/")[:3])] += 1
    data_files = sorted(
        p[len(SCRATCH) + 1 :]
        for p in opened
        if p.startswith(SCRATCH)
        and "/venv/" not in p
        and p.endswith(
            (
                ".npz",
                ".npy",
                ".parquet",
                ".csv",
                ".gz",
                ".pt",
                ".json",
                ".jsonl",
                ".md",
                ".sha256",
                ".log",
            )
        )
    )
    result = {
        "trace": path,
        "open_calls": calls,
        "paths_opened": len(opened),
        "paths_tried_and_not_there": len(failed),
        "paths_of_closed_places": {k: v for k, v in flagged.items()},
        "paths_under_octa_outside_the_open_three": under_octa_not_open,
        "paths_of_a_test_eye": test_eye,
        "opened_by_place": dict(sorted(by_place.items())),
        "files_of_data_and_records_opened_under_the_scratchpad": data_files,
    }
    with open(out, "w") as handle:
        json.dump(result, handle, indent=1)
    short = {
        k: v
        for k, v in result.items()
        if k not in ("files_of_data_and_records_opened_under_the_scratchpad",)
    }
    print(json.dumps(short, indent=1))
    print(len(data_files), "data and record files under the scratchpad; first 60:")
    for name in data_files[:60]:
        print("  ", name)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
