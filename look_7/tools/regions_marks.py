"""regions_marks.py : over all strict tests, does the unevenness from place to place within a scan go with the readers' marks? Rank correlations over tests."""
import glob, os, sys
import numpy as np
from multiprocessing import Pool
from scipy import stats
sys.path[:0] = ["SCRATCH/tools_real"]
import regions as R
C = "/dev/shm/d/cam/"
T = {"FW": ("s7/cov2", 6, 31, 49), "FX": ("s7/T2", 0, 13, 31), "FY": ("s8/j2", 2, 25, 46), "FZ": ("s8/j2_b", 7, 31, 47), "GA": ("s8/sh_e", 8, 38, 53), "GB": ("s9/va", 5, 27, 52), "GC": ("s9/r3s", 3, 27, 41), "GD": ("s10/w1v", 2, 23, 46), "GE": ("s10/A6", 0, 19, 41), "GF": ("s11/A7", 0, 8, 26),
     "GG": ("s12/T7", 1, 13, 33), "GH": ("s13/G3", 1, 13, 31), "GI": ("s13/G4", 0, 15, 31), "GJ": ("s13/GJ", 0, 5, 28), "GK": ("s13/GK", 0, 11, 22), "GN": ("s15/mosaic", 16, 48, 63), "GP": ("s16/GP", 9, 39, 51), "GQ": ("s16/GQ", 11, 43, 59), "GR": ("s16/x6c18", 4, 34, 45), "GS": ("s16/x3rc18", 10, 42, 51), "GT": ("s16/x3c19", 7, 37, 50), "GU": ("s16/x3rc21", 5, 35, 48), "GV": ("s16/st3c21", 1, 29, 41)}


def main():
    cache = "/dev/shm/d/fit/regions_marks.npz"
    if not os.path.exists(cache):
        jobs = [(k, p) for k, t in T.items() for p in sorted(glob.glob(C + t[0] + "/pk_*_deep.png"))]
        with Pool(int(os.environ.get("JOBS", 2)), initializer=os.setsid) as pool: got = pool.map(R.numbers, [p for _, p in jobs], chunksize=4)
        np.savez(cache, names=got[0][0], who=[k for k, _ in jobs], sd=np.array([g[2].std(0) for g in got]), mean=np.array([g[2].mean(0) for g in got]))
    z = np.load(cache); names = [str(n) for n in z["names"]]; who = z["who"]; ks = [k for k in T if (who == k).any()]; mark = np.array([(T[k][2] + T[k][3]) / 2 for k in ks]); sd = np.array([z["sd"][who == k].mean(0) for k in ks]); mn = np.array([z["mean"][who == k].mean(0) for k in ks])
    q = np.load("/dev/shm/d/fit/regions_a.npz"); sv = [q[f"saved|{i}"] for i in range(68)]; ssd = np.array([v.std(0) for v in sv]).mean(0); smn = np.array([v.mean(0) for v in sv]); sm, ss = smn.mean(0), smn.std(0, ddof=1)
    print(len(ks), "tests"); print(f"{'':20s}{'unevenness':>12s}{'its miss':>10s}{'mean':>8s}{'its miss':>10s}")
    for j, n in enumerate(names): print(f"{n:20s}{stats.spearmanr(sd[:, j], mark)[0]:12.2f}{stats.spearmanr(abs(np.log(sd[:, j] / ssd[j])), mark)[0]:10.2f}{stats.spearmanr(mn[:, j], mark)[0]:8.2f}{stats.spearmanr(abs(mn[:, j] - sm[j]) / ss[j], mark)[0]:10.2f}")
    show = ["contrast", "low 25%", "ridges", "energy", "mean", "energy 28-38", "energy 130-180", "far from bright", "skew"]; print("test  mark " + "".join(f"{s[:12]:>14s}" for s in show))
    for i in np.argsort(-mark): print(f"{ks[i]:5s}{mark[i]:5.0f} " + "".join(f"{sd[i, names.index(s)] / ssd[names.index(s)]:14.2f}" for s in show))


if __name__ == "__main__": main()
