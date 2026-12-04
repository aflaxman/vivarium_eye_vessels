"""Tests of the network part (mh_net.py, mh_network.py).

    ./py.sh tests/test_network.py            -> tests/results/test_network.json; exit status 1 if a check fails

1. A synthetic network whose every count is known by hand (tests/synthetic.py).
2. Sprouts 6001 as delivered, against what colleagues recorded with code of their own:
   the orientation of every drawn piece against the parents of the node table (grown here);
   the label counts against the thin-twigs `labels.counts`; the circle counts against the verification's
   `network_circles.json`; the supplying vessels, their side branches and orders against the
   verification's `tree_tables.json` (counted there on the node table of the whole eye);
   the drawn length of the slab against the experiment's `net_calibre.json`.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
import mh_net as N  # noqa: E402
import mh_network as W  # noqa: E402
import mh_paths as P  # noqa: E402
import synthetic  # noqa: E402

CHECKS: list = []


def check(name: str, got, want, tol: float = 0.0) -> None:
    if isinstance(want, (int, float)) and isinstance(got, (int, float, np.integer, np.floating)):
        ok = abs(float(got) - float(want)) <= tol
    else:
        ok = got == want
    CHECKS.append({"check": name, "got": got if not isinstance(got, (np.integer, np.floating)) else float(got), "want": want, "pass": bool(ok)})
    print(("pass  " if ok else "FAIL  ") + f"{name}: got {got}, want {want}" + (f" (+- {tol})" if tol else ""), flush=True)


def synthetic_network() -> None:
    K = synthetic.KNOWN
    net = N.load(synthetic.write(HERE / "work" / "synthetic"))
    c = W.circle_rows(net)
    for r, want in K["circles_all"].items():
        check(f"synthetic: drawn pieces across {r} mm", c[r]["all"], want)
        check(f"synthetic: of 20 um and more across {r} mm", c[r]["of 20 um and more"], want)
        check(f"synthetic: of 25 um and more across {r} mm", c[r]["of 25 um and more"], K["circles_25"][r])
    s = W.slab_lengths(net)
    for name, want in K["ring_length"].items():
        check(f"synthetic: drawn length in the ring, {name} um (mm)", s["drawn_by_lumen_mm_per_mm2"][name] * synthetic.RING_AREA, want, 1e-9)
    check("synthetic: bed of the nerve fibre layer in the ring (mm)", s["nerve_fibre_bed_mm_per_mm2"] * synthetic.RING_AREA, K["nfl_ring_length"], 1e-9)
    check("synthetic: drawn length below the slab (mm)", s["drawn_below_the_slab_mm_per_mm2"] * synthetic.RING_AREA, K["drawn_below_the_slab"], 1e-9)
    check("synthetic: other arterioles in the ring (mm)", s["other_arterioles_and_venules_mm_per_mm2"] * synthetic.RING_AREA, 0.05, 1e-9)
    lab = W.labels(net)
    check("synthetic: kept length in the field (mm)", lab["kept_length_mm_per_mm2"] * 9.0, K["kept_length_in_field"], 1e-9)
    check("synthetic: kept length at 20 um (mm)", lab["kept_length_at_20um_mm_per_mm2"] * 9.0, K["kept_length_at_20_in_field"], 1e-9)
    check("synthetic: artery-vein crossings among kept", lab["crossings_among_kept"], K["crossings_among_kept"])
    check("synthetic: crossings among all drawn", lab["crossings_among_all_drawn"], 1)
    check("synthetic: crossings with lumens that overlap (both at one depth)", lab["crossings_with_lumens_that_overlap"], 1)
    check("synthetic: bifurcations, every branch kept", lab["bifurcations_all_branches_kept"], K["bifurcations_all_branches_kept"])
    check("synthetic: bifurcations, the parent kept", lab["bifurcations_parent_kept"], K["bifurcations_parent_kept"])
    check("synthetic: arterial pathway twigs in the ring", lab["pathways_per_mm2_arterial"] * synthetic.RING_AREA, K["pathways_arterial"], 1e-9)
    check("synthetic: venous pathway twigs in the ring", lab["pathways_per_mm2_venous"], 0.0)
    check("synthetic: kept arteries across 1.2 mm", lab["kept_across_1.2mm_arteries"], 1)
    check("synthetic: kept veins across 1.2 mm", lab["kept_across_1.2mm_veins"], 1)
    b = W.branching(net)
    check("synthetic: supplying vessels", b["both"]["vessels_of_20um_and_more_into_the_field"], K["trunks"])
    for kind, name in (("arterial", "artery"), ("venous", "vein")):
        v = [x for x in b["per_vessel"] if x["kind"] == kind]
        check(f"synthetic: one supplying {name}", len(v), 1)
        v, want = v[0], K[name]
        check(f"synthetic: {name} followed (mm)", v["followed_mm"], want["followed_mm"], 1e-9)
        check(f"synthetic: {name} ends before 1.2 mm", v["ended_before_1.2mm"], True)
        check(f"synthetic: {name} forks with a drawn branch", v["forks_drawn"], want["forks_drawn"])
        check(f"synthetic: {name} drawn side branches", v["side_branches_drawn"], want["side_branches_drawn"])
        check(f"synthetic: {name} side branches added by the network", v["side_branches_added_by_the_network"], want["side_added"])
        check(f"synthetic: {name} capillaries that leave it", v["capillaries_that_leave_it"], want["capillaries"])
        check(f"synthetic: {name} forks of any kind", v["forks_any"], want["forks_any"])
        check(f"synthetic: {name} orders dropped among drawn vessels", v["orders_dropped_drawn"], want["orders_dropped_drawn"])
        check(f"synthetic: {name} order at entry among drawn vessels", v["order_at_entry_drawn"], want["order_at_entry_drawn"])
    check("synthetic: drawn side branches per mm of the artery", b["arterial"]["drawn_side_branches_per_mm"], 6 / 1.19, 1e-9)
    check("synthetic: generations per 1.2 mm of the artery, any fork", b["arterial"]["generations_per_1.2mm_any_fork"], 1.2 * 7 / 1.19, 1e-9)
    f = W.forest(net, 1)
    check("synthetic: one arterial tree, rooted at the outer end of A", [round(float(v), 3) for v in net.xyz[f.tops[0], :2]] if len(f.tops) == 1 else len(f.tops), [1.803, 0.0])
    pl = W.places(net)
    check("synthetic: places on arteries", pl["arterial"]["places"], K["places"]["arterial"])
    check("synthetic: share of them on arteries under 15 um", pl["arterial"]["share_on_drawn_vessels_under_15um"], K["places"]["arterial_share_under_15"], 1e-12)
    check("synthetic: places on veins", pl["venous"]["places"], K["places"]["venous"])
    check("synthetic: share of them on veins under 15 um", pl["venous"]["share_on_drawn_vessels_under_15um"], 0.0)
    w = W.ways(net)
    first, second = w["vessels that are not drawn only"], w["drawn pieces under 15 um are part of the way"]
    check("synthetic: way through the superficial bed, median (mm)", first["superficial bed"]["median_mm"], K["ways_capillaries_only"]["median"], 1e-9)
    check("synthetic: the longest way (mm)", first["superficial bed"]["longest_mm"], K["ways_capillaries_only"]["longest"], 1e-9)
    check("synthetic: no piece of the superficial bed without a way", first["superficial bed"]["share_of_length_with_no_such_way"], 0.0, 1e-12)
    check("synthetic: share of everything not drawn without a way (the blind arteriole and the nerve fibre capillary)", first["everything that is not drawn"]["share_of_length_with_no_such_way"], 0.45 / (synthetic.LEN_CA + synthetic.LEN_CB + 0.45), 1e-9)
    check("synthetic: way from kept artery to kept vein, the twig being part of it, median (mm)", second["superficial bed"]["median_mm"], K["ways_with_twigs"]["median"], 1e-9)
    check("synthetic: the same, longest (mm)", second["superficial bed"]["longest_mm"], K["ways_with_twigs"]["longest"], 1e-9)


def sprouts_6001() -> None:
    prefix = P.OCTA / "round2" / "sprouts" / "networks" / "eye6001_3mm_fovea"
    net = N.load(prefix)
    _, eye = N.grown(net.seed)
    T, labels = P.colleague("twigs"), P.colleague("labels")
    tn = T.load(prefix)
    drawn = T.drawn_of(tn, eye, 15.0)
    for kind, name in ((1, "arterial"), (2, "venous")):
        f = W.forest(net, kind)
        pick = np.isin(drawn.index, np.flatnonzero((net.kind == kind) & net.tree))
        idx = drawn.index[pick]
        same = (f.down[idx] == drawn.child[pick]) & (f.up[idx] == drawn.par[pick])
        check(f"sprouts 6001: {name} drawn pieces pointed as the node table points them (of {len(idx)})", int(same.sum()), int(len(idx)))
    kept_by_table = np.zeros(len(net.segments), bool)
    kept_by_table[drawn.index] = ~drawn.pathway
    check("sprouts 6001: kept pieces are those above the cut of the node table", int((kept_by_table != net.kept).sum()), 0)
    theirs, mine = labels.counts(tn, eye, 15.0), W.labels(net)
    for a, b in (("crossings", "crossings_among_kept"), ("crossings_of_all_drawn", "crossings_among_all_drawn"), ("crossings_with_lumens_that_overlap", "crossings_with_lumens_that_overlap"), ("bifurcations_all_branches_kept", "bifurcations_all_branches_kept"),
                 ("kept_across_1.2mm_arteries", "kept_across_1.2mm_arteries"), ("kept_across_1.2mm_veins", "kept_across_1.2mm_veins")):  # fmt: skip
        check(f"sprouts 6001: labels.py {a}", mine[b], theirs[a])
    for a, b in (("kept_length_mm_per_mm2", "kept_length_mm_per_mm2"), ("below_length_mm_per_mm2", "pathway_length_mm_per_mm2"), ("pathways_per_mm2_arterial", "pathways_per_mm2_arterial"), ("pathways_per_mm2_venous", "pathways_per_mm2_venous")):
        check(f"sprouts 6001: labels.py {a}", mine[b], theirs[a], 1e-9)
    for cut in (18.0, 20.0):
        t = labels.counts(tn, eye, cut)
        check(f"sprouts 6001: labels.py crossings at a cut of {cut:.0f} um", mine[f"crossings_among_kept_at_{cut:.0f}um"], t["crossings"])
        check(f"sprouts 6001: labels.py kept length at a cut of {cut:.0f} um", mine[f"kept_length_at_{cut:.0f}um_mm_per_mm2"], t["kept_length_mm_per_mm2"], 1e-9)
    # bifurcations with the parent kept, from the node table: nodes in the field with two or more rows hanging, the row of the node kept
    par = eye["parent"].to_numpy().astype(int)
    tree = drawn.tree
    kids = np.bincount(par[par >= 0], minlength=len(par))
    row_kept = (par >= 0) & ~tree.pathway
    in_field = (np.abs(tree.x) <= 1.5) & (np.abs(tree.y) <= 1.5)
    check("sprouts 6001: bifurcations with the parent kept, counted on the node table", mine["bifurcations_parent_kept"], int(((kids >= 2) & row_kept & in_field).sum()))
    recorded = json.loads((P.OCTA / "twigs" / "verify" / "work" / "network_circles.json").read_text())["sprouts"]["T0"][0]
    c = W.circle_rows(net)
    for r in ("0.45", "0.60", "0.80", "1.00", "1.20"):
        for a, b in (("all", "all"), ("ge15", "of 15 um and more"), ("ge20", "of 20 um and more"), ("ge25", "of 25 um and more")):
            check(f"sprouts 6001: network_circles.json {r} mm {a}", c[r][b], recorded[r][a])
    rows = [r for r in json.loads((P.OCTA / "twigs" / "verify" / "work" / "tree_tables.json").read_text())["E"] if str(r["seed"]) == "6001"]
    b = W.branching(net)
    for vt, kind in ((1, "arterial"), (2, "venous")):
        theirs = sorted([r for r in rows if r["vtype"] == vt], key=lambda r: r["lumen_start"])
        mine_v = sorted([v for v in b["per_vessel"] if v["kind"] == kind], key=lambda v: v["lumen_at_entry_um"])
        check(f"sprouts 6001: tree_tables.json number of supplying {kind} vessels", len(mine_v), len(theirs))
        if len(mine_v) == len(theirs):
            check(f"sprouts 6001: their lumens at entry agree (largest difference, um)", float(max(abs(m["lumen_at_entry_um"] - t["lumen_start"]) for m, t in zip(mine_v, theirs))), 0.0, 1e-6)
            # vessels with the same lumen at entry cannot be told apart: compare the sorted lists of what each holds
            check(f"sprouts 6001: {kind} drawn side branches, vessel by vessel", sorted((round(m["lumen_at_entry_um"], 3), m["side_branches_drawn"]) for m in mine_v), sorted((round(t["lumen_start"], 3), t["side_branches"]) for t in theirs))
            check(f"sprouts 6001: {kind} orders dropped, vessel by vessel", sorted((round(m["lumen_at_entry_um"], 3), m["orders_dropped_drawn"]) for m in mine_v), sorted((round(t["lumen_start"], 3), t["orders_dropped"]) for t in theirs))
            check(f"sprouts 6001: {kind} order at entry, vessel by vessel", sorted((round(m["lumen_at_entry_um"], 3), m["order_at_entry_drawn"]) for m in mine_v), sorted((round(t["lumen_start"], 3), t["order_start"]) for t in theirs))
    calibre = json.loads((P.OCTA / "continuity" / "model" / "out" / "net_calibre.json").read_text())["sprouts_6001_3"]["superficial"]["by_role (mm/mm2, median diameter um)"]
    s = W.slab_lengths(net)
    check("sprouts 6001: net_calibre.json drawn length in the slab (mm/mm2)", s["drawn_mm_per_mm2"], calibre["drawn vessel"][0], 1e-9)
    check("sprouts 6001: net_calibre.json median lumen of the drawn pieces (um)", s["drawn_median_lumen_um"], calibre["drawn vessel"][1], 1e-9)
    check("sprouts 6001: net_calibre.json capillaries (roles capillary and capillary between beds)", s["capillaries_mm_per_mm2"], calibre["capillary"][0] + calibre["capillary between beds"][0] + calibre.get("terminal ring", [0.0])[0], 1e-9)
    check("sprouts 6001: net_calibre.json bed of the nerve fibre layer (its capillaries; mine counts its 0.17 mm/mm2 of arterioles and venules too)", s["nerve_fibre_bed_mm_per_mm2"], calibre["radial peripapillary capillary"][0], 0.2)


if __name__ == "__main__":
    synthetic_network()
    sprouts_6001()
    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results" / "test_network.json").write_text(json.dumps(CHECKS, indent=1, default=str) + "\n")
    failed = [c for c in CHECKS if not c["pass"]]
    print(f"\n{len(CHECKS) - len(failed)} of {len(CHECKS)} checks pass")
    sys.exit(1 if failed else 0)
