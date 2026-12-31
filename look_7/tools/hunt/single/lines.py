"""Crest lines of a picture as courses with cross profiles. px = 10 um; x = column, y = row."""
import numpy as np
from scipy import ndimage as nd
from skimage.morphology import skeletonize
from PIL import Image
UP=3
def load(p): return np.array(Image.open(p)).astype(float)
def crest(I,s=1.3,lo=5.,hi=11.):
    g=lambda o: nd.gaussian_filter(I,s,order=o,mode='nearest')
    n=(I.shape[0]-1)*UP+1; m=(I.shape[1]-1)*UP+1
    yy,xx=np.mgrid[0:n,0:m]/UP
    z=lambda a: nd.map_coordinates(a,[yy,xx],order=3,mode='nearest')
    Iy,Ix,Iyy,Ixx,Ixy=[z(g(o)) for o in [(1,0),(0,1),(2,0),(0,2),(1,1)]]
    d=np.sqrt(((Ixx-Iyy)/2)**2+Ixy**2); l=(Ixx+Iyy)/2-d       # most negative
    th=0.5*np.arctan2(2*Ixy,Ixx-Iyy)+np.pi/2                   # direction of most negative curvature
    nx,ny=np.cos(th),np.sin(th)
    t=-(Ix*nx+Iy*ny)/np.where(np.abs(l)<1e-6,1e-6,l)
    S=-l*s*s
    c=(np.abs(t)*UP<=0.75)&(S>lo)
    c=nd.binary_closing(np.pad(c,2),np.ones((3,3)))[2:-2,2:-2]
    lab,k=nd.label(c,np.ones((3,3)))
    if k==0: return c,S
    mx=nd.maximum(S,lab,np.arange(1,k+1)); keep=np.r_[False,mx>hi]
    return skeletonize(keep[lab]),S
N8=[(-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)]
def paths(sk):
    sk=sk.copy(); cnt=nd.convolve(sk.astype(int),np.ones((3,3),int),mode='constant')-1
    br=sk&(cnt>=3); body=sk&~br
    lab,k=nd.label(body,np.ones((3,3)))
    ys,xs=np.nonzero(body); L=lab[ys,xs]; o=np.argsort(L,kind='stable'); ys,xs,L=ys[o],xs[o],L[o]
    cut=np.searchsorted(L,np.arange(1,k+2)); out=[]
    for i in range(k):
        P=list(zip(ys[cut[i]:cut[i+1]].tolist(),xs[cut[i]:cut[i+1]].tolist())); S=set(P)
        if len(P)<4: continue
        nb=lambda p:[(p[0]+a,p[1]+b) for a,b in N8 if (p[0]+a,p[1]+b) in S]
        e=[p for p in P if len(nb(p))==1]; st=e[0] if e else P[0]
        seq=[st]; S.discard(st); cur=st
        while True:
            q=nb(cur)
            if not q: break
            q.sort(key=lambda r:abs(r[0]-cur[0])+abs(r[1]-cur[1])); cur=q[0]; S.discard(cur); seq.append(cur)
        if len(seq)>=4: out.append(np.array(seq,float)/UP)
    return out,br
def resample(p,step=0.5,sm=1.0):
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]
    n=max(int(round(d[-1]/step)),2); s=np.linspace(0,d[-1],n+1)
    q=np.c_[np.interp(s,d,p[:,0]),np.interp(s,d,p[:,1])]
    # smoothing along the course that keeps the ends (reflect about the end point)
    k=int(4*sm/step); 
    if len(q)>3:
        k=min(k,len(q)-1)
        a=2*q[0]-q[1:k+1][::-1]; b=2*q[-1]-q[-k-1:-1][::-1]
        q=nd.gaussian_filter1d(np.r_[a,q,b],sm/step,axis=0)[k:-k]
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]
    n=max(int(round(d[-1]/step)),2); s=np.linspace(0,d[-1],n+1)
    return np.c_[np.interp(s,d,q[:,0]),np.interp(s,d,q[:,1])],d[-1]
U=np.arange(-6,6.01,0.5)
def lines(I,s=1.3,lo=5.,hi=11.,minlen=4.,sm=1.0):
    sk,S=crest(I,s,lo,hi); P,br=paths(sk); C=nd.spline_filter(I,3,mode='nearest'); out=[]
    for p in P:
        q,L=resample(p,sm=sm)
        if L<minlen: continue
        t=np.gradient(q,axis=0); t/=np.maximum(np.hypot(t[:,0],t[:,1]),1e-9)[:,None]
        n=np.c_[t[:,1],-t[:,0]]                                 # normal (y,x)
        yy=q[:,0][:,None]+n[:,0][:,None]*U; xx=q[:,1][:,None]+n[:,1][:,None]*U
        prof=nd.map_coordinates(C,[yy,xx],order=3,mode='nearest',prefilter=False)
        st=nd.map_coordinates(S,[q[:,0]*UP,q[:,1]*UP],order=1,mode='nearest')
        out.append(dict(q=q,L=L,t=t,prof=prof,S=st))
    return out,sk,br,S
if __name__=='__main__':
    # test on a drawing: a horizontal wave, a vertical line, a circle, with gaussian section sigma 1.2, one beaded
    y,x=np.mgrid[0:300,0:300].astype(float); A=np.zeros((300,300))
    c=60+6*np.sin(2*np.pi*x/40); sl=6*2*np.pi/40*np.cos(2*np.pi*x/40); d=(y-c)/np.sqrt(1+sl**2)
    A=np.maximum(A,80*np.exp(-d**2/2/1.2**2)*((x>30)&(x<270)))
    A=np.maximum(A,60*(1+0.3*np.sin(2*np.pi*y/10))*np.exp(-(x-40)**2/2/1.2**2)*((y>100)&(y<200)))
    r=np.hypot(x-150,y-150); A=np.maximum(A,70*np.exp(-(r-20)**2/2/1.8**2))
    A=np.maximum(A,50*np.exp(-((x-250)*np.cos(.6)-(y-200)*np.sin(.6))**2/2/1.2**2)*(np.hypot(x-250,y-200)<40))
    A=np.round(A); ln,sk,br,S=lines(A)
    for l in ln:
        p=l['prof'].mean(0); h=p.max()/2; w=np.interp(0,[0],[0]); i=np.where(p>h)[0]
        a,b=i[0],i[-1]; f=(U[b]+0.5*(p[b]-h)/(p[b]-p[b+1]))-(U[a]-0.5*(p[a]-h)/(p[a]-p[a-1]))
        print('len',round(l['L'],1),'px; from (x,y)',l['q'][0][::-1].round(1),'to',l['q'][-1][::-1].round(1),'peak',p.max().round(1),'fwhm',round(f,2),'sd along',l['prof'][:,12].std().round(1))
    print('expected: wave 240 px long in x, true arc', round(float(np.trapezoid(np.sqrt(1+(6*2*np.pi/40*np.cos(2*np.pi*np.arange(30,270,.1)/40))**2),dx=.1)),1),'fwhm 2.83; vertical x=40 y 100..200 peak 60 sd 12.7; circle 125.7 px fwhm 4.24; oblique 80 px')
