"""check.py HALF NAME [NAME ...]: runs the programs on one half and prints mean, spread and AUC of every column"""
import subprocess, sys, numpy as np
from lib import *
half = sys.argv[1]; L = (REAL1, MADE1) if half == '1' else (REAL2, MADE2)
for n in sys.argv[2:]:
    T = []
    for q in L:
        o = subprocess.run(['/opt/vml/bin/python', '-B', n + '.py'] + q, capture_output=True, text=True)
        if o.returncode: print(o.stderr[-800:])
        T.append(np.array([[float(v) for v in l.split()[1:]] for l in o.stdout.strip().splitlines()]))
    np.savez(f'rows_{n}_half{half}.npz', real=T[0], made=T[1])
    for j in range(T[0].shape[1]):
        r, m = T[0][:, j], T[1][:, j]; print(f'half {half} {n if j == 0 else "   column " + str(j + 1):26s} real {r.mean():.4f} ({r.std(ddof=1):.4f}) n {len(r)}  made {m.mean():.4f} ({m.std(ddof=1):.4f}) n {len(m)}  AUC {auc(r, m):.3f}')
