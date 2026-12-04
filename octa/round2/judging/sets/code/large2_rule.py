"""The second rule of the large-vessel label ("large2"): a vessel is in the label where a grader of
OCTA-500 would mark it in this picture, drawn as the graders draw.

    /opt/vev/bin/python -I -B large2_rule.py numbers             the two numbers, from work/large2/real_pieces.npz -> work/large2/rule.json
    /opt/vev/bin/python -I -B large2_rule.py try-real            the rule on the pictures of the training part alone, beside the graders -> try_real.json, try_real_examples.npz
    /opt/vev/bin/python -I -B large2_rule.py calibrate           what the rendered pictures show of a lumen, from work/large2/sim_*.npz -> rule.json
    /opt/vev/bin/python -I -B large2_rule.py sets                the sets r2_<design>_<form>_inner_large2 of LARGE2_SETS
    /opt/vev/bin/python -I -B large2_rule.py try-sim             the rule on the stored pictures beside the label made from the network -> try_sim.json

The rule has a form for a picture and a form for a network.

On a picture (real or rendered; picture_rule): the centre lines that the picture shows (thin ridges and the
skeletons of wide vessels, found with the measuring judge's measures.py; apparent.candidates) are cut into
pieces of about 80 um; a piece is marked if the grey on its ridge stands at least Z_STAR standard
deviations of the picture above the mean of the picture; it is drawn as a stroke as wide as the vessel looks
there (width at half height) less STROKE_MARGIN_PX. These are the two numbers. Both are set on the
training part of OCTA-500 3 mm (eyes 10301 to 10440) and on nothing else: Z_STAR is where the graders marked
half of the pieces of that grey (logistic fit over all pieces of centre lines of the 140 pictures), the
margin is the median, over the pieces of the graders' own skeletons, of the apparent width of the vessel
under the stroke minus the width of the stroke.

On a network (label_of): the label of a set must not depend on the noise of one acquisition, and a grader
marks a vessel along its course, not piece by piece. So the label holds the arteries and veins from one
lumen, D_STAR, and D_STAR is the lumen at which that label, read back from the rendered pictures exactly as
the graders' label was read from the real ones (pieces of every centre line that a picture shows; marked
or not; logistic fit on the grey of the ridge in SDs), has its half point at Z_STAR. A vessel is drawn
width(lumen) / pitch - STROKE_MARGIN_PX pixels wide, with the pilot's drawer (round ends; a pixel is marked
when at least half of it is covered); width(d) is the apparent width that the stored pictures show along
the true centre lines of arteries and veins of lumen d. D_STAR and width(d) are properties of the
renderer's pictures of this device and slab, not numbers of the rule; calibrate() measures them.
"""

from __future__ import annotations

import json
import shutil
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402

import apparent as ap  # noqa: E402
import common as c  # noqa: E402
import label_measures as lm  # noqa: E402

OUT = c.WORK / "large2"
RULE = OUT / "rule.json"
PITCH_UM = c.PIXEL_UM
LARGE2_SETS = (("units", "loss"), ("sprouts", "loss"))  # the task: units and sprouts, form "loss", the inner slab
EXAMPLES = ("10301", "10329", "10357", "10385", "10413", "10440")  # training-part eyes of the sheet: every 28th, fixed before any was looked at
MIN_STROKE_PX = 1.0


def read_rule() -> dict:
    return json.loads(RULE.read_text()) if RULE.exists() else {}


def write_rule(update: dict) -> dict:
    rule = read_rule()
    rule.update(update)
    c.write_json(RULE, rule)
    return rule


# ----------------------------------------------------------------------------- small statistics


def logistic_half(x: np.ndarray, y: np.ndarray, weight: np.ndarray) -> tuple[float, float]:
    """(x at which a logistic fit of y on x gives one half, distance in x from a quarter to three quarters)."""
    scale, middle = float(x.std()), float(x.mean())
    xs = (x - middle) / scale
    b0, b1 = 0.0, 1.0
    for _ in range(80):
        p = 1.0 / (1.0 + np.exp(-(b0 + b1 * xs)))
        w = weight * p * (1.0 - p) + 1e-12
        g0, g1 = (weight * (y - p)).sum(), (weight * (y - p) * xs).sum()
        h00, h01, h11 = w.sum(), (w * xs).sum(), (w * xs * xs).sum()
        det = h00 * h11 - h01 * h01
        step0, step1 = (h11 * g0 - h01 * g1) / det, (-h01 * g0 + h00 * g1) / det
        b0, b1 = b0 + step0, b1 + step1
        if abs(step0) + abs(step1) < 1e-10:
            break
    return float(-b0 / b1 * scale + middle), float(2.0 * np.log(3.0) / b1 * scale)


def auc(x: np.ndarray, y: np.ndarray, weight: np.ndarray) -> float:
    order = np.argsort(x, kind="stable")
    y, weight = y[order].astype(bool), weight[order]
    below = np.cumsum(weight * ~y)
    return float((weight * y * below).sum() / (below[-1] * (weight * y).sum()))


def least_error_cut(x: np.ndarray, y: np.ndarray, weight: np.ndarray) -> tuple[float, float]:
    order = np.argsort(x, kind="stable")
    xs, ys, ws = x[order], y[order].astype(bool), weight[order]
    wrong = np.cumsum(ws * ys) + (ws * ~ys).sum() - np.cumsum(ws * ~ys)
    i = int(np.argmin(wrong))
    return float(xs[i]), float(wrong[i] / ws.sum())


