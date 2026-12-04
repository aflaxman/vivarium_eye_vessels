"""What the networks get wrong on real OCTA-500 images: numbers and sheets for chosen sets (the best and the worst inner set).

    python -I wrong.py --tags TAG[,TAG] [--seeds 0,1] [--no-sheets] [--name NAME]

For every network of the given sets on octa500_3m (weights of the harness), on the 150 real development images, at
two operating points (its own threshold; the one threshold at which it marks what the graders mark on average):

  lines     centre lines of the marks that lie more than 3 px from a labelled centre line (marked, not labelled) and
            labelled centre lines more than 3 px from a marked one (labelled, missed); of the first, the share that
            hangs on a marked component which also holds a found vessel (a vessel followed farther than the grader
            drew it, or a side branch) against marks that stand alone
  pixels    marks outside the label: within 2 px of it (a vessel drawn wider than the grader drew it) or farther
            (another vessel); label pixels not marked: within 2 px of a mark (drawn narrower) or farther (missed)
  by width  labelled centre line found (within 1 px of a mark) by the local width of the label there; and the share of the
            label's AREA that is marked, by the width of the label at the nearest pixel of its centre line
  by place  the same misses and surplus lines by distance from the centre of the image (thirds of the half side)
  strokes   area over centre-line length of the marks and of the label; length of the marks' centre lines over the label's
  by grey   the grey of the picture (in SDs of the image about its mean) on found, missed and surplus centre lines
  outputs   the network's output on missed label pixels

Readers and scores from tlib.py (the verifier's library, copied). No training, no test part, no ROSE file: this script
opens OCTA-500 images only. Output: out/<NAME>.json; sheets/<NAME>_<eye>.png and sheets/<NAME>_overview.png show OCTA-500
development images with the graders' label and the marks of the chosen networks of seed 0 (NAME is "wrong" unless
--name gives another: "wrong" is the best and the worst inner set, "wrong_slab" the trial of 16:56, an inner against
a superficial set, kept for Q1; its sheets are sheets/slab_*.png).
The eyes of the sheets were fixed before any network was looked at: every 28th eye of the development part from the
first (10301, 10329, 10357, 10385, 10413, 10441), as the maker of the sets chose his.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tlib  # noqa: E402
from rescore import EDGES, Curves, logits, to_logit, to_prob  # noqa: E402

TEST = "octa500_3m"
SHEET_EYES = ["10301", "10329", "10357", "10385", "10413", "10441"]
EIGHT = np.ones((3, 3), bool)
SHEETS = tlib.V / "sheets"


def share(a: np.ndarray, b: np.ndarray) -> float:
    n = np.count_nonzero(a)
    return float(np.count_nonzero(a & b) / n) if n else float("nan")


def grey_at(z: np.ndarray, where: np.ndarray) -> float:
    return float(z[where].mean()) if where.any() else float("nan")


def measures(pred: np.ndarray, s: tlib.S, out_logit: np.ndarray) -> dict:
    p, l = pred & s.valid, s.target & s.valid
    z = (s.image - s.image.mean()) / (s.image.std() + 1e-6)
    sp, sl = tlib.skel(p), tlib.skel(l)
    near_l, near_p = tlib.within(sl, 3.0), tlib.within(sp, 3.0)
    far_line, near_line = sp & ~near_l, sp & near_l
    missed, found = sl & ~near_p, sl & near_p
    surplus, missing = p & ~l, l & ~p
    comp, _ = ndi.label(p, structure=EIGHT)
    hang = np.unique(comp[near_line])
    hang = hang[hang > 0]
    out = {
        "marked": float(p.mean()), "labelled": float(l.mean()), "dice": tlib.dice(p, l),
        "line_marked_px": int(sp.sum()), "line_labelled_px": int(sl.sum()),
        "line_marked_not_labelled": float(far_line.sum() / max(1, sp.sum())), "line_labelled_missed": float(missed.sum() / max(1, sl.sum())),
        "surplus_lines_hanging_on_a_found_vessel": share(far_line, np.isin(comp, hang)),
        "surplus_share_of_marks": float(surplus.sum() / max(1, p.sum())), "surplus_within_2px_of_label": share(surplus, tlib.within(l, 2.0)),
        "missing_share_of_label": float(missing.sum() / max(1, l.sum())), "missing_within_2px_of_mark": share(missing, tlib.within(p, 2.0)),
        "grey_found_line": grey_at(z, found), "grey_missed_line": grey_at(z, missed), "grey_surplus_line": grey_at(z, far_line), "grey_background": grey_at(z, s.valid & ~p & ~l),
    }
    # found centre line of the label by the local width of the label (twice the distance to the background at the centre line)
    width = 2.0 * ndi.distance_transform_edt(l)
    close = ndi.binary_dilation(p, structure=EIGHT)
    # the label's AREA by the width of the label at the nearest pixel of its centre line: how much of a wide vessel's area is marked
    nearest = ndi.distance_transform_edt(~sl, return_distances=False, return_indices=True) if sl.any() else None
    width_here = width[nearest[0], nearest[1]] if nearest is not None else width
    for name, lo, hi in (("under_3px", 0.0, 3.0), ("3_to_5px", 3.0, 5.0), ("5px_and_more", 5.0, 1e9)):
        cls = sl & (width >= lo) & (width < hi)
        out[f"label_line_{name}_px"] = int(cls.sum())
        out[f"label_line_{name}_found"] = share(cls, close)
        area = l & (width_here >= lo) & (width_here < hi)
        out[f"label_area_{name}_px"] = int(area.sum())
        out[f"label_area_{name}_marked"] = share(area, p)
    # by place: distance from the centre of the image in thirds of the half side (0.5 mm steps for a 3 mm image)
    h, w = l.shape
    yy, xx = np.mgrid[:h, :w]
    r = np.hypot(yy - (h - 1) / 2.0, xx - (w - 1) / 2.0) / (min(h, w) / 2.0)
    for name, lo, hi in (("inner_third", 0.0, 1 / 3), ("middle_third", 1 / 3, 2 / 3), ("outer_third_and_corners", 2 / 3, 9.0)):
        ring = (r >= lo) & (r < hi)
        out[f"missed_line_{name}"] = float((missed & ring).sum() / max(1, (sl & ring).sum()))
        out[f"surplus_line_{name}"] = float((far_line & ring).sum() / max(1, (sp & ring).sum()))
        out[f"marked_{name}"] = float((p & ring).sum() / ring.sum())
        out[f"labelled_{name}"] = float((l & ring).sum() / ring.sum())
    prob = 1.0 / (1.0 + np.exp(-out_logit))
    out["output_on_missing_label_median"] = float(np.median(prob[missing])) if missing.any() else float("nan")
    out["missing_label_output_under_0.01"] = share(missing, prob < 0.01)
    # surplus marks as pieces: how many separate marked components touch no labelled vessel, and how long they are
    # missed centre line: on a labelled piece of which another part was found (an end or a side branch of a found
    # vessel), or on a labelled piece of which nothing was found (a vessel missed whole)
    lcomp, _ = ndi.label(l, structure=EIGHT)
    part_found = np.unique(lcomp[found])
    part_found = part_found[part_found > 0]
    out["missed_line_on_a_label_piece_found_in_part"] = share(missed, np.isin(lcomp, part_found))
    out["label_pieces"] = int(lcomp.max())
    out["label_pieces_missed_whole"] = int(lcomp.max()) - len(part_found)
    out["marked_components_alone"] = int(comp.max()) - len(hang)
    out["marked_components"] = int(comp.max())
    # strokes: area over length of centre line, of the marks and of the label; length of the marks' centre lines against the label's
    out["stroke_marked_px"] = float(p.sum() / max(1, sp.sum()))
    out["stroke_labelled_px"] = float(l.sum() / max(1, sl.sum()))
    out["line_marked_over_labelled"] = float(sp.sum() / max(1, sl.sum()))
    return out


def overlay(s: tlib.S, pred: np.ndarray) -> np.ndarray:
    """The picture dimmed, with marks: white = marked and labelled, orange = marked and not labelled, blue = labelled and not marked."""
    base = (np.clip(s.image, 0, 1) * 110).astype(np.uint8)
    rgb = np.stack([base, base, base], axis=-1)
    p, l = pred, s.target
    rgb[p & l] = (255, 255, 255)
    rgb[p & ~l] = (255, 140, 0)
    rgb[~p & l] = (40, 150, 255)
    return rgb


def panel(a: np.ndarray, scale: int) -> Image.Image:
    im = Image.fromarray(a if a.ndim == 3 else np.stack([a, a, a], axis=-1))
    return im.resize((im.width * scale, im.height * scale), Image.NEAREST)


def sheet(eye: tlib.S, shown: list[tuple[str, np.ndarray]], scale: int, title: str) -> Image.Image:
    grey = (np.clip(eye.image, 0, 1) * 255).astype(np.uint8)
    label = (eye.target * 255).astype(np.uint8)
    panels = [("real picture (OCTA-500 " + eye.sid + ")", panel(grey, scale)), ("the graders' label", panel(label, scale))] + [(n, panel(a, scale)) for n, a in shown]
    cols = 3 if len(panels) > 4 else len(panels)
    rows = (len(panels) + cols - 1) // cols
    side = eye.image.shape[0] * scale
    pad, head = 8, 18
    out = Image.new("RGB", (cols * (side + pad) + pad, rows * (side + head + pad) + pad + head), (20, 20, 20))
    d = ImageDraw.Draw(out)
    d.text((pad, 4), title, fill=(255, 255, 255))
    for i, (name, im) in enumerate(panels):
        x = pad + (i % cols) * (side + pad)
        y = head + pad + (i // cols) * (side + head + pad)
        d.text((x, y), name, fill=(230, 230, 230))
        out.paste(im, (x, y + head))
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tags", required=True)
    ap.add_argument("--seeds", default="0,1")
    ap.add_argument("--no-sheets", action="store_true")
    ap.add_argument("--name", default="wrong")
    args = ap.parse_args()
    tags = [t for t in args.tags.split(",") if t]
    seeds = [int(x) for x in args.seeds.split(",")]
    SHEETS.mkdir(parents=True, exist_ok=True)
    dev = tlib.real_dev(TEST)
    n_valid = np.array([np.count_nonzero(s.valid) for s in dev])
    n_label = np.array([np.count_nonzero(s.target & s.valid) for s in dev])
    doc: dict = {"test": TEST, "written": time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime()), "sheet_eyes": SHEET_EYES, "networks": {}, "tags": tags}
    shown: dict[str, list[tuple[str, np.ndarray]]] = {e: [] for e in SHEET_EYES}
    for tag in tags:
        for seed in seeds:
            rec_path = tlib.RUNS_DEV / f"dev__sim__{tag}__{TEST}__unet__s{seed}.json"
            weights = tlib.WEIGHTS / f"{tag}__{TEST}__unet__s{seed}.pt"
            if not rec_path.exists() or not weights.exists():
                continue
            rec = json.loads(rec_path.read_text())
            model = tlib.net(weights)
            zs = [logits(model, s) for s in dev]
            hist_all = np.zeros((len(dev), len(EDGES) + 1), np.uint32)
            hist_lab = np.zeros_like(hist_all)
            for i, (z, s) in enumerate(zip(zs, dev)):
                hist_all[i] = np.bincount(np.searchsorted(EDGES, z[s.valid], side="right"), minlength=len(EDGES) + 1)
                hist_lab[i] = np.bincount(np.searchsorted(EDGES, z[s.target & s.valid], side="right"), minlength=len(EDGES) + 1)
            c = Curves(hist_all, hist_lab, n_valid, n_label)
            z_own = to_logit(rec["threshold"])
            z_lab = float(EDGES[c.at_fraction(c.label_fraction)])
            entry: dict = {"tag": tag, "seed": seed, "threshold_own": rec["threshold"], "threshold_graders": to_prob(z_lab)}
            for point, zt in (("own", z_own), ("graders", z_lab)):
                rows = [measures(z >= zt, s, z) for z, s in zip(zs, dev)]
                entry[point] = {k: float(np.nanmean([r[k] for r in rows])) for k in rows[0]}
                entry[point]["label_line_px_by_width"] = {k: int(sum(r[f"label_line_{k}_px"] for r in rows)) for k in ("under_3px", "3_to_5px", "5px_and_more")}
                entry[point]["label_area_px_by_width"] = {k: int(sum(r[f"label_area_{k}_px"] for r in rows)) for k in ("under_3px", "3_to_5px", "5px_and_more")}
            doc["networks"][f"{tag}__s{seed}"] = entry
            print(f"{tag} s{seed}: own {entry['own']['dice']:.3f} (marks {entry['own']['marked']:.3f}; labelled line missed {entry['own']['line_labelled_missed']:.3f}, marked line not labelled "
                  f"{entry['own']['line_marked_not_labelled']:.3f}); at the graders' fraction {entry['graders']['dice']:.3f} (missed {entry['graders']['line_labelled_missed']:.3f}, not labelled "
                  f"{entry['graders']['line_marked_not_labelled']:.3f})", flush=True)
            if seed == seeds[0] and not args.no_sheets:
                for z, s in zip(zs, dev):
                    if s.sid in shown:
                        shown[s.sid].append((f"{tag} s{seed}, its own threshold ({rec['threshold']})", overlay(s, z >= z_own)))
                        shown[s.sid].append((f"{tag} s{seed}, marking as much as the graders ({to_prob(z_lab):.4f})", overlay(s, z >= z_lab)))
    (tlib.OUT / f"{args.name}.json").write_text(json.dumps(doc, indent=1))
    if not args.no_sheets:
        by = {s.sid: s for s in dev}
        title = "white: marked and labelled   orange: marked, not labelled   blue: labelled, not marked   (OCTA-500 development images; no ROSE image)"
        small = []
        for e in SHEET_EYES:
            sheet(by[e], shown[e], 2, title).save(SHEETS / f"{args.name}_{e}.png")
            small.append(sheet(by[e], shown[e], 1, title))
        w = max(im.width for im in small)
        over = Image.new("RGB", (w * 2, sum(im.height for im in small[::2])), (20, 20, 20))
        y = 0
        for i in range(0, len(small), 2):
            over.paste(small[i], (0, y))
            if i + 1 < len(small):
                over.paste(small[i + 1], (w, y))
            y += small[i].height
        over.save(SHEETS / f"{args.name}_overview.png")
        print(f"sheets written: {len(SHEET_EYES)} eyes and the overview, under {SHEETS}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
