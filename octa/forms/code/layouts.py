"""Real layouts: centre lines with a lumen each, made from what a hand drew on a real picture or from what
the tested tracer finds in it, on the pixel grid of that picture.

    run.sh layouts.py giarratano | octagon | aroma     -> out/layouts/<set>/<key>__<kind>.npz
    run.sh layouts.py rose1                            -> restricted/forms/layouts/rose1/<key>__<kind>__<slab>.npz
                                                          (derived from ROSE-1 labels and pictures: restricted)

kind "hand": the skeleton of a hand's tracing (Giarratano: one mask; ROSE-1: thick vessels marked by area and
thin ones by centre line in the superficial slab, centre lines in the deep slab).
kind "self": the tracer's lines (continuity/real/code/tracer.py, cut 0.25 W; precision 0.944 and recall 0.864
at one pixel against the hand tracings of regions 1 to 30), with the wide vessels of the picture by the
measuring judge's rule (measures.wide_vessels) in place of the tracer's lines inside them.

What is ASSUMED (each an argument; stage 1 varies them):
  capillary_um   6.5 um: the lumen of every line that is no wide stroke. Nobody knows the lumen of a traced
                 line; one number for all, as build_tracing_net.py had it.
  widening_um    what a wide stroke is wider than its lumen. A hand's pen stroke (Giarratano): 14 um
                 (build_tracing_net.py). The judge's wide mask: `SELF_WIDENING_UM` -2 um, measured on planted
                 vessels (test_layouts.py). A ROSE-1 stroke marked by area: `AREA_WIDENING_UM` -4 um (the stroke
                 is as wide as the vessel at half height, rose_stroke.py; the kind "hand_w14" keeps 14 um).
  thin up to     a hand's stroke up to 3 pixels wide is a capillary (distance to the ground at the skeleton up
                 to 1.5 px); a wider one has the lumen (2 d - 1) pixels less the widening, not under the capillary's.
  wide_run_px    8: a stroke counts as a wide vessel only where it is wide along 8 pixels (80 um) of its skeleton
                 and more. In Giarratano's tracings 13 % of the skeleton is "wide" by the rule above, in runs of 2
                 pixels (median): forks and crossings, where two strokes meet, not vessels. build_tracing_net.py
                 took them all as lumens of 15.6 um (the kind "hand_blobs" keeps that rule, wide_run_px 1).
  depth_um       50 um for every axis (a wider lumen lies as deep as it must to stay 5 um under the inner
                 surface): one depth, as build_tracing_net.py had it.
  smoothing      the place of a skeleton pixel with two neighbours is smoothed along the line (half of the pixel,
                 a quarter of each neighbour), `passes` times (1), so that a line is no staircase.

A layout carries per piece: `wide` (a piece of a wide stroke), `stretch` (the number of the stretch between
two forks or ends that the piece belongs to: the "lines" that the tests of missing capillaries take away) and
`brightness` (the grey of the real picture, smoothed with 0.5 px, at the middle of the piece, over the
picture's white W).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from skimage.morphology import skeletonize

HERE = Path(__file__).resolve().parent
OCTA = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(OCTA / "continuity" / "real" / "code"))
import forms as F  # noqa: E402
import pictures as pc  # noqa: E402
import splits as sp  # noqa: E402
import tracer as tr  # noqa: E402

cm, ms, rd = tr.cm, pc.ms, pc.rd
OUT = HERE.parent / "out" / "layouts"
RESTRICTED = OCTA / "restricted" / "forms" / "layouts"
CAPILLARY_UM = 6.5
HAND_WIDENING_UM = 14.0
SELF_WIDENING_UM = -2.0  # the judge's wide mask (half way between the median of the picture and V) is 0 to 6 um NARROWER than the lumen on planted vessels of 35 to 80 um (test_layouts.py; width as area over length)
AREA_WIDENING_UM = -4.0  # a ROSE-1 stroke marked by area: 1.7 um narrower (median; quartiles -9.7 to +4.6) than the half-height width of the vessel under it (rose_stroke.py, 20 fit scans), which is 2 um narrower than the lumen
THIN_LIMIT_PX = 1.5
WIDE_RUN_PX = 8
DEPTH_UM = 50.0
DEVICE_OF = {"giarratano": "angiovue_3mm", "rose1": "angiovue_3mm", "octagon": "triton_3mm", "aroma": "plex_3mm"}


# ----------------------------------------------------------------------------- from a one-pixel-wide set to pieces


def graph_of(skeleton: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Nodes (column, row; pixel centres at + 0.5) and pairs of joined nodes of a one-pixel-wide set: every
    pixel is joined to its 4-neighbours and to the diagonal neighbours with which it shares no 4-neighbour
    (build_tracing_net.region_graph)."""
    rows, cols = np.nonzero(skeleton)
    index = -np.ones(skeleton.shape, dtype=np.int64)
    index[rows, cols] = np.arange(len(rows))
    h, w = skeleton.shape
    pairs = []
    pad = np.pad(skeleton, 1)
    idx = np.pad(index, 1, constant_values=-1)
    r, c = rows + 1, cols + 1
    for dr, dc in ((0, 1), (1, 0)):
        ok = pad[r + dr, c + dc]
        pairs.append(np.stack([index[rows[ok], cols[ok]], idx[r[ok] + dr, c[ok] + dc]], axis=1))
    for dr, dc in ((1, 1), (1, -1)):
        ok = pad[r + dr, c + dc] & ~pad[r, c + dc] & ~pad[r + dr, c]
        pairs.append(np.stack([index[rows[ok], cols[ok]], idx[r[ok] + dr, c[ok] + dc]], axis=1))
    pairs = np.concatenate(pairs).astype(np.int64) if pairs else np.zeros((0, 2), dtype=np.int64)
    return np.stack([cols + 0.5, rows + 0.5], axis=1).astype(float), pairs


