"""Tests of what version 2 adds: the forms "vl" and "vlb", the network switches, exports, records and names.

    python -I -B test_v2.py [quick]     -> out/test_v2.json; exit code = number of failures
                                           quick: without the networks on disk (a minute)

The module under test is octa_render.py beside this file. The synthetic network and the small devices are
those of render/test_render.py (the tests of version 1, which run unchanged against version 2:
run_v1_tests.py). What version 1's forms give is held against the snapshot in test_update.py.
"""
from __future__ import annotations

import importlib.util
import json
import sys
import tempfile
import time
from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
RENDER = HERE.parent
OCTA = HERE.parents[3]
sys.path.insert(0, str(HERE))
import octa_render as R  # noqa: E402

sys.path.append(str(RENDER))
_spec = importlib.util.spec_from_file_location("test_render_v1", RENDER / "test_render.py")
T = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(T)
assert T.R is R, "the tests of version 1 must see the module under test"

RESULTS: list[tuple[str, str, str]] = []
ROLES = ["drawn vessel", "precapillary arteriole", "postcapillary venule", "capillary", "terminal ring", "collecting venule", "descending arteriole", "ascending venule", "capillary between beds", "radial peripapillary capillary", "border arcade"]


def check(name: str, ok: bool, detail: str = "") -> None:
    RESULTS.append((name, "ok" if ok else "FAILED", detail))
    print(f"{'ok    ' if ok else 'FAILED'} {name}" + (f": {detail}" if detail else ""), flush=True)


def raises(call, text: str = "") -> bool:
    try:
        call()
    except ValueError as error:
        return text in str(error)
    return False


def with_roles() -> R.Network:
    """The synthetic network of version 1's tests with what the switches read: roles, the traits of the eye,
    a thin drawn vessel (14.3 um; 13 um in an eye of average calibre) and a bed of the nerve fibre layer."""
    net = T.synthetic()
    seg = net.segments.copy()
    nodes = net.nodes.copy()
    seg["role"] = np.where(seg["kind"] == R.ARTERY, 0, 3).astype(np.int16)
    n0 = len(nodes)
    xs = np.linspace(-0.8, 0.8, 161)
    thin = pd.DataFrame({"x": xs, "y": 0.22 + 0.1 * xs, "depth": 0.05})
    bed0 = pd.DataFrame({"x": xs, "y": -0.31 + 0.05 * xs, "depth": 0.012})
    nodes = pd.concat([nodes, thin, bed0], ignore_index=True)
    rows = []
    for i in range(160):
        rows.append({"a": n0 + i, "b": n0 + i + 1, "radius": 0.00715, "kind": R.VEIN, "bed": 1, "role": 0})
        rows.append({"a": n0 + 161 + i, "b": n0 + 161 + i + 1, "radius": 0.003, "kind": R.CAPILLARY, "bed": 0, "role": 9})
    extra = pd.DataFrame(rows).astype({"a": np.int64, "b": np.int64, "kind": np.int8, "bed": np.int8, "role": np.int16})
    seg = pd.concat([seg, extra], ignore_index=True)
    meta = dict(net.meta, roles=ROLES, anat={"fovea": [0.0, 0.0], "eye": {"caliber": 1.1, "vein_to_artery": 1.0}})
    return R.Network(nodes, seg, meta, None, "synthetic with roles", coded=False)


