"""numbers8 with what lies about the rim, the breaks of the threads, the strands and the streams; targets of five prints."""
import json, sys, warnings
from pathlib import Path
import numpy as np
warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parent / "probe")]
from numbers8 import numbers8, targets_8  # noqa: E402

NEW = {"cells": 2, "strand": 6, "stream": 6, "far alike": 2, "holes": 4, "rim grey": 7, "rim along": 5, "rim holes": 3, "grain": 5}
LEAST = {"cells": [0.12, 0.025], "strand": [0.012, 0.012, 0.03, 0.03, 0.03, 0.03], "stream": [0.012, 0.015, 0.018, 0.012, 0.015, 0.018],
         "far alike": [0.02, 0.012], "holes": [0.06, 0.08, 0.10, 1.0], "rim grey": [4.0] * 7, "rim along": [0.08] * 5, "rim holes": [0.15, 0.2, 2.0], "grain": [3.0, 2.0, 0.05, 0.05, 0.05]}


def newer(path_or_raw):
    import barbs, by_rim, centre_stats, holes, streams, strand_spread
    from PIL import Image
    if isinstance(path_or_raw, (str, Path)):
        path = str(path_or_raw)
    else:
        import os, tempfile
        fd, path = tempfile.mkstemp(suffix=".png", dir=str(HERE / "x2")); os.close(fd)
        Image.fromarray(path_or_raw).save(path)
    try:
        o, k, e, s = holes.holes(path)
        size, m, sds, joints, long = strand_spread.strands(path)
        ok = size >= 35; w = size[ok]
        mu = np.average(m[ok], weights=w); b = np.sqrt(np.average((m[ok] - mu) ** 2, weights=w)) / mu; a = np.sqrt(np.average(sds[ok] ** 2, weights=w)) / mu
        st = streams.streams(path); al = barbs.read(path)[1]
        rim = by_rim.rim(path)[1]
        gr = centre_stats.grain(path)
        return {"cells": [np.log(k), s], "strand": [b, a, np.log(joints / 450), np.log(long / 24), np.log(np.average(size, weights=size) / 35), np.log(mu / 100)],
                "stream": [st[4.0][2], st[7.0][2], st[11.0][2], st[4.0][4], st[7.0][4], st[11.0][4]], "far alike": [al[1], al[3]],
                "holes": [np.log(o[0][1]), np.log(o[0][2]), np.log(max(o[0][3], 1)), o[0][6]], "rim grey": rim[0][:7].tolist(), "rim along": rim[3][1:6].tolist(),
                "rim holes": [np.log(max(o[1][2], 5)), np.log(max(o[1][3], 5)), o[1][6]], "grain": [gr[0], gr[1], gr[2], gr[5][0], gr[6][0]]}
    finally:
        if not isinstance(path_or_raw, (str, Path)):
            Path(path).unlink()


def numbers10(raw, reference):
    out = numbers8(raw, reference)
    out.update({k: [float(x) for x in v] for k, v in newer(raw).items()})
    return out


def targets_10():
    keep = HERE / "targets10.json"
    if not keep.exists():
        R = HERE.parent.parent
        v = [newer(R / p) for p in ("look10_reader_kit/real/real_1.png", "look10_reader_kit/real/real_2.png", "controls_19/zheng.png", "controls_19/kawai_234um_scale.png", "controls_19/terheyden.png")]
        keep.write_text(json.dumps({g: {"mean": np.mean([x[g] for x in v], axis=0).tolist(), "sd": np.maximum(np.std([x[g] for x in v], axis=0, ddof=1), LEAST[g]).tolist()} for g in NEW}))
    t = json.loads(keep.read_text())
    m, d, groups = targets_8()
    for g in NEW:
        m[g], d[g] = np.array(t[g]["mean"]), np.array(t[g]["sd"])
    return m, d, [*groups, *NEW]


if __name__ == "__main__":
    from make_tiles import grey
    from uneven import reference
    m, d, groups = targets_10()
    detail = "detail" in sys.argv
    out = {}
    for given in [a for a in sys.argv[1:] if a != "detail"]:
        n, path = given.split("=", 1)
        v = numbers10(grey(path), reference)
        out[n] = {g: (np.array(v[g], float) - m[g]) / d[g] for g in groups}
    print(f"{'':16s}" + "".join(f"{n[-9:]:>10s}" for n in out))
    for g in groups:
        print(f"{g:16s}" + "".join(f"{np.sqrt(np.nanmean(np.clip(z[g], -8, 8) ** 2)):10.2f}" for z in out.values()))
        if detail and g in NEW:
            for k in range(NEW[g]):
                print(f"   {g} {k}  ".ljust(16) + "".join(f"{z[g][k]:+10.1f}" for z in out.values()) + f"      ({m[g][k]:.3f} +- {d[g][k]:.3f})")
    print(f"{'mean':16s}" + "".join(f"{np.mean([np.sqrt(np.nanmean(np.clip(z[g], -8, 8) ** 2)) for g in groups]):10.2f}" for z in out.values()))