def smooth_places(pos: np.ndarray, pairs: np.ndarray, passes: int = 1) -> np.ndarray:
    """Nodes with two neighbours moved to half their place and a quarter of each neighbour's, `passes` times."""
    out = pos.copy()
    degree = np.bincount(pairs.ravel(), minlength=len(pos))
    two = degree == 2
    for _ in range(passes):
        total = np.zeros_like(out)
        np.add.at(total, pairs[:, 0], out[pairs[:, 1]])
        np.add.at(total, pairs[:, 1], out[pairs[:, 0]])
        out[two] = 0.5 * out[two] + 0.25 * total[two]
    return out


def stretch_of(pairs: np.ndarray, nodes: int) -> np.ndarray:
    """For every pair the number of its stretch: pairs that follow each other through nodes with two
    neighbours, from a fork or an end to the next."""
    if len(pairs) == 0:
        return np.zeros(0, dtype=np.int64)
    degree = np.bincount(pairs.ravel(), minlength=nodes)
    order = np.argsort(np.r_[pairs[:, 0], pairs[:, 1]], kind="stable")
    node = np.r_[pairs[:, 0], pairs[:, 1]][order]
    edge = np.r_[np.arange(len(pairs)), np.arange(len(pairs))][order]
    first = np.flatnonzero(np.r_[True, node[1:] != node[:-1]])
    two = first[degree[node[first]] == 2]
    link = coo_matrix((np.ones(len(two)), (edge[two], edge[two + 1])), shape=(len(pairs), len(pairs)))
    return connected_components(link, directed=False)[1].astype(np.int64)


def pieces(skeleton: np.ndarray, lumen_at: np.ndarray, wide_at: np.ndarray, passes: int = 1) -> dict:
    """The pieces of a one-pixel-wide set with a lumen (um) and a mark `wide` per pixel."""
    pos, pairs = graph_of(skeleton)
    place = smooth_places(pos, pairs, passes)
    rows, cols = np.nonzero(skeleton)
    lumen, wide = lumen_at[rows, cols], wide_at[rows, cols]
    a, b = pairs[:, 0], pairs[:, 1]
    return {"ax": place[a, 0], "ay": place[a, 1], "bx": place[b, 0], "by": place[b, 1], "lumen": 0.5 * (lumen[a] + lumen[b]), "wide": wide[a] | wide[b], "stretch": stretch_of(pairs, len(pos))}


