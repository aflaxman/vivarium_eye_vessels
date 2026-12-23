"""The numbers of a picture for the search on the filled trees with rows beside the dark centre:
those of the fourth, the single thread, the lines at 14 mm per mm2, and the lines about the dark
centre by their distance from its rim (rows) and by their way (ways)."""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "probe"))
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
PRINTS = ("sacconi", "singer", "terheyden", "zheng", "kawai")
THREAD = ("width um q25", "width um q50", "width um q75", "along cv", "low share", "dips/mm", "along r10", "along r20", "along r30", "turn 20", "turn 40", "turn 80", "length um", "lines/mm2")
LINES = ("fork/mm 14", "end/mm 14", "turn40 14", "turn80 14", "line um 14", "between cv 14", "fork/mm 20", "end/mm 20", "between cv 20")
ROWS = ("grey 0-3", "grey 3-6", "grey 6-10", "grey 10-15", "gap q25", "gap q50", "gap q75", "gap q90", "second-first", "lines in 200", "hole q90", "hole q99", "hole max")
WAYS = ("along 0-3", "along 3-6", "along 6-10", "along 10-15", "along 15-25", "bright 4", "bright 8", "bright 15", "cross 4 >0.35", "cross 4 >0.6", "cross 8 >0.35", "cross 8 >0.6", "cross 15 >0.6")
LEAST = {
    "thread": (0.8, 0.8, 0.9, 0.012, 0.010, 0.7, 0.020, 0.022, 0.022, 0.9, 1.3, 2.5, 6.0, 6.0),
    "lines": (0.7, 3.0, 0.8, 3.0, 2.0, 0.012, 0.7, 2.5, 0.014),
    "rows": (5.0, 8.0, 5.0, 7.0, 3.5, 4.0, 5.0, 7.0, 4.0, 0.10, 3.5, 4.0, 7.0),
    "ways": (0.05, 0.11, 0.08, 0.12, 0.08, 0.05, 0.05, 0.06, 6.0, 2.0, 4.0, 1.5, 1.5),
}


def newest(raw, barred=None):
    from rim_rows import rows_of
    from rim_ways import ways_of
    from threads import threads
    from wriggle import wriggle

    t, w, r, y = threads(raw, barred), wriggle(raw, barred), rows_of(raw), ways_of(raw)
    return {
        "thread": [float(t[k]) for k in THREAD],
        "lines": [float(w[k]) for k in LINES],
        "rows": [float(r[k]) for k in ROWS],
        "ways": [float(y[k]) for k in WAYS],
    }


def numbers5(raw, reference, barred=None):
    from numbers4 import numbers4

    out = numbers4(raw, reference, barred)
    out.update(newest(raw, barred))
    return out


def targets5():
    keep = HERE / "targets5.json"
    if not keep.exists():
        from make_tiles import grey
        from texture import PICTURES

        d = json.loads((HERE / "targets4.json").read_text())
        rows = {n: newest(grey(str(PICTURES[n][0])), PICTURES[n][1]) for n in PRINTS if n != "kawai"}
        for g in ("thread", "lines", "rows", "ways"):
            v = np.array([rows[n][g] for n in rows])
            d["mean"][g] = v.mean(axis=0).tolist()
            d["sd"][g] = np.maximum(v.std(axis=0, ddof=1), LEAST[g]).tolist()
            print(g, np.round(v, 2).tolist())
        d["groups"] = [*d["groups"], "thread", "lines", "rows", "ways"]
        keep.write_text(json.dumps(d))
    d = json.loads(keep.read_text())
    return {k: np.array(v) for k, v in d["mean"].items()}, {k: np.array(v) for k, v in d["sd"].items()}, d["groups"]


if __name__ == "__main__":
    mean, sd, groups = targets5()
    from make_tiles import grey
    from uneven import reference

    short = {"fine-fine much": "ff much", "fine-fine same": "ff same", "wide-wide much": "ww much", "wide-wide same": "ww same", "wide-fine much": "wf much", "wide-fine same": "wf same", "correlation": "corr", "raw greys": "raw", "centre seen": "c.seen", "centre grain": "c.grain", "open net": "open", "turning": "turn", "belt out": "b.out"}
    print(f"{'':10s}" + "".join(f"{short.get(g, g)[:7]:>8s}" for g in groups) + f"{'mean':>7s}")
    for given in sys.argv[1:]:
        n, path = given.split("=", 1)
        v = numbers5(grey(path), reference)
        r = [np.sqrt(np.nanmean(np.clip((np.array(v[g], float) - mean[g]) / sd[g], -8, 8) ** 2)) for g in groups]
        print(f"{n:10s}" + "".join(f"{x:8.2f}" for x in r) + f"{np.mean([x for x, g in zip(r, groups) if g != 'zone']):7.2f}")
