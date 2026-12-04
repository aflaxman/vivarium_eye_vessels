"""The label policies of the round 2 sets: the pilot's, with the renderer in the place of its two
instrument prototypes. Every label is computed from the network and from what the renderer says of
the picture without noise; none is made from a picture, and none depends on the noise seed.

Where each rule comes from (README.md says it at length, with the measurements):

  large      the pilot's rule, as it stands: label_rules.large_vessels and label_rules.draw_strokes of
             pilot/code/label_rules.py (imported from there, not copied): lumen of 19.8 um or more
             (the cut of Kreitner et al. 2024), in the slab that the picture shows, strokes 2.3 px wide.
  thin, deep the pilot's rule, as it stands: label_rules.deep_ring and label_rules.draw_lines (reach
             245 um, from the 25 ROSE-1 training labels).
  all        the pilot took each instrument's own policy of "every visible vessel". The renderer's own is
             its label traced_superficial; it is taken as the renderer gives it (policies do nothing).
  thick      the pilot took each instrument's own. The renderer has none; this is the policy of the
             picture-plane instrument prototype (pilot/code/proto/export/labels.py, policy_rose_thick),
             written here on the renderer's quantities: arteries and veins of the superficial slab with a
             lumen of 9 um or more (radius 4.5 um: the cut of Kreitner et al. for ROSE-1), as strokes
             2.6 px wide joined with their footprint at half of the plateau.
  thin, svc  the pilot's: the centre lines of the vessels of the thick policy and of the capillaries that
             the picture-plane prototype's policy_rose_thin chooses (of the capillaries of the superficial
             slab in the field the widest ones, up to a length per area), drawn by the pilot's draw_lines.
             The length is 9.9 mm per mm2, the length of the thin lines of the 25 ROSE-1 TRAINING labels;
             the prototype had 10.0 from all 39 labels.

Two things had to be decided because the renderer is not the pilot's instruments:

  slab   A segment belongs to the slab that holds the middle of its axis (the pilot's rule), and the slab
         is the renderer's: its bed-coded depth against the cells of the device (AngioVue: superficial
         above 100 um, deep from 100 to 190 um), because that is what the picture shows.
  form   A form of the renderer dims capillaries. A rule that asks which vessels there are (thin, the
         ring, large) is applied to the vessels that the form shows: every artery and vein, and the
         capillaries that keep at least half of their signal (the renderer's own line between kept and
         lost: its label lost_<slab>). In the form "all" every vessel is shown and each rule is the
         pilot's to the letter.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType

import numpy as np

import common as c


def load_module(name: str, path: Path) -> ModuleType:
    """A module by its file, under a name of its own (the pilot's folder has a common.py too)."""
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


lr = load_module("pilot_label_rules", c.PILOT_CODE / "label_rules.py")  # the pilot's rules and drawers, as they stand
R = load_module("octa_render", c.RENDER / "octa_render.py")  # the renderer, as it stands

CAPILLARY = 3
THICK_RADIUS_UM = 4.5  # picture-plane prototype, POLICY["rose_thick_radius_um"]: the cut of Kreitner et al. for ROSE-1
THICK_STROKE_PX = 2.6  # picture-plane prototype, POLICY["rose_thick_stroke_px"]; the 25 ROSE-1 training labels alone: 2.57 px (pilot/check.md, section 5)
THIN_MM_PER_MM2 = 9.9  # length of the thin lines of the 25 ROSE-1 training labels (pilot/sets.md, section 3; pilot/check.md); the prototype had 10.0 from all 39
FOOTPRINT_LEVEL = 0.5  # of the plateau: where the noise-free signal of a wide vessel is at half height
FOOTPRINT_REACH_PX = 1.0  # the footprint of a vessel is looked for this far beyond its lumen
SHOWN_WEIGHT = 0.5  # a capillary is shown by a form if it keeps at least half of its signal (the renderer's line: lost_<slab>)

assert (lr.PIXELS, lr.SIDE_MM) == (c.PIXELS, c.SIDE_MM), "the pilot's drawers are for 304 pixels over 3 mm"


def slab_cuts(dev: "R.Device") -> tuple[float, float]:
    """(top of the deep slab, bottom of the deep slab) in um of bed-coded depth, as the renderer cuts its
    cells (a cell belongs to the slab that holds its centre)."""
    ranges = R._cell_ranges(dev)
    first, last = ranges["deep"]
    return R.Z0_UM + R.DZ_UM * first, R.Z0_UM + R.DZ_UM * (last + 1)


def pieces_as_net(net: "R.Network", scene: "R.Scene") -> "lr.Net":
    """The pieces of the network that can touch the picture (the renderer's own choice, scene.pieces),
    as the arrays of the pilot's rules: ends in mm, lumen radius in mm, kind, bed, and the slab of the
    middle of the axis by the renderer's depth: 0 superficial, 1 deep, 2 below both."""
    if net.coded:
        raise ValueError("the label rules need a network as its design wrote it, not a bed-coded copy")
    row = scene.pieces["row"]
    segments, nodes = net.segments, net.nodes
    a, b = segments["a"].to_numpy()[row], segments["b"].to_numpy()[row]
    x, y = nodes["x"].to_numpy(dtype=float), nodes["y"].to_numpy(dtype=float)
    za, zb, _ = R.bed_code(nodes, segments)  # the renderer's depth of both ends of every segment, um
    middle = 0.5 * (za + zb)[row]
    cut, bottom = slab_cuts(scene.device)
    slab = np.where(middle < cut, 0, np.where(middle < bottom, 1, 2)).astype(np.int8)
    return lr.Net(x[a], y[a], x[b], y[b], middle / 1000.0, segments["radius"].to_numpy(dtype=float)[row],
                  segments["kind"].to_numpy()[row].astype(int), segments["bed"].to_numpy()[row].astype(int), slab)


def shown(scene: "R.Scene", form: str) -> np.ndarray:
    """Per piece: does this form of the picture show the vessel (arteries and veins: always)."""
    weight = scene.pieces["weight"][form]
    return (scene.pieces["kind"] != CAPILLARY) | (weight >= SHOWN_WEIGHT)


def _with_slab(net: "lr.Net", slab: np.ndarray) -> "lr.Net":
    return lr.Net(net.xa, net.ya, net.xb, net.yb, net.depth, net.radius, net.kind, net.bed, slab)


def large(net: "lr.Net", is_shown: np.ndarray, slabs: tuple[int, ...] = (0,)) -> np.ndarray:
    """The pilot's large vessels of a picture that shows the given slabs (0 superficial, 1 deep)."""
    in_picture = np.where(np.isin(net.slab, slabs), 0, 2).astype(np.int8)  # the rule asks for "the slab that the picture shows"
    return lr.large_vessels(_with_slab(net, in_picture)) & is_shown


def thick(net: "lr.Net") -> np.ndarray:
    """policy_rose_thick of the picture-plane prototype: which vessels."""
    return (net.kind != CAPILLARY) & (1000.0 * net.radius >= THICK_RADIUS_UM) & (net.slab == 0)


def thin_capillaries(net: "lr.Net", is_shown: np.ndarray) -> tuple[np.ndarray, dict]:
    """policy_rose_thin of the picture-plane prototype: of the capillaries of the superficial slab inside
    the field, the widest ones whose length adds up to THIN_MM_PER_MM2 (its _length_selection: sorted by
    lumen, widest first, order of the table between equals)."""
    candidates = (net.kind == CAPILLARY) & (net.slab == 0) & net.in_field(c.CENTRE) & is_shown
    index = np.flatnonzero(candidates)
    length = net.length[index]
    order = np.argsort(-net.radius[index], kind="stable")
    total = np.cumsum(length[order])
    keep = order[total <= THIN_MM_PER_MM2 * c.SIDE_MM**2]
    chosen = np.zeros(len(net.kind), bool)
    chosen[index[keep]] = True
    info = dict(capillary_candidates_mm_per_mm2=float(length.sum() / c.SIDE_MM**2), capillaries_chosen_mm_per_mm2=float(net.length[chosen].sum() / c.SIDE_MM**2),
                thinnest_chosen_lumen_um=float(2000.0 * net.radius[chosen].min()) if chosen.any() else None)
    return chosen, info


def deep_ring(net: "lr.Net", is_shown: np.ndarray) -> tuple[np.ndarray, dict]:
    """The pilot's ring of the deep slab, on the vessels that the form shows."""
    index = np.flatnonzero(is_shown)
    part = lr.Net(*(getattr(net, name)[index] for name in ("xa", "ya", "xb", "yb", "depth", "radius", "kind", "bed", "slab")))
    traced, info = lr.deep_ring(part, c.CENTRE)
    out = np.zeros(len(is_shown), bool)
    out[index[traced]] = True
    return out, info


def footprint(scene: "R.Scene", pick: np.ndarray, noise_free: np.ndarray) -> np.ndarray:
    """Where the picture shows the picked vessels at half of the plateau or more: the noise-free signal of
    the slab at FOOTPRINT_LEVEL, within the lumen and FOOTPRINT_REACH_PX beyond it."""
    p = scene.pieces
    half_width = p["radius_um"][pick] / scene.device.pitch_um + FOOTPRINT_REACH_PX
    near = R._strokes(p["ax"][pick], p["ay"][pick], p["bx"][pick], p["by"][pick], half_width, scene.device.pixels)
    return near & (noise_free >= FOOTPRINT_LEVEL)


def make(net: "R.Network", scene: "R.Scene", form: str, rendered: dict, as_net: "lr.Net | None" = None) -> tuple[dict, dict]:
    """The labels of one network and form: {"svc": {all, large, thick, thin}, "inner": {large},
    "dvc": {thin}} (bool, picture grid, not mirrored) and what the rules chose. `rendered`: the labels of
    the renderer for a picture of this form (R.labels(scene, shot)); only its traced_superficial and its
    noise-free signal of the superficial slab are read."""
    mine = pieces_as_net(net, scene) if as_net is None else as_net
    is_shown = shown(scene, form)
    field = mine.in_field(c.CENTRE)
    area = c.SIDE_MM**2
    pick_large_svc = large(mine, is_shown, (0,))
    pick_large_inner = large(mine, is_shown, (0, 1))
    pick_thick = thick(mine)
    pick_capillaries, thin_info = thin_capillaries(mine, is_shown)
    pick_ring, ring_info = deep_ring(mine, is_shown)
    xa, ya, xb, yb = mine.xa, mine.ya, mine.xb, mine.yb
    labels = {
        "svc": {
            "all": np.asarray(rendered["traced_superficial"], dtype=bool),
            "large": lr.draw_strokes(xa, ya, xb, yb, pick_large_svc, lr.LARGE_STROKE_PX, None, c.CENTRE),
            "thick": lr.draw_strokes(xa, ya, xb, yb, pick_thick, THICK_STROKE_PX, None, c.CENTRE) | footprint(scene, pick_thick, rendered["noise_free_superficial"]),
            "thin": lr.draw_lines(xa, ya, xb, yb, pick_thick | pick_capillaries, None, c.CENTRE),
        },
        "inner": {"large": lr.draw_strokes(xa, ya, xb, yb, pick_large_inner, lr.LARGE_STROKE_PX, None, c.CENTRE)},
        "dvc": {"thin": lr.draw_lines(xa, ya, xb, yb, pick_ring, None, c.CENTRE)},
    }
    capillary = mine.kind == CAPILLARY
    info = dict(
        pieces=int(len(mine.kind)),
        pieces_by_slab={str(k): int((mine.slab == k).sum()) for k in (0, 1, 2)},
        capillary_mm_per_mm2_by_slab={str(k): float(mine.length[capillary & field & (mine.slab == k)].sum() / area) for k in (0, 1)},
        capillary_mm_per_mm2_not_shown_by_slab={str(k): float(mine.length[capillary & field & (mine.slab == k) & ~is_shown].sum() / area) for k in (0, 1)},
        large_mm_per_mm2=dict(svc=float(mine.length[pick_large_svc & field].sum() / area), inner=float(mine.length[pick_large_inner & field].sum() / area)),
        thick_mm_per_mm2=float(mine.length[pick_thick & field].sum() / area),
        thin=thin_info,
        ring=ring_info,
        ring_mm_per_mm2_of_picture=float(mine.length[pick_ring & field].sum() / area),
    )
    return labels, info


def fractions(labels: dict) -> dict:
    """Pixel fractions and line lengths of the labels of one network and form (the pilot's measures)."""
    svc, dvc = labels["svc"], labels["dvc"]
    return dict(
        all=float(svc["all"].mean()),
        large=float(svc["large"].mean()),
        thick=float(svc["thick"].mean()),
        thin=float(svc["thin"].mean()),
        thick_or_thin=float((svc["thick"] | svc["thin"]).mean()),
        thin_off_thick=float((svc["thin"] & ~svc["thick"]).mean()),
        thin_mm_per_mm2=lr.line_length_mm_per_mm2(svc["thin"]),
        inner_large=float(labels["inner"]["large"].mean()),
        deep_thin=float(dvc["thin"].mean()),
        deep_thin_grown=float(lr.grown(dvc["thin"]).mean()),
        deep_thin_mm_per_mm2=lr.line_length_mm_per_mm2(dvc["thin"]),
    )
