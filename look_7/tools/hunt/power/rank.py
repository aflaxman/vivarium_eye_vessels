"""rank.py PREFIX N : the statistics of the battery by how far their AUC lies from a half"""
import sys, glob, numpy as np
from common import *
pre = sys.argv[1]; top = int(sys.argv[2]); pat = sys.argv[3] if len(sys.argv) > 3 else ''
F = [np.load('%s_%02d.npz' % (pre, i)) for i in range(len(HALF1))]
names = [k for k in F[0].files if pat in k]
X = np.array([[float(f[k]) for k in names] for f in F]); y = np.array([h.startswith('made') for h in HALF1])
rows = []
for j, k in enumerate(names):
    r, m = X[~y, j], X[y, j]
    if not np.isfinite(X[:, j]).all(): continue
    rows.append((abs(auc(r, m) - .5), auc(r, m), k, r.mean(), r.std(ddof=1), m.mean(), m.std(ddof=1)))
rows.sort(reverse=True)
for q in rows[:top]: print('%.3f  %-32s real %9.4f (%.4f)  made %9.4f (%.4f)' % q[1:])
