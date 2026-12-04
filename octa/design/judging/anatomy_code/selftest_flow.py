"""Tests of flowgraph and wiring on small networks with known answers."""

from __future__ import annotations

import numpy as np

import flowgraph as fg
import netlib as nl
import wiring as wr
from synthetic import make_net


def diamond() -> nl.Net:
    """artery 0-1 (drawn); at node 1 two ways to node 4: through node 2 (bed 2) carrying 3 units,
    through node 3 (bed 1) carrying 1 unit; then a deep capillary 4-5 (bed 3), a connecting
    venule 5-6 (bed 4) and the drawn vein 6-7. Depths: the beds lie 40 um apart."""
    xy = np.array([[0, 0], [0.1, 0], [0.15, 0.05], [0.15, -0.05], [0.2, 0], [0.3, 0], [0.3, 0.0001], [0.4, 0]], float)
    depth = np.array([0.03, 0.03, 0.10, 0.06, 0.14, 0.14, 0.03, 0.03])
    a = np.array([0, 1, 2, 1, 3, 4, 5, 6])
    b = np.array([1, 2, 4, 3, 4, 5, 6, 7])
    bed = np.array([1, 4, 2, 1, 4, 3, 4, 1])
    kind = np.array([1, 1, 3, 3, 3, 3, 2, 2])
    role = np.array([0, 3, 3, 3, 3, 3, 3, 0])
    flow = np.array([4.0, 3.0, 3.0, 1.0, 1.0, 4.0, 4.0, 4.0]) * 1e-6
    return make_net(xy, depth, a, b, 0.004, kind=kind, bed=bed, role=role, flow=flow)


def test_passed() -> None:
    net = diamond()
    d = fg.direct(net)
    assert len(d.in_cycle) == 0
    through_icp = (net.bed == 2) & ~net.tree
    share = fg.passed(net, d, through_icp)
    print("share of the blood at node 4 that has been through the intermediate bed:", share[4], "(expected 0.75)")
    assert abs(share[4] - 0.75) < 1e-12 and share[1] == 0 and abs(share[7] - 0.75) < 1e-12
    add = np.where(net.diameter_um[d.seg] <= 8.5, net.length3[d.seg], 0.0)
    keep = (net.diameter_um[d.seg] <= 8.5).astype(float)
    way = fg.propagate(net, d, add, keep)
    l12, l24, l13, l34 = net.length3[[1, 2, 3, 4]]
    expect = 0.75 * (l12 + l24) + 0.25 * (l13 + l34) + net.length3[0]
    print("mean way of the blood to node 4:", way[4], "expected", expect)
    assert abs(way[4] - expect) < 1e-12


def test_injection() -> None:
    # two streams of 1 and 3 units join at node 2: one from node 0 through a marked vessel, one that enters at node 1
    xy = np.array([[0, 0], [0.1, 0.1], [0.1, 0], [0.2, 0]], float)
    net = make_net(xy, np.zeros(4), np.array([0, 1, 2]), np.array([2, 2, 3]), 0.004, flow=np.array([1.0, 3.0, 4.0]) * 1e-6)
    d = fg.direct(net)
    entry = fg.net_entry(net, d)
    assert np.allclose(entry, [1e-6, 3e-6, 0, 0])
    marked = np.array([True, False, False])
    share = fg.passed(net, d, marked, inject_q=entry)
    from_one = fg.propagate(net, d, np.zeros(3), np.ones(3), inject_q=entry, inject_value=np.array([0.0, 1.0, 0.0, 0.0]))
    print("share through the marked vessel at node 3:", share[3], "(expected 0.25); share that entered at node 1:", from_one[3], "(expected 0.75)")
    assert abs(share[3] - 0.25) < 1e-12 and abs(from_one[3] - 0.75) < 1e-12


def test_cycle() -> None:
    xy = np.array([[0, 0], [0.1, 0], [0.1, 0.1], [0, 0.1]], float)
    net = make_net(xy, np.zeros(4), np.array([0, 1, 2, 3]), np.array([1, 2, 3, 0]), 0.004, flow=np.ones(4) * 1e-6)
    d = fg.direct(net)
    print("a closed circuit of flow: nodes that cannot be ordered:", len(d.in_cycle), "(expected 4)")
    assert len(d.in_cycle) == 4


def test_wiring() -> None:
    net = diamond()
    w = wr.read(net)
    print("connecting vessels:", w.connector.tolist(), "bed:", w.bed_eff.tolist())
    assert w.connector.tolist() == [False, True, False, False, True, False, True, False]
    assert w.node_tree_kind.tolist() == [1, 1, 0, 0, 0, 0, 2, 2]
    # segments 3 (1-3, bed 1) and 4 (3-4, labelled 4) are one vessel through node 3 (degree 2); node 1 to node 4 differ
    # by 110 um in depth, so the whole vessel 1-3-4 is a connecting vessel? no: 3 is labelled bed 1 and 4 bed 4 and they
    # share the degree-two node 3, so they are one vessel; it holds a segment labelled 4 and is a connecting vessel.
    print("vessels:", w.strand.tolist(), "ends:", w.strand_ends.tolist(), "connect:", w.strand_connects.tolist())
    assert w.strand_connects.tolist() == [True, True, True, False, False]


if __name__ == "__main__":
    test_passed()
    test_injection()
    test_cycle()
    try:
        test_wiring()
    except AssertionError:
        import traceback

        traceback.print_exc()
    print("done")
