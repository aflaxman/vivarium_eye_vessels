"""which.py NUMBERS.json[,MORE.json] FAMILY[,FAMILY] : which few measures of shape.py tell a family from the real scans best, one by one and together (sparse logistic regression, left-out eyes); /opt/vml/bin/python."""
import json, sys, warnings
warnings.filterwarnings("ignore")
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.metrics import roc_auc_score
D = {}
for f in sys.argv[1].split(","):
    for k, v in json.load(open(f)).items(): D.setdefault(k, {}).update(v)
R = D["real"]; names = list(next(iter(R.values())))
for fam in sys.argv[2].split(","):
    F = D[fam]; X = np.array([[v[n] for n in names] for v in R.values()] + [[v[n] for n in names] for v in F.values()], float); y = np.r_[np.ones(len(R)), np.zeros(len(F))]; g = [("good020" if k == "good062" else k) for k in R] + [k.split("_")[0] for k in F]; g = np.unique(g, return_inverse=True)[1]
    X = np.where(np.isfinite(X), X, np.nanmedian(X[:len(R)], 0)); q = np.percentile(X[:len(R)], [25, 50, 75], 0); Z = np.clip((X - q[1]) / np.maximum((q[2] - q[0]) / 1.349, 1e-9), -6, 6)
    one = sorted(((max(a, 1 - a), n, np.median(Z[y == 0, i])) for i, n in enumerate(names) for a in [roc_auc_score(y, Z[:, i])]), reverse=True)[:10]; print(fam, "one by one:", ", ".join(f"{n} {a:.2f} ({m:+.1f})" for a, n, m in one))
    for C in (0.02, 0.05, 0.1, 0.3):
        out = np.zeros(len(y))
        for tr, te in StratifiedGroupKFold(5, shuffle=True, random_state=1).split(Z, y, g): out[te] = LogisticRegression(penalty="l1", C=C, solver="liblinear", class_weight="balanced").fit(Z[tr], y[tr]).decision_function(Z[te])
        m = LogisticRegression(penalty="l1", C=C, solver="liblinear", class_weight="balanced").fit(Z, y); w = m.coef_[0]; o = np.argsort(-np.abs(w)); print(f"  C {C}: told apart {roc_auc_score(y, out):.2f} with " + ", ".join(f"{names[i]} {w[i]:+.2f}" for i in o if abs(w[i]) > 1e-6))
