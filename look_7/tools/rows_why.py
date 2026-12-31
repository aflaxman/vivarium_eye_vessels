"""rows_why.py EYES : which part of the camera makes the bright specks and stripes of the upper dark middle and the streaks on wide vessels; one nominal scan an eye."""
import os, sys, json
S = "SCRATCH"; sys.path[:0] = [S + "/tools_real"]; os.environ.setdefault("TREE", "/dev/shm/d/tree_k")
import numpy as np
from multiprocessing import Pool
from PIL import Image
import fit9, scanlines, wide_grain
SETS = {"as it is": {}, "speckle 0": {"speckle_cv": 0.02}, "corr .3": {"speckle_corr": 0.3}, "corr 0": {"speckle_corr": 0.0}, "even off": {"speckle_even": (1.0, 1.0)}, "noise .004": {"noise.0.scale": 0.004}, "skew 0": {"noise.0.skew": 0.0}, "skew .25": {"noise.0.skew": 0.25}, "rows all off": {"display.row_offset_removal": 1.0}, "motion 0": {"MOTION": 0.0}, "smooth .7": {"smooth_px": 0.7}}
KEYS = ["rows: spread of the shift, px", "rows/cols: spread", "middle: spread of row means / lines", "middle: spread of col means / lines", "middle: rows / cols", "middle: darkest row / median row", "middle: along 1", "middle: across 1", "middle: along 4", "middle: grey / lines", "middle: sd / lines", "middle: specks over 0.45 a mm2", "middle: 99th / 50th", "middle: skew"]


def one(eye):
    E = fit9.Eye("/dev/shm/d/unseen4/F/pk_*.pkl", eye, "plex_3mm_export"); out = {}; nominal = fit9.P.Acquisition
    for n, change in SETS.items():
        change = dict(change); m = change.pop("MOTION", None)
        if m is not None: fit9.P.Acquisition = lambda: nominal(motion=m)
        try: im = E.draw(change, keep=n == "as it is")
        finally: fit9.P.Acquisition = nominal
        f = f"/dev/shm/d/fit/why_{eye}.png"; Image.fromarray(im["superficial"]).save(f); out[n] = {**scanlines.one(f), **{"wide " + k: float(v) for k, v in wide_grain.of(f).items()}}; os.remove(f)
    return out


if __name__ == "__main__":
    eyes = [int(e) for e in sys.argv[1].split(",")]
    with Pool(int(os.environ.get("JOBS", 2)), initializer=os.setsid) as p: got = p.map(one, eyes, chunksize=1)
    real = json.load(open("/dev/shm/d/c11/looks/scanlines_up.json"))["real"]; import glob; w = [wide_grain.of(f) for f in sorted(glob.glob(S + "/real/aroma_open/*_superficial.png"))]
    med = {k: np.nanmedian([r.get(k, np.nan) for r in real.values()]) for k in KEYS}; keys = KEYS + ["wide " + k for k in ("spread", "like x1", "like y1", "p1", "p99", "at 255")]; med.update({"wide " + k: np.nanmedian([q[k] for q in w]) for k in ("spread", "like x1", "like y1", "p1", "p99", "at 255")})
    print(f"{'':38s}{'real':>9s}" + "".join(f"{n:>13s}" for n in SETS))
    for k in keys: print(f"{k:38s}{med[k]:9.3f}" + "".join(f"{np.nanmedian([g[n].get(k, np.nan) for g in got]):13.3f}" for n in SETS))
