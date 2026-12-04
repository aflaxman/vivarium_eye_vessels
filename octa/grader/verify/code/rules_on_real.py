"""Task 2: the rules as written, applied by my own code to real training pictures. Numbers only are written.

    python -I -B rules_on_real.py giarratano | rose | octa [EVERY]
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi

sys.path.insert(0, str(Path(__file__).resolve().parent))
import myrules as mr  # noqa: E402
import vlib as v  # noqa: E402


def terms(mask, label, valid=None):
    if valid is not None:
        mask, label = mask & valid, label & valid
    n = float(valid.sum()) if valid is not None else float(mask.size)
    both = float((mask & label).sum())
    return dict(found=both / max(label.sum(), 1), right=both / max(mask.sum(), 1), dice=v.dice(mask, label), fraction=float(mask.sum()) / n,
                graders_fraction=float(label.sum()) / n)


def mean_of(rows):
    return {k: float(np.mean([r[k] for r in rows])) for k in rows[0] if isinstance(rows[0][k], (int, float))}


def giarratano():
    out = {}
    for part in ("train", "val"):
        ss = v.giarratano(part)
        rows = [dict(sid=s["sid"], **terms(mr.rule_all(255.0 * s["image"]), s["target"])) for s in ss]
        out[part] = dict(mean=mean_of(rows), first_five=rows[:5])
        if part == "train":
            out["dice_by_cut_training"] = {str(t): float(np.mean([v.dice(255.0 * s["image"] >= t, s["target"]) for s in ss])) for t in range(52, 78, 2)}
            # a cut that does not read the absolute grey: the same quantile of the picture for every region
            fr = float(np.mean([(255.0 * s["image"] >= 64).mean() for s in ss]))
            out["cut_at_one_quantile_training"] = dict(marked_fraction=fr, dice=float(np.mean(
                [v.dice(s["image"] >= np.quantile(s["image"], 1.0 - fr), s["target"]) for s in ss])))
            zs = {}
            for zc in (-0.3, -0.2, -0.1, 0.0, 0.1, 0.2, 0.3):
                zs[str(zc)] = float(np.mean([v.dice((s["image"] - s["image"].mean()) / s["image"].std() >= zc, s["target"]) for s in ss]))
            out["cut_at_one_z_training"] = zs
            out["grey_of_the_regions_training"] = dict(mean=[round(float(255 * s["image"].mean()), 1) for s in ss], sd=[round(float(255 * s["image"].std()), 1) for s in ss])
        print(part, out[part]["mean"], flush=True)
    print({k: round(x, 4) for k, x in out["dice_by_cut_training"].items()})
    print("one quantile:", out["cut_at_one_quantile_training"], "one z:", {k: round(x, 4) for k, x in out["cut_at_one_z_training"].items()})
    return out


def lines_terms(lines, hand, valid):
    lines, hand = lines & valid, hand & valid
    d_hand = ndi.distance_transform_edt(~hand) if hand.any() else np.full(hand.shape, 1e9)
    d_rule = ndi.distance_transform_edt(~lines) if lines.any() else np.full(hand.shape, 1e9)
    found = float((d_rule[hand] <= 2).mean()) if hand.any() else 1.0
    right = float((d_hand[lines] <= 2).mean()) if lines.any() else 1.0
    c = v.cl_scores(lines, hand)  # lines are one pixel wide already; their skeleton is themselves but for blocks
    return dict(found=found, right=right, cl_f1_at_3=c["cl_f1"], line_fraction=float(lines.sum()) / valid.sum(), graders_line_fraction=float(hand.sum()) / valid.sum())


def rose():
    out = {}
    for part in ("train",):
        ss = v.rose1("SVC", part)
        thick_rows, union_rows, thin_rows, secs = [], [], [], []
        for s in ss:
            t0 = time.time()
            img = 255.0 * s["image"].astype(float)
            f = mr.front(img, s["valid"])
            thick, lines = mr.rule_svc(img, f, valid=s["valid"])
            thick_rows.append(dict(sid=s["sid"], **terms(thick, s["thick"], s["valid"])))
            union_rows.append(dict(sid=s["sid"], **terms(thick | lines, s["target"], s["valid"])))
            thin_rows.append(dict(sid=s["sid"], **lines_terms(lines, s["centre"], s["valid"])))
            secs.append(time.time() - t0)
            print(s["sid"], {k: round(x, 3) for k, x in thick_rows[-1].items() if k != "sid"}, "union dice", round(union_rows[-1]["dice"], 3),
                  "thin", {k: round(x, 3) for k, x in thin_rows[-1].items() if k != "sid"}, f"{secs[-1]:.1f} s", flush=True)
        out[part] = dict(thick=dict(mean=mean_of(thick_rows), mean_of_first_five=mean_of(thick_rows[:5]), rows=thick_rows),
                         thick_or_thin=dict(mean=mean_of(union_rows), mean_of_first_five=mean_of(union_rows[:5]), rows=union_rows),
                         thin=dict(mean=mean_of(thin_rows), mean_of_first_five=mean_of(thin_rows[:5]), rows=thin_rows), seconds=float(np.sum(secs)))
        print(part, "thick", out[part]["thick"]["mean"], "\n union", out[part]["thick_or_thin"]["mean"], "\n thin", out[part]["thin"]["mean"], flush=True)
    return out


def octa(every: int):
    ss = v.octa500("train", every)
    rows, rows_plain, stats, gstats = [], [], [], []
    for s in ss:
        t0 = time.time()
        img = 255.0 * s["image"].astype(float)
        m = mr.rule_large(img)
        rows.append(dict(sid=s["sid"], **terms(m, s["target"])))
        rows_plain.append(dict(sid=s["sid"], **terms(mr.rule_large(img, pad=0), s["target"])))
        stats.append(v.skeleton_stats(m)), gstats.append(v.skeleton_stats(s["target"]))
        print(s["sid"], {k: round(x, 3) for k, x in rows[-1].items() if k != "sid"}, "without the border: dice", round(rows_plain[-1]["dice"], 3),
              "skeleton", round(stats[-1]["skeleton_mm_per_mm2"], 2), "/", round(gstats[-1]["skeleton_mm_per_mm2"], 2), "stroke",
              round(stats[-1]["stroke_px"], 2), "/", round(gstats[-1]["stroke_px"], 2), f"{time.time() - t0:.1f} s", flush=True)
    out = dict(eyes=[s["sid"] for s in ss], with_the_border=mean_of(rows), without_the_border=mean_of(rows_plain), rule_marks=mean_of(stats), graders=mean_of(gstats), rows=rows)
    print("mean", out["with_the_border"], "\n without border", out["without_the_border"], "\n rule", out["rule_marks"], "graders", out["graders"], flush=True)
    return out


if __name__ == "__main__":
    what = sys.argv[1]
    doc = giarratano() if what == "giarratano" else rose() if what == "rose" else octa(int(sys.argv[2]) if len(sys.argv) > 2 else 28)
    (v.OUT / f"rules_on_real_{what}.json").write_text(json.dumps(doc, indent=1))
