"""Stage 3: what a real superficial slab holds. The curve of visible line against the cut, the tracer on
real and rendered pictures, layouts with lines added and removed, and regions of networks.

Everything is built on the colleagues' tool (octa/forms/code: forms, layouts, stats, cases) and fit library
(octa/forms/fit/code/fitlib.py), which are imported and not changed.

    measure(img, um, hand)         the curve L(c) (mm/mm2 of centre line at least c W bright, c = 0.20 .. 0.70;
                                   cont_measures.line_set, as stats.py calls it), the tracer (cut 0.25 W), its
                                   agreement with a hand skeleton, the floor
    add_lines(layout, share, ...)  the layout with lines at random places and directions
    INSTRUMENT                     the fitted instrument of stage 2 for the AngioVue (presets_fitted.json,
                                   variant fit) and its neighbours
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

HERE = Path(__file__).resolve().parent
CONTENT = HERE.parent
FORMS_DIR = CONTENT.parent
sys.path.insert(0, str(FORMS_DIR / "fit" / "code"))
import fitlib as fl  # noqa: E402
from fitlib import C, F, L, stats  # noqa: E402

cm, tr, rd, pc = stats.cm, L.tr, stats.rd, stats.pc
R = F.R
OUT = CONTENT / "out"
DEVICE = "angiovue_3mm"
UM = 3000.0 / 304
CUTS = tuple(float(c) for c in np.round(np.arange(0.20, 0.7001, 0.05), 2))
KEYS = tuple(f"L{c:.2f}" for c in CUTS)
ON_FOVEA = ("1", "6", "13", "17", "22", "27")  # regions that hold the avascular zone (continuity/real/out/tracer_giarratano.json: a hole of 100 um and more in the hand tracing)
FIT_PART = tuple(str(i) for i in range(1, 22))
CHECK_PART = tuple(str(i) for i in range(22, 31))

# The fitted instrument for the AngioVue (stage 2, fit/out/presets_fitted.json, the variant fit: smoothing at the
# preset's, looks_max 8, no correlation along depth, one Weibull variate). The count of looks is open, so both
# are carried; "published" keeps the published overlap constant 0.32 with the fitted CV.
INSTRUMENT = {
    "D17 fitted": ("W-D17", {"cv": 0.5202, "lnb": float(np.log(0.2273))}),
    "I1 fitted": ("W-I1", {"cv": 0.5033, "lnb": float(np.log(0.1888))}),
    "D17 published B": ("W-D17", {"cv": 0.5202, "lnb": float(np.log(0.32))}),
    "I1 published B": ("W-I1", {"cv": 0.5033, "lnb": float(np.log(0.32))}),
}
RULES = (F.Looks("d17"), F.Looks("i1"))


def display(floor: str = "export") -> F.Display:
    """The floor and display of the export "giarratano" (the renderer update's). floor: "export" as it is;
    "flat" the same floor without its growth with the tissue (scale_per_um 0); "none" no floor."""
    from dataclasses import replace

    d = C.display_of("giarratano")
    if floor == "export":
        return d
    if floor == "flat":
        return replace(d, noise=replace(d.noise, scale_per_um=0.0))
    if floor == "none":
        return replace(d, noise=None)
    if floor == "blur":  # the export's floor; the smoothing after the merge is 0.2 px more (see shoot)
        return d
    raise ValueError(floor)


def form_of(instrument: str, shown: F.Display, smooth_px: float, more_smooth_px: float = 0.0) -> tuple:
    name, theta = INSTRUMENT[instrument]
    form, shown, _ = fl.form_of(DEVICE, name, {**theta, "smooth": more_smooth_px}, shown, smooth_px)
    return form, shown


def shoot(scene, instrument: str, seed: int, floor: str = "export") -> np.ndarray:
    form, shown = form_of(instrument, display(floor), scene.device.smooth_px, 0.2 if floor == "blur" else 0.0)
    return F.acquire(scene, form, seed, shown, gain_v=fl.gain_of(form, scene.slab[1]))["image"]


# ----------------------------------------------------------------------------- the measures


def measure(img: np.ndarray, um: float = UM, hand: np.ndarray | None = None, far_px: float = 1.5) -> dict:
    """The curve, the tracer and the floor of a picture (a region, measured whole). `hand`: a one-pixel-wide
    set of centre lines (the skeleton of the hand tracing) against which the tracer's lines are held."""
    img = np.asarray(img, dtype=float)
    w = cm.white(img)
    full = np.ones(img.shape, dtype=bool)
    c = cm.crests(img, um, full, w)
    strand_list = cm.strands(c["crest"], c["brightness"])
    units = cm.strand_image(strand_list, img.shape)
    out = {"W": float(w)}
    for cut, key in zip(CUTS, KEYS):
        out[key] = float(cm.line_set(c, cut * w, full, um, units=units)["length_mm_per_mm2"])
    lines = tr.trace(img, um, w=w, crest=cm.crests(img, um, None, w))  # the tracer as run_tracer.py calls it (no region)
    t = cm.set_measures(lines, None, um, 2)
    out["tracer_mm"] = float(t["length_mm_per_mm2"])
    out["tracer_ends_per_mm"] = float(t.get("ends_per_mm", np.nan))
    fl_ = cm.floor(img, full, w, um)
    out["floor_level"], out["floor_grain"] = float(fl_["floor_level"]), float(fl_["floor_grain"])
    if hand is not None and hand.any():
        for tol in (1.0, 2.0):
            a = tr.agreement(lines, hand, tol)
            out[f"precision_{tol:g}px"], out[f"recall_{tol:g}px"] = a["a_in_b"], a["b_in_a"]
        to_hand = ndi.distance_transform_edt(~hand)
        to_mine = ndi.distance_transform_edt(~lines) if lines.any() else np.full(img.shape, 1e9)
        area_mm2 = t["area_mm2"]
        out["tracer_only_mm"] = float((lines & (to_hand > far_px)).sum() * um * 1e-3 / area_mm2)  # pixels x pixel size, as run_tracer.py counts
        out["hand_only_mm"] = float((hand & (to_mine > far_px)).sum() * um * 1e-3 / area_mm2)
        bright = c["brightness"] / w
        away = (to_hand > 2.5) & (to_mine > 2.5)
        out["level_away_from_lines"] = float(np.median(bright[away])) if away.any() else float("nan")
        far = to_hand > 2.5
        out["share_away_over_0.25"] = float((bright[far] >= 0.25).mean()) if far.any() else float("nan")
    return out


# ----------------------------------------------------------------------------- real regions


def real_regions() -> list[dict]:
    """The development regions 1 to 30 with picture, hand tracing and its skeleton (never a test region)."""
    out = []
    for item in pc.giarratano():
        assert 1 <= int(item["key"]) <= 30
        img = rd.read_grey(item["slabs"]["superficial"]).astype(float)
        label = np.asarray(Image.open(item["label"]).convert("L")) > 127
        out.append({"key": item["key"], "um": item["um"], "img": img, "label": label, "hand": tr.hand_skeleton(label), "on_fovea": item["key"] in ON_FOVEA,
                    "part": "fit" if item["key"] in FIT_PART else "check"})  # fmt: skip
    return out


def layout_of(key: str, kind: str = "hand_w") -> F.Layout:
    return L.load_layout(L.layout_path("giarratano", key, kind))


def line_mm_per_mm2(layout: F.Layout, um: float = UM) -> float:
    """Length of the layout's pieces inside the picture (clipped piece by piece at its middle) per area."""
    mx, my = 0.5 * (layout.ax + layout.bx), 0.5 * (layout.ay + layout.by)
    inside = (mx >= 0) & (mx <= layout.pixels) & (my >= 0) & (my <= layout.pixels)
    length = np.hypot(layout.bx - layout.ax, layout.by - layout.ay)[inside].sum() * um * 1e-3
    return float(length / (layout.pixels * um * 1e-3) ** 2)


# ----------------------------------------------------------------------------- lines added to a layout


def add_lines(layout: F.Layout, share: float, seed: int, lumen_um: float = L.CAPILLARY_UM, length_um: tuple = (60.0, 240.0), turn_deg: float = 8.0, um: float = UM, depth_um: float = L.DEPTH_UM) -> F.Layout:
    """The layout with lines added at random places and directions until the added length inside the picture
    is `share` of the layout's own. A line starts at a place drawn evenly from the picture and a border of
    half the longest line round it, has a direction drawn evenly, a length drawn evenly from `length_um`, and
    turns by a normal angle of SD `turn_deg` at every step of one pixel (a capillary is no ruler line). Every
    added piece has the lumen `lumen_um` and lies at `depth_um`; added lines are stretches of their own."""
    if share <= 0:
        return layout
    rng = np.random.default_rng([20261204, int(seed), int(round(1000 * share)), int(round(10 * lumen_um))])
    p = layout.pixels
    target = share * line_mm_per_mm2(layout, um) * (p * um * 1e-3) ** 2 * 1e3 / um  # pixels of length inside
    border = 0.5 * length_um[1] / um
    ax, ay, bx, by, stretch = [], [], [], [], []
    done, number = 0.0, int(layout.per_piece["stretch"].max()) + 1 if layout.pieces() else 0
    while done < target:
        x, y = rng.uniform(-border, p + border, 2)
        heading = rng.uniform(0.0, 2.0 * np.pi)
        steps = int(round(rng.uniform(*length_um) / um))
        for _ in range(steps):
            heading += np.radians(turn_deg) * rng.standard_normal()
            x2, y2 = x + np.cos(heading), y + np.sin(heading)
            mx, my = 0.5 * (x + x2), 0.5 * (y + y2)
            if 0 <= mx <= p and 0 <= my <= p:
                done += 1.0
            ax.append(x), ay.append(y), bx.append(x2), by.append(y2), stretch.append(number)
            x, y = x2, y2
        number += 1
    n = len(ax)
    per_piece = {}
    for k, v in layout.per_piece.items():
        v = np.asarray(v)
        fill = {"wide": np.zeros(n, dtype=bool), "stretch": np.array(stretch, dtype=np.int64)}.get(k, np.full(n, np.nan))
        per_piece[k] = np.concatenate([v, fill.astype(v.dtype) if k in ("wide", "stretch") else fill])
    depth = np.broadcast_to(np.asarray(layout.depth_um, dtype=float), layout.ax.shape)
    return F.Layout(p, np.r_[layout.ax, ax], np.r_[layout.ay, ay], np.r_[layout.bx, bx], np.r_[layout.by, by], np.r_[layout.lumen_um, np.full(n, lumen_um)],
                    np.r_[depth, np.full(n, max(depth_um, 0.5 * lumen_um + 5.0))], dict(layout.what, added_share=share, added_lumen_um=lumen_um), per_piece)  # fmt: skip


def duplicate_under(layout: F.Layout, share: float, seed: int, depth_um: float = 80.0, lumen_um: float = L.CAPILLARY_UM) -> F.Layout:
    """The layout with a second capillary under a share of its thin stretches (by length, chosen at random):
    the same course, 30 um deeper. Length that a picture taken from above cannot count as a line of its own."""
    stretch, wide = layout.per_piece["stretch"], layout.per_piece["wide"]
    length = np.hypot(layout.bx - layout.ax, layout.by - layout.ay)
    count = int(stretch.max()) + 1
    total = np.bincount(stretch, weights=length * (~wide), minlength=count)
    order = np.random.default_rng([20261204, int(seed), 77]).permutation(count)
    order = order[total[order] > 0]
    chosen = np.zeros(count, dtype=bool)
    chosen[order[: int(np.searchsorted(np.cumsum(total[order]), share * total.sum())) + 1]] = True
    pick = chosen[stretch] & ~wide
    n = int(pick.sum())
    per_piece = {}
    for k, v in layout.per_piece.items():
        v = np.asarray(v)
        per_piece[k] = np.concatenate([v, v[pick]])
    depth = np.broadcast_to(np.asarray(layout.depth_um, dtype=float), layout.ax.shape)
    return F.Layout(layout.pixels, np.r_[layout.ax, layout.ax[pick]], np.r_[layout.ay, layout.ay[pick]], np.r_[layout.bx, layout.bx[pick]], np.r_[layout.by, layout.by[pick]],
                    np.r_[layout.lumen_um, np.full(n, lumen_um)], np.r_[depth, np.full(n, depth_um)], dict(layout.what, doubled_share=share), per_piece)  # fmt: skip


def layout_case(base: F.Layout, case: str, seed: int) -> F.Layout:
    """A named change of a layout: "base"; "add10", "add25", "add50", "add100" (lines added at the capillary's
    lumen); "add50@4.5" (added lines with another lumen); "add50short", "add50long" (other lengths of the added
    lines); "less10", "less25" (stretches taken out at random); "dim10", "dim25" (the dimmest stretches taken
    out); a suffix "+1um" or "-1um" shifts every thin lumen after that."""
    shift = 0.0
    for tag, value in (("+1um", 1.0), ("-1um", -1.0)):
        if case.endswith(tag):
            case, shift = case[: -len(tag)], value
    if case == "base":
        lay = base
    elif case.startswith("dup"):
        lay = duplicate_under(base, float(case[3:]) / 100.0, seed)
    elif case.startswith("add"):
        body = case[3:]
        lumen, lengths = L.CAPILLARY_UM, (60.0, 240.0)
        if "@" in body:
            body, lum = body.split("@")
            lumen = float(lum)
        if body.endswith("short"):
            body, lengths = body[:-5], (30.0, 90.0)
        elif body.endswith("long"):
            body, lengths = body[:-4], (300.0, 600.0)
        lay = add_lines(base, float(body) / 100.0, seed, lumen, lengths)
    elif case.startswith("less"):
        lay = L.remove_stretches(base, float(case[4:]) / 100.0, "random", seed)
    elif case.startswith("dim"):
        lay = L.remove_stretches(base, float(case[3:]) / 100.0, "dimmest", seed)
    else:
        raise ValueError(case)
    return L.shift_capillary(lay, shift) if shift else lay


def scene_of(layout: F.Layout, key: str = ""):
    return F.layout_scene(layout, DEVICE, rules=RULES, keep_cover=False, name=key)
