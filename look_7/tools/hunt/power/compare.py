import sys, numpy as np
from common import auc
for p in sys.argv[2:]:
    L=[l.split() for l in open('res_%s_h%s.txt'%(p,sys.argv[1]))]; r=np.array([float(v) for f,v in L if '/real/' in f]); m=np.array([float(v) for f,v in L if '/made/' in f])
    print('%-14s half %s  n %d %d  AUC %.3f  real %.4f (%.4f) [%.3f..%.3f]  made %.4f (%.4f) [%.3f..%.3f]'%(p,sys.argv[1],len(r),len(m),auc(r,m),r.mean(),r.std(ddof=1),r.min(),r.max(),m.mean(),m.std(ddof=1),m.min(),m.max()))
