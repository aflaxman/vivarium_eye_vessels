"""how the brightness of the deep slab's own flow follows the lumens of its bed: the kept C1 networks with the deep bed's lumens times f"""
import sys, pickle, json, time; sys.path[:0]=["/dev/shm/look2"]
import numpy as np, cam_lab2, net_mod
for e in sys.argv[1].split(","):
    net=pickle.load(open(f"/dev/shm/look2/c1/C1_{e}.pkl","rb")); base=None
    for f in (1.0,.88,1.12):
        k=cam_lab2.keep(net_mod.modified(net,{"mid_gain":.75,"deep_patch":[0.,.4,1.6,f,f]},e),7000+int(e)); F=k["flow"].astype(float); c=np.unravel_index(k["top"].argmin(),k["top"].shape); yy,xx=np.mgrid[:F.shape[0],:F.shape[1]]; r=np.hypot(yy-c[0],xx-c[1])/100.; m=r>.8
        if base is None: base=(F[m].mean(),np.sort(F[m])[-len(F[m])//5:].mean()); print(e,"mean",round(base[0],4),"brightest fifth",round(base[1],4)); continue
        a,b=F[m].mean()/base[0],np.sort(F[m])[-len(F[m])//5:].mean()/base[1]; print(e,f,"mean x",round(a,3),"power",round(np.log(a)/np.log(f),2),"brightest fifth x",round(b,3),"power",round(np.log(b)/np.log(f),2),flush=True)
