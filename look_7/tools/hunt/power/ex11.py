"""rows against columns: shifts of one row against the next, brightness of rows, autocorrelation; clump ratio"""
import numpy as np
from common import *
from scipy import ndimage as ndi
out={}
def put(k,v): out.setdefault(k,[]).append(float(v))
y=np.array([h.startswith('made') for h in HALF1])
n=300; inner=np.zeros((n,n),bool); inner[8:-8,8:-8]=True
def cc(u,v): 
    u=u-u.mean(); v=v-v.mean(); return (u*v).sum()/np.sqrt((u*u).sum()*(v*v).sum()+1e-9)
def shifts(a,w,step=1,L=60):
    """for blocks of L px of a row and the row `step` below: the shift along x at which they agree best (px), its correlation there and at 0"""
    s=[];c0=[];cm=[]
    for i in range(8,n-8-step):
        for x0 in range(10,n-10-L,L):
            u=a[i,x0:x0+L]
            if w[i,x0:x0+L].mean()<.95 or u.std()<5: continue
            r=np.array([cc(u,a[i+step,x0+k:x0+k+L]) for k in (-3,-2,-1,0,1,2,3)])
            j=int(r.argmax()); c0.append(r[3]); cm.append(r.max())
            if 0<j<6:
                den=r[j-1]-2*r[j]+r[j+1]; s.append(j-3+(0.5*(r[j-1]-r[j+1])/den if den<0 else 0))
    return np.array(s),np.array(c0),np.array(cm)
for h in HALF1:
    a=load(ROOT+h+'_deep.png'); d=distance(a); w=inner&(d>10); m=a[w].mean()
    for nm,b,wb in (('rows',a,w),('columns',a.T,w.T)):
        s,c0,cm=shifts(b,wb)
        put('%s: sd of the shift of one to the next (px)'%nm,s.std()); put('%s: median abs shift'%nm,np.median(np.abs(s))); put('%s: share of shifts above 0.5 px'%nm,(np.abs(s)>.5).mean())
        put('%s: correlation of one with the next at no shift'%nm,c0.mean()); put('%s: gain by the best shift'%nm,(cm-c0).mean()); put('%s: sd of that correlation'%nm,c0.std())
        put('%s: 5th percentile of that correlation'%nm,np.percentile(c0,5))
        M=np.where(wb,b,np.nan); r=np.nanmean(M,1)[10:-10]/m
        dd=r[1:-1]-(r[:-2]+r[2:])/2; put('%s: jump of the mean against both neighbours'%nm,dd.std())
        # partial streaks: means of blocks of 40 px
        B=np.nanmean(M[:, :280].reshape(n,7,40),2)/m; D=B[1:-1]-(B[:-2]+B[2:])/2; put('%s: jump of blocks of 0.4 mm'%nm,np.nanstd(D)); 
        G=ndi.gaussian_filter1d(np.nan_to_num(B,nan=1.0),1.5,axis=0)-ndi.gaussian_filter1d(np.nan_to_num(B,nan=1.0),4,axis=0); put('%s: bands 40-100 um high, 0.4 mm long'%nm,G[10:-10].std())
    for k in ('sd of the shift of one to the next (px)','correlation of one with the next at no shift','gain by the best shift','jump of the mean against both neighbours','jump of blocks of 0.4 mm','bands 40-100 um high, 0.4 mm long'):
        put('rows / columns: '+k,out['rows: '+k][-1]/(out['columns: '+k][-1]+1e-9))
    for k in range(1,8):
        put('autocorrelation along y, %d px'%k,cc(a[:-k][w[:-k]&w[k:]],a[k:][w[:-k]&w[k:]])); put('autocorrelation along x, %d px'%k,cc(a[:,:-k][w[:,:-k]&w[:,k:]],a[:,k:][w[:,:-k]&w[:,k:]]))
for k,v in out.items():
    v=np.array(v); r,m=v[~y],v[y]
    print('%.3f  %-70s real %8.4f (%.4f) made %8.4f (%.4f)'%(auc(r,m),k,r.mean(),r.std(ddof=1),m.mean(),m.std(ddof=1)))
