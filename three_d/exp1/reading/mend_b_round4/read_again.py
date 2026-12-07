"""Read again the cases during which a file of the making's folder was written.

    read_again.py        # until it prints "left: 0"

``run_cases.py`` holds the files of ``reading/b`` before and after each case. Where the
two differ, the case is read again here with ``run_cases.py CASE ...`` (one call of it
starts no new case after 200 seconds). ``cases_read_again.json`` keeps for each such case
the SHA-256 of what the making wrote the first time and the second time.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Any

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
PYTHON = "/opt/vev/bin/python"
RUN = HERE / "run_cases.json"
RECORD = HERE / "cases_read_again.json"


def cases_of_the_run() -> dict[str, Any]:
    found: dict[str, Any] = json.loads(RUN.read_text())["cases"]
    return found


def main() -> int:
    cases = cases_of_the_run()
    record: dict[str, dict[str, str]] = {}
    if RECORD.exists():
        record = json.loads(RECORD.read_text())
    changed = [name for name, entry in cases.items() if not entry["making_left_as_it_was"]]
    for name in changed:
        record.setdefault(name, {"first": cases[name]["sha256_of_the_output"]})
    RECORD.write_text(json.dumps(record, indent=1) + "\n")
    if changed:
        subprocess.run([PYTHON, "-B", str(HERE / "run_cases.py"), *changed], check=True)
        cases = cases_of_the_run()
    for name, entry in record.items():
        if cases[name]["making_left_as_it_was"]:
            entry["second"] = cases[name]["sha256_of_the_output"]
    RECORD.write_text(json.dumps(record, indent=1) + "\n")
    left = [name for name, entry in record.items() if "second" not in entry]
    print(f"read again: {len(record) - len(left)} of {len(record)}; left: {len(left)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
