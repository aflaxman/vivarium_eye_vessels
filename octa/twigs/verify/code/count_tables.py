"""Tables from verify/work/measured.jsonl (both counters on real and rendered pictures).

    run.sh verify/code/count_tables.py  -> printed; verify/work/count_tables.json
"""
from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent.parent
records = [json.loads(line) for line in (HERE / "work" / "measured.jsonl").read_text().splitlines()]
records = [r for r in records if "error" not in r]
CIRCLES = ("0.60", "0.80", "1.00", "1.20")
ALL_CIRCLES = ("0.45", "0.60", "0.80", "1.00", "1.20")
TS = ("0.45", "0.50", "0.55", "0.60", "0.65", "0.70", "0.75")
out: dict = {}


def group(set_name, device="triton_3mm", slab="superficial", rule=None, design=None, eyes=None, who=("colleague", "mine")):
    rows = []
    for r in records:
        if r["slab"] != slab or r["device"] != device:
            continue
        if set_name == "rendered":
            if r["set"] not in who or (rule is not None and r.get("rule") != rule) or (design is not None and r.get("design") not in design) or (eyes is not None and r.get("eye") not in eyes):
                continue
        elif r["set"] != set_name:
            continue
        rows.append(r)
    # one record per (design, eye, rule): the colleague's and mine can both exist for eye 6001 (the same pixels)
    seen, uniq = set(), []
    for r in rows:
        k = (r.get("design"), r.get("eye"), r.get("rule"), r["set"] if set_name != "rendered" else "")
        if k not in seen:
            seen.add(k)
            uniq.append(r)
    return uniq


def ms(values):
    v = np.array([x for x in values if x is not None and np.isfinite(x)], float)
    return (float(v.mean()), float(v.std(ddof=1)) if len(v) > 1 else 0.0, len(v)) if len(v) else (float("nan"), float("nan"), 0)


def mine_T(r, c, t):
    return r["mine"]["counts_T"][c][t]


def theirs(r, c, key, excess="4"):
    return r["theirs"]["by_excess"][excess][c][key]


def line(name, rows, f, circles=CIRCLES, fmt="{:.1f}"):
    cells = []
    for c in circles:
        m, s, n = ms([f(r, c) for r in rows])
        cells.append((fmt + " +- " + fmt).format(m, s))
    mean4 = ms([np.nanmean([f(r, c) for c in CIRCLES]) for r in rows])
    return f"{name:44s} n {len(rows):3d} | " + " | ".join(cells) + f" | mean of 0.6-1.2: {mean4[0]:.2f} +- {mean4[1] / max(np.sqrt(mean4[2]), 1):.2f} (se)", mean4


SETS = [
    ("real Triton (OCTAGON)", group("real_triton")),
    ("T0, lobules + fitted", group("rendered", rule="T0", design=("lobules", "fitted"))),
    ("T0, lobules", group("rendered", rule="T0", design=("lobules",))),
    ("T0, fitted", group("rendered", rule="T0", design=("fitted",))),
    ("T0, sprouts (mine)", group("rendered", rule="T0", design=("sprouts",))),
    ("T1 (15)", group("rendered", rule="T1", design=("lobules", "fitted"))),
    ("T6+T3 (15)", group("rendered", rule="T6+T3", design=("lobules", "fitted"))),
    ("A = T6+T3@20, lobules + fitted", group("rendered", rule="T6+T3@20", design=("lobules", "fitted"))),
    ("A, sprouts (mine)", group("rendered", rule="T6+T3@20", design=("sprouts",))),
    ("B = T1+T6+T3@20, lobules + fitted", group("rendered", rule="T1+T6+T3@20", design=("lobules", "fitted"))),
    ("T6@20 alone, lobules (mine)", group("rendered", rule="T6@20", design=("lobules",))),
]
print("pictures:", {name: len(rows) for name, rows in SETS})

print("\n== 1. MY counter, Triton: vessels at or above T per whole circle (0.60 | 0.80 | 1.00 | 1.20 mm), mean +- SD between pictures")
for t in TS:
    print(f"-- T = {t}")
    for name, rows in SETS:
        text, mean4 = line(name, rows, lambda r, c, t=t: mine_T(r, c, t))
        out[f"mine|T{t}|{name}"] = mean4
        print("  " + text)
