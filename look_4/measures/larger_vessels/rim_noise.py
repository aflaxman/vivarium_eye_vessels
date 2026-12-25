import sys; sys.path[:0]=["/dev/shm/look2"]
from es import *  # noqa
import rim_now as R, warnings; warnings.filterwarnings("ignore")
x0=json.loads(Path("/dev/shm/look2/cam_L1.json").read_text()); [x0.setdefault(n,v) for n,v in (("loss_pow",1.0),("grain",0.0),("veil_cv",0.0),("veil_pow",1.0))]; cam=camera_of({**BASE,**places(x0)}); K=load(sys.argv[1],["2001","2005","6001"])
print("mm of ridges a mm2 inside: -200..-120 -120..-60 -60..-20 | heights | mean grey -200..-120 ... 20..60"); P=np.array([R.row(get(C+d)) for n,(u,d) in PAIRS.items()]); s=lambda r:" ".join(f"{r[4*i+1]:5.2f}" for i in (0,1,2))+" | "+" ".join(f"{r[4*i+2]:5.2f}" for i in (0,1,2))+" | "+" ".join(f"{r[4*i]:5.2f}" for i in (0,1,2,3,4))
print("prints".ljust(14)+s(P.mean(0)))
for a in sys.argv[2:]:
    o,f=map(float,a.split(":")); x={**x0,"n1_off":o,"n1_30":x0["n1_30"]*f}; print(a.ljust(14)+s(np.nanmean([R.row(deep_picture(k,x,cam,k["unit"],k["pitch"]).astype(float)) for k in K.values()],0)),flush=True)
