"""The package's report of U against that of B* (seeds 101 to 108), by my own reading of its files.

    python code/report_compare.py     -> work/report_compare.md, work/report_compare.json

1. My two reports against the colleague's kept ones (build/work/reports/{U,Bs}): every number of the four
   tables of each.
2. Anatomy scorecard (49 quantities): the shift of the mean of the eight eyes in tolerances, and, because a
   mean hides eyes, the shift of every single eye: how many eyes move by more than half a tolerance and by
   more than one, and the largest move.
3. Image statistics (31): the same in SDs between the real eyes, beside what ANOTHER HAND does to the same
   statistic of the unchanged eye (work/fundus.json: the unchanged table drawn with labeller seed k + 1000).
"""
import json

import numpy as np
import pandas as pd

from common import BUILD, WORK

FILES = ("anatomy_per_network.csv", "anatomy_summary.csv", "structure_per_network.csv", "structure_summary.csv")
lines: list[str] = ["# The package's report on the seeds 101 to 108: U against B*", ""]
out: dict = {}

# 1. mine against the colleague's
lines += ["## 1. My reports against the colleague's kept reports", "", "| report | file | cells | numbers that differ | largest absolute difference |", "|---|---|---|---|---|"]
for name in ("U", "Bs"):
    for file in FILES:
        mine = pd.read_csv(WORK / "reports" / name / file)
        theirs = pd.read_csv(BUILD / "work" / "reports" / name / file)
        same_shape = mine.shape == theirs.shape and list(mine.columns) == list(theirs.columns)
        differ, largest = -1, float("nan")
        if same_shape:
            num_m, num_t = mine.select_dtypes("number").to_numpy(float), theirs.select_dtypes("number").to_numpy(float)
            both_nan = np.isnan(num_m) & np.isnan(num_t)
            text_m, text_t = mine.select_dtypes(exclude="number").fillna("").astype(str), theirs.select_dtypes(exclude="number").fillna("").astype(str)
            differ = int((~both_nan & (num_m != num_t)).sum()) + int((text_m.to_numpy() != text_t.to_numpy()).sum())
            largest = float(np.nanmax(np.abs(num_m - num_t))) if num_m.size else 0.0
        lines.append(f"| {name} | {file} | {mine.shape[0]} x {mine.shape[1]} | {differ if same_shape else 'another shape'} | {largest:.3g} |")
        out[f"{name}/{file}"] = dict(differ=differ, largest=largest)
lines.append("")

# 2. anatomy
summary = {name: pd.read_csv(WORK / "reports" / name / "anatomy_summary.csv").set_index("quantity") for name in ("U", "Bs")}
per = {name: pd.read_csv(WORK / "reports" / name / "anatomy_per_network.csv").set_index("network") for name in ("U", "Bs")}
tol, target = summary["U"]["tolerance"], summary["U"]["target"]
rows = []
for q in summary["U"].index:
    d_eye = ((per["Bs"][q] - per["U"][q]) / tol[q]).dropna()
    worst = d_eye.abs().idxmax() if len(d_eye) and d_eye.abs().max() > 0 else ""
    rows.append(dict(
        quantity=q, target=float(target[q]), tolerance=float(tol[q]), mean_U=float(summary["U"].loc[q, "mean"]), mean_B=float(summary["Bs"].loc[q, "mean"]),
        shift=float((summary["Bs"].loc[q, "mean"] - summary["U"].loc[q, "mean"]) / tol[q]),
        dev_U=float(summary["U"].loc[q, "deviation"]), dev_B=float(summary["Bs"].loc[q, "deviation"]),
        eyes_half=int((d_eye.abs() > 0.5).sum()), eyes_one=int((d_eye.abs() > 1.0).sum()),
        largest_eye=str(worst), largest_move=float(d_eye[worst]) if worst else 0.0,
        eyes_equal=int((per["Bs"][q].to_numpy() == per["U"][q].to_numpy()).sum()), n=int(len(d_eye)),
        beyond_two_U=int(summary["U"].loc[q, "networks_beyond_two_tolerances"]), beyond_two_B=int(summary["Bs"].loc[q, "networks_beyond_two_tolerances"]),
    ))
anat = pd.DataFrame(rows)
out["anatomy"] = rows


