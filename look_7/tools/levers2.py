"""levers2.py [ROW,ROW...] : what every factor of the big layout experiment (/dev/shm/d/lay/resp, 96 runs x 2 scans, eyes 459 to 464) does to the numbers of hunted.py: high less low level in spreads of the saved scans (t), the eye taken out."""
import json, sys, numpy as np
H = "/dev/shm/d/fit/"; saved = [r for r in np.load(H + "hunted_saved.npz", allow_pickle=True)["res"]]; mine = [r for r in np.load(H + "hunted_resp.npz", allow_pickle=True)["res"]]; keys = [k for k in saved[0][2] if k != "_err"]
D = json.load(open("/dev/shm/d/lay/resp/design.json")); fn = D["names"]; cam = np.array([n.startswith("cam ") for n in fn]); X, E = [], []
for r in mine: a, q = (int(v) for v in r[1].split("/")[-1].split("_")[1:3]); X.append(np.array(D["signs"][a]) * np.where(cam, 1 - 2 * q, 1)); E.append(D["eye"][a])
X = np.array(X, float) / 2; eyes = sorted(set(E)); B = np.array([[e == k for k in eyes] for e in E], float); A = np.hstack([X, B]); C = np.linalg.pinv(A.T @ A); df = len(A) - np.linalg.matrix_rank(A)
want = [k for k in keys if any(w in k for w in sys.argv[1].split(","))] if len(sys.argv) > 1 else keys; T = {}
for w in want:
    s0 = np.array([r[2].get(w, np.nan) for r in saved]); y = np.array([r[2].get(w, np.nan) for r in mine]); ok = np.isfinite(y); s = np.nanstd(s0, ddof=1); m = y[ok].mean(); Ck = np.linalg.pinv(A[ok].T @ A[ok]); b = Ck @ A[ok].T @ (y[ok] / s); res = y[ok] / s - A[ok] @ b; se = np.sqrt((res**2).sum() / (ok.sum() - np.linalg.matrix_rank(A[ok])) * np.diag(Ck)); T[w] = (b[:len(fn)], b[:len(fn)] / se[:len(fn)]); print(f"{w}: saved {np.nanmean(s0):.3g}, mine {m:.3g} ({(m - np.nanmean(s0)) / s:+.1f} spreads)")
print("".ljust(12) + "".join(w.split("/")[-1][-13:].rjust(15) for w in want))
for j in (np.argsort(-sum(np.abs(T[w][1]) for w in want)) if len(sys.argv) > 1 else range(len(fn))): print(fn[j].ljust(12) + "".join(f"{T[w][0][j]:+.2f} ({T[w][1][j]:+.1f})".rjust(15) for w in want))
