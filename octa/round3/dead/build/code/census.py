"""Stage "dead", task 1: what step 11 of the pattern leaves standing on no way, in one field, with the prototype as it is.

    python census.py SEED CX CY SIDE OUT.json [--halo H] [--keep PREFIX]

One build with the unchanged prototype (proto0 on the path). The removal (wire.prune_dead) is watched, not changed:
the graph that it is given is copied before it runs. Counted, each with round 1's bed of the nerve fibre layer in
the graph (the prototype as it is: the bed "stays") and without it (the graph that the removal will see in the
package, where the bed is laid afterwards):

- the prototype's own record (growth.wiring of the description);
- every top branch (a block that hangs on the live block, with all that hangs on it; an island; deadlib.py) at
  least 0.1 mm across: width, vessels, length, by bed, what it hangs on, what the rule leaves standing of it in the
  built box, in what is saved and in the field proper;
- the second judge's rows on the saved files (r2wiring.both_sides and ends_and_islands, unchanged);
- candidate (a): what a larger reach leaves and takes, and how many pieces of what is saved the same rule decides
  otherwise when the graph is cut 0.3 and 0.5 mm inside the built box.

The network without the bed is made in the same process from the same growth: the links of bed 0 are left out of
the copied graph, the prototype's removal and its ties of bare tips are run on it, then its courses and tables.
"""

from __future__ import annotations

import argparse
import json
import os
import resource
import sys
import tempfile
import time
from pathlib import Path

import numpy as np

import assemble as A
import interchange as ix
import wire
from beds import ARTERY, TREE, VEIN

import deadlib as DL

REACHES = (0.35, 0.5, 0.75, 1.0, 1.5, 2.0, float("inf"))
SHRINKS = (0.3, 0.5)

parser = argparse.ArgumentParser()
parser.add_argument("seed", type=int)
parser.add_argument("cx", type=float)
parser.add_argument("cy", type=float)
parser.add_argument("side", type=float)
parser.add_argument("out")
parser.add_argument("--halo", type=float, default=None)
parser.add_argument("--keep", default=None, help="prefix under which the two networks are kept (default: they are deleted)")
parser.add_argument("--no-judge", action="store_true")
parser.add_argument("--disc", action="store_true", help="the field is centred on the nerve head of the eye (CX and CY are not read)")
args = parser.parse_args()
if args.disc:
    from plan import eye_plan

    disc = eye_plan(args.seed)["traits"]["disc"]
    args.cx, args.cy = round(float(disc[0]), 3), round(float(disc[1]), 3)

captured: dict = {}
orig_prune, orig_tie = wire.prune_dead, wire.tie_bare_tips


def prune_spy(net, tree_nodes, t_type, artery, vein, tree_role, box=None, save_box=None, check_shrink=(), reach=np.inf):
    captured["pre"] = {k: v.copy() for k, v in net.links.items()}
    captured["prune"] = dict(tree_nodes=tree_nodes, t_type=t_type, artery=artery, vein=vein, tree_role=tree_role, box=box, save_box=save_box,
                             check_shrink=check_shrink, reach=reach)
    return orig_prune(net, tree_nodes, t_type, artery, vein, tree_role, box=box, save_box=save_box, check_shrink=check_shrink, reach=reach)


def tie_spy(net, tips, t_type, bed_nodes, trees, p, lumen, bed_label, roles):
    captured["tie"] = (tips, t_type, bed_nodes, trees, p, lumen, bed_label, roles)
    return orig_tie(net, tips, t_type, bed_nodes, trees, p, lumen, bed_label, roles)


wire.prune_dead, wire.tie_bare_tips = prune_spy, tie_spy

