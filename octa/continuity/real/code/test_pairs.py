"""Tests of pairs.py (registration and the comparison of two acquisitions) and of tracer.py on
synthetic pictures whose answer is known.

    python test_pairs.py [OUT.json]

The tissue is a net of polygons (Voronoi cells, three lines at a junction) drawn as lines of 20 um.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cont_measures as cm
import pairs
import tracer as tr
from test_cont_measures import UM, length_inside, line, voronoi_net

RESULTS: list[dict] = []


def check(name: str, measured: float, expected: float, tolerance: float, unit: str = "") -> None:
    ok = bool(np.isfinite(measured) and abs(measured - expected) <= tolerance)
    RESULTS.append({"test": name, "measured": float(measured), "expected": float(expected), "tolerance": float(tolerance), "unit": unit, "pass": ok})
    print(f"{'PASS' if ok else 'FAIL'}  {name}: measured {measured:.4g}, built in {expected:.4g} (tolerance {tolerance:.3g}) {unit}")


def note(name: str, value: float, unit: str = "") -> None:
    RESULTS.append({"test": name, "measured": float(value), "note": True, "unit": unit})
    print(f"NOTE  {name}: {value:.4g} {unit}")


def wide_vessels(shape) -> np.ndarray:
    """Two wide vessels (45 um) across the field, 0 to 1: they hold the brightest 4 % of the pixels, as
    the wide vessels of a real scan do, so that the white level W is theirs."""
    wide = np.maximum(line(shape, (-10, 0.31 * shape[1]), (shape[0] + 10, 0.22 * shape[1]), fwhm_um=45.0), line(shape, (0.7 * shape[0], -10), (0.62 * shape[0], shape[1] + 10), fwhm_um=45.0))
    return np.clip(1.6 * wide, 0.0, 1.0)


def bed_region(shape, wide: np.ndarray, margin: int = 12) -> np.ndarray:
    region = np.zeros(shape, dtype=bool)
    region[margin:-margin, margin:-margin] = True
    return region & (ndi.distance_transform_edt(wide < 0.05) > 3)


def acquisition(lines: np.ndarray, seed: int, floor: float = 0.12, speckle_cv: float = 0.2, wide: np.ndarray | None = None) -> np.ndarray:
    """A picture of a line drawing (0 to 1): capillaries at 0.55 W with speckle, wide vessels at W, a
    noisy floor; W = 240."""
    rng = np.random.default_rng(seed)
    sd = np.sqrt(np.log(1 + speckle_cv**2))
    wide = wide_vessels(lines.shape) if wide is None else wide
    signal = np.maximum(0.55 * lines * np.exp(sd * rng.standard_normal(lines.shape) - 0.5 * sd * sd), wide)
    ground = floor * rng.gamma(4.0, 0.25, lines.shape)
    return np.clip(240.0 * np.maximum(signal, ground), 0, 255)


def test_registration() -> None:
    shape = (240, 240)
    net, _ = voronoi_net(shape, 260, 1)
    a = acquisition(net, 1)
    true = pairs.Map([3.4, -5.2, np.radians(1.5), np.log(1.01)], shape, shape, 1.0, warp_r=np.array([0.0, 1.0, -0.6, 1.5, 0.0, -1.0]), warp_c=np.array([0.0, -0.8, 0.5, 0.0, 1.2, 0.8]))
    # B holds the tissue of A at the places the true map says: B(p_b) = tissue(p_a) with p_b = true(p_a); invert numerically
    rr, cc = np.indices(shape, dtype=float)
    rb, cb = true(rr, cc)
    # build B by scattering: interpolate A's coordinates as functions of B's
    from scipy.interpolate import griddata

    pts = np.stack([rb.ravel(), cb.ravel()], axis=1)
    inv_r = griddata(pts, rr.ravel(), (rr, cc), method="linear")
    inv_c = griddata(pts, cc.ravel(), (rr, cc), method="linear")
    hole = ~np.isfinite(inv_r)
    inv_r[hole], inv_c[hole] = rr[hole], cc[hole]
    net_b = ndi.map_coordinates(net, [inv_r, inv_c], order=3, mode="nearest")
    b = acquisition(net_b, 2, wide=ndi.map_coordinates(wide_vessels(shape), [inv_r, inv_c], order=3, mode="nearest"))
    m, info = pairs.register(a, b, UM, UM)
    gr, gc = np.meshgrid(np.arange(20, 220, 10, dtype=float), np.arange(20, 220, 10, dtype=float), indexing="ij")
    er, ec = m(gr, gc)
    tr_, tc_ = true(gr, gc)
    err = np.hypot(er - tr_, ec - tc_)
    check("registration: mean error of the map over the field (shift 6 px, 1.5 degrees, 1 % scale, a warp of up to 1.5 px)", float(err.mean()), 0.0, 0.5, "pixels")
    check("registration: largest error", float(err.max()), 0.0, 1.2, "pixels")
    note("registration: correlation of the smoothed pictures after registration", info["ncc_final"])
    # a coarser B (half the sampling)
    b_half = b[::2, ::2]
    m2, info2 = pairs.register(a, b_half, UM, 2 * UM)
    er, ec = m2(gr, gc)
    err2 = np.hypot(er - tr_ / 2.0, ec - tc_ / 2.0) * 2.0
    check("registration to a scan of half the sampling: mean error (pixels of A)", float(err2.mean()), 0.0, 0.7, "pixels")


def test_matching() -> None:
    shape = (240, 240)
    net, segs = voronoi_net(shape, 260, 1)
    ring = bed_region(shape, wide_vessels(shape))
    a = acquisition(net, 1)
    note("white level of the synthetic acquisition (240 is built in)", cm.white(a))
    # the same tissue again: only speckle and noise differ
    same = pairs.compare(a, acquisition(net, 2), UM, ring)
    check("same tissue twice (speckle CV 0.2): length clear in A (0.4 W) that B does not show even at 0.25 W", same["a_not_in_b@0.4_in_0.25"], 0.0, 0.06)
    note("same tissue twice: the same against B moved by 150 um (chance)", same["a_not_in_b_chance@0.4_in_0.25"])
    note("same tissue twice: unmatched at the same cut (0.4 in 0.4)", same["a_not_in_b@0.4_in_0.4"])
    note("same tissue twice: beading correlation (speckle is independent)", same["beading_correlation"])
    check("same tissue twice: beading does not repeat", same["beading_correlation"], 0.0, 0.1)
    # whole segments missing in B
    rng = np.random.default_rng(4)
    keep = rng.random(len(segs)) >= 0.25
    part = np.zeros(shape)
    lost = 0.0
    for (p, q), k in zip(segs, keep):
        if k:
            part = np.maximum(part, line(shape, p, q))
    total = length_inside(segs, 14, shape[0] - 15)
    lost = length_inside([s for s, k in zip(segs, keep) if not k], 14, shape[0] - 15)
    whole = pairs.compare(a, acquisition(part, 3), UM, ring)
    check("a quarter of the segments missing in B: share of the length of A not in B", whole["a_not_in_b@0.4_in_0.25"], lost / total, 0.07)
    note("whole segments missing: the same against B moved by 150 um (chance)", whole["a_not_in_b_chance@0.4_in_0.25"])
    note("whole segments missing: share of the unmatched length in pieces over 80 um", whole["unmatched_share_in_pieces_over_80um@0.4_in_0.25"])
    note("whole segments missing: share of the unmatched length in pieces under 30 um", whole["unmatched_share_in_pieces_under_30um@0.4_in_0.25"])
    note("whole segments missing: stretches of A (60 um and more) missing as wholes", whole["stretches_missing_whole@0.4_in_0.25"])
    note("whole segments missing: of the unmatched length in stretches of 60 um and more, the share in stretches missing as wholes", whole["unmatched_in_missing_stretches@0.4_in_0.25"])
    note("whole segments missing: the share in partly matched stretches", whole["unmatched_in_partly_matched_stretches@0.4_in_0.25"])
    check("whole segments missing: most of the unmatched length of long stretches lies in stretches missing as wholes", float(whole["unmatched_in_missing_stretches@0.4_in_0.25"] > 0.6), 1.0, 0.0)
    # dots along lines: breaks of 40 um of dark every 100 um or so in B
    dotted = np.zeros(shape)
    gone = 0.0
    for p, q in segs:
        length = float(np.hypot(*(q - p)))
        u = (q - p) / max(length, 1e-9)
        pos = rng.uniform(0.0, 8.0)
        start = 0.0
        while start < length:
            stop = min(length, pos)
            if stop > start:
                dotted = np.maximum(dotted, line(shape, p + u * start, p + u * stop))
            gone += max(0.0, min(length, pos + 6.0) - min(length, pos))
            start = pos + 6.0
            pos = start + rng.uniform(6.0, 14.0)
    dots = pairs.compare(a, acquisition(dotted, 5), UM, ring)
    note("breaks of 60 um of axis (40 um dark) along every line of B: share of the length of A not in B", dots["a_not_in_b@0.4_in_0.25"])
    check("dots along lines: share of the unmatched length in pieces over 80 um", dots["unmatched_share_in_pieces_over_80um@0.4_in_0.25"], 0.0, 0.15)
    check("dots along lines: stretches of A missing as wholes", dots["stretches_missing_whole@0.4_in_0.25"], 0.0, 0.1)
    note("dots along lines: share of the unmatched length in pieces under 30 um", dots["unmatched_share_in_pieces_under_30um@0.4_in_0.25"])
    note("dots along lines: of the unmatched length in stretches of 60 um and more, the share in stretches missing as wholes", dots["unmatched_in_missing_stretches@0.4_in_0.25"])
    note("dots along lines: the share in partly matched stretches", dots["unmatched_in_partly_matched_stretches@0.4_in_0.25"])
    check("dots along lines: little of the unmatched length of long stretches lies in stretches missing as wholes", dots["unmatched_in_missing_stretches@0.4_in_0.25"], 0.0, 0.25)
    # another tissue: what chance gives
    other, _ = voronoi_net(shape, 260, 9)
    chance = pairs.compare(a, acquisition(other, 6), UM, ring, full=False)
    check("another tissue as B: unmatched share equals the chance control", chance["a_not_in_b@0.4_in_0.25"], chance["a_not_in_b_chance@0.4_in_0.25"], 0.06)
    # beading that belongs to the tissue repeats
    beads = np.exp(0.3 * ndi.gaussian_filter(np.random.default_rng(8).standard_normal(shape), 1.0) / 0.28)
    fixed = pairs.compare(acquisition(net * beads / beads.mean(), 11, speckle_cv=0.1), acquisition(net * beads / beads.mean(), 12, speckle_cv=0.1), UM, ring)
    check("beading that belongs to the tissue (the same in both pictures) is found again", float(fixed["beading_correlation"] > 0.5), 1.0, 0.0)
    note("beading of the tissue: correlation", fixed["beading_correlation"])
    note("beading of the tissue: control (5 pixels along)", fixed["beading_correlation_control"])


def test_twin() -> None:
    shape = (240, 240)
    net, _ = voronoi_net(shape, 260, 1)
    a = acquisition(net, 1)
    t = pairs.twin(a, 2.0, "point")
    check("twin: a picture sampled at every second pixel and enlarged again keeps its place (correlation of the smoothed pictures)", pairs._ncc(ndi.gaussian_filter(a, 2.0), ndi.gaussian_filter(t, 2.0)), 1.0, 0.05)
    t = pairs.twin(a, 1.2, "point")
    check("twin: a pitch of 1.2 keeps its place", pairs._ncc(ndi.gaussian_filter(a, 2.0), ndi.gaussian_filter(t, 2.0)), 1.0, 0.03)


def test_tracer() -> None:
    shape = (240, 240)
    net, segs = voronoi_net(shape, 260, 1)
    a = acquisition(net, 1, floor=0.08, speckle_cv=0.15, wide=np.zeros(shape))
    a[:3, :] = 240.0  # white frame outside the region: the 99th percentile is W
    a[:, :3] = 240.0
    region = np.zeros(shape, dtype=bool)
    region[10:-10, 10:-10] = True
    lines = tr.trace(a, UM, region)
    truth = tr.hand_skeleton(net > 0.5)
    agree = tr.agreement(lines, truth & region, 1.5)
    check("tracer on a clean net with speckle of CV 0.15: share of its pixels on the true lines", agree["a_in_b"], 1.0, 0.03)
    check("tracer: share of the true lines that it draws", agree["b_in_a"], 1.0, 0.05)
    m = tr.tracing_measures(lines, UM, region, margin_px=4)
    true_mm = length_inside(segs, 14, shape[0] - 15) * UM * 1e-3
    check("tracing measures: length per area of the tracer's drawing", m["length_mm_per_mm2"], 1.05 * true_mm / m["area_mm2"], 0.08 * true_mm / m["area_mm2"], "mm/mm2")
    check("tracing measures: free ends per mm of a closed net", m["ends_per_mm"], 0.0, 0.4, "per mm")
    hand = tr.tracing_measures(tr.hand_skeleton(ndi.binary_dilation(truth, structure=tr.PEN)), UM, region, margin_px=4)
    check("tracing measures: a mask drawn with the pen and thinned again has the length of its lines", hand["length_mm_per_mm2"], 1.05 * true_mm / hand["area_mm2"], 0.08 * true_mm / hand["area_mm2"], "mm/mm2")
    check("tracing measures: and no free ends", hand["ends_per_mm"], 0.0, 0.3, "per mm")
    check("tracing measures: share of the ground of the redrawn net inside cells (all but the cells cut by the frame)", tr.tracing_measures(truth, UM)["share_of_ground_in_cells"], 0.8, 0.12)


def main() -> None:
    for test in (test_registration, test_matching, test_twin, test_tracer):
        print(f"--- {test.__name__}")
        test()
    checks = [r for r in RESULTS if not r.get("note")]
    failed = [r for r in checks if not r["pass"]]
    print(f"\n{len(checks) - len(failed)} of {len(checks)} checks pass; {len(RESULTS) - len(checks)} notes")
    if len(sys.argv) > 1:
        Path(sys.argv[1]).write_text(json.dumps(RESULTS, indent=1) + "\n")
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
