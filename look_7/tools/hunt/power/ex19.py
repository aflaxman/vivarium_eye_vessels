import numpy as np
import n5_uneven as n5
from common import auc
from scipy import ndimage as ndi
D='/dev/shm/d/hunt/'; S={'real':[],'made':[]}
for k,N in (('real',34),('made',24)):
    for i in range(1,N+1):
        a=n5.load(D+'%s/%02d_deep.png'%(k,i)); d=n5.distance(a); reg=n5.frame(a,4)&(d>12); a=a/a[reg].mean(); c=n5.crest(a); dt=ndi.distance_transform_edt(~c); o=n5.frame(a,12)&(d>40)
        row=[]
        for R in (4.9,5.9,6.9):
            lab,m=ndi.label(dt>R); row.append(len(set(lab[(lab>0)&o]))/(o.sum()*1e-4))
        S[k].append(row+[(dt[o]>4).mean(),(dt[o]>5).mean(),dt[o].std()/dt[o].mean()])
R,M=np.array(S['real']),np.array(S['made'])
for j,nm in enumerate(('gaps with a circle of radius above 4.9 px, per mm2','... 5.9 px','... 6.9 px','share of area farther than 4 px from a crest','... 5 px','cv of the distance to the nearest crest')): print('%.3f  %-60s real %.3f (%.3f) made %.3f (%.3f)'%(auc(R[:,j],M[:,j]),nm,R[:,j].mean(),R[:,j].std(ddof=1),M[:,j].mean(),M[:,j].std(ddof=1)))
