"""region_missing.py REG.npz MINE : which joint movement of the texture numbers between regions of one scan is missing in MINE (leading axes of the difference of the covariances, in spreads of the saved scans), and over what distance the movement along it hangs together (likeness of windows by
their distance, saved and mine). /opt/vml."""
import sys
import numpy as np
D = np.load(sys.argv[1], allow_pickle=True); names = list(D["names"]); mine = sys.argv[2]; at = D["at|saved"].astype(float)
use = [n for n in names if n not in ("direction of ridges", "one direction", "size of dark", "size of pieces", "far from bright", "bright pieces", "dark pieces", "ridge over valley", "steps x over y")]; j = [names.index(n) for n in use]


def dev(s):
    a = np.array([D[k] for k in sorted((k for k in D.files if k.startswith(s + "|")), key=lambda k: int(k.split("|")[1]))])[:, :, j]; a = a - a.mean(0, keepdims=True); return a - a.mean(1, keepdims=True)


S, M = dev("saved"), dev(mine); sd = S.reshape(-1, len(j)).std(0); C = lambda a: (lambda z: z.T @ z / len(z))(a.reshape(-1, len(j)) / sd); w, V = np.linalg.eigh(C(S) - C(M)); o = np.argsort(-w); print("missing variance by axis", np.round(w[o][:5], 2), "too much", np.round(w[o][-3:], 2), "of", len(j))
dist = np.hypot(*(at[:, None] - at[None]).transpose(2, 0, 1)) * 10
for i in o[:3]:
    v = V[:, i] * np.sign(V[use.index("contrast"), i]); k = np.argsort(-np.abs(v)); print("axis", " ".join(f"{use[q]} {v[q]:+.2f};" for q in k[:12]))
    for n, a in (("saved", S), (mine, M)):
        y = (a / sd) @ v; var = (y ** 2).mean(); L = [np.mean([(q[:, None] * q[None])[(dist > d - 60) & (dist <= d + 60)].mean() for q in y]) for d in (240, 340, 480, 720, 960, 1200, 1500, 2000)]; print(f"   {n:6s} variance {var:5.2f}  products of windows 240 340 480 720 960 1200 1500 2000 um apart:", " ".join(f"{q:5.2f}" for q in L))
