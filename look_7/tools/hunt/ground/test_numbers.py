# drawings with known answers
import sys; sys.path.insert(0,'/dev/shm/d/hunt/work_ground')
import numpy as np
from scipy import ndimage as ndi
import n1_trace,n2_dots,n3_black_runs,n4_plate,n5_heart_black,n6_clean_flank,n7_grain_on_bright,n8_dark_or_bright_pixel
rng=np.random.default_rng(1); y,x=np.mgrid[:300,:300]; c=np.hypot(y-150,x-150); far=np.ones((300,300),bool)
def web(seed):
    r=np.random.default_rng(seed); g=ndi.gaussian_filter(r.normal(size=(300,300)),3); s=n1_trace.ridge(g,2.0)[0]; s=s/np.percentile(s,99)*120; s[c<50]=0; return np.clip(s,0,255)
u=web(1);d=web(2)
print('n1 independent',round(n1_trace.number('',d,u),3),' trace +10%',round(n1_trace.number('',d+0.1*u,u),3),' taken away 10%',round(n1_trace.number('',np.clip(d+20-0.1*u,0,None),u),3))
b=np.zeros((300,300))+50; b[::5,::5]=100
b[20:280:52,20:280:52]=200; print('n2 25 dots on 9 mm2 =',round(25/9,3),'->',round(n2_dots.number('',b),3))
t=np.zeros((300,300))+50; t[10:290:10,10:270]=0; print('n3 rows of 1 by 260 black px -> 260:',n3_black_runs.number('',t,far),' turned -> 1/260:',round(n3_black_runs.number('',t.T,far),5))
m=c<60; print('n4 flat ->1:',n4_plate.number('',np.full((300,300),20.),m),' cone (60-r)/60+1:',round(n4_plate.number('',1+(60-c).clip(0)/60,m),3))
q=np.full((300,300),20.); q[::4]=0; print('n5 one row in four ->0.25:',round(n5_heart_black.number('',q,m),3))
print('n6 slope along x ->1:',n6_clean_flank.number('',x.astype(float)+1,far),' slope along y ->1:',n6_clean_flank.number('',y.astype(float)+1,far),' white noise:',round(n6_clean_flank.number('',rng.random((300,300))+1,far),3))
print('n7 flat with 10% white grain -> below 0.1:',round(n7_grain_on_bright.number('',100+10*rng.normal(size=(300,300)),far),3),' 20% ->twice:',round(n7_grain_on_bright.number('',100+20*rng.normal(size=(300,300)),far),3))
e=100+3*rng.normal(size=(300,300)); p=rng.random((300,300))<.01; print('n8 white',round(n8_dark_or_bright_pixel.number('',e,far),3),' dark pixels',round(n8_dark_or_bright_pixel.number('',e-60*p,far),2),' bright pixels',round(n8_dark_or_bright_pixel.number('',e+60*p,far),2))
