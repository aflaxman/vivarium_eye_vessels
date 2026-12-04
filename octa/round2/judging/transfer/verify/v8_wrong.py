"""Task 1, the table "What the networks get wrong on real images", made again with my own code.

    eval/venv/bin/python -I v8_wrong.py        -> out/v8_wrong.json

The three sets of the report's table (the best inner set, the worst, the best set's twin), both trainings each, on the
150 real development images of OCTA-500 (no ROSE image is opened), at two operating points: the threshold of the
record, and the threshold at which the network marks on average what the graders mark (nearest edge of a grid of 0.02
in logits, as the report's; from my own outputs). The measures follow the definitions in the report's table and in
the docstring of the colleague's code/wrong.py; they are written again here on mylib (k-d tree for "within r px").

Then every cell of the report's table is held against mine (as v1_tables.py does).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mylib as L  # noqa: E402
import v1_tables as T1  # noqa: E402

TEST = "octa500_3m"
EIGHT = np.ones((3, 3), bool)


def within(mask: np.ndarray, r: float) -> np.ndarray:
    """Pixels no farther than r from a pixel of the mask: the mask laid over itself at every offset of length r or less."""
    k = int(np.floor(r))
    p = np.pad(mask, k)
    out = np.zeros(mask.shape, bool)
    h, w = mask.shape
    for dy in range(-k, k + 1):
        for dx in range(-k, k + 1):
            if dy * dy + dx * dx <= r * r + 1e-9:
                out |= p[k + dy:k + dy + h, k + dx:k + dx + w]
    return out


def share(a, b) -> float:
    n = int(a.sum())
    return float((a & b).sum()) / n if n else float("nan")


def measures(pred: np.ndarray, pic: L.Pic, z_out: np.ndarray) -> dict:
    p, l = pred & pic.valid, pic.target & pic.valid
    g = (pic.image - pic.image.mean()) / (pic.image.std() + 1e-6)
    sp, sl = L.thin(p), L.thin(l)
    near_l, near_p = within(sl, 3.0), within(sp, 3.0)
    far_line, near_line = sp & ~near_l, sp & near_l
    missed, found = sl & ~near_p, sl & near_p
    surplus, missing = p & ~l, l & ~p
    comp, n_comp = ndi.label(p, structure=EIGHT)
    hang = np.unique(comp[near_line])
    hang = hang[hang > 0]
    o = {"marked": float(p.mean()), "labelled": float(l.mean()), "dice": L.dice_of(p, l),
         "line_marked_not_labelled": float(far_line.sum()) / max(1, int(sp.sum())), "line_labelled_missed": float(missed.sum()) / max(1, int(sl.sum())),
         "surplus_lines_hanging_on_a_found_vessel": share(far_line, np.isin(comp, hang)),
         "surplus_share_of_marks": float(surplus.sum()) / max(1, int(p.sum())), "surplus_within_2px_of_label": share(surplus, within(l, 2.0)),
         "missing_share_of_label": float(missing.sum()) / max(1, int(l.sum())), "missing_within_2px_of_mark": share(missing, within(p, 2.0)),
         "grey_found_line": float(g[found].mean()) if found.any() else float("nan"), "grey_missed_line": float(g[missed].mean()) if missed.any() else float("nan"),
         "grey_surplus_line": float(g[far_line].mean()) if far_line.any() else float("nan"), "grey_background": float(g[pic.valid & ~p & ~l].mean())}
    width = 2.0 * ndi.distance_transform_edt(l)  # the local width of the label: twice the distance to the background
    close = within(p, 1.5)  # within one pixel in the eight directions (1 and 1.41 px; the next distance is 2)
    if sl.any():
        pts_l, pts_a = np.argwhere(sl), np.argwhere(l)  # the width of the label at the nearest pixel of its centre line, for the label's own pixels
        _, idx = cKDTree(pts_l.astype(float)).query(pts_a.astype(float))
        width_here = np.zeros(l.shape)
        width_here[pts_a[:, 0], pts_a[:, 1]] = width[pts_l[idx, 0], pts_l[idx, 1]]
    else:
        width_here = width
    for name, lo, hi in (("under_3px", 0.0, 3.0), ("3_to_5px", 3.0, 5.0), ("5px_and_more", 5.0, 1e9)):
        cls = sl & (width >= lo) & (width < hi)
        o[f"label_line_{name}_found"] = share(cls, close)
        o[f"label_area_{name}_marked"] = share(l & (width_here >= lo) & (width_here < hi), p)
    h, w = l.shape
    yy, xx = np.mgrid[:h, :w]
    r = np.hypot(yy - (h - 1) / 2.0, xx - (w - 1) / 2.0) / (min(h, w) / 2.0)
    for name, lo, hi in (("inner_third", 0.0, 1 / 3), ("middle_third", 1 / 3, 2 / 3), ("outer_third_and_corners", 2 / 3, 9.0)):
        ring = (r >= lo) & (r < hi)
        o[f"missed_line_{name}"] = float((missed & ring).sum()) / max(1, int((sl & ring).sum()))
        o[f"surplus_line_{name}"] = float((far_line & ring).sum()) / max(1, int((sp & ring).sum()))
    prob = 1.0 / (1.0 + np.exp(-z_out.astype(np.float64)))
    o["missing_label_output_under_0.01"] = share(missing, prob < 0.01)
    lcomp, n_l = ndi.label(l, structure=EIGHT)
    part = np.unique(lcomp[found])
    part = part[part > 0]
    o["missed_line_on_a_label_piece_found_in_part"] = share(missed, np.isin(lcomp, part))
    o["label_pieces"], o["label_pieces_missed_whole"] = int(n_l), int(n_l) - len(part)
    o["marked_components"], o["marked_components_alone"] = int(n_comp), int(n_comp) - len(hang)
    o["stroke_marked_px"] = float(p.sum()) / max(1, int(sp.sum()))
    o["stroke_labelled_px"] = float(l.sum()) / max(1, int(sl.sum()))
    o["line_marked_over_labelled"] = float(sp.sum()) / max(1, int(sl.sum()))
    return o


ROWS = [("Dice", ["dice"]), ("marks of an image", ["marked"]), ("length of the marks' centre lines over the label's", ["line_marked_over_labelled"]),
        ("labelled centre line missed", ["line_labelled_missed"]), ("of the missed line: on a labelled piece", ["missed_line_on_a_label_piece_found_in_part"]),
        ("labelled pieces per image", ["label_pieces", "label_pieces_missed_whole"]), ("label line drawn 1 to 2 px wide", ["label_line_under_3px_found"]),
        ("label line drawn 3 to 4 px wide", ["label_line_3_to_5px_found"]), ("label line drawn 5 px and wider", ["label_line_5px_and_more_found"]),
        ("the label's AREA that is marked", ["label_area_under_3px_marked", "label_area_3_to_5px_marked", "label_area_5px_and_more_marked"]),
        ("labelled line missed in the inner", ["missed_line_inner_third", "missed_line_middle_third", "missed_line_outer_third_and_corners"]),
        ("marked centre line off the label", ["line_marked_not_labelled"]), ("of it: hanging on a marked piece", ["surplus_lines_hanging_on_a_found_vessel"]),
        ("marked line off the label in the inner", ["surplus_line_inner_third", "surplus_line_middle_third", "surplus_line_outer_third_and_corners"]),
        ("marked pieces per image", ["marked_components", "marked_components_alone"]), ("label pixels not marked; of them", ["missing_share_of_label", "missing_within_2px_of_mark"]),
        ("marked pixels outside the label", ["surplus_share_of_marks", "surplus_within_2px_of_label"]), ("stroke (area over centre-line length)", ["stroke_marked_px", "stroke_labelled_px"]),
        ("grey of the picture", ["grey_found_line", "grey_missed_line", "grey_surplus_line", "grey_background"]), ("label pixels not marked with an output under 0.01", ["missing_label_output_under_0.01"])]


def main() -> int:
    text = T1.REPORT.read_text()
    tab = [t for t in T1.parse_tables(text) if t["heading"].startswith("What the networks get wrong")]
    assert len(tab) == 1
    head = tab[0]["header"][1:]
    tags = []
    for h in head:
        t = re.findall(r"`([^`]+)`", h)[0]
        if t not in tags:
            tags.append(t)
    dev = L.real_dev(TEST)
    doc: dict = {"tags": tags, "networks": {}, "slab_trial": {}}
    # the three sets of the table with both trainings; then the two networks of the trial that the answer to Q1 cites (units, seed 0)
    for tag, seed in [(t, s) for t in tags for s in (0, 1)] + [("r2_units_loss_inner", 0), ("r2_units_loss_svc", 0)]:
        if True:
            rec = json.loads((L.RUNS_DEV / f"dev__sim__{tag}__{TEST}__unet__s{seed}.json").read_text())
            model = L.net(L.WEIGHTS / f"{tag}__{TEST}__unet__s{seed}.pt")
            zs = [L.logit_map(model, p) for p in dev]
            coarse = np.round(np.arange(-20.0, 20.0 + 1e-9, 0.02), 2)
            pooled = np.sort(np.concatenate([z.ravel() for z in zs]))
            frac = 1.0 - np.searchsorted(pooled, coarse, side="left") / pooled.size  # share of pixels with an output >= edge (every image has the same size)
            lab_frac = float(np.mean([p.target.mean() for p in dev]))
            z_lab = float(coarse[int(np.argmin(np.abs(frac - lab_frac)))])
            entry = {"tag": tag, "seed": seed, "threshold_own": rec["threshold"], "threshold_graders": L.to_prob(z_lab)}
            for point, zt in (("own", None), ("graders", z_lab)):
                rows = [measures((L.prob_of(z) >= rec["threshold"]) if zt is None else (z >= zt), p, z) for z, p in zip(zs, dev)]
                entry[point] = {k: float(np.nanmean([r[k] for r in rows])) for k in rows[0]}
            doc["networks" if tag in tags else "slab_trial"][f"{tag}__s{seed}"] = entry
            print(f"{tag} s{seed}: own Dice {entry['own']['dice']:.4f} (record {rec['summary']['dice']['mean']:.4f}), missed {entry['own']['line_labelled_missed']:.3f} (1 - cl-rec@3 of the record "
                  f"{1 - rec['summary']['cl_recall']['mean']:.3f}), off the label {entry['own']['line_marked_not_labelled']:.3f} (1 - cl-prec@3 {1 - rec['summary']['cl_precision']['mean']:.3f}); "
                  f"graders' fraction at {entry['threshold_graders']:.4f}: Dice {entry['graders']['dice']:.4f}", flush=True)

    def val(tag: str, point: str, key: str) -> float:
        return float(np.mean([n[point][key] for n in doc["networks"].values() if n["tag"] == tag]))

    tally = T1.Tally()
    name = "what the networks get wrong"
    for cells in tab[0]["rows"]:
        first = cells[0]
        if first == "threshold":
            for i, tag in enumerate(tags):
                ns = [n for n in doc["networks"].values() if n["tag"] == tag]
                tally.cell(name, "threshold", f"{tag} own", cells[1 + 2 * i], [n["threshold_own"] for n in ns])
                tally.cell(name, "threshold", f"{tag} graders", cells[2 + 2 * i], [n["threshold_graders"] for n in ns], ["t"] * len(ns))
            continue
        keys = next(k for w, k in ROWS if first.startswith(w))
        for i, tag in enumerate(tags):
            for j, point in enumerate(("own", "graders")):
                extra = [0.065] if first.startswith("marks of an image") and False else []
                tally.cell(name, first[:50], f"{tag} {point}", cells[1 + 2 * i + j], [val(tag, point, k) for k in keys] + extra)
        if first.startswith("marks of an image"):
            tally.cell(name, first[:50], "the graders mark (first cell)", first, [val(tags[0], "own", "labelled")])
    doc["comparison"] = {"tables": tally.tables, "differences": tally.diffs}
    doc["means"] = {tag: {point: {k: val(tag, point, k) for k in doc["networks"][f"{tag}__s0"][point]} for point in ("own", "graders")} for tag in tags}
    (L.OUT / "v8_wrong.json").write_text(json.dumps(doc, indent=1))
    for k, t in tally.tables.items():
        print(f"{k}: cells {t['cells']} (agree {t['cells_agree']}), numbers {t['numbers']}: A {t['A']} B {t['B']} T {t['T']} C {t['C']}")
    for d in tally.diffs:
        print("DIFF", d)
    return 0


if __name__ == "__main__":
    sys.exit(main())
