"""A small network in the exchange format whose every count is known by hand (for the tests).

The eye has average calibre (both traits 1), so that the average lumen is the lumen. Everything lies at a
depth of 30 um in a retina whose IPL/INL border is at 100 um, except one drawn twig at 120 um (below the
superficial slab). Nodes are 10 um apart and lie 3 um off the round numbers, so that no node falls on a
circle or on the edge of the ring or of the field. Role names are round 2's.

Drawn (role "drawn vessel"):
  A   artery, 30 um: (1.803, 0) -> (0.303, 0). Crosses the circles 1.5, 1.2, 1.0, 0.8, 0.6, 0.45 once.
  a1..a4  arterial twigs, 12 um, 0.2 mm towards +y from A at x = 1.353, 1.103, 0.903, 0.703 (cross no circle)
  a5  arterial branch, 20 um, from A at x = 0.503: 0.7 mm towards +y, then 0.8 mm towards -x along y = 0.7
      (crosses 0.6 once, 0.8 twice, and the vein V at (0, 0.7))
  V   vein, 22 um: (0, 1.803) -> (0, 0.553). Crosses 1.5, 1.2, 1.0, 0.8, 0.6 once.
  v1, v2  venous branches, 16 um, 0.1 mm towards -x from V at y = 1.203 and 0.903 (cross no circle)
  d   arterial twig, 12 um, 0.1 mm towards -y from A at x = 1.253, at a depth of 120 um (below the slab),
      joined to A by one steep drawn piece without length in the plane
Not drawn:
  p   "precapillary arteriole" (kind 1, bed 4), 8 um, 0.05 mm towards -y from A at x = 1.203: a blind end
  cA  capillary (kind 3, bed 1), 6.5 um: from the tip of a2 (1.103, 0.2) straight to V at (0, 1.003)
  cB  capillary: from the tip of a3 (0.903, 0.2) straight to V at (0, 0.803)
  n   "radial peripapillary capillary" (kind 3, bed 0): (-0.603, -0.603) -> (-0.603, -1.003), joined to nothing
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

ROLES = ["drawn vessel", "precapillary arteriole", "postcapillary venule", "capillary", "radial peripapillary capillary"]
RING_AREA = float(np.pi * (1.4**2 - 0.5**2))
LEN_CA = float(np.hypot(1.103, 0.803))
LEN_CB = float(np.hypot(0.903, 0.603))

# what the harness has to find (see the docstring; lengths in mm)
KNOWN = {
    "circles_all": {"0.45": 1, "0.60": 3, "0.80": 4, "1.00": 2, "1.20": 2},
    "circles_25": {"0.45": 1, "0.60": 1, "0.80": 1, "1.00": 1, "1.20": 1},
    "ring_length": {"under 12": 0.0, "12 to 15": 0.8, "15 to 20": 0.2, "20 to 25": 0.85 + 1.5, "25 and more": 0.9},
    "nfl_ring_length": 0.4,
    "drawn_below_the_slab": 0.1,
    "kept_length_in_field": 1.2 + 1.5 + 0.95 + 0.2,
    "kept_length_at_20_in_field": 1.2 + 1.5 + 0.95,
    "crossings_among_kept": 1,
    "bifurcations_all_branches_kept": 3,
    "bifurcations_parent_kept": 8,  # the five forks of A in the slab, the node where d leaves it, two on V
    "pathways_arterial": 5,  # a1 to a4 and d, where they leave A
    "trunks": 2,
    "artery": {"followed_mm": 1.19, "forks_drawn": 6, "side_branches_drawn": 6, "side_added": 1, "capillaries": 0, "forks_any": 7, "orders_dropped_drawn": 1, "order_at_entry_drawn": 2},
    "vein": {"followed_mm": 0.94, "forks_drawn": 2, "side_branches_drawn": 2, "side_added": 0, "capillaries": 2, "forks_any": 4, "orders_dropped_drawn": 1, "order_at_entry_drawn": 2},
    "places": {"arterial": 3, "arterial_share_under_15": 2 / 3, "venous": 2, "venous_share_under_15": 0.0},
    "ways_capillaries_only": {"median": LEN_CA, "longest": LEN_CA, "shorter": LEN_CB},
    "ways_with_twigs": {"median": LEN_CA + 0.2, "longest": LEN_CA + 0.2},
}


def _line(p, q, step=0.01):
    p, q = np.asarray(p, float), np.asarray(q, float)
    k = max(1, int(round(np.linalg.norm(q - p) / step)))
    return [p + (q - p) * i / k for i in range(k + 1)]


class _Builder:
    def __init__(self):
        self.xyz, self.index, self.rows = [], {}, []

    def node(self, p, depth):
        key = (round(float(p[0]), 6), round(float(p[1]), 6), round(depth, 6))
        if key not in self.index:
            self.index[key] = len(self.xyz)
            self.xyz.append([float(p[0]), float(p[1]), depth])
        return self.index[key]

    def vessel(self, points, lumen_um, kind, bed, role, depth=0.03, away_from_root=True):
        """A chain through `points`; its pieces run from the first point on (the side of the root)."""
        chain = []
        for p, q in zip(points[:-1], points[1:]):
            part = _line(p, q)
            chain += part if not chain else part[1:]
        ids = [self.node(p, depth) for p in chain]
        for u, v in zip(ids[:-1], ids[1:]):
            a, b = (u, v) if away_from_root else (v, u)
            self.rows.append((a, b, lumen_um / 2000.0, kind, bed, np.nan, np.nan, ROLES.index(role)))


def write(prefix: str | Path, side: float = 3.0, margin: float = 0.4) -> Path:
    prefix = Path(prefix)
    prefix.parent.mkdir(parents=True, exist_ok=True)
    b = _Builder()
    b.vessel([(1.803, 0.0), (0.303, 0.0)], 30.0, 1, 1, "drawn vessel")
    for x in (1.353, 1.103, 0.903, 0.703):
        b.vessel([(x, 0.0), (x, 0.2)], 12.0, 1, 1, "drawn vessel")
    b.vessel([(0.503, 0.0), (0.503, 0.7), (-0.297, 0.7)], 20.0, 1, 1, "drawn vessel", away_from_root=False)  # stored tip first: the harness must not lean on the order of a and b
    b.vessel([(0.0, 1.803), (0.0, 0.553)], 22.0, 2, 1, "drawn vessel")
    for y in (1.203, 0.903):
        b.vessel([(0.0, y), (-0.1, y)], 16.0, 2, 1, "drawn vessel")
    # the twig below the slab leaves A through a node of its own depth: join it with one steep piece
    top = b.node((1.253, 0.0), 0.03)
    low = b.node((1.253, 0.0), 0.12)
    b.rows.append((top, low, 12.0 / 2000.0, 1, 1, np.nan, np.nan, 0))
    b.vessel([(1.253, 0.0), (1.253, -0.1)], 12.0, 1, 1, "drawn vessel", depth=0.12)
    b.vessel([(1.203, 0.0), (1.203, -0.05)], 8.0, 1, 4, "precapillary arteriole")
    for tip, drain in (((1.103, 0.2), (0.0, 1.003)), ((0.903, 0.2), (0.0, 0.803))):
        pts = [np.array(tip) + (np.array(drain) - np.array(tip)) * i / 120 for i in range(121)]
        ids = [b.node(p, 0.03) for p in pts]
        for u, v in zip(ids[:-1], ids[1:]):
            b.rows.append((u, v, 6.5 / 2000.0, 3, 1, np.nan, np.nan, ROLES.index("capillary")))
    b.vessel([(-0.603, -0.603), (-0.603, -1.003)], 6.5, 3, 0, "radial peripapillary capillary")
    nodes = pd.DataFrame(np.array(b.xyz), columns=["x", "y", "depth"])
    nodes.index.name = "node"
    nodes["pressure"] = np.nan
    seg = pd.DataFrame(b.rows, columns=["a", "b", "radius", "kind", "bed", "flow", "speed", "role"])
    for column, kind in (("kind", "int8"), ("bed", "int8"), ("role", "int8")):
        seg[column] = seg[column].astype(kind)
    nodes.to_parquet(f"{prefix}_nodes.parquet")
    seg.to_parquet(f"{prefix}_segments.parquet")
    meta = {"seed": 1, "field": {"centre": [0.0, 0.0], "side": side, "margin": margin}, "roles": ROLES,
            "anat": {"eye": {"caliber": 1.0, "vein_to_artery": 1.0}}, "what": "a synthetic network of the harness's tests"}  # fmt: skip
    Path(f"{prefix}.json").write_text(json.dumps(meta) + "\n")
    g = np.linspace(-2.0, 2.0, 41)
    flat = lambda v: np.full((41, 41), v, np.float32)  # noqa: E731
    np.savez(f"{prefix}_layers.npz", x=g, y=g, z_nfl_gcl=flat(0.02), z_gcl_ipl=flat(0.06), z_ipl_inl=flat(0.10), z_inl_opl=flat(0.14), z_opl_onl=flat(0.17), z_rpe=flat(0.30))
    return prefix
