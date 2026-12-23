"""numbers10 with how the grain of the dark centre lies in it (grey by the distance from the edge) and its waves."""
import json, sys, warnings
from pathlib import Path
import numpy as np
warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parent / "probe")]
from numbers10 import numbers10, targets_10  # noqa: E402


def newest(path_or_raw):
    import inside
    from PIL import Image
    if isinstance(path_or_raw, (str, Path)):
        path = str(path_or_raw)
    else:
        import os, tempfile
        fd, path = tempfile.mkstemp(suffix=".png", dir=str(HERE / "x2")); os.close(fd); Image.fromarray(path_or_raw).save(path)
    try:
        r, s, flat, gaps = inside.inside(path)
    finally:
        if not isinstance(path_or_raw, (str, Path)):
            Path(path).unlink()
    return {"inside": [v[0] for v in r[:7]], "inside black": [r[0][1], r[2][1], r[4][1], r[6][1]], "waves": s[:5]}


def numbers11(raw, reference):
    out = numbers10(raw, reference)
    out.update({k: [float(x) for x in v] for k, v in newest(raw).items()})
    return out


def targets_11():
    keep = HERE / "targets11.json"
    if not keep.exists():
        R = HERE.parent.parent
        v = [newest(R / p) for p in ("look10_reader_kit/real/real_1.png", "look10_reader_kit/real/real_2.png", "controls_19/zheng.png", "controls_19/terheyden.png")]
        least = {"inside": 3.0, "inside black": 0.08, "waves": 0.03}
        keep.write_text(json.dumps({g: {"mean": np.mean([x[g] for x in v], axis=0).tolist(), "sd": np.maximum(np.std([x[g] for x in v], axis=0, ddof=1), least[g]).tolist()} for g in v[0]}))
    t = json.loads(keep.read_text())
    m, d, groups = targets_10()
    for g in t:
        m[g], d[g] = np.array(t[g]["mean"]), np.array(t[g]["sd"])
    return m, d, [*groups, *t]


if __name__ == "__main__":
    from make_tiles import grey
    from uneven import reference
    m, d, groups = targets_11(); out = {}
    for given in sys.argv[1:]:
        n, path = given.split("=", 1); v = numbers11(grey(path), reference)
        out[n] = {g: (np.array(v[g], float) - m[g]) / d[g] for g in groups}
    print(f"{'':16s}" + "".join(f"{n[-9:]:>10s}" for n in out))
    for g in groups:
        print(f"{g:16s}" + "".join(f"{np.sqrt(np.nanmean(np.clip(z[g], -8, 8) ** 2)):10.2f}" for z in out.values()))
    print(f"{'mean':16s}" + "".join(f"{np.mean([np.sqrt(np.nanmean(np.clip(z[g], -8, 8) ** 2)) for g in groups]):10.2f}" for z in out.values()))
