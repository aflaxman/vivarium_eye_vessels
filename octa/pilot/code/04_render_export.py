"""Stage 4: networks through the picture-plane instrument prototype ("export"), AngioVue 3 mm preset.

    /opt/vev/bin/python -I -B 04_render_export.py render NETWORK SEED [SEED ...]
    /opt/vev/bin/python -I -B 04_render_export.py verify NETWORK SEED      checks on one eye; writes no set

(-I -B as the prototype's README asks: nothing but the standard library, the installed packages and
the two folders that this script names is on the import path.)

For every eye four acquisitions: strengths from the prototype's own sampler, randomise.draw(preset,
acquisition seed) with its defaults (amount 1, population "clinic"), rendered with the same seed
(common.acquisition_seed: the same for every network and for the other instrument). The superficial
slab and the deep complex after the device's projection removal go to sets/NETWORK_export_svc and
sets/NETWORK_export_dvc; even seeds are mirrored. An acquisition whose record and files exist is skipped.

Labels:
  all     the prototype's policy_giarratano (= visible_superficial), its own code
  thick   the prototype's policy_rose_thick, its own code
  thin    centre lines of the vessels that the prototype's policy_rose_thin and policy_rose_thick choose,
          drawn by the pilot's drawer in the geometry of the first volume, as the prototype draws its lines
  large   the pilot's rule (label_rules.large_vessels), strokes 2.3 px wide, same geometry
  deep slab, thin   the pilot's rule (label_rules.deep_ring), centre lines, same geometry

No file of the prototype is changed. Two things are done from here:
  - the prototype's layer model is two flat depths (0.091 and 0.200 mm). The eye's own boundaries are
    brought to it by handing the scene a copy of the node table whose depth is the slab coordinate of
    label_rules.Bounds: below 0.091 exactly where a node is below the superficial slab of the eye, below
    0.200 exactly where it is below the deep complex. The prototype uses depth for nothing else than
    the slab of a segment, the place where a segment is cut at a slab boundary and the order of layers.
  - noise-free layer signals that the prototype keeps for a defocused beam are dropped after the
    acquisition (they are recomputed when needed; this only bounds the memory).
The share of the slab present at a place (the pit profile of the background) is the prototype's own:
its profile round the outline of the avascular zone that the network's description carries.
"""

from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))  # python -I leaves the folder of the script out
sys.path.insert(0, str(HERE / "proto" / "export"))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy import ndimage as ndi  # noqa: E402

import common as c  # noqa: E402
import instrument as oi  # noqa: E402  (the prototype's)
import label_rules as lr  # noqa: E402
import labels as lb  # noqa: E402  (the prototype's)
import randomise  # noqa: E402  (the prototype's)
import raster  # noqa: E402  (the prototype's)

PRESET = oi.PRESETS["angiovue_3mm"]
SLABS = ("superficial", "deep")  # "deep" is the deep complex after the device's projection removal


def load_network(network: str, seed: int):
    prefix = c.network_prefix(network, seed)
    nodes = pd.read_parquet(f"{prefix}_nodes.parquet")
    segments = pd.read_parquet(f"{prefix}_segments.parquet")
    meta = json.loads(Path(f"{prefix}.json").read_text())
    return nodes, segments, meta, lr.Bounds(f"{prefix}_bounds.npz")


def make_scene(nodes: pd.DataFrame, segments: pd.DataFrame, meta: dict, bounds: lr.Bounds) -> oi.Scene:
    flat = nodes[["x", "y", "depth"]].copy()  # a copy: the tables of the network are never changed
    flat["depth"] = bounds.slab_coordinate(nodes["x"].to_numpy(), nodes["y"].to_numpy(), nodes["depth"].to_numpy())
    return oi.Scene(flat, segments, meta, PRESET)


