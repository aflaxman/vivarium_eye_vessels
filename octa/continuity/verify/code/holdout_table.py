"""Table of out/holdout.jsonl: the renderer as it is and patched on eye 6006, beside the real sets, quantity by
quantity. No sum over rows. For each quantity the distance to the real median in SDs between real eyes, before
and after the patch.
    python holdout_table.py -> out/holdout_table.md, out/holdout_table.json
"""
import json
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent.parent
OCTA = HERE.parents[1]
REALOUT = OCTA / "continuity" / "real" / "out"
JUDGE = OCTA / "design" / "judging_instrument" / "work" / "measured"
REAL = {"triton_3mm": ("OCTAGON", "measured__real__triton_3mm.jsonl", "real__triton_3mm.jsonl"), "angiovue_3mm": ("ROSE-1 training folders", "measured__real__rose1.jsonl", "real__angiovue_3mm.jsonl"), "plex_3mm": ("AROMA, graded Good", "measured__real__plex_3mm.jsonl", "real__plex_3mm.jsonl")}

def at(row, key):
    if key == "closed15":
        c = row.get("cut_for_15mm")
        return None if c is None or not np.isfinite(c) else float(np.interp(c, row["cuts"], row["cc_closed"]))
    if key == "largest15":
        c = row.get("cut_for_15mm")
        return None if c is None or not np.isfinite(c) else float(np.interp(c, row["cuts"], row["by_cut_largest_piece_share"]))
    if key == "ends04":
        return row["by_cut_ends_per_mm"][row["cuts"].index(0.4)]
    if key == "len04":
        return row["by_cut_length_mm_per_mm2"][row["cuts"].index(0.4)]
    return row.get(key)

QUANT = [("cut that leaves 15 mm/mm2 (W)", "cut_for_15mm", 3), ("length of line at 0.4 W (mm/mm2)", "len04", 1), ("rater's closed share", "cc_rater_rule", 3), ("closed share at the cut for 15 mm/mm2", "closed15", 3), ("largest piece at 15 mm/mm2", "largest15", 3),
         ("free ends per mm at 0.4 W", "ends04", 1), ("tracer: free ends per mm", "tr_ends_per_mm", 2), ("tracer: share of length in links", "tr_share_in_links", 3), ("beading", "bead_cv", 3), ("beading: lag-one correlation", "bead_r1", 3),
         ("floor level (W)", "floor_level", 3), ("grain of the floor (W)", "floor_grain", 3), ("alignment between strands (0.3 W)", "alignment_between_300@0.3", 3)]
JQ = [("judge: capillary ridges over V", "ridge_brightness_rel", 3), ("judge: dimmest tenth of ridges over V", "ridge_brightness_p10_rel", 3), ("judge: beading of ridges", "ridge_beading_cv", 3), ("judge: grain of wide vessels", "wide_grain_cv", 3),
      ("judge: median grey over V", "grey_p50_rel", 3), ("judge: skeleton (mm/mm2)", "skeleton_mm_per_mm2", 1), ("judge: width of ridges (um)", "ridge_fwhm_um", 1), ("judge: width of wide vessels (um)", "wide_fwhm_um", 1)]
