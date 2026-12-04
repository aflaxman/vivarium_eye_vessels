"""Test of the full table of one network (measure.py without options), and what it costs.

    ./py.sh tests/test_full.py             -> tests/results/test_full.json (about 3 minutes)

Run on sprouts 6001 as delivered: every part is there (pictures of both devices in both forms with one
acquisition, network, flow; no rule test without a builder), the pictures are those of the start table's
first acquisition to the last digit (out/sprouts_6001.json, when it is there: the same network, the same
acquisition seed, another process), and so are network and flow. The seconds of the run are stored with the
checks: they are the cost that the README names.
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
import mh_pictures as MP  # noqa: E402

CHECKS: list = []
DELIVERED = P.OCTA / "round2" / "sprouts" / "networks" / "eye6001_3mm_fovea"
STORED = P.HARNESS / "out" / "sprouts_6001.json"


def check(name: str, got, want) -> None:
    ok = got == want
    CHECKS.append({"check": name, "got": got, "want": want, "pass": bool(ok)})
    print(("pass  " if ok else "FAIL  ") + f"{name}: got {got!r}, want {want!r}", flush=True)


if __name__ == "__main__":
    out = HERE / "work" / "full"
    if out.exists():
        shutil.rmtree(out)
    start = time.time()
    done = subprocess.run([str(P.HARNESS / "py.sh"), str(P.HARNESS / "measure.py"), str(DELIVERED), "--name", "full", "--out", str(out)], capture_output=True, text=True, cwd=str(P.HARNESS))
    seconds = time.time() - start
    check("the full table ends well", done.returncode, 0)
    result = json.loads((out / "full.json").read_text())
    print(f"   the full table of one network: {seconds:.0f} s ({seconds / 60:.1f} minutes), peak {result['peak_memory_mb']} MB; by part: {result['seconds']}", flush=True)
    CHECKS.append({"check": "cost of the full table (seconds, peak MB, seconds by part)", "got": [round(seconds), result["peak_memory_mb"], result["seconds"]], "want": "reported", "pass": True})
    check("parts of the full table", sorted(k for k in ("pictures", "network", "flow", "rules") if k in result), ["flow", "network", "pictures"])
    devices = result["pictures"]["devices"]
    check("pictures: both devices, both forms, one acquisition each", {d: {f: [s["seed"] for s in shots] for f, shots in forms.items()} for d, forms in devices.items()}, {d: {"VL": [1], "VLB": [1]} for d in MP.DEVICES})
    check("the instrument's two numbers are the experiment's", [result["pictures"]["cv_of_a_look"], result["pictures"]["overlap_constant"]], [{"angiovue_3mm": 0.60, "triton_3mm": 0.35}, {"angiovue_3mm": 0.32, "triton_3mm": 0.50}])
    check("flow: the rows F3 to F8 and the ways of the blood are there", [sum(k.startswith(f"F{n}") for k in result["flow"]["rows"]) > 0 for n in range(3, 9)] + [sorted(result["flow"]["ways"])[:1] != []], [True] * 7)
    check("nothing but tables is left behind", sorted(p.name for p in out.rglob("*") if p.is_file()), ["full.json", "full.md", "full__flow.json"])
    if STORED.exists():
        stored = json.loads(STORED.read_text())
        for device in MP.DEVICES:
            for form in ("VL", "VLB"):
                first = [s for s in stored["pictures"]["devices"][device][form] if s["seed"] == 1][0]
                now = devices[device][form][0]
                check(f"{device} {form}: the picture rows and both counters are those of the start table's first acquisition", [now["rows"] == first["rows"], now["spokes"] == first["spokes"], now["mycount"] == first["mycount"]], [True, True, True])
        check("the network part is that of the start table", result["network"] == stored["network"], True)
        check("the flow rows and the ways of the blood are those of the start table", [result["flow"]["rows"] == stored["flow"]["rows"], result["flow"]["ways"] == stored["flow"]["ways"]], [True, True])
    else:
        print(f"   {STORED} is not there: the comparison with the start table is left out", flush=True)
    shutil.rmtree(out)
    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results" / "test_full.json").write_text(json.dumps(CHECKS, indent=1, default=str) + "\n")
    failed = [c for c in CHECKS if not c["pass"]]
    print(f"\n{len(CHECKS) - len(failed)} of {len(CHECKS)} checks pass")
    sys.exit(1 if failed else 0)
