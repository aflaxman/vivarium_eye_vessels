"""Second judge: the picture rows as the mean of TWO acquisitions (noise seeds 1 and 2 of render_v1, form all), before / now /
PROBE without the bed, eyes 6001 to 6004; and how far two acquisitions of one network differ (the noise of a row).
    python jm_pic_two.py -> pictures/jm_pic_two.json, jm_pic_two.md      (rows and definitions: jm_pic_rows.py, judge B's)"""
import json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.argv = sys.argv[:1]
import jm_pic_rows as R  # noqa: E402  (runs its table again; the definitions are taken from it)

rendered = R.rows_of(HERE / "measured_rendered.jsonl")
out, text = {}, []
for device in ("triton_3mm", "plex_3mm"):
    text += [f"### {device}, superficial slab: mean of two acquisitions (noise seeds 1 and 2), eyes 6001 to 6004", "",
             "| quantity | real: median (10th to 90th percentile) | before, by eye | now, by eye | PROBE without the bed, by eye | now less before: by eye; mean | now less probe: by eye; mean | two acquisitions of one network differ by (mean of the absolute difference over the twelve networks) |", "|---|---|---|---|---|---|---|---|"]
    real_rows = {r["quantity"]: r["real"] for r in R.out[device]["rows"]}
    out[device] = []
    for label, fn, digits, equal in R.QUANTITIES:
        cell, noise = {}, []
        for design in ("before", "now", "probe"):
            by = []
            for seed in R.SEEDS:
                v = []
                for d in (design, design + "s2"):
                    hit = [x for x in rendered if x["design"] == d and x["device"] == device and int(x["seed"]) == seed]
                    v.append(fn(hit[0]["slabs"]["superficial"]) if hit else None)
                if None not in v:
                    noise.append(abs(v[0] - v[1]))
                good = [x for x in v if x is not None]
                by.append(float(np.mean(good)) if len(good) == 2 else None)
            cell[design] = by
        d_nb = [None if a is None or b is None else b - a for a, b in zip(cell["before"], cell["now"])]
        d_np = [None if a is None or b is None else b - a for a, b in zip(cell["probe"], cell["now"])]
        fmt = lambda v: ", ".join("-" if x is None else f"{x:.{digits}f}" for x in v)
        fd = lambda v: ", ".join("-" if x is None else f"{x:+.{digits}f}" for x in v) + ("; " + f"{np.mean([x for x in v if x is not None]):+.{digits}f}" if any(x is not None for x in v) else "")
        rr = real_rows.get(label)
        real_cell = f"{rr['median']:.{digits}f} ({rr['p10']:.{digits}f} to {rr['p90']:.{digits}f})" if rr else "-"
        nz = float(np.mean(noise)) if noise else None
        text.append(f"| {label} | {real_cell} | {fmt(cell['before'])} | {fmt(cell['now'])} | {fmt(cell['probe'])} | {fd(d_nb)} | {fd(d_np)} | {'-' if nz is None else f'{nz:.{digits}f}'} |")
        out[device].append({"quantity": label, "real": rr, **cell, "now_less_before": d_nb, "now_less_probe": d_np, "mean_absolute_difference_of_two_acquisitions": nz, "pairs": len(noise)})
    text.append("")
(HERE / "jm_pic_two.json").write_text(json.dumps(out, indent=1) + "\n")
(HERE / "jm_pic_two.md").write_text("\n".join(text) + "\n")
print("\n".join(text))
