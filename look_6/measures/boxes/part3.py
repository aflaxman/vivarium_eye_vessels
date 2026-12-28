"""Part 3: how far lies what says how much of the deep bed drains through a piece. The built deep
bed of a field with a halo of 2.0 mm, as capillaries.py hands it to the drains module, is cut to a
square with 1.0, 1.2, 1.3 and 1.5 mm about it, and the factor of every piece in the square is held
against the one that it has in the whole built bed.

part3.py NAME ...: names of files in out/ without .pkl"""
import json
import os
import pickle
import sys
import time

import fields_of as f

from vivarium_eye_vessels.retina import drains

np = f.np
RULE = drains.Rule()
ABOUT = (1.0, 1.2, 1.3, 1.5)


def factors(bed, some):
    """The factor of ``some`` pieces of a bed, the only ones that there are, by the package."""
    x, y, a, b = bed["x"], bed["y"], bed["a"][some], bed["b"][some]
    nodes, number = np.unique(np.r_[a, b], return_inverse=True)
    n = len(a)
    of_foot = np.full(len(x), -1, dtype=np.int64)
    of_foot[nodes] = np.arange(len(nodes))
    feet = of_foot[bed["feet"]]
    feet = feet[feet >= 0]
    long = np.hypot(x[a] - x[b], y[a] - y[b])
    lumen = 2.0 * bed["before"][some] / bed["lumen"]
    if not len(feet):
        return np.ones(n)
    return drains.wider(number[:n], number[n:], long, lumen, feet, RULE)


def once(bed):
    """Of two pieces between the same two nodes the first, as capillaries._once_between_two."""
    low, high = np.minimum(bed["a"], bed["b"]), np.maximum(bed["a"], bed["b"])
    _, first = np.unique(low * np.int64(len(bed["x"]) + 1) + high, return_index=True)
    return np.sort(first)


def trial(name, sides=(0.8, 0.4), room=1.5, about=ABOUT):
    """For every square of a grid that has ``room`` mm of the box about it, and every width
    about it: the pieces whose factor is another."""
    done = pickle.load(open(f"{f.OUT}/{name}.pkl", "rb"))
    bed, box = done["drains"], done["laid_in"]
    keep = once(bed)
    x = 0.5 * (bed["x"][bed["a"]] + bed["x"][bed["b"]])[keep]
    y = 0.5 * (bed["y"][bed["a"]] + bed["y"][bed["b"]])[keep]
    ends = [bed[c][bed[e]][keep] for c in ("x", "y") for e in ("a", "b")]
    low_x, high_x = np.minimum(ends[0], ends[1]), np.maximum(ends[0], ends[1])
    low_y, high_y = np.minimum(ends[2], ends[3]), np.maximum(ends[2], ends[3])
    whole = factors(bed, keep)
    # the whole bed again gives what the field was built with
    built = (bed["after"] / bed["before"])[keep]
    assert np.allclose(whole, built, rtol=1e-12, atol=0), np.abs(whole / built - 1).max()
    rows = []
    for side in sides:
        inner = [box[0] + room, box[1] - room, box[2] + room, box[3] - room]
        counts = [int((inner[k + 1] - inner[k]) / side + 1e-9) for k in (0, 2)]
        starts = [
            inner[k] + 0.5 * (inner[k + 1] - inner[k] - n * side) + side * np.arange(n)
            for k, n in zip((0, 2), counts)
        ]
        for x0 in starts[0]:
            for y0 in starts[1]:
                within = (x >= x0) & (x < x0 + side) & (y >= y0) & (y < y0 + side)
                if not within.any():
                    continue
                for far in about:
                    cut = np.flatnonzero(
                        (low_x >= x0 - far) & (high_x <= x0 + side + far)
                        & (low_y >= y0 - far) & (high_y <= y0 + side + far)
                    )
                    of_cut = np.full(len(keep), np.nan)
                    of_cut[cut] = factors(bed, keep[cut])
                    by = np.abs(of_cut[within] / whole[within] - 1.0)
                    k = int(np.argmax(by))
                    rows.append(
                        dict(
                            side=side, x=round(float(x0), 4), y=round(float(y0), 4), about=far,
                            pieces=int(within.sum()), others=int((by > 1e-12).sum()),
                            by=float(by[k]), over_1=int((by > 0.01).sum()),
                            at=[float(x[within][k]), float(y[within][k])],
                            feet=int(sum((bed["x"][bed["feet"]] > x0 - far) & (bed["x"][bed["feet"]] < x0 + side + far) & (bed["y"][bed["feet"]] > y0 - far) & (bed["y"][bed["feet"]] < y0 + side + far))),
                        )
                    )
    return rows, dict(pieces=len(keep), feet=len(bed["feet"]), box=box)


def summary(rows, of):
    text = []
    for side in sorted({r["side"] for r in rows}, reverse=True):
        for far in sorted({r["about"] for r in rows}):
            some = [r for r in rows if r["side"] == side and r["about"] == far]
            other = [r for r in some if r["others"]]
            most = max(other, key=lambda r: r["by"], default=None)
            text.append(
                f"   {of}: squares of {side} mm with {far} mm about them: {len(other)} of {len(some)} have a piece "
                f"with another factor ({sum(r['others'] for r in other)} of {sum(r['pieces'] for r in some)} pieces, "
                f"{sum(r['over_1'] for r in other)} by more than 1 %)"
                + (f", by {100 * most['by']:.2g} % at the most, at ({most['at'][0]:.3f}, {most['at'][1]:.3f})" if most else "")
            )
    return "\n".join(text)


if __name__ == "__main__":
    DONE = f.HERE + "/part3.json"
    done = json.load(open(DONE)) if os.path.exists(DONE) else {}
    for name in sys.argv[1:]:
        if name in done or not os.path.exists(f"{f.OUT}/{name}.pkl"):
            continue
        start = time.time()
        rows, what = trial(name)
        done[name] = dict(rows=rows, **what)
        json.dump(done, open(DONE, "w"))
        print(f"{name}: {what['pieces']} pieces, {what['feet']} feet ({time.time() - start:.0f} s)")
        print(summary(rows, name), flush=True)
