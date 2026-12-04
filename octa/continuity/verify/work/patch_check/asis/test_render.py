"""Tests of the renderer. Each prints one line (ok / FAILED / skipped) and the script ends with a count;
the exit code is the number of failures.

    python -B test_render.py            all tests (about 5 minutes; the networks on disk are only read)
    python -B test_render.py quick      without the tests that need the round 1 and round 2 networks (40 s)

A synthetic network (two square capillary meshes, a wide vessel, an empty disc at the centre) is built in
memory in the exchange format, so most tests need nothing on disk.
"""
from __future__ import annotations

import json
import sys
import tempfile
import time
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image
from scipy import ndimage as ndi

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import instrument_stats as st  # noqa: E402
import octa_render as R  # noqa: E402

OCTA = HERE.parents[2]
RESULTS: list[tuple[str, str, str]] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    RESULTS.append((name, "ok" if ok else "FAILED", detail))
    print(f"{'ok    ' if ok else 'FAILED'} {name}" + (f": {detail}" if detail else ""), flush=True)


def skipped(name: str, why: str) -> None:
    RESULTS.append((name, "skipped", why))
    print(f"skipped {name}: {why}", flush=True)


# ----------------------------------------------------------------------------- a synthetic network


def synthetic(side: float = 1.0, margin: float = 0.3, pitch_um: float = 60.0, piece_um: float = 10.0, shift_mm: tuple = (0.0, 0.0), turn_deg: float = 27.0) -> R.Network:
    """Two square capillary meshes (bed 1 at 60 um, bed 3 at 150 um, the deeper one half a mesh aside), a
    wide artery of 40 um on a diagonal of the mesh in bed 1, and no capillary within 0.15 mm of the centre;
    the whole turned by `turn_deg` about the fovea so that no vessel runs along a row of the picture.
    Junctions share their node, so a mesh edge is one strand. Tissue coordinates do not depend on
    `shift_mm`, which moves the field only (for the test that a strand keeps its weight in another field)."""
    reach = 1.3 * (side / 2 + margin) + float(np.hypot(*shift_mm))
    step = piece_um / 1000.0
    per_edge = int(round(pitch_um / piece_um))
    node_of: dict = {}
    xs, ys, zs = [], [], []
    seg = {k: [] for k in ("a", "b", "radius", "kind", "bed")}

    def node(ix: int, iy: int, bed: int, z: float) -> int:
        key = (ix, iy, bed)
        if key not in node_of:
            node_of[key] = len(xs)
            xs.append(ix * step)
            ys.append(iy * step)
            zs.append(z)
        return node_of[key]

    cx, cy = shift_mm
    lo_x, hi_x = int(np.floor(-reach / step)), int(np.ceil(reach / step))
    lo_y, hi_y = lo_x, hi_x
    for bed, z, offset in ((1, 0.060, 0), (3, 0.150, per_edge // 2)):
        for iy in range(lo_y, hi_y + 1):
            for ix in range(lo_x, hi_x):
                on_row = (iy - offset) % per_edge == 0
                on_col = (ix - offset) % per_edge == 0
                for along_x in (True, False):
                    if along_x and not on_row:
                        continue
                    if not along_x and not on_col:
                        continue
                    p = (ix, iy)
                    q = (ix + 1, iy) if along_x else (ix, iy + 1)
                    if not along_x and iy + 1 > hi_y:
                        continue
                    mid = (0.5 * (p[0] + q[0]) * step, 0.5 * (p[1] + q[1]) * step)
                    if np.hypot(*mid) < 0.15:
                        continue
                    seg["a"].append(node(p[0], p[1], bed, z))
                    seg["b"].append(node(q[0], q[1], bed, z))
                    seg["radius"].append(0.00325)
                    seg["kind"].append(R.CAPILLARY)
                    seg["bed"].append(bed)
    for i in range(lo_x, hi_x):  # the wide vessel: y = x + 0.3 mm
        j = i + int(round(0.3 / step))
        seg["a"].append(node(i, j, 10, 0.045))
        seg["b"].append(node(i + 1, j + 1, 10, 0.045))
        seg["radius"].append(0.020)
        seg["kind"].append(R.ARTERY)
        seg["bed"].append(1)
    turn = np.deg2rad(turn_deg)
    xs, ys = np.array(xs), np.array(ys)
    nodes = pd.DataFrame({"x": np.cos(turn) * xs - np.sin(turn) * ys, "y": np.sin(turn) * xs + np.cos(turn) * ys, "depth": zs})
    segments = pd.DataFrame(seg).astype({"a": np.int64, "b": np.int64, "kind": np.int8, "bed": np.int8})
    segments["flow"] = np.nan
    segments["speed"] = np.nan
    angle = np.linspace(0, 2 * np.pi, 60, endpoint=False)
    meta = {"seed": 0, "field": {"centre": [cx, cy], "side": side, "margin": margin}, "anat": {"fovea": [0.0, 0.0]},
            "avascular_zone_outline_mm": np.column_stack([0.15 * np.cos(angle), 0.15 * np.sin(angle)]).tolist(),
            "avascular_zone_outline_deg_mm": np.column_stack([np.rad2deg(angle), np.full(60, 0.15)]).tolist()}  # fmt: skip
    return R.Network(nodes, segments, meta, None, "synthetic", coded=False)


def small(name: str = "angiovue_3mm", **changes) -> R.Device:
    """A device with a field of 1 mm at its own pitch (the tests need no 3 mm field)."""
    dev = R.device(name)
    return R.device(dev, field_mm=1.0, pixels=int(round(1000.0 / dev.pitch_um)), **changes)


# ----------------------------------------------------------------------------- tests


def test_input_checks() -> None:
    net = synthetic()
    R.check_network(net)
    for title, change in (
        ("a radius in um", lambda n: n.segments.__setitem__("radius", n.segments["radius"] * 1000.0)),
        ("a depth in um", lambda n: n.nodes.__setitem__("depth", n.nodes["depth"] * 1000.0)),
        ("a kind of 4", lambda n: n.segments.__setitem__("kind", 4)),
        ("a bed of 7", lambda n: n.segments.__setitem__("bed", 7)),
        ("a missing column", lambda n: n.segments.pop("bed")),
        ("a coordinate that is not finite", lambda n: n.nodes.__setitem__("x", np.nan)),
    ):
        bad = synthetic()
        change(bad)
        try:
            R.check_network(bad)
            check(f"input: {title} is refused", False)
        except ValueError as error:
            check(f"input: {title} is refused", "synthetic" in str(error))
    for title, call in (("an unknown device", lambda: R.device("spectralis")), ("an unknown field of a device", lambda: R.device("plex_3mm", colour=1))):
        try:
            call()
            check(f"input: {title} is refused", False)
        except ValueError:
            check(f"input: {title} is refused", True)
    try:
        R.build_scene(synthetic(side=0.8), "angiovue_3mm")
        check("input: a network smaller than the field of the device is refused", False)
    except ValueError:
        check("input: a network smaller than the field of the device is refused", True)


def test_strands_and_hash() -> None:
    net = synthetic()
    strand = R.strands(net.segments, len(net.nodes))
    capillary = net.segments["kind"].to_numpy() == R.CAPILLARY
    pieces = pd.Series(strand[capillary]).value_counts()
    check("strands: arteries and veins have none", bool((strand[~capillary] == -1).all()))
    check("strands: a mesh edge of 60 um in pieces of 10 um is one strand of 6 pieces", int(pieces.median()) == 6 and int(pieces.max()) == 6, f"median {pieces.median():g}, largest {pieces.max()}")
    u = R.strand_hash(net.nodes, net.segments, strand)
    one_value = pd.Series(u[capillary]).groupby(strand[capillary]).nunique().max()
    check("hash: one value per strand, 1 for arteries and veins", one_value == 1 and bool((u[~capillary] == 1).all()))
    values = pd.Series(u[capillary]).groupby(strand[capillary]).first().to_numpy()
    check("hash: uniform over the strands (mean 0.5, each tenth holds a tenth)", abs(values.mean() - 0.5) < 0.03 and np.abs(np.histogram(values, 10, (0, 1))[0] / len(values) - 0.1).max() < 0.03, f"{len(values)} strands, mean {values.mean():.3f}")
    # the same tissue, other numbering of nodes and segments, other field: the same weight for the same place
    rng = np.random.default_rng(5)
    order = rng.permutation(len(net.nodes))
    new_id = np.empty(len(order), dtype=np.int64)
    new_id[order] = np.arange(len(order))
    nodes2 = net.nodes.iloc[order].reset_index(drop=True)
    seg2 = net.segments.assign(a=new_id[net.segments["a"].to_numpy()], b=new_id[net.segments["b"].to_numpy()]).sample(frac=1.0, random_state=3).reset_index(drop=True)
    u2 = R.strand_hash(nodes2, seg2, R.strands(seg2, len(nodes2)))

    def by_place(nodes, seg, values):
        a, b = seg["a"].to_numpy(), seg["b"].to_numpy()
        key = np.round(1e4 * (nodes["x"].to_numpy()[a] + nodes["x"].to_numpy()[b])).astype(np.int64) * 1000003 + np.round(1e4 * (nodes["y"].to_numpy()[a] + nodes["y"].to_numpy()[b])).astype(np.int64) + 7 * seg["bed"].to_numpy()
        return pd.Series(values, index=key)

    one, two = by_place(net.nodes, net.segments, u), by_place(nodes2, seg2, u2)
    check("hash: unchanged by another numbering of nodes and segments", bool(np.array_equal(one.sort_index().to_numpy(), two.sort_index().to_numpy())))
    wide = synthetic(side=1.6)
    uw = by_place(wide.nodes, wide.segments, R.strand_hash(wide.nodes, wide.segments, R.strands(wide.segments, len(wide.nodes))))
    a = net.segments["a"].to_numpy()
    whole = np.hypot(net.nodes["x"].to_numpy()[a], net.nodes["y"].to_numpy()[a]) < 0.7  # pieces of strands that lie whole in both networks
    small_part = one[whole].sort_index()
    large_part = uw[uw.index.isin(small_part.index)].sort_index()
    same = np.array_equal(small_part.index.to_numpy(), large_part.index.to_numpy()) and bool(np.array_equal(small_part.to_numpy(), large_part.to_numpy()))
    check("hash: a strand keeps its value in a larger field of the same tissue", same, f"{len(small_part)} pieces compared")
    for number in (0.2, 0.5):
        weight = R.loss_threshold(values, number)
        check(f"loss: number {number:g} takes that share of the strands", abs((weight == 0).mean() - number) < 0.03, f"{(weight == 0).mean():.3f}")
    graded = R.loss_graded(np.sort(values), 0.5)
    check("loss: the graded rule is monotone in the hash, 1 without loss, and at 0.5 leaves the median strand 0.86 and one strand in seven under half", bool(np.all(np.diff(graded) >= 0) and np.all(R.loss_graded(values, 0.0) == 1)) and abs(np.median(graded) - 0.865) < 0.03 and abs((graded < 0.5).mean() - 0.145) < 0.03, f"median {np.median(graded):.3f}, share under half {(graded < 0.5).mean():.3f}")
    check("loss: the default rule is the graded one, for every device", all(d.loss_rule == "graded" for d in R.DEVICES.values()) and list(R.LOSS_RULES)[0] == "graded")


def test_looks() -> None:
    """Occupancy and looks of single lumens (specification 3.2)."""
    one = lambda v: np.array([float(v)])  # noqa: E731
    sums, cells = [], []
    for u in (0.0, 1.3, 2.5, 3.7, 4.9):  # a capillary of 6.5 um whose axis runs through pixel centres, at depths of 60 + u um
        cover, _, looks, _, _, _ = R._occupancy(one(8), one(32.5), one(60.0 + u), one(56), one(32.5), one(60.0 + u), one(3.25), 2.5, 64, [], True)
        sums.append(looks[:, 32, 32].sum() / 100.0)
        cells.append(int((looks[:, 32, 32] > 0).sum()))
    check("looks: a lumen of 6.5 um has 1 + 6.5 / 5 = 2.3 looks under its axis wherever it lies in the raster of cells", max(abs(s - 2.3) for s in sums) < 0.025 and set(cells) == {2, 3}, f"sums {', '.join(f'{s:.2f}' for s in sums)} over {cells} cells")
    cover, _, looks, _, _, _ = R._occupancy(one(8), one(32.5), one(62.5), one(56), one(32.5), one(62.5), one(17.5), 2.5, 64, [], True)
    check("looks: a lumen of 35 um has 8 looks, and no cell more than 2", abs(looks[:, 32, 32].sum() / 100.0 - 8.0) < 0.05 and looks.max() <= 200, f"{looks[:, 32, 32].sum() / 100.0:.2f}, largest cell {looks.max() / 100.0:.2f}")
    thin_final = R._occupancy(one(8), one(32.5), one(60), one(56), one(32.5), one(60), one(0.75), 2.5, 64, [], True)[0]
    thin_e3 = R._occupancy(one(8), one(32.5), one(60), one(56), one(32.5), one(60), one(0.75), 2.5, 64, [], False)[0]
    check("occupancy: a lumen narrower than a fine pixel covers at most its width (0.6 of the pixel for 0.6 fine pixels; the E3 chain 0.8)", int(thin_final.max()) == 153 and int(thin_e3.max()) == 204, f"{thin_final.max() / 255:.2f} and {thin_e3.max() / 255:.2f}")
    wide_final = R._occupancy(one(8), one(32.3), one(60), one(56), one(40.1), one(60), one(3.25), 2.5, 64, [], True)[0]
    wide_e3 = R._occupancy(one(8), one(32.3), one(60), one(56), one(40.1), one(60), one(3.25), 2.5, 64, [], False)[0]
    area = wide_final.max(axis=0).sum() / 255.0
    true_area = 2 * 1.3 * np.hypot(48.0, 7.8) + np.pi * 1.3**2
    check("occupancy: from half a fine pixel on the two chains draw the same lumen, with its area within 3 %", np.array_equal(wide_final, wide_e3) and abs(area / true_area - 1.0) < 0.03, f"area {area:.1f} against {true_area:.1f} fine pixels")


def test_core() -> dict:
    net = synthetic()
    dev = small("angiovue_3mm", loss_rule="threshold", loss_number=0.3)
    scene = R.build_scene(net, dev)
    one = R.render(scene, 4, "all")
    two = R.render(scene, 4, "all")
    scene.cache.clear()
    three = R.render(scene, 4, "all")
    check("determinism: the same seed gives the same pictures (with and without the cache)", all(np.array_equal(one.images[s], two.images[s]) and np.array_equal(one.images[s], three.images[s]) for s in R.SLABS))
    other = R.render(scene, 5, "all")
    check("determinism: another seed gives another picture", not np.array_equal(one.images["superficial"], other.images["superficial"]))
    scene2 = R.build_scene(synthetic(), dev)
    check("determinism: a scene built again gives the same picture", np.array_equal(R.render(scene2, 4, "all").images["deep"], one.images["deep"]))
    quiet = R.render(scene, 4, "all", floor=False, tails=False, speckle=False)
    lab = R.labels(scene, one)
    plateau_gain = R.plateau_gain(dev.speckle_cv, dev.looks_max)
    check("looks: the plateau gain is the expected largest of 8 looks (1.741 at a speckle of 0.45, 1.479 at 0.30; 1.288 for 2.3 looks)", abs(plateau_gain - 1.741) < 0.002 and abs(R.plateau_gain(0.30, 8.0) - 1.479) < 0.002 and abs(R.looks_gain(0.45, 2.3) - 1.288) < 0.002 and abs(float(R.looks_gain(0.45, np.array([2.3]))[0]) - 1.288) < 0.004, f"{plateau_gain:.4f}, {R.plateau_gain(0.30, 8.0):.4f}, {R.looks_gain(0.45, 2.3):.4f}")
    on_wide = ndi.binary_erosion(lab["lumen_superficial_large_bed1"] > 0.99, iterations=1)  # pixels well inside the 40 um lumen
    plateau = float(np.median(quiet.linear["superficial"][on_wide])) * plateau_gain
    check("law: without speckle a 40 um vessel reads 1 in signal units (1 / plateau gain in V)", abs(plateau - 1.0) < 0.03, f"{plateau:.3f} over {int(on_wide.sum())} pixels")
    on_capillary = (lab["centreline_deep_capillary_bed3"]) & (ndi.uniform_filter(lab["lumen_deep"], 5) < 0.2) & ~ndi.binary_dilation(lab["lumen_superficial_large_bed1"] > 0, iterations=3)  # away from junctions and from under the wide vessel
    lone = float(np.median(quiet.clean["deep"][on_capillary]))
    check("law: a 6.5 um capillary reads 0.35 to 0.65 of a wide vessel without speckle", 0.35 < lone < 0.65, f"{lone:.3f} over {int(on_capillary.sum())} pixels")
    # speckle before the maximum: a wide vessel gains the plateau gain, a capillary the gain of its 2.3 looks
    shots = [R.render(scene, s, "all", floor=False, tails=False) for s in range(1, 7)]
    speckled = float(np.mean([shot.linear["superficial"][on_wide].mean() for shot in shots]))
    check("speckle: a wide vessel reads one V after the maximum over the looks that are seen", abs(speckled - 1.0) < 0.05, f"{speckled:.3f} V")
    gain = float(np.mean([shot.linear["deep"][on_capillary].mean() for shot in shots])) * plateau_gain / (dev.gain["deep"] * lone)
    check("speckle: a capillary gains less than a wide vessel (1.15 to 1.45 against 1.74)", 1.15 < gain < 1.45, f"{gain:.3f}")
    expected = float(np.median(one.expected["deep"][on_capillary])) / float(np.mean([shot.linear["deep"][on_capillary].mean() for shot in shots]) * plateau_gain)
    check("labels: the expected ridge of a capillary (noise-free signal times the gain of the looks seen) is its mean over seeds within 10 %", abs(expected - 1.0) < 0.10, f"ratio {expected:.3f}")
    # A 40 um lumen has 9 looks under its axis, 7.9 one pixel (10 um) aside and 6.3 at 15 um: on its flanks
    # the A-scan still sees what lies below, and the smoothing of the picture carries a tenth of that to the
    # axis. (From 60 um on, the flanks one pixel aside have 8 looks too.)
    axis = lab["centreline_superficial_large_bed1"] & on_wide
    under = np.concatenate([shot.linear["deep"][axis] for shot in shots])
    before = R._project(scene, "all", 6, dev.speckle_cv, False)["F"]["deep"][axis]
    check("looks: an A-scan sees the first 8 looks of blood: on the axis of a 40 um vessel the deep slab holds no flow before the smoothing, and after it under 0.05 V on average (what the flanks let through)", float(before.max()) < 1e-9 and float(under.mean()) < 0.05, f"before smoothing: largest {float(before.max()):.4f}; after: mean {float(under.mean()):.4f} V, largest {float(under.max()):.3f} V over {int(axis.sum())} axis pixels in 6 seeds")
    old = R.build_scene(net, dev, mode="experiment", label_layers=False)
    under_old = float(R.render(old, 4, "all").clean["deep"][on_wide].max())
    check("looks: the chain of the experiments (no limit) shows the deep capillaries under the same vessel", under_old > 0.3, f"largest noise-free signal {under_old:.3f}")
    try:
        R.render(old, 4, "all", dev=R.device(dev, speckle_cv=0.3))
        check("input: render refuses a device whose core numbers are not the scene's", False)
    except ValueError:
        check("input: render refuses a device whose core numbers are not the scene's", True)
    # slabs by the bed rule
    check("slabs: AngioVue's superficial slab holds bed 1, its deep slab bed 3", "lumen_superficial_capillary_bed1" in lab and "lumen_deep_capillary_bed3" in lab and "lumen_superficial_capillary_bed3" not in lab and "lumen_deep_capillary_bed1" not in lab)
    zeiss = R.build_scene(net, small("plex_3mm"))
    lab_z = R.labels(zeiss, R.render(zeiss, 1, "all"))
    check("slabs: PLEX Elite's deep slab holds bed 3 alone, the superficial slab beds 1 (and 0, 2)", "lumen_deep_capillary_bed3" in lab_z and "lumen_superficial_capillary_bed1" in lab_z and "lumen_superficial_capillary_bed3" not in lab_z)
    # the two forms
    lost = R.render(scene, 4, "loss")
    lab_lost = R.labels(scene, lost)
    check("forms: the loss never adds signal (noise-free signal of the slab)", bool((lost.clean["superficial"] <= one.clean["superficial"] + 1e-6).all() and (lost.clean["deep"] <= one.clean["deep"] + 1e-6).all()))
    untouched = (one.clean["superficial"] == lost.clean["superficial"]) & (one.clean["superficial"] > 0.5)
    check("forms: where the loss took nothing the two pictures of a seed are the same", bool(untouched.sum() > 200 and np.abs(one.images["superficial"][untouched].astype(int) - lost.images["superficial"][untouched]).max() <= 1), f"{int(untouched.sum())} pixels")
    share = lab_lost["lost_superficial"].sum() / max(lab["lumen_superficial_capillary_bed1"].sum(), 1e-9)
    check("forms: with the all-or-nothing rule at 0.3 the lumen in `lost` is about 0.3 of the bed's", 0.2 < share < 0.4, f"share {share:.3f}")
    check("forms: lumen and centre lines are geometry, the same in both forms; `lost` is empty with every capillary", np.array_equal(lab["lumen_superficial"], lab_lost["lumen_superficial"]) and np.array_equal(lab["centreline_deep"], lab_lost["centreline_deep"]) and float(lab["lost_all"].max()) == 0.0)
    seen_all, seen_lost = int(lab["visible_superficial"].sum()), int(lab_lost["visible_superficial"].sum())
    inside = float((lab_lost["visible_superficial"] & ~ndi.binary_dilation(lab["visible_superficial"], iterations=2)).sum()) / max(seen_lost, 1)
    check("forms: what is visible after the loss was visible before it (within two pixels: the lines are thinned anew), and it is less", inside < 0.002 and 0.55 * seen_all < seen_lost < 0.9 * seen_all, f"{seen_lost} of {seen_all} centre-line pixels; share outside {inside:.4f}")
    graded_scene = R.build_scene(net, small("angiovue_3mm", loss_number=0.5))
    graded_shot = R.render(graded_scene, 4, "loss")
    lab_graded = R.labels(graded_scene, graded_shot)
    bed = one.clean["deep"] > 0.3
    dim = (graded_shot.clean["deep"] < 0.6 * one.clean["deep"]) & bed
    check("forms: the graded rule at 0.5 dims strands (noise-free signal under 0.6 of the full one on a tenth to a half of the bed) and drops fewer from `visible` than it dims", 0.1 < dim.sum() / bed.sum() < 0.5 and lab_graded["visible_deep"].sum() > 0.7 * lab["visible_deep"].sum(), f"dimmed share {dim.sum() / bed.sum():.2f}, visible {int(lab_graded['visible_deep'].sum())} of {int(lab['visible_deep'].sum())}")
    exchanged = R.build_scene(net, dev, weights={"mine": np.where(net.segments["kind"].to_numpy() == R.CAPILLARY, 0.0, 1.0)}, label_layers=False)
    bare = R.render(exchanged, 4, "mine", floor=False, tails=False)
    check("forms: the loss can be exchanged: weights given per segment are a form of their own (here: no capillary at all)", "loss" not in exchanged.signals and float(bare.clean["deep"].max()) < 1e-6 and float(bare.clean["superficial"][on_wide].min()) > 0.9)
    return {"scene": scene, "dev": dev, "shot": one, "labels": lab, "lost": lost, "labels_lost": lab_lost, "net": net, "on_wide": on_wide}


def test_registration(parts: dict) -> None:
    scene, dev, net = parts["scene"], parts["dev"], parts["net"]
    quiet = R.render(scene, 4, "all", floor=False, tails=False, speckle=False)
    noisy = parts["shot"]
    lab = parts["labels"]
    for label, slab in (("lumen_superficial", "superficial"), ("centreline_superficial", "superficial"), ("traced_superficial", "superficial"), ("lumen_deep", "deep"), ("centreline_deep", "deep"), ("visible_deep", "deep")):
        for title, picture in (("noise-free", quiet.linear[slab]), ("noisy", noisy.images[slab])):
            fit = R.registration(lab[label], picture)
            check(f"registration: {label} on the {title} picture within 0.2 pixel", abs(fit["dx"]) < 0.2 and abs(fit["dy"]) < 0.2 and fit["peak"] > 0.3, f"dx {fit['dx']:+.3f}, dy {fit['dy']:+.3f}, correlation {fit['peak']:.2f}")
    shifted = np.roll(lab["lumen_superficial"], (2, -1), axis=(0, 1))
    fit = R.registration(shifted, quiet.linear["superficial"])
    check("registration: the check finds a label that was moved by (-1, +2) pixels", abs(fit["dx"] - 1.0) < 0.2 and abs(fit["dy"] + 2.0) < 0.2, f"dx {fit['dx']:+.2f}, dy {fit['dy']:+.2f}")
    # a field that is not centred on the origin: labels follow
    off = synthetic(shift_mm=(0.13, -0.07))
    scene_off = R.build_scene(off, dev)
    shot_off = R.render(scene_off, 4, "all", floor=False, tails=False, speckle=False)
    fit = R.registration(R.labels(scene_off, shot_off)["centreline_superficial"], shot_off.linear["superficial"])
    check("registration: holds for a field that is not centred on the fovea", abs(fit["dx"]) < 0.2 and abs(fit["dy"]) < 0.2, f"dx {fit['dx']:+.3f}, dy {fit['dy']:+.3f}")
    zone = parts["labels"]["zone_outline"]
    p = dev.pixels
    check("labels: the declared zone outline is a disc of 0.15 mm at the centre of the picture", abs(zone.sum() * (dev.pitch_um / 1000.0) ** 2 - np.pi * 0.15**2) < 0.006 and bool(zone[p // 2, p // 2]), f"{zone.sum() * (dev.pitch_um / 1000.0) ** 2:.4f} mm2")
    stroke = parts["labels"]["traced_superficial"]
    check("labels: the traced drawing is two-valued, holds the visible centre lines and is wider than they are", stroke.dtype == bool and bool((~parts["labels"]["visible_superficial"] | stroke).all()) and stroke.sum() > 1.3 * parts["labels"]["visible_superficial"].sum(), f"{int(stroke.sum())} pixels on {int(parts['labels']['visible_superficial'].sum())} of line")
    check("labels: every line of `visible` lies on a centre line of the slab", bool((~parts["labels"]["visible_superficial"] | ndi.binary_dilation(parts["labels"]["centreline_superficial"], iterations=1)).all()))


def test_floor() -> None:
    noise = R.Noise("laplace", 0.04, 0.0, 2.0, 0.05, 0.0)
    thickness = np.zeros((400, 400))
    field = R._noise_field(noise, thickness, np.random.default_rng(1))
    check("floor: with K cells the share of black pixels is 0.5^K (Laplace, no offset)", abs((field == 0).mean() - 0.25) < 0.01, f"{(field == 0).mean():.4f} against 0.2500")
    thick = np.full((400, 400), 60.0)
    field = R._noise_field(noise, thick, np.random.default_rng(1))
    check("floor: thicker tissue has more cells and fewer black pixels", abs((field == 0).mean() - 0.5**5.0) < 0.006, f"{(field == 0).mean():.4f} against {0.5 ** 5.0:.4f}")
    level = R._noise_level(noise, np.array(5.0), R.VISIBLE_QUANTILE)
    check("floor: the visibility level is the 97.5th percentile of the noise there", abs((field <= level).mean() - 0.975) < 0.004, f"{(field <= level).mean():.4f}")
    smooth = R._noise_field(R.Noise("normal", 0.05, 0.1, 1.0, 0.0, 0.9, 0.4), thickness, np.random.default_rng(2))
    ax = np.corrcoef(smooth[:, :-1].ravel(), smooth[:, 1:].ravel())[0, 1]
    ay = np.corrcoef(smooth[:-1].ravel(), smooth[1:].ravel())[0, 1]
    check("floor: the two correlation lengths act along the rows and across them", ax > ay + 0.2 and abs(smooth.mean() - 0.1) < 0.005 and abs(smooth.std() - 0.05) < 0.004, f"along rows {ax:.2f}, across {ay:.2f}, mean {smooth.mean():.3f}, SD {smooth.std():.3f}")
    # the floor in a picture: the centre of the avascular zone holds noise only, the same for both forms of a seed
    net = synthetic()
    dev = small("triton_3mm", loss_number=0.5, removal_residue=0.3)
    scene = R.build_scene(net, dev)
    one, two = R.render(scene, 2, "all"), R.render(scene, 2, "loss")
    p = dev.pixels
    core = (slice(p // 2 - 6, p // 2 + 6), slice(p // 2 - 6, p // 2 + 6))
    check("floor: the zone holds the same noise in both forms of a seed", np.array_equal(one.linear["superficial"][core], two.linear["superficial"][core]) and float(one.linear["superficial"][core].max()) > 0)
    bare = R.render(scene, 2, "all", floor=False)
    check("floor: without it the zone is black", float(bare.linear["superficial"][core].max()) < 0.01, f"largest {float(bare.linear['superficial'][core].max()):.4f} V")
    # tails: under the wide vessel, in the gaps of the deep bed, the deep slab holds the copy of the vessel above
    lab = R.labels(scene, one)
    gap = ndi.binary_erosion(lab["lumen_superficial_large_bed1"] > 0.99, iterations=1) & (one.clean["deep"] < 0.03)
    raw = R.render(scene, 2, "all", removal=False, floor=False)
    no_tail = R.render(scene, 2, "all", tails=False, floor=False)
    copy = float(np.mean([R.render(scene, s, "all", removal=False, floor=False).linear["deep"][gap].mean() for s in range(1, 5)]))
    check("tails: without removal the deep slab shows the wide vessel above it at the tail weight", abs(copy - dev.tail_weight) < 0.08 and float(no_tail.linear["deep"][gap].max()) < 0.1, f"{copy:.3f} V against {dev.tail_weight} over {int(gap.sum())} pixels")
    removed = float(np.mean([R.render(scene, s, "all", floor=False).linear["deep"][gap].mean() for s in range(1, 5)]))
    check("tails: with removal the residue is left", abs(removed - dev.removal_residue * copy) < 0.03, f"{removed:.3f} V against {dev.removal_residue * copy:.3f}")
    del raw


def test_no_motion() -> None:
    net = synthetic()
    events = 0
    for name in ("angiovue_3mm", "triton_3mm", "plex_3mm"):
        dev = small(name)
        scene = R.build_scene(net, dev, label_layers=False)
        for seed in range(1, 5):
            img = R.render(scene, seed, "all").images["superficial"].astype(float)
            valid = np.ones(img.shape, dtype=bool)
            v = float(np.percentile(img, 99.5))
            for axis in (0, 1):
                found = st.ms.line_events(img, valid, v, axis)
                events += found["bright"] + found["dark"]
    check("no motion: the judge's detector finds no bright or dark full-width line in 12 pictures (rows and columns)", events == 0, f"{events} events")


def test_statistics() -> None:
    rng = np.random.default_rng(3)
    img = rng.uniform(0, 8, (120, 120))
    region = np.hypot(*(np.indices(img.shape) - 60)) < 40
    planted = [(60 + dr, 60 + dc) for dr in range(-24, 25, 12) for dc in range(-24, 25, 12)]
    for r, c in planted:
        img[r, c] = 60.0
    img[30:32, 60:62] = 60.0  # a blob of four bright pixels is not a single hot pixel
    found = st.hot_pixels(img, region, 200.0)
    expect = 1000.0 * len(planted) / ndi.binary_erosion(region, structure=np.ones((3, 3), bool)).sum()
    check("statistics: planted single hot pixels are counted, a blob is not", abs(found["zone_hot_per_1000_at_0.25"] - expect) < 1e-9, f"{found['zone_hot_per_1000_at_0.25']:.3f} against {expect:.3f} per 1000")
    check("statistics: the share of bright pixels counts the blob too", abs(found["zone_bright_share_at_0.25"] * found["hot_region_pixels"] - (len(planted) + 4)) < 1e-6)
    top = st.top_of_scale(np.array([[255, 250, 240, 0]]), np.ones((1, 4), bool))
    check("statistics: top of the scale", top == {"share_at_255": 0.25, "share_from_250": 0.5, "share_238_to_241": 0.25, "share_above_241": 0.5})


def test_experiments() -> None:
    nets = OCTA / "design/judging_instrument/work/nets"
    e3 = OCTA / "design/judging_instrument/spec_work/e3"
    if not (nets / "units_2001_3_segments.parquet").exists() or not (e3 / "units_2001_3__c45_ind__s1__superficial.png").exists():
        skipped("experiment E3: the stored pictures are reproduced", "the judge's cached network or E3's pictures are not on disk")
        return
    net = R.load_network(nets / "units_2001_3")
    scene = R.build_scene(net, "angiovue_3mm", label_layers=False, mode="experiment")
    shot = R.render(scene, 1, "all")
    same = all(np.array_equal(shot.images[s], np.asarray(Image.open(e3 / f"units_2001_3__c45_ind__s1__{s}.png"))) for s in R.SLABS)
    check("experiment E3: mode 'experiment' gives the stored pictures of units_2001_3 (seed 1, three slabs) pixel for pixel", same)
    del scene
    try:
        R.build_scene(net, "angiovue_3mm", loss_number=0.3, label_layers=False)
        check("input: the loss is refused on a bed-coded copy (it has no graph)", False)
    except ValueError:
        check("input: the loss is refused on a bed-coded copy (it has no graph)", True)
    # the final chain against the specification's own run of it (A7: 16 seeds, no static noise, 84 grey levels)
    a7_path = OCTA / "design/judging_instrument/answer_work/out/a7_gate_units_2001_3.json"
    if not a7_path.exists():
        skipped("final chain: the core gives the numbers of the specification's run A7", "A7's numbers are not on disk")
        return
    sys.path.insert(0, str(st.MEASURE_CODE))
    import measure_run as mr

    theirs = json.loads(a7_path.read_text())["rows"]
    scene = R.build_scene(net, "angiovue_3mm", loss_number=0.0, label_layers=False)
    start_values = R.device("angiovue_3mm", white=1.30, levels=84)
    mine = [mr.measure_scan({k: v.astype(np.float32) for k, v in R.render(scene, seed, "all", floor=False, dev=start_values).images.items()}, start_values.pitch_um, start_values.name)["superficial"] for seed in (1, 2, 3, 4)]
    worst, detail = 0.0, []
    for key in ("ridge_brightness_rel", "ridge_brightness_p10_rel", "ridge_beading_cv", "wide_grain_cv", "grey_p50_rel", "skeleton_mm_per_mm2", "V"):
        reference = np.array([row[key] for row in theirs], dtype=float)
        value = float(np.mean([row[key] for row in mine]))
        miss = (value - reference.mean()) / (reference.std(ddof=1) * np.sqrt(1 / 4 + 1 / len(reference)))
        worst = max(worst, abs(miss))
        detail.append(f"{key} {value:.4g} / {reference.mean():.4g}")
    check("final chain: the core without static noise gives the numbers of the specification's run A7 (mean of 4 seeds against its 16, within 3.5 standard errors)", worst < 3.5, "; ".join(detail) + f"; largest miss {worst:.2f} SE")


def test_designs() -> None:
    from skimage.morphology import skeletonize

    sys.path.insert(0, str(st.MEASURE_CODE))
    import measure_run as mr

    cases = [
        ("lobules", OCTA / "round2/lobules/networks/6001_fovea3mm", "angiovue_3mm"),
        ("sprouts", OCTA / "round2/sprouts/networks/eye6001_3mm_fovea", "triton_3mm"),
        ("fitted", OCTA / "round2/fitted/networks/6001_fovea3mm", "plex_3mm"),
        ("units, round 1", HERE / "units_ref/networks/9001_fovea3mm", "angiovue_3mm"),
    ]
    found = [(d, p, n) for d, p, n in cases if Path(f"{p}_segments.parquet").exists()]
    for d, p, n in cases:
        if not Path(f"{p}_segments.parquet").exists():
            skipped(f"designs: {d}: labels sit on their pictures", "the network is not on disk")
    for design, prefix, name in found:
        start = time.time()
        net = R.load_network(prefix)
        scene = R.build_scene(net, name, loss_number=0.5 if R.device(name).loss_number == 0 else None)
        check(f"designs: {design}: every segment near the field is drawn inside the depth axis, the thickness of the noise zones is read from the layer file", scene.counts["outside_depth_axis"] == 0 and scene.counts["noise_thickness_from"] == "layer file" and "note" not in scene.counts, f"{scene.counts['drawn']} segments, {scene.counts['capillary_strands']} strands")
        for form in ("all", "loss"):
            shot = R.render(scene, 1, form)
            lab = R.labels(scene, shot)
            worst = 0.0
            for label, slab in (("lumen_superficial", "superficial"), ("centreline_superficial", "superficial"), ("visible_superficial", "superficial"), ("traced_superficial", "superficial"), ("lumen_deep", "deep"), ("centreline_deep", "deep"), ("visible_deep", "deep")):
                fit = R.registration(lab[label], shot.images[slab])
                worst = max(worst, abs(fit["dx"]), abs(fit["dy"]))
            check(f"designs: {design} on {name}, {form}: seven labels within 0.2 pixel of the noisy picture", worst < 0.2, f"largest offset {worst:.3f} px ({time.time() - start:.0f} s)")
        again = R.render(scene, 1, "loss")
        check(f"designs: {design} on {name}: the same seed gives the same three pictures", all(np.array_equal(shot.images[s], again.images[s]) for s in R.SLABS))
        if name == "angiovue_3mm":
            p = lab["traced_superficial"].shape[0]
            strokes = [t.sum() / max(st.ms.skeleton_length_px(skeletonize(t)), 1) for t in mr.region_tiles(lab["traced_superficial"], p // 2, p // 2).values()]
            check(f"designs: {design}: the traced drawing has the stroke of the hand tracings by their measure (area over skeleton length in five regions of 91 px; real median {R.TRACE_TARGET_PX}, quartiles 1.60 to 1.73)", abs(float(np.median(strokes)) - R.TRACE_TARGET_PX) < 0.1, f"median {np.median(strokes):.2f} px, regions {', '.join(f'{v:.2f}' for v in strokes)}")
        with tempfile.TemporaryDirectory(dir=HERE / "work") as folder:
            written = R.save(shot, folder, "t", lab)
            back = np.load([w for w in written if w.suffix == ".npz"][0])
            record = json.loads([w for w in written if w.suffix == ".json"][0].read_text())
            check(f"designs: {design}: pictures, labels and record are written and read back", len(written) == 5 and np.array_equal(back["traced_superficial"], lab["traced_superficial"]) and record["form"] == "loss")
        del scene


def main() -> int:
    quick = len(sys.argv) > 1 and sys.argv[1] == "quick"
    (HERE / "work").mkdir(exist_ok=True)
    start = time.time()
    test_input_checks()
    test_strands_and_hash()
    test_looks()
    parts = test_core()
    test_registration(parts)
    test_floor()
    test_no_motion()
    test_statistics()
    if not quick:
        test_experiments()
        test_designs()
    failed = [r for r in RESULTS if r[1] == "FAILED"]
    print(f"\n{len(RESULTS)} tests: {sum(r[1] == 'ok' for r in RESULTS)} ok, {len(failed)} failed, {sum(r[1] == 'skipped' for r in RESULTS)} skipped, {time.time() - start:.0f} s")
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / "test_render.json").write_text(json.dumps([{"test": a, "result": b, "detail": c} for a, b, c in RESULTS], indent=1) + "\n")
    return len(failed)


if __name__ == "__main__":
    sys.exit(main())