centre = (args.cx, args.cy)
tmp = Path(tempfile.mkdtemp(prefix="census_", dir=os.environ.get("B", ".") + "/work"))
keep = args.keep
prefix_stock = (keep + "_stock") if keep else str(tmp / "stock")
prefix_nobed = (keep + "_nobed0") if keep else str(tmp / "nobed0")
t0 = time.time()
res = A.make(args.seed, centre, args.side, 0.4, prefix=prefix_stock, halo=args.halo)
t_stock = time.time() - t0
out = res["out"]
net = out["net"]
pre, pa = captured["pre"], captured["prune"]
x, y = net.x, net.y
n = net.count
tree_nodes, t_type = pa["tree_nodes"], pa["t_type"]
box, save_box = pa["box"], pa["save_box"]
half = args.side / 2
field_box = (args.cx - half, args.cy - half, args.cx + half, args.cy + half)
a, b, bed, role = pre["a"], pre["b"], pre["bed"], pre["role"]
not_drawn = role != TREE
seg_all = np.hypot(x[a] - x[b], y[a] - y[b])
mx, my = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b])
saved = (mx >= save_box[0]) & (mx <= save_box[2]) & (my >= save_box[1]) & (my <= save_box[3])
in_field = (mx >= field_box[0]) & (mx <= field_box[2]) & (my >= field_box[1]) & (my <= field_box[3])


def judge_rows(prefix: str) -> dict:
    """The second judge's wiring rows, by the judge's code, on the saved files."""
    if args.no_judge:
        return {}
    sys.path.insert(0, os.environ["JB"])
    import netlib as nl
    import r2graph as rg
    import r2wiring as rw
    import wiring as wr

    t = time.time()
    jn = nl.load("dead", "x", prefix)
    st = rg.strand_table(jn, wr.read(jn))
    rows = dict(both_sides=rw.both_sides(jn, st), ends_and_islands=rw.ends_and_islands(jn))
    # the same count over all that is saved less a rim of 50 um (a judge's reading of the second stage; here by the same function on a wider "field")
    field0 = dict(jn.meta["field"])  # (as the judge of the mended bed did it, jm_saved_wiring.py: the edge of what is saved stays where it is, the rim is the margin)
    jn.meta["field"] = {**field0, "side": float(field0["side"]) + 2 * (float(field0["margin"]) - 0.05), "margin": 0.05}
    st50 = rg.strand_table(jn, wr.read(jn))
    rows["both_sides_saved_less_50um"] = {k: v for k, v in rw.both_sides(jn, st50).items() if k in ("on_no_way_from_an_artery_to_a_vein", "their_length_mm", "by_bed_mm", "examples_xy_mm_bed_um")}
    jn.meta["field"] = field0
    rows["seconds"] = round(time.time() - t, 1)
    return rows