def assemble(parts: list[dict], shape: tuple, picture: np.ndarray | None, what: dict, depth_um: float = DEPTH_UM) -> F.Layout:
    assert shape[0] == shape[1], "pictures are square"
    offset, stretches = 0, []
    for part in parts:
        stretches.append(part["stretch"] + offset)
        offset += int(part["stretch"].max()) + 1 if len(part["stretch"]) else 0
    cat = lambda key: np.concatenate([part[key] for part in parts]) if parts else np.zeros(0)  # noqa: E731
    lumen = cat("lumen").astype(float)
    per_piece = {"wide": cat("wide").astype(bool), "stretch": np.concatenate(stretches) if stretches else np.zeros(0, dtype=np.int64)}
    ax, ay, bx, by = cat("ax"), cat("ay"), cat("bx"), cat("by")
    if picture is not None:
        smooth = ndi.gaussian_filter(np.asarray(picture, dtype=float), 0.5)
        w = cm.white(np.asarray(picture, dtype=float))
        mid_r = np.clip(np.floor(0.5 * (ay + by)).astype(int), 0, shape[0] - 1)
        mid_c = np.clip(np.floor(0.5 * (ax + bx)).astype(int), 0, shape[1] - 1)
        per_piece["brightness"] = smooth[mid_r, mid_c] / w
    depth = np.maximum(depth_um, 0.5 * lumen + 5.0)
    return F.Layout(int(shape[0]), ax, ay, bx, by, lumen, depth, what, per_piece)


def local_width_px(mask: np.ndarray, skeleton: np.ndarray, window: int = 9) -> np.ndarray:
    """The width of a stroke at every pixel of its skeleton as area over length, both taken over a window of
    `window` pixels: every pixel of the mask belongs to the skeleton pixel nearest to it; a skeleton pixel is
    as long as half its steps to its neighbours. Finer than the distance to the ground, which comes in steps
    of a pixel and reads a ragged edge at its nearest dent."""
    out = np.zeros(mask.shape)
    if not skeleton.any():
        return out
    nearest = ndi.distance_transform_edt(~skeleton, return_distances=False, return_indices=True)
    owned = np.zeros(mask.shape)
    np.add.at(owned, (nearest[0][mask], nearest[1][mask]), 1.0)
    s = skeleton.astype(float)
    straight = ndi.convolve(s, np.array([[0, 1, 0], [1, 0, 1], [0, 1, 0]], dtype=float), mode="constant")
    diagonal = ndi.convolve(s, np.array([[1, 0, 1], [0, 0, 0], [1, 0, 1]], dtype=float), mode="constant")
    length = np.where(skeleton, np.maximum(0.5 * straight + 0.5 * np.sqrt(2.0) * diagonal, 0.5), 0.0)
    area = ndi.uniform_filter(owned, window, mode="constant")
    run = ndi.uniform_filter(length, window, mode="constant")
    out[skeleton] = area[skeleton] / np.maximum(run[skeleton], 1e-9)
    return out


def stroke_lumen(mask: np.ndarray, skeleton: np.ndarray, um: float, capillary_um: float, widening_um: float, wide_run_px: int = WIDE_RUN_PX) -> tuple[np.ndarray, np.ndarray]:
    """Lumen (um) and the mark `wide` at every pixel of the skeleton of a stroke mask, by the width of the
    stroke there; a wide stretch shorter than `wide_run_px` pixels of skeleton is a fork, not a vessel."""
    half = ndi.distance_transform_edt(mask)
    wide = skeleton & (half > THIN_LIMIT_PX)
    if wide_run_px > 1 and wide.any():
        labels, count = ndi.label(wide, structure=np.ones((3, 3), dtype=bool))
        size = np.bincount(labels.ravel(), minlength=count + 1)
        keep = size >= wide_run_px
        keep[0] = False
        wide = keep[labels]
    lumen = np.where(wide, np.maximum(capillary_um, (2.0 * half - 1.0) * um - widening_um), capillary_um)
    return lumen, wide


# ----------------------------------------------------------------------------- the three kinds


def hand_layout(label: np.ndarray, um: float, picture: np.ndarray | None = None, capillary_um: float = CAPILLARY_UM, widening_um: float = HAND_WIDENING_UM, passes: int = 1, what: dict | None = None, wide_run_px: int = WIDE_RUN_PX) -> F.Layout:
    """A hand's tracing of thin and wide vessels in one mask (Giarratano)."""
    label = np.asarray(label, dtype=bool)
    skeleton = skeletonize(label)
    lumen, wide = stroke_lumen(label, skeleton, um, capillary_um, widening_um, wide_run_px)
    info = {"kind": "hand", "capillary_um": capillary_um, "widening_um": widening_um, "passes": passes, "wide_run_px": wide_run_px, **(what or {})}
    return assemble([pieces(skeleton, lumen, wide, passes)], label.shape, picture, info)


