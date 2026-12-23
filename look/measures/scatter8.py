"""The scattering of a picture against the four prints, in spreads between pictures.
    python scatter8.py NAME=PICTURE ...      (targets8.json is made once: mean and spread of the prints)"""
import json, sys, warnings
warnings.filterwarnings("ignore")
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parent / "probe")]
import numpy as np
from tell import WAVE, features, load
from uneven import PICTURES
PATCH = 96
PRINTS = ("sacconi", "singer", "terheyden", "zheng")


def scatter(p, barred=None):
    ok = np.ones(p.shape, bool)
    if barred is not None:
        x0, y0, x1, y1 = barred; ok[y0:y1, x0:x1] = False
    f, names = features(p, PATCH, ok)
    return f.mean(axis=0), names


def targets8():
    keep = HERE / "targets8.json"
    if not keep.exists():
        rows = []
        for n in PRINTS:
            v, names = scatter(load(str(PICTURES[n][0])), PICTURES[n][1]); rows.append(v)
        a = np.array(rows)
        least = np.array([0.02] * 5 + [0.006] * 5 + [0.010] * 5 + [0.006] * (len(names) - 15))
        keep.write_text(json.dumps({"names": names, "mean": a.mean(axis=0).tolist(), "sd": np.maximum(a.std(axis=0, ddof=1), least).tolist()}))
    d = json.loads(keep.read_text())
    return d["names"], np.array(d["mean"]), np.array(d["sd"])


GROUPS = {"sc power": slice(0, 5), "sc way": slice(5, 10), "sc uneven": slice(10, 15), "sc two": slice(15, None)}


if __name__ == "__main__":
    names, mean, sd = targets8()
    z = {}
    for g in sys.argv[1:]:
        n, path = g.split("=", 1)
        z[n] = (scatter(load(path))[0] - mean) / sd
    print(f"{'':28s}" + "".join(f"{n[-9:]:>10s}" for n in z))
    for g, s in GROUPS.items():
        print(f"{g:28s}" + "".join(f"{np.sqrt(np.mean(np.clip(v[s], -8, 8) ** 2)):10.2f}" for v in z.values()))
    a = np.array(list(z.values()))
    show = [k for k in range(len(names)) if k < 15 or np.abs(a[:, k]).max() > 2.5]
    for k in show:
        print(f"{names[k]:28s}" + "".join(f"{v[k]:10.1f}" for v in z.values()))
