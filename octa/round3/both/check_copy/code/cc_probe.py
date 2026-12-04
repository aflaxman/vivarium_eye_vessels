"""check_copy: one build per process with my copy of the probe, WITH HOOKS OF MY OWN around the probe's functions (the copy's files are
not changed: the hooks wrap nfl.lay, wire.prune_dead, wire._decide, wire._no_blood, wire._bed0_record and wire.tie_bare_tips at run time and
change nothing that they are given or return).

    cc_probe.py SEED CX CY SIDE PREFIX PARAMS_JSON [HALO] [--keep-net] [--no-dump]

Writes the network (PREFIX_*), PREFIX.cc.json (the record) and PREFIX.int.npz (the list of pieces of the built box as field.build leaves
it, before the tables: for my own counters). The record holds the tests of point 1:
 (a) nfl.lay appends and never reorders: every column of the pieces that stood before the call is the same bytes afterwards, in the same rows;
     the nodes likewise; what was appended, by label.
 (b) what the removal is given as 'stays' and as 'may go', against the flag and the labels, recomputed here.
 (c) the arguments and the result of wire._bed0_record (dumped; recounted by cc_recount.py with a rule of my own).
"""
import hashlib, json, os, resource, sys, time
import numpy as np

flags = [a for a in sys.argv[1:] if a.startswith("--")]
args = [a for a in sys.argv[1:] if not a.startswith("--")]
seed = int(args[0]); side = float(args[3]); prefix = args[4]
params = json.loads(args[5]) if len(args) > 5 and args[5] else {}
halo = float(args[6]) if len(args) > 6 and args[6] not in ("", "None") else None
t00 = time.time()
import assemble as A
import grow
import nfl as NF
import wire

cap: dict = dict(order=[])


def rows_bytes(links, upto=None):
    return {k: (str(v.dtype), hashlib.md5(np.ascontiguousarray(v[:upto]).tobytes()).hexdigest()) for k, v in links.items()}


_lay = NF.lay


def lay(**kw):
    net = kw["net"]
    cap["order"].append("lay")
    m0, n0 = len(net.links["a"]), int(net.count)
    before = {k: v.copy() for k, v in net.links.items()}
    xyz0 = [np.array(getattr(net, c)[:n0], dtype=float).copy() for c in "xyz"]
    left0 = None if getattr(net, "left_on_no_way", None) is None else np.asarray(net.left_on_no_way).copy()
    made0 = None if getattr(net, "bed0_made", None) is None else np.asarray(net.bed0_made).copy()
    strands0 = int(net.strands)
    out = _lay(**kw)
    after = net.links
    m1, n1 = len(after["a"]), int(net.count)
    app = {k: v[m0:] for k, v in after.items()}
    combos, counts = np.unique(np.column_stack([app["bed"], app["role"], app["kind"]]), axis=0, return_counts=True) if m1 > m0 else (np.zeros((0, 3), int), np.zeros(0, int))
    left1 = None if getattr(net, "left_on_no_way", None) is None else np.asarray(net.left_on_no_way)
    rec = dict(pieces_before=m0, pieces_after=m1, nodes_before=n0, nodes_after=n1, same_columns=sorted(before) == sorted(after),
               every_old_row_the_same_bytes={k: bool(after[k][:m0].dtype == before[k].dtype and after[k][:m0].tobytes() == before[k].tobytes()) for k in before},
               every_old_node_the_same_bytes=[bool(np.array(getattr(net, c)[:n0], dtype=float).tobytes() == xyz0[i].tobytes()) for i, c in enumerate("xyz")],
               appended_by_bed_role_kind=[[int(v) for v in row] + [int(cnt)] for row, cnt in zip(combos, counts)],
               appended_nodes_all_new=bool(m1 == m0 or min(int(app["a"].max()), int(app["b"].max())) >= 0),
               appended_pieces_touching_only_old_nodes=int(((app["a"] < n0) & (app["b"] < n0)).sum()) if m1 > m0 else 0,
               left_flag=None if left0 is None else dict(length_before=len(left0), length_after=len(left1), old_part_same=bool(np.array_equal(left1[: len(left0)], left0)),
                                                         appended_true=int(left1[len(left0):].sum()), true_before=int(left0.sum())),
               bed0_made_length_before=None if made0 is None else len(made0),
               bed0_made_length_after=None if getattr(net, "bed0_made", None) is None else len(net.bed0_made),
               strands_before=strands0, strands_after=int(net.strands),
               roles_9_or_11_among_old=int(np.isin(before["role"], (9, 11)).sum()), bed0_among_old=int((before["bed"] == 0).sum()))
    rec["ok"] = bool(m1 >= m0 and all(rec["every_old_row_the_same_bytes"].values()) and all(rec["every_old_node_the_same_bytes"]))
    cap["lay"] = rec
    cap["lay_range"] = (m0, m1)
    cap["net"] = net
    cap["tip_node"] = np.asarray(kw["tip_node"]).copy()
    return out


