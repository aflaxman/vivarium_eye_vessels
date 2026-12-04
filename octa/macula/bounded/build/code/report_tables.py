"""The package's report (vnv.report, seeds 101 to 108) of several variants against the unchanged engine.

    py.sh code/report_tables.py U S Bm Bs ...   -> tables/report.md, results_report.json

Reads work/reports/NAME/{anatomy,structure}_{summary,per_network}.csv. For each variant: the classes that the
report itself prints (anatomy: mean within one / one to two / beyond two tolerances; statistics with the mean
outside the real range; statistics outside the real range per eye), and every quantity whose mean moves by
more than half a tolerance (anatomy) or half a real SD (image statistics) against U, with the eyes that fall
and rise. Nothing is added up into a score. If my report of U or S equals the check's (octa/macula/engine_verify/
work/reports/base, best) in every number, that is said.
"""
import json
import sys

import numpy as np
import pandas as pd

from common import CHECK, HERE, LABEL, WORK

names = sys.argv[1:]
R = WORK / "reports"
A = {n: pd.read_csv(R / n / "anatomy_summary.csv", index_col=0) for n in names}
P = {n: pd.read_csv(R / n / "anatomy_per_network.csv", index_col=0) for n in names}
T = {n: pd.read_csv(R / n / "structure_summary.csv", index_col=0) for n in names}
Q = {n: pd.read_csv(R / n / "structure_per_network.csv", index_col=0) for n in names}
out: dict = {}
lines = ["# The package's report on the seeds 101 to 108 (eight judging eyes), per variant", ""]

lines += ["**Against the check's own reports** (the same command on the study's patch):", ""]
for mine, theirs in (("U", "base"), ("S", "best")):
    if mine not in names:
        continue
    same = True
    for table in ("anatomy_per_network.csv", "structure_per_network.csv", "anatomy_summary.csv", "structure_summary.csv"):
        a = pd.read_csv(R / mine / table, index_col=0).select_dtypes("number")
        b = pd.read_csv(CHECK / "work/reports" / theirs / table, index_col=0)[a.columns].reindex(a.index)
        same &= bool(np.array_equal(a.to_numpy(float), b.to_numpy(float), equal_nan=True))
    out[f"equals_check_{mine}"] = same
    lines.append(f"- my report of {mine}: every number of the four tables equal to the check's `{theirs}`: {same}")
lines.append("")


def classes(summary: pd.DataFrame) -> tuple[int, int, int]:
    d = summary["deviation"].abs()
    return int((d <= 1).sum()), int(((d > 1) & (d <= 2)).sum()), int((d > 2).sum())


lines += [
    "**What the report prints of itself** (diagnostics; the report says: no score, a panel decides)",
    "",
    "| | " + " | ".join(LABEL.get(n, n).split(" ")[0] for n in names) + " |",
    "|---|" + "---|" * len(names),
    "| anatomy (49 quantities): mean within one tolerance / one to two / beyond two | " + " | ".join("{} / {} / {}".format(*classes(A[n])) for n in names) + " |",
    "| image statistics (31) with the mean outside the real range | " + " | ".join(str(int((~T[n]["in_real_range"].astype(bool)).sum())) for n in names) + " |",
    "| statistics outside the real range per eye | " + " | ".join(f"{T[n]['networks_outside'].sum() / 8:.2f}" for n in names) + " |",
    "| anatomical quantities equal to U in every eye to the last digit | " + " | ".join("" if n == "U" else str(sum(np.array_equal(P["U"][q].to_numpy(float), P[n][q].to_numpy(float), equal_nan=True) for q in A["U"].index)) for n in names) + " |",
    "| image statistics equal to U in every eye to the last digit | " + " | ".join("" if n == "U" else str(sum(np.array_equal(Q["U"][q].to_numpy(float), Q[n][q].to_numpy(float), equal_nan=True) for q in T["U"].index)) for n in names) + " |",
    "",
]
for n in names:
    out[n] = dict(anatomy_classes=classes(A[n]), statistics_mean_outside=int((~T[n]["in_real_range"].astype(bool)).sum()), statistics_outside_per_eye=float(T[n]["networks_outside"].sum() / 8))

