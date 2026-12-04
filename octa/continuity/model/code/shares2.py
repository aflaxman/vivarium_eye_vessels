"""Instrument, network, or both: the two-by-two of the closing experiment.

    python shares2.py [INSTRUMENT [PROBE]]      -> out/shares2.md, out/shares2.json      (default VLB and D20)

For every target of the colleague, per device and slab, the median over the networks that have all four
renderings (eye 6001): the chain as specified on the network as delivered (A0), the instrument model alone
(INSTRUMENT), the network probe alone under the chain as specified (PROBE_A0: the drawn vessels under 20 um
left out), and both (PROBE_INSTRUMENT). Shares of the gap (real - A0): of the instrument alone, of the network
alone, of both together; a share above 1 has passed the real value. Not given where the whole gap is under
half the SD between real eyes.
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
import tables_m as tm  # noqa: E402

inst = sys.argv[1] if len(sys.argv) > 1 else "VLB"
probe = sys.argv[2] if len(sys.argv) > 2 else "D20"
four = ["A0", inst, f"{probe}_A0", f"{probe}_{inst}"]
text, data = [], {}
for device in ("angiovue_3mm", "triton_3mm"):
    for slab in ("superficial", "deep"):
        cols = tm.columns(device, slab, variants=four, eyes=("6001",))
        if not all(v in cols for v in four):
            continue
        real_name = next(iter(cols))
        nets = set.intersection(*[{r["net"] for r in cols[v]} for v in four])
        if not nets:
            continue
        text += [f"### {device}, {slab} (networks: {', '.join(sorted(nets))}; real: {real_name[6:]})", "",
                 f"| target | quantity | real | A0 | {inst} | {probe}_A0 | {probe}_{inst} | share of the gap: instrument alone / network alone / both |", "|---|---|---|---|---|---|---|---|"]
        for target, label, key, digits in tm.TARGETS:
            real = tm.ct.stats([tm.value(r, key) for r in cols[real_name]])
            if not real["n"]:
                continue
            vals = []
            for v in four:
                s = tm.ct.stats([tm.value(r, key) for r in cols[v] if r["net"] in nets])
                vals.append(s["median"] if s["n"] else None)
            if any(x is None for x in vals):
                continue
            gap = real["median"] - vals[0]
            row = {"real": real["median"], "real_sd": real.get("sd"), **dict(zip(four, vals))}
            if real.get("sd") and abs(gap) > 0.5 * real["sd"]:
                shares = [(v - vals[0]) / gap for v in vals[1:]]
                row["shares"] = dict(zip(("instrument", "network", "both"), shares))
                share_text = " / ".join(f"{s:+.2f}" for s in shares)
            else:
                share_text = "(no gap)"
            text.append(f"| {target} | {label} | {real['median']:.{digits}f} ({real['sd']:.{digits}f}) | " + " | ".join(f"{x:.{digits}f}" for x in vals) + f" | {share_text} |")
            data.setdefault(f"{device}/{slab}", {})[label] = row
        text.append("")
(HERE / "out" / f"shares2_{inst}_{probe}.md").write_text("\n".join(text) + "\n")
(HERE / "out" / f"shares2_{inst}_{probe}.json").write_text(json.dumps(data, indent=1, default=float) + "\n")
print("\n".join(text))
