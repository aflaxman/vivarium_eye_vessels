"""A trial of the job of amendment A21, point 1, on the threshold eye, run as the queue
runs it: the search of the rules, then ``rules_against_the_scorers.py``.

    ../../../../octa/eval/venv/bin/python -B trial_rules_against_the_scorers.py OUT_DIRECTORY [RULES]

The field is eye 6006 in the held family, scan 0 (the one held scan of eye 6006 in
``harness/cache_few``; a simulated prototype eye, instrument seed 600600, preset
``angiovue_3mm``: numbers only). The search runs for rules 3 and 7 on that scan, or for
the rules named (``rules.py search --scans 0 --rules 3,7``), into ``OUT_DIRECTORY/runs``,
never into the queue's own folder. Then the job runs on that record. Then the same job
runs on a copy of the record in which one number of the search was moved by 2e-6, a
planted fault, in ``OUT_DIRECTORY/runs_planted``.

Written and printed: that each ran, whether the three agree, counts, the largest
difference, the names and sizes of what differs, and the names of the files that the
job's two processes opened. No value of a score. No test eye is opened.
"""

from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

EXP = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(EXP / "harness"))
out = Path(sys.argv[1]).resolve()
os.environ["EXP3D_CACHE"] = str(EXP / "harness" / "cache_few")

import places  # noqa: E402
import rules_against_the_scorers as held  # noqa: E402
import run_queue  # noqa: E402

RULES = sys.argv[2] if len(sys.argv) > 2 else "3,7"
PLANTED = ("rule7", "L.capillary", 2e-6)


def of_the_cache_and_the_eyes(opened: dict[str, int]) -> dict[str, list[str]]:
    """Of the files that a process opened: those of the cache, of the prototype networks
    and of the runs directory by their names, and how many others."""
    found: dict[str, list[str]] = {"cache": [], "networks": [], "runs": []}
    others = 0
    for name in sorted(opened):
        for key, root in (
            ("cache", places.cache_root()),
            ("networks", places.NETWORKS),
            ("runs", places.runs_root()),
        ):
            if name.startswith(str(root) + os.sep):
                found[key].append(str(Path(name).relative_to(root)))
                break
        else:
            others += 1
    found["others_python_and_the_harness_itself"] = [str(others)]
    return found


def one_run(runs: Path, search: bool) -> dict:
    os.environ["EXP3D_RUNS"] = str(runs)
    said: dict = {"runs": str(runs), "jobs": []}
    jobs = []
    if search:
        jobs.append(
            run_queue.job(
                f"rules: search on eye 6006 (trial: rules {RULES}, scan 0)",
                "rules",
                run_queue.TORCH + ["rules.py", "search", "--scans", "0", "--rules", RULES],
                False,
                run_queue.NICE_OTHER,
            )
        )
    jobs.append(run_queue.rules_against_the_scorers_job())
    for one in jobs:
        began = time.time()
        code = run_queue.run_job(one, trial=True)
        said["jobs"].append(
            {
                "name": one["name"],
                "kind": one["kind"],
                "command": [Path(part).name for part in one["command"]],
                "exit": code,
                "seconds": round(time.time() - began, 1),
            }
        )
    verdict = held.verdict(runs)
    if verdict is not None:
        said["verdict"] = {
            key: verdict.get(key)
            for key in (
                "agree",
                "verdict",
                "why",
                "field",
                "family",
                "scans",
                "rules",
                "numbers_compared",
                "largest_difference",
                "held",
                "numbers_apart",
                "numbers_that_are_no_number_by_both",
                "choices_that_the_second_scorer_alone_scored",
                "second_scorer_made_what_the_scan_could_show_itself",
                "masks_of_the_second_scorer_agree_with_the_truth_file",
            )
        }
    said["refusal_of_the_job_before_the_test_eyes"] = held.refusal(runs)
    said["left_in_the_runs_directory"] = sorted(
        str(path.relative_to(runs)) for path in runs.rglob("*") if path.is_file()
    )
    slug = held.JOB.replace(" ", "_")
    log = runs / "logs" / f"{slug}.log"
    said["what_the_job_printed"] = log.read_text().splitlines() if log.exists() else None
    said["opened"] = {}
    for label, name in (
        ("the job", f"{slug}.json"),
        ("its second scorer", f"{slug}_second_scorer.json"),
    ):
        path = runs / "opened" / name
        if path.exists():
            noted = json.loads(path.read_text())
            said["opened"][label] = {
                "role": noted["role"],
                "files": len(noted["opened"]),
                **of_the_cache_and_the_eyes(noted["opened"]),
            }
    return said


def main() -> int:
    if out.exists() and any(out.iterdir()):
        raise SystemExit(f"{out} is not empty: a trial writes into a place of its own.")
    out.mkdir(parents=True, exist_ok=True)
    report: dict = {
        "what": "trial of the job of amendment A21, point 1, on eye 6006 (held scan 0, "
        f"instrument seed 600600, harness/cache_few), rules {RULES}; no value of a score",
        "began": places.utc(),
        "load_average_at_the_start": list(os.getloadavg()),
    }
    report["as_the_search_left_it"] = one_run(out / "runs", search=True)
    # a planted fault: one number of the search moved by 2e-6 in a copy of the record
    planted = out / "runs_planted"
    (planted / "rules").mkdir(parents=True)
    record = json.loads((out / "runs" / "rules" / "rules.json").read_text())
    rule, name, by = PLANTED
    record["rules"][rule][name]["mean_score_in_the_search"] += by
    (planted / "rules" / "rules.json").write_text(json.dumps(record, indent=1))
    report["planted"] = f"{name} of {rule} in the record of the search, moved by {by}"
    report["with_the_planted_fault"] = one_run(planted, search=False)
    report["ended"] = places.utc()
    (out / "trial.json").write_text(json.dumps(report, indent=1))
    print(json.dumps(report, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
