import numpy as np, importlib
from scipy import ndimage as ndi
M={k:importlib.import_module(k) for k in ('n1_imprint','n2_tail','n3_beads','n4_points','n5_uneven','n6_along_x','n7_row_shift','n8_beneath')}
rng=np.random.default_rng(1); n=300; yy,xx=np.mgrid[:n,:n]; dark=np.hypot(xx-150,yy-150)<50
def lines(angle,gap=7,jit=0,noise=6):
    t=np.deg2rad(angle); c=xx*np.sin(t)+yy*np.cos(t)
    a=np.zeros((n,n)); p=-450.
    while p<450: a+=100*np.exp(-(c-p)**2/2/1.2**2); p+=max(3,gap+jit*rng.normal())
    a[dark]=0; return np.clip(a+rng.normal(0,noise,(n,n))+10,0,255)
L=lambda k: M[k].number
print('n6 lines along x drawn',L('n6_along_x')(lines(0)),' along y',L('n6_along_x')(lines(90)),' noise',L('n6_along_x')(np.where(dark,2,30)+rng.normal(0,1,(n,n))))
print('n5 even lines',L('n5_uneven')(lines(30)),' uneven lines',L('n5_uneven')(lines(30,jit=3)))
a=lines(90); r=np.array([np.interp(np.arange(n)+s,np.arange(n),row) for s,row in zip(rng.normal(0,.5,n),a)])
print('n7 upright lines',L('n7_row_shift')(a),' the same, each row shifted by 0.5 px rms',L('n7_row_shift')(r),' of normal numbers with sd 0.5*sqrt2 above 0.5: 0.48')
b=lines(20); c=b.copy(); i=rng.integers(0,n,(2,900)); c[i[0],i[1]]*=1.8
print('n3 even lines',L('n3_beads')(b),' with bright points',L('n3_beads')(c)); print('n2 even',L('n2_tail')(b),' with bright points',L('n2_tail')(c))
print('n4 even noise',L('n4_points')(b),' with bright points in the middle',L('n4_points')(np.where(dark&(rng.random((n,n))<.01),60,b)),M['n4_points'].count(np.where(dark&(rng.random((n,n))<.01),60,b)))
p='/dev/shm/d/hunt/'; ld=M['n1_imprint'].load
for k in ('real/11','made/18'):
    d,u=ld(p+k+'_deep.png'),ld(p+k+'_upper.png'); u2=ld(p+'real/20_upper.png')
    print('n1',k,L('n1_imprint')(d,u),' with the superficial picture of another eye',L('n1_imprint')(d,u2),' deep + 0.1 superficial',L('n1_imprint')(d+.1*u,u)); print('n8',k,L('n8_beneath')(d,u),' with that of another eye',L('n8_beneath')(d,u2))
