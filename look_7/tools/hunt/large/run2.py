import sys, pickle, time
from bat2 import *
k = int(sys.argv[1]); n = 2
L = [('real', i, p) for i, p in enumerate(REAL1)] + [('made', i, p) for i, p in enumerate(MADE1)]
t = time.time(); res = []
for j, (nm, i, p) in enumerate(L):
    if j % n == k: res.append((nm, i, feats(load(p))))
pickle.dump(res, open(f'bat2_{k}.pkl', 'wb')); print(k, time.time() - t)
