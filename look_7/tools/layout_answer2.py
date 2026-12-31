"""layout_answer2.py STATS.npz DESIGN.json REAL.npz REG0.npz REG1.npz OUT.json [LAMBDA] : as layout_answer.py, for pictures without the added blur; the last factor is the regional sharpness inside the chain ("cam regional", 1 = a share of up to .5), whose effect is the mean difference of the pairs REG1 - REG0
(the same eyes and scans with and without). It takes no value below 0. Steps of the other factors as before. Printed: sizes, step, distances by group, what the factors explain of the differences between saved scans, the step of four eyes tried on the other two."""
import json, sys
import numpy as np
sys.path[:0] = ["SCRATCH/tools_real"]
from texture import AGAIN
from layout_answer import groups_of
LIMIT = 1.4


def design(d, files):
    names = [n for n in d["names"] if n != "cam blur"]; cols = [d["names"].index(n) for n in names]; S, eye = np.array(d["signs"])[:, cols], np.array(d["eye"]); rows, eyes = [], []
    for f in files: r, q = (int(x) for x in str(f).split("/")[-1].split("_")[1:3]); rows.append(S[r] * np.array([1 if not n.startswith("cam ") else 1 - 2 * q for n in names])); eyes.append(eye[r])
    return names, np.array(rows, float), np.array(eyes)


def solve(J, off, lam, lo, hi, prior=None):
    """The step d with |off + d J|^2 + lam |d - prior|^2 least, held between lo and hi (set to a bound one after another)."""
    k = len(J); fixed = {}; prior = np.zeros(k) if prior is None else prior
    while True:
        free = [i for i in range(k) if i not in fixed]; rest = off + (sum(v * J[i] for i, v in fixed.items()) if fixed else 0); s = np.linalg.solve(J[free] @ J[free].T + lam * np.eye(len(free)), lam * prior[free] - J[free] @ rest); d = np.zeros(k); d[free] = s
        for i, v in fixed.items(): d[i] = v
        over = [(max(lo[i] - d[i], d[i] - hi[i]), i) for i in free if d[i] < lo[i] - 1e-9 or d[i] > hi[i] + 1e-9]
        if not over: return d
        i = max(over)[1]; fixed[i] = lo[i] if d[i] < lo[i] else hi[i]