def bands_of(shot: oi.Shot) -> list[lr.Band]:
    """The displacement of the B-scans of the first volume (rows; in quarter pixels) as shifts of the
    picture's content: picture row r shows the eye dy[r] quarter pixels further down and dx[r] to the right."""
    events, fast_axis = shot.parts["volumes"][0]
    if fast_axis != 1:
        raise ValueError("the first volume is expected to be the x-fast one")
    sub = 4
    return lr.bands_of_rows(-events["dx"] / sub, -events["dy"] / sub)


def prototype_labels(scene: oi.Scene, shot: oi.Shot) -> dict:
    """The lines of labels.labels that make the labels of the superficial slab that the pilot uses
    (the whole function makes 63 arrays; `verify` compares these with its output)."""
    preset, grid = scene.preset, scene.grid
    sub = grid.sub
    volumes = shot.parts["volumes"]
    first_events, first_axis = volumes[0]
    seg = scene.segments
    slab_of_segment = scene.layer_model.slab_of(seg.depth)
    radius_um = 1000.0 * seg.radius
    smooth_fine = preset.smooth_px * sub
    beam = float(np.hypot(preset.beam_fwhm_um, shot.strengths["defocus_um"]))
    side = grid.acquisition * sub

    # what a grader would draw, superficial slab
    own = scene.layers_of("superficial")
    d = preset.display["superficial"]
    threshold = max(lb.visibility_threshold(preset, "superficial", shot.strengths["signal"]), d.black + (d.white - d.black) / 255.0, 1e-3)
    amount = preset.unsharp_amount * shot.strengths["processing"]
    if amount > 0:
        level = preset.background["superficial"].quantile(0.5, oi.PIT_EDGE, float(oi.background_gain(shot.strengths["signal"])))
        threshold = max(threshold - amount * level, d.black + (d.white - d.black) / 255.0, 1e-3)
    visible = np.zeros((side, side), dtype=bool)
    for i in own:
        layer = scene.layers[i]
        value = np.mean([lb._sample_fine(scene.signal(i, beam, axis), grid, events, axis) for events, axis in volumes], axis=0).astype(np.float32)
        value = ndi.gaussian_filter(value, smooth_fine) if smooth_fine > 0 else value
        lines = lb._sample_fine(raster.centre_lines(grid, layer["segments"], np.ones(len(layer["segments"]))), grid, first_events, first_axis) > 0
        if lines.any():
            nearest = ndi.distance_transform_edt(~lines, return_distances=False, return_indices=True)
            ridge = value[nearest[0], nearest[1]]
        else:
            ridge = np.zeros_like(value)
        visible |= (value >= 0.5 * ridge) & (ridge >= threshold)
    out = {"visible_superficial": lb._block(visible, sub, "mean") >= 0.5, "visible_threshold_superficial": float(threshold)}

    # the ROSE-1 policy of the superficial slab
    superficial = slab_of_segment == 0
    large = seg.kind != raster.CAPILLARY
    thick = superficial & (radius_um >= lb.POLICY["rose_thick_radius_um"]) & large
    stroke = lb._sample_fine(raster.strokes(grid, seg.take(thick), lb.POLICY["rose_thick_stroke_px"] * sub), grid, first_events, first_axis)
    o = ndi.gaussian_filter(raster.coverage(grid, seg.take(thick)), beam / 2.3548 / (1000.0 * grid.p))
    s = oi.overlap_law(np.clip(o, 0, 1), preset.overlap_b)
    footprint = lb._sample_fine(ndi.gaussian_filter(s, smooth_fine) >= 0.5, grid, first_events, first_axis)
    out["policy_rose_thick"] = lb._block(stroke | footprint, sub, "mean") >= 0.5
    area = preset.field_mm**2
    inside = (np.abs(0.5 * (seg.xa + seg.xb) - grid.centre[0]) <= preset.field_mm / 2) & (np.abs(0.5 * (seg.ya + seg.yb) - grid.centre[1]) <= preset.field_mm / 2)
    candidates = superficial & ~large & inside
    thin = np.zeros(len(seg), dtype=bool)
    index = np.nonzero(candidates)[0]
    thin[index[lb._length_selection(seg.take(candidates), seg.radius[candidates], lb.POLICY["rose_thin_mm_per_mm2"], area)]] = True
    out["thick_chosen"], out["thin_chosen"] = thick, thin
    out["segments_in_superficial_slab"] = int(superficial.sum())
    out["capillary_candidates_mm_per_mm2"] = float(np.hypot(seg.xb - seg.xa, seg.yb - seg.ya)[candidates].sum() / area)
    return out