def classes(dev: pd.Series) -> str:
    a = dev.abs()
    return f"{int((a <= 1).sum())} / {int(((a > 1) & (a <= 2)).sum())} / {int((a > 2).sum())}"


top = anat["shift"].abs().idxmax()
lines += ["## 2. Anatomy scorecard (49 quantities)", "",
          f"- mean within one tolerance / one to two / beyond two: U {classes(anat['dev_U'])}, B* {classes(anat['dev_B'])}",
          f"- quantities whose MEAN of the eight eyes moves by more than half a tolerance: {int((anat['shift'].abs() > 0.5).sum())} (largest: {anat.loc[top, 'quantity']}, {anat.loc[top, 'shift']:+.2f} tolerances)",
          f"- quantities in which AT LEAST ONE EYE moves by more than half a tolerance: {int((anat['eyes_half'] > 0).sum())}; by more than one tolerance: {int((anat['eyes_one'] > 0).sum())}",
          f"- quantities equal to U in every eye to the last digit: {int((anat['eyes_equal'] == 8).sum())}",
          f"- single eyes beyond two tolerances, counted over all quantities (a count of cells, no score): U {int(anat['beyond_two_U'].sum())}, B* {int(anat['beyond_two_B'].sum())}", "",
          "Every quantity in which an eye moves by more than half a tolerance, or the mean by more than a quarter:", "",
          "| quantity | target +- tolerance | U: mean (tolerances from target) | B*: mean (tolerances from target) | shift of the mean (tolerances) | eyes that move by more than 0.5 / 1 tolerance | largest move of one eye | eyes beyond two tolerances: U -> B* |", "|---|---|---|---|---|---|---|---|"]
for r in anat.sort_values("shift", key=lambda s: -s.abs()).to_dict("records"):
    if r["eyes_half"] > 0 or abs(r["shift"]) > 0.25:
        lines.append(f"| {r['quantity']} | {r['target']:.4g} +- {r['tolerance']:.3g} | {r['mean_U']:.4g} ({r['dev_U']:+.2f}) | {r['mean_B']:.4g} ({r['dev_B']:+.2f}) | {r['shift']:+.2f} | {r['eyes_half']} / {r['eyes_one']} of {r['n']} | {r['largest_eye']} {r['largest_move']:+.2f} | {r['beyond_two_U']} -> {r['beyond_two_B']} |")
lines.append("")

# 3. image statistics
ssum = {name: pd.read_csv(WORK / "reports" / name / "structure_summary.csv").set_index("statistic") for name in ("U", "Bs")}
sper = {name: pd.read_csv(WORK / "reports" / name / "structure_per_network.csv").set_index("network") for name in ("U", "Bs")}
fundus = json.loads((WORK / "fundus.json").read_text()) if (WORK / "fundus.json").exists() else None
rows = []
for s in ssum["U"].index:
    sd = float(ssum["U"].loc[s, "real_sd"])
    d_eye = ((sper["Bs"][s] - sper["U"][s]) / sd).dropna()
    row = dict(statistic=s, real_mean=float(ssum["U"].loc[s, "real_mean"]), real_sd=sd, real_min=float(ssum["U"].loc[s, "real_min"]), real_max=float(ssum["U"].loc[s, "real_max"]),
               mean_U=float(ssum["U"].loc[s, "mean"]), mean_B=float(ssum["Bs"].loc[s, "mean"]), shift=float((ssum["Bs"].loc[s, "mean"] - ssum["U"].loc[s, "mean"]) / sd),
               mean_abs_eye=float(d_eye.abs().mean()), eyes_half=int((d_eye.abs() > 0.5).sum()), eyes_one=int((d_eye.abs() > 1.0).sum()),
               outside_U=int(ssum["U"].loc[s, "networks_outside"]), outside_B=int(ssum["Bs"].loc[s, "networks_outside"]),
               in_range_U=bool(ssum["U"].loc[s, "in_real_range"]), in_range_B=bool(ssum["Bs"].loc[s, "in_real_range"]))
    if fundus:
        seeds = list(fundus["statistics"])
        get = lambda label: np.array([fundus["statistics"][k][label].get(s, np.nan) for k in seeds], float)  # noqa: E731
        u, u2, b, b2 = get("U"), get("U_other_hand"), get("Bs"), get("Bs_other_hand")
        same = lambda x, y: bool(np.array_equal(x, y, equal_nan=True))  # noqa: E731
        row.update(hand_shift=float(np.nanmean(u2) - np.nanmean(u)) / sd, hand_mean_abs_eye=float(np.nanmean(np.abs(u2 - u))) / sd, hand_eyes_half=int((np.abs(u2 - u) / sd > 0.5).sum()),
                   shift_other_hand=float(np.nanmean(b2) - np.nanmean(u2)) / sd,
                   redrawn_equals_report=same(u, sper["U"][s].to_numpy(float)) and same(b, sper["Bs"][s].to_numpy(float)))
    rows.append(row)
