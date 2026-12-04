"""Misuse: a second set that declares "role": "null" under a tag that sorts before 'nullcurves' (shadow copy only).

    OCTA_EVAL_ROOT=<a shadow copy> python -I demo_second_null_set.py CODE_FOLDER add|remove

`add` writes stand-in records for a tag 'anull': copies of the null set's four test-part records and of its development
records with every per-image score halved (so that the tables show which set a number comes from). No training. Which
null set do the summary of results.md, the bar of results_dev.md and the sentences of the protocol then speak of?
"""
import json
import os
import sys
from pathlib import Path

assert "verify/shadow" in os.environ.get("OCTA_EVAL_ROOT", ""), "only in a shadow copy"
sys.path.insert(0, sys.argv[1])
import metrics  # noqa: E402
import paths  # noqa: E402

for folder in (paths.RUNS, paths.RUNS_DEV):
    for p in sorted(folder.glob("*sim__anull__*.json")):
        p.unlink()
if sys.argv[2] == "add":
    n = 0
    for folder in (paths.RUNS, paths.RUNS_DEV):
        for p in sorted(folder.glob("*sim__nullcurves__*__unet__s0.json")):
            r = json.loads(p.read_text())
            r["name"] = r["name"].replace("nullcurves", "anull")
            r["sim_tag"], r["sim_name"], r["sim_folder"] = "anull", "another_null", "/nowhere/another_null"
            r["per_image"] = [{k: (v if k in ("sid", "label_fraction") else 0.5 * v) for k, v in row.items()} for row in r["per_image"]]
            r["summary"] = metrics.summarise([{k: v for k, v in row.items() if k != "sid"} for row in r["per_image"]])
            (folder / f"{r['name']}.json").write_text(json.dumps(r, indent=1))
            n += 1
    print(n, "stand-in records written for the tag 'anull' (role null, every score halved)")