def test_law_and_looks() -> None:
    one = lambda v: np.array([float(v)])  # noqa: E731
    sums_h, sums = [], []
    for u in (0.0, 1.3, 2.5, 3.7, 4.9):
        out = R._occupancy(one(8), one(32.5), one(60.0 + u), one(56), one(32.5), one(60.0 + u), one(3.25), 2.5, 64, [], True)
        sums.append(out[2][:, 32, 32].sum() / 100.0)
        sums_h.append(out[5]["looks_height"][:, 32, 32].sum() / 100.0)
    check("looks by height: a lumen of 6.5 um has 1.3 looks under its axis wherever it lies in the raster of cells, beside the 2.3 of version 1", max(abs(s - 1.3) for s in sums_h) < 0.025 and max(abs(s - 2.3) for s in sums) < 0.025, f"{', '.join(f'{s:.2f}' for s in sums_h)}")
    for diameter, want in ((12.0, 2.4), (20.0, 4.0), (35.0, 7.0), (3.0, 1.0)):
        out = R._occupancy(one(8), one(32.5), one(62.5), one(56), one(32.5), one(62.5), one(diameter / 2), 2.5, 64, [], True)
        got = out[5]["looks_height"][:, 32, 32].sum() / 100.0
        check(f"looks by height: a lumen of {diameter:g} um has {want:g} looks (one per 5 um of height and at least one)", abs(got - want) < 0.06, f"{got:.2f}")
    for cv, pairs, plateau, capillary in ((0.60, 1, 1.960, 1.125), (0.35, 3, 1.536, 1.076)):
        law = R.look_law(cv, pairs)
        t = law.table
        check(f"law of a look ({pairs} pair(s), CV {cv}): mean 1, the CV asked for, the gains of the reference (largest of 8 looks {plateau}, of 1.3 looks {capillary})",
              abs(t.mean() - 1.0) < 1e-9 and abs(t.std() - cv) < 0.003 and abs(R.plateau_gain(cv, 8.0, pairs) - plateau) < 0.002 and abs(float(R.looks_gain(cv, 1.3, pairs)) - capillary) < 0.002,
              f"CV {t.std():.4f}; gains {R.plateau_gain(cv, 8.0, pairs):.4f}, {float(R.looks_gain(cv, 1.3, pairs)):.4f}; under half the mean {float((t < 0.5).mean()):.3f} (a log-normal look of this CV: {float(R.ndtr((np.log(0.5) + 0.5 * np.log(1 + cv * cv)) / np.sqrt(np.log(1 + cv * cv)))):.3f})")  # fmt: skip
    check("law of a look: a log-normal look is still the law of version 1 (pairs 0)", abs(R.plateau_gain(0.45, 8.0) - R.plateau_gain(0.45, 8.0, 0)) == 0.0 and abs(R.plateau_gain(0.45, 8.0) - 1.741) < 0.001, f"{R.plateau_gain(0.45, 8.0):.4f}")
    table = R.looks_gain(0.60, np.array([0.5, 1.0, 1.3, 2.0, 8.0]), 1)
    check("law of a look: the table over looks agrees with the direct gain", abs(table[2] - float(R.looks_gain(0.60, 1.3, 1))) < 0.004 and abs(table[4] - R.plateau_gain(0.60, 8.0, 1)) < 0.004 and abs(table[1] - 1.0) < 0.002, f"{np.round(table, 4).tolist()}")


