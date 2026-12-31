"""join crest lines across joints and gaps into courses; numbers of the courses"""
import sys; sys.path.insert(0,'/dev/shm/d/hunt/work_single')
from feat1 import *
from scipy.spatial import cKDTree
from scipy import ndimage as nd
def link(L,gmax=5.0,amax=40.):
    """ends 2i (start) and 2i+1 (end); returns chains as lists of (line, reversed) and the joins"""
    E=[];O=[]
    for l in L:
        q=l['q']; k=min(6,len(q)-1)
        E+= [q[0],q[-1]]; a=q[0]-q[k]; b=q[-1]-q[-1-k]; O+=[a/np.hypot(*a),b/np.hypot(*b)]
    E=np.array(E);O=np.array(O); T=cKDTree(E); c=[]; ca=np.cos(np.radians(amax))
    for i,j in T.query_pairs(gmax):
        if i//2==j//2: continue
        v=E[j]-E[i]; g=np.hypot(*v); al=-(O[i]@O[j])
        if al<ca: continue
        if g>1.5:
            u=v/g
            if u@O[i]<ca or -(u@O[j])<ca: continue
            pen=2-(u@O[i])-(-(u@O[j]))
        else: pen=0
        c.append((g+6*(1-al)+6*pen,i,j,g))
    c.sort(); mate={}; gaps=[]
    for s,i,j,g in c:
        if i in mate or j in mate: continue
        mate[i]=j; mate[j]=i
    seen=np.zeros(len(L),bool); ch=[]
    starts=[e for e in range(2*len(L)) if e not in mate]+list(range(2*len(L)))
    for e in starts:
        if seen[e//2]: continue
        cur=e; r=[]
        while True:
            i=cur//2
            if seen[i]: break
            seen[i]=True; r.append((i,cur%2==1)); o=cur^1
            if o not in mate: break
            cur=mate[o]
        ch.append(r)
    return ch,mate,E,O
def course(L,r,C,step=0.5):
    pts=[]
    for i,rev in r:
        q=L[i]['q']; pts.append(q[::-1] if rev else q)
    p=np.concatenate(pts); d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; keep=np.r_[True,np.diff(d)>1e-6]; p=p[keep]; d=d[keep]
    n=max(int(round(d[-1]/step)),2); s=np.linspace(0,d[-1],n+1); q=np.c_[np.interp(s,d,p[:,0]),np.interp(s,d,p[:,1])]
    if len(q)>12: 
        k=8; a=2*q[0]-q[1:k+1][::-1]; b=2*q[-1]-q[-k-1:-1][::-1]; q=nd.gaussian_filter1d(np.r_[a,q,b],2.0,axis=0)[k:-k]
    # brightness: the best of three points across
    t=np.gradient(q,axis=0); t/=np.maximum(np.hypot(t[:,0],t[:,1]),1e-9)[:,None]; m=np.c_[t[:,1],-t[:,0]]
    b=np.max([nd.map_coordinates(C,[q[:,0]+u*m[:,0],q[:,1]+u*m[:,1]],order=3,mode='nearest',prefilter=False) for u in (-.5,0,.5)],0)
    return q,np.maximum(b,0),d[-1]
def feats4(D):
    f={}; L=D['lines']; I=D['I']; C=nd.spline_filter(I,3,mode='nearest'); ch,mate,E,O=link(L); K=[course(L,r,C) for r in ch]
    ln=np.array([k[2] for k in K]); tot=ln.sum()
    f['chain mean px']=ln.mean(); f['chain length weighted mean']=(ln**2).sum()/tot
    for a in (20,30,40,60,80): f[f'share of length in chains >{a*10}um']=ln[ln>a].sum()/tot
    f['share of ends joined']=len(mate)/(2*len(L)); f['total mm/mm2']=tot/900
    big=[k for k in K if k[2]>=20]
    cu=[];dips=[];sp=[];ac={k:0. for k in (4,8,12,16,20,24,32,40)};den=0;cv=[];tail=[]
    for q,b,l in big:
        m=np.median(b); z=(b-b.mean())/b.mean(); den+=np.mean(z**2); cv.append(z.std())
        for k in ac: ac[k]+=np.mean(z[k:]*z[:-k]) if len(z)>k else 0
        bs=nd.gaussian_filter1d(b,1.0); lo=(bs[1:-1]<bs[:-2])&(bs[1:-1]<=bs[2:]); hi=(bs[1:-1]>bs[:-2])&(bs[1:-1]>=bs[2:]); dips+=list(bs[1:-1][lo]/m); sp+=list(np.diff(np.flatnonzero(hi))*0.5); tail+=list(bs[1:-1][hi]/m)
    dips=np.array(dips);sp=np.array(sp);tail=np.array(tail)
    f['dip depth mean (rest/median)']=dips.mean(); f['dips <0.5 per mm']=(dips<0.5).sum()/sum(k[2] for k in big)*100; f['dips <0.3 per mm']=(dips<0.3).sum()/sum(k[2] for k in big)*100
    f['bead spacing px']=sp.mean(); f['bead spacing cv']=sp.std()/sp.mean(); f['maxima >1.5 per mm']=(tail>1.5).sum()/sum(k[2] for k in big)*100; f['maxima >1.8 per mm']=(tail>1.8).sum()/sum(k[2] for k in big)*100
    f['maxima mean']=tail.mean(); f['chain cv']=np.mean(cv)
    for k in ac: f[f'chain ac {k*5}um']=ac[k]/den
    # turning of the courses at 40 um pieces, signed
    for h in (4,8,12):      # half piece samples -> piece of h*5 um
        a1=0;a0=0;a2=0;n1=0;n0=0;ab=[]
        for q,b,l in big:
            p=q[::h]; 
            if len(p)<4: continue
            v=np.diff(p,axis=0); th=np.arctan2(v[:-1,1]*v[1:,0]-v[:-1,0]*v[1:,1],(v[:-1]*v[1:]).sum(1)); ab+=list(np.abs(th)); a0+=(th**2).sum(); n0+=len(th); a1+=(th[1:]*th[:-1]).sum(); n1+=len(th)-1
            if len(th)>2: a2+=(th[2:]*th[:-2]).sum()/max(len(th)-2,1)*0
        ab=np.degrees(ab); f[f'turn {h*5}um pieces mean']=np.mean(ab); f[f'turn {h*5}um next-turn corr']=(a1/n1)/(a0/n0); f[f'turn {h*5}um share>60']=np.mean(ab>60)
    # net turn over 100, 200 um of course : hooks and U turns
    for w in (20,40):
        T=[];R=[]
        for q,b,l in K:
            if len(q)<w+8: continue
            v=q[4:]-q[:-4]; th=np.unwrap(np.arctan2(v[:,0],v[:,1])); T.append(np.abs(th[w:]-th[:-w])); R.append(np.hypot(*(q[w:]-q[:-w]).T)/(w*0.5))
        T=np.degrees(np.concatenate(T)); R=np.concatenate(R); f[f'net turn over {w*5}um mean']=T.mean(); f[f'net turn over {w*5}um share>90']=(T>90).mean(); f[f'net turn over {w*5}um share>150']=(T>150).mean(); f[f'chord/arc over {w*5}um mean']=R.mean(); f[f'chord/arc over {w*5}um p5']=np.percentile(R,5); f[f'chord/arc over {w*5}um sd']=R.std()
    cl=np.array([np.hypot(*(k[0][0]-k[0][-1]))/k[2] for k in big]); f['closed or nearly (<0.35) share of chains>200um']=(cl<0.35).mean(); f['chain chord/arc']=cl.mean()
    # free ends: nothing of another line within 3 px
    al=np.concatenate([l['q'] for l in L]); ow=np.repeat(np.arange(len(L)),[len(l['q']) for l in L]); T=cKDTree(al); dd,ii=T.query(E,k=40); own=ow[np.minimum(ii,len(ow)-1)]==(np.arange(len(E))//2)[:,None]
    dn=np.where(own|~np.isfinite(dd),99,dd).min(1); f['ends free (>3px) /mm2']=(dn>3).sum()/9; f['ends share free >3px']=(dn>3).mean(); f['ends touching (<1.2px) share']=(dn<1.2).mean(); f['ends at 1.2-3px share']=((dn>=1.2)&(dn<=3)).mean()
    return f
if __name__=='__main__':
    # drawing test: two collinear pieces with a gap of 3 px must join, a crossing one must not break the longer
    from lines import lines
    A=np.zeros((300,300)); y,x=np.mgrid[0:300,0:300].astype(float)
    A=np.maximum(A,80*np.exp(-(y-100)**2/2/1.2**2)*((x>50)&(x<120))); A=np.maximum(A,80*np.exp(-(y-100)**2/2/1.2**2)*((x>123)&(x<200))); A=np.maximum(A,80*np.exp(-(x-160)**2/2/1.2**2)*((y>60)&(y<100)))
    l,_,_,_=lines(A); ch,_,_,_=link(l); print('drawing: lines',[round(a['L'],1) for a in l],'chains',[round(course(l,r,nd.spline_filter(A,3))[2],1) for r in ch],'expected about 149 and 38')
    from run_eq import allp
    c=sys.argv[1]; F=allp(feats4,c); pickle.dump(F,open(W+f'feat4_{c}.pkl','wb')); table(F)
