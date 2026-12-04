"""Tests of chainm.py: that it is the specification's chain where nothing is switched on, and that the
red-cell trains do what they are said to do, on scenes whose answer is known.

    python test_chainm.py [OUT.json] [quick]      quick: without the two checks on a real network
"""
import json
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chainm as cmx
import rbc
from chainm import c2, ch

HERE = Path(__file__).resolve().parent.parent
checks = []


def check(name, got, want, tol):
    ok = bool(abs(got - want) <= tol)
    checks.append({"check": name, "got": float(got), "want": float(want), "tolerance": tol, "ok": ok})
    print(("ok   " if ok else "FAIL ") + f"{name}: {got:.6g} (want {want:.6g} +- {tol:g})", flush=True)


def write_net(folder: Path, name: str, vessels: list) -> None:
    """vessels: (points [(x, y, depth_mm)], radius_mm, role). Pieces of 10 um; one flow value so that each
    vessel is fed at its first point and drained at its last."""
    xyz, rows = [], []
    for v, (points, radius, role) in enumerate(vessels):
        pts = [np.array(points[0], float)]
        for p, q in zip(points[:-1], points[1:]):
            p, q = np.array(p, float), np.array(q, float)
            k = max(1, int(np.ceil(np.linalg.norm(q - p) / 0.01)))
            pts += [p + (q - p) * (i + 1) / k for i in range(k)]
        first = len(xyz)
        xyz += pts
        rows += [(first + i, first + i + 1, radius, 3, 1, 1e-5, 1.0, role, -1, v) for i in range(len(pts) - 1)]
    nodes = pd.DataFrame(np.array(xyz), columns=["x", "y", "depth"])
    nodes["pressure"] = np.nan
    seg = pd.DataFrame(rows, columns=["a", "b", "radius", "kind", "bed", "flow", "speed", "role", "unit", "link"])
    # pressure 0 at the last node of every vessel (a drain), so that the system has its boundary
    last = seg.groupby("link")["b"].max().to_numpy()
    nodes.loc[last, "pressure"] = 0.0
    nodes.to_parquet(folder / f"{name}_nodes.parquet")
    seg.to_parquet(folder / f"{name}_segments.parquet")
    (folder / f"{name}.json").write_text(json.dumps({"field": {"centre": [0.0, 0.0], "side": 3.0, "margin": 0.4}, "roles": ["drawn vessel", "a", "b", "capillary"]}))
    g = np.linspace(-2.0, 2.0, 41)
    flat = lambda v: np.full((41, 41), v)  # noqa: E731
    np.savez(folder / f"{name}_layers.npz", x=g, y=g, z_nfl_gcl=flat(0.02), z_gcl_ipl=flat(0.06), z_ipl_inl=flat(0.10), z_inl_opl=flat(0.14), z_opl_onl=flat(0.17), z_rpe=flat(0.30))


quick = "quick" in sys.argv

# 1. the mean share of a train
rng = np.random.default_rng(3)
k = (cmx.SPACING_UM / cmx.SPACING_SD_UM) ** 2
centres = np.cumsum(rng.gamma(k, cmx.SPACING_UM / k, size=400000))
grid = np.arange(100.0, centres[-1] - 100.0, 0.5)
j = np.searchsorted(centres, grid)
near = np.minimum(grid - centres[j - 1], centres[j] - grid)
check("mean share of the length that cells occupy: formula against a simulated train", cmx.F_REF, float((near <= cmx.CELL_UM / 2).mean()), 0.004)
check("that share lies in the published range of 0.41 to 0.48", float(0.41 <= cmx.F_REF <= 0.48), 1.0, 0.0)
check("a train of half the cells per length has half the share (within 3 %)", float(cmx.mean_fill(0.5) / cmx.F_REF), 0.5, 0.015)
check("single-file weight at 6.5 um, 10 um, 14 um", float(cmx.single_file_weight(6.5) + 10 * cmx.single_file_weight(10.0) + 100 * cmx.single_file_weight(14.0)), 1.0 + 5.0, 1e-12)