if __name__ == "__main__":
    z, d, real, r0, r1 = np.load(sys.argv[1], allow_pickle=True), json.load(open(sys.argv[2])), *(np.load(f, allow_pickle=True) for f in sys.argv[3:6]); lam_share = float(sys.argv[7]) if len(sys.argv) > 7 else 0.3
    keep = np.array([not any(k in str(f) for k in AGAIN) for f in real["files"]]); R = real["v"][keep]; names, Y = z["names"], z["v"]; assert (real["names"] == names).all() and (r0["names"] == names).all() and (r1["names"] == names).all(); F, X, eye = design(d, z["files"])
    ok = np.isfinite(R).all(0) & np.isfinite(Y).all(0) & np.isfinite(r0["v"]).all(0) & np.isfinite(r1["v"]).all(0) & (R.std(0, ddof=1) > 1e-9); mu, sd = R.mean(0), np.where(ok, R.std(0, ddof=1), 1); G = groups_of(names); w = np.zeros(len(names))
    for g, k in G.items(): k = k & ok; w[k] = np.maximum(w[k], 1 / np.sqrt(max(k.sum(), 1)))
    ok &= w > 0; norm = lambda a: ((a - mu) / sd * w)[..., ok]; Rn, Yn = norm(R), norm(Y); E = (eye[:, None] == np.unique(eye)[None]).astype(float); M = np.hstack([E, X]); ne = E.shape[1]; B, *_ = np.linalg.lstsq(M, Yn, rcond=None); rest = Yn - M @ B; dof = len(Y) - M.shape[1]; s2 = (rest ** 2).sum(0) / dof
    pairs = norm(r1["v"]) - norm(r0["v"]); J = np.vstack([B[ne:], pairs.mean(0)]); F = F + ["cam regional"]; base = B[:ne].mean(0); lay = np.array([not n.startswith("cam ") for n in F]); lo, hi = np.where(lay, -LIMIT, -3.0), np.where(lay, LIMIT, 3.0); lo[-1], hi[-1] = 0.0, 1.6
    total = (Rn ** 2).sum(1).mean(); part = {g: k[ok] for g, k in G.items()}; head = f"{'':14s}" + "".join(f"{g[:7]:>8s}" for g in G) + "     all"
    print(f"{len(R)} saved scans, {len(Y)} pictures of {ne} eyes, {ok.sum()} numbers in {len(G)} groups; a saved scan lies {np.sqrt(total):.2f} from the mean, the middle of my design {np.sqrt((base ** 2).sum()):.2f}\n\nhalf an effect, in spreads of saved scans, by group (what noise gives taken off)\n" + head)
    noise = [s2 / len(Y)] * (len(F) - 1) + [pairs.var(0, ddof=1) / len(pairs)]
    for i, n in enumerate(F): print(f"{n:14s}" + "".join(f"{np.sqrt(max((J[i][k] ** 2).sum() - noise[i][k].sum(), 0)):8.2f}" for k in part.values()) + f"{np.sqrt(max((J[i] ** 2).sum() - noise[i].sum(), 0)):8.2f}")
    lam = lam_share ** 2 * total; step = solve(J, base, lam, lo, hi); after = base + step @ J; dist = lambda v: "".join(f"{np.sqrt((v[k] ** 2).sum()):8.2f}" for k in part.values()) + f"{np.sqrt((v ** 2).sum()):8.2f}"
    print("\ndistance from the mean of the saved scans\n" + head + "\n" + f"{'middle':14s}" + dist(base)); c = ~lay; only = lambda pick: solve(J[pick], base, lam, lo[pick], hi[pick]) @ J[pick]; print(f"{'camera alone':14s}" + dist(base + only(c)) + "\n" + f"{'layout alone':14s}" + dist(base + only(lay)) + "\n" + f"{'both (said)':14s}" + dist(after))
    half = [(Rn[p[:34]].mean(0) - Rn[p[34:]].mean(0)) ** 2 for p in (np.random.default_rng(i).permutation(len(Rn)) for i in range(20))]; print(f"{'half of them':14s}" + dist(np.sqrt(np.mean(half, 0)))); print(f"{'my scan noise':14s}" + dist(np.sqrt(s2)))
    I = np.eye(len(F)); T = np.linalg.solve(J @ J.T + lam * I, J @ Rn.T).T; own_rows = np.linalg.solve(J @ J.T + lam * I, J @ np.vstack([rest * np.sqrt(len(Y) / dof), B[:ne] - base]).T).T; own = np.cov(own_rows[:len(Y)].T) + np.cov(own_rows[len(Y):].T); left = np.cov(T.T) - own; ev, V = np.linalg.eigh(left); left = (V * np.maximum(ev, 0)) @ V.T
    say = lambda pick: 1 - ((Rn - np.linalg.solve(J[pick] @ J[pick].T + lam * np.eye(pick.sum()), J[pick] @ Rn.T).T @ J[pick]) ** 2).sum() / (Rn ** 2).sum(); print(f"\nthe factors explain {say(lay | True):.2f} of how saved scans differ; layout alone {say(lay):.2f}, camera alone {say(~lay):.2f}\n\n{'':14s}  offset   spread of saved   my own   left")
    for i, n in enumerate(F): print(f"{n:14s}{step[i]:8.2f}{T[:, i].std(ddof=1):14.2f}{np.sqrt(own[i, i]):12.2f}{np.sqrt(left[i, i]):8.2f}")
    print("\nthe step fitted on four eyes and tried on the pictures of the other two"); U = np.unique(eye)
    for a in range(0, len(U), 2):
        out = np.isin(eye, U[a:a + 2]); stay = [i for i in range(len(U)) if U[i] not in U[a:a + 2]]; fit = lambda rows, cols: np.linalg.lstsq(np.hstack([E[rows][:, cols], X[rows]]), Yn[rows], rcond=None)[0]; Bi, Bo = fit(~out, stay), fit(out, [i for i in range(len(U)) if i not in stay]); Ji, Jo = np.vstack([Bi[len(stay):], J[-1]]), np.vstack([Bo[len(U) - len(stay):], J[-1]]); bi, bo = Bi[:len(stay)].mean(0), Bo[:len(U) - len(stay)].mean(0); si = solve(Ji, bi, lam, lo, hi)
        print(f"  agreement with the step of all {np.corrcoef(si[lay], step[lay])[0, 1]:.2f} (layout), {np.corrcoef(si[~lay], step[~lay])[0, 1]:.2f} (camera); the change in the other eyes against the one said: correlation {np.corrcoef(si @ Jo, si @ Ji)[0, 1]:.2f}, slope {(si @ Jo) @ (si @ Ji) / ((si @ Ji) ** 2).sum():.2f}; distance of the other eyes {np.sqrt((bo ** 2).sum()):.2f} -> {np.sqrt(((bo + si @ Jo) ** 2).sum()):.2f}")
    worst = np.argsort(-np.abs(after / w[ok]))[:24]; n_ok = names[ok]; print("\nwhat stays farthest after the step (spreads of saved scans): " + "; ".join(f"{n_ok[i]} {base[i] / w[ok][i]:+.1f} -> {after[i] / w[ok][i]:+.1f}" for i in worst))
    json.dump({"names": F, "offset": step.tolist(), "cov": left.tolist(), "cov_all": np.cov(T.T).tolist()}, open(sys.argv[6], "w"))
