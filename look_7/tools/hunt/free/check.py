# runs the eight programs on a half; python check.py first|second program...
import sys, subprocess, json, numpy as np
sys.path.insert(0,'/dev/shm/d/hunt/work_free')
from load import first, second
from sklearn.metrics import roc_auc_score
half=sys.argv[1]; r,m=(first if half=='first' else second)(); y=np.r_[np.zeros(len(r)),np.ones(len(m))]
for f in sys.argv[2:]:
    out=subprocess.run([sys.executable,'-B',f]+r+m,capture_output=True,text=True); 
    if out.returncode: print(f,out.stderr[-400:]); continue
    v=np.array([float(l.split()[-1]) for l in out.stdout.strip().splitlines()]); assert len(v)==len(y)
    json.dump(v.tolist(),open(f'/dev/shm/d/hunt/work_free/{half}_{f[:-3]}.json','w'))
    a,b=v[y==0],v[y==1]; g=b.reshape(-1,2).mean(1); print(f'{half} {f:14s} real {a.mean():.4f} ({a.std(ddof=1):.4f}) made {b.mean():.4f} ({b.std(ddof=1):.4f}) auc {roc_auc_score(y,v):.3f} | made by pairs {np.round(g,3).tolist()}',flush=True)
