"""Step 2: the parameters of the rules, fitted on the TRAINING parts by applying each rule to the real pictures,
then read ONCE on the validation parts.

    fit_rules.py fit all|svc|deep      grid search by the cost of log.md (20:11) -> out/fit_<rule>.json; prints the best rows
    fit_rules.py freeze                the fitted numbers -> out/rules.json
    fit_rules.py read train            every rule with the frozen numbers on the training parts (both readings) -> out/rules_train.json
    fit_rules.py read val              the same on the validation parts; runs once (out/rules_val.json must not exist)
    fit_rules.py large train|val       large2 in its picture form on OCTA-500 (taken over; nothing is fitted) -> out/large2_<part>.json

Readings: (a) nothing removed; (b) the graders' label stands in for the truth (marks that lie on no labelled vessel removed).
Numbers only are written; nothing of a ROSE picture leaves restricted/grader/.
"""

from __future__ import annotations

import itertools
import json
import sys
import time
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi
from skimage.morphology import skeletonize

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gpaths as g  # noqa: E402
import grader as gr  # noqa: E402
import measure_graders as mg  # noqa: E402
import rules as R  # noqa: E402

lm = g.set_maker("label_measures")
ds = mg.ds
PARTS = {"train": dict(giarratano=[str(i) for i in range(1, 22)], rose=[f"train_{i:02d}" for i in range(1, 26)], octa500=[str(i) for i in range(10301, 10441)]),
         "val": dict(giarratano=[str(i) for i in range(22, 31)], rose=[f"train_{i:02d}" for i in range(26, 31)], octa500=[str(i) for i in range(10441, 10451)])}
HAND_REACH = 2  # px: a hand-drawn line lies a pixel or two beside the ridge of its vessel


def load(name: str, part: str) -> list:
    assert part in ("train", "val"), "no test part is ever opened here"
    samples = ds.load(name, part)
    key = "giarratano" if name == "giarratano" else "octa500" if name.startswith("octa500") else "rose"
    assert [s.sid for s in samples] == PARTS[part][key], (name, part)
    return samples


def thick_of(s) -> np.ndarray:
    return ds._mask(ds.paths.ROSE1 / "SVC" / "train" / "thick_gt" / f"{s.sid.split('_')[-1]}.tif")


def dice(a: np.ndarray, b: np.ndarray) -> float:
    total = a.sum() + b.sum()
    return float(2.0 * (a & b).sum() / total) if total else 1.0


def pixel_terms(mask: np.ndarray, label: np.ndarray, valid: np.ndarray) -> dict:
    mask, label = mask & valid, label & valid
    m = lm.mask_measures(mask, valid)
    both = float((mask & label).sum())
    out = dict(found=both / max(label.sum(), 1), precision=both / max(mask.sum(), 1), dice=dice(mask, label), F=m["fraction"], L=m["skeleton_mm_per_mm2"], width_px=m.get("width_px", np.nan))
    for key in ("share_1_to_2_px", "share_3_to_4_px", "share_5_px_or_more"):
        out[key] = m.get(key, 0.0)
    return out


def line_terms(lines: np.ndarray, label: np.ndarray, valid: np.ndarray, tolerance: int = HAND_REACH) -> dict:
    lines, label = lines & valid, label & valid
    out = dict(found=gr.found_share(label, lines, tolerance), precision=gr.found_share(lines, label, tolerance) if lines.any() else float("nan"), L=lm.line_measures(lines, valid)["length_mm_per_mm2"])
    rec3, pre3 = gr.found_share(label, lines, 3), (gr.found_share(lines, label, 3) if lines.any() else 0.0)
    out["cl_f1_at_3"] = 2 * rec3 * pre3 / (rec3 + pre3) if rec3 + pre3 > 0 else 0.0
    return out


def mean_rows(rows: list[dict]) -> dict:
    keys = sorted({k for r in rows for k in r})
    return {k: float(np.nanmean([r[k] for r in rows if k in r])) for k in keys}