def hand_layout_two(thin: np.ndarray, thick: np.ndarray | None, um: float, picture: np.ndarray | None = None, capillary_um: float = CAPILLARY_UM, widening_um: float = HAND_WIDENING_UM, passes: int = 1, what: dict | None = None) -> F.Layout:
    """A hand's labels in two parts (ROSE-1): thin vessels by their centre lines, thick ones by area. The thin
    lines inside a thick stroke are left out (the stroke's own skeleton stands for it)."""
    thin = np.asarray(thin, dtype=bool)
    parts = []
    if thick is not None and np.asarray(thick).any():
        thick = np.asarray(thick, dtype=bool)
        skeleton = skeletonize(thick)
        lumen = np.maximum(capillary_um, local_width_px(thick, skeleton) * um - widening_um)
        parts.append(pieces(skeleton, lumen, np.ones(thick.shape, dtype=bool), passes))
        thin = thin & ~thick
    parts.append(pieces(skeletonize(thin), np.full(thin.shape, capillary_um), np.zeros(thin.shape, dtype=bool), passes))
    info = {"kind": "hand", "capillary_um": capillary_um, "widening_um": widening_um, "passes": passes, **(what or {})}
    return assemble(parts, thin.shape, picture, info)


def self_layout(picture: np.ndarray, um: float, device: str, capillary_um: float = CAPILLARY_UM, widening_um: float = SELF_WIDENING_UM, passes: int = 1, what: dict | None = None, whole: bool = True, find_wide: bool = True) -> F.Layout:
    """The tracer's lines of a picture; inside the picture's wide vessels (the judge's rule; whole pictures
    only) the skeleton of the wide mask with the lumen its width gives."""
    picture = np.asarray(picture, dtype=float)
    valid = rd.valid_mask(device, picture.shape)
    lines = tr.trace(picture, um, region=valid if whole else None)
    parts = []
    wide = ms.wide_vessels(picture, um, valid) if whole and find_wide else None
    found = 0
    if wide is not None:
        mask = wide["mask"]
        lumen = np.maximum(capillary_um, local_width_px(mask, wide["skeleton"]) * um - widening_um)
        parts.append(pieces(wide["skeleton"], lumen, np.ones(mask.shape, dtype=bool), passes))
        lines = lines & ~ndi.binary_dilation(mask, iterations=1)
        found = int(wide["skeleton"].sum())
    parts.append(pieces(lines, np.full(picture.shape, capillary_um), np.zeros(picture.shape, dtype=bool), passes))
    info = {"kind": "self", "capillary_um": capillary_um, "widening_um": widening_um, "passes": passes, "tracer_cut": tr.TRACER_CUT, "wide_skeleton_pixels": found, **(what or {})}
    return assemble(parts, picture.shape, picture, info)


# ----------------------------------------------------------------------------- changes of a layout (the assumptions, varied)


def change_capillary(layout: F.Layout, capillary_um: float) -> F.Layout:
    """Every piece that is no wide stroke with another lumen."""
    wide = layout.per_piece["wide"]
    return layout.with_lumen(np.where(wide, layout.lumen_um, capillary_um))


def shift_capillary(layout: F.Layout, by_um: float, least_um: float = 3.0) -> F.Layout:
    """Every piece that is no wide stroke with its lumen changed by `by_um` (on a layout with one lumen for
    all thin lines this is `change_capillary`; on one with lumens from ridge widths it keeps their differences)."""
    wide = layout.per_piece["wide"]
    lumen = np.where(wide, layout.lumen_um, np.maximum(least_um, layout.lumen_um + by_um))
    return layout.with_lumen(lumen, np.maximum(DEPTH_UM, 0.5 * lumen + 5.0))


def change_wide(layout: F.Layout, by_um: float, least_um: float = CAPILLARY_UM) -> F.Layout:
    """Every wide piece with its lumen changed by `by_um` (another widening of the stroke)."""
    wide = layout.per_piece["wide"]
    lumen = np.where(wide, np.maximum(least_um, layout.lumen_um + by_um), layout.lumen_um)
    return layout.with_lumen(lumen, np.maximum(DEPTH_UM, 0.5 * lumen + 5.0))


