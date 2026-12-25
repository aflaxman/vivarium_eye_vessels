"""the tissue above the deep slab by the distance from the fovea, against the outward fall of the trial camera"""
import pickle, numpy as np
rows=[]
for e in range(186,195):
    k=pickle.load(open(f"/dev/shm/look2/labP/{e}.pkl","rb")); top=k["top"].astype(float); c=np.unravel_index(top.argmin(),top.shape)
    yy,xx=np.mgrid[:top.shape[0],:top.shape[1]]; r=np.hypot(yy-c[0],xx-c[1])/100.
    rows.append([top[(r>=a)&(r<a+.1)].mean() for a in np.arange(0,2.0,.1)])
rows=np.array(rows); a=.2
print(" r mm  tissue um (sd of eyes)   fall wanted   exp(-(t-t0)/L) for L=300,400,600")
m=rows.mean(0)
for i,r in enumerate(np.arange(0,2.0,.1)+.05):
    d=max(r-.5,0); f=1+.4*a-a*(1-np.exp(-(d/.7)**2)); print(f"{r:5.2f}  {m[i]:6.1f} ({rows[:,i].std():4.1f})   {f:.3f}   ", "  ".join(f"{np.exp(-(m[i]-m[5])/L)*1.08:.3f}" for L in (200,300,400,600)))
