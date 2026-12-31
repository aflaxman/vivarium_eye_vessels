"""net.py ARM SEED STEPS : trains the small 3D network on one arm. A ring of one voxel about a vessel counts for nothing."""
import sys,os,math,time,json; T=os.environ.get('THREADS','2'); os.environ['OMP_NUM_THREADS']=T
import numpy as np,torch; from torch.nn import functional as F
S='SCRATCH'; sys.path.insert(0,S+'/t3d/code'); from net import UNet,LAST
torch.set_num_threads(int(T)); D,R,C=80,48,64; TRAIN=range(507,519)
def reading(x): return (x-np.median(x))/1.3
def ring(y):                      # y: bool tensor (b,d,r,c)
    f=y.float()[:,None]; return (F.max_pool3d(f,3,1,1)[:,0]>.5)&~y
def load(e,arm):
    z=np.load(f'{S}/t3c/data3/{e}.npz'); return np.moveaxis(reading(z['Z'].astype(np.float32)),2,0),np.moveaxis(z['y'].astype(bool),2,0)
def answer(net,x):                # whole volume, float32 (d,r,c) -> probability
    d,r,c=x.shape; P=[(0,-d%4),(0,-r%4),(0,-c%4)]; q=np.pad(x,P,mode='edge')
    with torch.no_grad(),torch.autocast('cpu',dtype=torch.bfloat16): z=net(torch.from_numpy(q)[None,None].to(memory_format=LAST)).float()
    return torch.sigmoid(z)[0].numpy()[:d,:r,:c]
if __name__=='__main__':
    arm,seed,steps=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); out=f'{S}/t3c/{arm}{seed}.pt'
    V=[load(e,arm) for e in TRAIN]; g=np.random.default_rng(seed); torch.manual_seed(seed); net=UNet().to(memory_format=LAST)
    opt=torch.optim.AdamW(net.parameters(),lr=2e-3,weight_decay=1e-4); plan=torch.optim.lr_scheduler.LambdaLR(opt,lambda k:min(1,(k+1)/(.05*steps))*(.01+.99*.5*(1+math.cos(math.pi*k/steps)))); t=time.time(); rec=[]
    for k in range(steps):
        X,Y=[],[]
        for _ in range(2):
            x,y=V[g.integers(len(V))]; a,b,c=(int(g.integers(0,n-w+1)) for n,w in zip(x.shape,(D,R,C))); a=x.shape[0]-D if g.random()<.5 else a; q=(slice(a,a+D),slice(b,b+R),slice(c,c+C)); x=x[q]*g.uniform(.85,1.15)+g.uniform(-.25,.25); y=y[q]
            for ax in (1,2):
                if g.random()<.5: x,y=np.flip(x,ax),np.flip(y,ax)
            X.append(np.ascontiguousarray(x,np.float32)); Y.append(np.ascontiguousarray(y))
        x,y=torch.from_numpy(np.stack(X))[:,None],torch.from_numpy(np.stack(Y)); m=(~ring(y)).float(); y=y.float(); opt.zero_grad(set_to_none=True)
        with torch.autocast('cpu',dtype=torch.bfloat16): z=net(x.to(memory_format=LAST))
        z=z.float(); p=torch.sigmoid(z); loss=(F.binary_cross_entropy_with_logits(z,y,reduction='none')*m).sum()/m.sum()+1-(2*(p*y).sum()+1)/((p*m).sum()+y.sum()+1)
        loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(),1.); opt.step(); plan.step(); rec.append(loss.item())
        if (k+1)%100==0: print(arm,seed,k+1,round(float(np.mean(rec[-100:])),4),round(time.time()-t),flush=True)
    torch.save(net.state_dict(),out)
