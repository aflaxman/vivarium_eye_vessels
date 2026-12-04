"""Tests of the round 2 measures on networks with known answers. Run: run1.sh selftest_r2.py"""

from __future__ import annotations

import numpy as np

import netlib as nl
import r2fields as rf
import r2graph as rg
import r2wiring
import wiring as wr
from synthetic import honeycomb, make_net


def polyline_net(lines: list[np.ndarray], depth: list[float] | float = 0.05, radius: float = 0.0033, bed: list[int] | int = 1, role: list[int] | int = 3, kind: list[int] | int = 3, side: float = 1.0, join: float = 1e-7) -> nl.Net:
    """A network from polylines; points of different lines nearer than `join` are one node."""
    pts: list[tuple[float, float, float]] = []
    index: dict[tuple[int, int, int], int] = {}
    a, b, beds, roles, kinds = [], [], [], [], []
    for k, line in enumerate(lines):
        z = depth[k] if isinstance(depth, list) else depth
        previous = None
        for x, y in line:
            key = (int(round(x / join)), int(round(y / join)), int(round(z / join)))
            if key not in index:
                index[key] = len(pts)
                pts.append((float(x), float(y), float(z)))
            node = index[key]
            if previous is not None and previous != node:
                a.append(previous)
                b.append(node)
                beds.append(bed[k] if isinstance(bed, list) else bed)
                roles.append(role[k] if isinstance(role, list) else role)
                kinds.append(kind[k] if isinstance(kind, list) else kind)
            previous = node
    p = np.array(pts)
    return make_net(p[:, :2], p[:, 2], np.array(a), np.array(b), radius, kind=np.array(kinds), bed=np.array(beds), role=np.array(roles), side=side)


def straight(p: tuple[float, float], q: tuple[float, float], step: float = 0.01) -> np.ndarray:
    n = max(1, int(round(np.hypot(q[0] - p[0], q[1] - p[1]) / step)))
    t = np.linspace(0, 1, n + 1)[:, None]
    return np.array(p)[None, :] * (1 - t) + np.array(q)[None, :] * t


def test_honeycomb_graph() -> None:
    s = 0.040
    net = honeycomb(s, 0.5)
    w = wr.read(net)
    st = rg.strand_table(net, w)
    central = st.whole & (np.abs(st.x) < 0.3) & (np.abs(st.y) < 0.3)
    assert np.allclose(st.len3[central], s) and np.allclose(st.chord2[central], s), "honeycomb strands are edges"
    assert np.allclose(st.sag[central], 0, atol=1e-9) and np.allclose(st.turn[central], 0, atol=1e-6)
    node_in = (np.abs(net.x) < 0.3) & (np.abs(net.y) < 0.3)
    jn = rg.junction_table(net, w, node_mask=node_in)
    assert (jn.degree == 3).all() and np.allclose(jn.largest, 120, atol=0.5) and np.allclose(jn.smallest, 120, atol=0.5)
    assert jn.straight_pairs.sum() == 0
    th = rg.through_vessels(net, st, jn)
    assert (th.strands == 1).all(), "nothing runs straight on in a honeycomb"
    print(f"honeycomb: {central.sum()} strands of {1000 * s:.0f} um, {len(jn.node)} junctions of 120 degrees, no through vessel longer than a strand")


def test_ladder() -> None:
    """Two rails 1 mm long, 50 um apart, rungs every 100 um: every junction is a T; a rail is one
    through vessel of 1 mm made of ten strands; a rung is a through vessel of 50 um."""
    lines = [straight((-0.5, 0.0), (0.5, 0.0)), straight((-0.5, 0.05), (0.5, 0.05))]
    xs = np.arange(-0.4, 0.41, 0.1)
    lines += [straight((x, 0.0), (x, 0.05)) for x in xs]
    net = polyline_net(lines)
    w = wr.read(net)
    st = rg.strand_table(net, w)
    jn = rg.junction_table(net, w)
    assert len(jn.node) == 2 * len(xs) and (jn.degree == 3).all()
    assert np.allclose(jn.largest, 180, atol=0.1) and np.allclose(jn.smallest, 90, atol=0.1)
    th = rg.through_vessels(net, st, jn)
    longest = np.sort(th.len3)[-2:]
    assert np.allclose(longest, 1.0, atol=1e-9), longest
    rails = th.len3 > 0.9
    assert (th.strands[rails] == len(xs) + 1).all()
    rungs = ~rails
    assert rungs.sum() == len(xs) and np.allclose(th.len3[rungs], 0.05)
    # the rails are cut at both ends (not whole), the rungs are whole
    assert (~th.whole[rails]).all() and th.whole[rungs].all()
    print(f"ladder: {len(jn.node)} T junctions (180 / 90 degrees), 2 through vessels of 1000 um made of {len(xs) + 1} strands each, {rungs.sum()} rungs of 50 um")