print("-- all crossings (my counter)")
for name, rows in SETS:
    print("  " + line(name, rows, lambda r, c: r["mine"]["counts_T"][c]["crossings"])[0])
print("-- my bed level (median persistence of all crossings, V) and my V (grey)")
for name, rows in SETS:
    print(f"  {name:44s} bed {ms([r['mine']['picture']['bed_persistence'] for r in rows])[0]:.3f} +- {ms([r['mine']['picture']['bed_persistence'] for r in rows])[1]:.3f}; V {ms([r['mine']['picture']['V'] for r in rows])[0]:.1f}; colleague's V {ms([r['theirs']['picture']['V'] for r in rows])[0]:.1f}, from wide vessels in {np.mean([r['theirs']['picture']['V_from_wide_vessels'] for r in rows]):.2f}")

print("\n== 2. The COLLEAGUE's counter run by me, Triton: stand out per whole circle at his threshold (excess 4) and at 3, 5, 6")
for excess in ("3", "4", "5", "6"):
    print(f"-- excess {excess}")
    for name, rows in SETS:
        text, mean4 = line(name, rows, lambda r, c, e=excess: theirs(r, c, "stand_out", e))
        out[f"theirs|stand_out|excess{excess}|{name}"] = mean4
        print("  " + text)
print("-- spokes among all crossings (his definition; does not depend on the excess)")
for name, rows in SETS:
    text, mean4 = line(name, rows, lambda r, c: theirs(r, c, "spokes_all_crossings"))
    out[f"theirs|spokes|{name}"] = mean4
    print("  " + text)
print("-- my spokes among all crossings (straight = at most 3 um rms from a line over 150 um; within 20 degrees)")
for name, rows in SETS:
    text, mean4 = line(name, rows, lambda r, c: r["mine"]["spokes_all"][c])
    out[f"mine|spokes|{name}"] = mean4
    print("  " + text)
print("-- his bed: brightness median, SD (V) at excess 4, mean of the circles")
for name, rows in SETS:
    print(f"  {name:44s} {np.nanmean([[theirs(r, c, 'bed_brightness_median') for c in CIRCLES] for r in rows]):.3f}, {np.nanmean([[theirs(r, c, 'bed_brightness_sd_median') for c in CIRCLES] for r in rows]):.3f}; width {np.nanmean([[theirs(r, c, 'bed_width_um_median') for c in CIRCLES] for r in rows]):.1f} +- {np.nanmean([[theirs(r, c, 'bed_width_sd_um_median') for c in CIRCLES] for r in rows]):.1f} um")

print("\n== 3. Ratio rendered T0 over real (mean of 0.6 to 1.2 mm), by threshold")
real = group("real_triton")
for design in (("lobules", "fitted"), ("lobules",), ("fitted",)):
    t0 = group("rendered", rule="T0", design=design)
    mine_ratio = [np.mean([np.nanmean([mine_T(r, c, t) for c in CIRCLES]) for r in t0]) / np.mean([np.nanmean([mine_T(r, c, t) for c in CIRCLES]) for r in real]) for t in TS]
    his_ratio = [np.mean([np.nanmean([theirs(r, c, "stand_out", e) for c in CIRCLES]) for r in t0]) / np.mean([np.nanmean([theirs(r, c, "stand_out", e) for c in CIRCLES]) for r in real]) for e in ("3", "4", "5", "6")]
    out[f"ratio|{'+'.join(design)}"] = {"mine_by_T": dict(zip(TS, mine_ratio)), "his_by_excess": dict(zip(("3", "4", "5", "6"), his_ratio))}
    print(f"  {'+'.join(design):16s} mine at T {', '.join(f'{t}: {x:.2f}' for t, x in zip(TS, mine_ratio))} | his at excess {', '.join(f'{e}: {x:.2f}' for e, x in zip(('3', '4', '5', '6'), his_ratio))}")

print("\n== 4. Paired: rule minus T0 on the same eye and design (Triton, mean of the four circles): mean +- standard error (pairs)")