def equal_length_cut(x: np.ndarray, y: np.ndarray, weight: np.ndarray) -> float:
    """The cut that leaves as much length above it as is marked."""
    order = np.argsort(-x, kind="stable")
    cum = np.cumsum(weight[order])
    return float(x[order][min(int(np.searchsorted(cum, (weight * y).sum())), len(x) - 1)])


def weighted_quantiles(x: np.ndarray, weight: np.ndarray, q: list[float]) -> list[float]:
    order = np.argsort(x)
    cum = np.cumsum(weight[order]) - 0.5 * weight[order]
    return [float(v) for v in np.interp(np.array(q) * weight.sum(), cum, x[order])]


# ----------------------------------------------------------------------------- the numbers, from the training part


def numbers() -> None:
    d = np.load(OUT / "real_pieces.npz")
    eye = d["picture_eye"].astype(int)
    grey, width, length = d["picture_grey"], d["picture_width_um"], d["picture_pixels"]
    marked = d["picture_marked_share"] >= 0.5
    v, mean, sd, bed = (d[f"eye_{k}"] for k in ("V", "mean", "sd", "bed_grey"))
    looks = {
        "z: (grey on the ridge - mean of the picture) / SD of the picture": (grey - mean[eye]) / sd[eye],
        "grey on the ridge / plateau V of the wide vessels": grey / v[eye],
        "(grey - grey of the typical thin ridge) / (V - that grey)": (grey - bed[eye]) / (v[eye] - bed[eye]),
        "(grey - grey of the typical thin ridge) / SD of the picture": (grey - bed[eye]) / sd[eye],
        "grey on the ridge, 0 to 255": grey,
        "apparent width, um": width,
    }
    table = {}
    for name, x in looks.items():
        half, band = logistic_half(x, marked.astype(float), length)
        cut, wrong = least_error_cut(x, marked, length)
        per_eye = np.array([equal_length_cut(x[eye == k], marked[eye == k], length[eye == k]) for k in range(len(v))])
        table[name] = dict(area_under_curve=auc(x, marked, length), half_marked_at=half, quarter_to_three_quarters=band, least_error_cut=cut, length_on_the_wrong_side=wrong,
                           equal_length_cut=equal_length_cut(x, marked, length), per_eye_cut_median=float(np.median(per_eye)), per_eye_cut_sd=float(per_eye.std()),
                           per_eye_cut_sd_in_bands=float(per_eye.std() / band))
    z = looks["z: (grey on the ridge - mean of the picture) / SD of the picture"]
    by_z = []
    for low, high in zip([-9, 0.5, 0.75, 1.0, 1.25, 1.5, 1.75, 2.0, 2.25, 2.5], [0.5, 0.75, 1.0, 1.25, 1.5, 1.75, 2.0, 2.25, 2.5, 9]):
        pick = (z >= low) & (z < high)
        by_z.append(dict(z_from=low, z_to=high, length_px_per_eye=float(length[pick].sum() / len(v)), marked_share=float(np.average(marked[pick], weights=length[pick]))))
    by_width = []
    for low, high in zip([0, 15, 20, 25, 30, 35, 40, 50, 60], [15, 20, 25, 30, 35, 40, 50, 60, 999]):
        pick = (width >= low) & (width < high)
        by_width.append(dict(um_from=low, um_to=high, length_px_per_eye=float(length[pick].sum() / len(v)), marked_share=float(np.average(marked[pick], weights=length[pick]))))

    # the stroke of the graders against the apparent width of the vessel under it (their own skeletons)
    lw, ls, ln = d["label_width_um"], d["label_stroke_px"], d["label_pixels"]
    ok = np.isfinite(lw) & np.isfinite(ls)
    w_px = lw[ok] / PITCH_UM
    margin = float(np.median(w_px - ls[ok]))
    ratio = float(np.median(ls[ok] / w_px))
    slope, intercept = (float(t) for t in np.polyfit(w_px, ls[ok], 1))
    rms = lambda model: float(np.sqrt(np.average((ls[ok] - model) ** 2, weights=ln[ok])))  # noqa: E731
    by_class = []
    for low, high in zip([15, 20, 25, 30, 35, 40, 50, 60], [20, 25, 30, 35, 40, 50, 60, 999]):
        pick = ok & (lw >= low) & (lw < high)
        by_class.append(dict(um_from=low, um_to=high, share_of_labelled_length=float(ln[pick].sum() / ln[ok].sum()), stroke_px_median=float(np.median(ls[pick])),
                             stroke_px_q25=float(np.percentile(ls[pick], 25)), stroke_px_q75=float(np.percentile(ls[pick], 75))))
    label_eye = d["label_eye"].astype(int)
    label_z = (d["label_grey"] - mean[label_eye]) / sd[label_eye]
    fin = np.isfinite(label_z)
    z_star = round(table["z: (grey on the ridge - mean of the picture) / SD of the picture"]["half_marked_at"], 2)
    # how well the 140 eyes fix the half point: eyes drawn again with replacement, 200 times
    rng = np.random.default_rng(20261203)
    z_look = looks["z: (grey on the ridge - mean of the picture) / SD of the picture"]
    by_eye = [np.flatnonzero(eye == k) for k in range(len(v))]
    again = []
    for _ in range(200):
        index = np.concatenate([by_eye[k] for k in rng.integers(0, len(v), len(v))])
        again.append(logistic_half(z_look[index], marked[index].astype(float), length[index])[0])
    z_star_sd = float(np.std(again))
    # what the graders' cut of an eye (in grey levels) follows from eye to eye
    cut = np.array([equal_length_cut(grey[eye == k], marked[eye == k], length[eye == k]) for k in range(len(v))])
    follows = dict(cut_grey_median=float(np.median(cut)), cut_grey_sd=float(cut.std()),
                   correlation=dict(plateau_V=float(np.corrcoef(cut, v)[0, 1]), mean=float(np.corrcoef(cut, mean)[0, 1]), sd=float(np.corrcoef(cut, sd)[0, 1]),
                                    typical_thin_ridge=float(np.corrcoef(cut, bed)[0, 1])))
    for name, columns in (("on_mean_and_sd", (mean, sd)), ("on_plateau_V", (v,)), ("on_thin_ridge_and_V", (bed, v))):
        design_matrix = np.column_stack([np.ones(len(v)), *columns])
        coefficients = np.linalg.lstsq(design_matrix, cut, rcond=None)[0]
        follows[f"regression_{name}"] = dict(intercept=float(coefficients[0]), slopes=[float(t) for t in coefficients[1:]], residual_sd=float((cut - design_matrix @ coefficients).std()))
    rule = write_rule(dict(
        set_on="OCTA-500 3 mm, training part only: eyes 10301 to 10440 (140 pictures and labels, harness loader); pixel 9.868 um",
        Z_STAR=z_star, STROKE_MARGIN_PX=round(margin, 2), MIN_STROKE_PX=MIN_STROKE_PX, z_star_sd_over_eyes_drawn_again=z_star_sd,
        real=dict(
            eyes=int(len(v)), pieces_of_picture_centre_lines=int(len(grey)), pieces_of_label_skeleton=int(len(lw)), label_pieces_with_a_width=int(ok.sum()),
            marked_share_of_candidate_length=float(np.average(marked, weights=length)),
            label_skeleton_px_per_eye=float(ln.sum() / len(v)), marked_candidate_px_per_eye=float((length * marked).sum() / len(v)),
            picture=dict(V=float(np.median(v)), mean=float(np.median(mean)), sd=float(np.median(sd)), typical_thin_ridge=float(np.median(bed)), median=float(np.median(d["eye_median"])),
                         saturated_share=float(np.median(d["eye_saturated"])), plateau_in_z=float(np.median((v - mean) / sd)), thin_ridge_in_z=float(np.median((bed - mean) / sd))),
            looks=table, marked_share_by_z=by_z, marked_share_by_apparent_width=by_width,
            stroke=dict(margin_px_median=margin, ratio_median=ratio, line_slope=slope, line_intercept_px=intercept,
                        rms_error_px=dict(width_minus_margin=rms(w_px - margin), ratio_times_width=rms(ratio * w_px), fitted_line=rms(slope * w_px + intercept), one_width_of_2p3_px=rms(np.full(w_px.shape, 2.3))),
                        by_apparent_width=by_class),
            labelled_length_by_look=dict(apparent_width_um_percentiles_10_25_50_75_90=weighted_quantiles(lw[ok], ln[ok], [0.1, 0.25, 0.5, 0.75, 0.9]),
                                         z_percentiles_5_10_25_50_75_90=weighted_quantiles(label_z[fin], ln[fin], [0.05, 0.1, 0.25, 0.5, 0.75, 0.9]),
                                         share_below_z_star=float(ln[fin & (label_z < z_star)].sum() / ln[fin].sum())),
            per_eye_cut_in_grey=follows,
        ),
    ))
    print(json.dumps({k: rule[k] for k in ("Z_STAR", "STROKE_MARGIN_PX", "z_star_sd_over_eyes_drawn_again")}), json.dumps(rule["real"]["stroke"]["rms_error_px"]))
    for name, row in table.items():
        print(f"{name:66s} AUC {row['area_under_curve']:.3f}  half at {row['half_marked_at']:8.3f}  band {row['quarter_to_three_quarters']:7.3f}  wrong {row['length_on_the_wrong_side']:.3f}  per-eye SD {row['per_eye_cut_sd_in_bands']:.2f} bands")


