"""Tests of the command itself (measure.py): what a mode does, that a run which was cut is taken up, that a
changed request is not answered with an old result, and that wrong arguments are refused.

    ./py.sh tests/test_measure.py          -> tests/results/test_measure.json (about 2 minutes)

Run on sprouts 6001 as delivered, in quick mode (one process at a time; every result goes to tests/work and is
deleted at the end).
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import mh_paths as P  # noqa: E402

CHECKS: list = []
DELIVERED = P.OCTA / "round2" / "sprouts" / "networks" / "eye6001_3mm_fovea"
DEVICE = "angiovue_3mm"  # the device of the quick mode


def check(name: str, got, want) -> None:
    ok = got == want
    CHECKS.append({"check": name, "got": got, "want": want, "pass": bool(ok)})
    print(("pass  " if ok else "FAIL  ") + f"{name}: got {got!r}, want {want!r}", flush=True)


def run(*args: str) -> tuple[int, str, float]:
    start = time.time()
    done = subprocess.run([str(P.HARNESS / "py.sh"), str(P.HARNESS / "measure.py"), *args], capture_output=True, text=True, cwd=str(P.HARNESS))
    return done.returncode, done.stdout + done.stderr, time.time() - start


if __name__ == "__main__":
    out = HERE / "work" / "measure"
    if out.exists():
        shutil.rmtree(out)
    path = out / "t.json"
    common = (str(DELIVERED), "--quick", "--name", "t", "--out", str(out))

    code, text, seconds = run(*common)
    first = json.loads(path.read_text())
    print(f"   quick mode: {seconds:.0f} s, peak {first.get('peak_memory_mb')} MB", flush=True)
    CHECKS.append({"check": "cost of the quick mode (seconds, peak MB, seconds by part)", "got": [round(seconds), first.get("peak_memory_mb"), first.get("seconds")], "want": "reported", "pass": True})
    check("quick mode ends well", code, 0)
    check("quick mode: parts of the result", sorted(k for k in ("pictures", "network", "flow", "rules") if k in first), ["network", "pictures"])
    check("quick mode: one device, form VL, one acquisition", [list(first["pictures"]["devices"]), list(first["pictures"]["devices"][DEVICE]), [s["seed"] for s in first["pictures"]["devices"][DEVICE]["VL"]]], [[DEVICE], ["VL"], [1]])
    check("quick mode: the instrument's two numbers are the experiment's", [first["pictures"]["cv_of_a_look"], first["pictures"]["overlap_constant"]], [{DEVICE: 0.60}, {DEVICE: 0.32}])
    check("the table is written beside the result", (out / "t.md").exists() and "### Pictures: superficial slab, AngioVue 3 mm, form VL" in (out / "t.md").read_text(), True)
    check("no picture is kept", sorted(p.name for p in out.iterdir()), ["t.json", "t.md"])

    code, text, seconds = run(*common)
    again = json.loads(path.read_text())
    print(f"   the same command again: {seconds:.0f} s", flush=True)
    check("the same command again does nothing twice", [f"pictures of {DEVICE}: there" in text, "network: there" in text], [True, True])
    check("... and leaves the numbers as they were", [again["pictures"]["devices"] == first["pictures"]["devices"], again["network"] == first["network"]], [True, True])

    cut = dict(again)
    del cut["network"]
    path.write_text(json.dumps(cut))
    code, text, seconds = run(*common)
    taken_up = json.loads(path.read_text())
    check("a run that was cut before the network part is taken up there", [f"pictures of {DEVICE}: there" in text, "network: there" in text, taken_up["network"] == first["network"]], [True, False, True])

    code, text, seconds = run(*common, "--seeds", "2")
    other = json.loads(path.read_text())
    check("another request (another acquisition) is not answered with the old pictures", [f"pictures of {DEVICE}: there" in text, [s["seed"] for s in other["pictures"]["devices"][DEVICE]["VL"]]], [False, [2]])
    row = "closed share at the cut that leaves 15 mm/mm2 of line"
    check("another acquisition is another picture", other["pictures"]["devices"][DEVICE]["VL"][0]["rows"][row] != first["pictures"]["devices"][DEVICE]["VL"][0]["rows"][row], True)

    code, text, seconds = run(str(DELIVERED), "--out", str(out), "--cv", "triton_3mm=0.41", "--overlap", "angiovue_3mm=0.24", "--probe", "no_nfl", "--no-pictures")
    long_name = "eye6001_3mm_fovea__probe_no_nfl__cv_triton_3mm_0.41__overlap_angiovue_3mm_0.24"
    check("the name of a result carries the probe and the numbers of the instrument that were changed", sorted(p.name for p in out.iterdir() if p.name.startswith("eye6001")), [f"{long_name}.json", f"{long_name}.md"])
    probe = json.loads((out / f"{long_name}.json").read_text())
    check("a probe has no network part and no flow", sorted(k for k in ("pictures", "network", "flow", "rules") if k in probe), [])

    for label, extra in (("a device that does not exist", ("--devices", "plex_9mm")), ("a form that does not exist", ("--forms", "VX")), ("a coefficient of variation for no device", ("--cv", "plex=0.3")), ("a coefficient of variation that is no number", ("--cv", "triton_3mm=high")), ("an overlap constant below zero", ("--overlap", "angiovue_3mm=-1"))):
        code, text, seconds = run(str(DELIVERED), "--out", str(out), "--name", "refused", *extra)
        check(f"refused before anything is measured: {label}", [code, (out / "refused.json").exists()], [2, False])
    code, text, seconds = run(str(DELIVERED), "--out", str(out), "--name", "refused", "--probe", "no_such_part", "--devices", "triton_3mm", "--forms", "VL")
    check("refused: a probe with an unknown part", [code != 0, "unknown part of a probe" in text], [True, True])

    shutil.rmtree(out)
    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results" / "test_measure.json").write_text(json.dumps(CHECKS, indent=1, default=str) + "\n")
    failed = [c for c in CHECKS if not c["pass"]]
    print(f"\n{len(CHECKS) - len(failed)} of {len(CHECKS)} checks pass")
    sys.exit(1 if failed else 0)