def test_forms() -> None:
    net = T.synthetic()
    for name in ("angiovue_3mm", "triton_3mm", "plex_3mm"):
        dev = T.small(name)
        scene = R.build_scene(net, dev, trains=True)
        check(f"forms on {name}: a judging scene with trains serves all, loss, vl and vlb", R.forms_of(scene) == ["all", "loss", "vl", "vlb"])
        # the new forms with the overlap constant of version 1: what the looks and the law alone do
        same_b = replace(dev, vl={k: value for k, value in dev.vl.items() if k != "overlap_b"})
        scene_same = R.build_scene(net, same_b) if "overlap_b" in dev.vl else scene
        a, v, b = R.render(scene, 5, "all"), R.render(scene, 5, "vl"), R.render(scene, 5, "vlb")
        again = R.render(scene, 5, "vl")
        check(f"forms on {name}: vl is another picture than all, vlb another than vl, and a seed gives its picture again", not np.array_equal(a.images["superficial"], v.images["superficial"]) and not np.array_equal(v.images["superficial"], b.images["superficial"]) and all(np.array_equal(v.images[s], again.images[s]) for s in R.SLABS))
        check(f"forms on {name}: the record of vl names instrument, export and switches", v.record["instrument"]["speckle_pairs"] == dev.vl["speckle_pairs"] and v.record["instrument"]["export"] == dev.vl["export"] and v.record["switches"]["drawn"] is None and "instrument" not in a.record and a.record["switches"]["nerve_fibre_bed"] is True, json.dumps(v.record["instrument"])[:160])
        lab = R.labels(scene, v)
        wide = lab["lumen_superficial_large_bed1"] > 0.99
        axis = lab["centreline_superficial_large_bed1"]
        plateau = [float(R.render(scene, s, "vl", floor=False, tails=False).linear["superficial"][axis].mean()) for s in range(1, 7)]
        across = [float(R.render(scene, s, "vl", floor=False, tails=False).linear["superficial"][wide].mean()) for s in range(1, 7)]
        if not dev.local_background[0]:
            check(f"forms on {name}: a vessel of 40 um reads one V on its axis in vl (8 looks there; the unit of noise and display), and less beside it, where its height is under 40 um", abs(np.mean(plateau) - 1.0) < 0.05 and np.mean(across) < np.mean(plateau), f"axis {np.mean(plateau):.3f}, whole lumen {np.mean(across):.3f}")
        cap = lab["centreline_superficial_capillary_bed1"] & ~(lab["lumen_superficial_large_bed1"] > 0)
        clean = R.render(scene, 5, "vl", floor=False, tails=False, speckle=False).linear["superficial"]
        vd = R.form_device(dev, "vl")
        expected_ratio = (float(R.looks_gain(vd.speckle_cv, 1.3, vd.speckle_pairs)) / R.plateau_gain(vd.speckle_cv, 8.0, vd.speckle_pairs)) / (float(R.looks_gain(dev.speckle_cv, 2.3)) / R.plateau_gain(dev.speckle_cv, 8.0))
        if not dev.local_background[0]:
            got = np.mean([R.render(scene_same, s, "vl", floor=False, tails=False).linear["superficial"][cap].mean() / R.render(scene_same, s, "all", floor=False, tails=False).linear["superficial"][cap].mean() for s in range(1, 7)])
            check(f"forms on {name}: at the overlap constant of version 1 a capillary of 6.5 um in vl over all is what 1.3 looks of the new law against 2.3 log-normal looks give, in V", abs(got / expected_ratio - 1.0) < 0.06, f"{got:.3f} against {expected_ratio:.3f}")
        flat = R.render(scene, 5, "all", floor=False, tails=False, speckle=False)
        clean_same = R.render(scene_same, 5, "vl", floor=False, tails=False, speckle=False).linear["superficial"]
        if not dev.local_background[0]:
            check(f"forms on {name}: at the overlap constant of version 1, without speckle, vl is the noise-free picture of all in signal units (looks and law act through the speckle only)", np.allclose(clean_same * v.record["plateau_gain"], flat.linear["superficial"] * flat.record["plateau_gain"], atol=2e-5))
        if "overlap_b" in dev.vl:
            b_new, b_old = float(dev.vl["overlap_b"]), float(dev.overlap_b)
            all_same = all(np.array_equal(R.render(scene, 5, "all").images[s], R.render(scene_same, 5, "all").images[s]) and np.array_equal(R.render(scene, 5, "loss").images[s], R.render(scene_same, 5, "loss").images[s]) for s in R.SLABS)
            brighter = float(clean[cap].mean() / clean_same[cap].mean())
            axis_ratio = float(clean[axis].mean() / clean_same[axis].mean())
            check(f"overlap constant on {name}: the forms vl and vlb have their own ({b_new:g}; version 1: {b_old:g}); all and loss do not see it, a capillary of vl is {'brighter' if b_new < b_old else 'dimmer'} under it and the axis of a wide vessel is not moved; the record names it",
                  all_same and scene.signals_vl is not None and scene_same.signals_vl is None and (brighter > 1.0) == (b_new < b_old) and abs(brighter - 1.0) > 1e-3 and (dev.local_background[0] or abs(axis_ratio - 1.0) < 2e-3) and v.record["instrument"]["overlap_b"] == b_new,
                  f"capillary {brighter:.3f} times, axis of the wide vessel {axis_ratio:.4f} times the value at the constant of version 1")  # fmt: skip
        check(f"plateau gain on {name}: asked for the device of the new forms it is the gain of the look's law at 8 looks; the two-argument call stays the log-normal gain of version 1",
              abs(R.plateau_gain(vd) - R.plateau_gain(vd.speckle_cv, vd.looks_max, vd.speckle_pairs)) == 0.0 and abs(R.plateau_gain(vd) - v.record["plateau_gain"]) == 0.0 and abs(R.plateau_gain(dev) - R.plateau_gain(dev.speckle_cv, dev.looks_max)) == 0.0 and R.plateau_gain(vd.speckle_cv, vd.looks_max) != R.plateau_gain(vd),
              f"{R.plateau_gain(vd):.4f}; log-normal at the same CV {R.plateau_gain(vd.speckle_cv, vd.looks_max):.4f}; version 1's device {R.plateau_gain(dev):.4f}")  # fmt: skip
        worst = max(max(abs(f["dx"]), abs(f["dy"])) for f in (R.registration(lab[label].astype(float), v.images[slab]) for label, slab in (("lumen_superficial", "superficial"), ("centreline_superficial", "superficial"), ("visible_superficial", "superficial"), ("lumen_deep", "deep"), ("visible_deep", "deep"))))
        check(f"forms on {name}: the labels of vl sit within 0.2 pixel of its pictures", worst < 0.2, f"largest offset {worst:.3f} px")
        # trains
        tr = scene.trains
        keep = tr["place_weight"].copy()
        tr["place_weight"][:] = 0
        scene.cache.pop(("train_signals", 5), None)
        diff = max(float(np.abs(x - y).max()) for x, y in zip(R._train_signals(scene, 5, vd), (scene.signals_vl or scene.signals)["all"]))
        tr["place_weight"][:] = keep
        scene.cache.pop(("train_signals", 5), None)
        check(f"trains on {name}: with no lumen in single file the signals of an acquisition are the scene's own", diff < 1e-5, f"largest difference {diff:.1e}")
        b0 = R.render(scene, 5, "vlb", floor=False, tails=False, speckle=False).linear["superficial"]
        mean_limit = 1e-2 if dev.local_background[0] else 2e-3  # a display that takes a local background off moves the wide vessel with the capillaries round it
        check(f"trains on {name}: the wide vessel stays (under 0.03 V where the mesh of this test runs through its lumen; on average under {mean_limit:g} V), the capillaries bead without speckle, a second seed has other trains",
              float(np.abs(b0 - clean)[wide].max()) < 3e-2 and float(np.abs(b0 - clean)[wide].mean()) < mean_limit and float(b0[cap].std() / b0[cap].mean()) > 1.15 * float(clean[cap].std() / clean[cap].mean()) and not np.array_equal(b0, R.render(scene, 6, "vlb", floor=False, tails=False, speckle=False).linear["superficial"]),
              f"wide vessel differs by at most {float(np.abs(b0 - clean)[wide].max()):.1e} V, on average {float(np.abs(b0 - clean)[wide].mean()):.1e} V; CV along capillaries {float(clean[cap].std() / clean[cap].mean()):.3f} -> {float(b0[cap].std() / b0[cap].mean()):.3f}; mean {float(b0[cap].mean() / clean[cap].mean()):.3f} of the value without trains")  # fmt: skip
        check(f"trains on {name}: vlb needs a scene built with trains, and vl needs the mode judging", raises(lambda: R.render(R.build_scene(net, dev, label_layers=False), 1, "vlb"), "trains=True") and raises(lambda: R.render(R.build_scene(net, dev, mode="experiment", label_layers=False), 1, "vl"), "judging"))
        # exports and other numbers
        if name == "angiovue_3mm":
            g = R.render(scene, 5, "vl", export="giarratano")
            check("exports: the second AngioVue export has its own white; a form of version 1 and an unknown export are refused", g.record["instrument"]["export"] == "giarratano" and abs(g.record["white_v"] - R.form_device(dev, "vl", "giarratano").white) < 1e-12 and raises(lambda: R.render(scene, 5, "all", export="giarratano"), "Exports") and raises(lambda: R.render(scene, 5, "vl", export="nowhere"), "no export"), f"white {v.record['white_v']:.4f} and {g.record['white_v']:.4f} V")
        other = replace(R.form_device(dev, "vl"), removal_residue=0.2)
        check(f"forms on {name}: render(dev=) takes other floor numbers for vl and refuses another core", not np.array_equal(R.render(scene, 5, "vl", dev=other).images["deep"], v.images["deep"]) and raises(lambda: R.render(scene, 5, "vl", dev=dev), "core"))
        del scene, scene_same