def paired(rule, base="T0", design=("lobules", "fitted"), f=None, device="triton_3mm", slab="superficial"):
    a = {(r["design"], r["eye"]): r for r in group("rendered", rule=rule, design=design, device=device, slab=slab)}
    b = {(r["design"], r["eye"]): r for r in group("rendered", rule=base, design=design, device=device, slab=slab)}
    d = [np.nanmean([f(a[k], c) for c in CIRCLES]) - np.nanmean([f(b[k], c) for c in CIRCLES]) for k in sorted(set(a) & set(b))]
    d = np.array(d)
    return (float(d.mean()), float(d.std(ddof=1) / np.sqrt(len(d))), len(d)) if len(d) > 1 else (float("nan"), float("nan"), len(d))


MEASURES = [("his stand out, excess 3", lambda r, c: theirs(r, c, "stand_out", "3")), ("his stand out, excess 4", lambda r, c: theirs(r, c, "stand_out", "4")), ("his stand out, excess 5", lambda r, c: theirs(r, c, "stand_out", "5")), ("his stand out, excess 6", lambda r, c: theirs(r, c, "stand_out", "6")), ("his spokes", lambda r, c: theirs(r, c, "spokes_all_crossings")), ("my count, T 0.45", lambda r, c: mine_T(r, c, "0.45")), ("my count, T 0.50", lambda r, c: mine_T(r, c, "0.50")), ("my count, T 0.55", lambda r, c: mine_T(r, c, "0.55")), ("my count, T 0.60", lambda r, c: mine_T(r, c, "0.60")), ("my count, T 0.70", lambda r, c: mine_T(r, c, "0.70")), ("my spokes", lambda r, c: r["mine"]["spokes_all"][c])]
for rule, base, design in (("T1", "T0", ("lobules", "fitted")), ("T6+T3", "T0", ("lobules", "fitted")), ("T6+T3@20", "T0", ("lobules", "fitted")), ("T1+T6+T3@20", "T0", ("lobules", "fitted")), ("T6+T3@20", "T0", ("lobules",)), ("T6+T3@20", "T0", ("fitted",)), ("T6+T3@20", "T0", ("sprouts",)), ("T6@20", "T0", ("lobules",)), ("T6+T3@20", "T6@20", ("lobules",)), ("T1+T6+T3@20", "T6+T3@20", ("lobules", "fitted"))):
    cells = []
    for name, f in MEASURES:
        m, se, n = paired(rule, base, design, f)
        out[f"paired|{rule} - {base}|{'+'.join(design)}|{name}"] = [m, se, n]
        cells.append(f"{name} {m:+.2f} +- {se:.2f}")
    print(f"  {rule} - {base} ({'+'.join(design)}, {n} pairs): " + "; ".join(cells))
print("  -- AngioVue (the colleague's renders only)")
for rule in ("T6+T3@20", "T1+T6+T3@20"):
    cells = []
    for name, f in MEASURES:
        m, se, n = paired(rule, "T0", ("lobules", "fitted"), f, device="angiovue_3mm")
        cells.append(f"{name} {m:+.2f} +- {se:.2f}")
    print(f"  {rule} - T0 (AngioVue, {n} pairs): " + "; ".join(cells))

print("\n== 5. The other devices: real and T0 (AngioVue renders: the colleague's)")
for name, rows in (("real PLEX (AROMA, Good, every third)", group("real_plex", device="plex_3mm")), ("real AngioVue (ROSE-1 training)", group("real_angiovue", device="angiovue_3mm")), ("T0 AngioVue, lobules + fitted", group("rendered", rule="T0", design=("lobules", "fitted"), device="angiovue_3mm")), ("A AngioVue", group("rendered", rule="T6+T3@20", design=("lobules", "fitted"), device="angiovue_3mm")), ("B AngioVue", group("rendered", rule="T1+T6+T3@20", design=("lobules", "fitted"), device="angiovue_3mm")), ("T0 PLEX, lobules 6001 (mine)", group("rendered", rule="T0", design=("lobules",), device="plex_3mm")), ("A PLEX, lobules 6001 (mine)", group("rendered", rule="T6+T3@20", design=("lobules",), device="plex_3mm"))):
    if not rows:
        continue
    print("  " + line(name + ": his stand out (4)", rows, lambda r, c: theirs(r, c, "stand_out"))[0])
    print("  " + line(name + ": his spokes", rows, lambda r, c: theirs(r, c, "spokes_all_crossings"))[0])
    print("  " + line(name + ": mine T 0.50", rows, lambda r, c: mine_T(r, c, "0.50"))[0])
    print("  " + line(name + ": mine T 0.60", rows, lambda r, c: mine_T(r, c, "0.60"))[0])

