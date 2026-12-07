"""Each making run twice on the same made-up records: the same bytes both times.

    twice.py CASE [CASE ...]

For each case the runs directory is made anew by the clean copy of ``make_records.py``.
The clean copy of each making is then run on it twice, each time as the harness runs a
making (a process of its own, started in the folder of the file, at nice 15 with two
threads). Held: both runs end with exit code 0 and write the same bytes. The SHA-256 of
what was written goes into ``twice.json``, where ``gather.py`` holds it against the other
runs of the same case. The made-up runs directory goes when its case has been held.
"""

from __future__ import annotations

import hashlib
import json
import shutil
import sys
import time
from typing import Any

import tools

FOUND = tools.FIX / "twice.json"


def main() -> int:
    found: dict[str, Any] = json.loads(FOUND.read_text()) if FOUND.exists() else {}
    records = tools.CLEAN / "records"
    for case in sys.argv[1:]:
        runs = tools.WORK / "twice" / case
        of_case: dict[str, Any] = {"digest_of_the_runs_directory": ""}
        of_case["digest_of_the_runs_directory"] = tools.make_case(records, case, runs)
        for making, number in tools.NUMBER_OF.items():
            digests, codes, seconds = [], [], []
            for _ in range(2):
                started = time.monotonic()
                code, out, _ = tools.run_as_the_harness(
                    tools.CLEAN / making / "read.py", runs, number
                )
                seconds.append(round(time.monotonic() - started, 1))
                codes.append(code)
                digests.append(
                    hashlib.sha256(out.read_bytes()).hexdigest() if code == 0 else ""
                )
            of_case[making] = {
                "exit_codes": codes,
                "sha256": digests,
                "the_same_bytes_twice": codes == [0, 0] and digests[0] == digests[1],
                "seconds": seconds,
            }
        shutil.rmtree(runs)
        found[case] = of_case
        FOUND.write_text(json.dumps(found, indent=1) + "\n")
        print(
            case, {making: of_case[making]["the_same_bytes_twice"] for making in ("a", "b")}
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
