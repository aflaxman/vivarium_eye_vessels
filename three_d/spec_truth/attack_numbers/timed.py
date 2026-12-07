"""Run one command as a child and report what ``/usr/bin/time -v`` would: seconds by the wall
clock, processor seconds and the largest resident set of the child (the kernel's ru_maxrss).
``/usr/bin/time`` is not installed on this machine.

Usage: timed.py OUT_JSON COMMAND [ARGUMENT ...]
"""

from __future__ import annotations

import json
import resource
import subprocess
import sys
import time


def main(out: str, command: list[str]) -> int:
    start = time.time()
    status = subprocess.call(command)
    wall = time.time() - start
    used = resource.getrusage(resource.RUSAGE_CHILDREN)
    found = {
        "command": command[-5:],
        "exit_status": status,
        "wall_seconds": round(wall, 2),
        "user_seconds": round(used.ru_utime, 2),
        "system_seconds": round(used.ru_stime, 2),
        "maximum_resident_set_mb": round(used.ru_maxrss / 1024.0, 1),
        "made_utc": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()),
    }
    with open(out, "w") as file:
        file.write(json.dumps(found, indent=1) + "\n")
    return status


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2:]))
