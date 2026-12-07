"""Call the frozen helper anew for the (spread, margin, n) that the two makings ask for
on the made-up cases, and hold what it gives against the numbers kept from the rounds
before (which the run of all cases in memory used). The cheapest first; it stops at a
time limit and says how many it reached.

    helper_again.py [SECONDS]        # writes helper_again.json
"""

from __future__ import annotations

import importlib.util
import json
import sys
import time
from typing import Any

import tools

sys.dont_write_bytecode = True


def main() -> int:
    seconds = float(sys.argv[1]) if len(sys.argv) > 1 else 400.0
    started = time.time()
    kept = tools.Kept()
    a = tools.loaded_making(tools.HERE / "a" / "read.py", "making_a")
    b = tools.loaded_making(tools.HERE / "b" / "read.py", "making_b")
    for case in tools.cases():
        texts = tools.bundle(case)
        tools.read_by(a, texts, kept)
        tools.read_by(b, texts, kept)
    spec = importlib.util.spec_from_file_location("power_of_the_rule", tools.HELPER)
    module = importlib.util.module_from_spec(spec)  # type: ignore[arg-type]
    spec.loader.exec_module(module)  # type: ignore[union-attr]
    asked = sorted(kept.asked, key=lambda key: float(key.split("|")[0]))
    found: dict[str, Any] = {}
    for key in asked:
        if time.time() - started > seconds:
            break
        spread, margin, n = key.split("|")
        anew = float(module.caught_nine_in_ten(float(spread), float(margin), int(n)))
        found[key] = {
            "kept": kept.held[key],
            "anew": anew,
            "the_same": anew == kept.held[key],
        }
    result = {
        "what": "the frozen helper called anew for what the makings ask on the made-up cases",
        "asked_on_the_cases": len(asked),
        "called_anew": len(found),
        "the_same_number": sum(one["the_same"] for one in found.values()),
        "another_number": {key: one for key, one in found.items() if not one["the_same"]},
        "not_reached_in_the_time": [key for key in asked if key not in found],
        "seconds": round(time.time() - started, 1),
    }
    (tools.HERE / "helper_again.json").write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
