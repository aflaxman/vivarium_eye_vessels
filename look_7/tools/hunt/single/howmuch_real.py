import sys,pickle; sys.path.insert(0,'/dev/shm/d/hunt/work_single')
import numpy as np
from scipy import ndimage as nd
from PIL import Image
W='/dev/shm/d/hunt/work_single/'; H='/dev/shm/d/hunt/'; hp=lambda a: nd.gaussian_filter(a,.8)-nd.gaussian_filter(a,4.); R=[]
for i in range(1,35,2):
    D=pickle.load(open(f'{W}cache/real_{i:02d}.pkl','rb')); I=D['I']; U=np.array(Image.open(f'{H}real/{i:02d}_upper.png')).astype(float); h=hp(U); q=np.concatenate([l['q'][::2] for l in D['lines']]); hu=nd.map_coordinates(h,q.T,order=1); hi,lo=np.quantile(hu,[.85,.4]); g2,g1=np.quantile(h,[.85,.4])
    v=nd.map_coordinates(I,q.T,order=1); R.append((v[hu>hi].mean()/v[hu<lo].mean(),I[h>g2].mean()/I[h<g1].mean(),np.corrcoef(hp(I).ravel(),h.ravel())[0,1]))
print('real, the same three numbers',np.mean(R,0).round(3),'sd',np.std(R,0).round(3))