def scan(use: np.ndarray, may_go: np.ndarray) -> dict:
    """The rule on the graph of the links ``use`` (``may_go``: those that it may take out), for every reach, and the same on a cut graph."""
    br = DL.branches(n, a, b, use, tree_nodes, t_type, ARTERY, VEIN, x, y)
    idx = br["idx"]
    go_ok = may_go[idx]
    result: dict = dict(vessels_between_junctions=int(br["count"]), not_in_the_live_block=int((~br["alive"]).sum()),
                        length_not_drawn_mm=round(float(seg_all[use & may_go].sum()), 3), length_not_drawn_saved_mm=round(float(seg_all[use & may_go & saved].sum()), 3),
                        length_not_drawn_field_mm=round(float(seg_all[use & may_go & in_field].sum()), 3))
    cut = {}
    for shrink in SHRINKS:
        inside = ((np.minimum(x[a], x[b]) >= box[0] + shrink) & (np.maximum(x[a], x[b]) <= box[2] - shrink)
                  & (np.minimum(y[a], y[b]) >= box[1] + shrink) & (np.maximum(y[a], y[b]) <= box[3] - shrink))
        cut[shrink] = (inside, DL.branches(n, a, b, use & inside, tree_nodes, t_type, ARTERY, VEIN, x, y))
    per_reach = {}
    for reach in REACHES:
        goes, left = DL.decided(br, reach)
        goes, left = goes & go_ok, left & go_ok
        s, f = saved[idx], in_field[idx]
        row = dict(
            taken_mm=round(float(br["seg"][goes].sum()), 3), taken_saved_mm=round(float(br["seg"][goes & s].sum()), 3), taken_field_mm=round(float(br["seg"][goes & f].sum()), 3),
            taken_saved_by_bed_mm={int(v): round(float(br["seg"][goes & s & (bed[idx] == v)].sum()), 3) for v in range(5) if (goes & s & (bed[idx] == v)).any()},
            left_pieces=int(left.sum()), left_mm=round(float(br["seg"][left].sum()), 3),
            left_saved_pieces=int((left & s).sum()), left_saved_mm=round(float(br["seg"][left & s].sum()), 3),
            left_field_pieces=int((left & f).sum()), left_field_mm=round(float(br["seg"][left & f].sum()), 3),
            left_vessels=int(len(np.unique(br["chain"][left]))), left_saved_vessels=int(len(np.unique(br["chain"][left & s]))), left_field_vessels=int(len(np.unique(br["chain"][left & f]))),
            left_saved_by_bed_mm={int(v): round(float(br["seg"][left & s & (bed[idx] == v)].sum()), 3) for v in range(5) if (left & s & (bed[idx] == v)).any()},
        )
        full = np.zeros(len(a), bool)
        full[idx] = goes
        for shrink, (inside, br_s) in cut.items():
            goes_s, _ = DL.decided(br_s, reach)
            part = np.zeros(len(a), bool)
            part[br_s["idx"]] = goes_s
            differ = use & may_go & inside & saved & (part != full)
            row[f"saved_pieces_decided_otherwise_cut_{shrink:g}"] = int(differ.sum())
            row[f"saved_mm_decided_otherwise_cut_{shrink:g}"] = round(float(seg_all[differ].sum()), 3)
            if differ.any():
                edge = np.minimum.reduce([mx[differ] - save_box[0], save_box[2] - mx[differ], my[differ] - save_box[1], save_box[3] - my[differ]])
                row[f"deepest_inside_what_is_saved_mm_cut_{shrink:g}"] = round(float(edge.max()), 3)
        per_reach["inf" if not np.isfinite(reach) else f"{reach:g}"] = row
    result["by_reach"] = per_reach
    rows = DL.table(br, a, b, bed, x, y, pa["reach"], save_box, field_box, box, least=0.1, may_go=may_go)
    result["top_branches_from_0.1mm"] = rows
    # the widths of all top branches (also those under 0.1 mm), as a histogram of count and length
    tops = br["chain_top"]
    dead = np.flatnonzero(~br["alive"])
    order = dead[np.argsort(tops[dead], kind="stable")]
    keys, first = np.unique(tops[order], return_index=True)
    bounds = np.r_[first, len(order)]
    widths, lengths = [], []
    for k in range(len(keys)):
        c = order[bounds[k] : bounds[k + 1]]
        widths.append(float(np.hypot(br["hi_x"][c].max() - br["lo_x"][c].min(), br["hi_y"][c].max() - br["lo_y"][c].min())))
        lengths.append(float(br["length"][c].sum()))
    edges = [0, 0.025, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5, 0.6, 0.75, 1.0, 1.5, 2.0, 3.0, 99.0]
    widths, lengths = np.array(widths), np.array(lengths)
    which = np.digitize(widths, edges) - 1
    result["widths_of_all_top_branches"] = dict(edges_mm=edges, count=[int((which == k).sum()) for k in range(len(edges) - 1)],
                                                length_mm=[round(float(lengths[which == k].sum()), 3) for k in range(len(edges) - 1)])
    result["_br"] = br
    return result


