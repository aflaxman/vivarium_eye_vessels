"""Audit, task 3: does each label kind mean what the protocol says, at the stated pixel size?

    python -I check_labels.py real       the label files of the real sets, read with PIL, against the
                                         protocol's statements and against what the loaders return
    python -I check_labels.py kreitner   the converted set of the earlier simulator against the graphs,
                                         with a rasteriser of the audit's own (no PIL drawing)

Nothing of ROSE is written anywhere: only counts and fractions are printed.
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from skimage.morphology import skeletonize

HERE = Path(__file__).resolve().parent
EVAL = HERE.parent
OCTA = EVAL.parent
sys.path.insert(0, str(EVAL / "code"))

GIA = OCTA / "data" / "giarratano_edinburgh" / "unpacked"
ROSE1 = OCTA / "restricted" / "rose" / "unpacked" / "ROSE" / "ROSE-1"
O500 = OCTA / "research" / "repos" / "octa-frnet" / "dataset" / "OCTA500_3M"
KREITNER = OCTA / "data" / "kreitner_synthetic" / "raw" / "OCTA-seg" / "datasets"
SIM = EVAL / "simsets" / "kreitner2024"
SIM_STROKES = EVAL / "simsets" / "kreitner2024_strokes"

LINES: list[str] = []
FAULTS: list[str] = []


def say(text: str = "") -> None:
    print(text, flush=True)
    LINES.append(text)


def fault(text: str) -> None:
    say("FAULT " + text)
    FAULTS.append(text)


def raw(path: Path) -> tuple[np.ndarray, str]:
    im = Image.open(path)
    if im.mode == "1":
        # Pillow 13 hands a one-bit image over as a bool array whose bytes are 0 and 255; scikit-image's
        # skeletonize crashes on such an array (segmentation fault, seen in the first run of this script)
        return np.array(im.convert("L")) > 127, im.mode
    return np.array(im), im.mode


def as_mask(path: Path) -> np.ndarray:
    a, mode = raw(path)
    if a.ndim == 3:
        a = a[..., :3].max(axis=2)
    if a.dtype == bool:
        return a
    return a > (a.max() / 2 if a.max() > 1 else 0)


def width_stats(mask: np.ndarray) -> tuple[float, float, float]:
    """(pixel fraction, skeleton pixels per pixel, area / skeleton pixels = mean stroke width in px)."""
    sk = skeletonize(mask)
    return float(mask.mean()), float(sk.mean()), float(mask.sum() / max(int(sk.sum()), 1))


def one_pixel_wide(mask: np.ndarray) -> tuple[float, float]:
    """(share of pixels that thinning removes, share of pixels that lie in a full 2 x 2 block)."""
    sk = skeletonize(mask)
    blocks = mask[:-1, :-1] & mask[1:, :-1] & mask[:-1, 1:] & mask[1:, 1:]
    in_block = np.zeros(mask.shape, bool)
    for dy in (0, 1):
        for dx in (0, 1):
            in_block[dy : dy + blocks.shape[0], dx : dx + blocks.shape[1]] |= blocks
    n = max(int(mask.sum()), 1)
    return float((mask & ~sk).sum() / n), float((in_block & mask).sum() / n)


# ---------------------------------------------------------------- real sets


def real() -> None:
    import datasets

    say("== 1. Giarratano")
    modes, values, shapes = set(), set(), set()
    fr = {}
    for i in range(1, 56):
        a, m = raw(GIA / "segmented_images" / f"{i}.png")
        b, mb = raw(GIA / "original_images" / f"{i}.tif")
        modes.add((m, mb))
        values |= set(np.unique(a).tolist())
        shapes.add((a.shape, b.shape))
        fr[i] = float(as_mask(GIA / "segmented_images" / f"{i}.png").mean())
    say(f"   modes (label, image) {modes}; label values {sorted(values)}; shapes {shapes}")
    all_ = np.array(list(fr.values()))
    say(f"   label fraction, 55 files: {all_.mean():.4f} +- {all_.std(ddof=1):.4f} (prior work: 0.403 +- 0.107)")
    for part in ("train", "val", "test"):
        ids = [int(i) for i in datasets.SPLITS["giarratano"][part]]
        st = [width_stats(as_mask(GIA / "segmented_images" / f"{i}.png")) for i in ids]
        say(f"   {part:5s} n={len(ids):2d}: label fraction {np.mean([fr[i] for i in ids]):.4f}, skeleton px per px {np.mean([s[1] for s in st]):.4f}, "
            f"stroke width {np.mean([s[2] for s in st]):.2f} px = {np.mean([s[2] for s in st]) * 3000 / 304:.1f} um at 9.87 um per px")
    say("   pixel size: 91 px of a 304 px, 3 mm scan = 0.898 mm (the data set's paper: regions of about 0.9 mm)")
    for part in ("train", "val", "test"):
        for s in datasets.load("giarratano", part):
            mine = as_mask(GIA / "segmented_images" / f"{s.sid}.png")
            img, _ = raw(GIA / "original_images" / f"{s.sid}.tif")
            img = img if img.ndim == 2 else np.asarray(Image.open(GIA / "original_images" / f"{s.sid}.tif").convert("L"))
            if not np.array_equal(mine, s.target) or np.abs(img / 255.0 - s.image).max() > 1e-6:
                fault(f"giarratano {s.sid}: the loader's sample is not the file")
    say("   loader: target and image of all 55 samples equal the files read here")

    say("\n== 2. ROSE-1 superficial complex and the image of both complexes")
    for slab in ("SVC", "SVC_DVC"):
        for part in ("train", "test"):
            folder = ROSE1 / slab / part
            names = sorted(p.name for p in (folder / "gt").iterdir())
            vals, union_ok, thin1, thin_in_thick, fr_gt, fr_thick, fr_thin, wst = set(), 0, [], [], [], [], [], []
            for nme in names:
                g_raw, mode = raw(folder / "gt" / nme)
                vals |= set(np.unique(g_raw).tolist())
                gt, thick, thin = (as_mask(folder / k / nme) for k in ("gt", "thick_gt", "thin_gt"))
                union_ok += int(np.array_equal(gt, thick | thin))
                thin1.append(one_pixel_wide(thin))
                thin_in_thick.append(float((thin & thick).sum() / max(thin.sum(), 1)))
                fr_gt.append(gt.mean()), fr_thick.append(thick.mean()), fr_thin.append(thin.mean())
                wst.append(width_stats(thick)[2])
            say(f"   {slab}/{part}: {len(names)} labels, values {sorted(vals)}; gt == thick_gt | thin_gt in {union_ok} of {len(names)}; "
                f"fractions gt {np.mean(fr_gt):.4f}, thick_gt {np.mean(fr_thick):.4f}, thin_gt {np.mean(fr_thin):.4f}")
            say(f"        thin_gt: thinning removes {100 * np.mean([t[0] for t in thin1]):.2f} % of its pixels, {100 * np.mean([t[1] for t in thin1]):.2f} % lie in a full 2 x 2 block; "
                f"{100 * np.mean(thin_in_thick):.0f} % of thin_gt lies inside thick_gt; stroke width of thick_gt {np.mean(wst):.2f} px")
            if union_ok != len(names):
                fault(f"ROSE-1 {slab}/{part}: gt is not the union of thick_gt and thin_gt in every image")
    say("\n== 3. ROSE-1 deep complex")
    for part in ("train", "test"):
        folder = ROSE1 / "DVC" / part
        names = sorted(p.name for p in (folder / "gt").iterdir())
        npx, thin1, radial = [], [], []
        vals = set()
        for nme in names:
            g_raw, _ = raw(folder / "gt" / nme)
            vals |= set(np.unique(g_raw).tolist())
            gt = as_mask(folder / "gt" / nme)
            npx.append(int(gt.sum()))
            thin1.append(one_pixel_wide(gt))
            yy, xx = np.nonzero(gt)
            radial.append(np.hypot(yy - 151.5, xx - 151.5))
        r = np.concatenate(radial)
        say(f"   DVC/{part}: {len(names)} labels, values {sorted(vals)}; labelled pixels per image {min(npx)} to {max(npx)}, mean {np.mean(npx):.0f} "
            f"({100 * np.mean(npx) / 304**2:.2f} % of the image)")
        say(f"        thinning removes {100 * np.mean([t[0] for t in thin1]):.2f} % of the pixels, {100 * np.mean([t[1] for t in thin1]):.2f} % lie in a 2 x 2 block; "
            f"distance from the image centre: 5th to 95th percentile {np.percentile(r, 5):.0f} to {np.percentile(r, 95):.0f} px, largest {r.max():.0f} px")
    say("\n== 4. ROSE-1: what the loaders return against the files")
    for name, slab in (("rose1_svc", "SVC"), ("rose1_dvc", "DVC"), ("rose1_svc_thick", "SVC")):
        for part in ("train", "val", "test"):
            n_bad = 0
            for s in datasets.load(name, part):
                side, sid = s.sid.split("_")
                folder = ROSE1 / slab / side
                gt = as_mask(folder / "gt" / f"{sid}.tif")
                if name == "rose1_svc":
                    want_t, want_c = gt, as_mask(folder / "thin_gt" / f"{sid}.tif")
                elif name == "rose1_dvc":
                    want_c = gt
                    want_t = np.zeros_like(gt)
                    for dy in (-1, 0, 1):  # grown by one pixel in the 8-neighbourhood, written out
                        for dx in (-1, 0, 1):
                            src = gt[max(0, -dy) : 304 - max(0, dy), max(0, -dx) : 304 - max(0, dx)]
                            want_t[max(0, dy) : 304 - max(0, -dy), max(0, dx) : 304 - max(0, -dx)] |= src
                else:
                    want_t, want_c = as_mask(folder / "thick_gt" / f"{sid}.tif"), None
                ok = np.array_equal(s.target, want_t) and (want_c is None and s.centre is None or np.array_equal(s.centre, want_c))
                ok = ok and (side == ("test" if part == "test" else "train")) and int((~s.valid).sum()) == 26 * 17
                n_bad += int(not ok)
            say(f"   {name:15s} {part:5s}: samples that differ from the files or the stated label kind: {n_bad}")
            if n_bad:
                fault(f"{name} {part}: loader returns something else than the stated label")
    # the icon
    for slab in ("SVC", "DVC", "SVC_DVC"):
        ims = [np.asarray(Image.open(p).convert("L")).astype(int) for part in ("train", "test") for p in sorted((ROSE1 / slab / part / "img").iterdir())]
        st = np.stack(ims)
        same = (st.max(0) == st.min(0))
        yy, xx = np.nonzero(same)
        inside = same[272:298, 6:23].sum()
        say(f"   {slab}: pixels with the same value in all {len(ims)} images: {int(same.sum())}"
            + (f", rows {yy.min()}-{yy.max()}, columns {xx.min()}-{xx.max()}; {int(inside)} of them inside the masked box (26 x 17 = 442 px)" if same.any() else ""))
        if same.sum() != inside:
            fault(f"ROSE-1 {slab}: constant pixels outside the masked icon box")

    say("\n== 5. OCTA-500 3 mm (provisional copy): stroke width of the labels by part (the 2.3 px of the stroke label)")
    out = {}
    for part in ("train", "val", "test"):
        st = []
        for sid in datasets.SPLITS["octa500_3m"][part]:
            p = next(pp for pp in (O500 / s / "label" / f"{sid}.bmp" for s in ("train", "val", "test")) if pp.exists())
            st.append(width_stats(as_mask(p)))
        st = np.array(st)
        out[part] = st
        say(f"   {part:5s} n={len(st):3d}: label fraction {st[:, 0].mean():.4f} +- {st[:, 0].std(ddof=1):.4f}; skeleton px per px {st[:, 1].mean():.4f}; "
            f"area / skeleton length {st[:, 2].mean():.3f} +- {st[:, 2].std(ddof=1):.3f} px")
    allst = np.concatenate(list(out.values()))
    say(f"   all 200: area / skeleton length {allst[:, 2].mean():.3f} px (prior work, with a chain-code length: 2.25 px); training part alone {out['train'][:, 2].mean():.3f} px")
    for part in ("train", "val", "test"):
        for s in datasets.load("octa500_3m", part)[:: 7]:
            p = next(pp for pp in (O500 / q / "label" / f"{s.sid}.bmp" for q in ("train", "val", "test")) if pp.exists())
            if not np.array_equal(s.target, as_mask(p)):
                fault(f"octa500_3m {s.sid}: loader target is not the label file")
    say("   loader: target equals the label file (every seventh sample checked)")


# ---------------------------------------------------------------- the earlier simulator's set


def read_graph(path: Path) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    a, b, r = [], [], []
    with open(path, newline="") as fh:
        rd = csv.reader(fh)
        head = next(rd)
        for row in rd:
            a.append(np.array(row[0].strip("[]").split(), float))
            b.append(np.array(row[1].strip("[]").split(), float))
            r.append(float(row[2]))
    return np.array(a), np.array(b), np.array(r), head


def my_raster(a: np.ndarray, b: np.ndarray, r_unit: np.ndarray, keep: np.ndarray, n: int, row_axis: int = 0, col_axis: int = 1) -> np.ndarray:
    """Union of the lumens (discs swept along each edge) on an n x n grid of the unit square.

    A grid point (centre of a pixel) is vessel when its distance to an edge is at most the radius.
    Written with numpy distances, no drawing library."""
    out = np.zeros((n, n), bool)
    for p, q, rad in zip(a[keep], b[keep], r_unit[keep]):
        y0, x0, y1, x1, rr = p[row_axis] * n, p[col_axis] * n, q[row_axis] * n, q[col_axis] * n, rad * n
        lo_y, hi_y = int(max(0, np.floor(min(y0, y1) - rr - 1))), int(min(n, np.ceil(max(y0, y1) + rr + 1)))
        lo_x, hi_x = int(max(0, np.floor(min(x0, x1) - rr - 1))), int(min(n, np.ceil(max(x0, x1) + rr + 1)))
        if hi_y <= lo_y or hi_x <= lo_x:
            continue
        yy, xx = np.mgrid[lo_y:hi_y, lo_x:hi_x] + 0.5
        dy, dx = y1 - y0, x1 - x0
        L2 = dy * dy + dx * dx
        t = np.clip(((yy - y0) * dy + (xx - x0) * dx) / L2, 0, 1) if L2 > 0 else 0.0
        d2 = (yy - (y0 + t * dy)) ** 2 + (xx - (x0 + t * dx)) ** 2
        out[lo_y:hi_y, lo_x:hi_x] |= d2 <= rr * rr
    return out


def dice(a: np.ndarray, b: np.ndarray) -> float:
    return float(2 * (a & b).sum() / max(a.sum() + b.sum(), 1))


def shift_of_peak(a: np.ndarray, b: np.ndarray) -> tuple[int, int]:
    a = a - a.mean()
    b = b - b.mean()
    c = np.fft.irfft2(np.fft.rfft2(a) * np.conj(np.fft.rfft2(b)), s=a.shape)
    y, x = np.unravel_index(np.argmax(c), c.shape)
    return (int(y if y < a.shape[0] // 2 else y - a.shape[0]), int(x if x < a.shape[1] // 2 else x - a.shape[1]))


def kreitner(n_graphs: int = 12) -> None:
    import datasets

    meta = json.loads((SIM / "meta.json").read_text())
    say("== 6. The converted set of the earlier simulator (simsets/kreitner2024)")
    say(f"   meta: pixel size {meta['pixel_size_um']:.3f} um, device {meta['device']}, slab {meta['slab']}, {meta['n_images']} images")
    for k, v in meta["labels"].items():
        say(f"   label {k}: {v}")
    ids = sorted(p.stem for p in (SIM / "images").glob("*.png"))
    src = sorted(p.stem for p in (KREITNER / "labels").iterdir())
    say(f"   {len(ids)} identifiers; the same as the source's label files: {ids == src}; training part {ids[0]}..{ids[449]}, threshold part {ids[450]}..{ids[-1]}")
    pick = [ids[i] for i in np.linspace(0, len(ids) - 1, n_graphs).round().astype(int)]
    rows = []
    best_orient = {}
    for gi, gid in enumerate(pick):
        a, b, r, head = read_graph(KREITNER / "vessel_graphs" / f"{gid}.csv")
        r_um = r * 3000.0
        shipped = np.asarray(Image.open(KREITNER / "labels" / f"{gid}.png")).astype(bool)
        img_src = np.asarray(Image.open(KREITNER / "images" / f"G_{gid}.png"))
        img = np.asarray(Image.open(SIM / "images" / f"{gid}.png"))
        lab = {k: np.asarray(Image.open(SIM / "labels" / k / f"{gid}.png")) > 127 for k in ("all", "large", "thick", "thin")}
        if gi == 0:
            say(f"   graph {gid}: header {head}, {len(r)} edges, coordinates {a.min():.3f} to {a.max():.3f}; radius x 3 mm: smallest {r_um.min():.2f} um, "
                f"median {np.median(r_um):.2f} um, largest {r_um.max():.1f} um; edges above 9.9 um {int((r_um > 9.9).sum())}, above 4.5 um {int((r_um > 4.5).sum())}")
            # which two coordinates are rows and columns of the shipped label? try all
            keep = r_um > 6.0
            small = shipped.reshape(304, 4, 304, 4).mean(axis=(1, 3)) >= 0.5
            for ra, ca in ((0, 1), (1, 0), (0, 2), (2, 0), (1, 2), (2, 1)):
                m = my_raster(a, b, r, keep, 304, ra, ca)
                for flip_name, mm in (("", m), (" rows flipped", m[::-1]), (" columns flipped", m[:, ::-1])):
                    best_orient[f"row = coordinate {ra}, column = coordinate {ca}{flip_name}"] = float((mm & small).sum() / max(mm.sum(), 1))
            order = sorted(best_orient.items(), key=lambda kv: -kv[1])
            say(f"   orientation (share of my raster of the edges above 6 um that lies in the shipped label): best '{order[0][0]}' {order[0][1]:.3f}; next '{order[1][0]}' {order[1][1]:.3f}")
            if not order[0][0].startswith("row = coordinate 0, column = coordinate 1") or "flipped" in order[0][0]:
                fault("kreitner: the shipped label is not 'row = first coordinate, column = second' as prepare_kreitner.py assumes")
        if not np.array_equal(img, img_src):
            fault(f"kreitner {gid}: the image of the converted set is not the source image")
        # the shipped all-vessel label, as the converted set brings it to 304 px
        cover_shipped = shipped.reshape(304, 4, 304, 4).mean(axis=(1, 3))
        all_again = cover_shipped >= 7 / 16
        mine_all = my_raster(a, b, r, np.ones(len(r), bool), 1216)
        # the calibre cuts, with my raster at 1216 px brought to 304 px by half cover
        cov99 = my_raster(a, b, r, r_um > 9.9, 1216).reshape(304, 4, 304, 4).mean(axis=(1, 3))
        cov45 = my_raster(a, b, r, r_um > 4.5, 1216).reshape(304, 4, 304, 4).mean(axis=(1, 3))
        # centre lines of the edges above 4.5 um: every pixel that an edge passes through
        cl = np.zeros((304, 304), bool)
        for p, q in zip(a[r_um > 4.5], b[r_um > 4.5]):
            n_steps = int(np.ceil(np.hypot(*(q[:2] - p[:2])) * 304 * 4)) + 2
            t = np.linspace(0, 1, n_steps)[:, None]
            pts = np.clip(np.floor((p[:2] + t * (q[:2] - p[:2])) * 304).astype(int), 0, 303)
            cl[pts[:, 0], pts[:, 1]] = True
        d_to_cl = ndi.distance_transform_edt(~cl)
        d_to_thin = ndi.distance_transform_edt(~lab["thin"])
        sh = shift_of_peak(img.astype(float), cover_shipped)
        rows.append({
            "all_equals_rule": bool(np.array_equal(all_again, lab["all"])),
            "dice_my_all_vs_shipped_1216": dice(mine_all, shipped),
            "dice_large": dice(cov99 >= 0.5, lab["large"]), "frac_large": float(lab["large"].mean()), "frac_large_mine": float((cov99 >= 0.5).mean()),
            "dice_thick": dice(cov45 >= 0.5, lab["thick"]), "frac_thick": float(lab["thick"].mean()), "frac_thick_mine": float((cov45 >= 0.5).mean()),
            "thin_within_1px_of_my_lines": float((d_to_cl[lab["thin"]] <= 1.01).mean()), "my_lines_within_1px_of_thin": float((d_to_thin[cl] <= 1.5).mean()),
            "thin_removed_by_thinning": one_pixel_wide(lab["thin"])[0],
            "frac_all": float(lab["all"].mean()), "frac_union": float((lab["thick"] | lab["thin"]).mean()),
            "frac_thin_grown": float(ndi.binary_dilation(lab["thin"], structure=np.ones((3, 3), bool)).mean()),
            "frac_any_cover": float((cover_shipped > 0).mean()), "frac_half_cover": float((cover_shipped >= 0.5).mean()),
            "image_label_shift": sh,
            "contrast": float(img[lab["all"]].mean() - img[~lab["all"]].mean()),
            "large_outside_all": float((lab["large"] & ~lab["all"]).sum() / max(lab["large"].sum(), 1)),
            "width_large": width_stats(lab["large"])[2], "skel_large": width_stats(lab["large"])[1],
        })
    def col(k: str) -> np.ndarray:
        return np.array([r_[k] for r_ in rows], float)

    say(f"   {len(rows)} graphs, evenly from the sorted list")
    say(f"   images of the converted set equal the source images; image against label: shift of the correlation peak {sorted({r_['image_label_shift'] for r_ in rows})} px, "
        f"grey value on the label minus off it {col('contrast').mean():.0f} of 255")
    say(f"   'all': equals 'at least 7/16 of the shipped 1216 px label' in {int(col('all_equals_rule').sum())} of {len(rows)}; fraction {col('frac_all').mean():.4f} "
        f"(any cover {col('frac_any_cover').mean():.3f}, half cover {col('frac_half_cover').mean():.3f})")
    say(f"   my raster of every edge at 1216 px against the shipped label: Dice {col('dice_my_all_vs_shipped_1216').mean():.3f} "
        f"(the shipped label is wider than the lumens: the authors draw anti-aliased lines and cut at 0.1)")
    say(f"   'large' (radius > 9.9 um): Dice with my raster of the same cut {col('dice_large').mean():.3f}; fraction {col('frac_large').mean():.4f}, mine {col('frac_large_mine').mean():.4f}; "
        f"stroke width {col('width_large').mean():.2f} px; skeleton px per px {col('skel_large').mean():.4f}; share outside 'all' {100 * col('large_outside_all').mean():.1f} %")
    say(f"   'thick' (radius > 4.5 um): Dice with my raster {col('dice_thick').mean():.3f}; fraction {col('frac_thick').mean():.4f}, mine {col('frac_thick_mine').mean():.4f}")
    say(f"   'thin': {100 * col('thin_within_1px_of_my_lines').mean():.1f} % of its pixels within one pixel of an edge above 4.5 um; "
        f"{100 * col('my_lines_within_1px_of_thin').mean():.1f} % of the pixels those edges pass through within 1.5 px of it; thinning removes {100 * col('thin_removed_by_thinning').mean():.2f} %")
    say(f"   fractions: all {col('frac_all').mean():.3f}, large {col('frac_large').mean():.3f}, thick | thin {col('frac_union').mean():.3f}, thin grown by one pixel {col('frac_thin_grown').mean():.3f} "
        f"(protocol: 0.416, 0.091, 0.227, 0.382)")
    if col("dice_large").mean() < 0.9 or col("dice_thick").mean() < 0.9:
        fault("kreitner: 'large' or 'thick' is not the lumen mask of the documented radius cut (Dice with an independent raster below 0.9)")

    say("\n== 7. The stroke-label variant (simsets/kreitner2024_strokes)")
    st, same_img = [], 0
    ids_s = sorted(p.stem for p in (SIM_STROKES / "images").glob("*.png"))
    for gid in pick:
        m = np.asarray(Image.open(SIM_STROKES / "labels" / "large" / f"{gid}.png")) > 127
        st.append(width_stats(m))
        same_img += int(np.array_equal(np.asarray(Image.open(SIM_STROKES / "images" / f"{gid}.png")), np.asarray(Image.open(SIM / "images" / f"{gid}.png"))))
    st = np.array(st)
    say(f"   {len(ids_s)} images, the same files as the other set in {same_img} of {len(pick)} checked; label fraction {st[:, 0].mean():.4f}, skeleton px per px {st[:, 1].mean():.4f}, "
        f"area / skeleton length {st[:, 2].mean():.2f} px (real OCTA-500 training labels: section 5 of the other part)")

    say("\n== 8. Real training labels beside the converted labels (same estimators)")
    for name, key in (("giarratano", "all"), ("octa500_3m", "large"), ("rose1_svc", "thick|thin"), ("rose1_dvc", "thin grown")):
        ss = datasets.load(name, "train")
        f = float(np.mean([s.target.mean() for s in ss]))
        sk = float(np.mean([(s.centre if s.centre is not None else skeletonize(s.target)).mean() for s in ss]))
        say(f"   {name:11s} training labels: fraction {f:.4f}, centre-line px per px {sk:.4f}   (converted label '{key}')")
    sk_all = np.mean([skeletonize(np.asarray(Image.open(SIM / 'labels' / 'all' / f'{g}.png')) > 127).mean() for g in pick])
    sk_thin = np.mean([(np.asarray(Image.open(SIM / 'labels' / 'thin' / f'{g}.png')) > 127).mean() for g in pick])
    say(f"   converted set: skeleton of 'all' {sk_all:.4f} px per px; 'thin' {sk_thin:.4f} px per px")


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "real"
    {"real": real, "kreitner": kreitner}[what]()
    say()
    say(f"{len(FAULTS)} FAULTS: " + " | ".join(FAULTS) if FAULTS else "no fault found by this part")
    (HERE / "out" / f"check_labels_{what}.log").write_text("\n".join(LINES) + "\n")
