"""The deep slab under the recommended rule against the same eye as specified (Triton), my counter with the
plateau of the superficial picture of the same eye: lines at or above T per circle (mean of 0.6 to 1.2 mm)."""
import json
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent.parent
recs = [json.loads(l) for l in (HERE / "work" / "measured.jsonl").read_text().splitlines()]
recs = [r for r in recs if "error" not in r and r["set"] in ("colleague", "mine") and r["device"] == "triton_3mm"]
by = {}
for r in recs:
    by.setdefault((r["design"], r["eye"], r["rule"], r["slab"]), r)
out = {}
for design in ("lobules", "sprouts", "fitted"):
    for t in (0.5, 0.6, 0.7):
        d, a0, a1 = [], [], []
        for eye in range(6001, 6009):
            k0, k1 = (design, eye, "T0", "deep"), (design, eye, "T6+T3@20", "deep")
            s0, s1 = by.get((design, eye, "T0", "superficial")), by.get((design, eye, "T6+T3@20", "superficial"))
            if k0 not in by or k1 not in by or s0 is None or s1 is None:
                continue
            vals = []
            for k, s in ((k0, s0), (k1, s1)):
                r = by[k]
                scale = r["mine"]["picture"]["V"] / s["theirs"]["picture"]["V"]
                vals.append(np.mean([sum(1 for c in r["mine"]["crossings"] if abs(c["radius_mm"] - rad) < 1e-6 and c["persistence"] * scale >= t) for rad in (0.6, 0.8, 1.0, 1.2)]))
            a0.append(vals[0]); a1.append(vals[1]); d.append(vals[1] - vals[0])
        if len(d) > 1:
            out[f"{design}|{t}"] = [float(np.mean(a0)), float(np.mean(a1)), float(np.mean(d)), float(np.std(d, ddof=1) / np.sqrt(len(d))), len(d)]
            print(f"{design:8s} T {t:.1f}: {np.mean(a0):5.2f} -> {np.mean(a1):5.2f} per circle; difference {np.mean(d):+.2f} +- {np.std(d, ddof=1) / np.sqrt(len(d)):.2f} ({len(d)} pairs)")
(HERE / "work" / "deep_paired.json").write_text(json.dumps(out, indent=1) + "\n")