def wide_branch_links(br: dict, least: float) -> dict[str, np.ndarray]:
    """The links of every top branch at least ``least`` mm across, to draw them."""
    tops = br["chain_top"]
    dead = ~br["alive"]
    keys = np.unique(tops[dead & (tops >= 0)])
    idx = br["idx"]
    keep_top = []
    for key in keys:
        c = np.flatnonzero(tops == key)
        if np.hypot(br["hi_x"][c].max() - br["lo_x"][c].min(), br["hi_y"][c].max() - br["lo_y"][c].min()) >= least:
            keep_top.append(key)
    sel = np.isin(tops[br["chain"]], np.array(keep_top, np.int64)) & dead[br["chain"]]
    li = idx[sel]
    return dict(top=tops[br["chain"]][sel], xa=x[a[li]].astype(np.float32), ya=y[a[li]].astype(np.float32), xb=x[b[li]].astype(np.float32), yb=y[b[li]].astype(np.float32),
                bed=bed[li].astype(np.int8), role=role[li].astype(np.int8), across=br["across"][br["chain"]][sel].astype(np.float32))


record: dict = dict(seed=args.seed, centre=list(centre), side=args.side, margin=0.4, halo=float(out["halo"]), built_box=list(box), save_box=list(save_box),
                    prune_reach=float(pa["reach"]), seconds_stock_build=round(t_stock, 1), segments_stock=int(len(res["segments"])))
record["with_bed0"] = dict(prototype_record={k: v for k, v in res["meta"]["growth"]["wiring"].items()}, judge=judge_rows(prefix_stock))
with_scan = scan(not_drawn, not_drawn & (bed != 0))
br_with = with_scan.pop("_br")
record["with_bed0"].update(with_scan)

# ---- the same field without the bed of the nerve fibre layer: the prototype's removal and ties on the graph without its links
t1 = time.time()
keep_links = bed != 0
net.links = {k: v[keep_links] for k, v in pre.items()}
wiring = orig_prune(net, pa["tree_nodes"], pa["t_type"], pa["artery"], pa["vein"], pa["tree_role"], box=pa["box"], save_box=pa["save_box"], check_shrink=pa["check_shrink"], reach=pa["reach"])
wiring.update(orig_tie(net, *captured["tie"]))
geometry = A.courses(out)
nodes, segments = A.tables(out, geometry, A.unsolved(out))
meta = dict(res["meta"])
meta["what"] = "PROBE of the stage 'dead': the unchanged prototype 'combined' without the bed of the nerve fibre layer (its links left out before the removal)"
meta["growth"] = dict(meta["growth"], wiring=wiring)
ix.save(prefix_nobed, nodes, segments, meta)
A.save_layers(prefix_nobed, out)
record["without_bed0"] = dict(prototype_record=wiring, segments=int(len(segments)), seconds_removal_courses_tables=round(time.time() - t1, 1), judge=judge_rows(prefix_nobed))
no_scan = scan(not_drawn & keep_links, not_drawn & keep_links)
br_no = no_scan.pop("_br")
record["without_bed0"].update(no_scan)
record["peak_mb"] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1)
record["seconds_all"] = round(time.time() - t0, 1)

out_path = Path(args.out)
out_path.parent.mkdir(parents=True, exist_ok=True)
wide = wide_branch_links(br_no, 0.35)
np.savez_compressed(out_path.with_suffix(".wide.npz"), **wide)
out_path.write_text(json.dumps(record, indent=1, default=float) + "\n")
if not keep:
    for f in tmp.iterdir():
        f.unlink()
    tmp.rmdir()
w0, w1 = record["with_bed0"], record["without_bed0"]
print(f"eye {args.seed} {args.side:g} mm about {centre}: {record['seconds_all']} s, {record['peak_mb']} MB")
for name, w in (("with bed 0", w0), ("without   ", w1)):
    pr = w["prototype_record"]
    j = w.get("judge", {}).get("both_sides", {})
    print(f"  {name}: prototype left in built box {pr['left_standing_on_no_way_in_the_built_box']}, saved {pr['left_standing_on_no_way_in_what_is_saved']}; judge field proper: {j.get('on_no_way_from_an_artery_to_a_vein')} vessels {round(j.get('their_length_mm', 0), 3)} mm; wide tops: "
          + "; ".join(f"{r['width_mm']:.2f}mm/{r['vessels']}v/{r['length_mm']:.2f}mm/{r['hangs_on'][:28]}" for r in w["top_branches_from_0.1mm"] if r["width_mm"] > 0.5))