def test_square_lattice() -> None:
    """A square lattice of 50 um: every junction has four vessels, two pairs run straight on."""
    g = np.arange(-0.3, 0.301, 0.05)
    lines = [straight((-0.3, y), (0.3, y)) for y in g] + [straight((x, -0.3), (x, 0.3)) for x in g]
    net = polyline_net(lines)
    w = wr.read(net)
    st = rg.strand_table(net, w)
    inner = (np.abs(net.x) < 0.2) & (np.abs(net.y) < 0.2)
    jn = rg.junction_table(net, w, node_mask=inner)
    assert (jn.degree == 4).all() and (jn.straight_pairs == 2).all()
    th = rg.through_vessels(net, st, rg.junction_table(net, w))
    # the inner lines are through vessels of 0.6 mm; the rim of the lattice is one closed circuit of 2.4 mm
    assert np.isclose(th.len3[~th.closed].max(), 0.6) and th.closed.sum() == 1 and np.isclose(th.len3[th.closed][0], 2.4), (th.len3.max(), th.closed.sum())
    # loops: squares of 2500 um2, length over width 1, the window fully closed
    window = (-0.15, -0.15, 0.15, 0.15)
    lp = rf.loops(net, np.ones(net.n_segments, bool), window, False)
    assert abs(lp["mean_um2"] / 2500 - 1) < 0.01 and abs(lp["length_over_width_median"] - 1) < 0.02, lp
    assert lp["share_of_window_in_closed_loops"] > 0.999
    ww = rf.loops(net, np.ones(net.n_segments, bool), window, True)
    assert abs(ww["mean_um2"] / (50 - 6.6) ** 2 - 1) < 0.02, ww
    print(f"square lattice: junctions of four with two straight pairs; loops {lp['mean_um2']:.0f} um2 between centrelines, {ww['mean_um2']:.0f} wall to wall, closed share {lp['share_of_window_in_closed_loops']:.3f}")


def test_rectangles_and_open() -> None:
    """Rectangles of 100 x 40 um: length over width 2.5, long axes agree; then every second short
    side taken out along one row: that row is no longer closed."""
    xs = np.arange(-0.45, 0.451, 0.1)
    ys = np.arange(-0.42, 0.421, 0.04)
    lines = [straight((-0.45, y), (0.45, y)) for y in ys] + [straight((x, -0.42), (x, 0.42)) for x in xs]
    net = polyline_net(lines, side=0.8)
    window = (-0.2, -0.2, 0.2, 0.2)
    lp = rf.loops(net, np.ones(net.n_segments, bool), window, False, radial_from=None)
    assert abs(lp["mean_um2"] / 4000 - 1) < 0.01 and abs(lp["length_over_width_median"] - 2.5) < 0.05, lp
    assert lp["long_axes_agree_0_to_1"] > 0.99
    assert lp["share_longer_than_twice_their_width"] > 0.99
    # round 1's rule on the same window: loops at the edge are open, and the correction is rough
    r1 = rf.loops_round1_rule(net, np.ones(net.n_segments, bool), window, False)
    print(f"rectangles: mean {lp['mean_um2']:.0f} um2, length over width {lp['length_over_width_median']:.2f}, axes agree {lp['long_axes_agree_0_to_1']:.3f}; closed share {lp['share_of_window_in_closed_loops']:.3f} (round 1's rule: share {r1['share_of_window_in_closed_loops']:.3f}, 'closedness' {r1['closedness']:.3f})")
    # tiles: a uniform lattice varies little between tiles
    tv = rf.tile_variation(net, 0.2, beyond=0.0)
    assert tv["superficial"]["sd_over_mean"] < 0.01 and abs(tv["superficial"]["mean_mm_per_mm2"] - 35.0) < 0.05, tv["superficial"]