def test_switches() -> None:
    net = with_roles()
    rows = len(net.segments)
    drawn = R.drawn_pieces(net)
    lumen = R.average_lumen_um(net)
    check("switches: drawn pieces are read from the roles; the lumen of an eye of average calibre is the lumen over its calibre trait", int(drawn.sum()) == int((net.segments["role"] == 0).sum()) and abs(float(lumen[drawn].min()) - 14.3 / 1.1) < 1e-9 and abs(float(lumen[drawn].max()) - 40.0 / 1.1) < 1e-9, f"{drawn.sum()} drawn pieces, {lumen[drawn].min():.2f} to {lumen[drawn].max():.2f} um")
    cut = R.apply_switches(net, drawn_cut_um=15)
    both = R.apply_switches(net, drawn_cut_um=15, nerve_fibre_bed=False)
    twelve = R.apply_switches(net, drawn_cut_um=12)
    check("switches: a cut of 15 um takes the thin drawn vessel (13 um in an eye of average calibre, 14.3 um in this one), a cut of 12 um takes nothing", len(cut.segments) == rows - 160 and len(twelve.segments) == rows and cut.switches["left_out"]["drawn_pieces"] == 160 and cut.switches["drawn"] == "drawnlt15", json.dumps(cut.switches)[:200])
    check("switches: without the bed of the nerve fibre layer every piece of bed 0 that is no drawn vessel is left out", len(both.segments) == rows - 320 and not (both.segments["bed"] == 0).any() and both.switches["drawn"] == "no_nfl+drawnlt15" and both.switches["left_out"]["nerve_fibre_bed_pieces"] == 160)
    check("switches: the network as delivered is not changed, the copy knows its rows", len(net.segments) == rows and not net.switches and np.array_equal(net.segments.iloc[both.kept].reset_index(drop=True)[["a", "b", "radius"]].to_numpy(), both.segments[["a", "b", "radius"]].to_numpy()))
    check("switches: refused are another cut, T3 and T1, a second application, a network without roles",
          raises(lambda: R.apply_switches(net, drawn_cut_um=18), "12, 15 or 20") and raises(lambda: R.apply_switches(net, course_rule="T6+T3@20"), "T6@20") and raises(lambda: R.apply_switches(net, course_rule="T1"), "T6@20")
          and raises(lambda: R.apply_switches(both, drawn_cut_um=20), "once") and raises(lambda: R.apply_switches(T.synthetic(), drawn_cut_um=15), "role") and raises(lambda: R.apply_switches(net, nerve_fibre_bed=0), "True or False"))  # fmt: skip
    dev = T.small("angiovue_3mm")
    one = R.build_scene(net, dev, drawn_cut_um=15, nerve_fibre_bed=False, label_layers=False)
    two = R.build_scene(both, dev, label_layers=False)
    plain = R.build_scene(net, dev, label_layers=False)
    default = R.build_scene(R.apply_switches(net), dev, label_layers=False)
    a, b = R.render(one, 2, "vl"), R.render(two, 2, "vl")
    check("switches: build_scene with switches is build_scene of the switched copy; the record of the picture has them", all(np.array_equal(a.images[s], b.images[s]) for s in R.SLABS) and a.record["switches"]["drawn"] == "no_nfl+drawnlt15" and a.record["switches"]["drawn_cut_um"] == 15.0 and a.record["switches"]["nerve_fibre_bed"] is False)
    p, d = R.render(plain, 2, "all"), R.render(default, 2, "all")
    check("switches: with every switch at its default the pictures are those of the network as delivered", all(np.array_equal(p.images[s], d.images[s]) for s in R.SLABS) and p.record["switches"] == {"drawn_cut_um": None, "nerve_fibre_bed": True, "course_rule": None, "drawn": None, "left_out": {}})
    check("switches: what is left out is missing from the picture", float(R.render(plain, 2, "vl", floor=False).linear["superficial"].sum()) > float(R.render(one, 2, "vl", floor=False).linear["superficial"].sum()) * 1.02)
    weights = np.ones(rows)
    weights[net.segments["bed"].to_numpy() == 3] = 0.0
    w = R.build_scene(net, dev, weights={"nodeep": weights}, drawn_cut_um=15, label_layers=False)
    shot = R.render(w, 2, "vl:nodeep", floor=False, tails=False)
    check("switches: weights given for the rows of the delivered network follow the copy; vl:NAME is the new instrument on a weighted form", float(shot.linear["deep"].max()) < 0.02 and float(R.render(w, 2, "vl", floor=False, tails=False).linear["deep"].max()) > 0.3 and raises(lambda: R.render(w, 2, "vlb:nodeep"), "trains"))
    with tempfile.TemporaryDirectory(dir=HERE / "work") as folder:
        written = R.save(a, folder, "t", None)
        g = R.save(R.render(one, 2, "vl", export="giarratano"), folder, "t", None)
        old = R.save(p, folder, "t", None)
        record = json.loads([x for x in written if x.suffix == ".json"][0].read_text())
        check("files: a network with switches has them after its name, another export after the form, and version 1's names stay", written[0].name == "t~no_nfl+drawnlt15__angiovue_3mm__vl__s2__superficial.png" and g[0].name == "t~no_nfl+drawnlt15__angiovue_3mm__vl-giarratano__s2__superficial.png" and old[0].name == "t__angiovue_3mm__all__s2__superficial.png" and record["switches"]["drawn"] == "no_nfl+drawnlt15", written[0].name)


