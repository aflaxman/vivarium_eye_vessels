import sys; sys.path.insert(0,'/dev/shm/d/hunt/work_single')
from sheet import *
from scipy import ndimage as nd
import numpy as np
it=[]
for k,ids in (('real',(2,5,8,13,18,22,26,33)),('made',(1,4,7,10,13,16,19,23))):
    for i in ids:
        a=load(k,i).astype(float); b=a.copy(); b[:22]=b[-22:]=0; b[:,:22]=b[:,-22:]=0
        y,x=np.unravel_index(b.argmax(),b.shape); it.append((k,i,(x-22,y-22,45))); print(k,i,'x',x,'y',y,'grey',a[y,x],'p99',np.percentile(a,99))
sheet(it,'/dev/shm/d/hunt/work_single/sheets/bright.png',scale=9,cols=4)
