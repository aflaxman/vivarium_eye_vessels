"""The closing table: the colleague's targets, real beside the chain as specified and the models, per device
and slab; a verdict for the last column named.

    python final_tables.py [VARIANT ...] [eyes=6001,6002] [devices=angiovue_3mm,triton_3mm] [name=final_tables]
                                             -> out/final_tables.md, out/final_tables.json
    default variants: A0 VL F_VL FD15_VL (the chain as specified; the instrument changed; the same on a slab
    without the bed of the nerve fibre layer; and without the drawn vessels under 15 um as well)

A cell: median over the networks that have the variant (lobules, sprouts and units, the eyes rendered; n in the
head of the column). Verdict of the last column against the first real set: "meets" within one SD between
real eyes, "near" within two (or within a tenth of the real value), else "misses". No sum over rows is made.
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
import tables_m as tm  # noqa: E402

variants = [a for a in sys.argv[1:] if "=" not in a] or ["A0", "VL", "F_VL", "FD15_VL"]
opts = dict(a.split("=") for a in sys.argv[1:] if "=" in a)
eyes = tuple(opts["eyes"].split(",")) if "eyes" in opts else None
name = opts.get("name", "final_tables")
text, data = [], {}
for device in tuple(opts.get("devices", "angiovue_3mm,triton_3mm").split(",")):
    for slab in ("superficial", "deep"):
        cols = tm.columns(device, slab, variants=variants, eyes=eyes)
        reals = [k for k in cols if k.startswith("real")]
        have = [v for v in variants if v in cols]
        if not reals or not have:
            continue
        head = [f"{r} (n {len(cols[r])})" for r in reals] + [f"{v} (n {len(cols[v])})" for v in have]
        text += [f"### {device}, {slab}", "", "| target | quantity | " + " | ".join(head) + f" | {have[-1]} against {reals[0][6:]} |", "|---|---|" + "---|" * (len(head) + 1)]
        for target, label, key, digits in tm.TARGETS:
            real_stats = [tm.ct.stats([tm.value(r, key) for r in cols[name_]]) for name_ in reals]
            if not real_stats[0]["n"] and not label.startswith("judge"):
                continue
            cells = [f"{s['median']:.{digits}f} ({s['sd']:.{digits}f})" if s["n"] > 1 else (f"{s['median']:.{digits}f}" if s["n"] else "-") for s in real_stats]
            row = {"real": {r: s for r, s in zip(reals, real_stats)}}
            last = None
            for v in have:
                s = tm.ct.stats([tm.value(r, key) for r in cols[v]])
                cells.append(f"{s['median']:.{digits}f}" + (f" ({s['sd']:.{digits}f})" if s["n"] > 2 else "") if s["n"] else "-")
                row[v] = s
                last = s
            verdict = "-"
            r0 = real_stats[0]
            if r0["n"] > 1 and last and last["n"]:
                gap = abs(last["median"] - r0["median"])
                sd = r0["sd"] or 0.0
                verdict = "meets" if gap <= sd else ("near" if gap <= 2 * sd or gap <= 0.1 * abs(r0["median"]) else "misses")
            row["verdict"] = verdict
            text.append(f"| {target} | {label} | " + " | ".join(cells) + f" | {verdict} |")
            data.setdefault(f"{device}/{slab}", {})[label] = row
        text.append("")
(HERE / "out" / f"{name}.md").write_text("\n".join(text) + "\n")
(HERE / "out" / f"{name}.json").write_text(json.dumps(data, indent=1, default=float) + "\n")
print("\n".join(text))
