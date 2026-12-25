"""Threads or dots: the pieces of the grain of the dark middle above its 60th, 70th, 80th percentile (length of their skeleton weighted by it, um; pieces a mm2), and blob against ridge. python worms.py KEPT X.json 'OFF:SCALE[:FAST:SLOW]' ... | python worms.py pics NAME:PATTERN ..."""
import sys; sys.path[:0]=["/dev/shm/look2"]
from es import *  # noqa: F401,F403
from grain_mid import middle
from skimage.morphology import skeletonize
from skimage.measure import euler_number
import mid_vals
def row(d):
    d=np.asarray(d,float); m,um=middle(d/255.); ins=nd.distance_transform_edt(m)*um; k=m&(ins>110); g=nd.gaussian_filter(d,.5); out=[]; A=k.sum()*1e-4
    for q in (60,70,80):
        on=(g>np.percentile(g[k],q))&k; lab,n=nd.label(on,np.ones((3,3))); sk=skeletonize(on); L=np.bincount(lab[sk],minlength=n+1)[1:]; out+=[10*np.average(L,weights=L),n/A]
    H=[nd.gaussian_filter(d,.9,order=o) for o in ((2,0),(1,1),(0,2))]; r=np.sqrt((H[0]-H[2])**2+4*H[1]**2); l1=-(H[0]+H[2]-r)/2; l2=-(H[0]+H[2]+r)/2; top=(g==nd.maximum_filter(g,3))&k; out+=[(np.maximum(l2,0)[k].mean()/np.maximum(l1,0)[k].mean()),np.median(l2[top]/l1[top])]
    return out+mid_vals.row(d)
if __name__=="__main__":
    f=lambda r:" ".join(f"{r[i]:4.0f} {r[i+1]:4.0f} |" for i in (0,2,4))+" "+" ".join(f"{v:5.3f}" for v in r[6:8])+" | "+" ".join(f"{v:4.2f}" for v in r[8:])
    print(" "*16+"above p60: length, pieces | p70 | p80 | blob/ridge, at maxima | mean cv black p50 p70 p80 p90 p95 p99")
    P=[(n,row(get(C+d))) for n,(u,d) in PAIRS.items()]; [print(n.ljust(16)+f(r)) for n,r in P]; print("mean".ljust(16)+f(np.mean([r for _,r in P],0)))
    if sys.argv[1]=="pics":
        for a in sys.argv[2:]: n,p=a.split(":"); print(n.ljust(16)+f(np.mean([row(get(p.replace("*",e))) for e in ("2001","2005","6001")],0)))
        raise SystemExit
    import dataclasses
    x0=json.loads(Path(sys.argv[2]).read_text()); [x0.setdefault(n,v) for n,v in (("loss_pow",1.0),("grain",0.0),("veil_cv",0.0),("veil_pow",1.0))]; cam=camera_of({**BASE,**places(x0)}); K=load(sys.argv[1],["2001","2005","6001"])
    for a in sys.argv[3:]:
        o,s=map(float,a.split(":")[:2]); x={**x0,"n1_off":o,"n1_30":x0["n1_30"]*s}; print(a.ljust(16)+f(np.mean([row(deep_picture(k,x,cam,k["unit"],k["pitch"])) for k in K.values()],0)),flush=True)