NF.lay = lay

_decide, _no_blood, _record, _prune, _ties = wire._decide, wire._no_blood, wire._bed0_record, wire.prune_dead, wire.tie_bare_tips


def decide(n, a, b, bed, may_go, stays, *rest, **kw):
    if "first_masks" not in cap:
        cap["first_masks"] = dict(may_go=np.asarray(may_go).copy(), stays=np.asarray(stays).copy(), pieces=len(a), by="_decide")
    return _decide(n, a, b, bed, may_go, stays, *rest, **kw)


def no_blood(n, a, b, cand, stays, *rest, **kw):
    if "first_masks" not in cap:
        cap["first_masks"] = dict(may_go=np.asarray(cand).copy(), stays=np.asarray(stays).copy(), pieces=len(a), by="_no_blood")
    return _no_blood(n, a, b, cand, stays, *rest, **kw)


def record(n, a, b, role, tree_role, made0, stays, dead, seg, save_box, x, y, tree_nodes, t_type, artery, vein):
    out = _record(n, a, b, role, tree_role, made0, stays, dead, seg, save_box, x, y, tree_nodes, t_type, artery, vein)
    cap["record_args"] = dict(n=int(n), a=np.asarray(a).copy(), b=np.asarray(b).copy(), role=np.asarray(role).copy(), tree_role=int(tree_role), made0=np.asarray(made0).copy(),
                              dead=np.asarray(dead).copy(), x=np.asarray(x, float).copy(), y=np.asarray(y, float).copy(), tree_nodes=int(tree_nodes),
                              t_type=np.asarray(t_type).copy(), artery=int(artery), vein=int(vein), save_box=np.array(save_box, float))
    cap["record_out"] = out
    return out