print("\n== 6. The deep slab (Triton): his stand out and spokes, my count; centre from the superficial slab of the same eye")
for name, rows in (("real Triton, deep", group("real_triton", slab="deep")), ("T0 lobules, deep", group("rendered", rule="T0", design=("lobules",), slab="deep")), ("A lobules, deep", group("rendered", rule="T6+T3@20", design=("lobules",), slab="deep")), ("B lobules, deep", group("rendered", rule="T1+T6+T3@20", design=("lobules",), slab="deep")), ("T0 fitted, deep", group("rendered", rule="T0", design=("fitted",), slab="deep")), ("A fitted, deep", group("rendered", rule="T6+T3@20", design=("fitted",), slab="deep")), ("T0 sprouts, deep", group("rendered", rule="T0", design=("sprouts",), slab="deep")), ("A sprouts, deep", group("rendered", rule="T6+T3@20", design=("sprouts",), slab="deep"))):
    if not rows:
        continue
    print("  " + line(name + ": his stand out (4)", rows, lambda r, c: theirs(r, c, "stand_out"))[0])
    print("  " + line(name + ": his spokes", rows, lambda r, c: theirs(r, c, "spokes_all_crossings"))[0])
    print("  " + line(name + ": mine T 0.50", rows, lambda r, c: mine_T(r, c, "0.50"))[0])
    print("  " + line(name + ": mine T 0.60", rows, lambda r, c: mine_T(r, c, "0.60"))[0])
for design in ("lobules", "fitted", "sprouts"):
    for name, f in MEASURES:
        m, se, n = paired("T6+T3@20", "T0", (design,), f, slab="deep")
        if n > 1 and name in ("his stand out, excess 4", "his spokes", "my count, T 0.50", "my count, T 0.60", "my spokes"):
            out[f"paired deep|{design}|{name}"] = [m, se, n]
            print(f"  deep slab, A - T0, {design} ({n} pairs): {name} {m:+.2f} +- {se:.2f}")

print("\n== 7. Brightness (his least-of-thirds reading, V) of the crossings by class of apparent width (his width), Triton: all crossings of 0.6 to 1.2 mm")
W = ((0, 18), (18, 20), (20, 22), (22, 24), (24, 26), (26, 30), (30, 36), (36, 999))
print("   class (um): " + " | ".join(f"{lo}-{hi}" for lo, hi in W))
for name, rows in (("real Triton", group("real_triton")), ("T0 lobules", group("rendered", rule="T0", design=("lobules",))), ("T0 fitted", group("rendered", rule="T0", design=("fitted",))), ("T0 sprouts", group("rendered", rule="T0", design=("sprouts",))), ("real PLEX", group("real_plex", device="plex_3mm")), ("real AngioVue", group("real_angiovue", device="angiovue_3mm")), ("T0 AngioVue, lobules + fitted", group("rendered", rule="T0", design=("lobules", "fitted"), device="angiovue_3mm"))):
    cs = [c for r in rows for c in r["theirs"]["crossings"] if c["radius_mm"] >= 0.6]
    n_pic = len(rows)
    med, share, per, so = [], [], [], []
    for lo, hi in W:
        g = [c for c in cs if lo <= c["width_um"] < hi]
        med.append(np.median([c["brightness"] for c in g]) if g else float("nan"))
        per.append(len(g) / n_pic / 4.0)
        so.append(np.mean([c["stands_out"] for c in g]) if g else float("nan"))
    out[f"brightness_by_width|{name}"] = {"median_brightness": med, "crossings_per_circle": per, "share_standing_out": so}
    print(f"  {name:30s} brightness " + " | ".join(f"{x:.2f}" for x in med))
    print(f"  {'':30s} per circle " + " | ".join(f"{x:.1f}" for x in per))
    print(f"  {'':30s} stand out  " + " | ".join(f"{x:.2f}" for x in so))