# ----------------------------------------------------------------------------- the rule on a picture


def stroke_px(width_um: np.ndarray | float, margin_px: float) -> np.ndarray | float:
    return np.maximum(np.asarray(width_um, dtype=float) / PITCH_UM - margin_px, MIN_STROKE_PX)


def smooth_path(path: np.ndarray, window: int = 5) -> tuple[np.ndarray, np.ndarray]:
    """The course of a pixel path without its staircase: a moving mean over `window` pixels (fewer at the
    ends, which stay where they are). A stroke drawn round the staircase itself comes out about 0.4 px
    wider than asked (tested on strokes of known width)."""
    rows, cols = path[:, 0].astype(float), path[:, 1].astype(float)
    n = len(path)
    out_r, out_c = rows.copy(), cols.copy()
    for i in range(n):
        reach = min(window // 2, i, n - 1 - i)
        out_r[i], out_c[i] = rows[i - reach : i + reach + 1].mean(), cols[i - reach : i + reach + 1].mean()
    return out_r, out_c


def draw_path(mask: np.ndarray, path: np.ndarray, half_width: float) -> None:
    """Marks the pixels whose centre lies within half_width of the smoothed course of a pixel path."""
    rows, cols = smooth_path(path)
    reach = int(np.ceil(half_width)) + 1
    r0, r1 = max(int(rows.min()) - reach, 0), min(int(rows.max()) + reach + 1, mask.shape[0])
    c0, c1 = max(int(cols.min()) - reach, 0), min(int(cols.max()) + reach + 1, mask.shape[1])
    rr, cc = np.mgrid[r0:r1, c0:c1].astype(float)
    best = np.full(rr.shape, np.inf)
    if len(path) == 1:
        best = np.hypot(rr - rows[0], cc - cols[0])
    for i in range(len(path) - 1):
        dr, dc = rows[i + 1] - rows[i], cols[i + 1] - cols[i]
        t = np.clip(((rr - rows[i]) * dr + (cc - cols[i]) * dc) / max(dr * dr + dc * dc, 1e-12), 0.0, 1.0)
        best = np.minimum(best, np.hypot(rr - rows[i] - t * dr, cc - cols[i] - t * dc))
    mask[r0:r1, c0:c1] |= best <= half_width


def measured_pieces(img: np.ndarray) -> tuple[list, dict]:
    """The pieces of the centre lines that a picture shows, each with what the picture shows of it."""
    img = np.asarray(img, dtype=float)
    pieces, info = ap.candidates(img)
    found = [(piece, m) for piece, m in ((piece, ap.apparent(img, piece)) for piece in pieces) if m is not None]
    return found, dict(pieces=len(pieces), measured=len(found), V=info["V"], mean=float(img.mean()), sd=float(img.std()))


def draw_pieces(shape: tuple, chosen: list, margin_px: float) -> np.ndarray:
    mask = np.zeros(shape, dtype=bool)
    for piece, m in chosen:
        draw_path(mask, piece, 0.5 * float(stroke_px(m["width_um"], margin_px)))
    return mask


def picture_rule(img: np.ndarray, z_star: float, margin_px: float, found: tuple | None = None) -> tuple[np.ndarray, dict]:
    """The rule on a picture alone (grey 0 to 255): the mask, and what was found."""
    pieces, info = measured_pieces(img) if found is None else found
    chosen = [(piece, m) for piece, m in pieces if (m["grey"] - info["mean"]) / info["sd"] >= z_star]
    return draw_pieces(np.asarray(img).shape, chosen, margin_px), dict(info, marked=len(chosen))


def dice(a: np.ndarray, b: np.ndarray) -> float:
    total = a.sum() + b.sum()
    return float(2.0 * (a & b).sum() / total) if total else 1.0


def harness_loaders():
    sys.path.insert(0, str(c.EVAL / "code"))
    import datasets

    return datasets


def try_real() -> None:
    rule = read_rule()
    z_star, margin = rule["Z_STAR"], rule["STROKE_MARGIN_PX"]
    datasets = harness_loaders()
    samples = datasets.load("octa500_3m", "train")
    assert [s.sid for s in samples] == [str(i) for i in range(10301, 10441)]
    from scipy import ndimage as ndi

    rows_rule, rows_graders, rows_carried, scores, examples = [], [], [], [], {}
    start = time.time()
    for s in samples:
        img = 255.0 * s.image.astype(float)
        found = measured_pieces(img)
        mask, info = picture_rule(img, z_star, margin, found)
        # what the drawing alone does: the pieces that the graders marked (half of their pixels on the label grown by a pixel), drawn by the rule's stroke
        grown = ndi.binary_dilation(s.target, structure=np.ones((3, 3), bool))
        carried = draw_pieces(img.shape, [(piece, m) for piece, m in found[0] if grown[piece[:, 0], piece[:, 1]].mean() >= 0.5], margin)
        rows_rule.append(lm.mask_measures(mask))
        rows_graders.append(lm.mask_measures(s.target))
        rows_carried.append(dict(lm.mask_measures(carried), dice_with_the_graders=dice(carried, s.target)))
        both = (mask & s.target).sum()
        scores.append(dict(dice=dice(mask, s.target), precision=float(both / max(mask.sum(), 1)), recall=float(both / max(s.target.sum(), 1)),
                           fraction_rule=float(mask.mean()), fraction_graders=float(s.target.mean())))
        if s.sid in EXAMPLES:
            examples[f"picture_{s.sid}"] = np.round(img).astype(np.uint8)
            examples[f"graders_{s.sid}"] = s.target
            examples[f"rule_{s.sid}"] = mask
    out = dict(rule=dict(Z_STAR=z_star, STROKE_MARGIN_PX=margin), pictures=len(samples), part="OCTA-500 3 mm, training part (10301 to 10440)",
               the_rule_on_the_pictures=lm.summary(rows_rule), the_graders=lm.summary(rows_graders), agreement=lm.summary(scores),
               the_graders_own_choice_of_pieces_drawn_by_the_rule=lm.summary(rows_carried),
               fraction_correlation_between_pictures=float(np.corrcoef([r["fraction_rule"] for r in scores], [r["fraction_graders"] for r in scores])[0, 1]),
               examples=list(EXAMPLES), seconds=round(time.time() - start))
    c.write_json(OUT / "try_real.json", out)
    np.savez_compressed(OUT / "try_real_examples.npz", **examples)
    a, g, s, o = out["the_rule_on_the_pictures"], out["the_graders"], out["agreement"], out["the_graders_own_choice_of_pieces_drawn_by_the_rule"]
    for key in ("fraction", "skeleton_mm_per_mm2", "width_px", "share_1_to_2_px", "share_3_to_4_px", "share_5_px_or_more"):
        print(f"{key:22s} rule {a[key]['mean']:.4f} (sd {a[key]['sd']:.4f})   graders {g[key]['mean']:.4f} (sd {g[key]['sd']:.4f})   graders' pieces drawn by the rule {o[key]['mean']:.4f}")
    print("graders' own pieces drawn by the rule: Dice with the graders %.3f" % o["dice_with_the_graders"]["mean"])
    print("Dice %.3f (sd %.3f), precision %.3f, recall %.3f; correlation of the fractions %.2f; %d s" % (s["dice"]["mean"], s["dice"]["sd"], s["precision"]["mean"], s["recall"]["mean"],
                                                                                                    out["fraction_correlation_between_pictures"], out["seconds"]))


# ----------------------------------------------------------------------------- what the rendered pictures show of a lumen


def width_model(lumen_um: np.ndarray | float, w0: float, a: float) -> np.ndarray | float:
    return np.sqrt(w0 * w0 + (a * np.asarray(lumen_um, dtype=float)) ** 2)


CUT_GRID_UM = np.arange(13.0, 24.01, 0.25)


def half_point_of_cut(z: np.ndarray, lumen: np.ndarray, on_vessel: np.ndarray, length: np.ndarray, cut: float) -> tuple[float, float]:
    """Where a label that holds the arteries and veins from the lumen `cut` has its half point, read from
    the pictures as the graders' label was read: over the pieces of every centre line that the pictures
    show, a piece counts as marked when half of its pixels lie on, or within a pixel of, a lumen of `cut`
    or more; a logistic fit of marked on the grey of the ridge (in SDs) gives the grey at which half are
    marked, and the band."""
    return logistic_half(z, (on_vessel & (lumen >= cut)).astype(float), length)


def cut_for(z: np.ndarray, lumen: np.ndarray, on_vessel: np.ndarray, length: np.ndarray, target: float) -> tuple[float, list]:
    """The lumen cut whose half point is `target`, by interpolation over CUT_GRID_UM, and the curve."""
    curve = [(float(cut), *half_point_of_cut(z, lumen, on_vessel, length, float(cut))) for cut in CUT_GRID_UM]
    halves = np.array([h for _, h, _ in curve])
    return float(np.interp(target, halves, CUT_GRID_UM)), curve


def calibrate() -> None:
    rule = read_rule()
    z_star = rule["Z_STAR"]
    real_looks = rule["real"]["looks"]
    lines, shown, per_set = [], [], {}
    for design, form in LARGE2_SETS:
        path = OUT / f"sim_{design}_{form}.npz"
        if not path.exists():
            c.say(f"calibrate: {path.name} is missing; {design} {form} left out")
            continue
        d = np.load(path)
        eyes = d["eye_eye"].astype(int)
        index = {int(s): i for i, s in enumerate(eyes)}
        # D: along the true centre lines of arteries and veins (what a lumen looks like)
        k = np.array([index[int(s)] for s in d["line_eye"]])
        grey, width, lumen, length = d["line_grey"], d["line_width_um"], d["line_lumen_um"], d["line_pixels"]
        z = (grey - d["eye_mean"][k]) / d["eye_sd"][k]
        ok = np.isfinite(z) & np.isfinite(width)
        lines.append(dict(z=z[ok], width=width[ok], lumen=lumen[ok], length=length[ok], grey_over_v=(grey / d["eye_V"][k])[ok], clean=d["line_clean_signal"][ok], clean_width=d["line_clean_width_um"][ok]))
        # C: along every centre line that the pictures show (as on the real side)
        k = np.array([index[int(s)] for s in d["picture_eye"]])
        grey, lumen_c, length_c = d["picture_grey"], d["picture_lumen_um"], d["picture_pixels"]
        fin = np.isfinite(grey)
        # a piece is on a vessel of a lumen when half of its pixels lie on such a lumen or within a pixel of one: the tolerance that
        # "marked" has on the real side (half of the pixels on the graders' label grown by a pixel). No capillary of these designs
        # reaches the lumens of CUT_GRID_UM, so the lumen alone says that the vessel is an artery or vein.
        rows = dict(z=((grey - d["eye_mean"][k]) / d["eye_sd"][k])[fin], grey_over_v=(grey / d["eye_V"][k])[fin],
                    two_anchor=((grey - d["eye_bed_grey"][k]) / (d["eye_V"][k] - d["eye_bed_grey"][k]))[fin], lumen=d["picture_lumen_near_um"][fin], length=length_c[fin],
                    on_vessel=np.ones(int(fin.sum()), bool), lumen_strict=lumen_c[fin], on_vessel_strict=(d["picture_on_artery_or_vein"] >= 0.5)[fin],
                    picture=(k + sum(v["eyes"] for v in per_set.values()))[fin])
        shown.append(rows)
        own_cut, _ = cut_for(rows["z"], rows["lumen"], rows["on_vessel"], rows["length"], z_star)
        per_set[f"{design}_{form}"] = dict(eyes=int(len(eyes)), pieces_of_true_centre_lines=int(ok.sum()), pieces_of_centre_lines_shown=int(fin.sum()), d_star=own_cut,
                                           picture=dict(V=float(np.median(d["eye_V"])), mean=float(np.median(d["eye_mean"])), sd=float(np.median(d["eye_sd"])),
                                                        typical_thin_ridge=float(np.median(d["eye_bed_grey"])), median=float(np.median(d["eye_median"])),
                                                        plateau_in_z=float(np.median((d["eye_V"] - d["eye_mean"]) / d["eye_sd"])),
                                                        thin_ridge_in_z=float(np.median((d["eye_bed_grey"] - d["eye_mean"]) / d["eye_sd"]))))
    allr = {key: np.concatenate([p[key] for p in lines]) for key in lines[0]}
    pic = {key: np.concatenate([p[key] for p in shown]) for key in shown[0]}
    pictures = sum(v["eyes"] for v in per_set.values())

    d_star, curve = cut_for(pic["z"], pic["lumen"], pic["on_vessel"], pic["length"], z_star)
    half, band = half_point_of_cut(pic["z"], pic["lumen"], pic["on_vessel"], pic["length"], d_star)
    # how well the rendered pictures fix the cut: pictures drawn again with replacement, 100 times, on a coarser grid of cuts
    rng = np.random.default_rng(20261203)
    by_picture = [np.flatnonzero(pic["picture"] == k) for k in range(pictures)]
    coarse = np.arange(15.0, 23.01, 0.5)
    again = []
    for _ in range(100):
        index = np.concatenate([by_picture[k] for k in rng.integers(0, pictures, pictures)])
        halves = [logistic_half(pic["z"][index], (pic["lumen"][index] >= cut).astype(float), pic["length"][index])[0] for cut in coarse]
        again.append(float(np.interp(z_star, halves, coarse)))
    d_star_sd = float(np.std(again))
    slope = float(np.polyfit([h for _, h, _ in curve], CUT_GRID_UM, 1)[0])  # um of cut per SD of half point
    d_star_sd_from_z = abs(slope) * rule.get("z_star_sd_over_eyes_drawn_again", 0.0)
    marked = pic["on_vessel"] & (pic["lumen"] >= d_star)
    pilot_half, pilot_band = half_point_of_cut(pic["z"], pic["lumen"], pic["on_vessel"], pic["length"], 19.8)
    pilot_marked = pic["on_vessel"] & (pic["lumen"] >= 19.8)
    read_back = dict(
        second_rule=dict(cut_um=d_star, half_marked_at=half, quarter_to_three_quarters=band, area_under_curve=auc(pic["z"], marked, pic["length"]),
                         length_on_the_wrong_side=least_error_cut(pic["z"], marked, pic["length"])[1], marked_share_of_length=float(np.average(marked, weights=pic["length"])),
                         marked_px_per_picture=float((pic["length"] * marked).sum() / pictures)),
        pilot_rule=dict(cut_um=19.8, half_marked_at=pilot_half, quarter_to_three_quarters=pilot_band, area_under_curve=auc(pic["z"], pilot_marked, pic["length"]),
                        length_on_the_wrong_side=least_error_cut(pic["z"], pilot_marked, pic["length"])[1], marked_share_of_length=float(np.average(pilot_marked, weights=pic["length"])),
                        marked_px_per_picture=float((pic["length"] * pilot_marked).sum() / pictures)),
        curve=[dict(cut_um=cut, half_marked_at=h, quarter_to_three_quarters=b) for cut, h, b in curve if abs(cut * 2 - round(cut * 2)) < 1e-9],
    )

    # what a lumen looks like (D), for the table and for the width of the strokes
    lumen, length = allr["lumen"], allr["length"]
    table = []
    edges = [9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 24, 27, 32, 40, 60, 200]
    for low, high in zip(edges[:-1], edges[1:]):
        pick = (lumen >= low) & (lumen < high)
        if pick.sum() < 8:
            continue
        table.append(dict(lumen_from=low, lumen_to=high, pieces=int(pick.sum()), lumen_median=float(np.median(lumen[pick])), z_median=float(np.median(allr["z"][pick])),
                          share_at_z_star_or_above=float(np.average(allr["z"][pick] >= z_star, weights=length[pick])), grey_over_v_median=float(np.median(allr["grey_over_v"][pick])),
                          width_um_median=float(np.median(allr["width"][pick])), width_um_q25=float(np.percentile(allr["width"][pick], 25)), width_um_q75=float(np.percentile(allr["width"][pick], 75)),
                          noise_free_signal_median=float(np.nanmedian(allr["clean"][pick])), noise_free_width_um_median=float(np.nanmedian(allr["clean_width"][pick]))))
    # width(d) = sqrt(w0^2 + (a d)^2), least squares on the medians of the classes from 15 um, weighted by their pieces
    fit = [r for r in table if r["lumen_from"] >= 15]
    dm, wm, wt = (np.array([r[key] for r in fit], dtype=float) for key in ("lumen_median", "width_um_median", "pieces"))
    design_matrix = np.column_stack([np.ones(len(dm)), dm**2])
    sw = np.sqrt(wt)
    c0, c1 = np.linalg.lstsq(design_matrix * sw[:, None], wm**2 * sw, rcond=None)[0]
    w0, a = float(np.sqrt(max(c0, 0.0))), float(np.sqrt(max(c1, 0.0)))
    residual = wm - width_model(dm, w0, a)

    below = lumen < 40
    sensitivity = {
        "in SDs of the picture above its mean, half point of the label read back from the pictures (the rule)": d_star,
        "the same, the cut that leaves as much length above it as is marked (graders: " + f"{real_looks['z: (grey on the ridge - mean of the picture) / SD of the picture']['equal_length_cut']:.2f} SD)":
            float(np.interp(real_looks["z: (grey on the ridge - mean of the picture) / SD of the picture"]["equal_length_cut"],
                            [equal_length_cut(pic["z"], pic["on_vessel"] & (pic["lumen"] >= cut), pic["length"]) for cut in CUT_GRID_UM], CUT_GRID_UM)),
        "in SDs, the lumen whose true centre line is shown at the graders' half point or brighter in half of its pieces": logistic_half(lumen[below], (allr["z"] >= z_star)[below].astype(float), length[below])[0],
        "in SDs, half point of the label read back without the tolerance of a pixel (pieces whose own pixels lie on the lumen)":
            cut_for(pic["z"], pic["lumen_strict"], pic["on_vessel_strict"], pic["length"], z_star)[0],
        "grey / plateau V, half point of the label read back (graders: " + f"{real_looks['grey on the ridge / plateau V of the wide vessels']['half_marked_at']:.3f})":
            cut_for(pic["grey_over_v"], pic["lumen"], pic["on_vessel"], pic["length"], real_looks["grey on the ridge / plateau V of the wide vessels"]["half_marked_at"])[0],
        "between the thin ridges and V, half point of the label read back (graders: " + f"{real_looks['(grey - grey of the typical thin ridge) / (V - that grey)']['half_marked_at']:.3f})":
            cut_for(pic["two_anchor"], pic["lumen"], pic["on_vessel"], pic["length"], real_looks["(grey - grey of the typical thin ridge) / (V - that grey)"]["half_marked_at"])[0],
    }
    write_rule(dict(rendered=dict(
        measured_on="stored inner pictures (acquisition 0) of " + ", ".join(per_set) + ": the centre lines that the pictures show (cut) and the true centre lines of arteries and veins of 9 um and more (width)",
        pictures=pictures, D_STAR_UM=round(d_star, 1), d_star_unrounded=d_star, WIDTH_W0_UM=round(w0, 2), WIDTH_A=round(a, 3),
        d_star_sd_over_pictures_drawn_again=d_star_sd, d_star_sd_from_the_real_half_point=d_star_sd_from_z, um_of_cut_per_sd_of_half_point=slope,
        width_fit_residual_um=dict(largest=float(np.abs(residual).max()), rms=float(np.sqrt(np.mean(residual**2)))),
        read_back=read_back, per_set=per_set, by_lumen=table, d_star_by_other_readings_of_the_look=sensitivity,
        pilot_cut_um=19.8, z_shown_at_the_pilot_cut=float(np.interp(19.8, [r["lumen_median"] for r in table], [r["z_median"] for r in table])),
        z_shown_at_d_star=float(np.interp(d_star, [r["lumen_median"] for r in table], [r["z_median"] for r in table])),
    )))
    print(f"D_STAR {d_star:.2f} um: its label has its half point at {half:.3f} SD (band {band:.3f}; graders {z_star}, band {rule['real']['looks']['z: (grey on the ridge - mean of the picture) / SD of the picture']['quarter_to_three_quarters']:.3f}); "
          f"the pilot's 19.8 um at {pilot_half:.3f} SD")
    print(f"width(d) = sqrt({w0:.2f}^2 + ({a:.3f} d)^2), residual rms {np.sqrt(np.mean(residual**2)):.2f} um")
    print(f"D_STAR: SD over pictures drawn again {d_star_sd:.2f} um; from the SD of the real half point {d_star_sd_from_z:.2f} um ({slope:.1f} um per SD)")
    print("per set:", {k: round(v["d_star"], 2) for k, v in per_set.items()})
    for k, v in sensitivity.items():
        print(f"   {v:5.2f} um  {k}")
    print("read back:", json.dumps({k: {kk: round(vv, 3) for kk, vv in v.items()} for k, v in read_back.items() if k != "curve"}))
    for r in table:
        print(f"  lumen {r['lumen_from']:3d}-{r['lumen_to']:3d}: n {r['pieces']:5d}  z {r['z_median']:.2f}  >=z* {r['share_at_z_star_or_above']:.2f}  grey/V {r['grey_over_v_median']:.3f}  width {r['width_um_median']:.1f} "
              f"(model {width_model(r['lumen_median'], w0, a):.1f})  noise-free signal {r['noise_free_signal_median']:.3f} width {r['noise_free_width_um_median']:.1f}")


def d_star_of(lumen: np.ndarray, bright: np.ndarray, length: np.ndarray) -> float:
    pick = lumen < 40
    return logistic_half(lumen[pick], bright[pick].astype(float), length[pick])[0]


# ----------------------------------------------------------------------------- the rule on a network: the label


def label_of(geometry: dict, weight: np.ndarray | None, rule: dict) -> tuple[np.ndarray, dict]:
    """The label of one eye from its kept geometry (picture grid as rendered, not mirrored): arteries and
    veins of the slab of both with a lumen of D_STAR or more, each drawn width(lumen) / pitch - margin wide.
    A capillary of such a lumen counts if the form shows it (weight of 0.5 or more), as in the other rules."""
    import policies as P

    lr = P.lr
    r = rule["rendered"]
    lumen = 2.0 * geometry["radius_um"].astype(float)
    shown = (geometry["kind"] != 3) | (np.ones(len(lumen), bool) if weight is None else (weight >= P.SHOWN_WEIGHT))
    pick = (lumen >= r["D_STAR_UM"]) & np.isin(geometry["slab"], (0, 1)) & shown
    stroke = np.round(stroke_px(width_model(lumen, r["WIDTH_W0_UM"], r["WIDTH_A"]), rule["STROKE_MARGIN_PX"]), 1)
    pitch_mm = c.SIDE_MM / c.PIXELS
    xa, xb = (c.CENTRE[0] - c.SIDE_MM / 2 + geometry[k].astype(float) * pitch_mm for k in ("ax", "bx"))
    ya, yb = (c.CENTRE[1] + c.SIDE_MM / 2 - geometry[k].astype(float) * pitch_mm for k in ("ay", "by"))
    label = np.zeros((c.PIXELS, c.PIXELS), dtype=bool)
    for value in np.unique(stroke[pick]):
        label |= lr.draw_strokes(xa, ya, xb, yb, pick & (stroke == value), float(value), None, c.CENTRE)
    in_field = (np.abs(0.5 * (xa + xb) - c.CENTRE[0]) <= c.SIDE_MM / 2) & (np.abs(0.5 * (ya + yb) - c.CENTRE[1]) <= c.SIDE_MM / 2)
    length = np.hypot(xb - xa, yb - ya)
    info = dict(pieces=int(pick.sum()), mm_per_mm2=float(length[pick & in_field].sum() / c.SIDE_MM**2), capillary_pieces=int((pick & (geometry["kind"] == 3)).sum()),
                stroke_px_mean=float(np.average(stroke[pick & in_field], weights=length[pick & in_field])) if (pick & in_field).any() else None,
                stroke_px_range=[float(stroke[pick].min()), float(stroke[pick].max())] if pick.any() else None,
                mm_per_mm2_pilot_cut=float(length[(lumen >= 19.8) & np.isin(geometry["slab"], (0, 1)) & shown & in_field].sum() / c.SIDE_MM**2))
    return label, info


def make_sets() -> None:
    import large2_measure as l2m

    rule = read_rule()
    for design, form in LARGE2_SETS:
        source = c.set_dir(design, form, "inner")
        target = c.HOME / (source.name + "_large2")
        (target / "images").mkdir(parents=True, exist_ok=True)
        records = {}
        for seed in c.SEEDS:
            geometry = l2m.read_geometry(design, seed)
            with np.load(c.KEPT / design / f"e{seed}__{form}.npz") as kept:
                weight = kept["weight"].astype(float)
                visible = kept["visible_all"]  # the renderer's label: centre lines of the pieces that this form of the picture shows above its noise
            label, info = label_of(geometry, weight, rule)
            from scipy import ndimage as ndi
            from skimage.morphology import skeletonize

            skeleton = skeletonize(label)
            info["share_of_the_label_skeleton_on_visible_centre_lines"] = float((skeleton & ndi.binary_dilation(visible, structure=np.ones((3, 3), bool))).sum() / max(skeleton.sum(), 1))
            pilot = l2m.stored(source / "labels" / "large" / f"{c.sample_id(seed, 0)}.png", seed) > 127
            info.update(fraction=float(label.mean()), fraction_pilot_rule=float(pilot.mean()), dice_with_pilot_rule=dice(label, pilot))
            records[str(seed)] = info
            flipped = np.ascontiguousarray(label[:, ::-1]) if c.mirrored(seed) else label
            for a in c.acquisitions_of(seed):
                sample = c.sample_id(seed, a)
                shutil.copyfile(source / "images" / f"{sample}.png", target / "images" / f"{sample}.png")
                c.save_png(target / "labels" / "large" / f"{sample}.png", flipped)
        c.write_json(OUT / f"labels_{design}_{form}.json", dict(set=target.name, rule={k: rule[k] for k in ("Z_STAR", "STROKE_MARGIN_PX", "MIN_STROKE_PX")},
                                                                 rendered={k: rule["rendered"][k] for k in ("D_STAR_UM", "WIDTH_W0_UM", "WIDTH_A")}, eyes=records))
        mean = lambda key: float(np.mean([r[key] for r in records.values()]))  # noqa: E731
        c.say(f"{target.name}: {len(records)} eyes; fraction {mean('fraction'):.4f} (pilot's rule {mean('fraction_pilot_rule'):.4f}); {mean('mm_per_mm2'):.2f} mm/mm2 (pilot's cut {mean('mm_per_mm2_pilot_cut'):.2f}); "
              f"stroke {mean('stroke_px_mean'):.2f} px; Dice with the pilot's label {mean('dice_with_pilot_rule'):.3f}; capillary pieces {sum(r['capillary_pieces'] for r in records.values())}; "
              f"share of the label's skeleton on the renderer's visible centre lines {mean('share_of_the_label_skeleton_on_visible_centre_lines'):.3f}")


def try_sim() -> None:
    import large2_measure as l2m

    rule = read_rule()
    out = {}
    for design, form in LARGE2_SETS:
        source = c.set_dir(design, form, "inner")
        target = c.HOME / (source.name + "_large2")
        rows = []
        for seed in c.SEEDS:
            sample = c.sample_id(seed, 0)
            picture = l2m.stored(source / "images" / f"{sample}.png", seed).astype(float)
            mine = l2m.stored(target / "labels" / "large" / f"{sample}.png", seed) > 127
            pilot = l2m.stored(source / "labels" / "large" / f"{sample}.png", seed) > 127
            mask, info = picture_rule(picture, rule["Z_STAR"], rule["STROKE_MARGIN_PX"])
            both = (mask & mine).sum()
            row = dict(dice_with_the_label=dice(mask, mine), dice_with_the_pilot_label=dice(mask, pilot), fraction_rule_on_the_picture=float(mask.mean()), fraction_label=float(mine.mean()),
                       precision=float(both / max(mask.sum(), 1)), recall=float(both / max(mine.sum(), 1)))
            row.update({f"picture_rule_{k}": v for k, v in lm.mask_measures(mask).items()})
            rows.append(row)
            if seed == c.SEEDS[0]:
                np.savez_compressed(OUT / f"try_sim_example_{design}_{form}.npz", picture=np.round(picture).astype(np.uint8), label=mine, pilot=pilot, rule_on_picture=mask)
        out[target.name] = lm.summary(rows)
        s = out[target.name]
        c.say(f"{target.name}: the rule on the stored pictures marks {s['fraction_rule_on_the_picture']['mean']:.4f}, the label {s['fraction_label']['mean']:.4f}; Dice {s['dice_with_the_label']['mean']:.3f} "
              f"(with the pilot's label {s['dice_with_the_pilot_label']['mean']:.3f}); precision {s['precision']['mean']:.3f} recall {s['recall']['mean']:.3f}")
    c.write_json(OUT / "try_sim.json", out)


def main() -> None:
    mode = sys.argv[1]
    {"numbers": numbers, "try-real": try_real, "calibrate": calibrate, "sets": make_sets, "try-sim": try_sim}[mode]()


if __name__ == "__main__":
    main()
