"""design_marks.py KIT=TASK ... : what the readers said of the pictures of the systematic design (design_kit.py), as effects of its factors. y = mean of leaning and fine vessels of a picture less the reader's mean over its own four of mine
(and, second, the reader's mark as it is); least squares on the 37 factors with the eye as a further term; an effect is the difference between the high and the low level in points of the mark. env RESP (folder of the design), OUT (json)."""
import json, os, sys
import numpy as np
S = "SCRATCH"; sys.path[:0] = [S + "/tools_real"]
from marks import marks_of
RESP = os.environ.get("RESP", "/dev/shm/d/lay/resp")


def rows_of(args):
    d = json.load(open(RESP + "/design.json")); names = d["names"]; cam = np.array([n.startswith("cam ") for n in names]); rows = []
    for a in args:
        kit, task = a.split("=")
        for f, kind, reader, real, lean, fine in marks_of(task, kit):
            if kind == "real": rows.append((kit, reader, None, None, None, real, lean, fine, None)); continue
            r, q = (int(x) for x in f.split("_")[1:3]); rows.append((kit, reader, r, q, d["eye"][r], real, lean, fine, np.array(d["signs"][r]) * np.where(cam, 1 - 2 * q, 1)))
    return rows, names


def fit(rows, names, y, ridge=0.0):
    X = np.array([r[8] for r in rows], float) / 2; eyes = sorted({r[4] for r in rows}); E = np.array([[r[4] == e for e in eyes] for r in rows], float); readers = sorted({(r[0], r[1]) for r in rows}); B = np.array([[(r[0], r[1]) == k for k in readers] for r in rows], float)
    A = np.hstack([X, E, B[:, 1:]]); P = np.diag([ridge] * X.shape[1] + [1e-6] * (E.shape[1] + B.shape[1] - 1)); C = np.linalg.inv(A.T @ A + P); b = C @ A.T @ y; res = y - A @ b; df = len(y) - np.linalg.matrix_rank(A); s2 = (res ** 2).sum() / max(df, 1)
    return b[:X.shape[1]], np.sqrt(s2 * np.diag(C)[:X.shape[1]]), dict(zip(eyes, b[X.shape[1]:X.shape[1] + len(eyes)])), np.sqrt(s2), df


if __name__ == "__main__":
    rows, names = rows_of(sys.argv[1:]); mine = [r for r in rows if r[2] is not None]; real = [r for r in rows if r[2] is None]
    print(f"mine: called real {sum(r[5] for r in mine)} of {len(mine)}, leaning {np.mean([r[6] for r in mine]):.0f}, fine {np.mean([r[7] for r in mine]):.0f};  saved: {sum(r[5] for r in real)} of {len(real)}, {np.mean([r[6] for r in real]):.0f}, {np.mean([r[7] for r in real]):.0f}")
    for what, y in (("mean of leaning and fine", np.array([(r[6] + r[7]) / 2 for r in mine])), ("leaning", np.array([r[6] for r in mine], float)), ("fine", np.array([r[7] for r in mine], float))):
        b, se, eyes, s, df = fit(mine, names, y); o = np.argsort(-np.abs(b / se)); print(f"\n{what}: left over {s:.1f} with {df} degrees of freedom; eyes " + " ".join(f"{e} {v - np.mean(list(eyes.values())):+.1f}" for e, v in eyes.items()))
        for j in o[: 37 if what.startswith("mean") else 12]: print(f"  {names[j]:12s} {b[j]:+5.1f} +- {se[j]:.1f}  t {b[j] / se[j]:+.1f}   called real: low {sum(r[5] for r in mine if r[8][j] < 0)}, high {sum(r[5] for r in mine if r[8][j] > 0)}")
    if os.environ.get("OUT"): b, se, *_ = fit(mine, names, np.array([(r[6] + r[7]) / 2 for r in mine])); json.dump({n: [float(x), float(s)] for n, x, s in zip(names, b, se)}, open(os.environ["OUT"], "w"), indent=1)