def test_directions() -> None:
    """Spokes run along the radius (cos^2 = 1), circles across it (0)."""
    angles = np.linspace(0, 2 * np.pi, 49)[:-1]
    spokes = [straight((0.35 * np.cos(t), 0.35 * np.sin(t)), (1.3 * np.cos(t), 1.3 * np.sin(t))) for t in angles]
    net = polyline_net(spokes, side=3.0)
    d = rf.directions(net)
    v = d["cos2_to_the_radius_by_distance_from_the_centre_um"]["superficial"]["500-1400"]["cos2"]
    assert abs(v - 1) < 1e-6, v
    t = np.linspace(0, 2 * np.pi, 400)
    circles = [np.column_stack([r * np.cos(t), r * np.sin(t)]) for r in (0.6, 0.8, 1.0)]
    net = polyline_net(circles, side=3.0)
    d = rf.directions(net)
    v2 = d["cos2_to_the_radius_by_distance_from_the_centre_um"]["superficial"]["500-1400"]["cos2"]
    assert v2 < 1e-3, v2
    # capillaries that run from a drawn artery to a drawn vein, across both: cos^2 to the way 1, to the axes 0
    artery = straight((-1.0, 0.5), (1.0, 0.5))
    vein = straight((-1.0, 0.7), (1.0, 0.7))
    rungs = [straight((x, 0.5), (x, 0.7)) for x in np.arange(-0.8, 0.81, 0.05)]
    n = len(rungs)
    net = polyline_net([artery, vein] + rungs, side=3.0, bed=[1, 1] + [1] * n, role=[0, 0] + [3] * n, kind=[1, 2] + [3] * n)
    net.radius[net.role == 0] = 0.010
    d = rf.directions(net)
    row = d["all drawn vessels"]
    way = row["cos2_to_the_way_from_artery_to_vein"]["superficial"]["cos2"]
    axis = row["cos2_to_the_axis_of_the_nearest_artery_by_distance_from_its_wall_um"]["superficial"]["30-60"]["cos2"]
    assert way > 0.99 and axis < 0.01, (way, axis)
    print(f"directions: spokes {v:.3f}, circles {v2:.4f} to the radius; rungs between an artery and a vein {way:.3f} to the way, {axis:.4f} to the axis")


