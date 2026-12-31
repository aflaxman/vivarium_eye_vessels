"""how the deep picture goes with the superficial one: finer classes, several ways to smooth, and the best single number"""
import numpy as np
from common import *
from scipy import ndimage as ndi
out={}
def put(k,v): out.setdefault(k,[]).append(float(v))
y=np.array([h.startswith('made') for h in HALF1])
n=300; inner=np.zeros((n,n),bool); inner[12:-12,12:-12]=True
CUR={'real':[], 'made':[]}
for h in HALF1:
    a=load(ROOT+h+'_deep.png'); u=load(ROOT+h+'_upper.png'); d=distance(a); o=inner&(d>40); b=(a==0)
    for S in (1,2,3,5):
        us=ndi.gaussian_filter(u,S); Q=np.percentile(us[o],np.arange(0,101,10)); Q[0]=-1; Q[-1]=1e9
        z=[b[o&(us>Q[i])&(us<=Q[i+1])].mean()/b[o].mean() for i in range(10)]; me=[a[o&(us>Q[i])&(us<=Q[i+1])].mean()/a[o].mean() for i in range(10)]
        if S==3: CUR[h[:4]].append(z+me)
        put('S%d black share: darkest third of the superficial / its 6th-7th tenth'%S,np.mean(z[:3])/np.mean(z[5:7]))
        put('S%d black share: tenth 1-2 / tenth 7-8'%S,np.mean(z[:2])/np.mean(z[6:8]))
        put('S%d mean grey: tenth 7-8 / tenth 1-2'%S,np.mean(me[6:8])/np.mean(me[:2]))
        s=o&(us<Q[7]); put('S%d cc of black and the superficial below its 70th percentile'%S,np.corrcoef(us[s],b[s])[0,1]); put('S%d cc of grey and the superficial below its 70th percentile'%S,np.corrcoef(us[s],a[s])[0,1])
    # displaced: is the tie at the same place?
    us=ndi.gaussian_filter(u,2); q7=np.percentile(us[o],70)
    for k in (4,8,15): 
        U=np.roll(us,k,1); s=o&(U<q7); put('displaced by %d px: cc of grey and the superficial below its 70th percentile'%k,np.corrcoef(U[s],a[s])[0,1])
for k,v in out.items():
    v=np.array(v); r,m=v[~y],v[y]
    print('%.3f  %-78s real %8.4f (%.4f) made %8.4f (%.4f)'%(auc(r,m),k,r.mean(),r.std(ddof=1),m.mean(),m.std(ddof=1)))
print('black share by tenths of the superficial brightness (over the mean), real / made; then mean grey')
for t in ('real','made'): print(t,np.mean(CUR[t],0).round(3))
