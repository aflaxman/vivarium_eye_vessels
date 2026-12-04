"""Labels of a rendering, all from the network (decision 4), in the geometry of the picture.

    import labels as lb
    out = lb.labels(scene, shot)          # dict name -> array

Two grids: the acquisition grid of the picture ("" suffix) and the fine grid, four times finer
("_fine"). A label passes through the displacement of the B-scans of its acquisition, so it lies
on the vessels of the picture; where two merged volumes disagree, a soft label is their mean and
"doubling" says by how much. Kinds: 1 artery, 2 vein, 3 capillary. Beds as in the exchange format.

Exact (anatomy)
  lumen_<slab>[_fine]        share of the pixel inside a lumen of the slab (float32 0..1)
  lumen_artery, lumen_vein, lumen_capillary[_fine]   the same by kind, all slabs
  bed_<n>[_fine]             the same by bed (0 nerve fibre layer, 1 superficial, 2 intermediate, 3 deep, 4 connecting)
  centreline_<slab>_fine     radius (um) of the vessel on its centre line, 0 elsewhere
  centreline_kind_fine       kind on the centre line (0 none)
  calibre_fine               radius (um) of the widest lumen that covers the pixel, 0 outside every lumen
  zone_<slab>[_fine]         avascular zone of the slab (bool)
What a grader of the picture would draw
  visible_<slab>[_fine]      the vessels whose ridge is above the visibility threshold of the scan, each as wide
                             as its noise-free cross-section at half height (bool)
  visible_kind_<slab>        kind of the brightest vessel of the slab at a visible pixel (0 none)
  zone_visible_<slab>        avascular zone as it can be outlined on the picture (bool)
Policies of public data sets (acquisition grid, bool)
  policy_octa500_large       strokes along vessels above the calibre cut, on the slab "all"
  policy_rose_thick, policy_rose_thin, policy_rose   ROSE-1 on the superficial slab
  policy_rose_deep           ROSE-1 on the deep slab: centre lines of the plainest vessels
  policy_giarratano          every visible vessel of the superficial slab
Artifacts (acquisition grid)
  replica, replica_left      pixels of the deep slab that show a tail before and after the removal
  removed_flow               in situ flow of the deep slab that the removal took away
  shadow                     attenuation under vessels (float32, 1: none)
  white_lines, blink, band_gain, displacement_um, doubling_um, reflectance_log10
"""
from __future__ import annotations

import numpy as np
from scipy import ndimage as ndi
from scipy import special

import instrument as oi
import raster

POLICY = {
    # OCTA-500: strokes 2.25 pixels wide at both samplings (prior_work_verified, row 24); the cut is the
    # radius above which Kreitner et al. label (9.9 um) and gives 2.8-3.1 mm/mm^2 of labelled length
    "octa500_radius_um": 9.9,
    "octa500_stroke_px": 2.25,
    # ROSE-1, measured on its 39 SVC labels (restricted data, numbers only): thick strokes 2.6 px along
    # 5.9 mm/mm^2, one-pixel lines along 10.0 mm/mm^2; deep slab: one-pixel lines along 1.07 mm/mm^2
    "rose_thick_radius_um": 4.5,
    "rose_thick_stroke_px": 2.6,
    "rose_thin_mm_per_mm2": 10.0,
    "rose_deep_mm_per_mm2": 1.07,
}


def _sample_fine(fine: np.ndarray, grid: raster.Grid, events: dict, fast_axis: int) -> np.ndarray:
    """A fine map in the geometry of one volume: every B-scan (a strip of grid.sub fine lines) displaced."""
    m, s, n = grid.margin * grid.sub, grid.sub, grid.acquisition
    base = m + np.arange(n * s)
    scan = np.arange(n * s) // s
    if fast_axis == 1:
        rows = np.clip(base[:, None] + events["dy"][scan][:, None], 0, grid.n - 1) + np.zeros((1, n * s), dtype=int)
        cols = np.clip(base[None, :] + events["dx"][scan][:, None], 0, grid.n - 1)
    else:
        rows = np.clip(base[:, None] + events["dy"][scan][None, :], 0, grid.n - 1)
        cols = np.clip(base[None, :] + events["dx"][scan][None, :], 0, grid.n - 1) + np.zeros((n * s, 1), dtype=int)
    return fine[rows, cols]


