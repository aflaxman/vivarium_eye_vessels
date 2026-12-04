"""More tables for part 5 from verify/work/measured.jsonl and from the colleague's records of the rendered
eyes (work/renders/*.jsonl, in which he put every crossing on the drawn piece under it).

    run.sh verify/code/extra_tables.py  -> printed; verify/work/extra_tables.json
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent.parent
TWIGS = HERE.parent
records = [json.loads(line) for line in (HERE / "work" / "measured.jsonl").read_text().splitlines()]
records = [r for r in records if "error" not in r]
out: dict = {}
CIRCLES = (0.6, 0.8, 1.0, 1.2)


def pick(set_name, device="triton_3mm", slab="superficial", rule=None, design=None):
    rows, seen = [], set()
    for r in records:
        if r["slab"] != slab or r["device"] != device:
            continue
        if set_name == "rendered":
            if r["set"] not in ("colleague", "mine") or r.get("rule") != rule or (design and r.get("design") not in design):
                continue
            k = (r["design"], r["eye"], r["rule"])
            if k in seen:
                continue
            seen.add(k)
        elif r["set"] != set_name:
            continue
        rows.append(r)
    return rows


def med(v):
    v = np.array([x for x in v if x is not None and np.isfinite(x)], float)
    return float(np.median(v)) if len(v) else float("nan")


SETS = (("real Triton", pick("real_triton")), ("T0 lobules", pick("rendered", rule="T0", design=("lobules",))), ("T0 fitted", pick("rendered", rule="T0", design=("fitted",))), ("A lobules", pick("rendered", rule="T6+T3@20", design=("lobules",))), ("real PLEX", pick("real_plex", device="plex_3mm")), ("real AngioVue", pick("real_angiovue", device="angiovue_3mm")), ("T0 AngioVue lob+fit", pick("rendered", rule="T0", design=("lobules", "fitted"), device="angiovue_3mm")))

print("== A. Vessels that STAND OUT (his counter, excess 4), 0.6 to 1.2 mm: brightness (V) by class of apparent width; and their number per circle")
W = ((0, 20), (20, 22), (22, 24), (24, 26), (26, 28), (28, 30), (30, 36), (36, 999))
print("   class (um): " + " | ".join(f"{lo}-{hi}" for lo, hi in W))
for name, rows in SETS:
    cs = [c for r in rows for c in r["theirs"]["crossings"] if c["radius_mm"] >= 0.6 and c["stands_out"]]
    b = [med([c["brightness"] for c in cs if lo <= c["width_um"] < hi]) for lo, hi in W]
    n = [sum(lo <= c["width_um"] < hi for c in cs) / len(rows) / 4.0 for lo, hi in W]
    out[f"A|{name}"] = {"brightness": b, "per_circle": n, "median_width": med([c["width_um"] for c in cs]), "median_brightness": med([c["brightness"] for c in cs])}
    print(f"  {name:20s} brightness " + " | ".join(f"{x:.2f}" for x in b) + f"   (all: width {med([c['width_um'] for c in cs]):.1f} um, brightness {med([c['brightness'] for c in cs]):.2f})")
    print(f"  {'':20s} per circle " + " | ".join(f"{x:.2f}" for x in n))

print("\n== B. Lines that look wide but do NOT stand out: what are they? (his counter; crossings of 0.6 to 1.2 mm; per circle; course over 200 um)")
print("   group: number per circle | brightness | width | followed for the whole 200 um | length over chord | rms from a line (um) | straight (<= 1.03) | within 20 deg of the radius")
for name, rows in SETS:
    cs = [c for r in rows for c in r["theirs"]["crossings"] if c["radius_mm"] >= 0.6]
    groups = (("stand out, 22 um and wider", [c for c in cs if c["stands_out"] and c["width_um"] >= 22]), ("stand out, under 22 um", [c for c in cs if c["stands_out"] and c["width_um"] < 22]), ("do not stand out, 24 um and wider", [c for c in cs if not c["stands_out"] and c["width_um"] >= 24]), ("do not stand out, 22 to 24 um", [c for c in cs if not c["stands_out"] and 22 <= c["width_um"] < 24]), ("do not stand out, 20 to 22 um", [c for c in cs if not c["stands_out"] and 20 <= c["width_um"] < 22]), ("do not stand out, under 20 um (the bed)", [c for c in cs if not c["stands_out"] and c["width_um"] < 20]))
    print(f"  {name}")
    for label, g in groups:
        loc = np.array([c["length_over_chord"] if c["length_over_chord"] is not None else np.nan for c in g], float)
        ok = np.isfinite(loc)
        ang = np.array([c["angle_deg"] if c["angle_deg"] is not None else np.nan for c in g], float)
        entry = {"per_circle": len(g) / len(rows) / 4.0, "brightness": med([c["brightness"] for c in g]), "width": med([c["width_um"] for c in g]), "followed": float(ok.mean()) if len(g) else float("nan"), "loc": med(loc), "rms": med([c["rms_um"] for c in g]), "straight": float(np.mean(loc[ok] <= 1.03)) if ok.any() else float("nan"), "radial": float(np.nanmean(ang <= 20)) if len(g) else float("nan")}
        out[f"B|{name}|{label}"] = entry
        print(f"     {label:40s} {entry['per_circle']:5.1f} | {entry['brightness']:.2f} | {entry['width']:.1f} | {entry['followed']:.2f} | {entry['loc']:.3f} | {entry['rms']:.1f} | {entry['straight']:.2f} | {entry['radial']:.2f}")

print("\n== C. My counter with the plateau of the judge (the colleague's V) in place of my 99th percentile: vessels at or above T per circle, mean of 0.6 to 1.2 mm")
TS = (0.40, 0.45, 0.50, 0.55, 0.60, 0.65)
means = {}
for name, rows in (("real Triton", pick("real_triton")), ("T0 lobules", pick("rendered", rule="T0", design=("lobules",))), ("T0 fitted", pick("rendered", rule="T0", design=("fitted",))), ("A lob+fit", pick("rendered", rule="T6+T3@20", design=("lobules", "fitted"))), ("B lob+fit", pick("rendered", rule="T1+T6+T3@20", design=("lobules", "fitted")))):
    vals = []
    for t in TS:
        per = []
        for r in rows:
            scale = r["mine"]["picture"]["V"] / r["theirs"]["picture"]["V"]
            per.append(np.mean([sum(1 for c in r["mine"]["crossings"] if abs(c["radius_mm"] - rad) < 1e-6 and c["persistence"] * scale >= t) / max(r["mine"]["picture"]["share_of_circle"][f"{rad:.2f}"], 0.5) for rad in CIRCLES]))
        vals.append(float(np.mean(per)))
    means[name] = vals
    print(f"  {name:14s} " + " | ".join(f"T {t:.2f}: {v:5.1f}" for t, v in zip(TS, vals)))
print("  ratio T0 lobules over real: " + ", ".join(f"{a / b:.2f}" for a, b in zip(means["T0 lobules"], means["real Triton"])) + " | fitted: " + ", ".join(f"{a / b:.2f}" for a, b in zip(means["T0 fitted"], means["real Triton"])))
out["C"] = means

print("\n== D. The deep slab with the plateau of the SUPERFICIAL picture of the same eye (my counter; rendered, Triton): at or above T per circle")
by_key = {(r["set"], r.get("design"), r.get("eye"), r.get("rule"), r["slab"]): r for r in records if r["set"] in ("colleague", "mine") and r["device"] == "triton_3mm"}
for design in ("lobules", "fitted", "sprouts"):
    for rule in ("T0", "T6+T3@20"):
        per = {t: [] for t in (0.45, 0.50, 0.60, 0.70)}
        wide = []
        for (s, d, eye, ru, slab), r in by_key.items():
            if d != design or ru != rule or slab != "deep":
                continue
            sup = by_key.get((s, d, eye, ru, "superficial"))
            if sup is None:
                continue
            scale = r["mine"]["picture"]["V"] / sup["theirs"]["picture"]["V"]
            for t in per:
                per[t].append(np.mean([sum(1 for c in r["mine"]["crossings"] if abs(c["radius_mm"] - rad) < 1e-6 and c["persistence"] * scale >= t) for rad in CIRCLES]))
            wide.append(np.mean([sum(1 for c in r["mine"]["crossings"] if abs(c["radius_mm"] - rad) < 1e-6 and c["persistence"] * scale >= 0.5 and c["width_um"] is not None and np.isfinite(c["width_um"]) and c["width_um"] >= 26) for rad in CIRCLES]))
        if per[0.45]:
            out[f"D|{design}|{rule}"] = {str(t): float(np.mean(v)) for t, v in per.items()}
            print(f"  {design:8s} {rule:9s} n {len(per[0.45])}: " + " | ".join(f"T {t:.2f}: {np.mean(v):5.1f}" for t, v in per.items()) + f" | at T 0.50 and 26 um or wider (my width): {np.mean(wide):.2f}")

print("\n== E. The rendered eyes, crossings on drawn vessels by the lumen under them (the colleague's records, T0, Triton; his measure): brightness, width, share that stands out")
L = ((0, 12), (12, 15), (15, 18), (18, 20), (20, 23), (23, 26), (26, 30), (30, 40), (40, 999))
for design in ("lobules", "fitted"):
    path = TWIGS / "work" / "renders" / f"{design}__triton_3mm.jsonl"
    rows = [json.loads(line) for line in path.read_text().splitlines()]
    rows = [r for r in rows if r["rule"] == "T0"]
    cs = [c for r in rows for c in r["crossings"] if c["radius_mm"] >= 0.6 and c.get("on") in ("kept", "pathway")]
    bed = [c for r in rows for c in r["crossings"] if c["radius_mm"] >= 0.6 and c.get("on") == "bed"]
    print(f"  {design} ({len(rows)} pictures): lumen class | crossings per circle | brightness | width | width - median lumen | stands out | straight | rms um")
    for lo, hi in L:
        g = [c for c in cs if lo <= c["lumen_um"] < hi]
        if not g:
            continue
        loc = np.array([c["length_over_chord"] if c.get("length_over_chord") is not None else np.nan for c in g], float)
        ok = np.isfinite(loc)
        entry = {"per_circle": len(g) / len(rows) / 4.0, "brightness": med([c["brightness"] for c in g]), "width": med([c["width_um"] for c in g]), "lumen": med([c["lumen_um"] for c in g]), "stands_out": float(np.mean([c["stands_out"] for c in g])), "straight": float(np.mean(loc[ok] <= 1.03)) if ok.any() else float("nan"), "rms": med([c.get("rms_um") for c in g])}
        out[f"E|{design}|{lo}-{hi}"] = entry
        print(f"     {lo:3d}-{hi:<4d} {entry['per_circle']:5.2f} | {entry['brightness']:.2f} | {entry['width']:.1f} | {entry['width'] - entry['lumen']:+.1f} | {entry['stands_out']:.2f} | {entry['straight']:.2f} | {entry['rms']:.1f}")
    print(f"     bed       {len(bed) / len(rows) / 4.0:5.2f} | {med([c['brightness'] for c in bed]):.2f} | {med([c['width_um'] for c in bed]):.1f} |      | {np.mean([c['stands_out'] for c in bed]):.2f}")

print("\n== F. Wide vessels near the zone: vessels that stand out (his) with an apparent width of 26 um or more on 0.45 and 0.60 mm, per picture; share of pictures with at least one")
for name, rows in SETS[:4]:
    for rad in (0.45, 0.6):
        n = [sum(1 for c in r["theirs"]["crossings"] if abs(c["radius_mm"] - rad) < 1e-6 and c["stands_out"] and c["width_um"] >= 26) for r in rows]
        n30 = [sum(1 for c in r["theirs"]["crossings"] if abs(c["radius_mm"] - rad) < 1e-6 and c["stands_out"] and c["width_um"] >= 30) for r in rows]
        out[f"F|{name}|{rad}"] = {"mean_26": float(np.mean(n)), "share_any_26": float(np.mean(np.array(n) > 0)), "mean_30": float(np.mean(n30)), "share_any_30": float(np.mean(np.array(n30) > 0))}
        print(f"  {name:14s} {rad:.2f} mm: 26 um and wider {np.mean(n):.2f} per picture (in {np.mean(np.array(n) > 0):.2f} of the pictures); 30 um and wider {np.mean(n30):.2f} (in {np.mean(np.array(n30) > 0):.2f})")
(HERE / "work" / "extra_tables.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
