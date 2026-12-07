"""What every planted copy's tests said: the line of counts and the names of the tests
that failed or could not be set up, from the logs under followup/reader/logs."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

LOGS = Path(__file__).resolve().parent / "logs"
found = {}
for path in sorted(LOGS.glob("planted_*_tests.log")):
    text = path.read_text()
    lines = text.splitlines()
    failed = sorted(
        {m.group(2) for line in lines if (m := re.match(r"(FAILED|ERROR) (\S+)", line))}
    )
    torch_failed = sorted({line.split()[1] for line in lines if line.startswith("FAILED  ")})
    counts = [line for line in lines if re.search(r"\d+ (passed|failed)", line)]
    found[path.stem] = {
        "began": lines[0] if lines else None,
        "ended": lines[-1] if lines else None,
        "counts": counts[-1].strip() if counts else None,
        "failed_or_in_error": failed + torch_failed,
        "exit": next((line for line in reversed(lines) if line.startswith("exit ")), None),
    }
json.dump(found, sys.stdout, indent=1)
