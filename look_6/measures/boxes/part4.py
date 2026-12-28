"""Part 4: the beds as they were laid (what lines.lay returned, before any factor) of the same
field with a halo of 1.5 and of 2.0 mm. How far inside the border of the narrower box, the one in
which the lines are laid (the built box and 0.08 mm), and of the lattice of whole tiles of 0.8 mm
that covers it, lies the innermost piece that the two do not share; the innermost piece that both
have with two lumens; and the same of the factor for what drains through a piece."""
import json
import math
import os
import pickle
import sys

import fields_of as f
from build_all import TWELVE

np = f.np
TILE = 0.8


def table(x, y, a, b, columns):
    """The pieces as keys of whole numbers (nm), with the number of each."""
    at = np.rint(np.column_stack([x, y]) * 1e9).astype(np.int64)
    one, two = at[a], at[b]
    swap = (one[:, 0] > two[:, 0]) | ((one[:, 0] == two[:, 0]) & (one[:, 1] > two[:, 1]))
    low, high = np.where(swap[:, None], two, one), np.where(swap[:, None], one, two)
    return np.column_stack([low, high, *columns])


def lined(key):
    key = np.ascontiguousarray(key.astype(np.int64))
    return key.view(np.dtype((np.void, 8 * key.shape[1]))).ravel()


def inside(x, y, box):
    return np.minimum.reduce([x - box[0], box[1] - x, y - box[2], box[3] - y])


def against(narrow, wide, box, values):
    """The pieces of either bed whose middle lies in the box and that the other has not, and
    the pieces of both of which a value differs: how far inside the box, where, by how much."""
    keys, middles = [], []
    firsts = []
    for bed in (narrow, wide):
        # of two pieces between the same two nodes a field keeps the first
        key = lined(table(bed["x"], bed["y"], bed["a"], bed["b"], []))
        first = np.sort(np.unique(key, return_index=True)[1])
        a, b = bed["a"][first], bed["b"][first]
        firsts.append(first)
        keys.append(key[first])
        middles.append((0.5 * (bed["x"][a] + bed["x"][b]), 0.5 * (bed["y"][a] + bed["y"][b])))
    offs = [inside(*middle, box) for middle in middles]
    alone = [~np.isin(keys[0], keys[1]), ~np.isin(keys[1], keys[0])]
    found = {}
    off = np.r_[offs[0][alone[0]], offs[1][alone[1]]]
    x = np.r_[middles[0][0][alone[0]], middles[1][0][alone[1]]]
    y = np.r_[middles[0][1][alone[0]], middles[1][1][alone[1]]]
    found["pieces in the box"] = int((offs[0] > 0).sum())
    found["alone"] = [int((alone[0] & (offs[0] > 0)).sum()), int((alone[1] & (offs[1] > 0)).sum())]
    if len(off):
        order = np.argsort(-off)
        k = order[0]
        found["innermost"] = [float(off[k]), float(x[k]), float(y[k])]
        found["innermost ones"] = [round(float(v), 3) for v in off[order[:400:40]]]
        found["alone beyond 1.0 / 1.2 / 1.4 / 1.58"] = [int((off > v).sum()) for v in (1.0, 1.2, 1.4, 1.58)]
    # the same piece in both
    order = np.argsort(keys[1], kind="stable")
    at = np.searchsorted(keys[1][order], keys[0])
    at = np.minimum(at, len(order) - 1)
    same = keys[1][order][at] == keys[0]
    i, j = np.flatnonzero(same), order[at[same]]
    for name, (p, q) in values.items():
        v, w = p[firsts[0]][i], q[firsts[1]][j]
        off = offs[0][i]
        for least, tag in ((0.0, "any"), (1e-9, ">1e-9"), (1e-3, ">0.001"), (1e-2, ">0.01")):
            differs = np.flatnonzero((np.abs(v - w) > least * np.minimum(np.abs(v), np.abs(w))) & (off > 0))
            if not len(differs):
                continue
            k = differs[int(np.argmax(off[differs]))]
            by = float(abs(v[k] - w[k]) / min(abs(v[k]), abs(w[k])))
            found[f"{name} {tag}"] = [
                len(differs), float(off[k]), float(middles[0][0][i[k]]), float(middles[0][1][i[k]]), by
            ]
    return found


def lattice(box):
    """The lattice of whole tiles about a box."""
    low, high = (lambda v: TILE * math.floor(v / TILE + 1e-12)), (lambda v: TILE * math.ceil(v / TILE - 1e-12))
    return low(box[0]), high(box[1]), low(box[2]), high(box[3])


if __name__ == "__main__":
    DONE = f.HERE + "/part4.json"
    done = json.load(open(DONE)) if os.path.exists(DONE) else {}
    for seed, centre, side in TWELVE:
        name = f.name_of(seed, centre, side, 0)[:-3]
        paths = [f"{f.OUT}/{f.name_of(seed, centre, side, halo)}.pkl" for halo in (1.5, 2.0)]
        if name in done or not all(map(os.path.exists, paths)):
            continue
        narrow, wide = (pickle.load(open(path, "rb")) for path in paths)
        box = narrow["laid_in"]
        assert abs(inside(centre[0], centre[1], box) - (side / 2 + 0.4 + 1.5 + 0.08)) < 1e-9
        done[name] = {"saved begins": 1.58, "lattice beyond the box": [round(abs(a - b), 3) for a, b in zip(lattice(box), box)]}
        for bed, of in ((1, "superficial"), (2, "intermediate"), (3, "deep")):
            p, q = narrow["raw"][bed], wide["raw"][bed]
            done[name][of] = against(p, q, box, {"lumen": (p["radius"], q["radius"])})
        p, q = narrow["drains"], wide["drains"]
        done[name]["deep, factor for what drains"] = against(
            p, q, box, {"factor": (p["after"] / p["before"], q["after"] / q["before"])}
        )
        json.dump(done, open(DONE, "w"), indent=1)
        print(name)
        for of, what in done[name].items():
            print("  ", of, what if not isinstance(what, dict) else "")
            if isinstance(what, dict):
                for k, v in what.items():
                    print("      ", k, [round(u, 5) if isinstance(u, float) else u for u in v] if isinstance(v, list) else v)
        sys.stdout.flush()
