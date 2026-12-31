import sys; sys.path.insert(0,'/dev/shm/d/hunt/work_single')
import feat1,feat2,feat3,pickle
from feat1 import table,W
def allp(fn,c):
    F={}
    for k,n in (('real',34),('made',24)): F[k]=[fn(pickle.load(open(f'{W}{c}/{k}_{i:02d}.pkl','rb'))) for i in range(1,n+1)]
    return F
if __name__=='__main__':
    c='cache_eq'
    def fn(D):
        f=feat1.feats(D); f.update(feat2.feats2(D)); g=feat3.feats3(D); g.pop('_h'); f.update(g); return f
    F=allp(fn,c); pickle.dump(F,open(W+'feat_eq.pkl','wb')); table(F,thr=0.20)
