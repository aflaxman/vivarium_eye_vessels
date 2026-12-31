import numpy as np
import n1_imprint as n1
from scipy import ndimage as ndi
D='/dev/shm/d/hunt/'; K=6
for k,N in (('real',34),('made',24)):
    T=[];SL=[]
    for i in range(1,N+1):
        a=n1.load(D+'%s/%02d_deep.png'%(k,i)); u=n1.load(D+'%s/%02d_upper.png'%(k,i)); o=n1.frame(a,14)&(n1.distance(a)>40); us=ndi.gaussian_filter(u,.7); q=np.percentile(us[o],75); t=[]
        for dy in range(-K,K+1,1):
            for dx in range(-K,K+1,1):
                U=np.roll(us,(dy,dx),(0,1)); s=o&(U<q); t.append(np.corrcoef(U[s],a[s])[0,1])
        T.append(np.array(t).reshape(2*K+1,-1)); s=o&(us<q); SL.append(np.polyfit(us[s],a[s],1)[0])
    M=np.mean(T,0); print(k,'correlation of the deep picture with the superficial one moved by dx (columns -6..6), dy (rows); below the 75th percentile'); print('  row dy=0 :',M[K].round(3)); print('  col dx=0 :',M[:,K].round(3)); print('  greatest %.3f at dy,dx'%M.max(),np.array(np.unravel_index(M.argmax(),M.shape))-K,' slope, deep grey per superficial grey: %.3f (%.3f)'%(np.mean(SL),np.std(SL,ddof=1)))
