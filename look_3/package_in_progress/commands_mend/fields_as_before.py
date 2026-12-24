"""fields_as_before.py OUT EYE:X:Y:SIDE [...]: networks of fields with side trees with the defaults, their bytes as digests and what their beds hold, one JSON for the tree
that run.sh was given. With two such files named after `--compare` it says what differs."""

import hashlib
import json
import os
import sys
import time

import numpy as np


def digest(*arrays):
    code = hashlib.sha256()
    for array in arrays:
        code.update(np.ascontiguousarray(array).tobytes())
    return code.hexdigest()[:16]


def one(word):
    from common import eye, plan_of

    from vivarium_eye_vessels.retina import capillaries

    seed, x, y, side = word.split(":")
    seed, x, y, side = int(seed), float(x), float(y), float(side)
    state, table = eye(seed)
    begin = time.time()
    build = capillaries._built(state, table, (x, y), side, plan=plan_of(seed))
    took = time.time() - begin
    nodes, segments, meta, grid = build.result
    a, b = segments["a"].to_numpy(), segments["b"].to_numpy()
    at = nodes[["x", "y", "depth"]].to_numpy()
    long = np.sqrt(((at[a] - at[b]) ** 2).sum(axis=1))
    middle = 0.5 * (at[a] + at[b])
    proper = (np.abs(middle[:, 0] - x) <= side / 2) & (np.abs(middle[:, 1] - y) <= side / 2)
    bed, role = segments["bed"].to_numpy(), segments["role"].to_numpy()
    held = {str(k): round(float(long[proper & (bed == k) & (role > 1)].sum() / side**2), 3) for k in range(5)}
    said = json.loads(json.dumps(meta, default=lambda v: v.tolist() if hasattr(v, "tolist") else str(v)))
    return {
        "nodes": len(nodes),
        "pieces": len(segments),
        "held": held,
        "bytes_of_nodes": digest(*(nodes[c].to_numpy() for c in ("x", "y", "depth", "tree_node"))),
        "bytes_of_segments": digest(*(segments[c].to_numpy() for c in ("a", "b", "radius", "kind", "bed", "role", "strand", "pathway", "tree_segment"))),
        "bytes_of_layers": digest(*(grid[k] for k in sorted(grid))),
        "description": hashlib.sha256(json.dumps(said, sort_keys=True).encode()).hexdigest()[:16],
        "side_trees": said.get("side_trees"),
        "seconds": round(took, 1),
    }


def compare(first, second):
    one_, two = json.load(open(first)), json.load(open(second))
    for name in one_:
        if name not in two:
            continue
        a, b = one_[name], two[name]
        same = [k for k in ("bytes_of_nodes", "bytes_of_segments", "bytes_of_layers", "description") if a[k] == b[k]]
        print(name, "| the same:", ", ".join(same) or "nothing", "| nodes, pieces", (a["nodes"], a["pieces"]), (b["nodes"], b["pieces"]), "| held", a["held"], b["held"])
        for key in a["side_trees"] or {}:
            if a["side_trees"][key] != b["side_trees"][key]:
                print("    ", key, a["side_trees"][key], "->", b["side_trees"][key])


if sys.argv[1] == "--compare":
    compare(*sys.argv[2:4])
else:
    out = f"{sys.argv[1]}.{os.environ['MEND_TREE']}.json"
    found = json.load(open(out)) if os.path.exists(out) else {}
    for word in sys.argv[2:]:
        found[word] = one(word)
        print(time.strftime("%H:%M:%S", time.gmtime()), word, {k: v for k, v in found[word].items() if k != "side_trees"}, flush=True)
        json.dump(found, open(out, "w"), indent=1)
