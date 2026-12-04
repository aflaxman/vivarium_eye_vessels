"""A probe (never delivered; proto/nfl.py is not changed): on the nerve head, a drawn tip that the rule of 5.2 item 6 leaves
bare takes the nearest free point of the bed within tie_reach whose way is clear (as the prototype's tie_bare_tips does
for the other beds). What it does to the bare tips and to what the removal takes on the head.

    probe_head.py NAME SEED      -> work/probes/NAME (4.5 mm about the disc centre) and its record"""
import json, sys, time
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
import assemble as A
import nfl as NF
from plan import eye_plan

original = NF._nerve_head
added = {}


def with_tips(key, model, drawn, walls, own, along, net, widest, nx_, ny_, nz_, taken, box):
    head = original(key, model, drawn, walls, own, along, net, widest, nx_, ny_, nz_, taken, box)
    if "places" not in head["stats"]:
        return head
    q, eye = model.q, model.eye
    disc, edge = model.disc, q["disc_edge"] * eye["disc_radius"]
    end_node = np.r_[drawn["a"], drawn["b"]]
    ex, ey, ez = np.r_[drawn["ax"], drawn["bx"]], np.r_[drawn["ay"], drawn["by"]], np.r_[drawn["az"], drawn["bz"]]
    kind, tip, rad = np.r_[drawn["kind"], drawn["kind"]], np.r_[drawn["tip_a"], drawn["tip_b"]], np.r_[drawn["radius"], drawn["radius"]]
    _, first = np.unique(end_node, return_index=True)
    end_node, ex, ey, ez, kind, tip, rad = (v[first] for v in (end_node, ex, ey, ez, kind, tip, rad))
    links = net.links
    other = links["role"] != NF.TREE
    touched = np.zeros(net.count, bool)
    touched[links["a"][other]] = True
    touched[links["b"][other]] = True
    bare = np.flatnonzero(tip & ~touched[end_node] & (np.hypot(ex - disc[0], ey - disc[1]) <= edge) & ~np.isin(end_node, head["root"]))
    bare = bare[np.lexsort((ey[bare], ex[bare], kind[bare]))]
    in_use = taken.copy()
    in_use[head["place"]] = True
    free = np.flatnonzero(~in_use)
    tree = cKDTree(np.column_stack([nx_[free], ny_[free]]))
    roots, places, kinds = list(head["root"]), list(head["place"]), list(head["kind"])
    used: set[int] = set()
    given = 0
    for t in bare:
        d, idx = tree.query([ex[t], ey[t]], k=min(16, len(free)), distance_upper_bound=q["tie_reach"])
        for dd, i in zip(np.atleast_1d(d), np.atleast_1d(idx)):
            if not np.isfinite(dd):
                break
            node = int(free[i])
            if node in used:
                continue
            a3, b3, v = NF.pieces_of(ex[[t]], ey[[t]], ez[[t]], nx_[[node]], ny_[[node]], nz_[[node]], True)
            root = np.repeat(np.array([[ex[t], ey[t], ez[t]]]), len(a3), axis=0)
            bad = walls.hit3(a3, b3, own=(root, np.full(len(a3), 1.5 * rad[t] + 0.02), np.full(len(a3), kind[t])))
            beside = np.array([[along(np.array([node]), -1)[0], along(np.array([node]), 1)[0]]])
            bad |= own.hit(a3, b3, widest, np.full((len(a3), 1), node), np.repeat(beside, len(a3), axis=0))
            if not bad.any():
                used.add(node)
                roots.append(int(end_node[t])), places.append(node), kinds.append(int(kind[t]))
                given += 1
                break
    added.update(bare_tips_on_the_head_after_the_rule=int(len(bare)), given_a_tie_by_the_probe=given, left_bare_after_the_probe=int(len(bare) - given))
    return dict(root=np.array(roots, np.int64), place=np.array(places, np.int64), kind=np.array(kinds, np.int64), stats=head["stats"])


NF._nerve_head = with_tips
name, seed = sys.argv[1], int(sys.argv[2])
t = eye_plan(seed)["traits"]
out = Path(__file__).resolve().parent / "probes"
out.mkdir(exist_ok=True)
start = time.time()
res = A.make(seed, (float(t["disc"][0]), float(t["disc"][1])), 4.5, 0.4, prefix=str(out / name))
rec = res["meta"]["growth"]["nfl"]
(out / f"{name}.record.json").write_text(json.dumps(dict(probe=name, what="bare tips on the head take the nearest free point of the bed", added=added, seconds=round(time.time() - start, 1), nfl=rec), indent=1, default=str))
print(name, added, "seconds", round(time.time() - start, 1))
print("  nerve head", rec["nerve_head"])
print("  removal on the head", rec["removal"]["on_the_nerve_head"], "| ties taken out", rec["removal"].get("ties_taken_out"))
