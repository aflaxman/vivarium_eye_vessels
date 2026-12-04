"""Measurements on the graphs of the prototype, each by the definition of its source.

    python measure.py [part ...]     parts: chan units depth fall rpc fovea zone flow free cross
                                     (none: all); raw numbers go to cache/measure_<part>.json

Everything is measured on the two tables of a network (nodes, segments) as they are saved;
the units and the crossings are read from the description that is saved with them.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

import assemble as A
import eyes as E
import field as F
import layers as L
from beds import A1, BORDER, BRIDGE, COLLECTING, DOWN, MESH, PARAMS, RING, RPC, TREE, UP, V1

HERE = Path(__file__).resolve().parent
CACHE = HERE.parent / "cache"
SEEDS = (2001, 57)
MARGIN = 0.6


def tables_of(res: dict) -> dict:
    nodes, seg = res["nodes"], res["segments"]
    x, y, z = (nodes[c].to_numpy() for c in ("x", "y", "depth"))
    a, b = seg["a"].to_numpy(), seg["b"].to_numpy()
    t = dict(x=x, y=y, z=z, a=a, b=b, pressure=nodes["pressure"].to_numpy())
    for name in ("radius", "kind", "bed", "role", "unit", "link", "flow", "speed"):
        t[name] = seg[name].to_numpy()
    t["length"] = np.sqrt((x[a] - x[b]) ** 2 + (y[a] - y[b]) ** 2 + (z[a] - z[b]) ** 2)
    t["mx"], t["my"], t["mz"] = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b]), 0.5 * (z[a] + z[b])
    t["rbc"] = A.red_cell_speed(t["flow"], t["radius"])
    t["d_um"] = 2e3 * t["radius"]
    t["eye"] = res["out"]["eye"]
    return t


def in_square(t: dict, centre: tuple[float, float], side: float) -> np.ndarray:
    return (np.abs(t["mx"] - centre[0]) <= side / 2) & (np.abs(t["my"] - centre[1]) <= side / 2)


def wmean(v, w):
    return float(np.average(v, weights=w)) if len(v) and np.sum(w) > 0 else None


def wsd(v, w):
    if not len(v) or np.sum(w) <= 0:
        return None
    m = np.average(v, weights=w)
    return float(np.sqrt(np.average((v - m) ** 2, weights=w)))


def chan_network(t: dict) -> np.ndarray:
    """The network of Chan 2012 that a piece belongs to by its depth: 0 nerve fibre layer,
    1 ganglion cell layer and superficial half of the inner plexiform layer, 2 deep half of
    the inner plexiform and superficial half of the inner nuclear layer, 3 deeper."""
    lay = L.layers(t["mx"], t["my"], t["eye"])
    z = t["mz"]
    return np.where(z < lay["z_nfl_gcl"], 0, np.where(z < lay["z_gcl_ipl"] + 0.5 * lay["ipl"], 1,
                    np.where(z < lay["z_ipl_inl"] + 0.5 * lay["inl"], 2, 3)))


def raster(t: dict, pick: np.ndarray, box: tuple[float, float, float, float], um: float = 1.0, width_um: float | None = None) -> np.ndarray:
    """Binary picture of the chosen pieces projected en face, drawn at their lumen (or at
    ``width_um``; 0: one pixel)."""
    x0, y0, x1, y1 = box
    w, h = int(round((x1 - x0) * 1000 / um)), int(round((y1 - y0) * 1000 / um))
    img = Image.new("1", (w, h), 0)
    draw = ImageDraw.Draw(img)
    idx = np.flatnonzero(pick)
    xa, ya = (t["x"][t["a"][idx]] - x0) * 1000 / um, (y1 - t["y"][t["a"][idx]]) * 1000 / um
    xb, yb = (t["x"][t["b"][idx]] - x0) * 1000 / um, (y1 - t["y"][t["b"][idx]]) * 1000 / um
    wide = t["d_um"][idx] if width_um is None else np.full(len(idx), float(width_um))
    wide = np.maximum(1, np.round(wide / um)).astype(int)
    for k in range(len(idx)):
        draw.line([(xa[k], ya[k]), (xb[k], yb[k])], fill=1, width=int(wide[k]))
        if wide[k] >= 3:
            r = wide[k] / 2
            draw.ellipse((xb[k] - r, yb[k] - r, xb[k] + r, yb[k] + r), fill=1)
    return np.asarray(img, bool)


def loops(picture: np.ndarray, least_px: int = 30) -> np.ndarray:
    """Areas (pixels) of the regions of background that vessels enclose: those that do not
    reach the edge of the picture."""
    label, count = ndimage.label(~picture)
    area = np.bincount(label.ravel(), minlength=count + 1)
    edge = np.unique(np.r_[label[0], label[-1], label[:, 0], label[:, -1]])
    keep = np.ones(count + 1, bool)
    keep[edge] = False
    keep[0] = False
    return area[keep & (area >= least_px)]


def vessel_segments(t: dict, pick: np.ndarray) -> dict:
    """Join the chosen pieces into vessel segments, each from one junction (or end) to the
    next. Returns per segment its length (mm), chord, flow, red-cell speed and transit time."""
    idx = np.flatnonzero(pick)
    a, b = t["a"][idx], t["b"][idx]
    n = len(t["x"])
    deg = np.bincount(np.r_[a, b], minlength=n)
    ends = np.r_[a, b]
    piece = np.r_[np.arange(len(idx)), np.arange(len(idx))]
    order = np.argsort(ends, kind="stable")
    node_sorted, piece_sorted = ends[order], piece[order]
    first = (deg[node_sorted] == 2) & np.r_[True, node_sorted[1:] != node_sorted[:-1]]
    i = np.flatnonzero(first)
    count, label = connected_components(coo_matrix((np.ones(len(i)), (piece_sorted[i], piece_sorted[i + 1])), shape=(len(idx), len(idx))), directed=False)
    length = np.bincount(label, t["length"][idx], minlength=count)
    flow = np.bincount(label, np.abs(np.nan_to_num(t["flow"][idx])) * t["length"][idx], minlength=count) / np.maximum(length, 1e-12)
    with np.errstate(divide="ignore", invalid="ignore"):
        transit = np.bincount(label, t["length"][idx] / np.maximum(t["rbc"][idx], 1e-9), minlength=count)
    lumen = np.bincount(label, t["d_um"][idx] * t["length"][idx], minlength=count) / np.maximum(length, 1e-12)
    # the two ends of a segment: its nodes that are not of degree 2
    terminal = deg[ends] != 2
    seg_of, node_of = label[piece[terminal]], ends[terminal]
    order = np.argsort(seg_of, kind="stable")
    seg_of, node_of = seg_of[order], node_of[order]
    start = np.flatnonzero(np.r_[True, seg_of[1:] != seg_of[:-1]])
    stop = np.r_[start[1:], len(seg_of)] - 1
    chord = np.full(count, np.nan)
    two = (stop - start) == 1
    s = seg_of[start[two]]
    chord[s] = np.hypot(t["x"][node_of[start[two]]] - t["x"][node_of[stop[two]]], t["y"][node_of[start[two]]] - t["y"][node_of[stop[two]]])
    cx = np.bincount(label, t["mx"][idx] * t["length"][idx], minlength=count) / np.maximum(length, 1e-12)
    cy = np.bincount(label, t["my"][idx] * t["length"][idx], minlength=count) / np.maximum(length, 1e-12)
    return dict(label=label, pieces=idx, length=length, chord=chord, flow=flow, transit=transit, lumen=lumen, x=cx, y=cy)


def upstream_paths(t: dict, wide_um: float = 8.0, rounds: int = 400) -> dict:
    """For every node the way back against the flow, at every node through the vessel that
    brings most blood, to the first vessel wider than ``wide_um``: its length (mm) and the
    number of junctions passed."""
    n = len(t["x"])
    flow = np.nan_to_num(t["flow"])
    into = np.where(flow >= 0, t["b"], t["a"])
    source = np.where(flow >= 0, t["a"], t["b"])
    order = np.lexsort((np.abs(flow), into))
    last = np.r_[into[order][1:] != into[order][:-1], True]
    main = np.full(n, -1)
    main[into[order][last]] = order[last]  # the piece that brings most blood into each node
    has = main >= 0
    deg = np.bincount(np.r_[t["a"], t["b"]], minlength=n)
    wide = np.zeros(n, bool)
    wide[has] = (t["d_um"][main[has]] > wide_um) | (t["role"][main[has]] == TREE)
    step_len = np.zeros(n)
    step_len[has] = t["length"][main[has]]
    up = np.full(n, -1)
    up[has] = source[main[has]]
    dist, junctions = np.zeros(n), np.zeros(n, np.int32)
    current = np.arange(n)
    alive = has & ~wide
    reached = wide.copy()
    for _ in range(rounds):
        if not alive.any():
            break
        i = np.flatnonzero(alive)
        c = current[i]
        dist[i] += step_len[c]
        nxt = up[c]
        junctions[i] += deg[nxt] >= 3
        current[i] = nxt
        stop_wide = wide[nxt]
        stop_none = ~has[nxt]
        reached[i[stop_wide]] = True
        alive[i[stop_wide | stop_none]] = False
    return dict(dist=dist, junctions=junctions, reached=reached)


def build(seed: int, centre: tuple[float, float], side: float, margin: float = MARGIN) -> dict:
    res = A.make(seed, centre, side, margin)
    res["t"] = tables_of(res)
    return res


# ---------------------------------------------------------------------------------------------
def part_chan() -> dict:
    """Chan 2012: 2 mm nasal of the fovea; capillaries are vessels under 10 um."""
    out = {}
    for seed in SEEDS:
        res = build(seed, (2.0, 0.0), 1.0, 0.7)
        t = res["t"]
        network = chan_network(t)
        row = dict(nfl_um=float(1e3 * L.nfl_thickness(np.array([2.0]), np.array([0.0]), t["eye"])[0]), lumen_um=t["eye"]["lumen_um"],
                   density_traits=[t["eye"]["density"]] + list(t["eye"]["density_bed"]))
        for side in (1.0, 0.64):
            ins = in_square(t, (2.0, 0.0), side)
            box = (2.0 - side / 2, -side / 2, 2.0 + side / 2, side / 2)
            per = {}
            for k, name in enumerate(("nfl", "rgcl_sipl", "dipl_sinl", "dinl")):
                cap = (network == k) & (t["d_um"] < 10.0)
                m = ins & cap
                picture = raster(t, cap, box)
                tube = raster(t, cap, box, width_um=8.3)
                faces = loops(picture)
                per[name] = dict(
                    length_per_area=float(t["length"][m].sum() / side**2),
                    length_per_area_all_vessels=float(t["length"][ins & (network == k)].sum() / side**2),
                    lumen_area_fraction=float(picture.mean()),
                    area_fraction_at_8p3_um=float(tube.mean()),
                    mean_lumen_um=wmean(t["d_um"][m], t["length"][m]),
                    loops=int(len(faces)), loop_area_mean_um2=float(faces.mean()) if len(faces) else None,
                    loop_area_median_um2=float(np.median(faces)) if len(faces) else None,
                )
            by_label = {}
            for bed, name in enumerate(("nfl", "superficial", "intermediate", "deep", "connecting")):
                m = ins & (t["bed"] == bed)
                by_label[name] = dict(all=float(t["length"][m].sum() / side**2), drawn=float(t["length"][m & (t["role"] == TREE)].sum() / side**2),
                                      under_10_um=float(t["length"][m & (t["d_um"] < 10)].sum() / side**2),
                                      capillary_kind=float(t["length"][m & (t["kind"] == 3)].sum() / side**2))
            row[f"field_{side:g}mm"] = dict(by_depth=per, by_label=by_label)
        out[str(seed)] = row
        print("chan", seed, json.dumps(row["field_1mm"]["by_depth"], default=float)[:900], flush=True)
        print("   by label", row["field_1mm"]["by_label"], flush=True)
    return out


def realized_units(res: dict, inner: float, outer: float) -> dict:
    """The pathways of a field as they are in the graph: which beds each reaches."""
    t, units = res["t"], res["out"]["units"]
    gid = res["out"]["gid"]
    n = len(t["x"])
    touch = np.zeros(n, bool)  # nodes at which a superficial vessel that is not drawn begins or ends
    sup = np.isin(t["bed"], (0, 1)) & (t["role"] != TREE) & (np.abs(np.nan_to_num(t["flow"])) > 0)
    touch[t["a"][sup]] = True
    touch[t["b"][sup]] = True
    unit_of = t["unit"]
    has_mid = set(np.unique(unit_of[np.isin(t["role"], (DOWN, UP)) | ((t["bed"] == 2) & np.isin(t["role"], (A1, V1)))]).tolist())
    mid_drain = set(np.unique(unit_of[(t["bed"] == 2) & (t["role"] == V1)]).tolist())
    mid_feed = set(np.unique(unit_of[(t["bed"] == 2) & (t["role"] == A1)]).tolist())
    deep_drain = set(np.unique(unit_of[t["role"] == COLLECTING]).tolist())
    deep_feed = set(np.unique(unit_of[(t["bed"] == 3) & (t["role"] == A1)]).tolist())
    tip_lumen = {}
    rows = []
    for u in units:
        r = float(np.hypot(u["x"], u["y"]))
        if not (inner <= r <= outer):
            continue
        s = bool(touch[gid[u["twig"]]].any())
        if u["vtype"] == 1:
            pattern = ("S" if s else "") + ("I" if u["index"] in mid_feed else "") + ("D" if u["index"] in deep_feed else "")
        else:
            pattern = ("S" if s else "") + ("I" if u["index"] in mid_drain else "") + ("D" if u["index"] in deep_drain else "")
        rows.append((u["vtype"], pattern, u["pattern"], u["flow"], 2e3 * res["out"]["plan"]["radius"][u["tip"]]))
    area = np.pi * (outer**2 - inner**2)
    feed = [r for r in rows if r[0] == 1]
    drain = [r for r in rows if r[0] == 2]

    def shares(rows_, index):
        names, counts = np.unique([r[index] for r in rows_], return_counts=True)
        return {str(k): round(float(v) / max(len(rows_), 1), 3) for k, v in zip(names, counts)}

    return dict(
        area_mm2=float(area), feeding=len(feed), draining=len(drain), feeding_per_mm2=len(feed) / area, draining_per_mm2=len(drain) / area,
        feeding_planned=shares(feed, 2), feeding_realized=shares(feed, 1), draining_planned=shares(drain, 2), draining_realized=shares(drain, 1),
        deep_collecting_venules_per_mm2=sum("D" in r[1] for r in drain) / area,
        feeding_superficial_first_share=sum(r[1].startswith("S") and "I" in r[1] for r in feed) / max(sum("I" in r[1] for r in feed), 1),
        tip_lumen_um=dict(feeding_mean=float(np.mean([r[4] for r in feed])) if feed else None, draining_mean=float(np.mean([r[4] for r in drain])) if drain else None,
                          feeding_at_least_12=float(np.mean([r[4] >= 12 for r in feed])) if feed else None,
                          draining_at_least_12=float(np.mean([r[4] >= 12 for r in drain])) if drain else None),
        flow_per_feeding_nl_min=float(np.mean([r[3] for r in feed]) * 60e3) if feed else None,
    )


def part_units() -> dict:
    """An 2020 and Cabral 2022: pathways in the parafovea (0.5 to 1.4 mm from the centre)."""
    out = {}
    for seed in SEEDS:
        res = build(seed, (0.0, 0.0), 3.0)
        out[str(seed)] = dict(parafovea_0p5_1p4=realized_units(res, 0.5, 1.4))
        t = res["t"]
        ins = (np.hypot(t["mx"], t["my"]) >= 0.5) & (np.hypot(t["mx"], t["my"]) <= 1.4)
        lum = {}
        for name, pick in (("capillary", t["kind"] == 3), ("precapillary arteriole (in a bed)", t["role"] == A1), ("postcapillary venule (in a bed)", t["role"] == V1),
                           ("descending arteriole", t["role"] == DOWN), ("ascending venule", t["role"] == UP), ("collecting venule", t["role"] == COLLECTING),
                           ("terminal ring", t["role"] == RING), ("capillary between beds", t["role"] == BRIDGE)):
            m = pick & (ins | (t["role"] == RING))
            if m.any():
                lum[name] = dict(mean_um=wmean(t["d_um"][m], t["length"][m]), sd_um=wsd(t["d_um"][m], t["length"][m]),
                                 p5=float(np.percentile(t["d_um"][m], 5)), p95=float(np.percentile(t["d_um"][m], 95)), length_mm=float(t["length"][m].sum()))
        out[str(seed)]["lumen"] = lum
        print("units", seed, json.dumps(out[str(seed)], default=float), flush=True)
    res = build(2001, (0.0, 0.0), 6.0)
    out["2001_6mm_perifovea_1p5_3p0"] = realized_units(res, 1.5, 3.0)
    print("units 6 mm", json.dumps(out["2001_6mm_perifovea_1p5_3p0"], default=float), flush=True)
    return out


def depth_profile(t: dict, centre: tuple[float, float], side: float) -> dict:
    ins = in_square(t, centre, side) & (t["role"] != TREE)
    row = {}
    for bed, name in ((1, "superficial"), (2, "intermediate"), (3, "deep")):
        m = ins & (t["bed"] == bed)
        if t["length"][m].sum() < 0.05:
            row[name] = None
            continue
        z_um = 1e3 * t["mz"][m]
        hist, edges = np.histogram(z_um, bins=np.arange(0, 400, 6.0), weights=t["length"][m])
        row[name] = dict(mean_um=wmean(z_um, t["length"][m]), mode_um=float(edges[np.argmax(hist)] + 3.0), length_per_area=float(t["length"][m].sum() / side**2))
    lay = L.layers(np.array([centre[0]]), np.array([centre[1]]), t["eye"])
    row["boundaries_um"] = {k: float(1e3 * lay[k][0]) for k in ("z_nfl_gcl", "z_gcl_ipl", "z_ipl_inl", "z_inl_opl", "z_opl_onl")}
    return row


def part_depth() -> dict:
    """Lavia 2020: depth of the beds in 0.3 x 0.3 mm samples along the temporal meridian."""
    out = {}
    for seed in SEEDS:
        rows = {}
        for ecc in (1, 2, 3, 4, 5, 6, 7, 8, 10):
            res = build(seed, (-float(ecc), 0.0), 0.6, 0.45)
            row = depth_profile(res["t"], (-float(ecc), 0.0), 0.3)
            wide = depth_profile(res["t"], (-float(ecc), 0.0), 0.6)
            row["sample_0p6mm"] = {k: (v and v["mean_um"]) for k, v in wide.items() if k != "boundaries_um"}
            rows[str(ecc)] = row
            s, i, d = (row[k] and row[k]["mean_um"] for k in ("superficial", "intermediate", "deep"))
            print("depth", seed, ecc, "mm temporal:", [v and round(v, 1) for v in (s, i, d)], "modes", [row[k] and row[k]["mode_um"] for k in ("superficial", "intermediate", "deep")], flush=True)
        out[str(seed)] = rows
    return out


def part_fall() -> dict:
    """Lavia 2020, Torres-Villaros 2026: length per area of each bed along the meridians."""
    out = {}
    places = dict(temporal=[(-e, 0.0) for e in (1, 2, 3, 4, 5, 5.6, 6.5, 7.2, 7.9, 9, 10)], nasal=[(e, 0.0) for e in (1, 2, 3, 7, 8, 8.9, 10)],
                  superior=[(0.0, e) for e in (1, 2, 4, 5.5, 6.5, 7.5, 8.5)], inferior=[(0.0, -e) for e in (1, 2, 4, 5.5, 6.2, 7.0)])
    for seed in SEEDS:
        per = {}
        for meridian, spots in places.items():
            if seed != SEEDS[0] and meridian != "temporal":
                continue
            rows = []
            for c in spots:
                res = build(seed, c, 0.8, 0.45)
                t = res["t"]
                ins = in_square(t, c, 0.8) & (t["role"] != TREE)
                rows.append(dict(ecc=float(np.hypot(*c)), **{name: float(t["length"][ins & (t["bed"] == bed)].sum() / 0.64) for bed, name in
                                                              ((0, "nfl"), (1, "superficial"), (2, "intermediate"), (3, "deep"), (4, "connecting"))},
                                 drawn=float(t["length"][in_square(t, c, 0.8) & (t["role"] == TREE)].sum() / 0.64)))
                print("fall", seed, meridian, {k: round(v, 2) for k, v in rows[-1].items()}, flush=True)
            per[meridian] = rows
        out[str(seed)] = per
    return out


def part_rpc() -> dict:
    """Jia 2017, Yu 2015, Mase 2016: the capillaries of the nerve fibre layer."""
    out = {}
    seed = 57
    eye = E.traits_of(seed)
    disc = np.asarray(eye["disc"])
    res = build(seed, tuple(disc), 4.5)
    t = res["t"]
    rpc = (t["bed"] == 0)
    cell = 0.15
    gx = np.arange(disc[0] - 2.25, disc[0] + 2.25, cell) + cell / 2
    gy = np.arange(disc[1] - 2.25, disc[1] + 2.25, cell) + cell / 2
    ix_ = np.floor((t["mx"] - (disc[0] - 2.25)) / cell).astype(int)
    iy_ = np.floor((t["my"] - (disc[1] - 2.25)) / cell).astype(int)
    ok = rpc & (ix_ >= 0) & (ix_ < len(gx)) & (iy_ >= 0) & (iy_ < len(gy))
    grid = np.zeros((len(gy), len(gx)))
    np.add.at(grid, (iy_[ok], ix_[ok]), t["length"][ok])
    grid /= cell**2
    cx, cy = np.meshgrid(gx, gy)
    nfl = 1e3 * L.nfl_thickness(cx, cy, eye)
    d = np.hypot(cx - disc[0], cy - disc[1])
    outside = d > 1.1 * eye["disc_radius"]
    bins = [(0, 17.9), (17.9, 28), (28, 38), (38, 48), (48, 60), (60, 80), (80, 110), (110, 400)]
    out["length_per_area_by_nfl_thickness"] = []
    for lo, hi in bins:
        m = outside & (nfl >= lo) & (nfl < hi)
        if m.any():
            mid = float(nfl[m].mean())
            jia = 0.84 * (1 - 0.81 ** max((mid - 17.9) / 9.0, 0.0))
            out["length_per_area_by_nfl_thickness"].append(dict(nfl_um=[lo, hi], cells=int(m.sum()), mean_nfl_um=mid, rpc_mm_per_mm2=float(grid[m].mean()),
                                                                 share_of_cells_with_rpc=float((grid[m] > 0).mean()), jia_device_density=float(jia)))
    ring = outside & (d < eye["disc_radius"] + 1.0)
    angle = np.degrees(np.arctan2(cy - disc[1], cx - disc[0])) % 360
    out["spacing_within_1mm_of_disc_edge_um"] = {f"{lo}-{lo + 60}": float(1e3 / max(grid[ring & (angle >= lo) & (angle < lo + 60)].mean(), 1e-9)) for lo in range(0, 360, 60)}
    out["mean_within_1mm_of_disc_edge_mm_per_mm2"] = float(grid[ring].mean())
    out["rpc_count"] = int(res["out"]["rpc_count"])
    seg = vessel_segments(t, (t["role"] == RPC))
    out["rpc_segment_length_mm"] = dict(mean=float(seg["length"].mean()), p5=float(np.percentile(seg["length"], 5)), p95=float(np.percentile(seg["length"], 95)))
    print("rpc", json.dumps(out, default=float), flush=True)
    # along the ridge of the superior arcuate bundle
    to_fovea = -disc / np.hypot(*disc)
    rows = []
    for dist in (2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0):
        phi = np.deg2rad(max(L.NFL["hump_angle"][0] + eye["hump_shift"][0] - L.NFL["bend"] * (dist - L.NFL["d_ref"]), L.NFL["bend_floor"]))
        sup = np.array([-to_fovea[1], to_fovea[0]])
        if sup[1] < 0:
            sup = -sup
        c = disc + dist * (np.cos(phi) * to_fovea + np.sin(phi) * sup)
        r = build(seed, (float(c[0]), float(c[1])), 0.8, 0.45)
        tt = r["t"]
        ins = in_square(tt, (float(c[0]), float(c[1])), 0.8)
        rows.append(dict(from_disc_centre_mm=dist, from_disc_edge_mm=dist - eye["disc_radius"], x=float(c[0]), y=float(c[1]),
                         nfl_um=float(1e3 * L.nfl_thickness(c[:1], c[1:], eye)[0]), rpc_mm_per_mm2=float(tt["length"][ins & (tt["bed"] == 0)].sum() / 0.64)))
        print("rpc ridge", rows[-1], flush=True)
    out["along_superior_ridge"] = rows
    # nearest to the fovea
    near = {}
    for s in SEEDS:
        r = build(s, (0.0, 0.0), 6.0)
        tt = r["t"]
        m = tt["bed"] == 0
        near[str(s)] = float(np.hypot(tt["mx"][m], tt["my"][m]).min()) if m.any() else None
    out["nearest_to_fovea_mm"] = near
    print("rpc nearest to fovea", near, flush=True)
    return out


def zone_of_graph(t: dict, beds: tuple[int, ...] = (0, 1), half: float = 0.9, um: float = 2.0) -> dict | None:
    """The largest region about the fovea free of the vessels of the chosen beds, and the
    polygon through the vessels that bound it."""
    box = (-half, -half, half, half)
    pick = np.isin(t["bed"], beds) & (np.abs(t["mx"]) < half) & (np.abs(t["my"]) < half)
    picture = raster(t, pick, box, um=um, width_um=0)
    label, _ = ndimage.label(~picture)
    centre = label[picture.shape[0] // 2, picture.shape[1] // 2]
    if centre == 0:
        return None
    region = label == centre
    if region[0].any() or region[-1].any() or region[:, 0].any() or region[:, -1].any():
        return None
    near = ndimage.binary_dilation(region, iterations=2)
    nodes = np.unique(np.r_[t["a"][pick], t["b"][pick]])
    px = np.clip(((t["x"][nodes] + half) * 1000 / um).astype(int), 0, picture.shape[1] - 1)
    py = np.clip(((half - t["y"][nodes]) * 1000 / um).astype(int), 0, picture.shape[0] - 1)
    rim = nodes[near[py, px]]
    ys, xs = np.nonzero(region)
    c = np.array([xs.mean() * um / 1000 - half, half - ys.mean() * um / 1000])
    ang = np.arctan2(t["y"][rim] - c[1], t["x"][rim] - c[0])
    order = np.argsort(ang)
    stats = E.polygon_stats(t["x"][rim][order], t["y"][rim][order])
    stats["pixel_area"] = float(region.sum() * (um / 1000) ** 2)
    stats["rim_nodes"] = int(len(rim))
    return stats


def part_fovea() -> dict:
    """Tam 2010, Popovic 2011, Pinhas 2014: capillary length per area about the foveal centre."""
    out = {}
    for seed in SEEDS:
        res = build(seed, (0.0, 0.0), 3.0)
        t = res["t"]
        r = np.hypot(t["mx"], t["my"])
        ring = np.asarray(res["out"]["ring"])
        zone = E.polygon_stats(ring[:, 0], ring[:, 1])
        edge = np.interp(np.arctan2(t["my"], t["mx"]), *_polar(ring))  # radius of the terminal ring in the direction of each piece
        row = dict(zone_area_mm2=zone["area"], zone_effective_radius_mm=float(np.sqrt(zone["area"] / np.pi)))
        sets = dict(all_beds=np.ones(len(r), bool), superficial_label=np.isin(t["bed"], (0, 1)), superficial_and_intermediate=np.isin(t["bed"], (0, 1, 2, 4)))
        for name, pick in sets.items():
            rings = {}
            for lo, hi in ((0.3, 0.4), (0.4, 0.8), (0.3, 0.8), (0.8, 1.2), (1.2, 1.5)):
                m = pick & (r >= lo) & (r < hi)
                rings[f"{lo:g}-{hi:g}mm"] = float(t["length"][m].sum() / (np.pi * (hi**2 - lo**2)))
            # a band of 0.15 degrees (44 um) outward from the terminal ring, the ring included
            band = pick & (r >= edge - 0.006) & (r < edge + 0.044)
            band_area = _band_area(ring, 0.044)
            rings["band_44um_at_zone_edge"] = float(t["length"][band].sum() / band_area)
            for reach in (0.5, 0.75):
                m = pick & (r >= edge - 0.006) & (r < reach)
                rings[f"zone_edge_to_{reach:g}mm"] = float(t["length"][m].sum() / (np.pi * reach**2 - zone["area"]))
            row[name] = rings
        # density against the distance from the edge of the zone (Rosen 2019: rings of 200 um)
        prof = []
        for k in range(7):
            m = np.isin(t["bed"], (0, 1, 2, 4)) & (t["role"] != TREE) & (r >= edge + 0.2 * k) & (r < edge + 0.2 * (k + 1))
            prof.append(float(t["length"][m].sum() / _band_area(ring, 0.2 * (k + 1), 0.2 * k)))
        row["superficial_and_intermediate_rings_of_200um_from_zone_edge"] = prof
        # inner retinal thickness at the innermost capillaries
        lay = L.layers(ring[:, 0], ring[:, 1], t["eye"])
        row["inner_retina_at_ring_um"] = dict(mean=float(1e3 * lay["inner"].mean()), horizontal=float(1e3 * lay["inner"][np.abs(ring[:, 1]) < 0.05].mean()),
                                              vertical=float(1e3 * lay["inner"][np.abs(ring[:, 0]) < 0.05].mean()))
        out[str(seed)] = row
        print("fovea", seed, json.dumps(row, default=float), flush=True)
    return out


def _polar(ring: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    ang = np.arctan2(ring[:, 1], ring[:, 0])
    order = np.argsort(ang)
    a, r = ang[order], np.hypot(ring[order, 0], ring[order, 1])
    return np.r_[a[-1] - 2 * np.pi, a, a[0] + 2 * np.pi], np.r_[r[-1], r, r[0]]


def _band_area(ring: np.ndarray, outer: float, inner: float = 0.0) -> float:
    a, r = _polar(ring)
    theta = np.linspace(-np.pi, np.pi, 2001)
    rad = np.interp(theta, a, r)
    return float(np.trapezoid(0.5 * ((rad + outer) ** 2 - (rad + inner) ** 2), theta))


def part_zone(grown_seeds: tuple[int, ...] = (2001, 57, 11, 12, 13, 14), population: int = 1000) -> dict:
    """The avascular zone: on the graph of a few grown eyes, and over many eyes from the
    terminal ring alone, which needs the traits of an eye but not its growth."""
    out = dict(grown={})
    p = PARAMS
    for seed in grown_seeds:
        res = build(seed, (0.0, 0.0), 2.0, 0.5)
        t = res["t"]
        ring = np.asarray(res["out"]["ring"])
        planned = E.polygon_stats(ring[:, 0], ring[:, 1])
        graph = zone_of_graph(t, (0, 1))
        full = zone_of_graph(t, (0, 1, 2, 3, 4))
        ring_nodes = np.unique(np.r_[t["a"][t["role"] == RING], t["b"][t["role"] == RING]])
        ang = np.arctan2(t["y"][ring_nodes], t["x"][ring_nodes])
        order = np.argsort(ang)
        course = E.polygon_stats(t["x"][ring_nodes][order], t["y"][ring_nodes][order])
        deep = zone_of_graph(t, (3,), half=0.95)
        mid = zone_of_graph(t, (2,), half=0.95)
        out["grown"][str(seed)] = dict(ring_polygon=planned, graph_superficial=graph, graph_all_beds=full, ring_course=course,
                                       intermediate_alone=mid and dict(area=mid["area"], effective_diameter_um=2e3 * np.sqrt(mid["area"] / np.pi)),
                                       deep_alone=deep and dict(area=deep["area"], effective_diameter_um=2e3 * np.sqrt(deep["area"] / np.pi)))
        print("zone grown", seed, "ring polygon", {k: round(v, 4) for k, v in planned.items() if k != "centre"}, "graph", graph and {k: round(v, 4) for k, v in graph.items() if k != "centre"},
              "deep", deep and round(deep["area"], 3), "mid", mid and round(mid["area"], 3), flush=True)
    rows = []
    start = time.time()
    rr = np.sqrt((np.arange(20) + 0.5) / 20) * 0.5
    aa = np.deg2rad(np.arange(0, 360, 30))
    RR, AA = np.meshgrid(rr, aa)
    for seed in range(1, population + 1):
        eye = E.traits_of(seed)
        ring = F.outline(eye, seed, 0.0, p["ring_spacing"], p["ring_wobble"])
        st = E.polygon_stats(ring[:, 0], ring[:, 1])
        lay = L.layers(ring[:, 0], ring[:, 1], eye)
        st["inner_at_ring_um"] = float(1e3 * lay["inner"].mean())
        st["central_foveal_thickness_um"] = float(1e3 * L.layers(np.zeros(1), np.zeros(1), eye)["z_rpe"][0])
        st["central_subfield_thickness_um"] = float(1e3 * L.layers(RR * np.cos(AA), RR * np.sin(AA), eye)["z_rpe"].mean())
        st["engine_area"] = E.outline_stats(L._engine_outline(np.deg2rad(np.arange(0, 360, 2.0)), eye["engine_faz"]), np.deg2rad(np.arange(0, 360, 2.0)))["area"]
        if seed <= 300:
            st.update(L.pit_metrics(eye))
        rows.append(st)
    import pandas as pd

    d = pd.DataFrame(rows)
    out["population"] = dict(
        eyes=population, seconds=round(time.time() - start, 1),
        area=dict(mean=float(d.area.mean()), sd=float(d.area.std()), median=float(d.area.median()), p5=float(d.area.quantile(0.05)), p95=float(d.area.quantile(0.95)),
                  min=float(d.area.min()), max=float(d.area.max()), skew=float(d.area.skew())),
        effective_diameter_um=dict(mean=float((2e3 * np.sqrt(d.area / np.pi)).mean()), sd=float((2e3 * np.sqrt(d.area / np.pi)).std())),
        acircularity=dict(mean=float(d.acircularity.mean()), sd=float(d.acircularity.std()), min=float(d.acircularity.min()), max=float(d.acircularity.max())),
        axis_ratio=dict(mean=float(d.axis_ratio.mean()), sd=float(d.axis_ratio.std()), median=float(d.axis_ratio.median()), min=float(d.axis_ratio.min()), max=float(d.axis_ratio.max())),
        axis_angle_deg=dict(mean=float(d.axis_angle_deg.mean()), sd=float(d.axis_angle_deg.std()), iqr=float(d.axis_angle_deg.quantile(0.75) - d.axis_angle_deg.quantile(0.25))),
        inner_at_ring_um=dict(mean=float(d.inner_at_ring_um.mean()), sd=float(d.inner_at_ring_um.std()), r_with_area=float(np.corrcoef(d.inner_at_ring_um, d.area)[0, 1])),
        area_over_engine_area=dict(mean=float((d.area / d.engine_area).mean()), max=float((d.area / d.engine_area).max())),
        r_area_central_foveal_thickness=float(np.corrcoef(d.area, d.central_foveal_thickness_um)[0, 1]),
        r_area_central_subfield_thickness=float(np.corrcoef(d.area, d.central_subfield_thickness_um)[0, 1]),
        slope_mm2_per_um_central_subfield=float(np.polyfit(d.central_subfield_thickness_um, d.area, 1)[0]),
        r_diameter_central_foveal_thickness=float(np.corrcoef(np.sqrt(d.area), d.central_foveal_thickness_um)[0, 1]),
        central_foveal_thickness_um=dict(mean=float(d.central_foveal_thickness_um.mean()), sd=float(d.central_foveal_thickness_um.std())),
        central_subfield_thickness_um=dict(mean=float(d.central_subfield_thickness_um.mean()), sd=float(d.central_subfield_thickness_um.std())),
    )
    s = d.iloc[:300]
    out["population"]["pit_300_eyes"] = dict(
        depth_um=dict(mean=float(s.pit_depth_um.mean()), sd=float(s.pit_depth_um.std())), diameter_mm=dict(mean=float(s.pit_diameter_mm.mean()), sd=float(s.pit_diameter_mm.std())),
        slope_deg=dict(mean=float(s.pit_slope_deg.mean()), sd=float(s.pit_slope_deg.std())),
        rho2_area_pit_volume=float(np.corrcoef(s.area, s.pit_volume_mm3)[0, 1] ** 2), rho2_area_pit_depth=float(np.corrcoef(s.area, s.pit_depth_um)[0, 1] ** 2),
        rho2_area_pit_diameter=float(np.corrcoef(s.area, s.pit_diameter_mm)[0, 1] ** 2),
    )
    print("zone population", json.dumps(out["population"], default=float), flush=True)
    return out


def part_flow() -> dict:
    """Adaptive-optics studies of the parafovea: speed and flow of capillaries."""
    out = {}
    for seed in SEEDS:
        res = build(seed, (0.0, 0.0), 3.0)
        t = res["t"]
        r = np.hypot(t["mx"], t["my"])
        row = dict(eye_blood_flow_ul_min=t["eye"]["blood_flow_ul_min"], capillary_lumen_trait_um=t["eye"]["lumen_um"])
        units = [u for u in res["out"]["units"] if u["vtype"] == 1]
        for name, reach in (("within_0p75mm", 0.75), ("within_1p5mm", 1.5)):
            cap = (t["kind"] == 3) & (r < reach) & np.isfinite(t["flow"])
            w = t["length"][cap]
            v, q = t["rbc"][cap], np.abs(t["flow"][cap])
            item = dict(
                red_cell_speed_mean=wmean(v, w), red_cell_speed_cv=wsd(v, w) / wmean(v, w), red_cell_speed_median=float(np.median(v)),
                mean_speed_over_lumen=wmean(t["speed"][cap], w),
                share_slower_than_0p1=wmean((v < 0.1).astype(float), w), share_slower_than_0p05=wmean((v < 0.05).astype(float), w),
                share_faster_than_3p7=wmean((v > 3.7).astype(float), w),
                flow_pl_s_mean=1e6 * wmean(q, w), flow_pl_s_median=1e6 * float(np.median(q)),
                lumen_um=dict(mean=wmean(t["d_um"][cap], w), sd=wsd(t["d_um"][cap], w), p2p5=float(np.percentile(t["d_um"][cap], 2.5)), p97p5=float(np.percentile(t["d_um"][cap], 97.5))),
            )
            by_bed = {}
            for bed, bname in ((0, "nfl"), (1, "superficial"), (2, "intermediate"), (3, "deep")):
                m = (t["kind"] == 3) & (r < reach) & np.isfinite(t["flow"]) & (t["bed"] == bed)
                if m.any():
                    by_bed[bname] = wmean(t["rbc"][m], t["length"][m])
            item["red_cell_speed_by_bed"] = by_bed
            sup_mid = (t["kind"] == 3) & (r < reach) & np.isfinite(t["flow"]) & np.isin(t["bed"], (1, 2))
            if "deep" in by_bed:
                item["deep_over_superficial_and_intermediate"] = by_bed["deep"] / wmean(t["rbc"][sup_mid], t["length"][sup_mid])
            feed = sum(u["flow"] for u in units if np.hypot(u["x"], u["y"]) < reach)
            zone_area = E.polygon_stats(*np.asarray(res["out"]["ring"]).T)["area"]
            item["tissue_flow_ul_min_per_mm2"] = 60.0 * feed / (np.pi * reach**2 - zone_area)
            nt = (t["role"] != TREE) & (r < reach) & np.isfinite(t["flow"])
            item["flow_weighted_path_mm"] = float((np.abs(t["flow"][nt]) * t["length"][nt]).sum() / max(feed, 1e-12))
            item["transit_time_s"] = float((np.pi * t["radius"][nt] ** 2 * t["length"][nt]).sum() / max(feed, 1e-12))
            row[name] = item
        # vessel segments between junctions (Neriyanuri 2023, Ding 2026)
        cap_all = (t["kind"] == 3) & np.isfinite(t["flow"])
        seg = vessel_segments(t, cap_all)
        near = (np.hypot(seg["x"], seg["y"]) < 0.75) & np.isfinite(seg["chord"]) & (seg["chord"] > 1e-6)
        row["capillary_segments_within_0p75mm"] = dict(
            count=int(near.sum()), length_um=dict(mean=float(1e3 * seg["length"][near].mean()), sd=float(1e3 * seg["length"][near].std()), median=float(1e3 * np.median(seg["length"][near]))),
            tortuosity=dict(mean=float((seg["length"][near] / seg["chord"][near]).mean()), sd=float((seg["length"][near] / seg["chord"][near]).std())),
            transit_ms_median=float(1e3 * np.median(seg["transit"][near])), flow_pl_s_mean=float(1e6 * seg["flow"][near].mean()),
        )
        # division of the flow where one capillary divides into two (Ding 2025)
        n = len(t["x"])
        flow = np.nan_to_num(t["flow"])
        src = np.where(flow >= 0, t["a"], t["b"])
        dst = np.where(flow >= 0, t["b"], t["a"])
        okp = cap_all & (np.abs(flow) > 0)
        n_out = np.bincount(src[okp], minlength=n)
        n_in = np.bincount(dst[okp], minlength=n)
        deg = np.bincount(np.r_[t["a"], t["b"]], minlength=n)
        split = np.flatnonzero((n_out == 2) & (n_in == 1) & (deg == 3) & (np.hypot(t["x"], t["y"]) < 0.75))
        order = np.argsort(src[okp], kind="stable")
        s_sorted, f_sorted = src[okp][order], np.abs(flow[okp][order])
        first = np.searchsorted(s_sorted, split)
        ratio = np.maximum(f_sorted[first], f_sorted[first + 1]) / np.maximum(np.minimum(f_sorted[first], f_sorted[first + 1]), 1e-15)
        row["diverging_junctions_within_0p75mm"] = dict(count=int(len(split)), flow_ratio_mean=float(np.mean(np.minimum(ratio, 50.0))), flow_ratio_median=float(np.median(ratio)))
        # the way from the feeding arteriole (first vessel wider than 8 um) to a capillary
        paths = upstream_paths(t, 8.0)
        pick = (t["kind"] == 3) & (r < 0.6) & np.isfinite(t["flow"])
        nodes_ = t["b"][pick]
        okn = paths["reached"][nodes_]
        dist, junc = 1e3 * paths["dist"][nodes_][okn], paths["junctions"][nodes_][okn]
        row["path_from_arteriole_wider_than_8um_within_0p6mm"] = dict(
            share_reached=float(okn.mean()), length_um=dict(mean=float(dist.mean()), median=float(np.median(dist)), p5=float(np.percentile(dist, 5)), p95=float(np.percentile(dist, 95))),
            junctions=dict(median=float(np.median(junc)), p5=float(np.percentile(junc, 5)), p95=float(np.percentile(junc, 95))))
        up = np.array([u.get("arterial_pressure_mmhg") for u in res["meta"]["units"] if u["vessel"] == 1 and u.get("arterial_pressure_mmhg") is not None], float)
        up = up[np.isfinite(up)]
        row["pressure_feeding_twig_above_venules_mmhg"] = dict(median=float(np.median(up)), p5=float(np.percentile(up, 5)), p95=float(np.percentile(up, 95)))
        # the graph as a system of pipes
        nt = t["role"] != TREE
        deg_all = np.bincount(np.r_[t["a"], t["b"]], minlength=n)
        ends = np.r_[t["a"][nt], t["b"][nt]]
        row["pieces"] = int(len(t["a"]))
        row["blind_ends_of_capillaries"] = int((deg_all[np.unique(ends)] == 1).sum())
        net_in = np.bincount(dst, np.abs(flow), minlength=n) - np.bincount(src, np.abs(flow), minlength=n)
        inner = (deg_all >= 2) & (np.hypot(t["x"], t["y"]) < 1.4)
        tree_node = np.zeros(n, bool)
        tree_node[np.r_[t["a"][~nt], t["b"][~nt]]] = True
        row["largest_imbalance_at_a_capillary_node_pl_s"] = float(1e6 * np.abs(net_in[inner & ~tree_node]).max())
        # where the blood of the deep bed comes from
        deep_nodes = np.zeros(n, bool)
        dm = (t["bed"] == 3)
        deep_nodes[np.r_[t["a"][dm], t["b"][dm]]] = True
        enter = (t["bed"] == 4) & deep_nodes[dst] & (r < 1.4) & (np.abs(flow) > 0)
        q_bridge = float(np.abs(flow[enter & (t["role"] == BRIDGE)]).sum())
        q_down = float(np.abs(flow[enter & (t["role"] == DOWN)]).sum())
        row["deep_bed_inflow"] = dict(share_by_capillaries_from_the_intermediate_bed=q_bridge / max(q_bridge + q_down, 1e-15),
                                      share_by_descending_arterioles=q_down / max(q_bridge + q_down, 1e-15))
        down = (t["role"] == DOWN)
        row["descending_arterioles_that_skip_the_intermediate_bed"] = _skips(res)
        # drawn vessels: in which layer their centre lies
        tr = (t["role"] == TREE) & (r < 1.5)
        lay = L.layers(t["mx"][tr], t["my"][tr], t["eye"])
        row["drawn_vessels_centre_in"] = dict(nfl_or_gcl=wmean((t["mz"][tr] < lay["z_gcl_ipl"]).astype(float), t["length"][tr]),
                                              ipl=wmean(((t["mz"][tr] >= lay["z_gcl_ipl"]) & (t["mz"][tr] < lay["z_ipl_inl"])).astype(float), t["length"][tr]),
                                              deeper=wmean((t["mz"][tr] >= lay["z_ipl_inl"]).astype(float), t["length"][tr]))
        cross = np.hypot(t["x"][t["a"]], t["y"][t["a"]]) < 1.2
        cross_b = np.hypot(t["x"][t["b"]], t["y"][t["b"]]) < 1.2
        cut = (t["role"] == TREE) & (cross != cross_b)
        row["drawn_vessels_crossing_circle_1p2mm"] = dict(arteries=int((cut & (t["kind"] == 1)).sum()), veins=int((cut & (t["kind"] == 2)).sum()))
        out[str(seed)] = row
        print("flow", seed, json.dumps(row, default=float), flush=True)
    return out


def _skips(res: dict) -> dict:
    """Feeding pathways whose arteriole reaches the deep bed without a stop at the intermediate one."""
    total = direct = 0
    for u in res["out"]["units"]:
        if u["vtype"] == 1 and u.get("landing_rows"):
            total += 1
            direct += u.get("hub") is None
    return dict(pathways_with_a_deep_arteriole=total, without_a_stop_in_the_intermediate_bed=direct)


def part_free() -> dict:
    """Balaratnasingam 2018, Arthur 2019: the capillary-free zone beside arteries and veins."""
    out = {}
    res = build(2001, (0.0, 0.0), 6.0)
    t = res["t"]
    cap = (t["bed"] == 1) & (t["role"] != TREE)
    tree = cKDTree(np.column_stack([t["mx"][cap], t["my"][cap]]))
    cx, cy = t["mx"][cap], t["my"][cap]
    for kind, kname in ((1, "artery"), (2, "vein")):
        for lo, hi in ((10, 20), (20, 40), (40, 200)):
            pick = np.flatnonzero((t["role"] == TREE) & (t["kind"] == kind) & (t["d_um"] >= lo) & (t["d_um"] < hi) & (np.abs(t["mx"]) < 2.8) & (np.abs(t["my"]) < 2.8))
            if len(pick) == 0:
                continue
            pick = pick[:: max(1, len(pick) // 3000)]
            widths, missing = [], 0
            for i in pick:
                ax, ay, bx, by = t["x"][t["a"][i]], t["y"][t["a"][i]], t["x"][t["b"][i]], t["y"][t["b"][i]]
                d = np.array([bx - ax, by - ay])
                d = d / max(np.hypot(*d), 1e-9)
                near = tree.query_ball_point([t["mx"][i], t["my"][i]], 0.25)
                if not near:
                    missing += 2
                    continue
                ox, oy = cx[near] - t["mx"][i], cy[near] - t["my"][i]
                along, across = ox * d[0] + oy * d[1], -ox * d[1] + oy * d[0]
                slab = np.abs(along) < 0.02
                for sign in (1, -1):
                    side = slab & (sign * across > 0)
                    if side.any():
                        widths.append(max(float(np.abs(across[side]).min() - t["radius"][i]), 0.0))
                    else:
                        missing += 1
            w = 1e3 * np.array(widths)
            out[f"{kname}_{lo}_to_{hi}um"] = dict(samples=int(len(w)), sides_without_a_capillary_within_250um=int(missing), mean_um=float(w.mean()), median_um=float(np.median(w)),
                                                  sd_um=float(w.std()), share_under_5um=float((w < 5).mean()), mean_lumen_um=float(t["d_um"][pick].mean()))
            print("free", kname, lo, hi, out[f"{kname}_{lo}_to_{hi}um"], flush=True)
    out["free_zone_trait_um"] = t["eye"]["free_zone_um"]
    return out


def part_cross() -> dict:
    """Feist 1992 and others: which vessel lies on top where an artery crosses a vein."""
    out = {}
    fields = [(2001, (0.0, 0.0), 6.0), (2001, (4.76, 0.18), 6.0), (2001, (-4.24, 4.24), 6.0), (2001, (-4.24, -4.24), 6.0), (2001, (9.0, 3.0), 6.0), (2001, (9.0, -3.0), 6.0),
              (57, (0.0, 0.0), 6.0), (57, (4.79, 0.62), 6.0), (57, (-4.24, 4.24), 6.0), (57, (-4.24, -4.24), 6.0), (57, (9.0, 3.0), 6.0), (57, (9.0, -3.0), 6.0)]
    rows = []
    for seed, centre, side in fields:
        o = F.build(seed, centre, side, 0.3, dict(points=dict(svp=1.0, icp=1.0, dcp=1.0), rpc_more=0.0))  # the drawn vessels with their depth; hardly any capillaries
        net, cr = o["net"], o["crossings"]
        links = net.links
        tree = links["role"] == TREE
        kind_of = np.zeros(net.count, np.int8)
        kind_of[links["a"][tree]] = links["kind"][tree]
        kind_of[links["b"][tree]] = links["kind"][tree]
        rad_of = np.zeros(net.count)
        np.maximum.at(rad_of, links["a"][tree], links["radius"][tree])
        np.maximum.at(rad_of, links["b"][tree], links["radius"][tree])
        art, ven = np.flatnonzero(kind_of == 1), np.flatnonzero(kind_of == 2)
        if len(cr["x"]) == 0 or len(art) == 0 or len(ven) == 0:
            continue
        q = np.column_stack([cr["x"], cr["y"]])
        inside = (np.abs(q[:, 0] - centre[0]) < side / 2) & (np.abs(q[:, 1] - centre[1]) < side / 2)
        da, ia = cKDTree(np.column_stack([net.x[art], net.y[art]])).query(q)
        dv, iv = cKDTree(np.column_stack([net.x[ven], net.y[ven]])).query(q)
        za, zv = net.z[art[ia]], net.z[ven[iv]]
        gap = np.abs(za - zv) - rad_of[art[ia]] - rad_of[ven[iv]]
        disc = np.asarray(o["eye"]["disc"])
        lay = L.layers(q[:, 0], q[:, 1], o["eye"])
        lowest = np.maximum(za + rad_of[art[ia]], zv + rad_of[ven[iv]])
        for k in np.flatnonzero(inside & (np.hypot(*(q - disc).T) > 1.05 * o["eye"]["disc_radius"])):
            rows.append(dict(seed=seed, below_inner_retina=bool(lowest[k] > lay["inner"][k]), lumens_um=[float(2e3 * rad_of[art[ia[k]]]), float(2e3 * rad_of[ven[iv[k]]])], x=float(q[k, 0]), y=float(q[k, 1]), nasal=bool(q[k, 0] > disc[0]), rule_artery_on_top=bool(cr["artery_on_top"][k]),
                             graph_artery_on_top=bool(za[k] < zv[k]), gap_um=float(1e3 * gap[k]), from_disc_mm=float(np.hypot(*(q[k] - disc)))))
        print("cross", seed, centre, "crossings", int(inside.sum()), flush=True)
    # one crossing may lie in two fields
    seen, unique = set(), []
    for r in rows:
        key = (r["seed"], round(r["x"], 4), round(r["y"], 4))
        if key not in seen:
            seen.add(key)
            unique.append(r)
    rows = unique
    temporal = [r for r in rows if not r["nasal"]]
    nasal = [r for r in rows if r["nasal"]]
    out = dict(
        crossings=len(rows), artery_on_top=float(np.mean([r["graph_artery_on_top"] for r in rows])),
        temporal=dict(n=len(temporal), artery_on_top=float(np.mean([r["graph_artery_on_top"] for r in temporal])) if temporal else None),
        nasal=dict(n=len(nasal), artery_on_top=float(np.mean([r["graph_artery_on_top"] for r in nasal])) if nasal else None),
        graph_agrees_with_rule=float(np.mean([r["graph_artery_on_top"] == r["rule_artery_on_top"] for r in rows])),
        lumens_apart=float(np.mean([r["gap_um"] >= -0.01 for r in rows])), smallest_gap_um=float(min(r["gap_um"] for r in rows)),
        median_gap_um=float(np.median([r["gap_um"] for r in rows])),
        rule_artery_on_top=float(np.mean([r["rule_artery_on_top"] for r in rows])),
        lower_vessel_below_the_inner_retina=float(np.mean([r["below_inner_retina"] for r in rows])),
        both_30um_or_more=dict(n=int(sum(min(r["lumens_um"]) >= 30 for r in rows)),
                               artery_on_top=float(np.mean([r["graph_artery_on_top"] for r in rows if min(r["lumens_um"]) >= 30] or [np.nan]))),
        crossings_per_mm2_in_the_central_6mm=float(np.mean([sum(1 for r in rows if r["seed"] == s_ and abs(r["x"]) < 3 and abs(r["y"]) < 3) / 36.0 for s_ in SEEDS])),
        note="crossings on the nerve head (within 1.05 disc radii) are left out",
    )
    print("cross", json.dumps(out), flush=True)
    return out


def part_depthpop(eyes: int = 300) -> dict:
    """Depth of the three beds over many eyes at places on the temporal meridian, from the rule
    of depth of each bed (field.py) and the layers of each eye; no eye is grown for it."""
    p = PARAMS
    places = (1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 10.0)
    rows = {e: [] for e in places}
    for seed in range(1, eyes + 1):
        eye = E.traits_of(seed)
        xs = -np.array(places)
        lay = L.layers(xs, np.zeros_like(xs), eye)
        thin, lo_um, hi_um = p["svp_level_thin"]
        s_ = np.clip((1e3 * lay["gcl"] - lo_um) / (hi_um - lo_um), 0.0, 1.0)
        svp = lay["z_nfl_gcl"] + (thin + (p["svp_level"][0] - thin) * s_ * s_ * (3.0 - 2.0 * s_)) * lay["gcl"]
        icp = np.clip(lay["z_ipl_inl"] + 0.0015, lay["z_gcl_ipl"] + 0.6 * lay["ipl"], lay["z_ipl_inl"] + 0.45 * lay["inl"])
        dcp = lay["z_inl_opl"] - 0.001
        for k, e in enumerate(places):
            rows[e].append((1e3 * svp[k], 1e3 * icp[k], 1e3 * dcp[k]))
    out = {}
    for e in places:
        v = np.array(rows[e])
        out[f"{e:g}"] = dict(superficial=dict(mean=float(v[:, 0].mean()), sd=float(v[:, 0].std())), intermediate=dict(mean=float(v[:, 1].mean()), sd=float(v[:, 1].std())),
                             deep=dict(mean=float(v[:, 2].mean()), sd=float(v[:, 2].std())), superficial_to_intermediate=float((v[:, 1] - v[:, 0]).mean()),
                             intermediate_to_deep=float((v[:, 2] - v[:, 1]).mean()), superficial_to_deep=float((v[:, 2] - v[:, 0]).mean()))
        print("depth over", eyes, "eyes at", e, "mm temporal:", {k: (round(val["mean"], 1) if isinstance(val, dict) else round(val, 1)) for k, val in out[f"{e:g}"].items()}, flush=True)
    return out


PARTS = dict(depthpop=part_depthpop, chan=part_chan, units=part_units, depth=part_depth, fall=part_fall, rpc=part_rpc, fovea=part_fovea, zone=part_zone, flow=part_flow, free=part_free, cross=part_cross)

if __name__ == "__main__":
    for name in sys.argv[1:] or list(PARTS):
        start = time.time()
        result = PARTS[name]()
        (CACHE / f"measure_{name}.json").write_text(json.dumps(result, indent=1, default=float) + "\n")
        print(f"[{name}] {time.time() - start:.1f} s", flush=True)