def cost_of(rule: dict, graders: dict, pixel: bool, extra: float = 0.0) -> dict:
    terms = dict(miss=1.0 - rule["found"], length=abs(np.log(max(rule["L"], 1e-9) / graders["L"])))
    if pixel:
        terms["fraction"] = abs(np.log(max(rule["F"], 1e-9) / graders["F"]))
        terms["width"] = 0.5 * sum(abs(rule[k] - graders[k]) for k in ("share_1_to_2_px", "share_3_to_4_px", "share_5_px_or_more"))
    if extra:
        terms["class"] = extra
    terms["cost"] = float(sum(terms.values()))
    return {k: float(v) for k, v in terms.items()}


# ----------------------------------------------------------------------------- per rule: the readings of one parameter set on one part


def read_all(p: dict, part: str) -> dict:
    rows_a, rows_b, rows_g = [], [], []
    for s in load("giarratano", part):
        img, label = 255.0 * s.image.astype(float), s.target
        valid = np.ones(img.shape, bool)
        mask = R.rule_all(img, p)
        rows_a.append(pixel_terms(mask, label, valid))
        left = R.rule_all(img, p, truth=label)
        rows_b.append(dict(pixel_terms(left, label, valid), removed_share=float(1.0 - left.sum() / max(mask.sum(), 1))))
        rows_g.append(pixel_terms(label, label, valid))
    a, b, gm = mean_rows(rows_a), mean_rows(rows_b), mean_rows(rows_g)
    return dict(pictures=len(rows_a), graders=gm, nothing_removed=dict(a, **cost_of(a, gm, True)), label_as_truth=dict(b, **cost_of(b, gm, True)))


def svc_pictures(part: str) -> list[dict]:
    out = []
    for s in load("rose1_svc", part):
        f = mg.front_of("rose1_svc", s, part)
        thick, thin = thick_of(s) & s.valid, s.centre & s.valid
        out.append(dict(f=f, img=255.0 * s.image.astype(float), valid=s.valid, thick=thick, thin=thin, centre_of_thick=thin & thick))
    return out


def read_svc(p: dict, part: str, pictures: list[dict] | None = None) -> dict:
    pictures = svc_pictures(part) if pictures is None else pictures
    rows = {k: [] for k in ("thick_a", "thick_b", "thick_g", "thin_a", "thin_b", "thin_g", "union_a", "union_b", "class")}
    for d in pictures:
        f, img, valid, thick, thin = d["f"], d["img"], d["valid"], d["thick"], d["thin"]
        mask, lines, _ = R.rule_svc(img, f, p, valid=valid)
        rows["thick_a"].append(pixel_terms(mask, thick, valid))
        rows["thick_g"].append(pixel_terms(thick, thick, valid))
        rows["thin_a"].append(dict(line_terms(lines, thin, valid), on_thick=float((lines & mask & valid).sum() / max((lines & valid).sum(), 1))))
        rows["thin_g"].append(dict(line_terms(thin, thin, valid), on_thick=float((thin & thick).sum() / max(thin.sum(), 1))))
        rows["union_a"].append(dict(dice=dice((mask | lines) & valid, (thick | thin) & valid), F=float(((mask | lines) & valid).sum() / valid.sum()), F_graders=float(((thick | thin) & valid).sum() / valid.sum())))
        # reading (b): the graders' label as the truth. Thick: marks of thick that lie on no thick vessel go; lines: marks with no graders' line within 2 px go.
        mask_b, _, _ = R.rule_svc(img, f, p, truth=thick, truth_reach=1, valid=valid)
        _, lines_b, _ = R.rule_svc(img, f, p, truth=thin, truth_reach=HAND_REACH, valid=valid)
        rows["thick_b"].append(pixel_terms(mask_b, thick, valid))
        rows["thin_b"].append(dict(line_terms(lines_b, thin, valid), on_thick=float((lines_b & mask_b & valid).sum() / max((lines_b & valid).sum(), 1))))
        rows["union_b"].append(dict(dice=dice((mask_b | lines_b) & valid, (thick | thin) & valid), F=float(((mask_b | lines_b) & valid).sum() / valid.sum())))
    m = {k: mean_rows(v) for k, v in rows.items() if v}
    out = dict(pictures=len(pictures), graders=dict(thick=m["thick_g"], thin=m["thin_g"]))
    out["nothing_removed"] = dict(thick=dict(m["thick_a"], **cost_of(m["thick_a"], m["thick_g"], True)),
                                  thin=dict(m["thin_a"], **cost_of(m["thin_a"], m["thin_g"], False, abs(m["thin_a"]["on_thick"] - m["thin_g"]["on_thick"]))), thick_or_thin=m["union_a"])
    out["label_as_truth"] = dict(thick=dict(m["thick_b"], **cost_of(m["thick_b"], m["thick_g"], True)),
                                 thin=dict(m["thin_b"], **cost_of(m["thin_b"], m["thin_g"], False, abs(m["thin_b"]["on_thick"] - m["thin_g"]["on_thick"]))), thick_or_thin=m["union_b"])
    return out


