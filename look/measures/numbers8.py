"""The scattering of a picture with a few of the older groups of numbers, quick to compute."""
import json, sys, warnings
from pathlib import Path
import numpy as np
warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parent / "probe")]
from scatter8 import GROUPS, scatter, targets8  # noqa: E402

OLD = ("thread", "lines", "power", "axes", "alike", "beside wide", "in wide")


def numbers8(raw, reference, barred=None):
    from axes import axes
    from beside import FAR, beside
    from cores import cores
    from numbers5 import LINES, THREAD
    from shoulders import shoulders
    from spec2 import spec
    from threads import threads
    from uneven import at_the_tissue
    from wriggle import wriggle

    v, _ = scatter(at_the_tissue(raw, reference).astype(float) / 255.0, barred)
    out = {g: v[s].tolist() for g, s in GROUPS.items()}
    ring, way = spec(raw, barred); c, s, shares, _ = axes(raw, barred); b = beside(raw, barred)
    w, _ = shoulders(raw, barred, 24.0); k = cores(raw, barred); t, l = threads(raw, barred), wriggle(raw, barred)
    out.update({"thread": [float(t[n]) for n in THREAD], "lines": [float(l[n]) for n in LINES], "power": [*map(float, ring), *map(float, way)], "axes": [c, s, *shares],
                "alike": [float(b[q, f]) for q in ("along", "beside") for f in FAR], "beside wide": [float(x) for x in w], "in wide": [*(float(q[1]) for q in k[:5]), *(float(q[3]) for q in k[:5])]})
    return out


def targets_8():
    from numbers7 import targets7
    mean7, sd7, _ = targets7()
    names, mean, sd = targets8()
    m = {g: mean[s] for g, s in GROUPS.items()}; d = {g: sd[s] for g, s in GROUPS.items()}
    for g in OLD:
        m[g], d[g] = mean7[g], sd7[g]
    return m, d, [*GROUPS, *OLD]


if __name__ == "__main__":
    from make_tiles import grey
    from uneven import reference
    m, d, groups = targets_8()
    out = {}
    for given in sys.argv[1:]:
        n, path = given.split("=", 1)
        v = numbers8(grey(path), reference)
        out[n] = [np.sqrt(np.nanmean(np.clip((np.array(v[g], float) - m[g]) / d[g], -8, 8) ** 2)) for g in groups]
    print(f"{'':16s}" + "".join(f"{n[-9:]:>10s}" for n in out))
    for k, g in enumerate(groups):
        print(f"{g:16s}" + "".join(f"{out[n][k]:10.2f}" for n in out))
    print(f"{'mean':16s}" + "".join(f"{np.mean(out[n]):10.2f}" for n in out))
