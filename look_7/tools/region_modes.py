"""region_modes.py REG.npz : how the texture numbers of a window move TOGETHER from place to place within a scan (regions.py, env OUT). The saved scans' own axes (principal axes of the deviations of a window from the mean of its place over the scans and of its scan), and how much
the windows of other sets vary along each; then the correlation of a few numbers. /opt/vml."""
import sys
import numpy as np
D = np.load(sys.argv[1], allow_pickle=True); names = list(D["names"]); sets = []
for k in D.files:
    s = k.split("|")[0]
    if "|" in k and not k.startswith("at") and s not in sets: sets.append(s)
use = [n for n in names if n not in ("direction of ridges", "one direction", "size of dark", "size of pieces", "far from bright", "bright pieces", "dark pieces")]; j = [names.index(n) for n in use]


def dev(s):
    a = np.array([D[k] for k in sorted((k for k in D.files if k.startswith(s + "|")), key=lambda k: int(k.split("|")[1]))])[:, :, j]
    a = a - a.mean(0, keepdims=True); return a - a.mean(1, keepdims=True)


S = dev("saved"); flat = S.reshape(-1, len(j)); sd = flat.std(0); Z = flat / sd; w, V = np.linalg.eigh(Z.T @ Z / len(Z)); w, V = w[::-1], V[:, ::-1]
print("windows a scan", S.shape[1], "scans", len(S)); print("share of the saved scans' variance by axis", np.round(w[:8] / w.sum(), 2))
var = lambda A: ((A.reshape(-1, len(j)) / sd) @ V).reshape(A.shape[0], A.shape[1], -1).var(1)
sv = var(S)
print("variance along the axes over the saved (standard errors)")
for s in sets[1:]:
    v = var(dev(s)); print(f"  {s:7s}" + "".join(f"{v[:, i].mean() / sv[:, i].mean():7.2f} ({(v[:, i].mean() - sv[:, i].mean()) / np.hypot(v[:, i].std(ddof=1) / len(v) ** .5, sv[:, i].std(ddof=1) / len(sv) ** .5):+4.1f})" for i in range(7)))
for i in range(5):
    o = np.argsort(-np.abs(V[:, i])); print("axis", i + 1, " ".join(f"{use[k]} {V[k, i]:+.2f};" for k in o[:11]))
key = ["mean", "contrast", "finest", "ridges", "black", "low 25%", "energy 28-38", "energy 130-180", "skew", "steps x over y"]; ks = [use.index(k) for k in key]
for s in ["saved"] + sets[1:]:
    a = dev(s).reshape(-1, len(j))[:, ks]; C = np.corrcoef(a.T); print(s); print("              " + "".join(f"{k[:8]:>9s}" for k in key))
    for k, row in zip(key, C): print(f"{k:14s}" + "".join(f"{v:9.2f}" for v in row))