def deep_pictures(part: str) -> list[dict]:
    out = []
    for s in load("rose1_dvc", part):
        f = mg.front_of("rose1_dvc", s, part)
        out.append(dict(f=f, valid=s.valid, lines=s.centre & s.valid, zone=R.zone_of(255.0 * s.image.astype(float), f.v, s.valid)))
    return out


def read_deep(p: dict, part: str, pictures: list[dict] | None = None) -> dict:
    pictures = deep_pictures(part) if pictures is None else pictures
    rows_a, rows_b, rows_g = [], [], []
    for d in pictures:
        f, valid, label = d["f"], d["valid"], d["lines"]
        lines, _ = R.rule_deep(f, d["zone"], p)
        rows_a.append(dict(line_terms(lines, label, valid), grown_F=float((lm.grown(lines) & valid).sum() / valid.sum())))
        lines_b, _ = R.rule_deep(f, d["zone"], p, truth=label, truth_reach=HAND_REACH)
        rows_b.append(dict(line_terms(lines_b, label, valid), grown_F=float((lm.grown(lines_b) & valid).sum() / valid.sum())))
        rows_g.append(dict(line_terms(label, label, valid), grown_F=float((lm.grown(label) & valid).sum() / valid.sum())))
    a, b, gm = mean_rows(rows_a), mean_rows(rows_b), mean_rows(rows_g)
    return dict(pictures=len(pictures), zone_found=float(np.mean([d["zone"]["found"] for d in pictures])), graders=gm, nothing_removed=dict(a, **cost_of(a, gm, False)), label_as_truth=dict(b, **cost_of(b, gm, False)))


# ----------------------------------------------------------------------------- the fits (training parts)


def fit_all() -> None:
    table = []
    for t, n in itertools.product(range(44, 84, 2), (1, 2, 3, 4, 6, 9)):
        p = dict(T_ALL=float(t), N_ALL=n)
        r = read_all(p, "train")
        table.append(dict(p, cost=r["label_as_truth"]["cost"], **{f"b_{k}": v for k, v in r["label_as_truth"].items()}, **{f"a_{k}": v for k, v in r["nothing_removed"].items()}))
    table.sort(key=lambda row: row["cost"])
    (g.OUT / "fit_all.json").write_text(json.dumps(dict(cost="reading (b): the graders' label as the truth", graders=read_all(dict(T_ALL=63.0, N_ALL=1), "train")["graders"], rows=table), indent=1))
    for row in table[:8]:
        print(f"T {row['T_ALL']:.0f} N {row['N_ALL']}: cost {row['cost']:.4f} = miss {row['b_miss']:.3f} + F {row['b_fraction']:.3f} + L {row['b_length']:.3f} + W {row['b_width']:.3f} | "
              f"found {row['b_found']:.3f} F {row['b_F']:.3f} L {row['b_L']:.1f} dice(b) {row['b_dice']:.3f} dice(a) {row['a_dice']:.3f} removed {row['b_removed_share']:.3f}")
    best_dice = max(table, key=lambda row: row["a_dice"])
    print(f"for comparison, the best Dice with nothing removed: T {best_dice['T_ALL']:.0f} N {best_dice['N_ALL']}: {best_dice['a_dice']:.4f} (cost {best_dice['cost']:.4f})")


