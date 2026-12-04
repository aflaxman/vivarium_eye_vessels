"""Did the changed instrument move what the core chain had right (the table of experiment E3)?
Reads numbers only: the model part's out/models__<device>.jsonl (judge_* keys) and the measuring judge's
work/measured/real__<device>.jsonl. For ROSE-1 only rows of the training folders are used.
    python e3_regress.py  -> out/e3_regress.json, printed table
"""
import json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent.parent
OCTA = HERE.parents[1]
J = OCTA / "design" / "judging_instrument" / "work" / "measured"
M = OCTA / "continuity" / "model" / "out"
KEYS = ["ridge_brightness_rel", "ridge_brightness_p10_rel", "ridge_brightness_p90_rel", "ridge_beading_cv", "ridge_beading_r1", "wide_grain_cv", "grey_p50_rel", "density", "skeleton_mm_per_mm2", "ridge_fwhm_um", "wide_fwhm_um", "ridge_gap_rel"]
VARIANTS = ["A0", "L", "VL", "VLB", "D20_VLB", "FD15_VLB"]
out = {}
for device in ("angiovue_3mm", "triton_3mm"):
    real = [json.loads(l) for l in open(J / f"real__{device}.jsonl")]
    if device == "angiovue_3mm":
        real = [r for r in real if r["key"].startswith("train_")]  # training folders only
    rows = [json.loads(l) for l in open(M / f"models__{device}.jsonl")]
    for slab in ("superficial", "deep"):
        rr = [r for r in real if r["slab"] == slab and "/" not in r["key"]]
        table = {}
        for k in KEYS:
            v = np.array([r[k] for r in rr if r.get(k) is not None], float)
            entry = {"real": [float(np.median(v)), float(v.std(ddof=1)), int(len(v))] if len(v) else None}
            for var in VARIANTS:
                seen = {}
                for r in rows:
                    if r["variant"] == var and r["slab"] == slab and r.get("judge_" + k) is not None:
                        seen[r["net"]] = r["judge_" + k]  # the last line of a network wins
                w = np.array(list(seen.values()), float)
                entry[var] = [float(np.median(w)), float(w.std(ddof=1)) if len(w) > 1 else float("nan"), int(len(w))] if len(w) else None
            table[k] = entry
        out[f"{device}/{slab}"] = table
        print(f"\n{device} {slab}  (median, SD between, n)")
        print("| quantity | real | " + " | ".join(VARIANTS) + " |")
        for k, e in table.items():
            cell = lambda x: "-" if x is None else f"{x[0]:.3f} ({x[1]:.3f}; {x[2]})"
            print(f"| {k} | {cell(e['real'])} | " + " | ".join(cell(e[v]) for v in VARIANTS) + " |")
(HERE / "out").mkdir(exist_ok=True)
(HERE / "out" / "e3_regress.json").write_text(json.dumps(out, indent=1))
