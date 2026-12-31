"""regions_cov.py REGIONS.npz NAME ... : how the numbers of the windows go together within a scan, saved against mine; directions in which saved scans vary more from place to place."""
import sys
import numpy as np
z = np.load(sys.argv[1]); names = [str(n) for n in z["names"]]; ks = sys.argv[2:]
def load(k): return [z[f"{k}|{i}"] for i in range(sum(1 for f in z.files if f.startswith(k + "|") and not f.startswith("at")))]
D = {k: load(k) for k in ["saved"] + ks}
def cov(o): return np.mean([np.cov((v - v.mean(0)).T, bias=True) for v in o], axis=0)
C = {k: cov(o) for k, o in D.items()}; pick = ["mean", "contrast", "low 25%", "black", "ridges", "valleys", "energy 28-38", "energy 38-52", "energy 95-130", "energy 180-260", "finest", "skew", "top 5%", "bright pieces", "dark pieces"]
ix = [names.index(p) for p in pick]
for k in C:
    c = C[k][np.ix_(ix, ix)]; s = np.sqrt(np.diag(c)); r = c / np.outer(s, s); print(k); print(" " * 16 + "".join(f"{p[:7]:>8s}" for p in pick))
    for i, p in enumerate(pick): print(f"{p:16s}" + "".join(f"{r[i, j]:8.2f}" for j in range(len(ix))) + f"   sd {s[i]:.3f}")
rng = np.random.default_rng(1)
for k in ks:  # directions with most variance in saved for that in mine, found on one half and read on the other
    use = [names.index(p) for p in names if p not in ("ridge over valley",)]; got = []
    for rep in range(30):
        a = rng.permutation(len(D["saved"])); b = rng.permutation(len(D[k])); h, g = len(a) // 2, len(b) // 2
        S1, S2 = cov([D["saved"][i] for i in a[:h]]), cov([D["saved"][i] for i in a[h:]]); M1, M2 = cov([D[k][i] for i in b[:g]]), cov([D[k][i] for i in b[g:]])
        sc = np.sqrt(np.diag(M1))[use]; A, B = S1[np.ix_(use, use)] / np.outer(sc, sc), M1[np.ix_(use, use)] / np.outer(sc, sc) + 0.1 * np.eye(len(use))
        w, v = np.linalg.eigh(np.linalg.solve(np.linalg.cholesky(B), np.linalg.solve(np.linalg.cholesky(B), A).T)); L = np.linalg.cholesky(B); d = np.linalg.solve(L.T, v)
        for which in (-1, -2, 0): q = d[:, which] / sc; got.append((which, (q @ S2[np.ix_(use, use)] @ q) / (q @ M2[np.ix_(use, use)] @ q), d[:, which] / np.abs(d[:, which]).max()))
    for which in (-1, -2, 0):
        r = [g[1] for g in got if g[0] == which]; print(k, {-1: "most", -2: "second", 0: "least"}[which], f"variance saved over mine on the other half: {np.mean(r):.2f} ({np.std(r):.2f})")
    A, B = C["saved"][np.ix_(use, use)], C[k][np.ix_(use, use)]; sc = np.sqrt(np.diag(B)); A, B = A / np.outer(sc, sc), B / np.outer(sc, sc) + 0.1 * np.eye(len(use)); L = np.linalg.cholesky(B); w, v = np.linalg.eigh(np.linalg.solve(L, np.linalg.solve(L, A).T)); d = np.linalg.solve(L.T, v[:, -1]); load_ = A @ d / np.sqrt(d @ A @ d) / np.sqrt(np.diag(A)); o = np.argsort(-abs(load_))[:12]
    print("   goes with:", ", ".join(f"{names[use[i]]} {load_[i]:+.2f}" for i in o))
