"""Print the scores of stage S of experiment 3D-1, once the queue has ended.

    print_scores.py [NAME ...]      # by default L, U, K and P of every run

Before the file ``QUEUE_ENDED`` exists in the runs directory this script prints nothing
and ends with exit code 2: no score of a test eye is read off before every training is
done (protocol, 2.1 and section 6). The freeze writes that file only where the two
scorers agree; where ``freeze.json`` does not say that they agree, or a file
``SCORERS_DISAGREE.json`` stands, this script prints no score either (first gate, fault
8).
"""

from __future__ import annotations

import json
import sys

import places

SHOWN = (
    "L.all",
    "L.capillary",
    "U.all",
    "U.capillary",
    "K3",
    "K2",
    "P.lumen",
    "P.large",
    "P.capillary",
)


def main() -> int:
    runs = places.runs_root()
    if not (runs / "QUEUE_ENDED").exists():
        print("The queue has not ended: the scores on the test eyes stay sealed.")
        return 2
    frozen = runs / "freeze.json"
    agree = frozen.exists() and json.loads(frozen.read_text()).get("two_scorers", {}).get(
        "agree"
    )
    if not agree or (runs / "SCORERS_DISAGREE.json").exists():
        print(
            "The two scorers are not known to agree (freeze.json, SCORERS_DISAGREE.json): "
            "no score is printed."
        )
        return 2
    names = tuple(sys.argv[1:]) or SHOWN
    held = json.loads((runs / "scores.json").read_text())
    print("run, threshold set: " + ", ".join(names))
    for run, sets in held["runs"].items():
        for tag, part in sets.items():
            row = ", ".join(f"{part['main'].get(name, float('nan')):.4f}" for name in names)
            print(f"{run}, {tag}: {row}")
    for key, numbers in held["rules"].get("main", {}).items():
        row = ", ".join(f"{numbers.get(name, float('nan')):.4f}" for name in names)
        print(f"{key}: {row}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
