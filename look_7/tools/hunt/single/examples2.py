import sys,pickle; sys.path.insert(0,'/dev/shm/d/hunt/work_single')
import numpy as np
from scipy import ndimage as nd
from PIL import Image,ImageDraw
from vessel_numbers import link
W='/dev/shm/d/hunt/work_single/'
def tile(a,x,y,r=22,sc=7,t='',path=None):
    x=min(max(x,r),299-r); y=min(max(y,r),299-r); p=a[y-r:y+r+1,x-r:x+r+1]; im=Image.fromarray(np.clip(p*1.4,0,255).astype(np.uint8)).resize(((2*r+1)*sc,)*2,Image.BICUBIC); d=ImageDraw.Draw(im); d.rectangle([0,0,6*len(t)+4,12],fill=0); d.text((2,0),t,fill=255); return np.array(im)
T={'hook':[],'long':[],'dir':[]}
for k,ids in (('real',(4,9,11,19,21,30)),('made',(2,6,11,13,17,22))):
    hk=[];lg=[];dr=[]
    for i in ids:
        D=pickle.load(open(f'{W}cache/{k}_{i:02d}.pkl','rb')); I=D['I']; L=D['lines']; p99=np.percentile(I,99)
        for q in link(L):
            if len(q)<28: continue
            v=q[4:]-q[:-4]; th=np.unwrap(np.arctan2(v[:,0],v[:,1])); tt=np.degrees(np.abs(th[20:]-th[:-20])); j=tt.argmax(); c=q[j+12]; b=nd.map_coordinates(I,q.T,order=1)
            if tt[j]>130 and b[max(j-5,0):j+30].mean()>.55*p99 and 25<c.min() and c.max()<274: hk.append((-b[max(j-5,0):j+30].mean()/p99,i,int(c[1]),int(c[0]),round(tt[j])))
        for l in L:
            if l['L']>25 and l['b' if 'b' in l else 'S'].mean()>0:
                b=l['prof'][:,11:14].max(1).mean()/p99; c=l['q'][len(l['q'])//2]
                if 25<c.min() and c.max()<274: lg.append((-l['L']*b,i,int(c[1]),int(c[0]),round(l['L'],1)))
        q=np.concatenate([l['q'] for l in L]); t=np.concatenate([l['t'] for l in L]); pk=np.concatenate([l['prof'][:,11:14].max(1) for l in L]); ax=np.abs(t[:,1])>.9; ay=np.abs(t[:,0])>.9
        for y in range(30,271,15):
            for x in range(30,271,15):
                s=(np.abs(q[:,0]-y)<22)&(np.abs(q[:,1]-x)<22)
                if (s&ax).sum()>90 and (s&ay).sum()>90: r=pk[s&ay].mean()/pk[s&ax].mean(); dr.append((r,i,x,y,round(float(r),2)))
    hk.sort();lg.sort();dr.sort(); m=len(dr); print(k,'hooks',len(hk),[z[1:] for z in hk[:4]]); print(k,'long',len(lg),[z[1:] for z in lg[:4]]); d2=[dr[int(m*f)] for f in (.25,.5)]; print(k,'direction windows',m,'median',round(dr[m//2][0],2),[z[1:] for z in d2])
    g=lambda i:np.array(Image.open(f'/dev/shm/d/hunt/{k}/{i:02d}_deep.png')).astype(float)
    T['hook'].append([tile(g(z[1]),z[2],z[3],t=f'{k}{z[1]} x{z[2]} y{z[3]} {z[4]}') for z in hk[:3]]); T['long'].append([tile(g(z[1]),z[2],z[3],t=f'{k}{z[1]} x{z[2]} y{z[3]} L{z[4]}') for z in lg[:3]]); T['dir'].append([tile(g(z[1]),z[2],z[3],t=f'{k}{z[1]} x{z[2]} y{z[3]} r{z[4]}') for z in d2])
R=[]
for n in ('hook','long'): R.append(np.concatenate(T[n][0]+T[n][1],1))
z=np.concatenate(T['dir'][0]+T['dir'][1],1); R.append(np.pad(z,((0,0),(0,R[0].shape[1]-z.shape[1])),constant_values=255))
Image.fromarray(np.concatenate(R,0)).save(W+'sheets/ex2.png')
