"""My two reports (seeds 101 to 108, unchanged and best variant) side by side, and against the study's.
-> work/report_compare.md, work/report_compare.json

For each of the 49 anatomical quantities: mean of the eight eyes, unchanged and best, in tolerances from the
target; the shift in tolerances; the paired difference eye by eye (mean, SD, how many eyes fall and rise);
eyes beyond two tolerances before and after. For each of the 31 image statistics: mean, shift in real SDs,
whether the mean lies in the real range, eyes outside before and after. Nothing is added up into a score;
the counts by class are those that the report itself prints.
"""
import json

import numpy as np
import pandas as pd

from common import STUDY, WORK

mine = {n: WORK / "reports" / n for n in ("base", "best")}
theirs = {"base": STUDY / "work/reports/base", "best": STUDY / "work/reports/ref40_f15_tm1_nt_hold"}
out: dict = {}
lines = ["# The package's report on the seeds 101 to 108: unchanged engine and best variant (my runs)", ""]

# 1. are my reports the study's?
lines += ["## My reports against the study's (the same command, the study's copy of the engine)", ""]
for name in ("base", "best"):
    for table in ("anatomy_per_network.csv", "structure_per_network.csv", "anatomy_summary.csv", "structure_summary.csv"):
        a = pd.read_csv(mine[name] / table, index_col=0)
        b = pd.read_csv(theirs[name] / table, index_col=0)
        num_a = a.select_dtypes("number")
        num_b = b[num_a.columns].reindex(num_a.index)
        same_shape = a.shape == b.shape
        equal = bool(np.array_equal(num_a.to_numpy(float), num_b.to_numpy(float), equal_nan=True))
        worst = float(np.nanmax(np.abs(num_a.to_numpy(float) - num_b.to_numpy(float)))) if not equal else 0.0
        out[f"{name}/{table}"] = dict(same_shape=same_shape, equal=equal, largest_difference=worst)
        lines.append(f"- {name} {table}: shape {a.shape}, every number equal to the study's: {equal}" + ("" if equal else f" (largest difference {worst:.3g})"))
lines.append("")

# 2. anatomy
A = {n: pd.read_csv(mine[n] / "anatomy_summary.csv", index_col=0) for n in mine}
P = {n: pd.read_csv(mine[n] / "anatomy_per_network.csv", index_col=0) for n in mine}


def classes(summary: pd.DataFrame) -> tuple[int, int, int]:
    d = summary["deviation"].abs()
    return int((d <= 1).sum()), int(((d > 1) & (d <= 2)).sum()), int((d > 2).sum())


out["anatomy_classes"] = {n: classes(A[n]) for n in A}
lines += [
    "## Anatomy scorecard (49 quantities)",
    "",
    f"Mean within one tolerance / one to two / beyond two: unchanged {classes(A['base'])}, best {classes(A['best'])}.",
    "",
    "| quantity | target +- tolerance | unchanged: mean (tolerances from target) | best: mean (tolerances from target) | shift in tolerances | paired difference: mean (SD of the 8) | eyes that fall / rise | shift over its standard error | eyes beyond two tolerances: unchanged -> best |",
    "|---|---|---|---|---|---|---|---|---|",
]
rows = []
for q in A["base"].index:
    a, b = A["base"].loc[q], A["best"].loc[q]
    tol = a["tolerance"]
    d = (P["best"][q] - P["base"][q]).to_numpy(float)
    d = d[np.isfinite(d)]
    se = d.std(ddof=1) / np.sqrt(len(d)) if len(d) > 1 else float("nan")
    shift = (b["mean"] - a["mean"]) / tol if tol else float("nan")
    rows.append((abs(shift) if np.isfinite(shift) else 0, q, a, b, shift, d, se))
    out[f"anatomy/{q}"] = dict(base=float(a["mean"]), best=float(b["mean"]), dev_base=float(a["deviation"]), dev_best=float(b["deviation"]), shift_tol=float(shift), paired_mean=float(d.mean()) if len(d) else None, paired_sd=float(d.std(ddof=1)) if len(d) > 1 else None, beyond2_base=int(a["networks_beyond_two_tolerances"]), beyond2_best=int(b["networks_beyond_two_tolerances"]))
