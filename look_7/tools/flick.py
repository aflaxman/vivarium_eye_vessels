"""flick.py OUT.npz [NAME=@FOLDER ...] : every number of a version that the camera is fitted to, both layers, as one row: of the pairs of scans (lines by direction, by strength, by the level of the place, spectra of what is there, what repeats, what changes) and of the single scans (islands, how far a line can be followed, greys; the 900 statistics of the deep layer). Without versions: the saved scans, mean and spread -> OUT. env EYES, JOBS, ALL=0 leaves the 900 out."""
import glob, os, sys, warnings
warnings.filterwarnings("ignore"); S = "SCRATCH"; sys.path[:0] = [S + "/tools_real"]
import numpy as np
from multiprocessing import Pool
from PIL import Image
WAYS = ("flat", "slanted", "steep", "all"); LINES = "n var a1 a2 a3 a4 a5 a6 c1 c2 c3 repeats one skew q5 q50 q95".split(); WL = [250, 125, 83, 62, 50, 42, 36, 31, 28, 25, 23, 21]
LEAVE = ("good062", "good074", "good077", "good053", "good068"); PAIRS = (("good062", "good020"), ("good074", "good031"), ("good077", "good036"), ("good053", "good010"), ("good068", "good025"))


def pair(job):
    import noise_level, noise_lines, noise_strength, sn2d
    r = {}
    for slab in ("deep", "superficial"):
        os.environ["SLAB"] = slab; t = slab[:2]; L = noise_lines.one(job)
        for w, row in zip(WAYS, L):
            for n, v in zip(LINES[1:], row[1:]): r[f"{t} lines {w} {n}"] = v
        for i, row in enumerate(noise_strength.one(job)[0]):
            for n, v in zip(("share", None, "var", "a1", "a2", "c1", "c2", "skew", "mean"), row):
                if n: r[f"{t} strength {n} {i}"] = v
        lev, sp = noise_level.one(job)
        for i, row in enumerate(lev):
            for n, v in zip(("share", "mean", "var", "x1", "y1", "skew"), row): r[f"{t} level {n} {i}"] = v
        for i, row in enumerate(sp): r[f"{t} specks other {i}"] = row[2]
    sp = sn2d.one(job)
    for l, t in ((1, "de"), (0, "su")):
        for d, way in enumerate(("all", "along", "slanted", "across")):
            for q, what in enumerate(("power", "signal", "noise")):
                for k, wl in enumerate(WL): r[f"{t} {what} {way} {wl}"] = np.log(max(sp[l, k, d, q], 1e-4))
    return r


def single(job):
    import follow, islands
    f, slab, every = job; t = slab[:2]; r = {f"{t} islands {k}": v for k, v in islands.one(f).items()}
    for n, v in zip(follow.NAMES, follow.one(f)): r[f"{t} follow {n}"] = v
    a = np.asarray(Image.open(f).convert("L"), float); n = a.shape[0]; yy, xx = np.mgrid[:n, :n]; q = a[np.hypot(yy - n / 2, xx - n / 2) > 75]
    for p in (1, 5, 10, 25, 50, 75, 90, 95, 99): r[f"{t} greys {p}"] = np.percentile(q, p) / 255
    r[f"{t} greys mean"] = q.mean() / 255; r[f"{t} greys black"] = (q < 2).mean(); r[f"{t} greys white"] = (q > 253).mean()
    if slab == "deep" and every:
        import all_stats
        for k, v in zip(*all_stats.one((f, False))): r["all " + k] = v
    return r


def rows(jobs, pool): return list(pool.imap(_do, jobs, chunksize=1))


def _do(job): return (pair if job[0] == "pair" else single)(job[1])


def table(rs):
    names = list(dict.fromkeys(k for r in rs for k in r)); return names, np.array([[r.get(k, np.nan) for k in names] for r in rs], float)


def main():
    out, every = sys.argv[1], os.environ.get("ALL", "1") != "0"
    with Pool(int(os.environ.get("JOBS", 4)), initializer=os.setsid) as pool:
        if len(sys.argv) == 2:
            R = S + "/real/aroma_open/"; P = [("pair", [R + x + t for x in p for t in ("_superficial.png", "_deep.png")]) for p in PAIRS]; keys = sorted({os.path.basename(f)[:7] for f in glob.glob(R + "good*_deep.png")} - set(LEAVE))
            np_, vp = table(rows(P, pool)); nd, vd = table(rows([("single", (f"{R}{k}_deep.png", "deep", every)) for k in keys], pool)); nu, vu = table(rows([("single", (f"{R}{k}_superficial.png", "superficial", False)) for k in keys], pool))
            m = lambda v: np.r_[np.nanmean(v, 0)]; s = lambda v: np.r_[np.nanstd(v, 0, ddof=1)]; np.savez(out, names=np.array(np_ + nd + nu), mean=np.r_[m(vp), m(vd), m(vu)], spread=np.r_[s(vp), s(vd), s(vu)], many=np.r_[np.full(len(np_), len(vp)), np.full(len(nd), len(vd)), np.full(len(nu), len(vu))]); print(len(np_), len(nd), len(nu)); return
        jobs, own = [], []
        for k in sys.argv[2:]:
            n, f = k.split("=@", 1); eyes = [e for e in sorted({os.path.basename(x).split("_")[1] for x in glob.glob(f + "/pk_*_1_deep.png")}) if e in os.environ.get("EYES", e).split(",")]
            J = [("pair", [f"{f}/pk_{e}_{s}{t}.png" for s in (0, 1) for t in ("", "_deep")]) for e in eyes] + [("single", (f"{f}/pk_{e}_{s}{t}.png", slab, every)) for e in eyes for s in (0, 1) for t, slab in (("_deep", "deep"), ("", "superficial"))]; jobs += J; own += [(n, j[0], j[1][1] if j[0] == "single" else "") for j in J]
        got = rows(jobs, pool)
    res = {}
    for n in dict.fromkeys(o[0] for o in own):
        v = {}
        for kind in (("pair", ""), ("single", "deep"), ("single", "superficial")):
            names, t = table([g for g, o in zip(got, own) if o == (n, *kind)]); v.update(zip(names, np.nanmean(t, 0)))
        res[n] = v
    names = list(dict.fromkeys(k for v in res.values() for k in v)); np.savez(out, names=np.array(names), versions=np.array(list(res)), v=np.array([[res[n].get(k, np.nan) for k in names] for n in res]))


if __name__ == "__main__": main()
