"""End twigs of the drawn trees that nothing hangs on. An end twig is the unbranched run of a
drawn vessel from its last branch point to its tip. It is bare if no vessel of the design leaves
any of its nodes. Counted for twigs whose tip lies in the field (20 um inside its edge), by
type, with the length of the bare twigs and the flow that the network gives them.
Writes anatomy_work/bare_twigs.json."""

from __future__ import annotations

import json
import sys

import numpy as np

import netlib as nl
from paths import DESIGNS, WORK


def measure(net: nl.Net) -> dict:
    n = net.n_nodes
    tree = np.flatnonzero(net.tree)
    degree = net.degree()
    tree_degree = np.bincount(np.concatenate([net.a[tree], net.b[tree]]), minlength=n)
    attached = degree > tree_degree
    # adjacency of the drawn vessels
    ends = np.concatenate([net.a[tree], net.b[tree]])
    other = np.concatenate([net.b[tree], net.a[tree]])
    segs = np.concatenate([tree, tree])
    order = np.argsort(ends, kind="stable")
    ends, other, segs = ends[order], other[order], segs[order]
    ptr = np.concatenate([[0], np.cumsum(np.bincount(ends, minlength=n))])
    cx, cy = net.centre
    half = net.side / 2 - 0.02
    tips = np.flatnonzero((tree_degree == 1) & (np.abs(net.x - cx) <= half) & (np.abs(net.y - cy) <= half))
    rows = []
    for tip in tips:
        node, previous, length, bare, pieces = int(tip), -1, 0.0, not attached[tip], []
        for _ in range(100000):
            nb = [(int(o), int(s)) for o, s in zip(other[ptr[node] : ptr[node + 1]], segs[ptr[node] : ptr[node + 1]]) if o != previous]
            if len(nb) != 1:
                break  # a branch point of the drawn tree (or the cut edge of the network)
            nxt, seg = nb[0]
            length += net.length2[seg]
            pieces.append(seg)
            previous, node = node, nxt
            if tree_degree[node] != 2:
                break
            bare &= not attached[node]
        if not pieces:
            continue
        rows.append((int(net.kind[pieces[0]]), bare, length, float(np.nanmean(np.abs(net.flow[pieces]))) if np.isfinite(net.flow[pieces]).any() else np.nan, float(np.mean(net.diameter_um[pieces]))))
    out: dict = {"end_twigs_with_the_tip_in_field": len(rows)}
    for kind, name in ((1, "arteries"), (2, "veins")):
        mine = [r for r in rows if r[0] == kind]
        bare = [r for r in mine if r[1]]
        out[name] = {
            "end_twigs": len(mine),
            "bare": len(bare),
            "share_bare": len(bare) / max(len(mine), 1),
            "length_of_bare_twigs_mm": float(sum(r[2] for r in bare)),
            "share_of_end_twig_length_that_is_bare": float(sum(r[2] for r in bare) / max(sum(r[2] for r in mine), 1e-12)),
            "bare_twigs_that_carry_a_flow": int(sum(1 for r in bare if np.isfinite(r[3]) and r[3] > 0)),
            "mean_lumen_of_bare_twigs_um": float(np.mean([r[4] for r in bare])) if bare else None,
            "mean_length_of_an_end_twig_mm": float(np.mean([r[2] for r in mine])) if mine else None,
        }
    return out


def main() -> None:
    result: dict = {}
    for design in [a for a in sys.argv[1:] if a in DESIGNS] or DESIGNS:
        result[design] = {}
        for name in ("fovea3_2001", "fovea3_57", "fovea6_2001"):
            result[design][name] = measure(nl.load(design, name))
            print(design, name, json.dumps(nl.rounded(result[design][name], 3)))
    (WORK / "bare_twigs.json").write_text(json.dumps(nl.rounded(result), indent=1) + "\n")


if __name__ == "__main__":
    main()