def prototype_thin_lines(scene: oi.Scene, shot: oi.Shot, chosen: np.ndarray) -> np.ndarray:
    """policy_rose_thin as the prototype draws it (lines on the fine grid, a pixel marked when any of
    its 16 fine pixels is): only to compare with labels.labels."""
    grid, seg = scene.grid, scene.segments
    first_events, first_axis = shot.parts["volumes"][0]
    lines = lb._sample_fine(raster.centre_lines(grid, seg.take(chosen), np.ones(int(chosen.sum()))), grid, first_events, first_axis) > 0
    return lb._block(lines, grid.sub, "any")


def prototype_large(scene: oi.Scene, shot: oi.Shot) -> np.ndarray:
    """The prototype's policy_octa500_large (2.25 px strokes joined with the visible footprint): only for
    the comparison with the pilot's rule."""
    preset, grid, seg = scene.preset, scene.grid, scene.segments
    sub = grid.sub
    first_events, first_axis = shot.parts["volumes"][0]
    beam = float(np.hypot(preset.beam_fwhm_um, shot.strengths["defocus_um"]))
    cut = (seg.kind != raster.CAPILLARY) & (1000.0 * seg.radius >= lb.POLICY["octa500_radius_um"])
    stroke = lb._sample_fine(raster.strokes(grid, seg.take(cut), lb.POLICY["octa500_stroke_px"] * sub), grid, first_events, first_axis)
    o = ndi.gaussian_filter(raster.coverage(grid, seg.take(cut)), beam / 2.3548 / (1000.0 * grid.p))
    s = oi.overlap_law(np.clip(o, 0, 1), preset.overlap_b)
    footprint = lb._sample_fine(ndi.gaussian_filter(s, preset.smooth_px * sub) >= 0.5, grid, first_events, first_axis)
    return lb._block(stroke | footprint, sub, "mean") >= 0.5


def make_labels(scene: oi.Scene, shot: oi.Shot, mine: lr.Net, with_prototype_large: bool = False) -> tuple[dict, dict]:
    proto = prototype_labels(scene, shot)
    bands = bands_of(shot)
    seg = scene.segments
    traced = proto["thin_chosen"] | proto["thick_chosen"]
    ring, ring_info = lr.deep_ring(mine)
    large = lr.large_vessels(mine)
    labels = {
        "svc": {
            "all": proto["visible_superficial"],
            "thick": proto["policy_rose_thick"],
            "thin": lr.draw_lines(seg.xa, seg.ya, seg.xb, seg.yb, traced, bands),
            "large": lr.draw_strokes(mine.xa, mine.ya, mine.xb, mine.yb, large, lr.LARGE_STROKE_PX, bands),
        },
        "dvc": {"thin": lr.draw_lines(mine.xa, mine.ya, mine.xb, mine.yb, ring, bands)},
    }
    field = mine.in_field(c.CENTRE)
    info = dict(
        ring=ring_info,
        bands=len(bands),
        largest_shift_px=float(max(max(abs(b[2]), abs(b[3])) for b in bands)),
        visible_threshold_superficial=proto["visible_threshold_superficial"],
        segments_in_superficial_slab=proto["segments_in_superficial_slab"],
        capillary_candidates_mm_per_mm2=proto["capillary_candidates_mm_per_mm2"],
        thin_lines_of_capillary_policy_mm_per_mm2=lr.line_length_mm_per_mm2(lr.draw_lines(seg.xa, seg.ya, seg.xb, seg.yb, proto["thin_chosen"], bands)),
        large_vessels_mm_per_mm2=float(mine.length[large & field].sum() / c.SIDE_MM**2),
        ring_vessels_mm_per_mm2_of_image=float(mine.length[ring & field].sum() / c.SIDE_MM**2),
    )
    if with_prototype_large:
        info["prototype_octa500_large_fraction"] = float(prototype_large(scene, shot).mean())
    return labels, info