# 2. a synthetic scene: four long capillaries and a wide vessel, far apart
with tempfile.TemporaryDirectory(dir=HERE / "work") as tmp:
    tmp = Path(tmp)
    vessels = [([(-1.4, y, 0.06), (1.4, y, 0.06)], 0.00325, 3) for y in (-0.9, -0.3, 0.3, 0.9)] + [([(-1.4, 0.0, 0.06), (1.4, 0.0, 0.06)], 0.02, 3)]
    write_net(tmp, "lines", vessels)
    scene = cmx.Scene("lines", "angiovue_3mm", tmp)
    arcs = rbc.arcs(scene.nodes, scene.segments)
    scene.set_vessels(arcs)
    check("synthetic scene: five vessels found", float(len(arcs["vessel_length_mm"])), 5.0, 0.0)
    check("each 2.8 mm long", float(np.abs(arcs["vessel_length_mm"] - 2.8).max()), 0.0, 1e-9)
    # the specification's own occupancy gives the same arrays
    cover, _, looks, _ = c2.occupancy_looks(scene.nodes, scene.segments, scene.dev, centre=scene.centre)
    check("synthetic scene: cover equals the specification's array (pixels that differ)", float((cover != scene.cover).sum()), 0.0, 0.0)
    check("synthetic scene: looks equal the specification's array", float((looks != scene.looks).sum()), 0.0, 0.0)
    theirs = c2.signals_looks(cover, None, looks, scene.dev)
    mine = scene.signals()
    check("synthetic scene: signals equal the specification's (largest difference)", float(max(np.abs(a - b).max() for t, m in zip(theirs, mine) for a, b in zip(t, m))), 0.0, 0.0)
    # a moving share of 1 painted in hundredths gives the same signal to rounding
    ones = scene.moving(np.ones(len(scene.e_seg), np.float32))
    again = scene.signals(lambda volume: [ones])
    check("moving share 1 in hundredths: signal against the plain one (largest difference)", float(max(np.abs(a[0] - b[0]).max() for a, b in zip(again, mine))), 0.0, 0.01)
    # trains: mean factor, share of entries in a cell, spacing of the painted cells, movement between repeats
    d_um = 2000.0 * scene.segments["radius"].to_numpy(float)
    weight = np.where(scene.v_of_seg >= 0, cmx.single_file_weight(d_um), 0.0)
    f = scene.train_factors(np.random.default_rng(5), weight, None, None, 5.0, 2)
    cap = weight[scene.e_seg] > 0
    check("train: mean factor over the capillary entries", float(f[0][cap].mean()), 1.0, 0.03)
    check("train: share of capillary entries inside a cell", float((f[0][cap] > 0).mean()), cmx.F_REF, 0.015)
    check("train: the wide vessel is not modulated", float(np.abs(f[0][~cap] - 1.0).max()), 0.0, 0.0)
    place = scene._entry_axis()
    one = cap & (scene.v_of_seg[scene.e_seg] == 0)
    order = np.argsort(place[one])
    x, inside = place[one][order], f[0][one][order] > 0
    edges = np.flatnonzero(np.diff(inside.astype(int)) == 1)
    starts = x[edges + 1]
    gaps = np.diff(starts)
    check("train: mean distance between cells along a vessel (um)", float(gaps.mean()), cmx.SPACING_UM / (1.0 - 0.02), 1.2)  # cells that touch are one run: a little longer
    check("train: its SD (um)", float(gaps.std()), cmx.SPACING_SD_UM, 1.5)
    inside2 = f[1][one][order] > 0
    lags = np.arange(-12.0, 12.01, 0.5)
    xs = np.arange(x.min() + 20, x.max() - 20, 0.5)
    a0 = np.interp(xs, x, inside.astype(float))
    score = [np.mean(a0 * np.interp(xs - lag, x, inside2.astype(float))) for lag in lags]
    # the second repeat at x - lag is the first at x - lag - shift: the two agree best at lag = -shift
    check("train: between two repeats 5 ms apart the cells have moved 1.3 mm/s x 5 ms = 6.5 um along the walk", float(-lags[int(np.argmax(score))]), 6.5, 1.0)
    # a vessel without cells gives no signal; twice the cells give more
    density = np.array([0.0, 0.5, 1.0, 2.0, 1.0])
    pics, extra = scene.acquire(1, trains=False, density_vessel=density, noise=False)
    lin = extra["linear_v"]["superficial"]
    rows = [int(round((1.5 - y) * 1000 / scene.dev.pitch_um - 0.5)) for y in (-0.9, -0.3, 0.3, 0.9)]
    level = [float(lin[r - 1 : r + 2, 40:260].max(axis=0).mean()) for r in rows]
    check("density 0: the capillary is dark", level[0], 0.0, 1e-6)
    check("density 0.5, 1, 2: brightness rises", float(level[1] < level[2] < level[3]), 1.0, 0.0)
    base, _ = scene.acquire(1, noise=False)
    pics1, extra1 = scene.acquire(1, trains=False, density_vessel=np.ones(5), noise=False)
    # the moving share is kept in hundredths: an edge pixel of a lumen can be 1 % off, which is 2 grey levels of 200
    check("density 1 everywhere is the chain as specified (largest difference in grey levels)", float(np.abs(pics1["superficial"].astype(int) - base["superficial"].astype(int)).max()), 0.0, 4.0)
    check("density 1 everywhere is the chain as specified (mean difference in grey levels)", float(np.abs(pics1["superficial"].astype(int) - base["superficial"].astype(int)).mean()), 0.0, 0.2)
    # trains: the capillaries bead more, the wide vessel does not change, the mean brightness of a capillary stays
    tr, extra_t = scene.acquire(1, trains=True, noise=False)
    _, extra_0 = scene.acquire(1, noise=False)
    lt, l0 = extra_t["linear_v"]["superficial"], extra_0["linear_v"]["superficial"]
    wide_row = int(round(1.5 * 1000 / scene.dev.pitch_um - 0.5))
    check("trains: the middle of the wide vessel is unchanged (largest difference, V)", float(np.abs(lt[wide_row - 1 : wide_row + 1, 40:260] - l0[wide_row - 1 : wide_row + 1, 40:260]).max()), 0.0, 1e-3)
    r = rows[2]
    ct, c0 = lt[r - 1 : r + 2, 40:260].max(axis=0), l0[r - 1 : r + 2, 40:260].max(axis=0)
    check("trains: mean brightness of a capillary over that without trains", float(ct.mean() / c0.mean()), 1.0, 0.12)
    check("trains: the capillary varies more along its length (CV with trains above CV without)", float(ct.std() / ct.mean() > 1.15 * c0.std() / c0.mean()), 1.0, 0.0)
    print(f"   capillary along its length: CV {c0.std() / c0.mean():.3f} as specified, {ct.std() / ct.mean():.3f} with trains; mean {c0.mean():.3f} and {ct.mean():.3f} V")
    # two acquisitions: the trains are new, the place of the vessels is not
    tr2, extra_t2 = scene.acquire(2, trains=True, noise=False)
    check("trains: two acquisitions differ", float((tr2["superficial"] != tr["superficial"]).mean() > 0.01), 1.0, 0.0)
    # a slab with less in it
    drawn = np.ones(len(scene.segments), bool)
    drawn[scene.v_of_seg == 1] = False
    scene.set_drawn(drawn)
    less, extra_l = scene.acquire(1, noise=False)
    check("a vessel that is not drawn is dark", float(extra_l["linear_v"]["superficial"][rows[1] - 1 : rows[1] + 2, 40:260].max()), 0.0, 1e-9)
    scene.set_drawn(None)

