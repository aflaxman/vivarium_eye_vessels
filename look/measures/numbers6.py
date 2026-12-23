"""The numbers of a picture with what the fourth test of whole pictures showed to be missing: the
power by frequency and direction, the axis that the threads favour, how alike neighbouring threads
run, the grey beside and inside vessels by their width."""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parent / "probe")]
PRINTS = ("sacconi", "singer", "terheyden", "zheng")
LEAST = {
    "power": [0.35, 0.5, 0.9, 0.8, 0.5, 0.35, 0.25, 0.15, 0.13, 0.05, *([1.5] * 4), *([1.5] * 4)],
    "axes": [0.02, 0.03, 0.009, 0.008, 0.012, 0.012],
    "alike": [0.012, 0.012, 0.008, 0.006, 0.006, 0.006, 0.005, 0.02, 0.010, 0.008, 0.006, 0.006, 0.005, 0.005],
    "beside wide": [2.5, 2.0, 2.0, 2.0, 1.5, 2.0, 2.5, 3.0, 3.0, 2.5, 2.0, 2.0, 2.0, 2.0, 2.0, 2.0],
    "in wide": [3.0, 3.0, 3.0, 4.0, 5.0, 0.02, 0.05, 0.08, 0.1, 0.1],
}


def last(raw, barred=None):
    from axes import axes
    from beside import FAR, beside
    from cores import cores
    from shoulders import shoulders
    from spec2 import spec

    ring, way = spec(raw, barred)
    c, s, shares, _ = axes(raw, barred)
    b = beside(raw, barred)
    v, _ = shoulders(raw, barred, 24.0)
    k = cores(raw, barred)
    return {
        "power": [*map(float, ring), *map(float, way)],
        "axes": [c, s, *shares],
        "alike": [float(b[w, f]) for w in ("along", "beside") for f in FAR],
        "beside wide": [float(x) for x in v],
        "in wide": [*(float(q[1]) for q in k[:5]), *(float(q[3]) for q in k[:5])],
    }


def numbers6(raw, reference, barred=None):
    from numbers5 import numbers5

    out = numbers5(raw, reference, barred)
    out.update(last(raw, barred))
    return out


def targets6():
    keep = HERE / "targets6.json"
    if not keep.exists():
        from make_tiles import grey
        from texture import PICTURES

        d = json.loads((HERE / "targets5.json").read_text())
        rows = {n: last(grey(str(PICTURES[n][0])), PICTURES[n][1]) for n in PRINTS}
        for g in LEAST:
            # the inside of the wide vessels of one print was changed by its article
            use = [n for n in PRINTS if not (g in ("in wide", "beside wide") and n == "zheng")]
            v = np.array([rows[n][g] for n in use], float)
            d["mean"][g] = np.nanmean(v, axis=0).tolist()
            d["sd"][g] = np.maximum(np.nanstd(v, axis=0, ddof=1), LEAST[g]).tolist()
            print(g, np.round(d["mean"][g], 3).tolist())
        d["groups"] = [*d["groups"], *LEAST]
        keep.write_text(json.dumps(d))
    d = json.loads(keep.read_text())
    return {k: np.array(v) for k, v in d["mean"].items()}, {k: np.array(v) for k, v in d["sd"].items()}, d["groups"]


if __name__ == "__main__":
    mean, sd, groups = targets6()
    from make_tiles import grey
    from uneven import reference

    short = {"fine-fine much": "ff much", "fine-fine same": "ff same", "wide-wide much": "ww much", "wide-wide same": "ww same", "wide-fine much": "wf much", "wide-fine same": "wf same", "correlation": "corr", "raw greys": "raw", "centre seen": "c.seen", "centre grain": "c.grain", "open net": "open", "turning": "turn", "belt out": "b.out", "beside wide": "b.wide", "in wide": "i.wide"}
    print(f"{'':10s}" + "".join(f"{short.get(g, g)[:6]:>7s}" for g in groups) + f"{'mean':>7s}")
    for given in sys.argv[1:]:
        n, path = given.split("=", 1)
        v = numbers6(grey(path), reference)
        r = [np.sqrt(np.nanmean(np.clip((np.array(v[g], float) - mean[g]) / sd[g], -8, 8) ** 2)) for g in groups]
        print(f"{n:10s}" + "".join(f"{x:7.2f}" for x in r) + f"{np.mean([x for x, g in zip(r, groups) if g != 'zone']):7.2f}", flush=True)
