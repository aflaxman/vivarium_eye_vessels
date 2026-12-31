from rows_over_columns import *
from base import path,auc
def num(p):
    a=load(p); t=tissue(a,5,3); f=flat(a); o={}
    for fr in (0.02,0.04,0.065,0.10):
        y,x,an=ridges(f,1.7,fr,t); s=np.abs(np.sin(an)); o[f'tissue strongest {fr}']=(s<np.sin(np.pi/8)).sum()/max((s>np.cos(np.pi/8)).sum(),1)
    m=nd.binary_erosion(middle(a),iterations=6)
    if m.sum()>1500:
        for sg in (1.0,1.7):
            y,x,an=ridges(f,sg,0.065,m); s=np.abs(np.sin(an)); o[f'middle s{sg}']=(s<np.sin(np.pi/8)).sum()/max((s>np.cos(np.pi/8)).sum(),1)
    y,x,an=ridges(f,1.2,0.085,t); g=nd.gaussian_filter(a,1.0); v=g[np.clip(np.round(y).astype(int),0,299),np.clip(np.round(x).astype(int),0,299)]; s=np.abs(np.sin(an)); o['grey on row lines over grey on column lines']=v[s<np.sin(np.pi/8)].mean()/v[s>np.cos(np.pi/8)].mean()
    return o
r=[num(path('real',n)) for n in range(1,35)]; m=[num(path('made',n)) for n in range(1,25)]
for k in r[0]:
    u=np.array([q.get(k,np.nan) for q in r]); v=np.array([q.get(k,np.nan) for q in m]); print(f'{k:45s} real {np.nanmean(u):.3f}+-{np.nanstd(u):.3f} made {np.nanmean(v):.3f}+-{np.nanstd(v):.3f} AUC {auc(u,v):.3f}')
