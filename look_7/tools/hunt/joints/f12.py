from ridge import *
from f10 import ac
def stars(a,t,nmax=8,R0=3,R1=18):
    """places to which the line pieces round about point: for every pixel the sum over ridge pieces at 30 to 180 um of cos(2*(direction of the piece - direction to the place)), as a share of the pieces; the best nmax places, at least 0.3 mm apart"""
    f=a/np.maximum(nd.gaussian_filter(a,15),5); y,x,an,st,m,g,_=ridges(f,1.2,0.085,t)
    iy=np.clip(np.round(y).astype(int),0,299); ix=np.clip(np.round(x).astype(int),0,299)
    C=np.zeros(a.shape); S=np.zeros(a.shape); N=np.zeros(a.shape); np.add.at(C,(iy,ix),np.cos(2*an)); np.add.at(S,(iy,ix),np.sin(2*an)); np.add.at(N,(iy,ix),1)
    yy,xx=np.mgrid[-R1:R1+1,-R1:R1+1]; r=np.hypot(yy,xx); th=np.arctan2(-yy,xx); w=((r>=R0)&(r<=R1))/np.maximum(r,1)
    from scipy.signal import fftconvolve
    k1=w*np.cos(2*th); k2=w*np.sin(2*th)
    V=fftconvolve(C,k1[::-1,::-1],mode='same')+fftconvolve(S,k2[::-1,::-1],mode='same'); W=fftconvolve(N,w[::-1,::-1],mode='same')
    Q=V/np.sqrt(np.maximum(W,1)); Q[~t]=-9; e=np.zeros(a.shape,bool); e[20:-20,20:-20]=True; Q[~e]=-9
    out=[]; q=Q.copy(); Y,X=np.mgrid[:a.shape[0],:a.shape[1]]
    for _ in range(nmax):
        i=np.unravel_index(q.argmax(),q.shape); out.append((i[0],i[1],Q[i],V[i]/W[i])); q[(Y-i[0])**2+(X-i[1])**2<30**2]=-9
    return out,(y,x,an,st),g
def numbers(p):
    a=load(p); t,d=tissue(a,away=5,edge=3); o={}
    st,(y,x,an,s),_=stars(a,t); g=nd.gaussian_filter(a,1.0); med=np.median(g[t]); Y,X=np.mgrid[:300,:300]
    prof=[]; arms=[]; tr=[]; mx=[]
    for (cy,cx,q,v) in st:
        # move to the brightest place within 40 um
        b=g[max(cy-4,0):cy+5,max(cx-4,0):cx+5]; j=np.unravel_index(b.argmax(),b.shape); y0=max(cy-4,0)+j[0]; x0=max(cx-4,0)+j[1]
        r=np.hypot(Y-y0,X-x0); prof.append([g[(r>=lo)&(r<hi)].mean() for lo,hi in ((0,2),(2,4),(4,7),(7,10),(10,15),(15,20))])
        # brightest line at a distance: 90th percentile on the ring
        mx.append([np.percentile(g[(r>=lo)&(r<hi)],90) for lo,hi in ((0,2),(2,4),(4,7),(7,10),(10,15),(15,20))])
        # number of lines that cross a ring of 60 and 120 um: maxima of the profile round the ring
        for R in (6,12):
            ph=np.linspace(0,2*np.pi,int(2*np.pi*R*2),endpoint=False); v_=nd.map_coordinates(g,[y0-R*np.sin(ph),x0+R*np.cos(ph)],order=1,mode='nearest'); 
            pk=(v_>np.roll(v_,1))&(v_>=np.roll(v_,-1))&(v_>1.2*v_.mean()); arms.append((R,pk.sum()))
    P=np.array(prof); M=np.array(mx); 
    for i,nm in enumerate(('0-20','20-40','40-70','70-100','100-150','150-200')): o['prof_'+nm]=(P[:,i]/P[:,4]).mean(); o['top_'+nm]=(M[:,i]/M[:,4]).mean()
    o['star_q']=np.mean([s_[2] for s_ in st]); o['star_v']=np.mean([s_[3] for s_ in st]); o['star_q1']=st[0][2]; o['star_q8']=st[-1][2]
    for R in (6,12): o[f'arms_{R}0um']=np.mean([k for r_,k in arms if r_==R])
    f=a/np.maximum(nd.gaussian_filter(a,12),4); mi=nd.binary_erosion(middle(a),iterations=6)
    if mi.sum()>1500:
        for dy in range(0,6):
            for dx in range(0,6):
                if dy+dx: o[f'mid_ac_{dy}{dx}']=(ac(f,mi,dy,dx)+ac(f,mi,dy,-dx))/2
    for dy in range(0,7):
        for dx in range(0,7):
            if dy+dx: o[f't_ac_{dy}{dx}']=(ac(f,t,dy,dx)+ac(f,t,dy,-dx))/2
    return o
if __name__=='__main__':
    # test: a star of eight lines drawn about x=200,y=90
    a=np.zeros((300,300)); 
    for k in range(8):
        for r in np.arange(0,30,.2): a[int(round(90+r*np.sin(k*np.pi/4+.2))),int(round(200+r*np.cos(k*np.pi/4+.2)))]=250
    a[::20,5:120]=200; a=nd.gaussian_filter(a,1.0)*3+np.random.RandomState(1).rand(300,300)*10; print(stars(a,np.ones(a.shape,bool),2)[0])