def _block(fine: np.ndarray, sub: int, how: str) -> np.ndarray:
    n = fine.shape[0] // sub
    block = fine.reshape(n, sub, n, sub)
    return {"mean": block.mean(axis=(1, 3)), "max": block.max(axis=(1, 3)), "any": block.any(axis=(1, 3))}[how]


def visibility_threshold(preset: oi.Preset, slab: str, signal: float = 0.0, quantile: float = 0.975) -> float:
    """Value that the static noise of the slab stays below in 97.5 % of the pixels at the edge of the
    avascular zone (the noise threshold of Gao 2016), for the signal strength of the scan."""
    return preset.background[slab].quantile(quantile, oi.PIT_EDGE, float(oi.background_gain(signal)))


def _zone(free: np.ndarray, seed_rc: tuple[int, int], gap_px: float) -> np.ndarray:
    """Component of `free` (no vessel) round the fovea that stays connected through openings wider
    than gap_px; grown back by gap_px / 2."""
    half = max(1, int(round(gap_px / 2)))
    core = ndi.binary_erosion(free, structure=ndi.generate_binary_structure(2, 1), iterations=half)
    labelled, _ = ndi.label(core)
    r, c = seed_rc
    if not (0 <= r < free.shape[0] and 0 <= c < free.shape[1]) or labelled[r, c] == 0:
        return np.zeros_like(free)
    return ndi.binary_dilation(labelled == labelled[r, c], structure=ndi.generate_binary_structure(2, 1), iterations=half) & free


def _length_selection(seg: raster.Segments, score: np.ndarray, target_mm_per_mm2: float, area_mm2: float) -> np.ndarray:
    """The segments with the highest score whose length adds up to the target length per area."""
    length = np.hypot(seg.xb - seg.xa, seg.yb - seg.ya)
    order = np.argsort(-score, kind="stable")
    total = np.cumsum(length[order])
    keep = np.zeros(len(seg), dtype=bool)
    keep[order[total <= target_mm_per_mm2 * area_mm2]] = True
    return keep


