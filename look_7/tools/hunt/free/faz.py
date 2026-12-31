import sys; sys.path.insert(0,'/dev/shm/d/hunt/work_free')
from load import *
from scipy import ndimage as ni
def middle(a):
    """the dark middle: where the smoothed local spread is below 45% of its outer median; the piece nearest to the centre, holes filled"""
    d=a-ni.gaussian_filter(a,3); s=np.sqrt(ni.gaussian_filter(d*d,5))
    yy,xx=np.mgrid[:300,:300]; ring=np.hypot(yy-150,xx-150); t=0.45*np.median(s[ring>90])
    L,n=ni.label(s<t); 
    if n==0: return np.zeros_like(a,bool)
    best=max(range(1,n+1),key=lambda k:(L==k).sum()*np.exp(-np.hypot(*(np.array(ni.center_of_mass(L==k))-150))/40))
    M=ni.binary_fill_holes(L==best); M=ni.binary_opening(M,iterations=4); L,n=ni.label(M)
    if n>1: M=L==1+np.argmax(np.bincount(L.ravel())[1:])
    return M
def dist(M):  # mm, positive outside
    return np.where(M,-ni.distance_transform_edt(M),ni.distance_transform_edt(~M))*0.01