def prune(net, tree_nodes, t_type, artery, vein, tree_role, **kw):
    cap["order"].append("removal")
    cap.pop("first_masks", None)
    before = {k: v.copy() for k, v in net.links.items()}
    given = None if kw.get("bed0_made") is None else np.asarray(kw["bed0_made"]).copy()
    cap["pre_bed"] = before["bed"]
    cap.update(tree_nodes=int(tree_nodes), t_type=np.asarray(t_type).copy(), artery=int(artery), vein=int(vein), tree_role=int(tree_role),
               box=np.array(kw.get("box"), float), save_box=np.array(kw.get("save_box"), float), net=net)
    stats = _prune(net, tree_nodes, t_type, artery, vein, tree_role, **kw)
    after = net.links
    m0, m1 = len(before["a"]), len(after["a"])
    made0 = np.zeros(m0, bool) if given is None else given
    other = before["role"] != tree_role
    masks = cap.get("first_masks")
    rec = dict(pieces_before=m0, pieces_after=m1, flagged_before=int(made0.sum()), in_graph=kw.get("bed0_in_graph"), wide=kw.get("wide"), flag_length_given=None if given is None else len(given),
               bed0_label_among_what_is_not_drawn=int((other & (before["bed"] == 0)).sum()))
    if masks is not None and masks["pieces"] == m0:
        stays, may_go = masks["stays"], masks["may_go"]
        rec.update(masks_by=masks["by"], stays=int(stays.sum()), may_go=int(may_go.sum()), flagged_in_stays=int((stays & made0).sum()), flagged_in_may_go=int((may_go & made0).sum()),
                   drawn_in_either=int(((stays | may_go) & ~other).sum()), not_drawn_in_neither=int((other & ~stays & ~may_go).sum()), in_both=int((stays & may_go).sum()),
                   stays_is_F=bool(np.array_equal(stays, other & ((before["bed"] == 0) | made0))), stays_is_G=bool(np.array_equal(stays, other & (before["bed"] == 0) & ~made0)),
                   stays_is_the_stages_line=bool(np.array_equal(stays, other & (before["bed"] == 0))))
    # the flags after the removal follow the pieces: the rows that are left are a subsequence of the rows before (all columns), found here by walking both lists
    keys = sorted(before)
    left_flag = np.asarray(net.left_on_no_way) if getattr(net, "left_on_no_way", None) is not None else None
    made1 = np.asarray(net.bed0_made) if getattr(net, "bed0_made", None) is not None else None
    j, matched, wrong, origin = 0, 0, 0, np.full(m1, -1, np.int64)
    ka = [before[k] for k in keys]
    kb = [after[k] for k in keys]
    sig0 = np.zeros(m0, np.uint64)
    sig1 = np.zeros(m1, np.uint64)
    for u, v in zip(ka, kb):  # a cheap signature of a row; equal rows have equal signatures
        sig0 = sig0 * np.uint64(1000003) + np.frombuffer(np.ascontiguousarray(u.astype(np.float64)).tobytes(), np.uint64)
        sig1 = sig1 * np.uint64(1000003) + np.frombuffer(np.ascontiguousarray(v.astype(np.float64)).tobytes(), np.uint64)
    for i in range(m1):
        while j < m0 and sig0[j] != sig1[i]:
            j += 1
        if j >= m0:
            break
        origin[i] = j
        matched += 1
        j += 1
    found = origin >= 0
    rec.update(rows_left_found_in_order_among_the_rows_before=int(matched), rows_left_not_found=int(m1 - matched),
               flag_lengths=dict(pieces=m1, bed0_made=None if made1 is None else len(made1), left_on_no_way=None if left_flag is None else len(left_flag)))
    if made1 is not None and len(made1) == m1:
        rec.update(flagged_after=int(made1.sum()), flag_follows_its_piece=bool(np.array_equal(made1[found], made0[origin[found]])), flagged_among_rows_not_found=int(made1[~found].sum()),
                   flagged_taken=int(made0.sum() - made0[origin[found]].sum()))
    if left_flag is not None and len(left_flag) == m1:
        rec.update(left_standing_flagged=int(left_flag.sum()))
    cap["removal"] = rec
    cap["removal_stats"] = {k: v for k, v in stats.items() if k not in ("joins", "joins_in_what_is_saved")}
    return stats


def ties(net, tips, *rest, **kw):
    cap["order"].append("ties")
    m0 = len(net.links["a"])
    out = _ties(net, tips, *rest, **kw)
    m1 = len(net.links["a"])
    cap["ties"] = dict(pieces_before=m0, pieces_after=m1, result=out, tips_given=int(len(np.unique(tips))),
                       flag_lengths=dict(bed0_made=None if getattr(net, "bed0_made", None) is None else len(net.bed0_made),
                                         left_on_no_way=None if getattr(net, "left_on_no_way", None) is None else len(net.left_on_no_way)),
                       appended_flagged=None if getattr(net, "bed0_made", None) is None else int(np.asarray(net.bed0_made)[m0:].sum()))
    cap["tips"] = np.unique(np.asarray(tips)).copy()
    cap["net"] = net
    return out


