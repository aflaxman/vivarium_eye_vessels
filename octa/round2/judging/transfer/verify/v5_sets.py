"""Task 4: the 26 sets as they are on disk, by my own reading of the files.

    eval/venv/bin/python -I v5_sets.py        -> out/v5_sets.json

A  the split: 96 names per set, the acquisitions of every eye, the last tenth of the sorted names (what the harness
   takes for the threshold), the eyes on each side;
B  are the validation eyes eyes of their own? Every label of a validation eye against every label of a training eye, as
   it is and mirrored (Dice), and every validation picture against every training picture (correlation);
C  do the labels lie on their pictures? Per picture and label: the mean standardised grey under the label where it is,
   against the label moved by up to 2 px in every direction (24 shifts), mirrored left to right, turned upside down, and
   laid on the picture of the next eye;
D  what is the same between sets that the report compares: pictures of _inner_large2 against _inner; labels/large of the
   two forms, of the two slabs and of the four designs;
E  per set and label policy: the share of pixels of the training target on the 87 training pictures and on the 9
   validation pictures, and the grey of the pictures;
F  the second rule: which real eyes its stored measurements hold, their labelled fraction against my own reading of the
   real training labels, and the rule's two numbers made again from those stored measurements.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mylib as L  # noqa: E402

DESIGNS = ("units", "lobules", "sprouts", "fitted")
LABELS = {"svc": ("all", "large", "thick", "thin"), "inner": ("large",), "inner_large2": ("large",), "dvc": ("thin",)}
POLICIES = {"svc": ("all", "large", "thick_thin"), "inner": ("large",), "inner_large2": ("large",), "dvc": ("thin",)}


def slab_of(name: str) -> str:
    return "_".join(name.split("_")[3:])


def dice(a, b) -> float:
    s = int(a.sum()) + int(b.sum())
    return 1.0 if s == 0 else 2.0 * int((a & b).sum()) / s


def zscore(im: np.ndarray) -> np.ndarray:
    im = im.astype(np.float64)
    return (im - im.mean()) / (im.std() + 1e-12)


def under(z: np.ndarray, lab: np.ndarray) -> float:
    c = slice(4, -4)
    m = lab[c, c]
    return float(z[c, c][m].mean()) if m.any() else float("nan")


def shifted(lab: np.ndarray, dy: int, dx: int) -> np.ndarray:
    return np.roll(np.roll(lab, dy, axis=0), dx, axis=1)


def main() -> int:
    out: dict = {}
    sets = sorted(p.name for p in L.SETS.iterdir() if p.is_dir() and p.name.startswith("r2_"))
    out["n_sets"] = len(sets)
    cache_img: dict = {}
    cache_lab: dict = {}

    def img(s: str, n: str) -> np.ndarray:
        k = (s, n)
        if k not in cache_img:
            cache_img[k] = L.read8(L.SETS / s / "images" / f"{n}.png")
        return cache_img[k]

    def lab(s: str, folder: str, n: str) -> np.ndarray:
        k = (s, folder, n)
        if k not in cache_lab:
            cache_lab[k] = L.sim_label(L.SETS / s / "labels" / folder / f"{n}.png")
        return cache_lab[k]

    # ---- A
    A = {}
    for s in sets:
        names = L.sim_names(L.SETS / s)
        tr, va = L.sim_split(L.SETS / s)
        per_eye: dict = {}
        for n in names:
            per_eye.setdefault(n.split("_")[0], []).append(n.split("_")[1])
        A[s] = {"pictures": len(names), "eyes": len(per_eye), "acquisitions_other_than_four": {e: v for e, v in per_eye.items() if len(v) != 4},
                "validation_names": va, "validation_eyes": sorted({n.split("_")[0] for n in va}), "training_eyes": len({n.split("_")[0] for n in tr}),
                "eyes_on_both_sides": sorted({n.split("_")[0] for n in va} & {n.split("_")[0] for n in tr}),
                "label_folders": sorted(p.name for p in (L.SETS / s / "labels").iterdir()),
                "labels_per_folder": sorted({len(list(p.glob("*.png"))) for p in (L.SETS / s / "labels").iterdir()}),
                "meta_slab": json.loads((L.SETS / s / "meta.json").read_text())["slab"]}
    out["A_split"] = A
    out["A_summary"] = {"sets_with_96_pictures": sum(1 for a in A.values() if a["pictures"] == 96), "validation_eyes": sorted({tuple(a["validation_eyes"]) for a in A.values()}),
                        "sets_with_an_eye_on_both_sides": [s for s, a in A.items() if a["eyes_on_both_sides"]],
                        "same_names_in_every_set": len({tuple(L.sim_names(L.SETS / s)) for s in sets}) == 1,
                        "eyes_with_other_than_four_acquisitions": sorted({json.dumps(a["acquisitions_other_than_four"], sort_keys=True) for a in A.values()})}
    names = L.sim_names(L.SETS / sets[0])
    tr, va = L.sim_split(L.SETS / sets[0])
    eyes = sorted({n.split("_")[0] for n in names})
    first = {e: next(n for n in names if n.startswith(e + "_")) for e in eyes}  # acquisition 0 of every eye
    val_eyes = sorted({n.split("_")[0] for n in va})
    tr_eyes = [e for e in eyes if e not in val_eyes]

    # ---- B: validation eyes against training eyes
    B = {}
    for s in sets:
        row = {}
        for folder in LABELS[slab_of(s)]:
            # the label does not depend on the acquisition (checked here: every acquisition of an eye carries the same label)
            same = all(np.array_equal(lab(s, folder, n), lab(s, folder, first[n.split("_")[0]])) for n in names)
            best = 0.0
            for ve in val_eyes:
                a = lab(s, folder, first[ve])
                for te in tr_eyes:
                    b = lab(s, folder, first[te])
                    best = max(best, dice(a, b), dice(a, b[:, ::-1]))
            between_val = dice(lab(s, folder, first[val_eyes[0]]), lab(s, folder, first[val_eyes[1]]))
            row[folder] = {"one_label_per_eye": bool(same), "largest_dice_of_a_validation_label_with_a_training_label_or_its_mirror": best,
                           "dice_of_the_two_validation_eyes": between_val}
        zv = [zscore(img(s, n)) for n in va]
        best_c, same_eye = -1.0, []
        for n in tr:
            zt = zscore(img(s, n))
            for z in zv:
                best_c = max(best_c, float((z * zt).mean()), float((z * zt[:, ::-1]).mean()))
        for i in range(len(va)):
            for j in range(i + 1, len(va)):
                if va[i].split("_")[0] == va[j].split("_")[0]:
                    same_eye.append(float((zv[i] * zv[j]).mean()))
        row["pictures"] = {"largest_correlation_of_a_validation_picture_with_a_training_picture_or_its_mirror": best_c,
                           "correlation_of_two_acquisitions_of_one_validation_eye_mean": float(np.mean(same_eye)), "smallest": float(min(same_eye))}
        B[s] = row
    out["B_validation_eyes"] = B

    # ---- C: registration
    C = {}
    shifts = [(dy, dx) for dy in range(-2, 3) for dx in range(-2, 3) if (dy, dx) != (0, 0)]
    for s in sets:
        for folder in LABELS[slab_of(s)]:
            fails_shift, fails_lr, fails_ud, fails_next, margins, nxt, own_vals = 0, 0, 0, 0, [], [], []
            worst = None
            for i, n in enumerate(names):
                z = zscore(img(s, n))
                la = lab(s, folder, n)
                own = under(z, la)
                best_other = max(under(z, shifted(la, dy, dx)) for dy, dx in shifts)
                one_px = max(under(z, shifted(la, dy, dx)) for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)))
                if not own > best_other:
                    fails_shift += 1
                    worst = n
                margins.append(own - one_px)
                fails_lr += not own > under(z, la[:, ::-1])
                fails_ud += not own > under(z, la[::-1])
                e = n.split("_")[0]
                other = first[eyes[(eyes.index(e) + 1) % len(eyes)]]
                on_next = under(zscore(img(s, other)), la)
                nxt.append(on_next)
                own_vals.append(own)
                fails_next += not own > on_next
            C[f"{s}|{folder}"] = {"pictures": len(names), "empty_labels": int(sum(1 for n in names if not lab(s, folder, n).any())),
                                  "label_not_best_where_it_is_among_24_shifts": fails_shift, "example": worst, "mirrored_fits_as_well": int(fails_lr), "upside_down_fits_as_well": int(fails_ud),
                                  "next_eye_fits_as_well": int(fails_next), "grey_under_label_sd": float(np.mean(own_vals)), "under_label_on_next_eye_sd": float(np.mean(nxt)),
                                  "smallest_margin_over_a_shift_of_one_pixel_sd": float(min(margins)), "mean_margin_over_a_shift_of_one_pixel_sd": float(np.mean(margins))}
    out["C_registration"] = C
    out["C_summary"] = {"labels": int(sum(c["pictures"] for c in C.values())), "empty": int(sum(c["empty_labels"] for c in C.values())),
                        "not_best_where_it_is": int(sum(c["label_not_best_where_it_is_among_24_shifts"] for c in C.values())),
                        "mirrored_fits_as_well": int(sum(c["mirrored_fits_as_well"] for c in C.values())), "upside_down_fits_as_well": int(sum(c["upside_down_fits_as_well"] for c in C.values())),
                        "next_eye_fits_as_well": int(sum(c["next_eye_fits_as_well"] for c in C.values())),
                        "sets_and_labels_with_a_failure": sorted(k for k, c in C.items() if c["label_not_best_where_it_is_among_24_shifts"] or c["mirrored_fits_as_well"] or c["next_eye_fits_as_well"])}
    # a deep label on the superficial and on the inner picture of the same name; a superficial capillary label on the deep picture
    X = {}
    for d in DESIGNS:
        for form in ("loss", "all"):
            sv, inn, dv = f"r2_{d}_{form}_svc", f"r2_{d}_{form}_inner", f"r2_{d}_{form}_dvc"
            r = {"deep_lines_on": {"dvc": [], "inner": [], "svc": []}, "superficial_thin_off_thick_on": {"svc": [], "inner": [], "dvc": []}, "large_on": {"svc": [], "inner": [], "dvc": []}}
            for n in first.values():
                deep = lab(dv, "thin", n)
                cap = lab(sv, "thin", n) & ~lab(sv, "thick", n)
                big = lab(inn, "large", n)
                for key, s in (("dvc", dv), ("inner", inn), ("svc", sv)):
                    z = zscore(img(s, n))
                    r["deep_lines_on"][key].append(under(z, deep & ~L.grow3(L.grow3(lab(sv, "thick", n)))))
                    r["superficial_thin_off_thick_on"][key].append(under(z, cap))
                    r["large_on"][key].append(under(z, big))
            X[f"{d}_{form}"] = {k: {kk: float(np.nanmean(vv)) for kk, vv in v.items()} for k, v in r.items()}
    out["C_labels_across_slabs_grey_sd"] = X

    # ---- D: what is the same between sets
    D = {"large2_pictures_are_the_inner_pictures": {}, "large_label_of_the_two_forms": {}, "large_label_inner_against_svc": {}, "large_label_between_designs_dice": {}, "large2_against_large": {}}
    for d in ("units", "sprouts"):
        a, b = f"r2_{d}_loss_inner_large2", f"r2_{d}_loss_inner"
        D["large2_pictures_are_the_inner_pictures"][d] = {"files_identical": sum(1 for n in names if (L.SETS / a / "images" / f"{n}.png").read_bytes() == (L.SETS / b / "images" / f"{n}.png").read_bytes()), "of": len(names)}
        dd = [dice(lab(a, "large", first[e]), lab(b, "large", first[e])) for e in eyes]
        fa = [float(lab(a, "large", first[e]).mean()) for e in eyes]
        fb = [float(lab(b, "large", first[e]).mean()) for e in eyes]
        contained = [float((lab(b, "large", first[e]) & ~lab(a, "large", first[e])).sum()) / float(lab(b, "large", first[e]).sum()) for e in eyes]
        D["large2_against_large"][d] = {"dice_mean_over_eyes": float(np.mean(dd)), "fraction_large2_mean_over_eyes": float(np.mean(fa)), "fraction_large_mean_over_eyes": float(np.mean(fb)),
                                        "share_of_the_pilot_label_outside_the_second": float(np.mean(contained)),
                                        "fraction_large2_validation_eyes": float(np.mean([float(lab(a, "large", first[e]).mean()) for e in val_eyes])),
                                        "fraction_large_validation_eyes": float(np.mean([float(lab(b, "large", first[e]).mean()) for e in val_eyes]))}
    for d in DESIGNS:
        for slab in ("inner", "svc"):
            a, b = f"r2_{d}_loss_{slab}", f"r2_{d}_all_{slab}"
            D["large_label_of_the_two_forms"][f"{d}_{slab}"] = {"labels_identical": sum(1 for n in names if np.array_equal(lab(a, "large", n), lab(b, "large", n))), "of": len(names),
                                                               "pixels_that_differ_mean": float(np.mean([(lab(a, "large", first[e]) != lab(b, "large", first[e])).sum() for e in eyes]))}
        for form in ("loss", "all"):
            a, b = f"r2_{d}_{form}_inner", f"r2_{d}_{form}_svc"
            diff = [int((lab(a, "large", first[e]) != lab(b, "large", first[e])).sum()) for e in eyes]
            D["large_label_inner_against_svc"][f"{d}_{form}"] = {"eyes_identical": sum(1 for x in diff if x == 0), "of": len(eyes), "pixels_that_differ_mean": float(np.mean(diff)), "largest": int(max(diff)),
                                                                "fraction_inner": float(np.mean([lab(a, "large", first[e]).mean() for e in eyes])), "fraction_svc": float(np.mean([lab(b, "large", first[e]).mean() for e in eyes])),
                                                                "dice_mean": float(np.mean([dice(lab(a, "large", first[e]), lab(b, "large", first[e])) for e in eyes]))}
    for i, a in enumerate(DESIGNS):
        for b in DESIGNS[i + 1:]:
            D["large_label_between_designs_dice"][f"{a}|{b}"] = {"inner_loss": float(np.mean([dice(lab(f"r2_{a}_loss_inner", "large", first[e]), lab(f"r2_{b}_loss_inner", "large", first[e])) for e in eyes])),
                                                                 "eyes_identical": sum(1 for e in eyes if np.array_equal(lab(f"r2_{a}_loss_inner", "large", first[e]), lab(f"r2_{b}_loss_inner", "large", first[e])))}
    # the labels of the superficial sets in the two forms (Q3 on Giarratano and on ROSE-1 superficial compares them)
    D["svc_labels_of_the_two_forms"] = {}
    for d in DESIGNS:
        a, b = f"r2_{d}_all_svc", f"r2_{d}_loss_svc"
        row = {}
        for folder in ("all", "thick", "thin"):
            row[folder] = {"dice_mean_over_eyes": float(np.mean([dice(lab(a, folder, first[e]), lab(b, folder, first[e])) for e in eyes])),
                           "eyes_identical": sum(1 for e in eyes if np.array_equal(lab(a, folder, first[e]), lab(b, folder, first[e]))),
                           "fraction_all_form": float(np.mean([lab(a, folder, first[e]).mean() for e in eyes])), "fraction_loss_form": float(np.mean([lab(b, folder, first[e]).mean() for e in eyes]))}
        tt = lambda s, e: lab(s, "thick", first[e]) | lab(s, "thin", first[e])  # noqa: E731
        row["thick_or_thin"] = {"dice_mean_over_eyes": float(np.mean([dice(tt(a, e), tt(b, e)) for e in eyes])),
                                "fraction_all_form": float(np.mean([tt(a, e).mean() for e in eyes])), "fraction_loss_form": float(np.mean([tt(b, e).mean() for e in eyes]))}
        D["svc_labels_of_the_two_forms"][d] = row
    # the labels of the four designs on the superficial sets (Q2 on Giarratano and on ROSE-1 superficial compares them)
    D["svc_labels_between_designs_dice"] = {}
    for i, a in enumerate(DESIGNS):
        for b in DESIGNS[i + 1:]:
            D["svc_labels_between_designs_dice"][f"{a}|{b}"] = {folder: float(np.mean([dice(lab(f"r2_{a}_loss_svc", folder, first[e]), lab(f"r2_{b}_loss_svc", folder, first[e])) for e in eyes]))
                                                                for folder in ("all", "thick", "thin", "large")}
    out["D_same_between_sets"] = D

    # ---- E: label fractions and grey per set
    E = {}
    for s in sets:
        row: dict = {"pictures": len(names)}
        for policy in POLICIES[slab_of(s)]:
            def target(n: str) -> np.ndarray:
                if policy == "thick_thin":
                    return lab(s, "thick", n) | lab(s, "thin", n)
                if policy == "thin":
                    return L.grow3(lab(s, "thin", n))
                return lab(s, policy, n)
            row[policy] = {"train": float(np.mean([target(n).mean() for n in tr])), "val": float(np.mean([target(n).mean() for n in va])),
                           "per_eye_sd": float(np.std([target(first[e]).mean() for e in eyes], ddof=1)),
                           "per_eye": {e: float(target(first[e]).mean()) for e in eyes}}
        g = np.array([[img(s, n).mean(), np.median(img(s, n)), img(s, n).std(), len(np.unique(img(s, n)))] for n in tr])
        gv = np.array([[img(s, n).mean(), np.median(img(s, n)), img(s, n).std()] for n in va])
        row["grey_train"] = {"mean": float(g[:, 0].mean()), "median": float(np.median(g[:, 1])), "sd": float(g[:, 2].mean()), "levels": float(np.median(g[:, 3]))}
        row["grey_val"] = {"mean": float(gv[:, 0].mean()), "median": float(np.median(gv[:, 1])), "sd": float(gv[:, 2].mean())}
        E[s] = row
    out["E_sets"] = E

    # ---- F: the second rule
    F: dict = {}
    d = np.load(L.SETS / "work" / "large2" / "real_pieces.npz")
    sid = d["eye_sid"].astype(int)
    F["eyes_in_the_stored_measurements"] = {"n": int(len(sid)), "first": int(sid.min()), "last": int(sid.max()), "exactly_10301_to_10440": sid.tolist() == list(range(10301, 10441)),
                                            "piece_eye_indices_within": [int(d["picture_eye"].min()), int(d["picture_eye"].max()), int(d["label_eye"].min()), int(d["label_eye"].max())]}
    real = {p.sid: p for p in L.real_dev("octa500_3m") if p.part == "train"}
    mine = np.array([real[str(i)].target.mean() for i in sid])
    F["labelled_fraction_against_my_reading"] = {"largest_difference": float(np.abs(mine - d["eye_label_fraction"]).max()), "mean_mine": float(mine.mean())}
    F["picture_mean_against_my_reading"] = float(np.abs(np.array([255.0 * real[str(i)].image.mean() for i in sid]) - d["eye_mean"]).max())
    e = d["picture_eye"].astype(int)
    z = (d["picture_grey"] - d["eye_mean"][e]) / d["eye_sd"][e]
    y = (d["picture_marked_share"] >= 0.5).astype(float)
    w = d["picture_pixels"].astype(float)
    ok = np.isfinite(z)

    def logistic(zv, yv, wv):
        b0, b1 = 0.0, 1.0
        for _ in range(200):
            p = 1.0 / (1.0 + np.exp(-(b0 + b1 * zv)))
            g0, g1 = np.sum(wv * (yv - p)), np.sum(wv * (yv - p) * zv)
            h = wv * p * (1 - p)
            h00, h01, h11 = np.sum(h), np.sum(h * zv), np.sum(h * zv * zv)
            det = h00 * h11 - h01 * h01
            s0, s1 = (h11 * g0 - h01 * g1) / det, (h00 * g1 - h01 * g0) / det
            b0, b1 = b0 + s0, b1 + s1
            if abs(s0) + abs(s1) < 1e-12:
                break
        return -b0 / b1, np.log(3.0) * 2 / b1

    hp_w, band_w = logistic(z[ok], y[ok], w[ok])
    hp_u, band_u = logistic(z[ok], y[ok], np.ones(ok.sum()))
    F["number_1_made_again"] = {"half_point_weighted_by_length": float(hp_w), "quarter_to_three_quarters": float(band_w), "half_point_unweighted": float(hp_u),
                                "marked_share_of_length": float((w[ok] * y[ok]).sum() / w[ok].sum()), "pieces": int(ok.sum())}
    lw, ls = d["label_width_um"], d["label_stroke_px"]
    okl = np.isfinite(lw) & np.isfinite(ls)
    F["number_2_made_again"] = {"median_of_apparent_width_px_minus_stroke_px": float(np.median(lw[okl] / (3000.0 / 304.0) - ls[okl])), "pieces": int(okl.sum()),
                                "weighted_by_length": float(np.median(np.repeat(lw[okl] / (3000.0 / 304.0) - ls[okl], np.maximum(1, d["label_pixels"][okl].astype(int)))))}
    rule = json.loads((L.SETS / "work" / "large2" / "rule.json").read_text())
    F["rule_json"] = {k: rule[k] for k in ("set_on", "Z_STAR", "STROKE_MARGIN_PX") if k in rule}
    F["rule_json_other_keys"] = [k for k in rule if k not in ("real", "set_on", "Z_STAR", "STROKE_MARGIN_PX")]
    out["F_second_rule"] = F

    (L.OUT / "v5_sets.json").write_text(json.dumps(out, indent=1))
    print("A", json.dumps(out["A_summary"]))
    print("B worst label dice:", max(v["largest_dice_of_a_validation_label_with_a_training_label_or_its_mirror"] for s in B.values() for k, v in s.items() if k != "pictures"),
          "worst picture correlation:", max(s["pictures"]["largest_correlation_of_a_validation_picture_with_a_training_picture_or_its_mirror"] for s in B.values()),
          "two acquisitions of one eye:", min(s["pictures"]["smallest"] for s in B.values()), "one label per eye in all:", all(v["one_label_per_eye"] for s in B.values() for k, v in s.items() if k != "pictures"))
    print("C", json.dumps(out["C_summary"]))
    print("D", json.dumps(D, indent=None)[:3000])
    print("F", json.dumps(F))
    return 0


if __name__ == "__main__":
    sys.exit(main())
