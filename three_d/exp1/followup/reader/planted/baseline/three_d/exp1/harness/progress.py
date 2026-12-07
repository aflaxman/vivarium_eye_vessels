"""Where the queue of experiment 3D-1 stands: counts and times, and no score.

    progress.py [--cut N]

Prints how many jobs of each kind are done, the step and the seconds a step of the
training that is running, the last lines of the queue's log and, where ``timing.json``
exists, the minutes that the jobs still to run are planned to take.
"""

from __future__ import annotations

import argparse
import json
import sys

import places
import run_queue


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--cut", type=int, default=0)
    args = parser.parse_args()
    runs = places.runs_root()
    cut = run_queue.decided_cut(args.cut, write=False)
    jobs = run_queue.plan(cut)
    kinds: dict[str, list[int]] = {}
    for one in jobs:
        done, total = kinds.setdefault(one["kind"], [0, 0])
        kinds[one["kind"]] = [done + bool(one["done"]), total + 1]
    print(f"{places.utc()}  runs in {runs}; cuts in force: {cut}")
    for kind, (done, total) in kinds.items():
        if kind == "later":
            print("  more jobs follow once the word 'trained out' is written")
        else:
            print(f"  {kind:9s} {done:3d} of {total:3d} done")
    for log in sorted(runs.glob("*/log.jsonl")):
        if (log.parent / "record.json").exists() or not log.read_text().strip():
            continue
        last = json.loads(log.read_text().strip().splitlines()[-1])
        print(
            f"  running: {log.parent.name} at step {last['step']}, {last['seconds_a_step']} s a step"
        )
    queue_log = runs / "queue.log"
    if queue_log.exists():
        print("  last lines of the queue's log:")
        for line in queue_log.read_text().splitlines()[-6:]:
            print("    " + line)
    print("  queue ended" if (runs / "QUEUE_ENDED").exists() else "  queue not ended")
    if (runs / "SCORERS_DISAGREE.json").exists():
        print("  the two scorers do not agree: no score is printed or read (freeze.py)")
    begun = run_queue.test_eyes_begun()
    if begun is not None:
        print(f"  the test eyes are being read since {begun.get('written')}; the cuts stay")
    return 0


if __name__ == "__main__":
    sys.exit(main())
