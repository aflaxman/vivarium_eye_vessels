"""Is this stage's runner the harness's training on ANOTHER test than the one `tt_tests.py equiv` showed it on?

    EVAL_PY -I -B code/tt_equiv_more.py TEST SET SEED      e.g.  rose1_dvc g1_units_dvc 0

Written after the first table (seed 0) was seen: the deep trainings of the experiment lie far under the two trainings
of the existing deep set, and the equivalence of runner and harness had been shown on Giarratano only. One full
training of the EXISTING set (`octa/grader/sets/<SET>`, where it lies, by a link; nothing is copied or changed) through
this stage's queue and runner, in a root of its own (tests_out/equiv_<TEST>_root); it must give the harness's own record
of that set (`eval/runs_dev/dev__sim__<SET>__<TEST>__unet__s<SEED>.json`) again. A check of code on an existing set:
its numbers are that record's and no result of the experiment. Result: tests_out/equiv_<TEST>.json (not results.json:
the gate of the queue is the five sections that ran before the queue).

The functions are those of tt_tests.py (`base_plan`, `write_addendum`, `run_queue`), imported and unchanged.
"""
from __future__ import annotations

import json
import os
import shutil
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tt_paths as tp  # noqa: E402
import tt_plan  # noqa: E402
import tt_tests as tests  # noqa: E402


def main(test: str, set_name: str, seed: int) -> int:
    sys.path.insert(0, str(tt_plan.HARNESS))
    import datasets
    import simset

    rows: list[dict] = []

    def add(what: str, holds: bool, detail: str = "") -> None:
        rows.append({"test": what, "holds": bool(holds), "detail": detail})
        print(f"  [{'ok' if holds else 'FAILS'}] equivalence on {test}: {what}" + (f"  ({detail})" if detail else ""), flush=True)

    root = tests.OUT / f"equiv_{test}_root"
    shutil.rmtree(root, ignore_errors=True)
    (root / "sets" / "U").mkdir(parents=True)
    source = tp.GRADER / "sets" / set_name
    os.symlink(source, root / "sets" / "U" / set_name)
    plan = tests.base_plan([test], ["U"], [], [seed], 2000)
    plan["fingerprints"] = {"U": {set_name: simset.fingerprint(source, datasets.INFO[test].policy)}}
    tests.write_addendum(root, plan, f"the runner is the harness's training of a simulated set, on {test}")
    theirs = json.loads((tp.EVAL / "runs_dev" / f"dev__sim__{set_name}__{test}__unet__s{seed}.json").read_text())
    add("the set has the fingerprint of the harness's record", plan["fingerprints"]["U"][set_name] == theirs["sim_fingerprint"])
    done = tests.run_queue(root, "--no-group-weight")
    path = root / "runs" / f"tbt__tbt_U_{set_name}__{test}__unet__s{seed}.json"
    add("the training ran through the queue and wrote its record", done.returncode == 0 and path.exists(), (done.stdout.strip().splitlines() or [done.stderr[-300:]])[-1][:200])
    numbers: dict = {}
    if path.exists():
        mine = json.loads(path.read_text())
        key = mine["primary"]
        old = {r["sid"]: r for r in theirs["per_image"]}
        worst = max(abs(v - old[row["sid"]][k]) for row in mine["per_image"] for k, v in row.items() if k != "sid")
        add("the same threshold and the same score on the simulated validation pictures as the harness's record",
            mine["threshold"] == theirs["threshold"] and abs(mine["select_score"] - theirs["select_score"]) < 1e-9,
            f"{mine['threshold']} and {mine['select_score']:.6f}; record {theirs['threshold']} and {theirs['select_score']:.6f}")
        add("every score of every validation image is the harness's record's", worst <= 1e-9 and [r["sid"] for r in mine["per_image"]] == plan["scored_ids"][test],
            f"largest difference {worst:.3g} over {len(mine['per_image'])} images")
        add("the same loss at the start and at the end", abs(mine["loss_first"] - theirs["loss_first"]) < 1e-9 and abs(mine["loss_last"] - theirs["loss_last"]) < 1e-9,
            f"{mine['loss_first']:.6f} and {mine['loss_last']:.6f}; record {theirs['loss_first']:.6f} and {theirs['loss_last']:.6f}")
        add("nothing was written into the harness's folders", not (tp.EVAL / "runs" / path.name).exists() and not (tp.EVAL / "runs_dev" / path.name).exists() and mine["weights"] is None)
        numbers = {"score_validation_part_reading_1": mine["summary"][key]["mean"], "threshold": mine["threshold"], "score_reading_2": mine["reading_2"]["summary"][key]["mean"],
                   "threshold_reading_2": mine["reading_2"]["threshold"], "ceiling": mine["output_check"]["ceiling"], "highest_output": mine["output_check"]["highest_output"],
                   "loss_last": mine["loss_last"], "select_score": mine["select_score"], "train_time_s": mine["train_time_s"]}
        print(f"  the existing set again: {numbers}")
    out = tests.OUT / f"equiv_{test}.json"
    out.write_text(json.dumps({"test": test, "set": set_name, "seed": seed, "checks": rows, "numbers_of_the_existing_set": numbers, "code_sha256": tt_plan.code_hashes(),
                               "ended_utc": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())}, indent=1))
    bad = [r["test"] for r in rows if not r["holds"]]
    print(f"{time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime())} equivalence on {test}: {len(rows) - len(bad)} of {len(rows)} checks hold -> {out}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2], int(sys.argv[3])))