def labels(scene: oi.Scene, shot: oi.Shot, fine: bool = True) -> dict:
    preset, grid = scene.preset, scene.grid
    sub = grid.sub
    volumes = shot.parts["volumes"]
    out: dict = {}
    empty = np.zeros((grid.n, grid.n), np.float32)

    def in_picture(fine_map: np.ndarray) -> np.ndarray:
        """Mean over the merged volumes of the displaced fine map (field only)."""
        return np.mean([_sample_fine(fine_map, grid, e, axis) for e, axis in volumes], axis=0).astype(np.float32)

    def put(name: str, fine_map: np.ndarray, how: str = "mean") -> None:
        if fine:
            out[name + "_fine"] = fine_map
        out[name] = _block(fine_map, sub, how)

    # ---- exact lumen, by slab, kind and bed
    cover = {}
    for slab in oi.SLABS:
        own = scene.layers_of(slab)
        cover[slab] = in_picture(np.max([scene.layers[i]["coverage"] for i in own], axis=0) if own else empty)
        put(f"lumen_{slab}", cover[slab])
    seg = scene.segments
    by_kind = {}
    for kind, name in ((raster.ARTERY, "artery"), (raster.VEIN, "vein"), (raster.CAPILLARY, "capillary")):
        by_kind[name] = in_picture(raster.coverage(grid, seg.take(seg.kind == kind)))
        put(f"lumen_{name}", by_kind[name])
    for bed in sorted(set(seg.bed.tolist())):
        put(f"bed_{bed}", in_picture(np.max([layer["coverage"] for layer in scene.layers if layer["bed"] == bed], axis=0)))

    # ---- centre lines and calibre (first volume's geometry: lines do not average)
    first_events, first_axis = volumes[0]
    slab_of_segment = scene.layer_model.slab_of(seg.depth)
    radius_um = 1000.0 * seg.radius
    for slab, wanted in (("superficial", (0,)), ("deep", (1,)), ("all", (0, 1))):
        chosen = np.isin(slab_of_segment, wanted)
        line = _sample_fine(raster.centre_lines(grid, seg.take(chosen), radius_um[chosen]), grid, first_events, first_axis)
        if fine:
            out[f"centreline_{slab}_fine"] = line
        out[f"centreline_{slab}"] = _block(line, sub, "max")
    kind_line = _sample_fine(raster.centre_lines(grid, seg, seg.kind.astype(float)), grid, first_events, first_axis)
    if fine:
        out["centreline_kind_fine"] = kind_line.astype(np.uint8)
    out["centreline_kind"] = _block(kind_line, sub, "max").astype(np.uint8)
    calibre = _sample_fine(raster.widest(grid, seg, radius_um), grid, first_events, first_axis)
    if fine:
        out["calibre_fine"] = calibre
    out["calibre"] = _block(calibre, sub, "max")

    # ---- what a grader would draw: a vessel whose ridge stands above what hides it in this scan (the static
    # noise, the black level of the display and, in a deep slab, what the removal leaves of the tails), as wide
    # as its own noise-free cross-section is at half height
    smooth_fine = preset.smooth_px * sub
    beam = float(np.hypot(preset.beam_fwhm_um, shot.strengths["defocus_um"]))
    layer_kind = np.array([0 if layer["group"] == "large" else raster.CAPILLARY for layer in scene.layers] + [0])
    side = grid.acquisition * sub
    layer_signal, layer_nearest = {}, {}
    for i, layer in enumerate(scene.layers):
        value = np.mean([_sample_fine(scene.signal(i, beam, axis), grid, events, axis) for events, axis in volumes], axis=0).astype(np.float32)
        layer_signal[i] = ndi.gaussian_filter(value, smooth_fine) if smooth_fine > 0 else value
        lines = _sample_fine(raster.centre_lines(grid, layer["segments"], np.ones(len(layer["segments"]))), grid, first_events, first_axis) > 0
        layer_nearest[i] = ndi.distance_transform_edt(~lines, return_distances=False, return_indices=True) if lines.any() else None
    visible_fine, clean_fine = {}, {}
    for slab in oi.SLABS:
        own = scene.layers_of(slab)
        d = preset.display[slab]
        threshold = max(visibility_threshold(preset, slab, shot.strengths["signal"]), d.black + (d.white - d.black) / 255.0, 1e-3)
        amount = preset.unsharp_amount * shot.strengths["processing"]
        if amount > 0:  # the export subtracts the local level from vessel and noise alike
            level = preset.background[slab].quantile(0.5, oi.PIT_EDGE, float(oi.background_gain(shot.strengths["signal"])))
            threshold = max(threshold - amount * level, d.black + (d.white - d.black) / 255.0, 1e-3)
        visible = np.zeros((side, side), dtype=bool)
        best = np.zeros((side, side), dtype=np.float32)
        top = np.full((side, side), len(scene.layers))
        for i in own:
            value = layer_signal[i]
            # the ridge of the vessel that a pixel belongs to: the value on the nearest centre line of its layer
            ridge = value[layer_nearest[i][0], layer_nearest[i][1]] if layer_nearest[i] is not None else np.zeros_like(value)
            drawn = (value >= 0.5 * ridge) & (ridge >= threshold)
            if slab == "deep" and preset.removal == "resolved" and "superficial" in clean_fine:
                drawn &= ridge > preset.removal_alpha * preset.tail_weight * shot.strengths["tails"] * clean_fine["superficial"]
            top = np.where(drawn & (value > best), i, top)
            best = np.where(drawn, np.maximum(best, value), best)
            visible |= drawn
        clean_fine[slab] = np.max([layer_signal[i] for i in own], axis=0) if own else np.zeros((side, side), dtype=np.float32)
        visible_fine[slab] = visible
        put(f"visible_{slab}", visible, "mean")
        out[f"visible_{slab}"] = out[f"visible_{slab}"] >= 0.5
        out[f"visible_threshold_{slab}"] = float(threshold)
        # arteries and veins share a layer: they are told apart by the nearer lumen
        reach = ndi.maximum_filter(by_kind["artery"], size=2 * sub + 1) >= ndi.maximum_filter(by_kind["vein"], size=2 * sub + 1)
        kind_map = layer_kind[top]
        kind_map = np.where(kind_map == 0, np.where(reach, raster.ARTERY, raster.VEIN), kind_map)
        kind_map = np.where(visible, kind_map, 0).astype(np.uint8)
        out[f"visible_kind_{slab}"] = kind_map[sub // 2 :: sub, sub // 2 :: sub]

    # ---- avascular zone: exact and as it can be outlined
    fovea = np.array(scene.meta.get("anat", {}).get("fovea", [0.0, 0.0]), dtype=float)
    u, v = grid.to_fine(fovea[0], fovea[1])
    seed_rc = (int(v) - grid.margin * sub, int(u) - grid.margin * sub)
    gap_px = 30.0 / (1000.0 * grid.p)
    for slab in oi.SLABS:
        exact = _zone(cover[slab] < 0.25, seed_rc, gap_px)
        put(f"zone_{slab}", exact, "mean")
        out[f"zone_{slab}"] = out[f"zone_{slab}"] >= 0.5
        # on the picture an opening is closed by eye where it is narrower than the meshes are wide (60 um)
        out[f"zone_visible_{slab}"] = _block(_zone(~visible_fine[slab], seed_rc, 2 * gap_px), sub, "mean") >= 0.5

    # ---- labelling policies of public data sets
    area = preset.field_mm**2
    inside = (np.abs(0.5 * (seg.xa + seg.xb) - grid.centre[0]) <= preset.field_mm / 2) & (np.abs(0.5 * (seg.ya + seg.yb) - grid.centre[1]) <= preset.field_mm / 2)
    large = seg.kind != raster.CAPILLARY
    length = np.hypot(seg.xb - seg.xa, seg.yb - seg.ya)

    def stroke(chosen: np.ndarray, width_px: float) -> np.ndarray:
        return _sample_fine(raster.strokes(grid, seg.take(chosen), width_px * sub), grid, first_events, first_axis)

    def footprint(chosen: np.ndarray) -> np.ndarray:
        """Lumen of the chosen vessels widened as the instrument widens it (visible part of their own signal)."""
        o = ndi.gaussian_filter(raster.coverage(grid, seg.take(chosen)), beam / 2.3548 / (1000.0 * grid.p))
        s = oi.overlap_law(np.clip(o, 0, 1), preset.overlap_b)
        return _sample_fine(ndi.gaussian_filter(s, smooth_fine) >= 0.5, grid, first_events, first_axis)

    def lines_of(chosen: np.ndarray) -> np.ndarray:
        return _sample_fine(raster.centre_lines(grid, seg.take(chosen), np.ones(int(chosen.sum()))), grid, first_events, first_axis) > 0

    def longest(candidates: np.ndarray, target_mm_per_mm2: float) -> np.ndarray:
        chosen = np.zeros(len(seg), dtype=bool)
        index = np.nonzero(candidates)[0]
        chosen[index[_length_selection(seg.take(candidates), seg.radius[candidates], target_mm_per_mm2, area)]] = True
        return chosen

    cut = large & (radius_um >= POLICY["octa500_radius_um"])
    out["policy_octa500_large"] = _block(stroke(cut, POLICY["octa500_stroke_px"]) | footprint(cut), sub, "mean") >= 0.5
    out["policy_octa500_length_mm_per_mm2"] = float(length[cut & inside].sum() / area)
    superficial = slab_of_segment == 0
    thick = superficial & (radius_um >= POLICY["rose_thick_radius_um"]) & large
    out["policy_rose_thick"] = _block(stroke(thick, POLICY["rose_thick_stroke_px"]) | footprint(thick), sub, "mean") >= 0.5
    out["policy_rose_thin"] = _block(lines_of(longest(superficial & ~large & inside, POLICY["rose_thin_mm_per_mm2"])), sub, "any")
    out["policy_rose"] = out["policy_rose_thick"] | out["policy_rose_thin"]
    out["policy_rose_deep"] = _block(lines_of(longest((slab_of_segment == 1) & inside, POLICY["rose_deep_mm_per_mm2"])), sub, "any")
    out["policy_giarratano"] = out["visible_superficial"]

    # ---- where each artifact acted
    for name in ("replica", "replica_left", "removed_flow", "shadow", "white_lines", "row_raise", "blink", "band_gain", "displacement_um", "reflectance_log10", "vignette", "tilt", "floaters"):
        if name in shot.parts:
            out[name] = shot.parts[name]
    if len(volumes) == 2:
        (e0, _), (e1, _) = volumes
        n = preset.pixels
        dx = e0["dx"][:, None] - e1["dx"][None, :]
        dy = e0["dy"][:, None] - e1["dy"][None, :]
        out["doubling_um"] = (np.hypot(dx, dy) * 1000.0 * grid.p).astype(np.float32).reshape(n, n)
    return out
