import sys; sys.path.insert(0,'/dev/shm/d/hunt/work_single')
from feat1 import *
from prof import faz
from link import link
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from PIL import Image
H='/dev/shm/d/hunt/'
def fn(D,Up):
    f={}; I=D['I']; L=D['lines']; br=D['br']; M=faz(I); d=nd.distance_transform_edt(~M); out=d>5; p99=np.percentile(I,99)
    q=np.concatenate([l['q'] for l in L]); al=cKDTree(q); 
    m=(I==nd.maximum_filter(I,5)); y,x=np.nonzero(m&out); k=(y>4)&(y<295)&(x>4)&(x<295); y,x=y[k],x[k]; g=I[y,x]
    for c,nm in ((1.25,'glint>1.25p99'),(1.4,'glint>1.4p99')):
        s=g>c*p99; f[f'{nm} /mm2']=s.sum()/(out.sum()/1e4)
    # the 60 brightest peaks of a picture, whatever their level
    o=np.argsort(-g)[:60]; yy,xx=y[o],x[o]
    dj=nd.distance_transform_edt(~br)/3; jq=nd.map_coordinates(dj,[q[:,0]*3,q[:,1]*3],order=1); jg=dj[yy*3,xx*3]
    f['top60: share within 2px of a joint']=(jg<=2).mean(); f['all line: share within 2px of a joint']=(jq<=2).mean(); f['top60 joint excess']=(jg<=2).mean()/(jq<=2).mean()
    E=np.array([l['q'][e] for l in L for e in (0,-1)]); de=cKDTree(E).query(np.c_[yy,xx])[0]; deq=cKDTree(E).query(q)[0]; f['top60 near a line end excess']=(de<=2).mean()/(deq<=2).mean()
    U=Up.astype(float); us=nd.gaussian_filter(U,1.0); uo=us[out]; r=(us[yy,xx]); f['upper grey at top60 / mean upper']=r.mean()/uo.mean()
    lq=nd.map_coordinates(us,q.T,order=1); wq=nd.map_coordinates(d,q.T,order=1)>5; f['upper grey on lines / mean upper']=lq[wq].mean()/uo.mean(); f['upper: top60 / on lines']=r.mean()/lq[wq].mean()
    pq=np.concatenate([l['prof'][:,C0-1:C0+2].max(1) for l in L]); f['corr deep line brightness - upper']=np.corrcoef(pq[wq],lq[wq])[0,1]
    big=nd.gaussian_filter(U,2.5); t=np.percentile(big[out],90); v=nd.map_coordinates(big,q.T,order=1)>t; f['deep brightness under big upper vessels / rest']=pq[wq&v].mean()/pq[wq&~v].mean()
    f['pixel corr deep-upper outside']=np.corrcoef(I[out],U[out])[0,1]; f['pixel corr smoothed 1.5']=np.corrcoef(nd.gaussian_filter(I,1.5)[out],nd.gaussian_filter(U,1.5)[out])[0,1]
    hp=lambda a: nd.gaussian_filter(a,1.0)-nd.gaussian_filter(a,4.0); f['pixel corr fine detail']=np.corrcoef(hp(I)[out],hp(U)[out])[0,1]
    # shape of the top 60: extent above half along and across by second moments of the patch above 0.6 of the peak
    el=[];ar=[]
    for a,b in zip(yy,xx):
        y0,x0=max(a-6,0),max(b-6,0); p=I[y0:a+7,x0:b+7]; lab,_=nd.label(p>0.6*I[a,b]); z=lab==lab[a-y0,b-x0]; ys,xs=np.nonzero(z); ar.append(len(ys)); 
        if len(ys)>2: ev=np.linalg.eigvalsh(np.cov(np.array([ys,xs]))+np.eye(2)/12); el.append(np.sqrt(ev[1]/ev[0]))
    f['top60 area >0.6 peak px']=np.mean(ar); f['top60 elongation']=np.mean(el); f['top60 share area<=5px']=(np.array(ar)<=5).mean()
    nb=np.sort(np.array([I[yy+i,xx+j]/I[yy,xx] for i,j in ((0,1),(0,-1),(1,0),(-1,0))]),0); f['top60 two higher neighbours']=nb[2:].mean(); f['top60 two lower neighbours']=nb[:2].mean()
    f['top60 height / p99']=(I[yy,xx]/p99).mean()
    # free ends : level along the outward direction
    ch,mate,E2,O=link(L); own=np.repeat(np.arange(len(L)),[len(l['q']) for l in L]); dd,ii=al.query(E2,k=40); ow=own[np.minimum(ii,len(own)-1)]==(np.arange(len(E2))//2)[:,None]; dn=np.where(ow|~np.isfinite(dd),99,dd).min(1)
    fr=(dn>3.5)&(E2.min(1)>12)&(E2.max(1)<287)&(np.array([l['L'] for l in L]).repeat(2)>=8)&(nd.map_coordinates(d,E2.T,order=1)>5)
    s=np.arange(-6,12.1,1.0); C=nd.spline_filter(I,3,mode='nearest'); md=np.array([np.median(l['prof'][:,C0]) for l in L]).repeat(2)
    pr=nd.map_coordinates(C,[E2[fr,0][:,None]+O[fr,0][:,None]*s,E2[fr,1][:,None]+O[fr,1][:,None]*s],order=3,mode='nearest',prefilter=False)/md[fr][:,None]
    mp=pr.mean(0); 
    for u in (-6,-4,-2,0,1,2,3,4,6,8,10,12): f[f'free end: level at {u}px outward']=mp[int(u+6)]
    f['free ends of lines>80um /mm2']=fr.sum()/(out.sum()/1e4)
    return f
if __name__=='__main__':
    F={}
    for k,n in (('real',34),('made',24)):
        F[k]=[fn(pickle.load(open(f'{W}cache/{k}_{i:02d}.pkl','rb')),np.array(Image.open(f'{H}{k}/{i:02d}_upper.png'))) for i in range(1,n+1)]
    pickle.dump(F,open(W+'glint.pkl','wb')); table(F)
