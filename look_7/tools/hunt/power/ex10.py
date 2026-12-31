"""do neighbouring lines run parallel: the order of the directions within a window; at which size, and how the order falls with the distance"""
import sys, numpy as np
from common import *
from scipy import ndimage as ndi
out={}
def put(k,v): out.setdefault(k,[]).append(float(v))
H=HALF1[int(sys.argv[1]):int(sys.argv[2])]
y=np.array([h.startswith('made') for h in H])
n=300; inner=np.zeros((n,n),bool); inner[15:-15,15:-15]=True
def orient(a,sig):
    """doubled direction of the line at every place, with its strength: from the second derivatives at sig"""
    g=ndi.gaussian_filter
    xx=g(a,sig,order=(0,2)); yy=g(a,sig,order=(2,0)); xy=g(a,sig,order=(1,1))
    # the Hessian turned by the line: z = (yy - xx) - 2i xy ; a line along x has yy strongly negative -> angle 180 of the wave, line direction 0
    return (xx-yy)-2j*xy
def test():
    yy,xx=np.mgrid[:300,:300]
    for t in (0,30,90,135):
        r=np.deg2rad(t); c=xx*np.sin(r)+yy*np.cos(r); a=50+50*np.cos(2*np.pi*c/8)
        z=orient(a,1.5); m=(a>90); print('drawn',t,'found',(np.degrees(np.angle(z[m].sum()))/2)%180)
test()
for h in H:
    a=load(ROOT+h+'_deep.png'); d=distance(a); w=inner&(d>12); mean=a[w].mean()
    s=ndi.gaussian_filter(a,.8); 
    for sig in (2.0,):
        z=orient(a,sig)
        # only on bright lines: the curvature is negative along the wave
        lap=ndi.gaussian_laplace(a,sig); on=(lap<0)&w
        for nm,q in (('all',np.abs(z)),):
            u=np.where(on,z/np.maximum(np.abs(z),1e-9)*q,0); q=np.where(on,q,0)
            for S in (3,6,10,16):
                U=ndi.gaussian_filter(u.real,S)+1j*ndi.gaussian_filter(u.imag,S); Q=ndi.gaussian_filter(q,S)
                R=np.abs(U)/np.maximum(Q,1e-9)
                for wn,o in (('',on&w),(' d<0.4',on&w&(d<40)),(' d>=0.4',on&w&(d>=40))):
                    if nm=='all' or wn=='': put('sig%.1f %s: order in a window S=%d px%s'%(sig,nm,S,wn),(R*q)[o].sum()/q[o].sum())
        # the direction at a place against that beside it, ACROSS the line at 5..12 px, and ALONG it
        th=np.angle(z)/2; tx,ty=np.cos(th),-np.sin(th); yy,xx=np.mgrid[:n,:n]
        A=np.abs(z)*on
        for k in (5,8,12):
            for nm,ux,uy in (('along',tx,ty),('across',-ty,tx)):
                zr=0
                for sg in (1,-1):
                    X=xx+sg*k*ux; Y=yy+sg*k*uy
                    f=lambda im: ndi.map_coordinates(im,[Y,X],order=1,mode='constant')
                    vr,vi,va=f(np.where(on,z.real,0)),f(np.where(on,z.imag,0)),f(A)
                    c=(vr*np.cos(2*th)+vi*np.sin(2*th)); o=on&(np.abs(z)>np.median(np.abs(z)[on]))
                    zr+=c[o].sum()/va[o].sum()/2
                put('sig%.1f: cos of twice the turn, %d px %s'%(sig,k,nm),zr)
np.savez('ex10_%02d.npz'%int(sys.argv[1]),y=y,names=np.array(list(out)),X=np.array([out[k] for k in out]))
