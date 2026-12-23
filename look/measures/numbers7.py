"""The numbers of a picture with the wider vessels by their distance from the rim, near it and far
from it, what leaves a wide vessel, and how the wider vessels run."""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parent / "probe")]
PRINTS = ("sacconi", "singer", "terheyden", "zheng")
LEAST = {
    "wide near": [0.30] * 4 + [0.25] * 4 + [0.20] * 4,
    "wide far": [0.35] * 4 + [0.35] * 4 + [0.30] * 4,
    "twigs": [0.5, 0.35, 0.2, 0.6, 0.4, 0.2, 0.6, 0.4, 0.2, 0.2, 0.15, 0.10, 0.12, 0.05, 0.03],
    "wide run": [1.5, 2.5, 4.5, 7.0, 2.0],
}


def newest(raw, barred=None):
    import wide_by_ring
    import wide_far
    from twigs import twigs
    from wave_of_wide import run

    near, far = wide_by_ring.rings(raw, barred), wide_far.rings(raw, barred)
    crests, pieces, _ = twigs(raw, barred)
    w = run(raw, barred)
    return {
        "wide near": [near[5 * k + j] for k in range(3) for j in range(4)],
        "wide far": [float(v) for v in far],
        "twigs": [*map(float, crests), *map(float, pieces)],
        "wide run": [float(v) for v in w[:5]],
    }


def numbers7(raw, reference, barred=None):
    from numbers6 import numbers6

    out = numbers6(raw, reference, barred)
    out.update(newest(raw, barred))
    return out


def targets7():
    keep = HERE / "targets7.json"
    if not keep.exists():
        from make_tiles import grey
        from texture import PICTURES

        d = json.loads((HERE / "targets6.json").read_text())
        rows = {n: newest(grey(str(PICTURES[n][0])), PICTURES[n][1]) for n in PRINTS}
        for g in LEAST:
            v = np.array([rows[n][g] for n in PRINTS], float)
            d["mean"][g] = np.nanmean(v, axis=0).tolist()
            d["sd"][g] = np.maximum(np.nanstd(v, axis=0, ddof=1), LEAST[g]).tolist()
            print(g, np.round(d["mean"][g], 2).tolist())
        d["groups"] = [*d["groups"], *LEAST]
        keep.write_text(json.dumps(d))
    d = json.loads(keep.read_text())
    return {k: np.array(v) for k, v in d["mean"].items()}, {k: np.array(v) for k, v in d["sd"].items()}, d["groups"]


if __name__ == "__main__":
    mean, sd, groups = targets7()
    from make_tiles import grey
    from uneven import reference

    names = [g for g in groups if g != "zone"]
    out = {}
    for given in sys.argv[1:]:
        n, path = given.split("=", 1)
        v = numbers7(grey(path), reference)
        out[n] = [np.sqrt(np.nanmean(np.clip((np.array(v[g], float) - mean[g]) / sd[g], -8, 8) ** 2)) for g in names]
    print(f"{'':16s}" + "".join(f"{n[-9:]:>10s}" for n in out))
    for k, g in enumerate(names):
        print(f"{g:16s}" + "".join(f"{out[n][k]:10.2f}" for n in out))
    print(f"{'mean':16s}" + "".join(f"{np.mean(out[n]):10.2f}" for n in out))
