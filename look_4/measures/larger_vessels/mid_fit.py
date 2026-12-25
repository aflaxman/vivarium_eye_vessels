"""Noise of the deep picture against the grain of the dark middle of the prints: python mid_fit.py KEPT X.json 'OFF:SCALE_FACTOR' ..."""
import sys; sys.path[:0]=["/dev/shm/look2"]
from es import *  # noqa: F401,F403
from grain_mid import middle
import streak_now as S
def row(d):
    d=np.asarray(d,float); m,um=middle(d/255.); ins=nd.distance_transform_edt(m)*um; k=m&(ins>120); w=d[(~m)&(nd.distance_transform_edt(~m)*um>400)&~((yy<45)&(xx<45))].mean(); v=d[k]/w; r=S.row(d)
    return [v.mean(),v.std()/v.mean(),(d[k]<=1).mean(),*[np.percentile(v,q) for q in (50,70,80,90,95,99)],r[23],r[24]]
P=np.array([row(get(C+d)) for n,(u,d) in PAIRS.items()]); print("               mean  cv   black  p50  p70  p80  p90  p95  p99 | rows cols"); f=lambda r:" ".join(f"{v:5.2f}" for v in r)
for (n,_),r in zip(PAIRS.items(),P): print(n.ljust(14)+f(r))
print("mean".ljust(14)+f(P.mean(0)))
x0=json.loads(Path(sys.argv[2]).read_text()); [x0.setdefault(n,v) for n,v in (("loss_pow",1.0),("grain",0.0),("veil_cv",0.0),("veil_pow",1.0))]; cam=camera_of({**BASE,**places(x0)}); K=load(sys.argv[1],["2001","2005","6001"])
for a in sys.argv[3:]:
    o,s=map(float,a.split(":")); x={**x0,"n1_off":o,"n1_30":x0["n1_30"]*s}; print(a.ljust(14)+f(np.mean([row(deep_picture(k,x,cam,k["unit"],k["pitch"])) for k in K.values()],0)),flush=True)
