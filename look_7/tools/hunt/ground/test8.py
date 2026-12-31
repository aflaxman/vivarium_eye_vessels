import sys; sys.path.insert(0,'/dev/shm/d/hunt/work_ground')
import numpy as np, n8_single_bright as n
rng=np.random.default_rng(1); far=np.ones((300,300),bool); e=100+3*rng.normal(size=(300,300)); p=rng.random((300,300))<.01
print('white grain ~0:',round(n.number('',e,far),3),' bright pixels >0:',round(n.number('',e+60*p,far),2),' dark pixels <0:',round(n.number('',e-60*p,far),2))