def change_depth(layout: F.Layout, depth_um: float) -> F.Layout:
    return layout.with_lumen(layout.lumen_um, np.maximum(depth_um, 0.5 * layout.lumen_um + 5.0))


def remove_stretches(layout: F.Layout, share: float = 0.1, how: str = "random", seed: int = 1) -> F.Layout:
    """The layout without a share of its thin stretches (by length): chosen at random, or the dimmest in the
    real picture (mean `brightness` of their pieces)."""
    stretch, wide = layout.per_piece["stretch"], layout.per_piece["wide"]
    length = np.hypot(layout.bx - layout.ax, layout.by - layout.ay)
    count = int(stretch.max()) + 1 if len(stretch) else 0
    total = np.bincount(stretch, weights=length, minlength=count)
    thin = np.bincount(stretch, weights=(~wide).astype(float), minlength=count) > 0
    if how == "random":
        order = np.random.default_rng([20261203, seed]).permutation(count)
    elif how == "dimmest":
        mean = np.bincount(stretch, weights=length * layout.per_piece["brightness"], minlength=count) / np.maximum(total, 1e-12)
        order = np.argsort(mean, kind="stable")
    else:
        raise ValueError("how is 'random' or 'dimmest'.")
    order = order[thin[order]]
    gone = np.zeros(count, dtype=bool)
    target = share * total[thin].sum()
    taken = np.cumsum(total[order])
    gone[order[: int(np.searchsorted(taken, target)) + 1]] = True if target > 0 else False
    return layout.take(~gone[stretch])


# ----------------------------------------------------------------------------- a lumen for every traced stretch, from the width of its own ridge


def stretch_widths(layout: F.Layout, picture: np.ndarray, um: float, reach_px: float = 6.0, least_px: float = 4.0) -> np.ndarray:
    """For every stretch of the layout the width at half height (um) of the picture's mean profile across it
    (the judge's rule for a thin line: half way between the peak and the gap on each side); NaN for wide
    stretches, stretches shorter than `least_px` and profiles without a peak. A profile is taken at the middle
    of every piece, across the piece, and made symmetric (the sense of a piece is arbitrary)."""
    img = np.asarray(picture, dtype=float)
    stretch, wide = layout.per_piece["stretch"], layout.per_piece["wide"]
    count = int(stretch.max()) + 1 if len(stretch) else 0
    out = np.full(count, np.nan)
    if count == 0:
        return out
    dx, dy = layout.bx - layout.ax, layout.by - layout.ay
    length = np.hypot(dx, dy)
    offsets = np.arange(-reach_px, reach_px + 1e-6, 0.25)
    # a profile about every pixel of every piece (a long piece gives several), each with the weight of its share of the piece
    parts = np.maximum(1, np.round(length).astype(int))
    piece = np.repeat(np.arange(len(length)), parts)
    first = np.cumsum(parts) - parts
    along = (np.arange(len(piece)) - first[piece] + 0.5) / parts[piece]
    safe = np.maximum(length, 1e-6)
    rows = layout.ay[piece] + along * dy[piece] - 0.5
    cols = layout.ax[piece] + along * dx[piece] - 0.5
    profiles = ms.sample_profiles(img, rows, cols, (dx / safe)[piece], (-dy / safe)[piece], offsets)  # across: (row, col) step (dx, -dy) / length
    profiles = 0.5 * (profiles + profiles[:, ::-1])
    weight = (length / parts)[piece]
    total = np.bincount(stretch, weights=length, minlength=count)
    thin = np.bincount(stretch, weights=wide.astype(float), minlength=count) == 0
    of_stretch = stretch[piece]
    order = np.argsort(of_stretch, kind="stable")
    bounds = np.searchsorted(of_stretch[order], np.arange(count + 1))
    for s in range(count):
        if not thin[s] or total[s] < least_px:
            continue
        index = order[bounds[s] : bounds[s + 1]]
        index = index[weight[index] > 1e-9]
        if len(index) == 0:
            continue
        m = ms.line_profile_measures(np.average(profiles[index], axis=0, weights=weight[index]), offsets, um)
        if m and np.isfinite(m.get("fwhm_um", np.nan)):
            out[s] = m["fwhm_um"]
    return out


