"""What a rule does to the labels of large vessels and to the numbers of the table of section 4 of the
capillary specification, on a network (3 x 3 mm at the fovea).

    counts(net, eye, label_cut_um) -> dict

label_cut_um  which drawn pieces count as drawn arterioles and venules in the labels (the cut of the
              specification, 15 um): the "kept" pieces of the labels, whatever cut a rule used for its twigs.
crossings     points where a kept arterial piece and a kept venous piece cross in the plane, in the field
              (E5 of the specification counted the same on the segments of the node table). A dived piece
              (bed label 2, 3 or 4 after T3) is not in the superficial labels and is left out.
              Also: the crossings of all drawn arteries with all drawn veins of the slab, and how many of
              them have lumens that overlap in depth (centre distance in depth less than the two radii):
              the designs keep crossing vessels apart, and a rule that moves a vessel must not undo it.
length        kept length in the field over its area (mm/mm2); the same for the pieces below the label cut.
pathways      twigs below the label cut where they leave a kept vessel, per mm2, arterial and venous, in the
              ring of 0.5 to 1.4 mm about the fovea (E5's ring).
bifurcations  nodes of the node table in the field at which two or more kept rows hang.
circle        kept arteries and veins across the circle of 1.2 mm radius.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

import twigs as T


def _crossings(p1: np.ndarray, p2: np.ndarray, p3: np.ndarray, p4: np.ndarray, chunk: int = 400) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Crossings of the segments p1-p2 with the segments p3-p4: their indices and the places along both (0 to 1)."""
    d2 = p4 - p3
    found = []
    for lo in range(0, len(p1), chunk):
        a1, a2 = p1[lo : lo + chunk], p2[lo : lo + chunk]
        d1 = a2 - a1
        den = d1[:, None, 0] * d2[None, :, 1] - d1[:, None, 1] * d2[None, :, 0]
        w = p3[None, :, :] - a1[:, None, :]
        with np.errstate(divide="ignore", invalid="ignore"):
            t = (w[..., 0] * d2[None, :, 1] - w[..., 1] * d2[None, :, 0]) / den
            u = (w[..., 0] * d1[:, None, 1] - w[..., 1] * d1[:, None, 0]) / den
        i, j = np.nonzero((np.abs(den) > 1e-18) & (t >= 0) & (t < 1) & (u >= 0) & (u < 1))
        found.append((i + lo, j, t[i, j], u[i, j]))
    if not found:
        return (np.zeros(0, dtype=int),) * 2 + (np.zeros(0),) * 2
    return tuple(np.concatenate([f[k] for f in found]) for k in range(4))


def counts(net: T.Network, eye: pd.DataFrame, label_cut_um: float = 15.0, side: float = 3.0) -> dict:
    drawn = T.drawn_of_any(net, eye, label_cut_um)
    tree = drawn.tree
    seg, nodes = net.segments, net.nodes
    x, y = nodes["x"].to_numpy(float), nodes["y"].to_numpy(float)
    a, b = seg["a"].to_numpy()[drawn.index], seg["b"].to_numpy()[drawn.index]
    pa, pb = np.c_[x[a], y[a]], np.c_[x[b], y[b]]
    mid = 0.5 * (pa + pb)
    inside = (np.abs(mid[:, 0]) <= side / 2) & (np.abs(mid[:, 1]) <= side / 2)
    length = np.hypot(*(pa - pb).T)
    kind = tree.vtype[drawn.row]
    surface = seg["bed"].to_numpy()[drawn.index] == 1
    kept = ~drawn.pathway
    ka, kv = inside & kept & surface & (kind == 1), inside & kept & surface & (kind == 2)
    out = {"label_cut_um": label_cut_um}
    out["crossings"] = int(len(_crossings(pa[ka], pb[ka], pa[kv], pb[kv])[0]))
    # every crossing of a drawn artery with a drawn vein of the slab, and whether the two lumens keep apart in depth
    da, dv = np.nonzero(inside & surface & (kind == 1))[0], np.nonzero(inside & surface & (kind == 2))[0]
    i, j, t, u = _crossings(pa[da], pb[da], pa[dv], pb[dv])
    z = nodes["depth"].to_numpy(float)
    radius = seg["radius"].to_numpy(float)[drawn.index]
    za = z[a[da[i]]] + t * (z[b[da[i]]] - z[a[da[i]]])
    zv = z[a[dv[j]]] + u * (z[b[dv[j]]] - z[a[dv[j]]])
    gap = np.abs(za - zv) - radius[da[i]] - radius[dv[j]]
    out["crossings_of_all_drawn"] = int(len(i))
    out["crossings_with_lumens_that_overlap"] = int((gap < 0).sum())
    out["kept_length_mm_per_mm2"] = float(length[inside & kept & surface].sum() / side**2)
    out["below_length_mm_per_mm2"] = float(length[inside & ~kept & surface].sum() / side**2)
    out["dived_length_mm_per_mm2"] = float(length[inside & ~surface].sum() / side**2)
    # from the node table: twigs where they leave a kept vessel, bifurcations, the circle
    par = tree.parent
    has = par >= 0
    base = np.nonzero(tree.base == np.arange(len(par)))[0]
    bx, by = tree.x[par[base]], tree.y[par[base]]
    r = np.hypot(bx, by)
    ring = (r >= 0.5) & (r <= 1.4)
    area = np.pi * (1.4**2 - 0.5**2)
    out["pathways_per_mm2_arterial"] = float((ring & (tree.vtype[base] == 1)).sum() / area)
    out["pathways_per_mm2_venous"] = float((ring & (tree.vtype[base] == 2)).sum() / area)
    kept_row = has & ~tree.pathway
    kids = np.bincount(par[kept_row], minlength=len(par))
    in_field = (np.abs(tree.x) <= side / 2) & (np.abs(tree.y) <= side / 2)
    out["bifurcations_all_branches_kept"] = int(((kids >= 2) & in_field).sum())
    rr = np.hypot(tree.x, tree.y)
    over = kept_row & ((rr - 1.2) * (rr[np.maximum(par, 0)] - 1.2) < 0)
    out["kept_across_1.2mm_arteries"] = int((over & (tree.vtype == 1)).sum())
    out["kept_across_1.2mm_veins"] = int((over & (tree.vtype == 2)).sum())
    # the same two counts on what the superficial labels hold: a row of the node table is in them when
    # every drawn piece on it has the label of the superficial bed (a row on which a twig dives is not)
    row_surface = np.ones(len(par), dtype=bool)
    np.logical_and.at(row_surface, drawn.row, surface)
    kept_surface = kept_row & row_surface
    kids_surface = np.bincount(par[kept_surface], minlength=len(par))
    out["bifurcations_all_branches_kept_and_superficial"] = int(((kids >= 2) & (kids_surface == kids) & in_field).sum())
    out["kept_superficial_across_1.2mm_arteries"] = int((over & row_surface & (tree.vtype == 1)).sum())
    out["kept_superficial_across_1.2mm_veins"] = int((over & row_surface & (tree.vtype == 2)).sum())
    return out