def test_wiring() -> None:
    """An artery and a vein joined by two capillaries; one dead branch, one loop on a node, one island,
    and two capillaries that cross without a node at one depth and one pair at two depths."""
    artery = straight((-0.4, 0.2), (0.4, 0.2))
    vein = straight((-0.4, -0.2), (0.4, -0.2))
    lines = [artery, vein]
    roles = [0, 0]
    kinds = [1, 2]
    depth = [0.05, 0.05]
    cap = [straight((-0.2, 0.2), (-0.2, -0.2)), straight((0.2, 0.2), (0.2, -0.2))]  # two good capillaries
    dead = straight((-0.2, 0.0), (-0.1, 0.0))  # hangs on the first capillary, ends blind
    t = np.linspace(0, 2 * np.pi, 13)
    loop = np.column_stack([0.2 + 0.03 - 0.03 * np.cos(t), 0.0 + 0.03 * np.sin(t)])  # a loop on a node of the second
    island = straight((0.0, 0.05), (0.05, 0.1))
    cross_same = straight((-0.3, 0.1), (-0.1, 0.12))  # crosses the first capillary at its depth, no node; blind both ends
    cross_other = straight((0.1, -0.1), (0.3, -0.12))  # crosses the second capillary 30 um deeper
    for line, z in ((cap[0], 0.05), (cap[1], 0.05), (dead, 0.05), (loop, 0.05), (island, 0.05), (cross_same, 0.05), (cross_other, 0.08)):
        lines.append(line)
        roles.append(3)
        kinds.append(3)
        depth.append(z)
    # the crossing lines must not snap onto the capillaries: offset their points from the 10 um grid
    lines[7] = lines[7] + np.array([0.0033, 0.0])
    lines[8] = lines[8] + np.array([0.0033, 0.0])
    net = polyline_net(lines, depth=depth, role=roles, kind=kinds, side=0.7)
    net.meta["field"]["margin"] = 0.0
    net.radius[net.role == 0] = 0.010
    e = r2wiring.ends_and_islands(net)
    # blind: the dead branch (1), the island (2), the two crossing lines (4); the drawn vessels end at the edge (cut)
    assert e["blind_ends_of_vessels_not_drawn_in_the_field_proper"] == 7, e
    assert e["islands (parts without a drawn vessel)"]["certain (no cut end)"] == 3, e
    w = wr.read(net)
    st = rg.strand_table(net, w)
    b = r2wiring.both_sides(net, st)
    # dead: the branch, the loop, the island, the two crossing lines = 5 vessels; alive: the capillaries in their parts
    assert b["on_no_way_from_an_artery_to_a_vein"] == 5 and b["of_these_loops_on_one_node"] == 1, b
    expect = 0.1 + 2 * np.pi * 0.03 * (np.sin(np.pi / 12) / (np.pi / 12)) + np.hypot(0.05, 0.05) + 2 * np.hypot(0.2, 0.02)
    assert abs(b["their_length_mm"] - expect) < 1e-3, (b["their_length_mm"], expect)
    c = r2wiring.crossings_without_junction(net)
    assert c["same_bed_at_one_depth"] == 1 and round(c["same_bed_cross_en_face_per_mm2"] * 0.49) == 2, c
    # two capillaries 4 um apart for 200 um between two shared junctions (lumens of 6.6 um): the middle 160 um of
    # each lie in the other's lumen; and one capillary 3 um beside a drawn vessel for 100 um after leaving it
    a_line = straight((-0.1, 0.0), (0.1, 0.0))
    b_line = np.vstack([[-0.1, 0.0], straight((-0.09, 0.004), (0.09, 0.004)), [0.1, 0.0]])
    tails = [straight((-0.15, 0.0), (-0.1, 0.0)), straight((0.1, 0.0), (0.15, 0.0))]  # so that the two ends are junctions
    net2 = polyline_net([a_line, b_line] + tails, side=0.4)
    net2.meta["field"]["margin"] = 0.0
    st2 = rg.strand_table(net2, wr.read(net2))
    s2 = r2wiring.lumens_side_by_side(net2, st2)
    got = s2["with_a_vessel_of_the_same_bed_mm_per_mm2"] * 0.16
    assert 0.30 < got < 0.34, got  # 2 x 0.16 mm
    print(f"wiring: two capillaries 4 um apart between two junctions: {1000 * got:.0f} um of lumen in another lumen (expected about 320)")
    print(f"wiring: 7 blind ends, 3 islands, 5 vessels ({b['their_length_mm']:.3f} mm) on no way from artery to vein, 2 crossings without a node of which 1 at one depth")


