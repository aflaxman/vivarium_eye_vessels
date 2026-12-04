"""Per-eye values that the corrections of the JSON need: exact low percentiles of the distance
from a terminal to the nearest vessel of the other system, and the 36 sectors round the fovea
with points 0.5 um apart (ends included)."""
import json
import numpy as np
import chk_lib as L
from vivarium_eye_vessels.retina import ARTERY, VEIN, plexus

out = {}
for seed in range(2001, 2013):
    state, nodes = L.grow(seed)
    net = L.Net(nodes)
    rec = {"fields": {}}
    sets = {v: L.SegmentSet(net.p0[net.seg_type == v], net.p1[net.seg_type == v]) for v in (ARTERY, VEIN)}
    for name, field in L.fields_of(state).items():
        inside = L.in_field(net.xy, field)
        f = {}
        for v, o, label in ((ARTERY, VEIN, "artery"), (VEIN, ARTERY, "vein")):
            term = np.flatnonzero(inside & net.terminal & (net.vtype == v))
            d = sets[o].distance(net.xy[term], k=12) * 1000.0
            f[f"{label}_terminal_to_other_vessel_um"] = {"min": float(d.min()), "p10": float(np.percentile(d, 10)), "median": float(np.median(d)), "mean": float(d.mean()), "p90": float(np.percentile(d, 90)), "p99": float(np.percentile(d, 99)), "max": float(d.max())}
        rec["fields"][name] = f
    # sectors
    faz = state["anat"]["faz"]
    close = (np.hypot(*net.p0.T) < 2.5) | (np.hypot(*net.p1.T) < 2.5)
    p0, p1, length = net.p0[close], net.p1[close], net.seg_len[close]
    pieces = np.maximum(np.ceil(length / 0.0005), 1).astype(np.int64)
    seg = np.repeat(np.arange(len(p0)), pieces + 1)
    first = np.cumsum(pieces + 1) - (pieces + 1)
    frac = (np.arange(len(seg)) - first[seg]) / pieces[seg]
    pts = p0[seg] + frac[:, None] * (p1[seg] - p0[seg])
    r = np.hypot(*pts.T)
    theta = np.mod(np.arctan2(pts[:, 1], pts[:, 0]), 2 * np.pi)
    beyond = (r - plexus._faz_outline(pts, faz)) * 1000
    sector = np.minimum((theta / (2 * np.pi) * 36).astype(int), 35)
    inner = np.array([beyond[sector == s].min() for s in range(36)])
    inner_r = np.array([r[sector == s].min() for s in range(36)])
    area = float(0.5 * (inner_r**2).sum() * 2 * np.pi / 36)
    rec["sectors"] = {"minus_planned_um": {"min": float(inner.min()), "p10": float(np.percentile(inner, 10)), "median": float(np.median(inner)), "mean": float(inner.mean()), "p90": float(np.percentile(inner, 90)), "p99": float(np.percentile(inner, 99)), "max": float(inner.max())}, "area_mm2": area, "equivalent_radius_mm": float(np.sqrt(area / np.pi))}
    out[seed] = rec
    print(seed, {k: round(v, 2) for k, v in rec["sectors"]["minus_planned_um"].items()}, round(area, 4), flush=True)
json.dump(out, open(L.OUT / "exact_extras.json", "w"), indent=1)