# 3. a real network: the arrays and the pictures of the specification's own run (A4)
if not quick:
    scene = cmx.Scene("units_2001_3", "angiovue_3mm", HERE / "work" / "nets")
    cover, _, looks, _ = c2.occupancy_looks(scene.nodes, scene.segments, scene.dev, centre=scene.centre)
    check("units 2001, AngioVue: cover equals the specification's array (voxels that differ)", float((cover != scene.cover).sum()), 0.0, 0.0)
    check("units 2001, AngioVue: looks equal the specification's array", float((looks != scene.looks).sum()), 0.0, 0.0)
    del cover, looks
    scene.set_vessels(rbc.arcs(scene.nodes, scene.segments))
    pics, _ = scene.acquire(1)
    a4 = cmx.OCTA / "design" / "judging_instrument" / "answer_work" / "out" / "a4"
    for slab in ("superficial", "deep", "all"):
        theirs = np.asarray(Image.open(a4 / f"angiovue_3mm__units_2001_3__sat__start__s1__{slab}.png").convert("L"))
        check(f"units 2001, AngioVue, seed 1, {slab}: pixels that differ from the picture A4 stored", float((theirs != pics[slab]).sum()), 0.0, 0.0)
    del scene
    scene = cmx.Scene("units_2001_3", "triton_3mm", HERE / "work" / "nets")
    scene.set_vessels(rbc.arcs(scene.nodes, scene.segments))
    pics, _ = scene.acquire(1)
    for slab in ("superficial", "deep"):
        theirs = np.asarray(Image.open(a4 / f"triton_3mm__units_2001_3__sat__start__s1__{slab}.png").convert("L"))
        check(f"units 2001, Triton, seed 1, {slab}: pixels that differ from the picture A4 stored", float((theirs != pics[slab]).sum()), 0.0, 0.0)

failed = [c for c in checks if not c["ok"]]
print(f"{len(checks) - len(failed)} of {len(checks)} checks pass")
args = [a for a in sys.argv[1:] if a != "quick"]
if args:
    Path(args[0]).write_text(json.dumps({"checks": checks, "passed": len(checks) - len(failed), "of": len(checks)}, indent=1) + "\n")
sys.exit(1 if failed else 0)
