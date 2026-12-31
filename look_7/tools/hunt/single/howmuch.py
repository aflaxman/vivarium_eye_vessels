import sys,pickle; sys.path.insert(0,'/dev/shm/d/hunt/work_single')
import numpy as np
from scipy import ndimage as nd
from PIL import Image
W='/dev/shm/d/hunt/work_single/'; H='/dev/shm/d/hunt/'
hp=lambda a: nd.gaussian_filter(a,.8)-nd.gaussian_filter(a,4.)
B=(0,.05,.08,.12,.16,.2,.25,.3); R={b:[] for b in B}; T=[]
for i in range(1,25,2):
    D=pickle.load(open(f'{W}cache/made_{i:02d}.pkl','rb')); I=D['I']; U=np.array(Image.open(f'{H}made/{i:02d}_upper.png')).astype(float); h=hp(U); q=np.concatenate([l['q'][::2] for l in D['lines']]); hu=nd.map_coordinates(h,q.T,order=1); hi,lo=np.quantile(hu,[.85,.4]); g2,g1=np.quantile(h,[.85,.4])
    f=np.array([np.percentile(I,p) for p in (99,99.9)]); T.append(f)
    for b in B:
        J=np.clip(I-b*h,0,None); v=nd.map_coordinates(J,q.T,order=1); R[b].append((v[hu>hi].mean()/v[hu<lo].mean(),J[h>g2].mean()/J[h<g1].mean(),np.corrcoef(hp(J).ravel(),h.ravel())[0,1]))
print('taken off (share of the fine detail of the upper picture): line level under thin / between; ground under / between; fine correlation  (12 made pictures, whole picture)')
for b in B: print(b,np.mean(R[b],0).round(3))