def fractions(labels: dict) -> dict:
    svc, dvc = labels["svc"], labels["dvc"]
    return dict(
        all=float(svc["all"].mean()),
        large=float(svc["large"].mean()),
        thick=float(svc["thick"].mean()),
        thin=float(svc["thin"].mean()),
        thick_or_thin=float((svc["thick"] | svc["thin"]).mean()),
        thin_off_thick=float((svc["thin"] & ~svc["thick"]).mean()),
        thin_mm_per_mm2=lr.line_length_mm_per_mm2(svc["thin"]),
        deep_thin=float(dvc["thin"].mean()),
        deep_thin_grown=float(lr.grown(dvc["thin"]).mean()),
        deep_thin_mm_per_mm2=lr.line_length_mm_per_mm2(dvc["thin"]),
    )


def files_of(network: str, sample: str) -> list[Path]:
    svc, dvc = c.SETS / c.set_name(network, "export", "svc"), c.SETS / c.set_name(network, "export", "dvc")
    return [svc / "images" / f"{sample}.png", dvc / "images" / f"{sample}.png", dvc / "labels" / "thin" / f"{sample}.png"] + [
        svc / "labels" / name / f"{sample}.png" for name in c.SVC_LABELS
    ]


def drop_defocused(scene: oi.Scene) -> None:
    base = round(PRESET.beam_fwhm_um, 3)
    for key in [k for k in scene._signal_cache if k[1] != base]:
        del scene._signal_cache[key]


def render_eye(network: str, seed: int) -> None:
    todo = [a for a in range(c.ACQUISITIONS)
            if not ((c.RECORDS / f"render_export_{network}_{c.sample_id(seed, a)}.json").exists() and all(p.exists() for p in files_of(network, c.sample_id(seed, a))))]
    if not todo:
        return
    start = time.time()
    nodes, segments, meta, bounds = load_network(network, seed)
    mine = lr.read_net(nodes, segments, bounds, c.CENTRE)
    scene = make_scene(nodes, segments, meta, bounds)
    t_scene = time.time() - start
    flip = c.mirrored(seed)
    for a in todo:
        sample, aseed = c.sample_id(seed, a), c.acquisition_seed(seed, a)
        wall, cpu, load = time.time(), c.cpu_s(), os.getloadavg()[0]
        strengths = randomise.draw(PRESET, aseed)
        shot = oi.render(scene, aseed, strengths, SLABS)
        t_render = time.time() - wall
        labels, info = make_labels(scene, shot, mine)
        t_labels = time.time() - wall - t_render
        pictures = {"svc": shot.images["superficial"], "dvc": shot.images["deep"]}
        orient = (lambda array: np.ascontiguousarray(array[:, ::-1])) if flip else (lambda array: array)
        paths = files_of(network, sample)
        c.save_png(paths[0], orient(pictures["svc"]))
        c.save_png(paths[1], orient(pictures["dvc"]))
        c.save_png(paths[2], orient(labels["dvc"]["thin"]))
        for name, path in zip(c.SVC_LABELS, paths[3:]):
            c.save_png(path, orient(labels["svc"][name]))
        volumes = shot.parts["volumes"]
        record = dict(
            network=network, instrument="export", seed=seed, acquisition=a, sample=sample, acquisition_seed=aseed, mirrored=flip,
            strengths={k: (float(v) if isinstance(v, (int, float, np.floating, np.integer)) else v) for k, v in strengths.items()},
            events=[dict(fast_axis=int(axis), breaks=int(((np.diff(e["dx"]) != 0) | (np.diff(e["dy"]) != 0)).sum()),
                         largest_shift_quarter_px=int(max(np.abs(e["dx"]).max(), np.abs(e["dy"]).max())),
                         lines=int((e["line"] > 0).sum()), blink_scans=int(e["blink"].sum())) for e, axis in volumes],
            fractions=fractions(labels), info=info,
            grey_mean=dict(svc=float(pictures["svc"].mean()), dvc=float(pictures["dvc"].mean())),
            grey_p99=dict(svc=float(np.percentile(pictures["svc"], 99)), dvc=float(np.percentile(pictures["dvc"], 99))),
            layers=len(scene.layers), segments_rendered=int(len(scene.segments)),
            seconds=dict(scene_once_per_eye=round(t_scene, 1), render=round(t_render, 1), labels=round(t_labels, 1), all=round(time.time() - wall, 1)),
            cpu_s=round(c.cpu_s() - cpu, 1), peak_mb=round(c.peak_mb()), load_start=round(load, 1),
        )
        c.write_json(c.RECORDS / f"render_export_{network}_{sample}.json", record)
        f = record["fractions"]
        c.say("export", network, sample, f"scene {t_scene:.0f} s render {t_render:.0f} s labels {t_labels:.0f} s cpu {record['cpu_s']:.0f} s peak {record['peak_mb']} MB load {load:.1f};",
              f"all {f['all']:.3f} large {f['large']:.3f} thick|thin {f['thick_or_thin']:.3f} deep grown {f['deep_thin_grown']:.3f}")
        drop_defocused(scene)
        del shot