for _, q, a, b, shift, d, se in sorted(rows, key=lambda r: -r[0]):
    lines.append(
        f"| {q} | {a['target']:.4g} +- {a['tolerance']:.3g} | {a['mean']:.4g} ({a['deviation']:+.2f}) | {b['mean']:.4g} ({b['deviation']:+.2f}) | {shift:+.2f} | {d.mean():+.4g} ({d.std(ddof=1):.3g}) | {(d < 0).sum()} / {(d > 0).sum()} | "
        f"{d.mean() / se if se and se > 0 else float('nan'):+.1f} | {int(a['networks_beyond_two_tolerances'])} -> {int(b['networks_beyond_two_tolerances'])} |"
    )
unchanged = [q for q in A["base"].index if np.array_equal(P["base"][q].to_numpy(float), P["best"][q].to_numpy(float), equal_nan=True)]
lines += ["", f"Quantities equal in every eye to the last digit: {len(unchanged)} ({', '.join(unchanged)}).", ""]
out["anatomy_unchanged"] = unchanged

# 3. image statistics
T = {n: pd.read_csv(mine[n] / "structure_summary.csv", index_col=0) for n in mine}
Q = {n: pd.read_csv(mine[n] / "structure_per_network.csv", index_col=0) for n in mine}
outside = {n: int((~T[n]["in_real_range"].astype(bool)).sum()) for n in T}
per_eye = {n: float(T[n]["networks_outside"].sum() / 8) for n in T}
out["structure_outside"] = outside
out["structure_outside_per_eye"] = per_eye
lines += [
    "## Image statistics (31)",
    "",
    f"Statistics with the mean outside the real range: unchanged {outside['base']}, best {outside['best']}. Statistics outside the real range per eye: unchanged {per_eye['base']:.2f}, best {per_eye['best']:.2f}.",
    "",
    "| statistic | real mean (SD), range | unchanged: mean | best: mean | shift in real SDs | paired difference: mean (SD) | eyes that fall / rise | over its standard error | eyes outside the real range: unchanged -> best | mean in range: unchanged -> best |",
    "|---|---|---|---|---|---|---|---|---|---|",
]
rows = []
for q in T["base"].index:
    a, b = T["base"].loc[q], T["best"].loc[q]
    d = (Q["best"][q] - Q["base"][q]).to_numpy(float)
    d = d[np.isfinite(d)]
    se = d.std(ddof=1) / np.sqrt(len(d)) if len(d) > 1 else float("nan")
    shift = (b["mean"] - a["mean"]) / a["real_sd"] if a["real_sd"] else float("nan")
    rows.append((abs(shift) if np.isfinite(shift) else 0, q, a, b, shift, d, se))
    out[f"structure/{q}"] = dict(base=float(a["mean"]), best=float(b["mean"]), shift_sd=float(shift), in_range_base=bool(a["in_real_range"]), in_range_best=bool(b["in_real_range"]), outside_base=int(a["networks_outside"]), outside_best=int(b["networks_outside"]), real_min=float(a["real_min"]), real_max=float(a["real_max"]))
for _, q, a, b, shift, d, se in sorted(rows, key=lambda r: -r[0]):
    lines.append(
        f"| {q} | {a['real_mean']:.4g} ({a['real_sd']:.3g}), {a['real_min']:.4g} to {a['real_max']:.4g} | {a['mean']:.4g} | {b['mean']:.4g} | {shift:+.2f} | {d.mean():+.4g} ({d.std(ddof=1):.3g}) | {(d < 0).sum()} / {(d > 0).sum()} | "
        f"{d.mean() / se if se and se > 0 else float('nan'):+.1f} | {int(a['networks_outside'])} -> {int(b['networks_outside'])} | {bool(a['in_real_range'])} -> {bool(b['in_real_range'])} |"
    )
(WORK / "report_compare.md").write_text("\n".join(lines) + "\n")
(WORK / "report_compare.json").write_text(json.dumps(out, indent=1, default=float))
print("\n".join(lines))
