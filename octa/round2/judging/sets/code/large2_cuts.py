"""What the cut of the second rule buys and costs. Not part of the rule and no set is made here: for the
reader who wants the graders' amount of label instead of the graders' cut.

    /opt/vev/bin/python -I -B large2_cuts.py      -> work/large2/cuts.json

For a row of lumen cuts, on the eyes and stored pictures of the sets of the second rule (large2_rule.LARGE2_SETS):
  a  the label read back from the pictures as large2_rule.calibrate reads it: the length of the centre lines
     that the stored pictures show and that a label from that cut marks, per picture, and the grey of the
     ridge (in SDs of the picture above its mean) at which half of the pieces are marked. Beside them the
     graders' marked length per picture and their half point (OCTA-500 training part; rule.json).
  b  the label itself, made by large2_rule.label_of with that cut and nothing else changed (strokes by the
     look): its pixel fraction and the true length of vessel in it.
From both, by interpolation: the cut at which the label marks the graders' length of centre lines, and the
cut at which it covers the graders' share of the picture.
The numbers at the rule's own cut and at the pilot's 19.8 um must be those of calibrate and of the sets; the
run stops if they are not.
"""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402

import common as c  # noqa: E402
import large2_measure as l2m  # noqa: E402
import large2_rule as l2  # noqa: E402

CUTS_UM = (17.0, 18.0, 19.0, 19.8, 20.5, 21.0, 22.0, 23.0)


def shown_pieces() -> tuple[dict, int]:
    """The pieces of every centre line that the stored pictures show, as calibrate takes them."""
    rows, pictures = [], 0
    for design, form in l2.LARGE2_SETS:
        with np.load(l2.OUT / f"sim_{design}_{form}.npz") as d:
            index = {int(s): i for i, s in enumerate(d["eye_eye"].astype(int))}
            k = np.array([index[int(s)] for s in d["picture_eye"]])
            grey = d["picture_grey"]
            fin = np.isfinite(grey)
            rows.append(dict(z=((grey - d["eye_mean"][k]) / d["eye_sd"][k])[fin], lumen=d["picture_lumen_near_um"][fin], length=d["picture_pixels"][fin].astype(float)))
            pictures += len(index)
    return {key: np.concatenate([r[key] for r in rows]) for key in rows[0]}, pictures


def read_back(pic: dict, pictures: int, cut: float) -> dict:
    marked = pic["lumen"] >= cut
    half, band = l2.logistic_half(pic["z"], marked.astype(float), pic["length"])
    return dict(marked_px_per_picture=float((pic["length"] * marked).sum() / pictures), half_marked_at=half, quarter_to_three_quarters=band,
                marked_share_of_length=float(np.average(marked, weights=pic["length"])))


def labels(rule: dict, cut: float) -> dict:
    changed = copy.deepcopy(rule)
    changed["rendered"]["D_STAR_UM"] = cut
    per_set = {}
    for design, form in l2.LARGE2_SETS:
        fraction, length, stroke = [], [], []
        for seed in c.SEEDS:
            geometry = l2m.read_geometry(design, seed)
            with np.load(c.KEPT / design / f"e{seed}__{form}.npz") as kept:
                weight = kept["weight"].astype(float)
            label, info = l2.label_of(geometry, weight, changed)
            fraction.append(float(label.mean()))
            length.append(info["mm_per_mm2"])
            stroke.append(info["stroke_px_mean"])
        per_set[f"{design}_{form}"] = dict(fraction=float(np.mean(fraction)), mm_per_mm2=float(np.mean(length)), stroke_px_mean=float(np.mean(stroke)))
    return per_set


