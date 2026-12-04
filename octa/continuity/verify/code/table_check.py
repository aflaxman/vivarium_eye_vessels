"""Spot check of the closing table of the model answer: the medians over the twelve networks, computed again from
the model part's out/models__<device>.jsonl with my own few lines (no code of the model part).
    python table_check.py -> out/table_check.json
"""
import json
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent.parent
M = HERE.parents[0] / "model" / "out"
CLAIMED = {  # (device, slab, quantity) -> {variant: value in the answer's section 5}
 ("angiovue_3mm", "superficial", "cut15"): {"A0": 0.408, "VLB": 0.341, "D20_VLB": 0.289, "FD15_VLB": 0.287},
 ("angiovue_3mm", "superficial", "rater"): {"A0": 0.440, "VLB": 0.130, "D20_VLB": 0.004, "FD15_VLB": 0.008},
 ("angiovue_3mm", "superficial", "closed15"): {"A0": 0.403, "VLB": 0.284, "D20_VLB": 0.168, "FD15_VLB": 0.109},
 ("angiovue_3mm", "superficial", "tracer"): {"A0": 3.24, "VLB": 9.41, "D20_VLB": 12.34, "FD15_VLB": 13.57},
 ("angiovue_3mm", "superficial", "bead"): {"A0": 0.161, "VLB": 0.184, "D20_VLB": 0.214, "FD15_VLB": 0.205},
 ("angiovue_3mm", "superficial", "floor_grain"): {"A0": 0.031, "VLB": 0.028, "D20_VLB": 0.025, "FD15_VLB": 0.025},
 ("angiovue_3mm", "deep", "closed15"): {"A0": 0.276, "VLB": 0.075},
 ("angiovue_3mm", "deep", "rater"): {"A0": 0.774, "VLB": 0.454},
 ("triton_3mm", "superficial", "cut15"): {"A0": 0.397, "VLB": 0.362, "D20_VLB": 0.308, "FD15_VLB": 0.306},
 ("triton_3mm", "superficial", "rater"): {"A0": 0.301, "VLB": 0.163, "D20_VLB": 0.007, "FD15_VLB": 0.011},
 ("triton_3mm", "superficial", "closed15"): {"A0": 0.364, "VLB": 0.290, "D20_VLB": 0.159, "FD15_VLB": 0.115},
 ("triton_3mm", "superficial", "tracer"): {"A0": 4.65, "VLB": 9.92, "D20_VLB": 14.25, "FD15_VLB": 14.79},
 ("triton_3mm", "superficial", "bead"): {"A0": 0.148, "VLB": 0.164, "D20_VLB": 0.199, "FD15_VLB": 0.189},
 ("triton_3mm", "deep", "closed15"): {"A0": 0.260, "VLB": 0.083},
 ("triton_3mm", "deep", "tracer"): {"A0": 1.83, "VLB": 3.68},
}
def value(r, q):
    if q == "cut15": return r.get("cut_for_15mm")
    if q == "rater": return r.get("cc_rater_rule")
    if q == "closed15":
        c = r.get("cut_for_15mm"); return None if c is None else float(np.interp(c, r["cuts"], r["cc_closed"]))
    if q == "tracer": return r.get("tr_ends_per_mm")
    if q == "bead": return r.get("bead_cv")
    return r.get(q)
out, worst = {}, 0.0
rows = {d: [json.loads(l) for l in (M / f"models__{d}.jsonl").read_text().splitlines()] for d in ("angiovue_3mm", "triton_3mm")}
for (device, slab, q), claimed in CLAIMED.items():
    for variant, want in claimed.items():
        seen = {}
        for r in rows[device]:
            if r["variant"] == variant and r["slab"] == slab and r["design"] in ("lobules", "sprouts", "units") and r["eye"] in ("6001", "6002", "6003", "6004"):
                seen[r["net"]] = value(r, q)
        vals = np.array([v for v in seen.values() if v is not None and np.isfinite(v)], float)
        got = float(np.median(vals))
        rel = abs(got - want) / max(abs(want), 1e-9)
        worst = max(worst, rel)
        out[f"{device}/{slab}/{q}/{variant}"] = {"claimed": want, "recomputed": got, "n": int(len(vals)), "eyes_by_design": sorted(seen)}
        flag = "" if rel < 0.02 or abs(got - want) < 0.0015 else "   <-- differs"
        print(f"{device:13s} {slab:11s} {q:11s} {variant:9s} claimed {want:7.3f}  recomputed {got:7.3f}  n {len(vals)}{flag}")
(HERE / "out" / "table_check.json").write_text(json.dumps(out, indent=1))
print("largest relative difference", round(worst, 4))