def verify(network: str, seed: int) -> None:
    """On one eye: (1) the slab of every segment in the scene is the one that the layer model of the
    eye gives; (2) the lines taken from labels.labels give the labels that labels.labels gives;
    (3) the label lies on the picture (clean acquisition; and one with displaced B-scans)."""
    nodes, segments, meta, bounds = load_network(network, seed)
    mine = lr.read_net(nodes, segments, bounds, c.CENTRE)
    start = time.time()
    scene = make_scene(nodes, segments, meta, bounds)
    c.say("verify", network, seed, f"scene {time.time() - start:.1f} s, {len(scene.layers)} layers:",
          [(layer["slab"], layer["group"], layer["bed"], len(layer["segments"])) for layer in scene.layers], f"peak {c.peak_mb():.0f} MB")

    seg = scene.segments
    in_scene = scene.layer_model.slab_of(seg.depth)
    whole = seg.node_a >= 0
    whole &= seg.node_b >= 0  # pieces of a segment cut at a boundary carry -1 at the cut
    xm, ym = 0.5 * (seg.xa + seg.xb), 0.5 * (seg.ya + seg.yb)
    true_depth = 0.5 * (nodes["depth"].reindex(seg.node_a[whole]).to_numpy() + nodes["depth"].reindex(seg.node_b[whole]).to_numpy())
    by_eye = bounds.slab_of(xm[whole], ym[whole], true_depth)
    # an uncut segment has both ends in one slab; where the middle of its axis is in another the boundary bends between the ends
    differ = int((by_eye != in_scene[whole]).sum())
    c.say(f"  (1) {int(whole.sum())} uncut segments: slab in the scene differs from the slab of the middle by the eye's layer model in {differ};",
          f"{int((~whole).sum())} pieces of segments cut at a boundary; in the scene: superficial {int((in_scene == 0).sum())}, deep {int((in_scene == 1).sum())}, below {int((in_scene == 2).sum())}")
    c.say("      by bed, superficial:", {int(b): int(((in_scene == 0) & (seg.bed == b)).sum()) for b in np.unique(seg.bed)},
          "deep:", {int(b): int(((in_scene == 1) & (seg.bed == b)).sum()) for b in np.unique(seg.bed)})

    a = 1
    aseed = c.acquisition_seed(seed, a)
    strengths = randomise.draw(PRESET, aseed)
    c.say("  strengths", {k: (round(float(v), 4) if isinstance(v, (int, float, np.floating, np.integer)) else v) for k, v in strengths.items()})
    start = time.time()
    shot = oi.render(scene, aseed, strengths, SLABS)
    t_render = time.time() - start
    start = time.time()
    full = lb.labels(scene, shot, fine=False)
    t_full = time.time() - start
    start = time.time()
    proto = prototype_labels(scene, shot)
    t_part = time.time() - start
    for name, mine_array in (("visible_superficial", proto["visible_superficial"]), ("policy_giarratano", proto["visible_superficial"]),
                             ("policy_rose_thick", proto["policy_rose_thick"]), ("policy_rose_thin", prototype_thin_lines(scene, shot, proto["thin_chosen"])),
                             ("policy_octa500_large", prototype_large(scene, shot))):
        same = np.array_equal(full[name], mine_array)
        c.say(f"  (2) {name}: identical to labels.labels {same}; fraction {full[name].mean():.4f}")
        assert same
    c.say(f"  (2) render {t_render:.1f} s, labels.labels {t_full:.1f} s, the part used {t_part:.1f} s, peak {c.peak_mb():.0f} MB;",
          f"prototype's policy_rose_deep fraction {full['policy_rose_deep'].mean():.4f}, policy_rose {full['policy_rose'].mean():.4f}")
    labels, info = make_labels(scene, shot, mine, with_prototype_large=True)
    c.say("  fractions", {k: round(v, 4) for k, v in fractions(labels).items()})
    c.say("  info", info)

    def registration(tag: str, shot: oi.Shot) -> None:
        made, _ = make_labels(scene, shot, mine)
        for slab, key, names in (("svc", "superficial", c.SVC_LABELS), ("dvc", "deep", c.DVC_LABELS)):
            picture = shot.images[key].astype(float)
            for name in names:
                mask = made[slab][name]
                if not mask.any():
                    c.say(f"  (3) {tag} {slab} {name}: empty label")
                    continue
                shifts = {(dr, dc): float(picture[np.roll(np.roll(mask, dr, axis=0), dc, axis=1)].mean()) for dr in range(-2, 3) for dc in range(-2, 3)}
                best = max(shifts, key=shifts.get)
                c.say(f"  (3) {tag} {slab} {name}: grey under the label {shifts[(0, 0)]:.1f}; highest at shift (rows, columns) {best}: {shifts[best]:.1f};",
                      f"at (0,-1) {shifts[(0, -1)]:.1f} (0,1) {shifts[(0, 1)]:.1f} (-1,0) {shifts[(-1, 0)]:.1f} (1,0) {shifts[(1, 0)]:.1f}")

    registration("clean", oi.render(scene, aseed, randomise.NONE, SLABS))
    # displaced B-scans: the same acquisition with ten times the motion and no noise, so that only geometry differs
    moved = {**randomise.NONE, "motion": 10.0}
    shot_moved = oi.render(scene, aseed, moved, SLABS)
    c.say("  (3) with motion x 10:", [dict(axis=int(axis), bands=len(lr.bands_of_rows(e["dx"], e["dy"])), largest_quarter_px=int(max(np.abs(e["dx"]).max(), np.abs(e["dy"]).max())))
                                      for e, axis in shot_moved.parts["volumes"]])
    registration("moved", shot_moved)


def main() -> None:
    mode = sys.argv[1]
    if mode == "render":
        network, seeds = sys.argv[2], [int(s) for s in sys.argv[3:]]
        for seed in seeds:
            render_eye(network, seed)
    elif mode == "verify":
        verify(sys.argv[2], int(sys.argv[3]))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
