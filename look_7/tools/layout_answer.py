"""layout_answer.py STATS.npz DESIGN.json REAL.npz OUT.json [LAMBDA] : what the design of respond_layout.py says. Every number of all_stats.py is fitted by least squares as (eye) + sum of (factor's sign x half its effect); then
(1) the step of all factors from the middle of the design that brings the mean of my pictures to the mean of the saved scans (ridge, every group of numbers with the same weight, no layout factor beyond LIMIT half-ranges), and
(2) the covariance of the factors that explains how saved scans differ among themselves, less what eyes of mine under one setting differ by themselves. OUT: names, offset, cov (both in half-ranges; camera factors in the steps of STEPS.json).
Printed: the size of every factor by group, the offset, the spread, the distance by group before and after (predicted), and the same offset fitted on some eyes and tried on the others."""
import json, sys
import numpy as np
sys.path[:0] = ["SCRATCH/tools_real"]
from texture_table import GROUPS
from texture import AGAIN
LIMIT = 1.4


def groups_of(names):
    n = [str(x) for x in names]; g = {k: np.array([x.startswith("tex ") and f(x[4:]) for x in n]) for k, f in GROUPS.items()}
    starts = lambda *p: np.array([any(x.startswith("shape " + q) for q in p) for x in n])
    g["even"] = np.array([x.startswith("even ") for x in n]); g["sharp"] = np.array([x.startswith("sharp ") for x in n])
    g["net"] = starts("density", "hole", "ends", "knots", "piece_mean", "piece_by", "tree", "loops", "small_loops", "together", "along_rim", "dark"); g["course"] = starts("turn", "onward", "beside"); g["gather"] = starts("gather", "reach", "wide_star")
    g["width"] = starts("width", "steep", "wide_and", "beads", "piece_spread", "piece_p", "patch_spread", "bright"); g["grain"] = starts("grain", "power", "fine", "rows"); g["shape greys"] = starts("grey", "floor", "middle", "black")
    g["stars"] = np.array([x.startswith("stars ") and not x.startswith("stars agree") for x in n]); g["agree"] = np.array([x.startswith("stars agree") for x in n])
    return g


def design(d, files):
    """The matrix of the pictures: eyes, then the factors with their signs (camera factors and the blur mirrored in the second scan)."""
    names, S, eye = d["names"], np.array(d["signs"]), np.array(d["eye"]); rows, eyes = [], []
    for f in files:
        r, q = (int(x) for x in str(f).split("/")[-1].split("_")[1:3]); m = np.array([1 if not n.startswith("cam ") else 1 - 2 * q for n in names]); rows.append(S[r] * m); eyes.append(eye[r])
    return np.array(rows, float), np.array(eyes)


def solve(J, off, lam, layout):
    """The step d with |off + d J|^2 + lam |d|^2 least; layout factors held within LIMIT (set to the bound one after another)."""
    k = len(J); fixed = {}
    while True:
        free = [i for i in range(k) if i not in fixed]; rest = off + sum(v * J[i] for i, v in fixed.items()) if fixed else off; A = J[free] @ J[free].T + lam * np.eye(len(free)); s = np.linalg.solve(A, -J[free] @ rest); d = np.zeros(k); d[free] = s
        for i, v in fixed.items(): d[i] = v
        over = [(abs(d[i]), i) for i in free if layout[i] and abs(d[i]) > LIMIT + 1e-9]
        if not over: return d
        i = max(over)[1]; fixed[i] = LIMIT * np.sign(d[i])