def fit_svc() -> None:
    """Three steps by the cost of log.md: the choice of the thick vessels (terms of place and length of their centre lines, against the
    graders' own centre lines of thick), then the pixels of thick (found pixels, fraction, width classes), then the capillary lines."""
    pictures = svc_pictures("train")
    start = time.time()
    graders_len = float(np.mean([lm.line_measures(d["centre_of_thick"], d["valid"])["length_mm_per_mm2"] for d in pictures]))
    stage1 = []
    for z_hi, drop, least in itertools.product((1.125, 1.25, 1.375, 1.5, 1.625, 1.75), (0.0, 0.125, 0.25, 0.5, 0.75), (0, 8, 16, 32)):
        p = dict(Z_HI=z_hi, Z_LO=z_hi - drop, L_THICK=least)
        found, length, precision, components = [], [], [], []
        for d in pictures:
            lines = gr.marked_pixels(d["f"], R.pick_thick(d["f"], p)) & d["valid"]
            found.append(gr.found_share(d["centre_of_thick"], lines, HAND_REACH))
            precision.append(gr.found_share(lines, d["centre_of_thick"], HAND_REACH) if lines.any() else np.nan)
            length.append(lm.line_measures(lines, d["valid"])["length_mm_per_mm2"])
            components.append(ndi.label(lines, structure=np.ones((3, 3), bool))[1])
        miss, ln = 1.0 - float(np.mean(found)), abs(np.log(np.mean(length) / graders_len))
        stage1.append(dict(p, cost=miss + ln, miss=miss, length_term=ln, L=float(np.mean(length)), L_graders=graders_len, precision=float(np.nanmean(precision)), connected_lines=float(np.mean(components))))
    stage1.sort(key=lambda row: row["cost"])
    print(f"stage 1 ({time.time() - start:.0f} s): the graders' centre lines of thick: {graders_len:.2f} mm/mm2", flush=True)
    for row in stage1[:8]:
        print(f"  Z_HI {row['Z_HI']:.3f} Z_LO {row['Z_LO']:.3f} L {row['L_THICK']}: cost {row['cost']:.4f} = miss {row['miss']:.3f} + length {row['length_term']:.3f} (L {row['L']:.2f}); precision {row['precision']:.3f}; "
              f"connected lines {row['connected_lines']:.0f}")
    best = {k: stage1[0][k] for k in ("Z_HI", "Z_LO", "L_THICK")}
    # step 2: the pixels of thick
    graders = mean_rows([pixel_terms(d["thick"], d["thick"], d["valid"]) for d in pictures])
    picks = [R.pick_thick(d["f"], best) for d in pictures]
    centres = [gr.marked_pixels(d["f"], pick) for d, pick in zip(pictures, picks)]
    stage2 = []
    for sigma, reach, level in itertools.product((0.0, 0.5), (1.5, 2.0, 2.25, 2.85), (0.0, 0.2, 0.4, 0.6)):
        p = dict(best, SIGMA_THICK=sigma, REACH_THICK=reach, LEVEL_THICK=level)
        m = mean_rows([pixel_terms(R.bright_beside(d["img"], d["f"], c, p), d["thick"], d["valid"]) for d, c in zip(pictures, centres)])
        c = cost_of(m, graders, True)
        stage2.append(dict(SIGMA_THICK=sigma, REACH_THICK=reach, LEVEL_THICK=level, cost=c["miss"] + c["fraction"] + c["width"], miss=c["miss"], fraction=c["fraction"], width=c["width"], found=m["found"],
                           precision=m["precision"], F=m["F"], dice=m["dice"], width_px=m["width_px"], shares=[m["share_1_to_2_px"], m["share_3_to_4_px"], m["share_5_px_or_more"]]))
    stage2.sort(key=lambda row: row["cost"])
    print(f"step 2 ({time.time() - start:.0f} s): graders F {graders['F']:.4f}, shares {graders['share_1_to_2_px']:.3f}/{graders['share_3_to_4_px']:.3f}/{graders['share_5_px_or_more']:.3f}, width {graders['width_px']:.2f}", flush=True)
    for row in stage2[:6]:
        print(f"  SIGMA {row['SIGMA_THICK']} REACH {row['REACH_THICK']} LEVEL {row['LEVEL_THICK']}: cost {row['cost']:.4f} = miss {row['miss']:.3f} + F {row['fraction']:.3f} + W {row['width']:.3f} | found {row['found']:.3f} "
              f"precision {row['precision']:.3f} F {row['F']:.4f} dice {row['dice']:.3f} width {row['width_px']:.2f} shares {row['shares'][0]:.2f}/{row['shares'][1]:.2f}/{row['shares'][2]:.2f}")
    best.update({k: stage2[0][k] for k in ("SIGMA_THICK", "REACH_THICK", "LEVEL_THICK")})
    # step 3: the capillary lines
    masks = [R.bright_beside(d["img"], d["f"], c, best) for d, c in zip(pictures, centres)]
    graders_thin = mean_rows([dict(line_terms(d["thin"], d["thin"], d["valid"]), on_thick=float((d["thin"] & d["thick"]).sum() / max(d["thin"].sum(), 1)),
                                   connected_lines=float(ndi.label(d["thin"], structure=np.ones((3, 3), bool))[1])) for d in pictures])
    stage3 = []
    for s_thin, least in itertools.product((0.75, 1.0, 1.25, 1.5, 1.75, 2.0, 2.5), (0, 4, 8, 12, 16, 24, 32)):
        p = dict(best, S_THIN=s_thin, L_THIN=least)
        rows = []
        for d, mask, pick in zip(pictures, masks, picks):
            f = d["f"]
            lines = gr.centre_lines(f, pick | R.pick_capillaries(f, p, pick)) & d["valid"]
            rows.append(dict(line_terms(lines, d["thin"], d["valid"]), on_thick=float((lines & mask).sum() / max(lines.sum(), 1)), connected_lines=float(ndi.label(lines, structure=np.ones((3, 3), bool))[1])))
        m = mean_rows(rows)
        c = cost_of(m, graders_thin, False, abs(m["on_thick"] - graders_thin["on_thick"]))
        stage3.append(dict(S_THIN=s_thin, L_THIN=least, **c, found=m["found"], precision=m["precision"], L=m["L"], on_thick=m["on_thick"], cl_f1_at_3=m["cl_f1_at_3"], connected_lines=m["connected_lines"]))
    stage3.sort(key=lambda row: row["cost"])
    print(f"step 3 ({time.time() - start:.0f} s): graders' lines {graders_thin['L']:.2f} mm/mm2, on thick {graders_thin['on_thick']:.3f}, connected lines per picture {graders_thin['connected_lines']:.0f}", flush=True)
    for row in stage3[:8]:
        print(f"  S_THIN {row['S_THIN']:.2f} L_THIN {row['L_THIN']}: cost {row['cost']:.4f} = miss {row['miss']:.3f} + length {row['length']:.3f} + class {row.get('class', 0):.3f} | found {row['found']:.3f} "
              f"precision {row['precision']:.3f} L {row['L']:.2f} on thick {row['on_thick']:.3f} cl-F1@3 {row['cl_f1_at_3']:.3f} connected lines {row['connected_lines']:.0f}")
    best.update(S_THIN=stage3[0]["S_THIN"], L_THIN=stage3[0]["L_THIN"])
    (g.OUT / "fit_svc.json").write_text(json.dumps(dict(best=best, step1_choice_of_thick=stage1, step2_pixels_of_thick=stage2, step3_capillary_lines=stage3, graders_thick=graders, graders_thin=graders_thin), indent=1))
    print("best:", best)


