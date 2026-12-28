"""400 crowns grown alone with the defaults of the package: what share of a crown's length stands on its trunk, how many arms leave the foot, how long a crown is."""
import sys
import numpy as np
from vivarium_eye_vessels.retina import bed_params, crowns, tissue, capillaries
p = bed_params.PARAMS
rule = crowns.Rule()
old = crowns.Rule(arms=(9,13), long=.32, unequal=.45, trunk=(.12,.35))
n = 400
names = tissue.hash_u64(tissue.seed_key(1), np.uint64(777), np.arange(n), any_stream=True)
x = 2.0*np.arange(n); y = np.zeros(n)
for label, r in (('now', rule), ('before', old)):
    g = crowns.grow(names, x, y, lambda a, b: np.ones(np.shape(a), bool), 0.0065, r)
    parent = np.asarray(g.parent); gx=np.asarray(g.x); gy=np.asarray(g.y)
    foot = np.arange(len(parent))
    for _ in range(12):
        foot = np.where(parent[foot] >= 0, parent[foot], foot)
    # full pointer jumping
    onto = np.where(parent >= 0, parent, np.arange(len(parent)))
    root = onto.copy()
    while True:
        nxt = root[root]
        if (nxt == root).all(): break
        root = nxt
    length = np.where(parent >= 0, np.hypot(gx-gx[onto], gy-gy[onto]), 0.0)
    # first piece from the foot by which every node hangs
    first = np.arange(len(parent))
    isfirst = (parent >= 0) & (parent[onto] < 0)
    up = np.where(isfirst | (parent < 0), np.arange(len(parent)), onto)
    while True:
        nxt = up[up]
        if (nxt == up).all(): break
        up = nxt
    shares, leave, total = [], [], []
    for k in np.flatnonzero(parent < 0):
        mine = np.flatnonzero(root == k)
        t = length[mine].sum()
        begins = mine[(parent[mine] == k)]
        leave.append(len(begins)); total.append(t)
        if len(begins):
            trunk = begins.min()   # the trunk is laid before every arm
            shares.append(length[mine][up[mine] == trunk].sum()/t)
        else: shares.append(0.0)
    q = lambda v: np.round(np.percentile(v, (10, 50, 90)), 3)
    print(label, 'share on the trunk', q(shares), 'leave the foot', q(leave), np.mean(leave), 'mm of a crown', q(total), np.mean(total))
    print('  counts leaving', np.bincount(leave))
