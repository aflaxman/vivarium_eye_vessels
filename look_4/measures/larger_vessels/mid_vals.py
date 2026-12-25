import numpy as np
from scipy import ndimage as nd
from grain_mid import middle
yy,xx=np.mgrid[:300,:300]
def row(d):
    m,um=middle(d/255.); ins=nd.distance_transform_edt(m)*um; k=m&(ins>120); w=d[(~m)&(nd.distance_transform_edt(~m)*um>400)&~((yy<45)&(xx<45))].mean(); v=d[k]/w
    return [v.mean(),v.std()/v.mean(),(d[k]<=1).mean(),*[np.percentile(v,q) for q in (50,70,80,90,95,99)]]
