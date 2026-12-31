import importlib,sys; from base import *
from f2 import joints
K=['joints_per_mm','alone_lines','closed_cells','crosswise_near','parallel_beside','dark_surround','rows_over_columns']; F={k:importlib.import_module(k).number for k in K}
real={k:np.array([float(l.split()[-1]) for l in open(f'half1_{k}.txt')][:34]) for k in K}
def cut(a,share,rs,where='side'):
    J,*_=joints(a,0.7,34); b=a.copy(); Y,X=np.mgrid[:300,:300]; n=0
    for cy,cx,dd,arms in J:
        if len(arms)<3 or rs.rand()>share: continue
        th=np.array([r[0] for r in arms[:3]]); op=[abs((th[(u+1)%3]-th[(u+2)%3]+np.pi)%(2*np.pi)-np.pi) for u in range(3)]; u=int(np.argmax(op)); px=arms[u][4]; y,x=px[min(1,len(px)-1)]
        s=(slice(max(y-5,0),y+6),slice(max(x-5,0),x+6)); b[s]*=1-0.95*np.exp(-((Y[s]-y)**2+(X[s]-x)**2)/2); n+=1
    return b,n
rs=np.random.RandomState(3); ns=range(1,25,2)
print('real first half   ',{k:round(float(real[k].mean()),3) for k in K})
for share in (0.4,):
    R={k:[] for k in K}; c=[]
    for n in ns:
        a=load(f'fix/{n:02d}_deep.png'); b,m=cut(a,share,rs) if share else (a,0); c.append(m)
        for k in K: R[k].append(F[k](b))
    print('made with the mean power of the real ones, %2d%% of side arms cut (%d a picture)'%(share*100,np.mean(c)),{k:(round(float(np.nanmean(v)),3),'AUC %.2f'%auc(real[k],v)) for k,v in R.items()},flush=True)
