"""What each mechanism carries: for every target the step it makes from the chain as specified towards the
real number, as a share of the whole gap, with the mechanisms switched on one after the other.

    python shares.py      -> out/shares.json, out/shares.md

Order (each column is the previous one plus one thing): A0 (the final chain as specified) -> L (looks by
height) -> VL (the estimate's law of a look at the CV of four bands) -> VLB (red-cell trains) -> VLBChuman
(cells per length and speed of every vessel, human law). Medians over the networks of eye 6001 that have
all five. A share is (value after - value before) / (real - A0); it is not given where the whole gap is
under a tenth of the real spread between eyes.
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
import tables_m as tm  # noqa: E402

CHAINS = {"angiovue_3mm": ["A0", "L", "VL", "VLB", "VLBChuman"], "triton_3mm": ["A0", "L", "VL", "VL32", "VLB32", "VLBChuman32"]}
text, data = [], {}
for device, chain in CHAINS.items():
    for slab in ("superficial", "deep"):
        cols = tm.columns(device, slab, variants=chain, eyes=("6001",))
        if len(cols) < len(chain) + 1:
            continue
        real_name = next(iter(cols))
        nets = set.intersection(*[{r["net"] for r in cols[v]} for v in chain])
        text += [f"### {device}, {slab} (networks: {', '.join(sorted(nets))})", "", "| target | quantity | real | " + " | ".join(chain) + " | share of the gap: " + " / ".join(chain[1:]) + " | left |", "|---|---|---|" + "---|" * (len(chain) + 2)]
        for target, label, key, digits in tm.TARGETS:
            real = tm.ct.stats([tm.value(r, key) for r in cols[real_name]])
            if not real["n"]:
                continue
            vals = []
            for v in chain:
                s = tm.ct.stats([tm.value(r, key) for r in cols[v] if r["net"] in nets])
                vals.append(s["median"] if s["n"] else None)
            if any(x is None for x in vals):
                continue
            gap = real["median"] - vals[0]
            row = {"real": real["median"], "real_sd": real.get("sd"), **dict(zip(chain, vals))}
            if real.get("sd") and abs(gap) > 0.5 * real["sd"]:
                steps = [(b - a) / gap for a, b in zip(vals[:-1], vals[1:])]
                row["shares"] = dict(zip(chain[1:], steps))
                row["left"] = (real["median"] - vals[-1]) / gap
                share_text = " / ".join(f"{s:+.2f}" for s in steps)
                left = f"{row['left']:+.2f}"
            else:
                share_text, left = "(no gap)", "-"
            text.append(f"| {target} | {label} | {real['median']:.{digits}f} ({real['sd']:.{digits}f}) | " + " | ".join(f"{x:.{digits}f}" for x in vals) + f" | {share_text} | {left} |")
            data.setdefault(f"{device}/{slab}", {})[label] = row
        text.append("")
(HERE / "out" / "shares.md").write_text("\n".join(text) + "\n")
(HERE / "out" / "shares.json").write_text(json.dumps(data, indent=1, default=float) + "\n")
print("\n".join(text))