if __name__ == "__main__":
    z = np.load(sys.argv[1], allow_pickle=True); d = json.load(open(sys.argv[2])); real = np.load(sys.argv[3], allow_pickle=True); lam_share = float(sys.argv[5]) if len(sys.argv) > 5 else 0.3
    keep = np.array([not any(k in str(f) for k in AGAIN) for f in real["files"]]); R = real["v"][keep]; assert (real["names"] == z["names"]).all(); names, Y = z["names"], z["v"]; X, eye = design(d, z["files"]); F = d["names"]; lay = np.array([not n.startswith("cam ") for n in F])
    ok = np.isfinite(R).all(0) & np.isfinite(Y).all(0) & (R.std(0, ddof=1) > 1e-9); mu, sd = R.mean(0), np.where(ok, R.std(0, ddof=1), 1); G = groups_of(names); w = np.zeros(len(names))
    for g, k in G.items(): k = k & ok; w[k] = np.maximum(w[k], 1 / np.sqrt(max(k.sum(), 1)))
    ok &= w > 0; norm = lambda a: ((a - mu) / sd * w)[..., ok]; Rn, Yn = norm(R), norm(Y); E = (eye[:, None] == np.unique(eye)[None]).astype(float); M = np.hstack([E, X]); B, *_ = np.linalg.lstsq(M, Yn, rcond=None); rest = Yn - M @ B; dof = len(Y) - M.shape[1]; J = B[E.shape[1]:]; base = B[:E.shape[1]].mean(0)
    s2 = (rest ** 2).sum(0) / dof; err = np.sqrt(s2 / len(Y)); total = np.sqrt((Rn ** 2).sum(1).mean()); print(f"{len(R)} saved scans, {len(Y)} pictures of {len(set(eye))} eyes, {ok.sum()} numbers in {len(G)} groups; a saved scan lies {total:.2f} from the mean (all groups), the middle of my design {np.sqrt((base ** 2).sum()):.2f}")
    part = {g: (k[ok] & True) for g, k in G.items()}; size = lambda v, k: np.sqrt(max((v[k] ** 2).sum() - s2[k].sum() / len(Y), 0)); print("\nhalf an effect, in spreads of saved scans, by group (what noise gives taken off)\n" + f"{'':14s}" + "".join(f"{g[:7]:>8s}" for g in G) + "     all")
    for i, n in enumerate(F): print(f"{n:14s}" + "".join(f"{size(J[i], k):8.2f}" for k in part.values()) + f"{np.sqrt(max((J[i] ** 2).sum() - s2.sum() / len(Y), 0)):8.2f}")
    lam = lam_share ** 2 * (Rn ** 2).sum(1).mean(); step = solve(J, base, lam, lay); after = base + step @ J
    dist = lambda v: "".join(f"{np.sqrt((v[k] ** 2).sum()):8.2f}" for k in part.values()) + f"{np.sqrt((v ** 2).sum()):8.2f}"
    print("\ndistance from the mean of the saved scans\n" + f"{'middle':14s}" + dist(base) + "\n" + f"{'after (said)':14s}" + dist(after)); half = [np.sqrt((((Rn[p[:34]].mean(0) - Rn[p[34:]].mean(0))) ** 2)) for p in (np.random.default_rng(i).permutation(len(Rn)) for i in range(20))]; print(f"{'half of them':14s}" + dist(np.sqrt(np.mean(np.square(half), 0))))
    T = np.linalg.solve(J @ J.T + lam * np.eye(len(F)), J @ Rn.T).T; own_rows = np.linalg.solve(J @ J.T + lam * np.eye(len(F)), J @ np.vstack([rest * np.sqrt(len(Y) / dof), (B[:E.shape[1]] - base) * 1.0]).T).T; own = np.cov(own_rows[:len(Y)].T) + np.cov(own_rows[len(Y):].T); left = np.cov(T.T) - own; ev, V = np.linalg.eigh(left); left = (V * np.maximum(ev, 0)) @ V.T
    print(f"\nthe factors explain {1 - ((Rn - T @ J) ** 2).sum() / (Rn ** 2).sum():.2f} of how saved scans differ; layout alone {1 - ((Rn - (np.linalg.solve(J[lay] @ J[lay].T + lam * np.eye(lay.sum()), J[lay] @ Rn.T).T) @ J[lay]) ** 2).sum() / (Rn ** 2).sum():.2f}, camera alone {1 - ((Rn - (np.linalg.solve(J[~lay] @ J[~lay].T + lam * np.eye((~lay).sum()), J[~lay] @ Rn.T).T) @ J[~lay]) ** 2).sum() / (Rn ** 2).sum():.2f}")
    print(f"\n{'':14s}  offset   spread of saved   my own   left"); [print(f"{n:14s}{step[i]:8.2f}{T[:, i].std(ddof=1):14.2f}{np.sqrt(own[i, i]):12.2f}{np.sqrt(left[i, i]):8.2f}") for i, n in enumerate(F)]
    print("\nsteps fitted on four eyes, tried on the pictures of the other two (distance of their mean, by group; first as they are, then as said)"); U = np.unique(eye)
    for a in range(0, len(U), 2):
        out = np.isin(eye, U[a:a + 2]); Mi = np.hstack([E[~out][:, [i for i in range(len(U)) if U[i] not in U[a:a + 2]]], X[~out]]); Bi, *_ = np.linalg.lstsq(Mi, Yn[~out], rcond=None); Ji = Bi[len(U) - 2:]; bi = Bi[:len(U) - 2].mean(0); si = solve(Ji, bi, lam, lay); print(f"agreement of the step with the one of all eyes: {np.corrcoef(si, step)[0, 1]:.2f}; the answer of the other eyes to it, against the one said: {np.corrcoef(si @ J, si @ Ji)[0, 1]:.2f}")
    json.dump({"names": F, "offset": step.tolist(), "cov": left.tolist(), "cov_all": np.cov(T.T).tolist()}, open(sys.argv[4], "w"))
