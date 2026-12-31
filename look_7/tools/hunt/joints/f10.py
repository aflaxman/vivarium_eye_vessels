from base import *
def ac(f,m,dy,dx):
    """correlation of the picture with itself moved by dy,dx, only where both places lie in m"""
    H_,W=f.shape; ys=slice(max(0,dy),H_+min(0,dy)); xs=slice(max(0,dx),W+min(0,dx)); ys2=slice(max(0,-dy),H_+min(0,-dy)); xs2=slice(max(0,-dx),W+min(0,-dx))
    k=m[ys,xs]&m[ys2,xs2]; u=f[ys,xs][k]; v=f[ys2,xs2][k]; mu=f[m].mean(); return ((u-mu)*(v-mu)).mean()/f[m].var()
def numbers(p):
    a=load(p); t,d=tissue(a); o={}; f=a/np.maximum(nd.gaussian_filter(a,12),4); m=middle(a); mi=nd.binary_erosion(m,iterations=6)
    for nm,mm in (('t',t),('mid',mi)):
        if mm.sum()<1500: 
            continue
        for k in (1,2,3,4,5,6): o[f'{nm}_x{k}']=ac(f,mm,0,k); o[f'{nm}_y{k}']=ac(f,mm,k,0)
        for k in (1,2,3,4): o[f'{nm}_d{k}']=(ac(f,mm,k,k)+ac(f,mm,k,-k))/2
        o[f'{nm}_x1-y1']=o[f'{nm}_x1']-o[f'{nm}_y1']; o[f'{nm}_x2-y2']=o[f'{nm}_x2']-o[f'{nm}_y2']
        # black share, spread, skew of the grain
        v=a[mm]; o[nm+'_black']=(v<=2).mean(); o[nm+'_mean']=v.mean(); o[nm+'_cv']=v.std()/max(v.mean(),1e-6)
    # two-dimensional power by direction and wavelength in the tissue (Hann windows of 64 pixels)
    w=np.hanning(64)[:,None]*np.hanning(64)[None]; P=0; n=0
    for y in range(4,300-68,32):
        for x in range(4,300-68,32):
            if t[y:y+64,x:x+64].mean()>0.95:
                q=f[y:y+64,x:x+64]; P=P+np.abs(np.fft.fft2((q-q.mean())*w))**2; n+=1
    fy,fx=np.meshgrid(np.fft.fftfreq(64),np.fft.fftfreq(64),indexing='ij'); fr=np.hypot(fy,fx); an=np.degrees(np.arctan2(np.abs(fy),np.abs(fx)))
    tot=P[(fr>0.02)&(fr<0.5)].sum()
    for lo,hi in ((0.02,.08),(.08,.125),(.125,.17),(.17,.22),(.22,.3),(.3,.4),(.4,.5)):
        r=(fr>=lo)&(fr<hi); o[f'pow_{lo}-{hi}']=P[r].sum()/tot
        for n1,a1,a2 in (('alongx',0,22.5),('oblique',22.5,67.5),('alongy',67.5,90.1)): o[f'pow_{lo}-{hi}_{n1}']=P[r&(an>=a1)&(an<a2)].mean()/P[r].mean()
    return o
