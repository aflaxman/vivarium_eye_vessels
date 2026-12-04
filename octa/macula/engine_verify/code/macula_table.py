"""My counts near the macula beside the study's, eyes 6001 to 6008, unchanged and best variant.
-> work/macula_table.md, work/macula_table.json

For every quantity: the study's mean (its per-eye numbers, work/scan/*.json of the study), my mean and SD between
the eight eyes (ddof 1), the largest difference between my number and the study's in any eye, the paired
difference best minus unchanged (mean, SD of the eight differences), in how many eyes it falls and rises, and
the difference over the SD between eyes of the unchanged engine and over its own standard error.
"""
import json

import numpy as np

from common import MACULA_EYES, STUDY, WORK

mine = {m: {e: json.loads((WORK / "macula" / f"{e}__{m}.json").read_text()) for e in MACULA_EYES} for m in ("base", "best")}
theirs = {
    "base": json.loads((STUDY / "work/scan/base.json").read_text())["eyes"],
    "best": json.loads((STUDY / "work/scan/ref40_f15_tm1_nt_hold.json").read_text())["eyes"],
}


def per_mm(e: dict, suffix: str = "") -> float:
    return e[f"supplying_side_branches{suffix}"] / max(e[f"supplying_length{suffix}"], 1e-9)


def their_per_mm(e: dict, arterial: bool = False) -> float:
    rows = [r for r in e["supplying"] if (r["vtype"] == 1 or not arterial)]
    return sum(r["side_branches"] for r in rows) / max(sum(r["length_followed"] for r in rows), 1e-9)


Q = []  # (label, mine(e), theirs(e) or None)
for r in ("0.6", "0.8", "1", "1.2"):
    tr = {"1": "1.0"}.get(r, r)
    for cls, suffix in (("all", ""), ("ge15", "_ge15"), ("ge20", "_ge20"), ("ge25", "_ge25")):
        name = {"all": "all", "ge15": "15 um and more", "ge20": "20 um and more", "ge25": "25 um and more"}[cls]
        Q.append((f"rows across the {tr} mm circle, {name}", lambda e, r=r, cls=cls: e[f"across_{r}_{cls}"], lambda e, tr=tr, suffix=suffix: e[f"rows_on_{tr}{suffix}"]))
    Q.append((f"rows across the {tr} mm circle, one end inside and one outside (my second reading)", lambda e, r=r: e[f"net_across_{r}_all"], None))
    Q.append((f"straight rows aimed at the fovea on {tr} mm", lambda e, r=r: e[f"straight_radial_{r}"], lambda e, tr=tr: e[f"straight_radial_on_{tr}"]))
    Q.append((f"the same, 15 um and more", lambda e, r=r: e[f"straight_radial_{r}_ge15"], lambda e, tr=tr: e[f"straight_radial_on_{tr}_ge15"]))
    Q.append((f"aimed at the fovea and at most 3 um rms off a line, on {tr} mm (my second reading)", lambda e, r=r: e[f"straight_rms_radial_{r}"], None))
Q.append(("rows of 25 um and more across the 0.45 mm circle", lambda e: e["across_0.45_ge25"], lambda e: e["rows_on_0.45_ge25"]))
Q.append(("vessels of 20 um and more entering the 3 mm field", lambda e: e["supplying"], lambda e: e["supplying_n"]))
Q.append(("of them arterial", lambda e: e["supplying_arterial"], lambda e: e["supplying_arterial"]))
Q.append(("side branches per mm of a supplying vessel (both systems), per eye", lambda e: per_mm(e), lambda e: their_per_mm(e)))
Q.append(("side branches per mm of a supplying ARTERIOLE, per eye", lambda e: per_mm(e, "_arterial"), lambda e: their_per_mm(e, True)))
for zone, tz in (("within_0.8", "within_0.8"), ("0.8_to_1.5", "0.8_to_1.5")):
    label = zone.replace("_", " ")
    Q.append((f"vessel of 20 um and more {label} mm (mm per eye)", lambda e, z=zone: e[f"length_{z}_ge20"], lambda e, z=tz: e[f"all_mm_{z}_ge20"]))
    Q.append((f"of it round the fovea (more than 60 degrees off the radius)", lambda e, z=zone: e[f"round_{z}_ge20"], lambda e, z=tz: e[f"round_mm_{z}_ge20"]))
    Q.append((f"vessel of 25 um and more {label} mm (mm per eye)", lambda e, z=zone: e[f"length_{z}_ge25"], lambda e, z=tz: e[f"all_mm_{z}_ge25"]))
    Q.append((f"of it round the fovea", lambda e, z=zone: e[f"round_{z}_ge25"], lambda e, z=tz: e[f"round_mm_{z}_ge25"]))
for zone in ("1.5_to_2.4", "2.4_to_3.5"):
    label = zone.replace("_", " ")
    Q.append((f"vessel of 20 um and more {label} mm (mm per eye) (mine only)", lambda e, z=zone: e[f"length_{z}_ge20"], None))
    Q.append((f"of it round the fovea (mine only)", lambda e, z=zone: e[f"round_{z}_ge20"], None))
