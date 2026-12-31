"""regions_fit.py REGIONS.npz MINE STEPS_DIR : which camera numbers, varied from place to place, would give the differences between windows that saved scans have and mine lack. The effect of every number is read
on the pictures of the steps (one folder a step, "base" the start), window by window."""
import glob, os, sys
import numpy as np
from multiprocessing import Pool
sys.path[:0] = ["SCRATCH/tools_real"]
import regions as R


def main():
    z = np.load(sys.argv[1]); mine, d = sys.argv[2], sys.argv[3]; names = [str(n) for n in z["names"]]
    load = lambda k: [z[f"{k}|{i}"] for i in range(sum(1 for f in z.files if f.startswith(k + "|")))]
    cov = lambda o: np.mean([np.cov((v - v.mean(0)).T, bias=True) for v in o], axis=0)
    steps = sorted(os.path.basename(p) for p in glob.glob(d + "/*") if os.path.isdir(p)); base = sorted(glob.glob(f"{d}/base/*_deep.png")); cache = d + "/regions.npz"
    if not os.path.exists(cache):
        with Pool(int(os.environ.get("JOBS", 4)), initializer=os.setsid) as pool:
            jobs = [f"{d}/{s}/{os.path.basename(p)}" for s in steps for p in base]; got = pool.map(R.numbers, jobs, chunksize=4)
        np.savez(cache, steps=steps, v=np.array([g[2] for g in got]).reshape(len(steps), len(base), -1, len(names)))
    c = np.load(cache); steps = [str(s) for s in c["steps"]]; v = c["v"]; b = v[steps.index("base")]
    J = {s: (v[i] - b).mean((0, 1)) for i, s in enumerate(steps) if s != "base"}; E = {s: (v[i] - b).mean(1).std(0, ddof=1) / len(base) ** .5 for i, s in enumerate(steps) if s != "base"}
    use = [i for i, n in enumerate(names) if n not in ("ridge over valley",)]; nm = [names[i] for i in use]; S, M = cov(load("saved"))[np.ix_(use, use)], cov(load(mine))[np.ix_(use, use)]; sc = np.sqrt(np.diag(S)); D = (S - M) / np.outer(sc, sc); Jn = np.array([J[s][use] / sc for s in J]); ks = list(J)
    # precision: noise of a difference of covariances is roughly as the correlations of the numbers themselves; work in the space whitened by saved + .1
    Rm = S / np.outer(sc, sc) + 0.1 * np.eye(len(use)); L = np.linalg.cholesky(Rm); wh = lambda a: np.linalg.solve(L, a); Dw = wh(wh(D).T).T; Jw = np.array([wh(j) for j in Jn])
    full = (Dw ** 2).sum(); print(f"what is missing (whitened, squared): {full:.3f}"); rows = []
    for i, k in enumerate(ks):
        P = np.outer(Jw[i], Jw[i]); s = max((P * Dw).sum() / (P ** 2).sum(), 0.0); rows.append((1 - ((Dw - s * P) ** 2).sum() / full, k, s ** .5))
    print("one number alone, varied from place to place (share of what is missing, spread in steps):"); print("  " + ", ".join(f"{k} {r:.2f} ({s:.2f})" for r, k, s in sorted(rows, reverse=True)[:16]))
    w, q = np.linalg.eigh(Dw); print("eigenvalues of what is missing:", np.round(np.sort(w)[::-1][:5], 2), np.round(np.sort(w)[:4], 2)); top = q[:, -1] * w[-1] ** .5
    # which mixture of numbers gives that direction
    best = []
    for i in range(len(ks)):
        for j in range(i, len(ks)):
            A = Jw[[i, j]].T if i != j else Jw[[i]].T; x, *_ = np.linalg.lstsq(A, top, rcond=None); best.append((1 - ((A @ x - top) ** 2).sum() / (top ** 2).sum(), ks[i], ks[j], x))
    best.sort(key=lambda t: -t[0]); print("two numbers in one field, share of the first direction:"); [print(f"  {r:.2f}  {a} {x[0]:+.2f}" + (f"  {b_} {x[1]:+.2f}" if len(x) > 1 else "")) for r, a, b_, x in best[:14]]
    t = L @ top; print("first direction:", ", ".join(f"{nm[i]} {t[i]:+.2f}" for i in np.argsort(-abs(t))[:14]))
    for k in os.environ.get("SHOW", "gain,offset,scale,softshare,softsigma,speckle,least,patch,removal").split(","):
        if k in ks: j = Jn[ks.index(k)]; print(f"  {k:10s}", ", ".join(f"{nm[i]} {j[i]:+.2f}" for i in np.argsort(-abs(j))[:12]))


if __name__ == "__main__": main()
