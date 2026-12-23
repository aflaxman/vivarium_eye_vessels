"""The numbers of a picture for the search on the filled trees: those of the third, how far the tissue
lies from a branch, how lines lie to wide vessels and how long they keep a direction, and the grain of
the dark centre by more of its correlation."""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "probe"))
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
PRINTS = ("sacconi", "singer", "terheyden", "zheng", "kawai")


def newer(raw, barred=None):
    from grain import grain
    from supply import supply
    from turning import turning

    t = turning(raw, barred)
    v, z = grain(raw)
    return {
        "supply": supply(raw, barred),
        "turning": [t[k] for k in ("C120", "C200", "C300", "round 14-30", "round 30-60", "along 4-8", "along 8-14", "along 14-24")],
        "grain 2": [*v[:8], *v[8:12], v[13], float((z == 0).mean()), float(z.std() / max(z.mean(), 1e-6)),
                    float(((z - z.mean()) ** 3).mean() / max(z.std(), 1e-6) ** 3)],
    }


def numbers4(raw, reference, barred=None):
    from numbers3 import numbers3

    out = numbers3(raw, reference, barred)
    out.update(newer(raw, barred))
    return out


def targets4():
    keep = HERE / "targets4.json"
    if not keep.exists():
        from make_tiles import grey
        from texture import PICTURES

        d = json.loads((HERE / "targets3.json").read_text())
        rows = {n: newer(grey(str(PICTURES[n][0])), PICTURES[n][1]) for n in PRINTS}
        for g in ("supply", "turning", "grain 2"):
            v = np.array([rows[n][g] for n in PRINTS if not (g == "grain 2" and n == "kawai")])
            d["mean"][g] = v.mean(axis=0).tolist()
            least = {"supply": 0.05 * np.abs(v.mean(axis=0)), "turning": 0.03, "grain 2": 0.03}[g]
            d["sd"][g] = np.maximum(v.std(axis=0, ddof=1), least).tolist()
            print(g, np.round(v, 2).tolist())
        d["groups"] = [*d["groups"], "supply", "turning", "grain 2"]
        keep.write_text(json.dumps(d))
    d = json.loads(keep.read_text())
    return {k: np.array(v) for k, v in d["mean"].items()}, {k: np.array(v) for k, v in d["sd"].items()}, d["groups"]


if __name__ == "__main__":
    mean, sd, groups = targets4()
    from make_tiles import grey
    from uneven import reference

    print(f"{'':12s}" + "".join(f"{g[:4] + g[-5:]:>10s}" for g in groups) + f"{'mean':>8s}")
    for given in sys.argv[1:]:
        n, path = given.split("=", 1)
        v = numbers4(grey(path), reference)
        r = [np.sqrt(np.nanmean(np.clip((np.array(v[g], float) - mean[g]) / sd[g], -8, 8) ** 2)) for g in groups]
        print(f"{n:12s}" + "".join(f"{x:10.2f}" for x in r) + f"{np.mean([x for x, g in zip(r, groups) if g != 'zone']):8.2f}")
