"""Second judge: one build of a copy, with the decision of the removal held as the copy itself makes it.

What is written down (nothing is saved of the network):
  - every branch that hangs on the live block and has a strand wider than 0.5 mm in it, by the RULE'S OWN measure
    (the diagonal of the box of a block with everything that hangs on it): what it hangs on, its box, its width,
    how much of it goes and how much is left standing, how much of each lies in what is saved;
  - the same rule asked AGAIN on what its first application left (the links that went taken out of the graph),
    and again, until nothing goes: links and mm that go in each round.

    python sj_left.py --proto DIR --seed S --centre CX CY --side MM --rec REC.json
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--proto", required=True)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--centre", type=float, nargs=2, default=(0.0, 0.0))
    parser.add_argument("--side", type=float, required=True)
    parser.add_argument("--margin", type=float, default=0.4)
    parser.add_argument("--rec", required=True)
    args = parser.parse_args()
    proto = Path(args.proto).resolve()
    sys.path.insert(0, str(proto))
    import assemble as A  # noqa: E402
    import grow  # noqa: E402
    import wire  # noqa: E402

    grow.grown(args.seed)
    held: list[dict] = []
    original = wire._decide

    def decide(*a, **kw):
        found = original(*a, **kw)
        if not held:
            held.append(dict(args=tuple(v.copy() if isinstance(v, np.ndarray) else v for v in a), kw=dict(kw), found=found))
        return found

    wire._decide = decide
    t0 = time.time()
    result = A.make(args.seed, (float(args.centre[0]), float(args.centre[1])), args.side, args.margin, prefix=None)
    seconds = time.time() - t0
    out = result["out"]
    sx0, sy0, sx1, sy1 = out["save_box"]
    call = held[0]
    a_ = call["args"]
    n, a, b, bed, may_go, stays, tree_nodes, t_type = a_[0], a_[1], a_[2], a_[3], a_[4], a_[5], a_[6], a_[7]
    artery, vein, x, y, reach, wide, wide_reach = a_[9], a_[10], a_[11], a_[12], a_[13], a_[14], a_[15]
    bound = reach if wide == "leave" else wide_reach
    found = call["found"]
    tree = found["first"]
    seg = np.hypot(x[a] - x[b], y[a] - y[b])
    mx, my = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b])
    saved = (mx >= sx0) & (mx <= sx1) & (my >= sy0) & (my <= sy1)
    goes, left = found["goes"], found["left"]
    # every link of the graph: its strand, the block of its strand, the top of that block
    m = len(a)
    chain_of = np.full(m, -1, np.int64)
    chain_of[tree["idx"]] = tree["chain"]
    block_of = np.where(chain_of >= 0, tree["block"][np.maximum(chain_of, 0)], -1)
    across_of = np.where(chain_of >= 0, tree["across"][np.maximum(chain_of, 0)], 0.0)
    alive_of = np.where(chain_of >= 0, tree["alive"][np.maximum(chain_of, 0)], False)
    top, island_of, via, parent = tree["top"], tree["island_of"], tree["via"], tree["parent"]
    dead_link = (chain_of >= 0) & ~alive_of & may_go
    # the key of a branch: the top block (hangs on the live block), an island, or a strand without a block (loop or ring)
    key = np.full(m, "", dtype=object)
    for i in np.flatnonzero(dead_link):
        k = block_of[i]
        if k < 0:
            key[i] = f"strand{chain_of[i]}"
        elif top[k] >= 0:
            key[i] = f"top{top[k]}"
        else:
            key[i] = f"island{island_of[k]}"

    def kind_of_node(u: int) -> str:
        if u == tree["source"]:
            return "the source (places of drawn arteries)"
        if u == tree["sink"]:
            return "the sink (places of drawn veins)"
        if u < tree_nodes:
            return "one place of a drawn " + ("artery" if t_type[u] == artery else "vein")
        return "one node of a vessel that is not drawn"

    branches = []
    for name in sorted(set(key[dead_link].tolist())):
        mine = np.flatnonzero(dead_link & (key == name))
        widest = float(across_of[mine].max())
        if widest <= 0.5 and not left[mine].any():
            continue
        nodes = np.unique(np.r_[a[mine], b[mine]])
        if name.startswith("top"):
            k = int(name[3:])
            hangs = kind_of_node(int(via[k]))
            width_of_top = float(tree["across_block"][k])
            vein_places = int(((nodes < tree_nodes) & (t_type[np.minimum(nodes, tree_nodes - 1)] == vein)).sum())
            artery_places = int(((nodes < tree_nodes) & (t_type[np.minimum(nodes, tree_nodes - 1)] == artery)).sum())
        elif name.startswith("island"):
            hangs, width_of_top = "nothing (an island)", widest
            vein_places = artery_places = 0
        else:
            hangs, width_of_top = "a loop on one node or a ring", widest
            vein_places = artery_places = 0
        branches.append(
            dict(
                branch=name, hangs_on=hangs, places_of_drawn_veins_in_it=vein_places, places_of_drawn_arteries_in_it=artery_places,
                width_of_the_whole_branch_mm=round(width_of_top, 4),
                box_of_its_links=[round(float(v), 4) for v in (x[nodes].min(), y[nodes].min(), x[nodes].max(), y[nodes].max())],
                box_diagonal_of_its_links_mm=round(float(np.hypot(x[nodes].max() - x[nodes].min(), y[nodes].max() - y[nodes].min())), 4),
                strands=int(len(np.unique(chain_of[mine]))), links=int(len(mine)), mm=round(float(seg[mine].sum()), 4),
                mm_in_what_is_saved=round(float(seg[mine][saved[mine]].sum()), 4),
                goes=dict(strands=int(len(np.unique(chain_of[mine][goes[mine]]))), links=int(goes[mine].sum()), mm=round(float(seg[mine][goes[mine]].sum()), 4),
                          widest_mm=round(float(across_of[mine][goes[mine]].max()), 4) if goes[mine].any() else None),
                left=dict(strands=int(len(np.unique(chain_of[mine][left[mine]]))), links=int(left[mine].sum()), mm=round(float(seg[mine][left[mine]].sum()), 4),
                          narrowest_mm=round(float(across_of[mine][left[mine]].min()), 4) if left[mine].any() else None,
                          mm_in_what_is_saved=round(float(seg[mine][left[mine] & saved[mine]].sum()), 4),
                          box=[round(float(v), 4) for v in (np.r_[x[a[mine][left[mine]]], x[b[mine][left[mine]]]].min(), np.r_[y[a[mine][left[mine]]], y[b[mine][left[mine]]]].min(),
                                                              np.r_[x[a[mine][left[mine]]], x[b[mine][left[mine]]]].max(), np.r_[y[a[mine][left[mine]]], y[b[mine][left[mine]]]].max())]
                          if left[mine].any() else None),
            )
        )
    branches.sort(key=lambda q: -q["width_of_the_whole_branch_mm"])
    # the same rule asked again on what it left
    rounds = []
    gone = goes.copy()
    for number in range(2, 8):
        again = list(a_)
        again[4] = may_go & ~gone
        f2 = original(*again, **call["kw"])
        g2 = f2["goes"] & ~gone
        rounds.append(dict(application=number, links_that_go=int(g2.sum()), mm=round(float(seg[g2].sum()), 4), mm_in_what_is_saved=round(float(seg[g2 & saved].sum()), 4),
                           links_left=int(f2["left"].sum()), mm_left=round(float(seg[f2["left"]].sum()), 4),
                           box_of_what_goes=[round(float(v), 4) for v in (np.r_[x[a[g2]], x[b[g2]]].min(), np.r_[y[a[g2]], y[b[g2]]].min(), np.r_[x[a[g2]], x[b[g2]]].max(),
                                                                          np.r_[y[a[g2]], y[b[g2]]].max())] if g2.any() else None))
        if not g2.any():
            break
        gone |= g2
    record = dict(
        proto=proto.name, seed=args.seed, centre=[float(args.centre[0]), float(args.centre[1])], side=args.side, margin=args.margin, halo=float(out["halo"]),
        seconds_make=round(seconds, 2), bound_mm=float(bound), rule=str(wide), save_box=[float(v) for v in out["save_box"]], box=[float(v) for v in out["box"]],
        links_that_may_go=int(may_go.sum()), links_on_no_way=int(dead_link.sum()), links_that_go=int(goes.sum()), mm_that_go=round(float(seg[goes].sum()), 4),
        widest_branch_taken_out_mm=round(float(across_of[goes].max()), 4) if goes.any() else 0.0,
        links_left=int(left.sum()), mm_left=round(float(seg[left].sum()), 4), mm_left_in_what_is_saved=round(float(seg[left & saved].sum()), 4),
        branches_wider_than_half_a_mm_or_left=branches, the_rule_asked_again=rounds,
    )
    Path(args.rec).parent.mkdir(parents=True, exist_ok=True)
    Path(args.rec).write_text(json.dumps(record, indent=1, default=str) + "\n")
    print(Path(args.rec).stem, "| bound", bound, "| go", record["links_that_go"], "links, widest", record["widest_branch_taken_out_mm"], "| left", record["links_left"], "links",
          record["mm_left"], "mm | wide branches:", [(q["hangs_on"][:22], q["width_of_the_whole_branch_mm"], q["goes"]["links"], q["left"]["links"]) for q in branches[:6]],
          "| again:", [(r["application"], r["links_that_go"], r["mm"]) for r in rounds])


if __name__ == "__main__":
    main()
