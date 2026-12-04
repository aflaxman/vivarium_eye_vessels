"""The harness rows (AngioVue 3 mm, quick) as the mean of two acquisitions (noise seeds 1 and 2), before / now / PROBE without the
bed, eyes 6001 to 6004; counts on circles as the sum over the four circles. The numbers and definitions are the harness's.
    python jm_harness_two.py -> work/harness_two.json, work/harness_two.md"""
import json
from pathlib import Path
import numpy as np
H = Path(__file__).resolve().parent.parent / "work" / "harness"
ROWS = [("closed share at the cut that leaves 15 mm/mm2 of line", 3), ("rater's closed share", 3), ("share of the line in links at 14 mm/mm2", 3), ("alignment between strands", 3),
        ("tracer (0.25 W): free ends per mm", 2), ("largest piece, share of the line, at 15 mm/mm2", 3), ("length of line at 0.5 W", 1), ("the cut that leaves 15 mm/mm2 of line", 3),
        ("spokes among all crossings on circles", 1), ("straight radial lines among all crossings on circles", 1), ("vessels that stand out from the local bed on circles", 1),
        ("bed of the nerve fibre layer", 1)]


def value(path, label):
    if not path.exists():
        return None, None
    for line in path.read_text().splitlines():
        if line.startswith("| " + label):
            parts = [p.strip() for p in line.strip().strip("|").split("|")]
            cell = parts[2]
            try:
                nums = [float(x) for x in cell.split("/")]
            except ValueError:
                return parts[1], None
            return parts[1], float(sum(nums))
    return None, None


out, text = {}, ["| quantity (the harness's words; counts on circles are sums over the four circles) | real, or what is published | before, by eye | now, by eye | PROBE without the bed, by eye | now less before: by eye; mean | now less probe: by eye; mean | two acquisitions of one network differ by |", "|---|---|---|---|---|---|---|---|"]
for label, digits in ROWS:
    cell, noise, real = {}, [], None
    for what in ("before", "now", "nobed"):
        by = []
        for seed in (6001, 6002, 6003, 6004):
            r1, v1 = value(H / f"{what}_{seed}.md", label)
            r2, v2 = value(H / f"{what}_{seed}_s2.md", label)
            real = real or r1 or r2
            if v1 is not None and v2 is not None:
                noise.append(abs(v1 - v2)); by.append(0.5 * (v1 + v2))
            else:
                by.append(v1 if v2 is None else v2)
        cell[what] = by
    d_nb = [None if a is None or b is None else b - a for a, b in zip(cell["before"], cell["now"])]
    d_np = [None if a is None or b is None else b - a for a, b in zip(cell["nobed"], cell["now"])]
    fmt = lambda v: ", ".join("-" if x is None else f"{x:.{digits}f}" for x in v)
    fd = lambda v: ", ".join("-" if x is None else f"{x:+.{digits}f}" for x in v) + "; " + f"{np.mean([x for x in v if x is not None]):+.{digits}f}"
    nz = float(np.mean(noise)) if noise else None
    text.append(f"| {label} | {real} | {fmt(cell['before'])} | {fmt(cell['now'])} | {fmt(cell['nobed'])} | {fd(d_nb)} | {fd(d_np)} | {'-' if nz is None else f'{nz:.{digits}f}'} |")
    out[label] = {"real": real, **cell, "now_less_before": d_nb, "now_less_probe": d_np, "mean_absolute_difference_of_two_acquisitions": nz}
(H.parent / "harness_two.json").write_text(json.dumps(out, indent=1) + "\n")
(H.parent / "harness_two.md").write_text("\n".join(text) + "\n")
print("\n".join(text))
