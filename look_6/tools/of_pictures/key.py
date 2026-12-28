"""key.py NAME=GLOB[,GLOB] ... : one table of what the other tools measure, for deep pictures: the mean of the four published ones, the spread between them, and how many spreads every version lies away from their mean. A guide for what to give to readers next, no judge of a version."""
import glob, os, sys, types
from multiprocessing import Pool
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
REAL = [f"{HERE}/../../real/deep/{n}.png" for n in ("sacconi", "singer", "terheyden", "zheng")]


def of(name):
    m = types.ModuleType(name); m.__file__ = f"{HERE}/{name}.py"; src = open(m.__file__).read(); exec(compile(src.split("\nsets = []")[0].split("\nif __name__")[0], m.__file__, "exec"), m.__dict__); return m


T = {n: of(n) for n in ("shape", "even", "holes", "bias", "rim_profile", "stars")}
KEEP = {"even": ["cv_0", "cv_0.1", "cv_0.2", "cv_0.35", "cv_0.5", "cv_0.75", "cv_1.0", "p95_0.2", "p95_0.5", "p95_1.0", "patch_5", "patch_10", "patch_20", "dir_0.04", "dir_0.08", "dir_0.15", "dir_0.3", "between_lines_cv", "along_a_line_cv", "ridge_p90_p50", "ridge_p50_p10", "bright_piece_1.5", "bright_piece_2.0", "bright_share_2.0"],
        "holes": ["bright mm/mm2 0.0", "bright mm/mm2 0.1", "bright mm/mm2 0.2", "bright mm/mm2 0.3", "bright mm/mm2 0.45", "bright mm/mm2 0.6", "bright mm/mm2 0.8", "very mm/mm2 0.1", "very mm/mm2 0.3", "very mm/mm2 0.8"],
        "bias": ["to_the_rim_0.05", "to_the_rim_0.1", "to_the_rim_0.2", "to_the_rim_0.35", "to_the_rim_0.5", "to_the_rim_0.8"],
        "shape": ["mm in mm2", "ends in mm2", "junctions in mm2", "rings in mm2", "piece um", "turn 40um deg", "turn 80um deg", "curl (1) wiggle (-1)", "rim ends in mm2", "rim junctions in mm2", "rim rings in mm2", "rim piece um", "far ends in mm2", "far junctions in mm2", "far rings in mm2"],
        "stars": ["score_sd", "score_p99", "places>0.3", "places>0.4", "best", "third", "sixth", "sectors_of_12", "lines_at_80um", "lines_at_150um", "middle_bright"]}


def everything(p):
    r = {}
    for n in ("shape", "even", "holes", "bias", "stars"):
        q = T[n].measure(p); r.update({f"{n}: {k}": q[k] for k in KEEP[n]})
    m = T["rim_profile"].measure(p); B = T["rim_profile"].B
    for i, w in ((0, "mean"), (1, "q25"), (3, "q90"), (4, "black")):
        for j in range(2, 11): r[f"edge: {w} at {B[j]:.2f}"] = m[j, i]
    return r


if __name__ == "__main__":
    sets = [("published", REAL)]
    for a in sys.argv[1:]:
        n, g = a.split("="); sets.append((n, sorted(q for h in g.split(",") for q in glob.glob(h))))
    flat = [p for _, v in sets for p in v]
    with Pool(int(os.environ.get("JOBS", 4))) as pool: got = pool.map(everything, flat, chunksize=1)
    at = 0; by = []
    for n, v in sets: by.append((n, {k: np.array([g[k] for g in got[at:at + len(v)]]) for k in got[0]})); at += len(v)
    real = by[0][1]; print(f"{'':30s}{'published':>10s}{'spread':>8s}" + "".join(f"{n[:9]:>10s}" for n, _ in by[1:]) + "   (spreads away)")
    tot = {n: [] for n, _ in by[1:]}
    for k, v in real.items():
        sd = max(v.std(ddof=1), 0.04 * abs(v.mean()), 0.01); z = {n: (s[k].mean() - v.mean()) / sd for n, s in by[1:]}
        for n in z: tot[n].append(np.clip(z[n], -4, 4) ** 2)
        print(f"{k:30s}{v.mean():10.3f}{sd:8.3f}" + "".join(f"{z[n]:10.1f}" for n in z))
    print(f"{'root mean square':48s}" + "".join(f"{np.sqrt(np.mean(tot[n])):10.2f}" for n in tot))