def main() -> None:
    rule = l2.read_rule()
    r = rule["rendered"]
    real = rule["real"]
    real_px = float(real["marked_candidate_px_per_eye"])
    pic, pictures = shown_pieces()
    own = read_back(pic, pictures, r["d_star_unrounded"])
    pilot = read_back(pic, pictures, 19.8)
    for mine, theirs, name in ((own, r["read_back"]["second_rule"], "the rule's cut"), (pilot, r["read_back"]["pilot_rule"], "the pilot's cut")):
        for key in ("marked_px_per_picture", "half_marked_at"):
            if abs(mine[key] - theirs[key]) > 1e-6 * max(1.0, abs(theirs[key])):
                raise SystemExit(f"large2_cuts: {key} at {name} is {mine[key]}, calibrate has {theirs[key]}")
    cuts = sorted(set(CUTS_UM) | {float(r["D_STAR_UM"])})
    rows = []
    for cut in cuts:
        row = dict(cut_um=cut, read_back=read_back(pic, pictures, cut), label=labels(rule, cut))
        row["label_fraction_mean"] = float(np.mean([v["fraction"] for v in row["label"].values()]))
        rows.append(row)
        c.say(f"cut {cut:5.2f} um: marks {row['read_back']['marked_px_per_picture']:6.0f} px of centre line per picture ({row['read_back']['marked_px_per_picture'] / real_px:.2f} x the graders'), half point "
              f"{row['read_back']['half_marked_at']:.2f} SD; label fraction " + ", ".join(f"{k} {v['fraction']:.4f}" for k, v in row["label"].items()))
    # the stored sets must come out again at the rule's cut
    for design, form in l2.LARGE2_SETS:
        stored = json.loads((l2.OUT / f"labels_{design}_{form}.json").read_text())
        stored_fraction = float(np.mean([e["fraction"] for e in stored["eyes"].values()]))
        again = next(row for row in rows if row["cut_um"] == float(r["D_STAR_UM"]))["label"][f"{design}_{form}"]["fraction"]
        if abs(stored_fraction - again) > 1e-9:
            raise SystemExit(f"large2_cuts: the label of {design} {form} at the rule's cut has fraction {again}, the set has {stored_fraction}")
    x = np.array([row["cut_um"] for row in rows])
    px = np.array([row["read_back"]["marked_px_per_picture"] for row in rows])
    fraction = np.array([row["label_fraction_mean"] for row in rows])
    real_fraction = float(json.loads((c.WORK / "real_labels.json").read_text())["octa500_large"]["fraction"]["mean"])  # the graders' labels of the training part (measure_labels.py)
    for value, series, name in ((real_px, px, "length"), (real_fraction, fraction, "fraction")):
        if not series.min() <= value <= series.max():
            raise SystemExit(f"large2_cuts: the graders' {name} ({value}) is not reached between {x.min()} and {x.max()} um")
    out = dict(
        note="not part of the second rule; no set is made from these cuts",
        pictures=pictures, graders_marked_px_per_picture=real_px, graders_half_marked_at=rule["Z_STAR"], graders_label_fraction=real_fraction,
        rows=rows,
        cut_that_marks_the_graders_length_um=float(np.interp(real_px, px[::-1], x[::-1])),
        cut_that_covers_the_graders_fraction_um=float(np.interp(real_fraction, fraction[::-1], x[::-1])),
    )
    out["half_point_at_the_cut_of_the_graders_length"] = read_back(pic, pictures, out["cut_that_marks_the_graders_length_um"])["half_marked_at"]
    out["half_point_at_the_cut_of_the_graders_fraction"] = read_back(pic, pictures, out["cut_that_covers_the_graders_fraction_um"])["half_marked_at"]
    c.write_json(l2.OUT / "cuts.json", out)
    c.say(f"the graders' length of centre lines ({real_px:.0f} px per picture) is marked from {out['cut_that_marks_the_graders_length_um']:.1f} um (half point {out['half_point_at_the_cut_of_the_graders_length']:.2f} SD); "
          f"the graders' fraction ({real_fraction:.4f}) is covered from {out['cut_that_covers_the_graders_fraction_um']:.1f} um (half point {out['half_point_at_the_cut_of_the_graders_fraction']:.2f} SD)")


if __name__ == "__main__":
    main()
