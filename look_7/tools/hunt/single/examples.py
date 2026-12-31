import sys,pickle; sys.path.insert(0,'/dev/shm/d/hunt/work_single')
import numpy as np
from scipy import ndimage as nd
from PIL import Image,ImageDraw
W='/dev/shm/d/hunt/work_single/'; H='/dev/shm/d/hunt/'; out=[]
def up(k,i): return np.array(Image.open(f'{H}{k}/{i:02d}_upper.png')).astype(float)
def tile(a,x,y,r=20,sc=8,t=''):
    p=a[y-r:y+r+1,x-r:x+r+1]; im=Image.fromarray(np.clip(p*1.4,0,255).astype(np.uint8)).resize(((2*r+1)*sc,)*2,Image.BICUBIC); d=ImageDraw.Draw(im); d.rectangle([0,0,6*len(t)+4,12],fill=0); d.text((2,0),t,fill=255); return np.array(im)
rows=[]
for k,ids in (('real',(7,9,11,15,19,24)),('made',(3,7,10,14,17,22))):
    best=[]
    for i in ids:
        D=pickle.load(open(f'{W}cache/{k}_{i:02d}.pkl','rb')); U=up(k,i); hu=nd.gaussian_filter(U,.8)-nd.gaussian_filter(U,4.)
        for l in D['lines']:
            if l['L']<14: continue
            b=l['prof'][:,11:14].max(1); h=nd.map_coordinates(hu,l['q'].T,order=1); n=len(b)
            for j in range(9,n-9):
                if h[j]==h[j-6:j+7].max() and h[j]>45 and h[j]-max(h[j-8],h[j+8])>40:
                    s=(b[j-9:j-6].mean()+b[j+7:j+10].mean())/2; best.append((b[j]/max(s,1),i,int(round(l['q'][j,1])),int(round(l['q'][j,0])),s))
    best=[z for z in best if z[4]>70 and 24<z[2]<275 and 24<z[3]<275]; r=np.array([z[0] for z in best]); print(k,'crossings',len(best),'median level at the crossing / 40 um beside',np.median(r).round(2),'quartiles',np.percentile(r,[25,75]).round(2))
    best.sort(); m=len(best); pick=[best[int(m*f)] for f in ((.05,.2,.35) if k=='real' else (.5,.65,.8))]
    for z in pick:
        print(k,z[1],'x',z[2],'y',z[3],'ratio',round(z[0],2)); a=np.array(Image.open(f'{H}{k}/{z[1]:02d}_deep.png')).astype(float); rows.append(np.concatenate([tile(a,z[2],z[3],t=f'{k}{z[1]} deep x{z[2]} y{z[3]}'),np.full((328,4),255,np.uint8),tile(up(k,z[1]),z[2],z[3],t='upper')],1))
S=[np.concatenate([rows[j],np.full((328,10),255,np.uint8),rows[j+3]],1) for j in range(3)]
Image.fromarray(np.concatenate(S,0)).save(W+'sheets/cross.png')
