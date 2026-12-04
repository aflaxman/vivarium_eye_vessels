"""One code for a traced superficial bed and a drawn one: measures on a two-valued vessel mask.

A mask is what a person (Giarratano 2020: every visible vessel of a 0.9 mm region of an AngioVue
superficial slab, 9.9 um per pixel) or `drawn_mask` (the vessels of a network that lie in the
AngioVue superficial slab, drawn with a pen of the width of the tracer's stroke) leaves. Everything
below is computed from the mask alone, so that nothing knows which of the two it is.

Skeleton tools (`skeleton_length_px`, `trace_paths`) are those of the judges' independent
measures (design/judging_instrument/measure_code/measures.py, with its tests).
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from skimage.morphology import skeletonize

OCTA = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa")
sys.path.insert(0, str(OCTA / "design/judging_instrument/measure_code"))
from measures import skeleton_length_px, trace_paths  # noqa: E402

UM = 9.9  # um per pixel of the tracings
FOUR = np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], bool)


def path_length_px(path: np.ndarray) -> float:
    d = np.diff(path, axis=0)
    return float(np.hypot(d[:, 0], d[:, 1]).sum())


def measure_mask(mask: np.ndarray, um: float = UM) -> dict:
    mask = np.asarray(mask, bool)
    h, w = mask.shape
    area_mm2 = h * w * (um / 1000.0) ** 2
    out: dict = {"vessel_fraction": float(mask.mean())}
    skel = skeletonize(mask)
    length_mm = skeleton_length_px(skel) * um / 1000.0
    out["skeleton_mm_per_mm2"] = length_mm / area_mm2
    out["stroke_width_um"] = float(mask.sum() * um * um / max(length_mm * 1000.0, 1e-9))
    # ---- lacunae: the meshes of the bed as the mask shows them
    labels, count = ndi.label(~mask, structure=FOUR)
    border = np.unique(np.concatenate([labels[0], labels[-1], labels[:, 0], labels[:, -1]]))
    sizes = np.bincount(labels.ravel(), minlength=count + 1).astype(float)
    closed = np.ones(count + 1, bool)
    closed[border] = False
    closed[0] = False
    # the avascular zone, if the region holds one: a lacuna of more than 0.05 mm2 (closed or not)
    big = np.flatnonzero(sizes * um * um > 5.0e4)
    big = big[big > 0]
    zone = None
    if len(big):
        zone = int(big[np.argmax(sizes[big])])
        closed[zone] = False
    ids = np.flatnonzero(closed)
    a_um2 = sizes[ids] * um * um
    out["lacunae_per_mm2"] = float(len(ids) / area_mm2)
    out["lacuna_share_of_region"] = float(a_um2.sum() / (h * w * um * um))
    if len(ids):
        out["lacuna_area_um2"] = {"mean": float(a_um2.mean()), "median": float(np.median(a_um2)), "p90": float(np.quantile(a_um2, 0.9)), "cv": float(a_um2.std() / a_um2.mean())}
        # shapes of the lacunae of 6 pixels and more: how long for their width, and which way they point
        rr, cc = np.nonzero(closed[labels])
        lab = labels[rr, cc]
        n_px = np.bincount(lab, minlength=count + 1).astype(float)
        mr, mc = np.bincount(lab, rr, minlength=count + 1) / np.maximum(n_px, 1), np.bincount(lab, cc, minlength=count + 1) / np.maximum(n_px, 1)
        dr, dc = rr - mr[lab], cc - mc[lab]
        srr = np.bincount(lab, dr * dr, minlength=count + 1) / np.maximum(n_px, 1) + 1 / 12
        scc = np.bincount(lab, dc * dc, minlength=count + 1) / np.maximum(n_px, 1) + 1 / 12
        src = np.bincount(lab, dr * dc, minlength=count + 1) / np.maximum(n_px, 1)
        common = np.hypot((srr - scc) / 2, src)
        major, minor = (srr + scc) / 2 + common, np.maximum((srr + scc) / 2 - common, 1e-9)
        use = ids[sizes[ids] >= 6]
        if len(use):
            elong = np.sqrt(major[use] / minor[use])
            out["lacuna_elongation"] = {"mean": float(elong.mean()), "median": float(np.median(elong)), "share_over_2": float((elong > 2.0).mean())}
    # ---- pieces of the skeleton between junctions and ends
    paths = [p for p in trace_paths(skel, least=2)]
    lens = np.array([path_length_px(p) for p in paths]) * um
    chords = np.array([np.hypot(*(p[-1] - p[0])) for p in paths]) * um
    inner = np.array([(p[:, 0].min() > 1) and (p[:, 0].max() < h - 2) and (p[:, 1].min() > 1) and (p[:, 1].max() < w - 2) for p in paths], bool) if paths else np.zeros(0, bool)
    if len(lens):
        ok = inner & (lens >= 2 * um)
        out["piece_um"] = {"mean": float(lens[ok].mean()) if ok.any() else None, "median": float(np.median(lens[ok])) if ok.any() else None, "count_per_mm2": float(ok.sum() / area_mm2)}
        long_ = ok & (chords >= 4 * um)
        out["piece_length_over_chord"] = float(np.mean(lens[long_] / chords[long_])) if long_.any() else None
    # free ends of the skeleton inside the region, per mm of skeleton
    neighbours = ndi.convolve(skel.astype(int), np.ones((3, 3), int), mode="constant") - skel
    ends = skel & (neighbours == 1)
    ends[:2] = ends[-2:] = False
    ends[:, :2] = ends[:, -2:] = False
    out["free_ends_per_mm"] = float(ends.sum() / max(length_mm, 1e-9))
    junction = skel & (neighbours >= 3)
    lab_j, n_junction = ndi.label(junction, structure=np.ones((3, 3), bool))
    out["junctions_per_mm2"] = float(n_junction / area_mm2)
    # ---- angles at junctions: the directions in which the pieces leave a junction (over their first 4 pixels,
    # about 38 um); the widest angle between two neighbours is 180 degrees where a vessel runs straight through
    # and a side branch joins it, 120 where three vessels part evenly
    grown = ndi.grey_dilation(lab_j, size=(3, 3))
    leaving: dict[int, list[float]] = {}
    for p in paths:
        if len(p) < 5:
            continue
        for end, inward in ((p[0], p[min(4, len(p) - 1)]), (p[-1], p[max(len(p) - 5, 0)])):
            j = int(grown[int(end[0]), int(end[1])])
            if j > 0:
                leaving.setdefault(j, []).append(float(np.arctan2(inward[0] - end[0], inward[1] - end[1])))
    widest, narrowest = [], []
    for angles in leaving.values():
        if len(angles) == 3:
            a_ = np.sort(np.array(angles))
            gaps = np.degrees(np.diff(np.r_[a_, a_[0] + 2 * np.pi]))
            widest.append(gaps.max())
            narrowest.append(gaps.min())
    if len(widest) >= 5:
        widest, narrowest = np.array(widest), np.array(narrowest)
        out["junction_angles"] = {"widest_mean_deg": float(widest.mean()), "narrowest_mean_deg": float(narrowest.mean()), "share_straight_through_over_150": float((widest > 150).mean())}
    # ---- which way the pieces run: alignment within blocks of about 300 um (0: every way, 1: all one way)
    block = int(round(300.0 / um))
    weights, vectors, cells = [], [], []
    for p, L, c in zip(paths, lens, chords):
        if len(p) < 3 or c <= 0:
            continue
        step = max(2, min(len(p) - 1, 4))  # direction over about 40 um
        for k in range(0, len(p) - step, step):
            d = p[k + step] - p[k]
            ang = np.arctan2(-d[0], d[1])
            m = p[k + step // 2]
            vectors.append((np.cos(2 * ang), np.sin(2 * ang)))
            weights.append(np.hypot(d[0], d[1]))
            cells.append((m[0] // block, m[1] // block))
    if vectors:
        vectors, weights, cells = np.array(vectors), np.array(weights), np.array(cells)
        key = cells[:, 0] * 1000 + cells[:, 1]
        align = []
        for k in np.unique(key):
            sel = key == k
            if weights[sel].sum() >= 15:  # at least 150 um of skeleton in the block
                align.append(np.hypot(*(vectors[sel] * weights[sel][:, None]).sum(axis=0)) / weights[sel].sum())
        out["alignment_in_300um_blocks"] = float(np.mean(align)) if align else None
        out["alignment_of_region"] = float(np.hypot(*(vectors * weights[:, None]).sum(axis=0)) / weights.sum())
    # ---- how even the bed is: skeleton length in the nine blocks of a 3 x 3 division
    per = []
    for i in range(3):
        for j in range(3):
            part = skel[i * h // 3 : (i + 1) * h // 3, j * w // 3 : (j + 1) * w // 3]
            zone_part = (labels[i * h // 3 : (i + 1) * h // 3, j * w // 3 : (j + 1) * w // 3] == zone).mean() if zone is not None else 0.0
            if zone_part < 0.15:
                per.append(skeleton_length_px(part) / max(part.size, 1))
    if len(per) >= 4:
        per = np.array(per)
        out["density_cv_over_blocks"] = float(per.std() / per.mean())
    # ---- towards the zone: do the pieces within 300 um of its edge point at it?
    out["has_zone"] = zone is not None
    if zone is not None and vectors is not None and len(weights):
        zr, zc = np.nonzero(labels == zone)
        cr, cc_ = zr.mean(), zc.mean()
        dist = ndi.distance_transform_edt(labels != zone) * um
        vals, wts, tang = [], [], []
        for p in paths:
            if len(p) < 4:
                continue
            step = 3
            for k in range(0, len(p) - step, step):
                m = p[k + step // 2]
                dd = dist[m[0], m[1]]
                if not (30.0 <= dd <= 300.0):
                    continue
                d = p[k + step] - p[k]
                radial = np.array([m[0] - cr, m[1] - cc_])
                cos = abs(float(d @ radial)) / max(np.hypot(*d) * np.hypot(*radial), 1e-9)
                vals.append(cos * cos)
                wts.append(np.hypot(*d))
                tang.append(dd)
        if wts:
            vals, wts, tang = np.array(vals), np.array(wts), np.array(tang)
            out["radial_cos2_30_to_300um_from_zone"] = float((vals * wts).sum() / wts.sum())
            near = tang <= 60.0
            if near.any():
                out["radial_cos2_30_to_60um_from_zone"] = float((vals[near] * wts[near]).sum() / wts[near].sum())
        out["zone_area_mm2_in_region"] = float(sizes[zone] * um * um / 1e6)
    return out


DEVELOPMENT_REGIONS = tuple(range(1, 31))  # regions 31 to 55 are the test part of the project (eval/splits.json): never read here


def traced_masks() -> dict[str, np.ndarray]:
    """The traced regions of the development part (1 to 30). The files are opened by number: no glob over the folder."""
    root = OCTA / "data/giarratano_edinburgh/unpacked/segmented_images"
    out = {}
    for number in DEVELOPMENT_REGIONS:
        with Image.open(root / f"{number}.png") as im:
            out[str(number)] = np.asarray(im.convert("L")) > 0
    return out


def drawn_mask(nodes, segments, layers, centre, pixels: int = 91, um: float = UM, pen_px: float = 2.0, rule: str = "angiovue", beds=None) -> np.ndarray:
    """The vessels of a network in the AngioVue superficial slab (above 9 um over the IPL/INL border),
    or of the given beds with the drawn vessels, as a tracer's mask: pen of ``pen_px`` pixels or the lumen if wider."""
    from renderlib import at

    ss = 4
    side = pixels * um / 1000.0
    a, b = segments["a"].to_numpy(), segments["b"].to_numpy()
    x, y, z = nodes["x"].to_numpy(), nodes["y"].to_numpy(), nodes["depth"].to_numpy()
    mx, my, mz = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b]), 0.5 * (z[a] + z[b])
    near = (np.abs(mx - centre[0]) < side / 2 + 0.05) & (np.abs(my - centre[1]) < side / 2 + 0.05)
    if beds is None:
        cut = at(layers, layers["z_ipl_inl"] - 0.009, mx, my)
        pick = near & (mz < cut)
    else:
        pick = near & (np.isin(segments["bed"].to_numpy(), beds) | (segments["role"].to_numpy() == 0))
    n = pixels * ss
    im = Image.new("L", (n, n), 0)
    d = ImageDraw.Draw(im)
    scale = n / side
    left, top = centre[0] - side / 2, centre[1] + side / 2
    rad = segments["radius"].to_numpy()
    for i in np.flatnonzero(pick):
        width = max(pen_px * ss, 2 * rad[i] * scale)
        p0 = ((x[a[i]] - left) * scale, (top - y[a[i]]) * scale)
        p1 = ((x[b[i]] - left) * scale, (top - y[b[i]]) * scale)
        d.line([p0, p1], fill=255, width=int(round(width)))
        r = width / 2
        d.ellipse((p1[0] - r, p1[1] - r, p1[0] + r, p1[1] + r), fill=255)
    cover = np.asarray(im, float).reshape(pixels, ss, pixels, ss).mean(axis=(1, 3)) / 255.0
    return cover >= 0.5


def summarise(rows: list[dict]) -> dict:
    """Median and quartiles over regions of every number."""
    flat = []
    for r in rows:
        f = {}
        for k, v in r.items():
            if isinstance(v, dict):
                for kk, vv in v.items():
                    f[f"{k}.{kk}"] = vv
            else:
                f[k] = v
        flat.append(f)
    keys = sorted({k for f in flat for k in f})
    out = {}
    for k in keys:
        vals = np.array([f[k] for f in flat if f.get(k) is not None and not isinstance(f[k], bool)], float)
        if len(vals):
            out[k] = {"median": float(np.median(vals)), "q1": float(np.quantile(vals, 0.25)), "q3": float(np.quantile(vals, 0.75)), "n": int(len(vals))}
    return out
