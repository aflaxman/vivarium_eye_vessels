import sys; sys.path.insert(0,'/dev/shm/d/hunt/work_single')
import feat1,feat2,feat3,link,neigh,prof
from feat1 import *
def fn(D):
    f=feat1.feats(D); f.update(feat2.feats2(D)); g=feat3.feats3(D); g.pop('_h'); f.update(g); f.update(link.feats4(D)); return f
if __name__=='__main__':
    k=sys.argv[1]; c=sys.argv[2]; n=34 if k=='real' else 24
    F=[fn(pickle.load(open(f'{W}{c}/{k}_{i:02d}.pkl','rb'))) for i in range(1,n+1)]; pickle.dump(F,open(f'{W}after_{c}_{k}.pkl','wb'))
