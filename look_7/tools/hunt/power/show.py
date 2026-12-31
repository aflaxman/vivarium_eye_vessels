import sys, glob, numpy as np
from common import *
F=[np.load(f) for f in sorted(glob.glob(sys.argv[1]+'_*.npz'))]
y=np.concatenate([f['y'] for f in F]); X=np.concatenate([f['X'] for f in F],1)
print(len(y),y.sum())
for k,v in zip(F[0]['names'],X):
    r,m=v[~y],v[y]; print('%.3f  %-58s real %8.4f (%.4f) made %8.4f (%.4f)'%(auc(r,m),k,r.mean(),r.std(ddof=1),m.mean(),m.std(ddof=1)))