def fit_deep() -> None:
    """One step by the cost of log.md (reading (a): nothing removed): miss + length. 80 combinations."""
    pictures = deep_pictures("train")
    start = time.time()
    graders_len = float(np.mean([lm.line_measures(d["lines"], d["valid"])["length_mm_per_mm2"] for d in pictures]))
    table = []
    for d_ring, s_deep, least in itertools.product((16.0, 19.0, 22.0, 25.0, 28.0), (1.0, 1.25, 1.5, 1.75), (0, 8, 16, 32)):
        p = dict(D_RING=d_ring, S_DEEP=s_deep, L_DEEP=least)
        rows = []
        for d in pictures:
            lines = gr.centre_lines(d["f"], R.pick_deep(d["f"], d["zone"], p)) & d["valid"]
            rows.append(dict(line_terms(lines, d["lines"], d["valid"]), connected_lines=float(ndi.label(lines, structure=np.ones((3, 3), bool))[1])))
        m = mean_rows(rows)
        miss, ln = 1.0 - m["found"], abs(np.log(max(m["L"], 1e-9) / graders_len))
        table.append(dict(p, cost=miss + ln, miss=miss, length=ln, found=m["found"], precision=m["precision"], L=m["L"], cl_f1_at_3=m["cl_f1_at_3"], connected_lines=m["connected_lines"], L_graders=graders_len))
    table.sort(key=lambda row: row["cost"])
    graders_lines = float(np.mean([ndi.label(d["lines"], structure=np.ones((3, 3), bool))[1] for d in pictures]))
    (g.OUT / "fit_deep.json").write_text(json.dumps(dict(graders=dict(L=graders_len, connected_lines=graders_lines), rows=table), indent=1))
    print(f"deep ({time.time() - start:.0f} s): graders {graders_len:.3f} mm/mm2 in {graders_lines:.1f} connected lines; zone found in {np.mean([d['zone']['found'] for d in pictures]):.2f} of the pictures")
    for row in table[:10]:
        print(f"  D_RING {row['D_RING']:.0f} S_DEEP {row['S_DEEP']:.2f} L_DEEP {row['L_DEEP']}: cost {row['cost']:.4f} = miss {row['miss']:.3f} + length {row['length']:.3f} | found {row['found']:.3f} precision {row['precision']:.3f} "
              f"L {row['L']:.3f} cl-F1@3 {row['cl_f1_at_3']:.3f} connected lines {row['connected_lines']:.0f}")


