"""The numbers of a picture for the third search: those of the second, the raw greys of the tissue,
the dark centre as it is seen once the greys of the tissue are matched, its grain, and how combed
the fine lines are."""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "probe"))
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
PRINTS = ("sacconi", "singer", "terheyden", "zheng")


def more(raw: np.ndarray, reference: np.ndarray, barred=None) -> dict[str, list[float]]:
    import belt
    from combed import combed
    from greys2 import at_the_tissue

    zone = belt.zone_of(raw)
    seen = at_the_tissue(raw, reference).astype(float)
    d = ndimage.distance_transform_edt(~zone)
    tissue = d > 25
    if barred is not None:
        x0, y0, x1, y1 = barred
        tissue[y0:y1, x0:x1] = False
    out = {"raw greys": np.quantile(raw[tissue].astype(float), (0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8)).tolist()}
    inner = ndimage.binary_erosion(zone, iterations=4)
    if inner.sum() < 150:
        inner = ndimage.binary_erosion(zone, iterations=2)
    z = seen[inner]
    out["centre seen"] = [float(z.mean()), float(z.std()), *(float(v) for v in np.quantile(z, (0.5, 0.75, 0.9, 0.97)))]
    r = raw.astype(float)
    m = r - r[inner].mean()
    grain = []
    for ax in (1, 0):
        for k in (1, 2, 3):
            both = inner & np.roll(inner, -k, axis=ax)
            grain.append(float((m[both] * np.roll(m, -k, axis=ax)[both]).mean() / r[inner].var()))
    out["centre grain"] = grain
    c = combed(raw, barred)
    out["combed"] = [c[1], c[3], c[4], c[5], c[7], c[8]]
    return out


def numbers3(raw: np.ndarray, reference: np.ndarray, barred=None) -> dict:
    from numbers2 import numbers2

    out = numbers2(raw, reference, barred)
    out.update(more(raw, reference, barred))
    from add_open import open_group

    out["open net"] = open_group(raw, barred)
    return out


def targets3() -> tuple[dict, dict, list[str]]:
    keep = HERE / "targets3.json"
    if not keep.exists():
        from make_tiles import grey
        from texture import PICTURES
        from uneven import reference

        d = json.loads((HERE / "targets.json").read_text())
        rows = [more(grey(str(PICTURES[n][0])), reference, PICTURES[n][1]) for n in PRINTS]
        for g in rows[0]:
            v = np.array([r[g] for r in rows])
            d["mean"][g] = v.mean(axis=0).tolist()
            least = 0.03 if g in ("centre grain",) else 0.10 * np.abs(v.mean(axis=0)) if g != "combed" else 0.03 * np.abs(v.mean(axis=0))
            d["sd"][g] = np.maximum(v.std(axis=0, ddof=1), least).tolist()
            print(g, np.round(v, 2).tolist())
        d["groups"] = [*d["groups"], *rows[0]]
        keep.write_text(json.dumps(d))
    d = json.loads(keep.read_text())
    return {k: np.array(v) for k, v in d["mean"].items()}, {k: np.array(v) for k, v in d["sd"].items()}, d["groups"]


if __name__ == "__main__":
    mean, sd, groups = targets3()
    from make_tiles import grey
    from uneven import reference

    shown = [g for g in groups]
    print(f"{'':16s}" + "".join(f"{g[:9]:>10s}" for g in shown))
    for given in sys.argv[1:]:
        n, path = given.split("=", 1)
        v = numbers3(grey(path), reference)
        print(f"{n:16s}" + "".join(f"{np.sqrt(np.nanmean(np.clip((np.array(v[g], float) - mean[g]) / sd[g], -8, 8) ** 2)):10.2f}" for g in shown))