print("\n== 8. Vessels that stand out (his, excess 4) by class of apparent width, per circle, Triton: 0.45 | 0.60 | 0.80 | 1.00 | 1.20")
for lo, hi in ((0, 22), (22, 26), (26, 30), (30, 999)):
    for name, rows in (("real Triton", group("real_triton")), ("T0 lobules", group("rendered", rule="T0", design=("lobules",))), ("T0 fitted", group("rendered", rule="T0", design=("fitted",))), ("A lobules + fitted", group("rendered", rule="T6+T3@20", design=("lobules", "fitted")))):
        cells = []
        for c in ALL_CIRCLES:
            cells.append(np.mean([sum(1 for x in r["theirs"]["crossings"] if abs(x["radius_mm"] - float(c)) < 1e-6 and x["stands_out"] and lo <= x["width_um"] < hi) / max(r["mine"]["picture"]["share_of_circle"].get(c, 1.0), 0.5) for r in rows]))
        out[f"standout_by_width|{lo}-{hi}|{name}"] = cells
        print(f"  {lo:3d}-{hi:<4d} {name:22s} " + " | ".join(f"{x:.2f}" for x in cells))

print("\n== 9. My counter: width (um) and straightness of the crossings at or above T = 0.50, by direction in the picture (0 = along the rows, 90 = across them), Triton, 0.6 to 1.2 mm")
for name, rows in (("real Triton", group("real_triton")), ("T0 lobules + fitted", group("rendered", rule="T0", design=("lobules", "fitted"))), ("A lobules + fitted", group("rendered", rule="T6+T3@20", design=("lobules", "fitted"))), ("real PLEX", group("real_plex", device="plex_3mm")), ("real AngioVue", group("real_angiovue", device="angiovue_3mm"))):
    cs = [c for r in rows for c in r["mine"]["crossings"] if c["radius_mm"] >= 0.6 and c["persistence"] >= 0.5 and c["rms_um"] is not None and np.isfinite(c["rms_um"])]
    cells = []
    for lo, hi in ((0, 30), (30, 60), (60, 90.01)):
        g = [c for c in cs if lo <= c["direction_deg"] < hi]
        cells.append(f"{lo:.0f}-{hi:.0f} deg: n {len(g)}, rms {np.median([c['rms_um'] for c in g]):.2f} um, straight {np.mean([c['rms_um'] <= 3.0 for c in g]):.2f}, width {np.nanmedian([c['width_um'] for c in g]):.1f}")
    wide = [c for c in cs if c["width_um"] is not None and np.isfinite(c["width_um"]) and c["width_um"] >= 28]
    cells.append(f"28 um and wider: rms along rows {np.median([c['rms_um'] for c in wide if c['direction_deg'] < 30]) if any(c['direction_deg'] < 30 for c in wide) else float('nan'):.2f}, across rows {np.median([c['rms_um'] for c in wide if c['direction_deg'] >= 60]) if any(c['direction_deg'] >= 60 for c in wide) else float('nan'):.2f}")
    out[f"direction|{name}"] = cells
    print(f"  {name:22s} " + " | ".join(cells))

print("\n== 10. The tiles of the panel, by group: his stand out (4), his spokes, my count at T 0.50 and 0.60 (mean of the circles of which at least half lies in the tile)")
for g in ("real", "T0", "rule A", "rule B"):
    rows = [r for r in records if r["set"] == "tiles" and r["group"] == g]
    cells = []
    for name, f in (("his stand out", lambda r, c: theirs(r, c, "stand_out")), ("his spokes", lambda r, c: theirs(r, c, "spokes_all_crossings")), ("mine 0.50", lambda r, c: mine_T(r, c, "0.50")), ("mine 0.60", lambda r, c: mine_T(r, c, "0.60")), ("my spokes", lambda r, c: r["mine"]["spokes_all"][c])):
        v = [np.nanmean([f(r, c) for c in CIRCLES]) for r in rows]
        cells.append(f"{name} {np.nanmean(v):.1f} +- {np.nanstd(v, ddof=1) / np.sqrt(len(v)):.1f}")
    out[f"tiles|{g}"] = cells
    print(f"  {g:7s} (n {len(rows)}): " + "; ".join(cells))
(HERE / "work" / "count_tables.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
