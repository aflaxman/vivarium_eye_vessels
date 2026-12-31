"""rows_why2.py EYES : as rows_why.py, other changes, and with measures that the last fit had (upper layer)."""
import os, sys, json, glob
S = "SCRATCH"; sys.path[:0] = [S + "/tools_real"]; os.environ.setdefault("TREE", "/dev/shm/d/tree_k")
import numpy as np
from multiprocessing import Pool
from PIL import Image
import fit9, scanlines, wide_grain, shape
S0 = {"noise.0.skew": 0.25}
SETS = {"as it is": {}, "skew .25": S0, "rem 0": {**S0, "display.row_offset_removal": 0.0}, "rem .4": {**S0, "display.row_offset_removal": 0.4}, "rem .6": {**S0, "display.row_offset_removal": 0.6}, "over 300": {**S0, "display.row_offset_over_um": 300.0}, "over 300 .6": {**S0, "display.row_offset_over_um": 300.0, "display.row_offset_removal": 0.6}, "over 900": {**S0, "display.row_offset_over_um": 900.0}, "corr .3": {**S0, "speckle_corr": 0.3}, "corr .3 rem .5": {**S0, "speckle_corr": 0.3, "display.row_offset_removal": 0.5}, "corr .5 rem .5": {**S0, "speckle_corr": 0.5, "display.row_offset_removal": 0.5}}
MINE = ["rows: spread of the shift, px", "rows/cols: spread", "middle: spread of row means / lines", "middle: spread of col means / lines", "middle: rows / cols", "middle: darkest row / median row", "middle: along 1", "middle: across 1", "middle: along 4", "middle: sd / lines", "middle: specks over 0.45 a mm2", "middle: skew"]
WIDE = ["spread", "like x1", "like y1", "p1", "p99"]; FIT = ["rows_low", "rows_high", "power_0.10", "power_0.20", "power_0.30", "power_0.40", "power_x_over_y_0.30", "power_x_over_y_0.40", "grain_net_x1", "grain_net_x2", "grain_net_y1", "grain_net_y2", "fine_x", "fine_y", "fine_xy", "beads", "ends_per_mm_far", "piece_mean_far", "black_share_far", "patch_spread_100"]


def one(eye):
    E = fit9.Eye("/dev/shm/d/unseen4/F/pk_*.pkl", eye, "plex_3mm_export"); out = {}
    for n, change in SETS.items():
        im = E.draw(dict(change), keep=n == "as it is"); f = f"/dev/shm/d/fit/why_{eye}.png"; Image.fromarray(im["superficial"]).save(f); out[n] = {**scanlines.one(f), **{"wide " + k: float(v) for k, v in wide_grain.of(f).items()}, **shape.measure(f)}; os.remove(f)
    return out


if __name__ == "__main__":
    eyes = [int(e) for e in sys.argv[1].split(",")]
    with Pool(int(os.environ.get("JOBS", 2)), initializer=os.setsid) as p: got = p.map(one, eyes, chunksize=1)
    A = json.load(open("/dev/shm/d/c11/looks/scanlines_up.json"))["real"].values(); B = json.load(open("/dev/shm/d/real/real_up.json"))["real"].values(); C = [wide_grain.of(f) for f in sorted(glob.glob(S + "/real/aroma_open/*_superficial.png"))]; C = [{"wide " + k: v for k, v in q.items()} for q in C]
    print(f"{'':38s}{'real':>9s}{'sd':>8s}" + "".join(f"{n:>15s}" for n in SETS))
    for keys, fam in ((MINE, A), (["wide " + k for k in WIDE], C), (FIT, B)):
        for k in keys:
            v = np.array([q.get(k, np.nan) for q in fam], float); v = v[np.isfinite(v)]; m = np.median(v); s = max((np.percentile(v, 75) - np.percentile(v, 25)) / 1.349, 1e-9); line = f"{k:38s}{m:9.3f}{s:8.3f}"
            for n in SETS: x = np.nanmedian([g[n].get(k, np.nan) for g in got]); line += f"{x:9.3f}{(x - m) / s:+5.1f} "
            print(line)
