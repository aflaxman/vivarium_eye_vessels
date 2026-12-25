"""Arms of the crowns that go on into the net of the deep bed as wider vessels that taper: a trial on kept networks"""
import sys,numpy as np,pickle
def taps(net,eye,share,length,gain,seed=0,turn=65.,look=.035):
    """The factor of the lumen of every segment: from the end of an arm of a crown (the share of them, by chance) the way through the net that bends least, away from the foot, as far as length mm (0.6 to 1.4 of it), 1 + gain at the arm and 1 at its end. And how many ways and mm."""
    nd,sg,_,_=net; a,b=sg.a.to_numpy(),sg.b.to_numpy(); bed,role=sg.bed.to_numpy(),sg.role.to_numpy(); x,y=nd.x.to_numpy(),nd.y.to_numpy(); L=np.hypot(x[a]-x[b],y[a]-y[b]); g=np.random.default_rng([eye,77,seed]); f=np.ones(len(sg))
    arm=np.flatnonzero((bed==3)&(role==3)); cap=np.flatnonzero((bed==3)&(role==7)); n=len(nd); up=np.zeros(n,bool); k=(role==5)|(role==6)|(role==4); up[a[k]]=up[b[k]]=True
    deg=np.bincount(np.r_[a[arm],b[arm]],minlength=n); of_cap={}
    for s in cap: of_cap.setdefault(a[s],[]).append(s); of_cap.setdefault(b[s],[]).append(s)
    of_arm={}
    for s in arm: of_arm.setdefault(a[s],[]).append(s); of_arm.setdefault(b[s],[]).append(s)
    ends=[q for q in np.flatnonzero(deg==1) if not up[q] and q in of_cap]; made=0; mm=0.; used=set()
    def back(q,s,table,far):
        """A place some way back along the pieces"""
        d=0.; at=q
        while True:
            o=b[s] if a[s]==at else a[s]; d+=L[s]; at=o
            if d>=far: return at
            nx=[t for t in table.get(at,[]) if t!=s]
            if len(nx)!=1: return at
            s=nx[0]
    for q in ends:
        if g.random()>share: continue
        want=length*g.uniform(.6,1.4); s0=of_arm[q][0]; p=back(q,s0,of_arm,look); h=np.array([x[q]-x[p],y[q]-y[p]]); h/=np.hypot(*h)+1e-12; at=q; path=[]; run=0.; came=None
        while run<want:
            best=None
            for s in of_cap.get(at,[]):
                if s==came or s in used: continue
                # the direction of the way that begins here, over the look ahead
                o=b[s] if a[s]==at else a[s]; d=L[s]; t=s; c=o; ok=True
                while d<look:
                    nx=[z for z in of_cap.get(c,[]) if z!=t]
                    if len(nx)!=1: break
                    t=nx[0]; c=b[t] if a[t]==c else a[t]; d+=L[t]
                v=np.array([x[c]-x[at],y[c]-y[at]]); m=np.hypot(*v)
                if m<1e-9: continue
                w=np.degrees(np.arccos(np.clip(v@h/m,-1,1)))
                if best is None or w<best[0]: best=(w,s)
            if best is None or best[0]>turn: break
            s=best[1]
            while True:   # as far as the next junction
                used.add(s); path.append((s,run+.5*L[s])); run+=L[s]; at2=b[s] if a[s]==at else a[s]; came=s; pa=(x[at],y[at]); at=at2; nx=[z for z in of_cap.get(at,[]) if z!=s]
                if len(nx)!=1 or run>=want: break
                s=nx[0]
            j=max(0,len(path)-4); z=path[j][0]; u=np.array([.5*(x[a[z]]+x[b[z]]),.5*(y[a[z]]+y[b[z]])]); v=np.array([x[at],y[at]])-u; m=np.hypot(*v); h=v/m if m>1e-9 else h
        for s,r in path: f[s]=max(f[s],1+gain*(1-r/max(run,1e-9))**.7)
        made+=1; mm+=run
    return f,made,mm,len(ends)
if __name__=="__main__":
    import time
    for e in ("2001","6001"):
        n=pickle.load(open(f"q5x/Q5_{e}.pkl","rb")); t=time.time(); f,m,mm,k=taps(n,int(e),.35,.3,.6); print(e,"ends",k,"ways",m,"mm",round(mm,1),"in",round(time.time()-t,1),"s")
