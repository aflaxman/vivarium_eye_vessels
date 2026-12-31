"""places to show: for each number the window where it is plainest, in the first half"""
import numpy as np
import n1_imprint as n1, n4_points as n4, n5_uneven as n5, n8_beneath as n8
from scipy import ndimage as ndi
n=300; yy,xx=np.mgrid[:n,:n]
def best(score,ok,big=True):
    s=np.where(ok,score,-1e9 if big else 1e9); i=np.unravel_index(s.argmax() if big else s.argmin(),s.shape); return int(i[1]),int(i[0]),round(float(s[i]),3)
def lcc(a,u,o,S):
    g=lambda q: ndi.gaussian_filter(q*o,S)/np.maximum(ndi.gaussian_filter(o.astype(float),S),1e-3)
    ma,mu=g(a),g(u); return (g(a*u)-ma*mu)/np.sqrt((g(a*a)-ma**2)*(g(u*u)-mu**2)+1e-9)
SK={'real':[],'made':[]}; TOP={'real':[],'made':[]}
for k,N in (('real',34),('made',24)):
    for i in range(1,N+1):
        f='/dev/shm/d/hunt/%s/%02d'%(k,i); a=n1.load(f+'_deep.png'); u=n1.load(f+'_upper.png'); d=n1.distance(a); o=n1.frame(a,12)&(d>25); us=ndi.gaussian_filter(u,1); far=n1.frame(a,30)&(d>45)
        l=a-ndi.convolve(a,np.array([[.5,0,.5]])); SK[k].append([n4.skew(l[d<-t]) for t in (10,20,30,40)])
        q=np.percentile(us[o],85); uu=np.minimum(us,q)
        TOP[k].append(('%s/%02d'%(k,i),best(lcc(a,uu,o,12),far)))
    print(k,'skewness of the noise more than 0.1, 0.2, 0.3, 0.4 mm inside:',np.mean(SK[k],0).round(3),'sd',np.std(SK[k],0,ddof=1).round(3))
    print('   tie to the superficial, the highest local correlation:',sorted(TOP[k],key=lambda t:-t[1][2])[:4], ' mean of the highest',round(float(np.mean([t[1][2] for t in TOP[k]])),3))
from common import auc
R,M=np.array(SK['real']),np.array(SK['made']); print('AUC',[round(auc(R[:,j],M[:,j]),3) for j in range(4)])
# uneven: windows of 0.8 mm with the greatest and the least spread of the line density
for k,N in (('real',34),('made',24)):
    L=[]
    for i in range(1,N+1):
        a=n1.load('/dev/shm/d/hunt/%s/%02d_deep.png'%(k,i)); d=n1.distance(a); reg=n1.frame(a,4)&(d>12); c=n5.crest(a/a[reg].mean()).astype(float)
        w=reg.astype(float); g=ndi.gaussian_filter(c*w,4)/np.maximum(ndi.gaussian_filter(w,4),1e-3); g/=c[reg].mean()
        v=ndi.gaussian_filter((g-1)**2*w,20)/np.maximum(ndi.gaussian_filter(w,20),1e-3); far=n1.frame(a,40)&(d>45); L.append((best(v,far),'%s/%02d'%(k,i)))
        gap=best(g,n1.frame(a,20)&(d>40),False); 
    L.sort(key=lambda t:-t[0][2]); print(k,'spread of line density in a window: greatest',L[:3],' middle',L[len(L)//2])
# points in the middle
for f in ('made/03','made/09','made/22','made/18','real/11','real/20'):
    a=n1.load('/dev/shm/d/hunt/%s_deep.png'%f); d=n1.distance(a); c=d<-10; mc=a[c].mean(); s=a-np.maximum(np.roll(a,1,1),np.roll(a,-1,1)); p=np.argwhere((s>2.5*mc)&c); print(f,'points in the middle',len(p),[(int(x),int(y),int(a[y,x])) for y,x in p[:8]],'mean of the middle %.1f'%mc)
