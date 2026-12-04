"""Misuse: a simulated set that is changed in place and run again under its tag (development mode, tiny trainings).

    OCTA_EVAL_ROOT=<a shadow copy> python -I demo_changed_set.py CODE_FOLDER WORK_FOLDER

A copy of the checker's small fake set is evaluated in the development mode on Giarratano with 40 steps (STEPS_SIM is
set to 40 in this process only; shadow copy only). Then every picture of the copy is replaced by noise and the same
call is made again. What comes back the second time?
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

assert "verify/shadow" in str(paths.RUNS_DEV)
src = Path(__file__).resolve().parent.parent / "check" / "out" / "fakesets" / "fake_ok"
dst = work / "changing_set"
if dst.exists():
    shutil.rmtree(dst)
shutil.copytree(src, dst)
ex.STEPS_SIM = 40
tag = "changing"
for p in list(paths.RUNS_DEV.glob(f"dev__sim__{tag}__*")) + list(paths.WEIGHTS.glob(f"{tag}__*")):
    p.unlink()
ex.simulated(dst, tag, "giarratano", "unet", part="dev")
import train  # noqa: E402

a = train.load_record(f"dev__sim__{tag}__giarratano__unet__s0")  # the record as it lies on disk
print(f"first call: Dice {a['summary']['dice']['mean']:.4f}, written {a['written']}, fingerprint in the record: {'sim_fingerprint' in a}")
rng = np.random.default_rng(0)
for p in sorted((dst / "images").glob("*.png")):
    size = Image.open(p).size
    Image.fromarray(rng.integers(0, 256, (size[1], size[0]), dtype=np.uint8)).save(p)
print("every picture of the set replaced by noise; same folder, same tag, same call:")
try:
    b = ex.simulated(dst, tag, "giarratano", "unet", part="dev")
    print(f"second call: Dice {b['summary']['dice']['mean']:.4f}, written {b['written']}: {'THE OLD RECORD, no word of the change' if b['written'] == a['written'] else 'a new run'}")
except Exception as exc:  # the patched code refuses
    print(f"second call REFUSED: {type(exc).__name__}: {exc}")
for p in list(paths.RUNS_DEV.glob(f"dev__sim__{tag}__*")) + list(paths.WEIGHTS.glob(f"{tag}__*")):
    p.unlink()
shutil.rmtree(dst)
