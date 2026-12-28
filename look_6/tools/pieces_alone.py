"""pieces_alone.py A.pkl B.pkl [half side mm] : the length of the pieces of each bed that one of two networks of a field has and the other has not, within a square about the centre."""
import pickle, sys
import numpy as np
A, B = (pickle.load(open(p, "rb")) for p in sys.argv[1:3])
half = float(sys.argv[3]) if len(sys.argv) > 3 else 1.5


def pieces(net):
    nd, sg, meta, _ = net
    x, y = (nd[k].to_numpy(float) for k in ("x", "y"))
    a, b = sg["a"].to_numpy(), sg["b"].to_numpy()
    cx, cy = meta["field"]["centre"]
    mx, my = 0.5 * (x[a] + x[b]) - cx, 0.5 * (y[a] + y[b]) - cy
    keep = (abs(mx) < half) & (abs(my) < half)
    r = lambda v: np.rint(v * 1e4).astype(np.int64)
    p, q = np.column_stack([r(x[a]), r(y[a])]), np.column_stack([r(x[b]), r(y[b])])
    swap = (p[:, 0] > q[:, 0]) | ((p[:, 0] == q[:, 0]) & (p[:, 1] > q[:, 1]))
    p[swap], q[swap] = q[swap], p[swap].copy()
    return {(int(l), *u, *v): float(w) for l, u, v, w, k in zip(sg["bed"], p.tolist(), q.tolist(), np.hypot(x[a] - x[b], y[a] - y[b]), keep) if k}


if __name__ == "__main__":
    a, b = pieces(A), pieces(B)
    for bed in sorted({k[0] for k in a} | {k[0] for k in b}):
        la, lb = {k: v for k, v in a.items() if k[0] == bed}, {k: v for k, v in b.items() if k[0] == bed}
        print("bed", bed, "mm", round(sum(la.values()), 1), round(sum(lb.values()), 1), "alone in A", round(sum(v for k, v in la.items() if k not in lb), 2), "alone in B", round(sum(v for k, v in lb.items() if k not in la), 2))
