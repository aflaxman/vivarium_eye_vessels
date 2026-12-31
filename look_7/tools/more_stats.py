"""more_stats.py PATTERN OUT.npz [PATTERN OUT.npz ...] : numbers of deep pictures that all_stats.py lacks, in the same form (files, names, v): "ring": black share and mean grey of the dark middle by the way in from its outline and just outside it (ground_rings.py); "hist": share of the pixels in steps of grey, outside the dark middle and inside it (greys_qq.py); "curl": how the clear lines bend and how dark it is beside them (curls.py). env JOBS."""
import glob, os, sys, warnings; warnings.filterwarnings("ignore")
import numpy as np
S = "SCRATCH"; sys.path[:0] = [S + "/tools_real"]
from multiprocessing import Pool
from PIL import Image
from scipy import ndimage as nd
import curls, shape
RINGS = ((-60, -30), (-30, 0), (0, 30), (30, 60), (60, 100), (100, 150), (150, 220), (220, 300), (300, 900)); FIELD = [0, 1, 4, 11, 24, 48, 84, 136, 204, 256]; MIDDLE = [0, 1, 4, 11, 24, 48, 84, 256]
WANT = ("turn 60", "over 60 in 60", "over 90 in 120", "beside over on", "in pieces > 200 um %")


def one(f):
    b = np.asarray(Image.open(f).convert("L")); k, _ = shape.ridges(nd.gaussian_filter(nd.zoom(b.astype(float), shape.UP, order=3, mode="nearest"), 0.6)); m = shape.middle_of(k); q = (nd.distance_transform_edt(m) - nd.distance_transform_edt(~m))[::shape.UP, ::shape.UP] * shape.UM; o = {}
    for lo, hi in RINGS: z = b[(q > lo) & (q <= hi)].astype(float); o[f"ring black {lo}"] = (z <= 2).mean() if len(z) > 60 else np.nan; o[f"ring mean {lo}"] = z.mean() if len(z) > 60 else np.nan
    for tag, z, E in (("field", b[q < -100], FIELD), ("middle", b[q > 60], MIDDLE)):
        for lo, hi in zip(E[:-1], E[1:]): o[f"hist {tag} {lo}"] = ((z >= lo) & (z < hi)).mean() if len(z) > 300 else np.nan
    try: c = curls.one(f)
    except Exception: c = {}
    for tag in ("all", "strong", "weak"):
        for w in WANT: o[f"curl {w} {tag}"] = float(c.get(f"{w} {tag}", np.nan))
    return o


if __name__ == "__main__":
    with Pool(int(os.environ.get("JOBS", 4)), initializer=os.setsid) as pool:
        for p, out in zip(sys.argv[1::2], sys.argv[2::2]):
            files = sorted(glob.glob(p)); r = pool.map(one, files, chunksize=2); names = list(r[0]); np.savez(out, files=np.array(files), names=np.array(names), v=np.array([[o.get(k, np.nan) for k in names] for o in r])); print(out, len(files), "pictures", len(names), "numbers", flush=True)