rows = [json.loads(l) for l in (HERE / "out" / "holdout.jsonl").read_text().splitlines()]
out, lines = {}, []
tally = {}
for device, (label, cfile, jfile) in REAL.items():
    creal = [json.loads(l) for l in (REALOUT / cfile).read_text().splitlines()]
    jreal = [json.loads(l) for l in (JUDGE / jfile).read_text().splitlines()]
    if device == "angiovue_3mm":
        jreal = [r for r in jreal if r["key"].startswith("train_")]
    if device == "plex_3mm":
        jreal = [r for r in jreal if r.get("quality") in (None, "Good")]
    for slab in ("superficial", "deep"):
        cr = [r for r in creal if r["slab"] == slab and r.get("tile") is None]
        jr = [r for r in jreal if r["slab"] == slab and "/" not in str(r["key"])]
        mine = [r for r in rows if r["device"] == device and r["slab"] == slab]
        if not mine:
            continue
        lines.append(f"\n### {device}, {slab} (real: {label}, n {len(cr)}; eye 6006, lobules and sprouts)\n")
        lines.append("| quantity | real median (SD) | as it is: lobules, sprouts | patched: lobules, sprouts | probe (patched, lobules) | distance to real in SDs: as it is -> patched (mean of the two networks) | |")
        lines.append("|---|---|---|---|---|---|---|")
        for name, key, digits in QUANT + [(n, "judge_" + k, d) for n, k, d in JQ]:
            if key.startswith("judge_"):
                vals = np.array([r[key[6:]] for r in jr if r.get(key[6:]) is not None], float)
            else:
                vals = np.array([v for v in (at(r, key) for r in cr) if v is not None and np.isfinite(v)], float)
            if len(vals) < 5:
                continue
            med, sd = float(np.median(vals)), float(vals.std(ddof=1))
            def get(renderer, design, form="all"):
                for r in mine:
                    if r["renderer"] == renderer and r["design"] == design and r["form"] == form:
                        v = r.get(key) if key.startswith("judge_") else at(r, key)
                        return None if v is None or not np.isfinite(v) else float(v)
                return None
            a = [get("asis", d) for d in ("lobules", "sprouts")]
            p = [get("patched", d) for d in ("lobules", "sprouts")]
            probe = get("patched", "lobules", "probe")
            f = lambda x: "-" if x is None else f"{x:.{digits}f}"
            da = np.mean([abs(x - med) / sd for x in a if x is not None]) if any(x is not None for x in a) and sd > 0 else None
            dp = np.mean([abs(x - med) / sd for x in p if x is not None]) if any(x is not None for x in p) and sd > 0 else None
            verdict = "-"
            if da is not None and dp is not None:
                verdict = "better" if dp < da - 0.25 else ("worse" if dp > da + 0.25 else "same")
                tally.setdefault((device, slab), {}).setdefault(verdict, []).append(name)
            lines.append(f"| {name} | {med:.{digits}f} ({sd:.{digits}f}) | {f(a[0])}, {f(a[1])} | {f(p[0])}, {f(p[1])} | {f(probe)} | {'-' if da is None else f'{da:.1f}'} -> {'-' if dp is None else f'{dp:.1f}'} | {verdict} |")
            out[f"{device}/{slab}/{name}"] = {"real_median": med, "real_sd": sd, "asis": a, "patched": p, "probe_lobules": probe, "sd_distance_asis": da, "sd_distance_patched": dp, "verdict": verdict}
cost = {}
for r in rows:
    if r["slab"] == "superficial" and r["form"] == "all":
        cost.setdefault((r["device"], r["renderer"]), []).append((r["scene_seconds"], r["render_seconds"], r["label_seconds"], r["plateau_gain"], r.get("label_visible_share_of_centre_lines"), r.get("label_visible_under_0.25W"), r.get("label_visible_capillary_under_0.25W"), r.get("label_visible_under_0.4W"), r.get("label_visible_capillary_under_0.4W")))
lines.append("\n### Cost and labels (superficial; lobules, sprouts)\n")
lines.append("| device | renderer | scene s | render s | labels s | plateau gain | visible share of centre lines | visible pixels under 0.25 W in the picture: all; capillaries | under 0.4 W: all; capillaries |")
lines.append("|---|---|---|---|---|---|---|---|---|")
for (device, renderer), v in cost.items():
    g = lambda i, d=2: ", ".join("-" if x[i] is None else f"{x[i]:.{d}f}" for x in v)
    lines.append(f"| {device} | {renderer} | {g(0,0)} | {g(1)} | {g(2)} | {g(3,3)} | {g(4,3)} | {g(5,3)}; {g(6,3)} | {g(7,3)}; {g(8,3)} |")
deep_lab = {}
for r in rows:
    if r["slab"] == "deep" and r["form"] == "all":
        deep_lab.setdefault((r["device"], r["renderer"]), []).append((r.get("label_visible_share_of_centre_lines"), r.get("label_visible_capillary_under_0.25W"), r.get("label_visible_capillary_under_0.4W")))
lines.append("\n| device | renderer | deep: visible share of centre lines | visible capillary pixels under 0.25 W | under 0.4 W |\n|---|---|---|---|---|")
for (device, renderer), v in deep_lab.items():
    g = lambda i: ", ".join("-" if x[i] is None else f"{x[i]:.3f}" for x in v)
    lines.append(f"| {device} | {renderer} | {g(0)} | {g(1)} | {g(2)} |")
lines.append("\n### Which quantities the patch moved towards the real value, which away (a change of more than a quarter of an SD between real eyes)\n")
for (device, slab), t in tally.items():
    lines.append(f"- {device}, {slab}: better {len(t.get('better', []))} ({'; '.join(t.get('better', []))}); same {len(t.get('same', []))}; worse {len(t.get('worse', []))} ({'; '.join(t.get('worse', []))})")
(HERE / "out" / "holdout_table.md").write_text("\n".join(lines) + "\n")
(HERE / "out" / "holdout_table.json").write_text(json.dumps({"rows": out, "tally": {f"{k[0]}/{k[1]}": v for k, v in tally.items()}}, indent=1))
print("\n".join(lines))