# ----------------------------------------------------------------------------- large2, taken over


def read_large(part: str, every: int = 1) -> dict:
    rows_pad, rows_plain, rows_b, rows_g = [], [], [], []
    start = time.time()
    samples = load("octa500_3m", part)[::every]
    for s in samples:
        img, label = 255.0 * s.image.astype(float), s.target
        valid = np.ones(img.shape, bool)
        found = R.large_pieces(img)
        mask, _ = R.large_mask(found)
        rows_pad.append(pixel_terms(mask, label, valid))
        plain, _ = R.rule_large(img, pad=0)
        rows_plain.append(pixel_terms(plain, label, valid))
        left, info = R.large_mask(found, truth=label)
        rows_b.append(dict(pixel_terms(left, label, valid), removed_pieces_share=info["removed_by_truth"] / max(info["marked"] + info["removed_by_truth"], 1)))
        rows_g.append(pixel_terms(label, label, valid))
    a, plain, b, gm = mean_rows(rows_pad), mean_rows(rows_plain), mean_rows(rows_b), mean_rows(rows_g)
    return dict(pictures=len(rows_g), eyes=[s.sid for s in samples], seconds=round(time.time() - start), graders=gm, nothing_removed=dict(a, **cost_of(a, gm, True)),
                as_the_set_maker_ran_it_without_the_border=dict(plain, **cost_of(plain, gm, True)), label_as_truth=dict(b, **cost_of(b, gm, True)))


# ----------------------------------------------------------------------------- reading the frozen rules


def read(part: str) -> None:
    path = g.OUT / f"rules_{part}.json"
    if part == "val" and path.exists():
        raise SystemExit("the validation part has been read once (out/rules_val.json); it is not read again")
    p = R.params()
    out = dict(part=part, parameters=p, all=read_all(p, part), svc=read_svc(p, part), deep=read_deep(p, part))
    path.write_text(json.dumps(out, indent=1))
    show(out)


