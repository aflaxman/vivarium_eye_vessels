from joints_per_mm import *
from base import path
import alone_lines, closed_cells
from PIL import ImageDraw
B=60
def maps(a):
    t=tissue(a); sk=lines(a,t); j=crossing(sk)>=3; jl,n=nd.label(nd.binary_dilation(j,S8)&sk,S8); y,x=np.round(np.array(nd.center_of_mass(j,jl,range(1,n+1)))).astype(int).T; J=np.zeros(a.shape); J[y,x]=1
    lab,m=nd.label(sk,S8); sz=np.bincount(lab.ravel(),minlength=m+1); hj=np.bincount(lab[crossing(sk)>=3],minlength=m+1)>0; al=np.nonzero((~hj)&(sz>=16))[0]; al=al[al>0]; Al=np.zeros(a.shape); c=[]
    for k in al:
        yy,xx=np.nonzero(lab==k)
        if t[yy,xx].all(): Al[int(yy.mean()),int(xx.mean())]=1; c.append((int(xx.mean()),int(yy.mean()),int(len(yy)*11.8)))
    g=nd.gaussian_filter(a,1.0); g=g/np.maximum(nd.gaussian_filter(a,12),4); dk=(g<=np.percentile(g[t],65))&t; lb,q=nd.label(dk); ok=np.ones(q+1,bool); ok[0]=False; ok[np.unique(lb[nd.binary_dilation(~t)&dk])]=False; C=np.zeros(a.shape); cc=[]
    for k in np.nonzero(ok)[0]:
        yy,xx=np.nonzero(lb==k); C[int(yy.mean()),int(xx.mean())]=1; cc.append((int(xx.mean()),int(yy.mean()),len(yy)*100))
    return t,sk,J,Al,C,c,cc
def boxsum(m): return nd.uniform_filter(m.astype(float),B,mode='constant')*B*B
res={}
for kind,ns in (('real',range(1,35)),('made',range(1,25))):
    L=[]
    for n in ns:
        a=load(path(kind,n)); t,sk,J,Al,C,c,cc=maps(a); full=boxsum(t)>=0.97*B*B; l=boxsum(sk)*0.0118
        jm=np.where(full,boxsum(J)/np.maximum(l,1),np.nan); A_=np.where(full,boxsum(Al),np.nan); C_=np.where(full,boxsum(C),np.nan); L.append((n,jm,A_,C_,c,cc))
    res[kind]=L; v=np.concatenate([x[1][np.isfinite(x[1])][::97] for x in L]); w=np.concatenate([x[2][np.isfinite(x[2])][::97] for x in L]); z=np.concatenate([x[3][np.isfinite(x[3])][::97] for x in L]); print(kind,'boxes of 0.6 mm: joints/mm quartiles',np.round(np.percentile(v,[25,50,75]),2),'alone lines',np.round(np.percentile(w,[25,50,75]),1),'closed cells',np.round(np.percentile(z,[25,50,75]),1))
# typical but clear boxes: real with few joints and many lines alone, made with many joints and closed cells, both within the 90th percentile of their own kind
def pick(kind,sign,k):
    out=[]
    for n,jm,A_,C_,c,cc in res[kind]:
        s=sign*(jm-3.3)/0.5+sign*(C_-1.5)/1.5-sign*(A_-1)/1.2; s=np.where(np.isfinite(s),s,-99); i=np.unravel_index(s.argmax(),s.shape); out.append((s[i],n,int(i[1]),int(i[0]),jm[i],A_[i],C_[i],c,cc))
    return sorted(out,reverse=True)[k]
sel=[]
for kind,sign in (('real',-1),('made',1)):
    for k in (3,6,9):
        s,n,x,y,j_,al_,c_,c,cc=pick(kind,sign,k); sel.append((kind,n,x,y)); ib=lambda q:[u for u in q if abs(u[0]-x)<30 and abs(u[1]-y)<30]
        print(kind,f'{n:02d}','box centre x,y',x,y,'joints/mm %.1f alone %d closed cells %d'%(j_,al_,c_),'| alone (x,y,um)',ib(c)[:6],'| cells (x,y,um2)',ib(cc)[:8])
S=Image.new('L',(3*(B*9+6),2*(B*9+16)),90); d=ImageDraw.Draw(S)
for i,(kind,n,x,y) in enumerate(sel):
    a=load(path(kind,n)); x0,y0=x-30,y-30; I=Image.fromarray(np.clip(a[y0:y0+B,x0:x0+B]*1.6,0,255).astype(np.uint8)).resize((B*9,B*9),Image.BICUBIC); X=(i%3)*(B*9+6); Y=(i//3)*(B*9+16); S.paste(I,(X,Y+14)); d.text((X+3,Y+1),f'{kind} {n:02d} x {x0}-{x0+B} y {y0}-{y0+B}',fill=255)
S.save('ex.png'); print(S.size)
