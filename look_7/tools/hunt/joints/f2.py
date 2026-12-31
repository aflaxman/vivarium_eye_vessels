from base import *
from f1 import prune
def trace(sk,j_dil,y,x,L):
    """walk along a skeleton from the pixel (y,x) just outside a joint up to L pixels; gives the pixels and why it stopped"""
    out=[(y,x)]; seen={(y,x)}
    H_,W=sk.shape
    while len(out)<L:
        cand=[]
        for dy in(-1,0,1):
            for dx in(-1,0,1):
                yy,xx=out[-1][0]+dy,out[-1][1]+dx
                if (dy or dx) and 0<=yy<H_ and 0<=xx<W and sk[yy,xx] and (yy,xx) not in seen: cand.append((yy,xx))
        if not cand: return out,'end'
        cj=[c for c in cand if j_dil[c]]
        if cj and len(out)>1: return out,'joint'
        cand=[c for c in cand if not j_dil[c]]
        if not cand: return out,('joint' if len(out)>1 else 'joint')
        c=min(cand,key=lambda c:abs(c[0]-out[-1][0])+abs(c[1]-out[-1][1])); seen.add(c); out.append(c)
    return out,'long'
def joints(a,sg=0.7,q=28,L=4):
    t,d=tissue(a); g=nd.gaussian_filter(a,sg); g=g/np.maximum(nd.gaussian_filter(a,12),4)
    b=g>np.percentile(g[t],100-q); sk=prune(skeletonize(b),L)
    lab,n=nd.label(sk,S8); sz=np.bincount(lab.ravel(),minlength=n+1); keep=sz>=6; keep[0]=False; sk=keep[lab]
    c=crossing(sk); j=c>=3; jd=nd.binary_dilation(j,S8)&sk; jl,nj=nd.label(jd,S8)
    res=[]
    ring=nd.grey_dilation(jl,footprint=S8)*(sk&~jd)
    starts={}
    for y,x in zip(*np.nonzero(ring)): starts.setdefault(ring[y,x],[]).append((y,x))
    cen=nd.center_of_mass(jd,jl,range(1,nj+1)) if nj else []
    g1=nd.gaussian_filter(a,sg)
    for i in range(1,nj+1):
        cy,cx=cen[i-1]
        if not t[int(round(cy)),int(round(cx))]: continue
        arms=[]; used=set()
        for s in starts.get(i,[]):
            if s in used: continue
            px,why=trace(sk,jd,*s,30); used|=set(px[:3]); 
            k=min(len(px),6)-1; v=(px[k][0]-cy,px[k][1]-cx); arms.append((np.arctan2(-v[0],v[1]),np.mean([g1[p] for p in px[:6]]),len(px),why,px))
        if len(arms)<3: continue
        res.append((cy,cx,d[int(round(cy)),int(round(cx))],arms))
    # length of line in the tissue
    q_=sk; len_=((q_[:,1:]&q_[:,:-1]&t[:,1:]).sum()+(q_[1:]&q_[:-1]&t[1:]).sum()+1.41421*((q_[1:,1:]&q_[:-1,:-1]&~q_[1:,:-1]&~q_[:-1,1:]&t[1:,1:]).sum()+(q_[1:,:-1]&q_[:-1,1:]&~q_[1:,1:]&~q_[:-1,:-1]&t[1:,1:]).sum()))*PX
    return res,len_,sk,t,d,g1
def numbers(p):
    a=load(p); o={}
    for sg,q in ((0.7,28),(1.0,24)):
        J,len_,sk,t,d,g1=joints(a,sg,q); P=f's{sg}_'
        o[P+'joints']=len(J)/len_
        n4=sum(len(j[3])>=4 for j in J); o[P+'cross4']=n4/len_
        med=np.median(g1[sk&t])
        cls=dict(spur_short=0,spur_mid=0,link_short=0,link_mid=0,link_long=0,T=0,Y=0,narrow=0,weak_dim=0,weak_even=0,horiz=0,vert=0,diag=0,bright=0,dark=0,near=0,mid=0,far=0,trunk=0)
        ratio=[]; amin=[]; amax=[]; js=[]
        for cy,cx,dd,arms in J:
            arms=sorted(arms,key=lambda r:-r[1])[:4]
            br=[r[1] for r in arms[:3]]; an=np.array([r[0] for r in arms[:3]])
            s=np.sort(an%(2*np.pi)); gaps=np.diff(np.r_[s,s[0]+2*np.pi])*180/np.pi
            ratio.append(br[2]/br[0]); amin.append(gaps.min()); amax.append(gaps.max())
            w=arms[2]; ends=[r[3] for r in arms]; lens=[r[2] for r in arms]
            for r in arms[:3]:
                if r[3]=='end': cls['spur_short' if r[2]<10 else 'spur_mid']+=1/3
                else: cls['link_short' if r[2]<8 else 'link_mid' if r[2]<16 else 'link_long']+=1/3
            if gaps.max()>155: cls['T']+=1
            elif gaps.min()>90: cls['Y']+=1
            else: cls['narrow']+=1
            cls['weak_dim' if br[2]/br[0]<0.6 else 'weak_even']+=1
            th=abs(np.sin(w[0])); cls['horiz' if th<0.5 else 'vert' if th>0.866 else 'diag']+=1
            m=np.mean(br); cls['bright' if m>1.25*med else 'dark' if m<0.8*med else 'trunk']+=1
            cls['near' if dd<30 else 'mid' if dd<60 else 'far']+=1
            js.append(g1[int(round(cy)),int(round(cx))]/m)
        for k,v in cls.items(): o[P+k]=v/len_
        L=sk&t
        for k,m in (('near',d<30),('mid',(d>=30)&(d<60)),('far',d>=60)): o[P+k+'_own']=cls[k]/max((L&m).sum()*0.0115,1e-6)
        o[P+'ratio3']=np.mean(ratio); o[P+'gap_min']=np.mean(amin); o[P+'gap_max']=np.mean(amax); o[P+'at_joint']=np.mean(js)
    return o
if __name__=='__main__':
    # test: a T of known arms
    a=np.zeros((300,300)); a[60,20:280]=200; a[60:140,150]=100; a[200,20:280]=200
    for k in range(60): a[200-k,60+k]=200
    a=nd.gaussian_filter(a,1)*3
    J,l,*_=joints(a,0.7,3); print(l,[(round(j[0]),round(j[1]),[(round(np.degrees(r[0])),round(r[1]),r[2],r[3]) for r in j[3]]) for j in J])