stat = pd.DataFrame(rows)
out["statistics"] = rows
top = stat["shift"].abs().idxmax()
lines += ["## 3. Image statistics (31); a shift is in SDs between the real eyes", "",
          f"- statistics with the mean outside the real range: U {int((~stat['in_range_U']).sum())}, B* {int((~stat['in_range_B']).sum())}",
          f"- statistics outside the real range per eye: U {stat['outside_U'].sum() / 8:.2f}, B* {stat['outside_B'].sum() / 8:.2f}",
          f"- statistics whose MEAN moves by more than half a real SD: {int((stat['shift'].abs() > 0.5).sum())} (largest: {stat.loc[top, 'statistic']}, {stat.loc[top, 'shift']:+.2f})",
          f"- statistics in which at least one eye moves by more than half a real SD: {int((stat['eyes_half'] > 0).sum())}; by more than one: {int((stat['eyes_one'] > 0).sum())}"]
if fundus:
    htop = stat["hand_shift"].abs().idxmax()
    lines += [f"- the same counts for the UNCHANGED eye drawn by another hand (labeller seed k + 1000): the mean moves by more than half a real SD in {int((stat['hand_shift'].abs() > 0.5).sum())} statistics (largest: {stat.loc[htop, 'statistic']}, {stat.loc[htop, 'hand_shift']:+.2f}); at least one eye moves by more than half a real SD in {int((stat['hand_eyes_half'] > 0).sum())}",
              f"- B* against U when BOTH are drawn by the other hand: the mean moves by more than half a real SD in {int((stat['shift_other_hand'].abs() > 0.5).sum())} statistics",
              f"- my drawings with the report's hand give the report's statistics to the last digit in {int(stat['redrawn_equals_report'].sum())} of {len(stat)} statistics"]
lines += ["", "Every statistic whose mean moves by more than a quarter of a real SD from U to B* (by either hand), or in which half the eyes move by more than half an SD:", "",
          "| statistic | real mean (SD), range | U: mean | B*: mean | shift of the mean | mean absolute move of an eye | eyes that move by more than 0.5 / 1 SD | another hand on U: shift of the mean; mean absolute move of an eye | B* against U, both by the other hand: shift of the mean | eyes outside the real range: U -> B* |", "|---|---|---|---|---|---|---|---|---|---|"]
for r in stat.sort_values("shift", key=lambda s: -s.abs()).to_dict("records"):
    if abs(r["shift"]) > 0.25 or r["eyes_half"] >= 4 or (fundus and abs(r["shift_other_hand"]) > 0.25):
        hand = f"{r['hand_shift']:+.2f}; {r['hand_mean_abs_eye']:.2f}" if fundus else ""
        other = f"{r['shift_other_hand']:+.2f}" if fundus else ""
        lines.append(f"| {r['statistic']} | {r['real_mean']:.4g} ({r['real_sd']:.3g}), {r['real_min']:.4g} to {r['real_max']:.4g} | {r['mean_U']:.4g} | {r['mean_B']:.4g} | {r['shift']:+.2f} | {r['mean_abs_eye']:.2f} | {r['eyes_half']} / {r['eyes_one']} of 8 | {hand} | {other} | {r['outside_U']} -> {r['outside_B']} |")
lines.append("")
(WORK / "report_compare.md").write_text("\n".join(lines) + "\n")
(WORK / "report_compare.json").write_text(json.dumps(out, indent=1, default=str))
print("\n".join(lines))