wire._decide, wire._no_blood, wire._bed0_record, wire.prune_dead, wire.tie_bare_tips = decide, no_blood, record, prune, ties

if args[1] == "disc":
    state, nodes = grow.grown(seed)
    centre = tuple(float(v) for v in nodes.attrs["anat"]["disc"][:2])
else:
    centre = (float(args[1]), float(args[2]))
t0 = time.time()
made = A.make(seed, centre, side, 0.4, prefix=prefix, params=params or None, halo=halo)
t1 = time.time()
md5 = {}
for tail in ("_nodes.parquet", "_segments.parquet", "_layers.npz"):
    with open(prefix + tail, "rb") as handle:
        md5[tail] = hashlib.md5(handle.read()).hexdigest()
g = made["meta"]["growth"]
net = cap["net"]
links = net.links
m = len(links["a"])
made_flag = np.zeros(m, bool)
if "lay_range" in cap and cap["order"].index("lay") > cap["order"].index("removal"):  # order after: the bed is the last thing appended
    made_flag[cap["lay_range"][0]: cap["lay_range"][1]] = True
elif getattr(net, "bed0_made", None) is not None and len(net.bed0_made) == m:
    made_flag = np.asarray(net.bed0_made, bool).copy()
rec = dict(proto=os.path.dirname(os.path.abspath(A.__file__)), seed=seed, centre=list(centre), side=side, halo=made["meta"]["built"]["halo"], params=params,
           segments=int(len(made["segments"])), nodes=int(len(made["nodes"])), seconds_make=round(t1 - t0, 2), seconds_process=round(time.time() - t00, 2),
           peak_mb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1), pythonhashseed=os.environ.get("PYTHONHASHSEED"), md5=md5,
           order=cap["order"], lay=cap.get("lay"), removal=cap.get("removal"), ties=cap.get("ties"), removal_stats=cap.get("removal_stats"), bed0_record=cap.get("record_out"),
           bed0=g.get("bed0"), nfl={k: g.get("nfl", {}).get(k) for k in ("made", "tips", "links", "ears", "check_of_ways", "seconds")},
           final=dict(pieces=m, flags=dict(bed0_made=None if getattr(net, "bed0_made", None) is None else len(net.bed0_made),
                                           left_on_no_way=None if getattr(net, "left_on_no_way", None) is None else len(net.left_on_no_way))))
with open(prefix + ".cc.json", "w") as handle:
    json.dump(rec, handle, indent=1, default=str)
if "--no-dump" not in flags:
    extra = {}
    if "record_args" in cap:
        ra = cap["record_args"]
        extra = {"rec_" + k: v for k, v in ra.items()}
        extra["rec_bed"] = cap["pre_bed"]
    left = np.zeros(m, bool)
    if getattr(net, "left_on_no_way", None) is not None and len(net.left_on_no_way) == m:
        left = np.asarray(net.left_on_no_way, bool)
    np.savez_compressed(prefix + ".int.npz", a=links["a"], b=links["b"], role=links["role"], bed=links["bed"], kind=links["kind"], radius=links["radius"], strand=links["strand"],
                        x=np.asarray(net.x, float)[: net.count], y=np.asarray(net.y, float)[: net.count], tree_nodes=cap["tree_nodes"], t_type=cap["t_type"][: cap["tree_nodes"]],
                        artery=cap["artery"], vein=cap["vein"], tree_role=cap["tree_role"], box=cap["box"], save_box=cap["save_box"], made=made_flag, left=left,
                        tips=cap.get("tips", np.zeros(0, np.int64)), centre=np.array(centre), side=side, **extra)
print(json.dumps(dict(seed=seed, side=side, centre=[round(c, 3) for c in centre], params=params, halo=rec["halo"], s=rec["seconds_make"], mb=rec["peak_mb"], seg=rec["segments"],
                      md5=[md5[k][:8] for k in md5], hs=rec["pythonhashseed"], order=cap["order"], lay_ok=None if "lay" not in cap else cap["lay"]["ok"])), flush=True)
