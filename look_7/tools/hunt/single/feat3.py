import sys; sys.path.insert(0,'/dev/shm/d/hunt/work_single')
from feat1 import *
from feat2 import sk
from scipy import ndimage as nd
def localref(q,pk,s):
    A=np.zeros((300,300));B=np.zeros((300,300)); yi=np.clip(np.round(q[:,0]).astype(int),0,299); xi=np.clip(np.round(q[:,1]).astype(int),0,299)
    np.add.at(A,(yi,xi),pk); np.add.at(B,(yi,xi),1); a=nd.gaussian_filter(A,s); b=nd.gaussian_filter(B,s); return (a/np.maximum(b,1e-9))[yi,xi]
HB=np.arange(0,3.01,0.1); H={'real':[],'made':[]}
def feats3(D):
    f={}; L=D['lines']; I=D['I']; br=D['br']
    P=np.concatenate([l['prof'] for l in L]); w,pk=width(P); q=np.concatenate([l['q'] for l in L])
    n=np.array([len(l['prof']) for l in L]); idx=np.repeat(np.arange(len(L)),n)
    r=pk/localref(q,pk,8.); f['_h']=np.histogram(r,HB)[0]/len(r)
    for th in (1.4,1.6,1.8,2.0,2.2,2.4): f[f'share of length >{th}x']=(r>th).mean()
    # is it lines or points: decomposition
    m=np.bincount(idx,r)/n; within=r-m[idx]; f['skew of line means']=sk(m[n>=10]); f['skew within lines']=sk(within); f['sd of line means']=m[n>=10].std(); f['sd within']=within.std()
    f['p99 line means']=np.percentile(m[n>=10],99); f['p99 within']=np.percentile(within,99)
    # runs above 1.8 : their length
    hot=r>1.8; ed=np.flatnonzero(np.diff(np.r_[0,(hot).astype(int),0])); a,b=ed[::2],ed[1::2]; f['hot run length px']=((b-a)*0.5).mean(); f['hot runs /mm2']=len(a)/9
    # near joints or ends of lines
    pos=np.concatenate([np.arange(k) for k in n]); de=np.minimum(pos,n[idx]-1-pos)*0.5
    f['share of hot within 1.5px of an end']=(de[hot]<=1.5).mean(); f['share of all within 1.5px of an end']=(de<=1.5).mean()
    f['skew inner part (>3px from ends)']=sk(r[de>3]); f['skew near ends (<=1.5)']=sk(r[de<=1.5])
    f['mean near ends / inner']=r[de<=1.5].mean()/r[de>3].mean()
    dj=nd.distance_transform_edt(~br)/3 if br.any() else None
    d=nd.map_coordinates(dj,[q[:,0]*3,q[:,1]*3],order=1); f['skew far from joints (>4px)']=sk(r[d>4]); f['skew near joints (<=2)']=sk(r[d<=2]); f['mean near joints/far']=r[d<=2].mean()/r[d>4].mean(); f['joints/mm2']=nd.label(br,np.ones((3,3)))[1]/9
    # pixel level
    for s in (8,15):
        g=nd.gaussian_filter(I,s); z=I/np.maximum(g,3); f[f'pixel skew s{s}']=sk(z.ravel()); f[f'pixel p99.7 s{s}']=np.percentile(z,99.7); f[f'pixel p99 s{s}']=np.percentile(z,99); f[f'pixel p95 s{s}']=np.percentile(z,95); f[f'pixel p80 s{s}']=np.percentile(z,80)
    f['pixel p99.9/p99 plain']=np.percentile(I,99.9)/np.percentile(I,99); f['pixel p99/p90 plain']=np.percentile(I,99)/np.percentile(I,90); f['skew plain']=sk(I.ravel())
    return f
if __name__=='__main__':
    F=allpics(feats3); h={k:np.mean([x.pop('_h') for x in F[k]],0) for k in F}
    pickle.dump(F,open(W+'feat3.pkl','wb')); table(F)
    print('r bin   real%  made%  ratio')
    for a,x,y in zip(HB,h['real'],h['made']): print(f'{a:.1f}  {100*x:6.2f} {100*y:6.2f} {y/max(x,1e-9):5.2f}')
