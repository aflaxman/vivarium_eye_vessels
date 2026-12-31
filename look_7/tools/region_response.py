"""region_response.py REG.npz WIN FOLDER : the slow part of the movement of the texture numbers over the field (covariance of windows 380 to 620 um apart less that of windows 1.8 to 2.2 mm apart, in spreads of the saved windows) of the saved scans and of mine, its leading axes; and what every
one-step move of the camera (FOLDER/NAME/pk_*_0_deep.png, as made by jac.py) does to the numbers of the windows, along those axes. /opt/vml."""
import glob, os, sys
sys.path[:0] = ["SCRATCH/tools_real"]; os.environ["WIN"] = sys.argv[2]
import numpy as np
from multiprocessing import Pool
import regions
D = np.load(sys.argv[1], allow_pickle=True); names = list(D["names"]); at = D["at|saved"].astype(float); folder = sys.argv[3]
use = [n for n in names if n not in ("direction of ridges", "one direction", "size of dark", "size of pieces", "far from bright", "bright pieces", "dark pieces", "ridge over valley", "steps x over y", "skew of band 70", "skew of band 38")]; j = [names.index(n) for n in use]


def dev(s):
    a = np.array([D[k] for k in sorted((k for k in D.files if k.startswith(s + "|")), key=lambda k: int(k.split("|")[1]))])[:, :, j]; a = a - a.mean(0, keepdims=True); return a - a.mean(1, keepdims=True)


dist = np.hypot(*(at[:, None] - at[None]).transpose(2, 0, 1)) * 10
def slow(a):
    z = a / sd; near = (dist > 380) & (dist <= 620); far = (dist > 1800) & (dist <= 2200); f = lambda m: np.mean([np.einsum("ij,ik,il->kl", m.astype(float), 0 * q + q, 0 * q + q) if False else q.T @ m @ q for q in z], 0) / m.sum(); return f(near) - f(far)


if __name__ == "__main__":
    S = dev("saved"); sd = S.reshape(-1, len(j)).std(0); C = slow(S); w, V = np.linalg.eigh((C + C.T) / 2); o = np.argsort(-w); print("slow variance of the saved scans by axis", np.round(w[o][:5], 2), "| of the numbers", " ".join(f"{n} {C[i, i]:.2f};" for i, n in enumerate(use)))
    for s in sorted({k.split("|")[0] for k in D.files if "|" in k and not k.startswith("at")} - {"saved"}): c = slow(dev(s)); print(f"   {s}: along the same axes", np.round([V[:, i] @ c @ V[:, i] for i in o[:5]], 2))
    ax = [V[:, i] * np.sign(V[use.index("contrast"), i]) for i in o[:3]]
    for v in ax: k = np.argsort(-np.abs(v)); print("axis", " ".join(f"{use[q]} {v[q]:+.2f};" for q in k))
    N = sorted(os.path.basename(d) for d in glob.glob(folder + "/*") if os.path.isdir(d)); F = [(n, f) for n in N for f in sorted(glob.glob(f"{folder}/{n}/pk_*_0_deep.png"))]
    with Pool(4, initializer=os.setsid) as pool: G = pool.map(regions.numbers, [f for _, f in F], chunksize=2)
    M = {n: np.array([g[2][:, j].mean(0) for (m, _), g in zip(F, G) if m == n]) for n in N}; R = {n: ((M[n] - M["base"]) / sd).mean(0) for n in N if n != "base"}; E = {n: ((M[n] - M["base"]) / sd).std(0, ddof=1) / len(M[n]) ** .5 for n in N if n != "base"}
    np.savez(sys.argv[1].replace(".npz", ".resp.npz"), use=use, C=C, sd=sd, names=np.array(list(R)), R=np.array([R[n] for n in R]))
    print("moves of the camera, in spreads of the saved windows"); short = [n.replace("energy ", "e")[:8] for n in use]; print(f"{'':10s}" + "".join(f"{s:>9s}" for s in short) + "  | axes 1 2 3 | left over")
    for n, r in sorted(R.items(), key=lambda t: -np.abs(t[1] @ ax[0])): p = [r @ v for v in ax]; left = r - sum(q * v for q, v in zip(p, ax)); print(f"{n:10s}" + "".join(f"{q:9.2f}" for q in r) + "  | " + " ".join(f"{q:5.2f}" for q in p) + f" | {np.sqrt((left ** 2).sum()):.2f}")
