import numpy as np
import n1_imprint as n1, n5_uneven as n5
from scipy import ndimage as ndi
D='/dev/shm/d/hunt/'; n=300; yy,xx=np.mgrid[:n,:n]
def peaks(f,cx,cy,r=6):
    a=n1.load(D+f+'_deep.png'); s=a[cy-r:cy+r+1,cx-r:cx+r+1]; i=np.unravel_index(s.argmax(),s.shape); return cx-r+int(i[1]),cy-r+int(i[0]),int(s.max()),round(float(s.max()/a[n1.frame(a,12)&(n1.distance(a)>10)].mean()),1)
print('beads made/09',peaks('made/09',117,48),peaks('made/09',87,71),' made/18',peaks('made/18',140,75),' real/11 trunk',peaks('real/11',200,81),peaks('real/11',203,96))
for f in ('made/24','made/09','made/03','real/11','real/20','real/03'):
    a=n1.load(D+f+'_deep.png'); d=n1.distance(a); reg=n1.frame(a,4)&(d>12); a=a/a[reg].mean(); c=n5.crest(a); dt=ndi.distance_transform_edt(~c); ok=n1.frame(a,20)&(d>40); pk=np.argwhere((dt==ndi.maximum_filter(dt,15))&ok&(dt>5.9)); pk=sorted(pk.tolist(),key=lambda p:-dt[tuple(p)])
    print(f,'gaps without a line, radius px at (x,y):',[(p[1],p[0],round(float(dt[tuple(p)]),1)) for p in pk[:4]],' gaps above 6 px a mm2: %.2f'%(len(pk)/(ok.sum()*1e-4)))
# beneath wide superficial vessels: picture by picture, the largest vessel's middle
for k,N in (('real',34),('made',24)):
    L=[]
    for i in range(1,N+1):
        a=n1.load(D+'%s/%02d_deep.png'%(k,i)); u=n1.load(D+'%s/%02d_upper.png'%(k,i)); d=n1.distance(a); us=ndi.gaussian_filter(u,2.5); w=n1.frame(a,25)&(d>25)
        l95=ndi.percentile_filter(a,95,size=15); m=l95[w].mean(); s=np.where(w&(us>np.percentile(us[w],98)),l95/m,np.nan)
        q=np.nanargmin(s) if k=='real' else np.nanargmax(s); p=np.unravel_index(q,s.shape); L.append((round(float(s[p]),2),'%s/%02d'%(k,i),int(p[1]),int(p[0])))
    L.sort(reverse=(k=='made')); print(k,'on a superficial vessel, 95th percentile within 0.15 mm over the mean of such:',L[:5])
# upright lines
g=np.zeros((21,21)); Y,X=np.mgrid[-10:11,-10:11]; ker=(np.exp(-X**2/2/1.2**2)-.5*np.exp(-X**2/2/2.4**2))*(np.abs(Y)<=10); ker-=ker.mean()
for k in ('real/11','real/29','real/20','real/01','made/18','made/01','made/22','made/24'):
    a=n1.load(D+k+'_deep.png'); r=ndi.convolve(a,ker); ok=n1.frame(a,25)&(n1.distance(a)>15); p=np.unravel_index(np.where(ok,r,-1e9).argmax(),r.shape); cx,cy=int(p[1]),int(p[0])
    seg=a[cy-10:cy+11,cx-4:cx+5]; com=(seg**2*np.arange(-4,5)).sum(1)/(seg**2).sum(1); dd=com[1:-1]-(com[:-2]+com[2:])/2
    print(k,'the plainest upright line at',cx,cy,' its jitter from row to row %.2f px'%dd.std())