def show(out: dict) -> None:
    a = out["all"]
    for reading in ("nothing_removed", "label_as_truth"):
        r, gm = a[reading], a["graders"]
        print(f"all   {reading:15s}: found {r['found']:.3f} precision {r['precision']:.3f} Dice {r['dice']:.3f} | F {r['F']:.3f} (graders {gm['F']:.3f}) L {r['L']:.1f} ({gm['L']:.1f}) width {r['width_px']:.2f} ({gm['width_px']:.2f}) "
              f"shares {r['share_1_to_2_px']:.2f}/{r['share_3_to_4_px']:.2f}/{r['share_5_px_or_more']:.3f} ({gm['share_1_to_2_px']:.2f}/{gm['share_3_to_4_px']:.2f}/{gm['share_5_px_or_more']:.3f}) cost {r['cost']:.3f}")
    s = out["svc"]
    for reading in ("nothing_removed", "label_as_truth"):
        r, gm = s[reading]["thick"], s["graders"]["thick"]
        print(f"thick {reading:15s}: found {r['found']:.3f} precision {r['precision']:.3f} Dice {r['dice']:.3f} | F {r['F']:.3f} ({gm['F']:.3f}) L {r['L']:.2f} ({gm['L']:.2f}) width {r['width_px']:.2f} ({gm['width_px']:.2f}) "
              f"shares {r['share_1_to_2_px']:.2f}/{r['share_3_to_4_px']:.2f}/{r['share_5_px_or_more']:.3f} ({gm['share_1_to_2_px']:.2f}/{gm['share_3_to_4_px']:.2f}/{gm['share_5_px_or_more']:.3f}) cost {r['cost']:.3f}")
        r, gm = s[reading]["thin"], s["graders"]["thin"]
        print(f"thin  {reading:15s}: found {r['found']:.3f} precision {r['precision']:.3f} cl-F1@3 {r['cl_f1_at_3']:.3f} | L {r['L']:.2f} ({gm['L']:.2f}) on thick {r['on_thick']:.3f} ({gm['on_thick']:.3f}) cost {r['cost']:.3f}")
        r = s[reading]["thick_or_thin"]
        print(f"thick or thin {reading:15s}: Dice {r['dice']:.3f} F {r['F']:.3f}" + (f" ({r['F_graders']:.3f})" if "F_graders" in r else ""))
    d = out["deep"]
    for reading in ("nothing_removed", "label_as_truth"):
        r, gm = d[reading], d["graders"]
        print(f"deep  {reading:15s}: found {r['found']:.3f} precision {r['precision']:.3f} cl-F1@3 {r['cl_f1_at_3']:.3f} | L {r['L']:.3f} ({gm['L']:.3f}) grown F {r['grown_F']:.4f} ({gm['grown_F']:.4f}) cost {r['cost']:.3f}; zone found {d['zone_found']:.2f}")


def large(part: str) -> None:
    path = g.OUT / f"large2_{part}.json"
    if part == "val" and path.exists():
        raise SystemExit("the validation part has been read once (out/large2_val.json); it is not read again")
    out = read_large(part, every=4 if part == "train" else 1)  # training part: every fourth eye (35 of 140); the set maker's own run holds all 140
    path.write_text(json.dumps(out, indent=1))
    gm = out["graders"]
    for reading in ("nothing_removed", "as_the_set_maker_ran_it_without_the_border", "label_as_truth"):
        r = out[reading]
        print(f"large {reading:42s}: found {r['found']:.3f} precision {r['precision']:.3f} Dice {r['dice']:.3f} | F {r['F']:.4f} ({gm['F']:.4f}) L {r['L']:.2f} ({gm['L']:.2f}) width {r['width_px']:.2f} ({gm['width_px']:.2f}) "
              f"shares {r['share_1_to_2_px']:.2f}/{r['share_3_to_4_px']:.2f}/{r['share_5_px_or_more']:.3f} ({gm['share_1_to_2_px']:.2f}/{gm['share_3_to_4_px']:.2f}/{gm['share_5_px_or_more']:.3f}) cost {r['cost']:.3f}")
    print(out["pictures"], "pictures,", out["seconds"], "s")


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "fit":
        {"all": fit_all, "svc": fit_svc, "deep": fit_deep}[sys.argv[2]]()
    elif mode == "read":
        read(sys.argv[2])
    elif mode == "large":
        large(sys.argv[2])
    else:
        raise SystemExit(__doc__)