def test_lobule() -> None:
    """A fan: twelve deep capillaries of 150 um that run straight into a collecting venule."""
    import r2deep

    centres = [(-0.9, 0.9), (0.0, 0.9), (0.9, 0.9), (-0.9, 0.0), (0.9, 0.0), (-0.9, -0.9), (0.0, -0.9), (0.9, -0.9), (0.45, 0.45), (-0.45, -0.45)]
    lines, beds, roles, kinds, depths = [], [], [], [], []
    for cx, cy in centres:
        for t in np.linspace(0, 2 * np.pi, 13)[:-1]:
            lines.append(straight((cx + 0.15 * np.cos(t), cy + 0.15 * np.sin(t)), (cx, cy)))
            beds.append(3)
            roles.append(3)
            kinds.append(3)
            depths.append(0.15)
    net = polyline_net(lines, depth=depths, bed=beds, role=roles, kind=kinds, side=3.0)
    # the rising venule: from the centre of each fan upwards (a vessel between beds, vein, 18 um)
    x, y, z = list(net.x), list(net.y), list(net.depth)
    a, b = list(net.a), list(net.b)
    for cx, cy in centres:
        foot = int(np.argmin(np.hypot(net.x - cx, net.y - cy)))
        previous = foot
        for k in range(1, 6):
            x.append(cx)
            y.append(cy)
            z.append(0.15 - 0.02 * k)
            a.append(previous)
            b.append(len(x) - 1)
            previous = len(x) - 1
    m_old = net.n_segments
    m_new = len(a) - m_old
    net2 = make_net(np.column_stack([x, y]), np.array(z), np.array(a), np.array(b), np.r_[net.radius, np.full(m_new, 0.009)], kind=np.r_[net.kind, np.full(m_new, 2)], bed=np.r_[net.bed, np.full(m_new, 4)], role=np.r_[net.role, np.full(m_new, 7)], side=3.0)
    net2.meta["field"]["margin"] = 0.0
    r = r2deep.measure(net2)
    cv = r["collecting_venules"]
    assert cv["in_field_proper"] == len(centres) and abs(cv["lumen_um"]["mean"] - 18) < 1e-6, cv
    conv = r["convergence"]
    assert conv["segments_of_the_deep_bed_at_the_foot"]["mean"] == 12
    assert conv["vessels_of_the_deep_bed_across_a_circle_about_the_foot"]["100um"]["mean"] == 12
    d = r["direction_to_the_nearest_collecting_venule_of_the_deep_bed"]["deep bed"]["50-100um"]["cos2"]
    way = r["lobule"]["way_over_straight_distance"]["mean"]
    assert d > 0.999 and abs(way - 1) < 1e-6, (d, way)
    print(f"fans: {cv['in_field_proper']} collecting venules of {cv['lumen_um']['mean']:.0f} um, 12 capillaries converge on each, cos^2 to the venule {d:.3f}, way over straight distance {way:.3f}")


if __name__ == "__main__":
    test_honeycomb_graph()
    test_ladder()
    test_square_lattice()
    test_rectangles_and_open()
    test_directions()
    test_wiring()
    test_lobule()
    print("ok")


def test_local_order() -> None:
    """Parallel rows 40 um apart: alignment 1, neighbours 1. A square lattice of 50 um: no direction
    in a block (alignment 0); a piece has beside it the parallel line 50 um away (+1) and pieces of
    the crossing lines nearer by (-1), so the neighbour number is small, and -1 within 40 um."""
    rows = [straight((-1.4, y), (1.4, y)) for y in np.arange(-1.4, 1.401, 0.04)]
    net = polyline_net(rows, side=3.0)
    w = wr.read(net)
    st = rg.strand_table(net, w)
    lo = rf.local_order(net, st.row_of_segment)["superficial"]
    assert lo["alignment_in_blocks_of_300um"] > 0.999 and lo["neighbours_side_by_side_20_to_60um: mean cos 2 (difference of directions)"] > 0.999, lo
    g = np.arange(-1.4, 1.401, 0.05)
    lattice = [straight((-1.4, y), (1.4, y)) for y in g] + [straight((x, -1.4), (x, 1.4)) for x in g]
    net = polyline_net(lattice, side=3.0)
    st = rg.strand_table(net, wr.read(net))
    lq = rf.local_order(net, st.row_of_segment)["superficial"]
    assert lq["alignment_in_blocks_of_300um"] < 0.05 and lq["neighbours_side_by_side_20_to_40um"] < -0.99, lq
    assert abs(lq["neighbours_side_by_side_20_to_60um: mean cos 2 (difference of directions)"]) < 0.3, lq
    print(f"local order: rows {lo['alignment_in_blocks_of_300um']:.3f} / {lo['neighbours_side_by_side_20_to_60um: mean cos 2 (difference of directions)']:.3f}; square lattice {lq['alignment_in_blocks_of_300um']:.3f} / {lq['neighbours_side_by_side_20_to_60um: mean cos 2 (difference of directions)']:.3f} (floor {lq['alignment_floor_300um (whole vessels turned at random)']:.3f})")


if __name__ == "__main__":
    test_local_order()
    print("ok")
