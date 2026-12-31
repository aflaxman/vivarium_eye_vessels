import sys; sys.path.insert(0,'/dev/shm/d/hunt/work_single')
from vessel_numbers import *
H='/dev/shm/d/hunt/'; hp=lambda a: nd.gaussian_filter(a,.8)-nd.gaussian_filter(a,4.)
def num(I,Up):
    M=dark_middle(I); d=nd.distance_transform_edt(~M); out=d>5; L,_=lines(I); q=np.concatenate([l['q'] for l in L]); pk=np.concatenate([l['b'] for l in L]); w=nd.map_coordinates(d,q.T,order=1,mode='nearest')>5
    op=nd.grey_opening(nd.gaussian_filter(Up,0.7),footprint=np.hypot(*np.mgrid[-3:4,-3:4])<=2.6); wide=nd.binary_opening(op>np.percentile(op[out],90)); dw=nd.distance_transform_edt(~wide); far=w&(nd.map_coordinates(dw,q.T,order=1)>5); h=hp(Up); hu=nd.map_coordinates(h,q.T,order=1); hi,lo=np.quantile(hu[far],[.85,.4]); o=out&(dw>5); a,b=np.quantile(h[o],[.85,.4])
    return pk[far&(hu>hi)].mean()/pk[far&(hu<lo)].mean(), I[o&(h>a)].mean()/I[o&(h<b)].mean(), np.corrcoef(hp(I)[o],h[o])[0,1], (far&(hu>a)).sum()/(o&(h>a)).sum()/((far&(hu<b)).sum()/(o&(h<b)).sum())
V={'dimmed to 0.75 alone':(0,.25),'0.03 off and dimmed to 0.80':(.03,.2),'0.05 off and dimmed to 0.85':(.05,.15),'0.04 off and dimmed to 0.82':(.04,.18)}; R={v:[] for v in V}
for i in (1,7,13,19):
    I=load(f'{H}made/{i:02d}_deep.png'); Up=load(f'{H}made/{i:02d}_upper.png'); h=hp(Up); s=np.clip(h/np.percentile(h,85),0,1)
    for v,(b,c) in V.items(): R[v].append(num(np.round(np.clip(I-b*h,0,None)*(1-c*s)),Up))
print('line level under a thin upper line / between; ground the same; fine correlation; line length per area the same      (real 0.830 0.914 -0.019 0.993)')
for v in V: print(f'{v:32s}',np.mean(R[v],0).round(3),flush=True)