for n in names:
    if n == "U":
        continue
    rows = []
    for q in A["U"].index:
        a, b = A["U"].loc[q], A[n].loc[q]
        tol = a["tolerance"]
        d = (P[n][q] - P["U"][q]).to_numpy(float)
        d = d[np.isfinite(d)]
        shift = (b["mean"] - a["mean"]) / tol if tol else float("nan")
        rows.append((abs(shift) if np.isfinite(shift) else 0.0, q, a, b, shift, d))
    out[n]["anatomy"] = {q: dict(unchanged=float(a["mean"]), variant=float(b["mean"]), shift_tolerances=float(shift), from_target_unchanged=float(a["deviation"]), from_target_variant=float(b["deviation"]), beyond_two_unchanged=int(a["networks_beyond_two_tolerances"]), beyond_two_variant=int(b["networks_beyond_two_tolerances"])) for _, q, a, b, shift, d in rows}
    moved = [r for r in sorted(rows, key=lambda r: -r[0]) if r[0] > 0.5]
    largest = max(rows, key=lambda r: r[0])
    lines += [f"**{LABEL.get(n, n)} against U, anatomy scorecard**: quantities whose mean moves by more than half a tolerance: {len(moved)} of 49 (the largest shift of all: {largest[1]}, {largest[4]:+.2f} tolerances).", ""]
    if moved:
        lines += ["| quantity | target +- tolerance | U: mean (tolerances from target) | variant: mean (tolerances from target) | shift in tolerances | eyes that fall / rise | eyes beyond two tolerances: U -> variant |", "|---|---|---|---|---|---|---|"]
        for _, q, a, b, shift, d in moved:
            lines.append(f"| {q} | {a['target']:.4g} +- {a['tolerance']:.3g} | {a['mean']:.4g} ({a['deviation']:+.2f}) | {b['mean']:.4g} ({b['deviation']:+.2f}) | {shift:+.2f} | {(d < 0).sum()} / {(d > 0).sum()} | {int(a['networks_beyond_two_tolerances'])} -> {int(b['networks_beyond_two_tolerances'])} |")
        lines.append("")
    rows = []
    for q in T["U"].index:
        a, b = T["U"].loc[q], T[n].loc[q]
        d = (Q[n][q] - Q["U"][q]).to_numpy(float)
        d = d[np.isfinite(d)]
        shift = (b["mean"] - a["mean"]) / a["real_sd"] if a["real_sd"] else float("nan")
        rows.append((abs(shift) if np.isfinite(shift) else 0.0, q, a, b, shift, d))
    out[n]["statistics"] = {q: dict(unchanged=float(a["mean"]), variant=float(b["mean"]), shift_real_sds=float(shift), in_range_unchanged=bool(a["in_real_range"]), in_range_variant=bool(b["in_real_range"])) for _, q, a, b, shift, d in rows}
    moved = [r for r in sorted(rows, key=lambda r: -r[0]) if r[0] > 0.5]
    largest = max(rows, key=lambda r: r[0])
    lines += [f"**{LABEL.get(n, n)} against U, image statistics**: statistics whose mean moves by more than half a real SD: {len(moved)} of 31 (the largest shift of all: {largest[1]}, {largest[4]:+.2f} real SDs).", ""]
    if moved:
        lines += ["| statistic | real mean (SD), range | U: mean | variant: mean | shift in real SDs | eyes that fall / rise | eyes outside the real range: U -> variant | mean in range: U -> variant |", "|---|---|---|---|---|---|---|---|"]
        for _, q, a, b, shift, d in moved:
            lines.append(f"| {q} | {a['real_mean']:.4g} ({a['real_sd']:.3g}), {a['real_min']:.4g} to {a['real_max']:.4g} | {a['mean']:.4g} | {b['mean']:.4g} | {shift:+.2f} | {(d < 0).sum()} / {(d > 0).sum()} | {int(a['networks_outside'])} -> {int(b['networks_outside'])} | {bool(a['in_real_range'])} -> {bool(b['in_real_range'])} |")
        lines.append("")
# the three distances from the fovea, eye by eye, as the report's own card has them
keys = ("fovea_to_vessel_gt40um_dfd", "fovea_to_vessel_gt60um_dfd")
for key in keys:
    a = A["U"].loc[key]
    lines += [f"**{key}, eye by eye in the report** (target {a['target']:.4f} +- {a['tolerance']:.4f})", "", "| eye | " + " | ".join(LABEL.get(n, n).split(" ")[0] for n in names) + " |", "|---|" + "---|" * len(names)]
    for eye in P["U"].index:
        lines.append(f"| {eye} | " + " | ".join(f"{P[n].loc[eye, key]:.3f}" for n in names) + " |")
    lines.append("| eyes more than two tolerances too near | " + " | ".join(str(int((P[n][key] < a["target"] - 2 * a["tolerance"]).sum())) for n in names) + " |")
    lines.append("")
(HERE / "tables" / "report.md").write_text("\n".join(lines) + "\n")
(HERE / "results_report.json").write_text(json.dumps(out, indent=1, default=float))
print("\n".join(lines))
