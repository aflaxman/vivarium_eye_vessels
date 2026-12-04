"""Tests of netlib on networks with known answers."""

from __future__ import annotations

import numpy as np

import netlib as nl
from synthetic import honeycomb, make_net


def test_honeycomb() -> None:
    s = 0.040
    net = honeycomb(s, 0.6)
    p = nl.pieces(net)
    # a window of whole lattice periods (9 x sqrt(3) s wide, 5 x 3 s high), off the lattice lines
    wide, high = 9 * np.sqrt(3) * s, 5 * 3 * s
    inside = (np.abs(p.x - 0.0031) <= wide / 2) & (np.abs(p.y - 0.0017) <= high / 2)
    density = p.len2[inside].sum() / (wide * high)
    expect = 2 / (np.sqrt(3) * s)
    print(f"honeycomb length per area {density:.3f} expected {expect:.3f}")
    assert abs(density / expect - 1) < 0.002
    box = (-0.32, -0.32, 0.32, 0.32)
    px = 0.0005
    lines = nl.raster(net, np.ones(net.n_segments, bool), box, px, half_width=0.75 * px)
    areas, share = nl.closed_faces(lines, px)
    expect_area = 1.5 * np.sqrt(3) * s * s
    print(f"honeycomb faces {len(areas)} mean {areas.mean() * 1e6:.1f} um2 median {np.median(areas) * 1e6:.1f} expected {expect_area * 1e6:.1f}; share closed {share:.3f}")
    assert abs(np.median(areas) / expect_area - 1) < 0.01
    assert abs(areas.mean() / expect_area - 1) < 0.01
    lumen = nl.raster(net, np.ones(net.n_segments, bool), box, px)
    fraction = lumen.mean()
    # tubes of width 7 um: length x width minus the overlap of three tubes at each junction
    w = 0.007
    junctions_per_area = 2 / expect_area
    overlap = junctions_per_area * (np.sqrt(3) / 4 * w * w * 0.5 + 0.0)  # small; bound only
    print(f"honeycomb lumen fraction {fraction:.4f}; length x width {expect * w:.4f}; overlap of order {overlap:.4f}")
    assert expect * w - 3 * overlap - 0.002 < fraction < expect * w + 0.001
    strand = nl.strands(net)
    central = nl.in_box(net.x[net.a], net.y[net.a], (0, 0), 0.5) & nl.in_box(net.x[net.b], net.y[net.b], (0, 0), 0.5)
    lengths = np.bincount(strand[central], weights=net.length2[central])
    counts = np.bincount(strand[central])
    whole = counts == 4
    print(f"strands: {whole.sum()} whole, length {lengths[whole].mean() * 1000:.2f} um expected {s * 1000:.2f}")
    assert np.allclose(lengths[whole], s)


def test_capsule() -> None:
    # one horizontal tube of radius 5 um and length 100 um: area = 100*10 + pi*25
    mask = nl.capsule_mask(np.array([0.0]), np.array([0.0]), np.array([0.1]), np.array([0.0]), 0.005, -0.05, -0.05, 0.00025, 800, 400)
    area = mask.sum() * 0.00025**2 * 1e6
    expect = 100 * 10 + np.pi * 25
    print(f"capsule area {area:.1f} um2 expected {expect:.1f}")
    assert abs(area / expect - 1) < 0.01
    # a diagonal line drawn 0.75 px wide must stop a 4-connected flood
    from scipy import ndimage

    for angle in np.linspace(0.05, 3.1, 23):
        c, s_ = np.cos(angle), np.sin(angle)
        line = nl.capsule_mask(np.array([-c]), np.array([-s_]), np.array([c]), np.array([s_]), 0.75 * 0.01, -0.5, -0.5, 0.01, 100, 100)
        _, count = ndimage.label(~line)
        assert count == 2, (angle, count)
    print("a line of half width 0.75 px separates the plane at every angle tested")


def test_pieces() -> None:
    xy = np.array([[0.0, 0.0], [0.03, 0.04], [0.03, 0.04]])
    net = make_net(xy, np.array([0.0, 0.0, 0.05]), np.array([0, 1]), np.array([1, 2]), 0.003)
    p = nl.pieces(net)
    assert abs(p.len2.sum() - 0.05) < 1e-12 and abs(p.len3.sum() - 0.10) < 1e-12
    assert (p.len2[p.seg == 0] <= 0.002 + 1e-12).all()
    print("pieces keep length: projected 0.05, in space 0.10")


def test_wall_to_wall() -> None:
    import m1_beds_2mm_nasal as m1

    s = 0.040
    net = honeycomb(s, 0.6)
    box = (-0.32, -0.32, 0.32, 0.32)
    every = np.ones(net.n_segments, bool)
    for width, label in ((None, "model lumens of 7 um"), (0.0083, "8.3 um")):
        w = 0.007 if width is None else width
        inner = s - w / np.sqrt(3)
        expect = 1.5 * np.sqrt(3) * inner * inner * 1e6
        got = m1.lumen_faces(net, every, box, width)
        print(f"honeycomb loops from wall to wall ({label}): {got['loops_counted']} loops, mean {got['mean_um2']:.1f} um2, expected {expect:.1f}")
        assert abs(got["mean_um2"] / expect - 1) < 0.01 and abs(got["median_um2"] / expect - 1) < 0.01


if __name__ == "__main__":
    test_wall_to_wall()
    test_capsule()
    test_pieces()
    test_honeycomb()
    print("ok")
