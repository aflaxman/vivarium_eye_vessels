"""weave.py DIR/EYE ... : how the fine vessels of a slab run, by one code for the real eye and for simulated scans of a network. Numbers only."""
import sys,os; sys.path.insert(0,'SCRATCH/wt/src')
import pickle,numpy as np,warnings; warnings.filterwarnings('ignore'); np.seterr(all='ignore')
from scipy.ndimage import gaussian_filter as G, zoom
HERE=os.path.dirname(os.path.abspath(__file__)); SL={'upper':(.14,.30),'middle':(.34,.46),'deep':(.48,.64)}; PX=5.24; RY=11.2
def weave(g,r):
    out={}
    for n,(a,b) in SL.items():
        s=np.log(np.maximum(g[...,10+int(a*100):10+int(b*100)].max(-1),1e-3)); s=s-np.median(s,1,keepdims=True)
        im=zoom(s,(RY/PX,1),order=1); q=zoom(((r>.75)&(r<1.35)).astype(float),(RY/PX,1),order=1)>.5; q=q[:im.shape[0],:im.shape[1]]
        big=zoom((lambda w:G((w>np.quantile(w,.88)).astype(float),(2,4))>.12)(G(np.log(np.maximum(g[...,10+10:10+36].max(-1),1e-3)),(1,2))),(RY/PX,1),order=0).astype(bool)[:im.shape[0],:im.shape[1]]; q&=~big
        h=G(im,1.5)-G(im,7); gy,gx=np.gradient(h); J=[gx*gx,gy*gy,gx*gy]; co=[]
        for um in (20,40,80,160):
            a,b,c=(G(j*q,um/PX)/np.maximum(G(q.astype(float),um/PX),.2) for j in J); e=np.sqrt((a-b)**2+4*c*c)/(a+b); co.append(e[q].mean())
        P=[]; H=h*q
        F=np.abs(np.fft.fft2(H))**2; fy,fx=np.meshgrid(np.fft.fftfreq(H.shape[0],PX/1000),np.fft.fftfreq(H.shape[1],PX/1000),indexing='ij'); k=np.hypot(fx,fy); kk=np.arange(4,60,2); p=np.array([F[(k>=x)&(k<x+2)&(np.abs(fy)>1.5)&(np.abs(fx)>1.5)].mean()*x for x in kk]); sp=1000/((p*(kk+1)).sum()/p.sum())
        L=G(im,1.5); c=(h[q]>1.0*h[q].std()).mean()
        out[n]=[*co,sp,h[q].std(),c]
    return out
def simulated(path,seed=1):
    from vivarium_eye_vessels.octa import truth,depth_scan; from vivarium_eye_vessels.octa.surfaces import from_layer_grid
    n,s,meta,L=pickle.load(open(path,'rb'))[:4]; A=truth.volume(n,s,meta,L,(0.,0.),2.4,456); M=depth_scan.scan(A,L,seed)
    o,st=A['origin_mm'],A['step_mm']; v=np.moveaxis(M['flow'][:,::2],0,2); ny,nx,nz=v.shape; yy=o[1]+st[1]*2*np.arange(ny); xx=o[2]+st[2]*np.arange(nx); X,Y=np.meshgrid(xx,yy); r=np.hypot(X,Y); ez=from_layer_grid(L).boundary('EZ',X,Y); g=np.empty(ez.shape+(110,),np.float32)
    for k,u in enumerate((np.arange(-10,100)+.5)/100):
        z=np.clip((u*ez/1000-o[0])/st[0],0,nz-2); i=z.astype(int); w=z-i; g[...,k]=np.take_along_axis(v,i[...,None],2)[...,0]*(1-w)+np.take_along_axis(v,(i+1)[...,None],2)[...,0]*w
    return g,r
def one(p):
    if p=='real': d=np.load(HERE+'/flat.npz'); g,r=d['g'],d['r']
    else: g,r=simulated(p); np.save('/dev/shm/d/z/w_'+p.replace('/','_')+'.npy',np.stack([g[...,10+int(a*100):10+int(b*100)].max(-1) for a,b in SL.values()]))
    return weave(g,r)
if __name__=='__main__':
    from multiprocessing import Pool
    A=['real']+sys.argv[1:]
    with Pool(int(os.environ.get("JOBS","1"))) as P: R=P.map(one,A,chunksize=1)
    print('direction kept over 20 40 80 160 um | spacing um | contrast | share bright')
    for n in SL:
        for p,x in zip(A,R): print(n.ljust(7),'/'.join(p.split('/')[-2:])[:34].ljust(34),np.round(x[n],2))