def test_networks() -> None:
    """The designs' networks through the new forms: labels on pictures, cost, the course rule."""
    cases = [("fitted", OCTA / "round2/fitted/networks/6001_fovea3mm", "angiovue_3mm"), ("lobules", OCTA / "round2/lobules/networks/6001_fovea3mm", "triton_3mm"), ("sprouts", OCTA / "round2/sprouts/networks/eye6001_3mm_fovea", "plex_3mm")]
    for design, prefix, name in cases:
        if not Path(f"{prefix}_segments.parquet").exists():
            RESULTS.append((f"networks: {design}", "skipped", "the network is not on disk"))
            continue
        net = R.load_network(prefix)
        start = time.time()
        scene = R.build_scene(net, name, trains=True, drawn_cut_um=15, nerve_fibre_bed=False)
        t_scene = time.time() - start
        times = {}
        for form in ("vl", "vlb"):
            start = time.time()
            shot = R.render(scene, 1, form)
            times[form] = time.time() - start
            lab = R.labels(scene, shot)
            worst = max(max(abs(f["dx"]), abs(f["dy"])) for f in (R.registration(lab[label].astype(float), shot.images[slab]) for label, slab in (("lumen_superficial", "superficial"), ("centreline_superficial", "superficial"), ("visible_superficial", "superficial"), ("traced_superficial", "superficial"), ("lumen_deep", "deep"), ("centreline_deep", "deep"), ("visible_deep", "deep"))))
            check(f"networks: {design} on {name}, {form}, drawn vessels under 15 um and the nerve fibre bed left out: seven labels within 0.2 pixel of the picture", worst < 0.2, f"largest offset {worst:.3f} px; scene {t_scene:.0f} s, acquisition {times[form]:.1f} s")
        left = scene.switches["left_out"]
        check(f"networks: {design}: the switches leave out drawn pieces and the nerve fibre bed, and say how much", left["drawn_pieces"] > 0 and left["nerve_fibre_bed_pieces"] > 0 and left["drawn_mm"] < left["drawn_mm_of"], json.dumps(left))
        del scene
    prefix = OCTA / "round2/lobules/networks/6001_fovea3mm"
    if Path(f"{prefix}_segments.parquet").exists() and R.TWIGS_RUN.exists():
        net = R.load_network(prefix)
        start = time.time()
        moved = R.apply_switches(net, course_rule="T6@20")
        dx = np.hypot(moved.nodes["x"].to_numpy() - net.nodes["x"].to_numpy(), moved.nodes["y"].to_numpy() - net.nodes["y"].to_numpy())
        drawn_nodes = np.unique(np.concatenate([net.segments["a"].to_numpy()[R.drawn_pieces(net)], net.segments["b"].to_numpy()[R.drawn_pieces(net)]]))
        check("course rule T6@20 on lobules 6001: the rows of both tables stay, nodes of drawn pieces move by micrometres, the copy can still take the other switches' roles",
              len(moved.segments) == len(net.segments) and len(moved.nodes) == len(net.nodes) and moved.switches["course_rule"] == "T6@20" and 0 < float(dx.max()) < 0.06 and int((dx > 0).sum()) > 100 and int(R.drawn_pieces(moved).sum()) == int(R.drawn_pieces(net).sum()),
              f"{int((dx > 0).sum())} nodes moved, at most {1000 * dx.max():.1f} um, rms {1000 * np.sqrt((dx[dx > 0] ** 2).mean()):.1f} um; {time.time() - start:.0f} s")  # fmt: skip
        both = R.apply_switches(net, drawn_cut_um=20, course_rule="T6@20")
        check("course rule with a cut: the rule is applied first, then the cut", both.switches["drawn"] == "drawnlt20+T6@20" and len(both.segments) < len(net.segments))


def main() -> int:
    quick = len(sys.argv) > 1 and sys.argv[1] == "quick"
    (HERE / "work").mkdir(exist_ok=True)
    start = time.time()
    test_law_and_looks()
    test_forms()
    test_switches()
    if not quick:
        test_networks()
    failed = [r for r in RESULTS if r[1] == "FAILED"]
    print(f"\n{len(RESULTS)} tests: {sum(r[1] == 'ok' for r in RESULTS)} ok, {len(failed)} failed, {sum(r[1] == 'skipped' for r in RESULTS)} skipped, {time.time() - start:.0f} s")
    (HERE / "out" / "test_v2.json").write_text(json.dumps([{"test": a, "result": b, "detail": c} for a, b, c in RESULTS], indent=1) + "\n")
    return len(failed)


if __name__ == "__main__":
    sys.exit(main())
