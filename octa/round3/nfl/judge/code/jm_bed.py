"""The bed of the nerve fibre layer of one network, measured by the judge of round 3's third stage.

    python jm_bed.py PREFIX OUT.json [--window CX CY]

The judge's own script: nothing of the builder's measuring code is read, and nothing of a prototype (the fibre axis is
written here from the specification's 2.1; the disc centre comes from the description of the network). One code for the
delivered refined prototype ("before") and for the rebuilt bed ("now").

Definitions
- bed: pieces with bed label 0 that are not drawn. link: pieces of role 11 (the rebuilt bed's capillaries to the
  superficial bed; bed label 4). Lengths are en face.
- profile: length per area in rings about the foveal centre and by side (nasal: within 45 degrees of +x; temporal;
  superior; inferior), every piece cut into parts of at most 2 um and counted where its middle lies.
- course: the vessels of the bed between junctions of the bed's own graph (a point with two pieces at which the course
  turns by more than 45 degrees cuts a vessel as a junction does), joined where they go on through a junction within 30
  degrees of straight (the straightest pair first). A course whose pieces lie, weighted by length, nearer than
  45 degrees to the fibre axis is a CAPILLARY, else a JOIN. A course counts for a region by the place of its middle
  along its length. length over chord: en face.
- depth: against the layer file of the network (z_nfl_gcl, bilinear on its grid of 20 um; the inner limiting membrane is
  depth 0): share of the bed's length whose centre lies below the border to the ganglion cell layer, nearer than 4 um
  above it, nearer than 10 um under the inner limiting membrane. Step of depth: over two pieces in a row (the two
  neighbours of a point of the bed that has two).
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.interpolate import RegularGridInterpolator

LINK_ROLE = 11


def smooth(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


def fibre_axis(x, y, disc):
    """Unit vector along the nerve fibres, specification 2.1."""
    px, py = x - disc[0], y - disc[1]
    qx, qy = x + 8.0, y
    w = 1.0 - smooth((x - (disc[0] - 2.0)) / 3.0)
    p2, q2, r2 = np.maximum(px * px + py * py, 1e-12), np.maximum(qx * qx + qy * qy, 1e-12), np.maximum(x * x + y * y, 1e-12)
    ex = px / p2 - w * qx / q2 - 0.08 * x / r2
    ey = py / p2 - w * qy / q2 - 0.08 * y / r2
    n = np.maximum(np.hypot(ex, ey), 1e-12)
    return ex / n, ey / n


def load(prefix: str):
    nodes = pd.read_parquet(f"{prefix}_nodes.parquet")
    seg = pd.read_parquet(f"{prefix}_segments.parquet")
    meta = json.loads(Path(f"{prefix}.json").read_text())
    index = pd.Index(nodes.index)
    a, b = index.get_indexer(seg["a"].to_numpy()), index.get_indexer(seg["b"].to_numpy())
    return dict(x=nodes["x"].to_numpy(float), y=nodes["y"].to_numpy(float), z=nodes["depth"].to_numpy(float), a=a, b=b, radius=seg["radius"].to_numpy(float),
                kind=seg["kind"].to_numpy(int), bed=seg["bed"].to_numpy(int), role=seg["role"].to_numpy(int), meta=meta)


def region_masks(x, y, centre, side):
    r, theta = np.hypot(x, y), np.arctan2(y, x)
    half = side / 2
    out = {"field proper": ((np.abs(x - centre[0]) <= half) & (np.abs(y - centre[1]) <= half), side * side)}
    fovea_in = abs(centre[0]) + 1.4 <= half + 1e-9 and abs(centre[1]) + 1.4 <= half + 1e-9
    if fovea_in:
        ring = (r >= 0.5) & (r < 1.4)
        area = np.pi * (1.4**2 - 0.5**2)
        out["ring 0.5 to 1.4 mm"] = (ring, area)
        out["ring, nasal"] = (ring & (np.abs(theta) < np.pi / 4), area / 4)
        out["ring, temporal"] = (ring & (np.abs(theta) > 3 * np.pi / 4), area / 4)
        out["ring, superior"] = (ring & (theta >= np.pi / 4) & (theta <= 3 * np.pi / 4), area / 4)
        out["ring, inferior"] = (ring & (theta <= -np.pi / 4) & (theta >= -3 * np.pi / 4), area / 4)
        most = min(half - abs(centre[0]), half - abs(centre[1]))
        for lo in np.arange(0.0, most - 0.25 + 1e-9, 0.25):
            m = (r >= lo) & (r < lo + 0.25)
            a_ = np.pi * ((lo + 0.25) ** 2 - lo**2)
            out[f"ring {lo:.2f} to {lo + 0.25:.2f} mm"] = (m, a_)
            if lo >= 1.0:
                out[f"ring {lo:.2f} to {lo + 0.25:.2f} mm, nasal"] = (m & (np.abs(theta) < np.pi / 4), a_ / 4)
                out[f"ring {lo:.2f} to {lo + 0.25:.2f} mm, temporal"] = (m & (np.abs(theta) > 3 * np.pi / 4), a_ / 4)
    return out


def cut(net, mask, step=0.002):
    """Parts of at most ``step`` of the pieces ``mask``: middle (x, y) and en face length."""
    s = np.flatnonzero(mask)
    xa, ya, xb, yb = net["x"][net["a"][s]], net["y"][net["a"][s]], net["x"][net["b"][s]], net["y"][net["b"][s]]
    length = np.hypot(xb - xa, yb - ya)
    count = np.maximum(1, np.ceil(length / step).astype(int))
    owner = np.repeat(np.arange(len(s)), count)
    k = np.arange(count.sum()) - np.repeat(np.cumsum(count) - count, count)
    t = (k + 0.5) / count[owner]
    return xa[owner] + t * (xb - xa)[owner], ya[owner] + t * (yb - ya)[owner], (length / count)[owner], s[owner]


def chains(n_nodes, a, b, break_node):
    """Vessels between break nodes: for every piece the number of its vessel; per vessel its pieces in order and nodes."""
    m = len(a)
    inc = [[] for _ in range(n_nodes)]
    for k in range(m):
        inc[a[k]].append(k)
        inc[b[k]].append(k)
    label = np.full(m, -1, np.int64)
    out = []
    for k0 in range(m):
        if label[k0] >= 0:
            continue
        # walk both ways from k0 until a break node or a dead end
        pieces = [k0]
        label[k0] = len(out)
        ends = []
        for start in (a[k0], b[k0]):
            node, prev, path = start, k0, []
            nodes_path = [start]
            while not break_node[node]:
                nxt = [k for k in inc[node] if k != prev]
                if len(nxt) != 1 or label[nxt[0]] >= 0:
                    break
                prev = nxt[0]
                label[prev] = len(out)
                path.append(prev)
                node = b[prev] if a[prev] == node else a[prev]
                nodes_path.append(node)
            ends.append((path, nodes_path))
        seq_nodes = ends[0][1][::-1] + ends[1][1]
        seq_pieces = ends[0][0][::-1] + [k0] + ends[1][0]
        out.append((seq_pieces, seq_nodes))
    return label, out


def measure(prefix: str, window: tuple[float, float] | None) -> dict:
    net = load(prefix)
    meta = net["meta"]
    centre, side = meta["field"]["centre"], float(meta["field"]["side"])
    disc = np.asarray(meta["anat"]["disc"], float)
    drawn = net["role"] == 0
    bed = (net["bed"] == 0) & ~drawn
    link = net["role"] == LINK_ROLE
    out: dict = {"prefix": prefix, "field": meta["field"], "pieces": {"bed": int(bed.sum()), "links": int(link.sum())}}

    # ---- profile
    profile = {}
    for name, mask in (("bed", bed), ("links", link)):
        px, py, pl, _ = cut(net, mask)
        regs = region_masks(px, py, centre, side)
        if window is not None:
            regs[f"window 1 x 1 mm at ({window[0]:g}, {window[1]:g})"] = ((np.abs(px - window[0]) <= 0.5) & (np.abs(py - window[1]) <= 0.5), 1.0)
        profile[name] = {k: float(pl[m].sum() / area) for k, (m, area) in regs.items()}
    out["length per area (mm/mm2)"] = profile

    # ---- the graph of the bed and its courses
    s = np.flatnonzero(bed)
    if len(s) == 0:
        return out
    nodes_used, inv = np.unique(np.r_[net["a"][s], net["b"][s]], return_inverse=True)
    ga, gb = inv[: len(s)], inv[len(s) :]
    nx_, ny_, nz_ = net["x"][nodes_used], net["y"][nodes_used], net["z"][nodes_used]
    degree = np.bincount(np.r_[ga, gb], minlength=len(nodes_used))
    # a point with two pieces at which the course turns by more than 45 degrees is a corner (a join that leaves the end of
    # a capillary): vessels are cut there too, so that a capillary and a join are never one vessel
    nb1, nb2 = np.full(len(nodes_used), -1), np.full(len(nodes_used), -1)
    for ends, others in ((ga, gb), (gb, ga)):
        for e, o in zip(ends, others):
            if nb1[e] < 0:
                nb1[e] = o
            elif nb2[e] < 0:
                nb2[e] = o
    two_ = np.flatnonzero(degree == 2)
    v1x, v1y = nx_[two_] - nx_[nb1[two_]], ny_[two_] - ny_[nb1[two_]]
    v2x, v2y = nx_[nb2[two_]] - nx_[two_], ny_[nb2[two_]] - ny_[two_]
    cos_turn = (v1x * v2x + v1y * v2y) / np.maximum(np.hypot(v1x, v1y) * np.hypot(v2x, v2y), 1e-18)
    corner = np.zeros(len(nodes_used), bool)
    corner[two_[cos_turn < np.cos(np.deg2rad(45.0))]] = True
    label, vessels = chains(len(nodes_used), ga, gb, (degree != 2) | corner)
    seg_len = np.hypot(nx_[ga] - nx_[gb], ny_[ga] - ny_[gb])
    # direction of every vessel at its two ends (over up to 20 um)
    def end_direction(seq_nodes, first: bool):
        seq = seq_nodes if first else seq_nodes[::-1]
        x0, y0 = nx_[seq[0]], ny_[seq[0]]
        for node in seq[1:]:
            if np.hypot(nx_[node] - x0, ny_[node] - y0) >= 0.02:
                break
        d = np.array([nx_[node] - x0, ny_[node] - y0])
        return d / max(np.hypot(*d), 1e-12)

    at_node: dict[int, list[tuple[int, np.ndarray]]] = {}
    for v, (_, seq_nodes) in enumerate(vessels):
        if len(seq_nodes) < 2:
            continue
        for first in (True, False):
            node = seq_nodes[0] if first else seq_nodes[-1]
            if degree[node] >= 3 or corner[node]:
                at_node.setdefault(int(node), []).append((v, end_direction(seq_nodes, first)))
    parent = list(range(len(vessels)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for node, items in at_node.items():
        pairs = []
        for i in range(len(items)):
            for j in range(i + 1, len(items)):
                if items[i][0] == items[j][0]:
                    continue
                cosine = float(np.dot(items[i][1], items[j][1]))  # -1: straight on
                pairs.append((cosine, i, j))
        used = set()
        for cosine, i, j in sorted(pairs):
            if cosine > -np.cos(np.deg2rad(30.0)) or i in used or j in used:
                continue
            used.add(i), used.add(j)
            ri, rj = find(items[i][0]), find(items[j][0])
            if ri != rj:
                parent[ri] = rj
    course_of_vessel = np.array([find(v) for v in range(len(vessels))])
    course = course_of_vessel[label]
    mx_, my_ = 0.5 * (nx_[ga] + nx_[gb]), 0.5 * (ny_[ga] + ny_[gb])
    ux, uy = fibre_axis(mx_, my_, disc)
    dx, dy = (nx_[gb] - nx_[ga]) / np.maximum(seg_len, 1e-12), (ny_[gb] - ny_[ga]) / np.maximum(seg_len, 1e-12)
    angle = np.degrees(np.arccos(np.clip(np.abs(dx * ux + dy * uy), 0.0, 1.0)))
    ids, cinv = np.unique(course, return_inverse=True)
    c_len = np.bincount(cinv, seg_len, minlength=len(ids))
    c_angle = np.bincount(cinv, seg_len * angle, minlength=len(ids)) / np.maximum(c_len, 1e-12)
    # middle of a course along its length and its two free ends: order its vessels is not needed for the middle (the piece
    # at which half the length is reached in any walk is not defined for a branched union; the centre of mass by length is used)
    c_mx = np.bincount(cinv, seg_len * mx_, minlength=len(ids)) / np.maximum(c_len, 1e-12)
    c_my = np.bincount(cinv, seg_len * my_, minlength=len(ids)) / np.maximum(c_len, 1e-12)
    # chord: the largest distance between two ends of the course (nodes with one piece of the course)
    piece_nodes = np.r_[ga, gb]
    piece_course = np.r_[cinv, cinv]
    key = piece_course.astype(np.int64) * (len(nodes_used) + 1) + piece_nodes
    uniq, counts = np.unique(key, return_counts=True)
    end_keys = uniq[counts == 1]
    end_course, end_node = end_keys // (len(nodes_used) + 1), end_keys % (len(nodes_used) + 1)
    chord = np.full(len(ids), np.nan)
    order = np.argsort(end_course, kind="stable")
    end_course, end_node = end_course[order], end_node[order]
    starts = np.flatnonzero(np.r_[True, end_course[1:] != end_course[:-1], True])
    for i in range(len(starts) - 1):
        nodes_ = end_node[starts[i] : starts[i + 1]]
        if len(nodes_) == 2:
            chord[end_course[starts[i]]] = np.hypot(nx_[nodes_[0]] - nx_[nodes_[1]], ny_[nodes_[0]] - ny_[nodes_[1]])
    is_cap = c_angle < 45.0
    half = side / 2

    def in_region(cx_, cy_):
        if window is not None:
            return (np.abs(cx_ - window[0]) <= 0.5) & (np.abs(cy_ - window[1]) <= 0.5)
        return (np.abs(cx_ - centre[0]) <= half) & (np.abs(cy_ - centre[1]) <= half)

    here = in_region(c_mx, c_my)
    region_name = f"window 1 x 1 mm at ({window[0]:g}, {window[1]:g})" if window is not None else "field proper"
    area = 1.0 if window is not None else side * side
    caps, joins = here & is_cap, here & ~is_cap

    def q(v):
        v = np.asarray(v, float)
        v = v[np.isfinite(v)]
        if len(v) == 0:
            return None
        return {"n": int(len(v)), "mean": float(v.mean()), "median": float(np.median(v)), "95 %": float(np.quantile(v, 0.95)), "most": float(v.max())}

    two_ends = np.isfinite(chord) & (chord > 1e-9)
    piece_here = in_region(mx_, my_)
    total = float(seg_len[piece_here].sum())
    out["courses"] = {
        "region": region_name,
        "capillaries: length between ends (um)": q(1e3 * c_len[caps]),
        "capillaries: length over chord, mean over capillaries with two ends": float(np.mean((c_len / chord)[caps & two_ends])) if (caps & two_ends).any() else None,
        "capillaries: length over chord, weighted by length": float(np.sum(c_len[caps & two_ends]) / np.sum(chord[caps & two_ends])) if (caps & two_ends).any() else None,
        "capillaries: angle to the fibre axis, mean weighted by length (degrees)": float(np.sum((c_len * c_angle)[caps]) / max(np.sum(c_len[caps]), 1e-12)),
        "capillaries: length (mm)": float(c_len[caps].sum()),
        "joins: number": int(joins.sum()), "joins: length (um)": q(1e3 * c_len[joins]),
        "joins: angle to the fibre axis, mean weighted by length (degrees)": float(np.sum((c_len * c_angle)[joins]) / max(np.sum(c_len[joins]), 1e-12)) if joins.any() else None,
        "joins per mm of capillary": float(joins.sum() / max(c_len[caps].sum(), 1e-12)),
        "share of the bed's length in joins": float(c_len[joins].sum() / max(c_len[here].sum(), 1e-12)),
        "bed's length: share within 10 degrees of the fibre axis": float(seg_len[piece_here & (angle < 10)].sum() / max(total, 1e-12)),
        "bed's length: share within 10 degrees of the perpendicular": float(seg_len[piece_here & (angle > 80)].sum() / max(total, 1e-12)),
        "bed's length: angle to the fibre axis, mean weighted by length (degrees)": float(np.sum((seg_len * angle)[piece_here]) / max(total, 1e-12)),
        "vessels between junctions of the bed's own graph: length (um)": q(1e3 * np.array([seg_len[np.array(p_)].sum() for p_, n_ in vessels if in_region(np.array([nx_[n_[len(n_) // 2]]]), np.array([ny_[n_[len(n_) // 2]]]))[0]])),
        "junctions of the bed's own graph per mm2 (three or more of its pieces)": float(((degree >= 3) & in_region(nx_, ny_)).sum() / area),
        "free ends of the bed's own graph per mm2 (one piece of the bed)": float(((degree == 1) & in_region(nx_, ny_)).sum() / area),
    }

    # ---- where the bed meets other vessels
    on_bed = np.zeros(len(net["x"]), bool)
    on_bed[nodes_used] = True
    other = ~bed & ~drawn
    meets_other = np.zeros(len(net["x"]), bool)
    for ends in (net["a"], net["b"]):
        meets_other[ends[other]] = True
    meets_drawn = np.zeros(len(net["x"]), bool)
    for ends in (net["a"], net["b"]):
        meets_drawn[ends[drawn]] = True
    node_here = in_region(net["x"], net["y"])
    cap_len = max(float(c_len[caps].sum()), 1e-12)
    # links as vessels: connected chains of link pieces, counted by their node on the bed
    ls = np.flatnonzero(link)
    link_nodes_on_bed = np.zeros(len(net["x"]), bool)
    for ends in (net["a"], net["b"]):
        link_nodes_on_bed[ends[ls]] = True
    link_nodes_on_bed &= on_bed
    # which courses carry a link
    node_local = np.full(len(net["x"]), -1, np.int64)
    node_local[nodes_used] = np.arange(len(nodes_used))
    course_with_link = np.zeros(len(ids), bool)
    lk_local = node_local[np.flatnonzero(link_nodes_on_bed)]
    with_link_node = np.zeros(len(nodes_used), bool)
    with_link_node[lk_local] = True
    hit = with_link_node[ga] | with_link_node[gb]
    course_with_link[np.unique(cinv[hit])] = True
    link_len = np.hypot(net["x"][net["a"][ls]] - net["x"][net["b"][ls]], net["y"][net["a"][ls]] - net["y"][net["b"][ls]]) if len(ls) else np.zeros(0)
    link_len3 = np.sqrt(link_len**2 + (net["z"][net["a"][ls]] - net["z"][net["b"][ls]]) ** 2) if len(ls) else np.zeros(0)
    n_links = int((link_nodes_on_bed & node_here).sum())
    out["where the bed meets other vessels"] = {
        "region": region_name,
        "points of the bed at which a vessel of another label that is not drawn stands, per mm of capillary": float((on_bed & meets_other & node_here).sum() / cap_len),
        "points of the bed at which a drawn vessel stands, per mm of capillary": float((on_bed & meets_drawn & node_here).sum() / cap_len),
        "links (role 11) by their point on the bed: number": n_links, "links per mm of capillary": float(n_links / cap_len), "links per mm2": float(n_links / area),
        "link: length in space, mean (um)": float(1e3 * link_len3.sum() / max(int(link_nodes_on_bed.sum()), 1)) if len(ls) else None,
        "link: inclination to the plane, mean weighted by length (degrees)": float(np.degrees(np.sum(link_len3 * np.arctan2(np.abs(net["z"][net["a"][ls]] - net["z"][net["b"][ls]]), np.maximum(link_len, 1e-12))) / max(link_len3.sum(), 1e-12))) if len(ls) else None,
        "capillaries without a link: share by number": float((caps & ~course_with_link).sum() / max(caps.sum(), 1)) if len(ls) else None,
        "capillaries without a link: share by length": float(c_len[caps & ~course_with_link].sum() / cap_len) if len(ls) else None,
    }

    # ---- depth against the layer file
    layer_path = Path(f"{prefix}_layers.npz")
    if layer_path.exists():
        lay = np.load(layer_path)
        border = RegularGridInterpolator((lay["y"], lay["x"]), lay["z_nfl_gcl"], bounds_error=False, fill_value=np.nan)
        zb = border(np.column_stack([my_, mx_]))
        zm = 0.5 * (nz_[ga] + nz_[gb])
        ok = piece_here & np.isfinite(zb)
        tot = max(float(seg_len[ok].sum()), 1e-12)
        both = np.zeros(len(nodes_used), bool)
        both[degree == 2] = True
        # step of depth over two pieces in a row
        first_nb, second_nb = np.full(len(nodes_used), -1), np.full(len(nodes_used), -1)
        for ends, others in ((ga, gb), (gb, ga)):
            for e, o in zip(ends, others):
                if first_nb[e] < 0:
                    first_nb[e] = o
                elif second_nb[e] < 0:
                    second_nb[e] = o
        two = np.flatnonzero((degree == 2) & in_region(nx_, ny_))
        step = 1e3 * np.abs(nz_[first_nb[two]] - nz_[second_nb[two]]) if len(two) else np.zeros(1)
        one_piece = 1e3 * np.abs(nz_[ga] - nz_[gb])[piece_here]
        out["depth"] = {
            "region": region_name,
            "share of length with the centre below the border to the ganglion cell layer": float(seg_len[ok & (zm > zb)].sum() / tot),
            "share of length nearer than 4 um above the border (0.3 um allowed for the grid of the layer file)": float(seg_len[ok & (zm > zb - 0.004 + 0.0003)].sum() / tot),
            "share of length nearer than 10 um under the inner limiting membrane (0.3 um allowed)": float(seg_len[ok & (zm < 0.010 - 0.0003)].sum() / tot),
            "depth of the bed (um): mean; least; most": [float(1e3 * np.average(zm[ok], weights=seg_len[ok])), float(1e3 * zm[ok].min()), float(1e3 * zm[ok].max())],
            "thickness of the layer where the bed is (um): mean; least": [float(1e3 * np.average(zb[ok], weights=seg_len[ok])), float(1e3 * zb[ok].min())],
            "largest step of depth over two pieces in a row (um)": float(step.max()), "the same, 99.9 %": float(np.quantile(step, 0.999)),
            "largest step of depth in one piece (um)": float(one_piece.max()) if len(one_piece) else None,
        }
    lum = 2e3 * net["radius"][s]
    out["lumen of the bed (um): mean by length; SD"] = [float(np.average(lum[piece_here], weights=seg_len[piece_here])), float(np.sqrt(np.average((lum[piece_here] - np.average(lum[piece_here], weights=seg_len[piece_here])) ** 2, weights=seg_len[piece_here])))] if piece_here.any() else None
    return out


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("prefix")
    parser.add_argument("out")
    parser.add_argument("--window", type=float, nargs=2, default=None)
    args = parser.parse_args()
    result = measure(args.prefix, tuple(args.window) if args.window else None)
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(result, indent=1) + "\n")
    p = result["length per area (mm/mm2)"]
    print(Path(args.prefix).name, {k: round(v, 2) for k, v in p["bed"].items() if "ring 0.5" in k or "window" in k or k == "field proper"}, "links", {k: round(v, 2) for k, v in p["links"].items() if "ring 0.5" in k or "window" in k})


if __name__ == "__main__":
    main()