for cut in (20, 25, 30, 40):
    Q.append((f"nearest point of a row of {cut} um and more (mm from the fovea)", lambda e, c=cut: e[f"nearest_ge{c}"], None))
    Q.append((f"nearest node of a row of {cut} um and more (the study's reading)", lambda e, c=cut: e[f"nearest_node_ge{c}"], (lambda e, c=cut: e[f"nearest_ge{c}_mm"]) if cut != 40 else None))
for zone in ("within_0.8", "0.8_to_1.5", "1.5_to_2.4"):
    label = zone.replace("_", " ")
    Q.append((f"length of all rows {label} mm (mm per eye) (mine only)", lambda e, z=zone: e[f"length_{z}_all"], None))
    Q.append((f"length of rows under 15 um {label} mm (mine only)", lambda e, z=zone: e[f"length_{z}_lt15"], None))
    Q.append((f"length of rows of 15 to 20 um {label} mm (mine only)", lambda e, z=zone: e[f"length_{z}_15to20"], None))
Q.append(("ends of rows within 1.5 mm (mine only)", lambda e: e["terminals_within_1.5"], None))
Q.append(("forks within 1.5 mm (mine only)", lambda e: e["forks_within_1.5"], None))

lines = [
    "# Counts near the macula, eyes 6001 to 6008: mine beside the study's",
    "",
    "| quantity | unchanged: study | unchanged: mine, mean (SD between eyes) | best: study | best: mine, mean (SD) | largest difference mine - study in any eye (unchanged; best) | best - unchanged, paired: mean (SD of the 8 differences) | eyes in which it falls / rises | difference over the SD between unchanged eyes | over its own standard error |",
    "|---|---|---|---|---|---|---|---|---|---|",
]
out = {}
for label, fm, ft in Q:
    a = np.array([fm(mine["base"][e]) for e in MACULA_EYES], float)
    b = np.array([fm(mine["best"][e]) for e in MACULA_EYES], float)
    d = b - a
    if ft is not None:
        ta = np.array([ft(theirs["base"][e]) for e in MACULA_EYES], float)
        tb = np.array([ft(theirs["best"][e]) for e in MACULA_EYES], float)
        their = (f"{np.nanmean(ta):.2f}", f"{np.nanmean(tb):.2f}", f"{np.nanmax(np.abs(a - ta)):.3g}; {np.nanmax(np.abs(b - tb)):.3g}")
    else:
        their = ("", "", "")
    sd_a, sd_d = a.std(ddof=1), d.std(ddof=1)
    se = sd_d / np.sqrt(len(d))
    out[label] = dict(mine_base=a.tolist(), mine_best=b.tolist(), base_mean=a.mean(), base_sd=sd_a, best_mean=b.mean(), best_sd=b.std(ddof=1), diff_mean=d.mean(), diff_sd=sd_d, theirs_base=their[0], theirs_best=their[1])
    lines.append(
        f"| {label} | {their[0]} | {a.mean():.2f} ({sd_a:.2f}) | {their[1]} | {b.mean():.2f} ({b.std(ddof=1):.2f}) | {their[2]} | {d.mean():+.2f} ({sd_d:.2f}) | {(d < 0).sum()} / {(d > 0).sum()} | "
        f"{d.mean() / sd_a if sd_a > 0 else float('nan'):+.1f} | {d.mean() / se if se > 0 else float('nan'):+.1f} |"
    )
# pooled numbers the study gives as pooled
for mode in ("base", "best"):
    es = [mine[mode][e] for e in MACULA_EYES]
    pooled = sum(e["supplying_side_branches"] for e in es) / sum(e["supplying_length"] for e in es)
    pooled_a = sum(e["supplying_side_branches_arterial"] for e in es) / sum(e["supplying_length_arterial"] for e in es)
    start = np.median([v for e in es for v in e["supplying_lumen_start"]])
    end = np.median([v for e in es for v in e["supplying_lumen_end_whole"]])
    side = np.median([v for e in es for v in e["supplying_side_lumens"]])
    wide = sum(e[f"wide_{r}"] for e in es for r in ("0.8", "1", "1.2"))
    wide_radial = sum(e[f"wide_radial_{r}"] for e in es for r in ("0.8", "1", "1.2"))
    wide_f = sum(e[f"wide_followed_{r}"] for e in es for r in ("0.8", "1", "1.2"))
    wide_s = sum(e[f"wide_straight_{r}"] for e in es for r in ("0.8", "1", "1.2"))
    out[f"pooled_{mode}"] = dict(side_branches_per_mm=pooled, arterial=pooled_a, lumen_start=start, lumen_end=end, side_lumen=side, wide_radial_share=wide_radial / wide, wide_straight_share=wide_s / wide_f)
    lines.append("")
    lines.append(
        f"Pooled over the eight eyes, {'unchanged' if mode == 'base' else 'best variant'} (mine): side branches per mm of a supplying vessel {pooled:.2f} (arterioles alone {pooled_a:.2f}); "
        f"lumen at the entry {start:.1f} um, after 1.2 mm {end:.1f} um (median); side branches {side:.1f} um (median); of the rows of 20 um and more on the 0.8, 1.0 and 1.2 mm circles "
        f"{wide_radial / wide:.2f} lie within 20 degrees of the radius and {wide_s / wide_f:.2f} are straight over 200 um."
    )
(WORK / "macula_table.md").write_text("\n".join(lines) + "\n")
(WORK / "macula_table.json").write_text(json.dumps(out, indent=1, default=float))
print("\n".join(lines))
