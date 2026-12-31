"""more.py : the statistics of a set of deep pictures as a dictionary (files, names, v): those of all_stats.py, joined by those of more_stats.py (NAME.more.npz beside NAME.npz) where env MORE is set; and the groups of the numbers."""
import os
import numpy as np
from layout_answer import groups_of


def key(p): p = str(p); return os.path.basename(os.path.dirname(p)) + "/" + os.path.basename(p)


def loaded(p):
    z = np.load(p, allow_pickle=True); f, n, v = z["files"], z["names"], z["v"]
    if os.environ.get("MORE"): q = np.load(p[:-4] + ".more.npz", allow_pickle=True); at = {key(k): i for i, k in enumerate(q["files"])}; v = np.hstack([v, q["v"][[at[key(k)] for k in f]]]); n = np.r_[n, q["names"]]
    return {"files": f, "names": n, "v": v}


def all_groups(names):
    g = groups_of(names)
    if os.environ.get("MORE"): g.update({k: np.array([str(x).startswith(k + " ") for x in names]) for k in ("ring", "hist", "curl")})
    return g
