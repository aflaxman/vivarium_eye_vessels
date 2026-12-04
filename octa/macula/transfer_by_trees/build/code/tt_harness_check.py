"""A COPY of octa/grader/code/harness_check.py (the grader stage's), with three lines changed and nothing else: where the
scratchpad's octa folder is found (the original takes it from its own place in the grader's folder), and where the result
is written (work/harness_check.json of this experiment instead of the grader's out folder). The changed lines are marked.
Called as:  EVAL_PY -I -B code/tt_harness_check.py sets/U/g1_units_svc ...  (every set of the three roots)

The grader stage's own text follows.

The harness's own check of a set folder, by the harness's own code, WITHOUT loading PyTorch.

    EVAL_PY -I -B harness_check.py SET_FOLDER [SET_FOLDER ...]     -> out/harness_check.json; exit = number of sets that fail

`evaluate_simulated.py --check-only` is the harness's command; it imports the training code and with it PyTorch, and no process
of mine may have PyTorch loaded beside a training of the queue. What that command checks before it would train is done here with
the same functions of the harness, called in the same order (evaluate_simulated.main, lines 100 to 119): simset.check(folder);
for every test whose policy the folder supplies, the size of the pictures against the training window and simset.load of one
validation sample (which reads picture and labels as a training would). Not done here: experiments.check_tag (a tag whose records
were made from another set), which needs the training code; the tags g1* are new. harness_check_full.sh runs the real command
when no process has PyTorch loaded.
"""
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OCTA = HERE.parents[3]  # CHANGED: this copy lies in octa/macula/transfer_by_trees/build/code (the original: HERE.parent.parent)
assert OCTA.name == "octa" and (OCTA / "eval" / "code" / "simset.py").exists(), OCTA
# CHANGED: the original sets OCTA_EVAL_ROOT to this folder, which is the harness's own default; this copy sets nothing
sys.path.insert(0, str(OCTA / "eval" / "code"))
import datasets  # noqa: E402  (numpy, PIL, scipy: no PyTorch)
import simset  # noqa: E402

assert "torch" not in sys.modules
TESTS = ("giarratano", "rose1_svc", "rose1_dvc", "octa500_3m")
MEANT = {"svc": ("giarratano", "rose1_svc"), "dvc": ("rose1_dvc",), "inner_retina": ("octa500_3m",)}
out, failed = {}, 0
for folder in map(Path, sys.argv[1:]):
    row = dict(folder=str(folder))
    try:
        got = simset.check(folder.resolve())
        meta = got["meta"]
        row.update(images=len(got["ids"]), pixel_size_um=meta["pixel_size_um"], device=meta["device"], slab=meta["slab"], policies=got["policies"], tests={})
        for test in TESTS:
            info = datasets.INFO[test]
            if info.policy not in got["policies"]:
                row["tests"][test] = "skipped: no label of policy " + info.policy
                continue
            factor = float(meta["pixel_size_um"]) / info.pixel_size_um
            side = got["min_side"] * (factor if abs(factor - 1.0) > 0.05 else 1.0)
            if side < info.crop:
                raise simset.LayoutError(f"{test}: pictures of {side:.0f} px are smaller than the training window of {info.crop} px")
            samples, warnings = simset.load(folder.resolve(), info, "val", limit=1)
            s = samples[0]
            assert s.image.shape == s.target.shape and s.target.dtype == bool and s.target.any(), "the first validation sample has no label pixel"
            row["tests"][test] = dict(policy=info.policy, warnings=warnings, first_validation_sample=s.sid, target_fraction=float(s.target.mean()))
        meant = MEANT[meta["slab"]]
        row["passes"] = all(isinstance(row["tests"][t], dict) and not row["tests"][t]["warnings"] for t in meant)
        row["meant_for"] = list(meant)
    except Exception as exc:  # the harness names the fault
        row.update(passes=False, error=f"{type(exc).__name__}: {exc}")
    failed += 0 if row["passes"] else 1
    name = f"{folder.resolve().parent.name}/{folder.name}"  # CHANGED: the sets of the three roots have the same folder names (the original: folder.name)
    out[name] = row
    print(f"{name}: {'passes' if row['passes'] else 'FAILS'}: " + (row.get("error") or f"{row['images']} pictures, slab {row['slab']}, policies {row['policies']}, no warning for {row['meant_for']}"))
(HERE.parent / "work" / "harness_check.json").write_text(json.dumps(out, indent=1))  # CHANGED: the original writes octa/grader/out/harness_check.json
print("sets that fail:", failed)
sys.exit(failed)
