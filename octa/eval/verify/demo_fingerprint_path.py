"""The corrected code on a small set (shadow copy, 40-step trainings): the paths that a fingerprint guards.

    OCTA_EVAL_ROOT=<a shadow copy> python -I demo_fingerprint_path.py CODE_FOLDER WORK_FOLDER
"""
import os
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image

assert "verify/shadow" in os.environ.get("OCTA_EVAL_ROOT", ""), "only in a shadow copy"
code, work = Path(sys.argv[1]), Path(sys.argv[2])
sys.path.insert(0, str(code))
import experiments as ex  # noqa: E402
import paths  # noqa: E402
import train  # noqa: E402

assert "verify/shadow" in str(paths.RUNS_DEV)
src = Path(__file__).resolve().parent.parent / "check" / "out" / "fakesets" / "fake_ok"
a, b = work / "fp_set", work / "moved" / "fp_set_elsewhere"
for d in (a, b.parent):
    if d.exists():
        shutil.rmtree(d)
shutil.copytree(src, a)
ex.STEPS_SIM = 40
tag = "fpdemo"


def clean() -> None:
    for p in list(paths.RUNS_DEV.glob(f"dev__sim__{tag}__*")) + list(paths.RUNS.glob(f"sim__{tag}__*")) + list(paths.WEIGHTS.glob(f"{tag}__*")):
        p.unlink()


def attempt(what: str, fn) -> None:
    try:
        r = fn()
        print(f"{what}: accepted; Dice {r['summary']['dice']['mean']:.4f}, from saved weights of {r.get('weights_from_run')}, trained {r['train_time_s']:.0f} s")
    except ex.SetMismatch as exc:
        print(f"{what}: REFUSED ({str(exc)[:150]}...)")


clean()
ex.simulated(a, tag, "giarratano", "unet", part="dev")
dev = train.load_record(f"dev__sim__{tag}__giarratano__unet__s0")
print("1. development run trained; fingerprint in the record:", dev.get("sim_fingerprint"))
ex.simulated(a, tag, "giarratano", "unet", part="test")
test = train.load_record(f"sim__{tag}__giarratano__unet__s0")
print("2. test mode: scored from the weights of", test.get("weights_from_run"), "| same fingerprint:", test.get("sim_fingerprint") == dev["sim_fingerprint"], "| trained", test["train_time_s"], "s")
b.parent.mkdir(parents=True)
shutil.move(str(a), str(b))
attempt("3. the folder moved and renamed, content the same", lambda: ex.simulated(b, tag, "giarratano", "unet", part="dev"))
p = sorted((b / "labels" / "large").glob("*.png"))[0]
lab = np.asarray(Image.open(p).convert("L")).copy()
lab[0, 0] = 255 - lab[0, 0]
Image.fromarray(lab).save(p)
attempt("4. one pixel of a label that this test does not read (labels/large) changed", lambda: ex.simulated(b, tag, "giarratano", "unet", part="dev"))
p = sorted((b / "labels" / "all").glob("*.png"))[-1]
lab = np.asarray(Image.open(p).convert("L")).copy()
lab[0, 0] = 255 - lab[0, 0]
Image.fromarray(lab).save(p)
attempt("5. one pixel of a label that this test reads (labels/all) changed, development mode", lambda: ex.simulated(b, tag, "giarratano", "unet", part="dev"))
attempt("6. the same, test mode", lambda: ex.simulated(b, tag, "giarratano", "unet", part="test"))
attempt("7. the same set, another seed (would train a second network on the changed set under the old tag)", lambda: ex.simulated(b, tag, "giarratano", "unet", seed=1, part="dev"))
clean()
shutil.rmtree(b.parent)
