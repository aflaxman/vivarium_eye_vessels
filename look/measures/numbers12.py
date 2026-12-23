"""numbers11 with how the lines of a picture wander (jitter2), and its spectrum in dB (specmatch) from 0.02 to 0.47 cycles a pixel."""
import json, sys, warnings
from pathlib import Path
import numpy as np
warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parent / "probe")]
from make_tiles import grey  # noqa: E402
from numbers11 import numbers11, targets_11  # noqa: E402
from uneven import at_the_tissue  # noqa: E402
R = HERE.parent.parent
PRINTS = ("look10_reader_kit/real/real_1.png", "look10_reader_kit/real/real_2.png", "controls_19/zheng.png", "controls_19/terheyden.png")


def more(raw, reference):
    from jitter2 import common
    from specmatch import spectrum
    p = at_the_tissue(raw, reference).astype(float)
    a = np.array([common(p, k) for k in (1, 2, 3, 4)])
    f, v = spectrum(p); ok = (f > 0.02) & (f < 0.47); d = 10 * np.log10(v[ok]); d = d[: 2 * (len(d) // 2)].reshape(-1, 2).mean(1)
    return {"lines along": (np.sign(a[:2, 0]) * a[:2, 0] ** 2 * 100).tolist(), "lines across": (np.sign(a[:, 1]) * a[:, 1] ** 2 * 100).tolist(), "spectrum": d.tolist()}


def numbers12(raw, reference):
    out = numbers11(raw, reference); out.update(more(raw, reference)); return out


def targets_12():
    keep = HERE / "targets12.json"
    if not keep.exists():
        reference = grey(str(R / "controls_19" / "terheyden.png")); v = [more(grey(str(R / p)), reference) for p in PRINTS]
        least = {"lines along": 0.25, "lines across": 0.5, "spectrum": 0.35}
        keep.write_text(json.dumps({g: {"mean": np.mean([x[g] for x in v], axis=0).tolist(), "sd": np.maximum(np.std([x[g] for x in v], axis=0, ddof=1), least[g]).tolist()} for g in v[0]}))
    t = json.loads(keep.read_text()); m, d, groups = targets_11()
    for g in t:
        m[g], d[g] = np.array(t[g]["mean"]), np.array(t[g]["sd"])
    return m, d, [*groups, *t]


if __name__ == "__main__":
    reference = grey(str(R / "controls_19" / "terheyden.png")); m, d, groups = targets_12(); out = {}
    for g in sys.argv[1:]:
        n, path = g.split("=", 1); z = numbers12(grey(path), reference)
        out[n] = {k: float(np.sqrt(np.mean(np.clip((np.array(z[k]) - m[k]) / d[k], -8, 8) ** 2))) for k in groups}
    names = list(out); print(f"{'':18s}" + "".join(f"{n[-9:]:>10s}" for n in names))
    for k in groups:
        print(f"{k:18s}" + "".join(f"{out[n][k]:10.2f}" for n in names))
    print(f"{'mean':18s}" + "".join(f"{np.mean(list(out[n].values())):10.2f}" for n in names))