def width_lumens(layout: F.Layout, picture: np.ndarray, um: float, curve: dict, capillary_um: float = CAPILLARY_UM, margin_um: float = 2.0) -> F.Layout:
    """The layout with a lumen for every thin stretch from the width of its own ridge in `picture`: the excess
    of that width over the picture's typical ridge (the median over the thin stretches, by length) is turned
    into a lumen by `curve` (excess_um -> lumen_um, measured on planted vessels: width_lumens.py); a stretch
    whose excess is under `margin_um`, or that has no width, keeps the capillary's lumen. Taking the excess
    lets a blur that the model does not have cancel. Wide pieces keep their lumens."""
    widths = stretch_widths(layout, picture, um)
    stretch, wide = layout.per_piece["stretch"], layout.per_piece["wide"]
    length = np.hypot(layout.bx - layout.ax, layout.by - layout.ay)
    count = len(widths)
    total = np.bincount(stretch, weights=length, minlength=count)
    have = np.isfinite(widths)
    lumen = layout.lumen_um.copy()
    info = dict(layout.what, lumens="from the width of each stretch's ridge", typical_ridge_um=None)
    if have.any():
        order = np.argsort(widths[have])
        cum = np.cumsum(total[have][order])
        typical = float(widths[have][order][np.searchsorted(cum, 0.5 * cum[-1])])
        excess = widths - typical
        fat = have & (excess >= margin_um)
        per_stretch = np.full(count, capillary_um)
        per_stretch[fat] = np.maximum(capillary_um, np.interp(excess[fat], curve["excess_um"], curve["lumen_um"]))
        lumen = np.where(wide, layout.lumen_um, per_stretch[stretch])
        info["typical_ridge_um"] = typical
    out = layout.with_lumen(lumen, np.maximum(DEPTH_UM, 0.5 * lumen + 5.0))
    out.what = info
    out.per_piece["ridge_um"] = np.where(wide, np.nan, widths[stretch]) if count else np.zeros(0)
    return out


# ----------------------------------------------------------------------------- files


def save_layout(path: Path, layout: F.Layout) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(path, pixels=layout.pixels, ax=layout.ax.astype(np.float32), ay=layout.ay.astype(np.float32), bx=layout.bx.astype(np.float32), by=layout.by.astype(np.float32),
                        lumen_um=layout.lumen_um.astype(np.float32), depth_um=np.asarray(layout.depth_um, dtype=np.float32), what=json.dumps(layout.what), **{f"pp_{k}": v for k, v in layout.per_piece.items()})  # fmt: skip


def load_layout(path: Path) -> F.Layout:
    with np.load(path) as z:
        per_piece = {k[3:]: z[k] for k in z.files if k.startswith("pp_")}
        return F.Layout(int(z["pixels"]), z["ax"].astype(float), z["ay"].astype(float), z["bx"].astype(float), z["by"].astype(float), z["lumen_um"].astype(float), z["depth_um"].astype(float), json.loads(str(z["what"])), per_piece)


def items(name: str, part: str | None = None) -> list[dict]:
    """The pictures of a set with their keys, in the parts of out/splits.json ("fit", "check" or None: both)."""
    parts = sp.parts()[name]
    keys = parts["fit"] + parts["check"] if part is None else parts[part]
    if name == "giarratano":
        found = {i["key"]: i for i in pc.giarratano()}
    elif name == "rose1":
        found = {i["key"]: i for i in pc.rose1_training()}
    elif name == "octagon":
        found = {i["key"]: i for i in rd.scans("triton_3mm")}
    elif name == "aroma":
        found = {i["key"]: i for i in sp.aroma_items()}
    else:
        raise ValueError(name)
    out = []
    for key in keys:
        item = dict(found[key])
        item["set"], item["part"] = name, "fit" if key in parts["fit"] else "check"
        out.append(item)
    return out


def layout_path(name: str, key: str, kind: str, slab: str = "superficial") -> Path:
    if name == "rose1":
        return RESTRICTED / "rose1" / f"{key}__{kind}__{slab}.npz"
    return OUT / name / (f"{key}__{kind}.npz" if slab == "superficial" else f"{key}__{kind}__{slab}.npz")


def rose_labels(key: str) -> dict:
    """The hand labels of a ROSE-1 training scan as masks (training folder only)."""
    assert key.startswith("train_")
    number = key.split("_")[1]
    root = rd.ROSE1
    read = lambda p: np.asarray(Image.open(p).convert("L")) > 127  # noqa: E731
    out = {"thin": read(root / "SVC" / "train" / "thin_gt" / f"{number}.tif"), "thick": read(root / "SVC" / "train" / "thick_gt" / f"{number}.tif"), "deep": read(root / "DVC" / "train" / "gt" / f"{number}.tif")}
    assert not any("test" in str(p) for p in (root / "SVC" / "train", root / "DVC" / "train"))
    return out


def build(name: str, limit: int | None = None) -> None:
    device = DEVICE_OF[name]
    rows = []
    todo = items(name)
    if name == "aroma" and limit is not None:  # the first `limit` of each part, in the order of the split lists
        todo = [i for part in ("fit", "check") for i in [j for j in todo if j["part"] == part][: (limit if part == "fit" else limit // 2)]]
    for item in todo:
        um, key = item["um"], item["key"]
        picture = rd.read_grey(item["slabs"]["superficial"])
        made = {}
        if name == "giarratano":
            label = np.asarray(Image.open(item["label"]).convert("L")) > 127
            made[("hand", "superficial")] = hand_layout(label, um, picture, what={"set": name, "key": key})
            made[("hand_blobs", "superficial")] = hand_layout(label, um, picture, what={"set": name, "key": key}, wide_run_px=1)
            made[("hand_smooth3", "superficial")] = hand_layout(label, um, picture, what={"set": name, "key": key}, passes=3)
            made[("self", "superficial")] = self_layout(picture, um, device, what={"set": name, "key": key}, whole=False)
        elif name == "rose1":
            labels = rose_labels(key)
            made[("hand", "superficial")] = hand_layout_two(labels["thin"], labels["thick"], um, picture, widening_um=AREA_WIDENING_UM, what={"set": name, "key": key})
            made[("hand_w14", "superficial")] = hand_layout_two(labels["thin"], labels["thick"], um, picture, what={"set": name, "key": key})
            made[("self", "superficial")] = self_layout(picture, um, device, what={"set": name, "key": key})
            deep = rd.read_grey(item["slabs"]["deep"])
            made[("hand", "deep")] = hand_layout_two(labels["deep"], None, um, deep, what={"set": name, "key": key, "slab": "deep"})
            made[("self", "deep")] = self_layout(deep, um, device, what={"set": name, "key": key, "slab": "deep"}, find_wide=False)
        else:
            made[("self", "superficial")] = self_layout(picture, um, device, what={"set": name, "key": key})
        for (kind, slab), layout in made.items():
            save_layout(layout_path(name, key, kind, slab), layout)
            wide = layout.per_piece["wide"]
            length = np.hypot(layout.bx - layout.ax, layout.by - layout.ay) * um * 1e-3
            area = (layout.pixels * um * 1e-3) ** 2
            rows.append({"set": name, "key": key, "part": item["part"], "kind": kind, "slab": slab, "pieces": layout.pieces(), "line_mm_per_mm2": float(length.sum() / area), "wide_mm_per_mm2": float(length[wide].sum() / area),
                         "wide_lumen_median_um": float(np.median(layout.lumen_um[wide])) if wide.any() else None, "stretches": int(layout.per_piece["stretch"].max()) + 1 if layout.pieces() else 0})  # fmt: skip
        print(f"{name} {key}: " + "; ".join(f"{k[0]} {k[1]} {v.pieces()} pieces" for k, v in made.items()), flush=True)
    table = HERE.parent / "out" / f"layouts_{name}.json"  # numbers only (also for ROSE-1)
    table.write_text(json.dumps(rows, indent=1) + "\n")
    for kind in sorted({r["kind"] for r in rows}):
        for slab in sorted({r["slab"] for r in rows}):
            sel = [r for r in rows if r["kind"] == kind and r["slab"] == slab]
            if sel:
                wl = [r["wide_lumen_median_um"] for r in sel if r["wide_lumen_median_um"] is not None]
                print(f"{name} {kind} {slab}: {len(sel)} layouts, line {np.median([r['line_mm_per_mm2'] for r in sel]):.1f} mm/mm2 (median), of it wide {np.median([r['wide_mm_per_mm2'] for r in sel]):.2f}, wide lumen {np.median(wl) if wl else float('nan'):.1f} um")


if __name__ == "__main__":
    build(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else None)
