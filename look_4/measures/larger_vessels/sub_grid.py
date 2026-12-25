"""A grid of the subtracting removal on the signs of signs_now.py: python sub_grid.py KEPT X.json 'SUB:RES[:OFF:SCALE]' ..."""
import sys; sys.path[:0]=["/dev/shm/look2"]
from sub_try import *  # noqa: F401,F403
import parts_now as PN
from multiprocessing import Pool
T=["in0-80 ridge 2.2 elong","in0-80 ridge 3.2 elong","in0-80 ridge 2.2 along rim","in0-80 ridge 3.2 along rim","in0-80 p97","in0-80 p90","in0-80 p75","in0-80 p50","in0-80 black","in0-80 band 1.0 sd","in0-80 band 2.2 sd","in80+ black","in80+ mean","in80+ p97","in80+ band 1.0 sd","in80+ band 2.2 sd","in80+ coh 1.0 sd","rim0-150 ridge 0.7 top","rim0-150 p50","rim0-150 coh 0.7","rim0-150 band 3.2 sd","outer p50","outer p97","outer black","outer band 4.7 sd"]
x0=json.loads(Path(sys.argv[2]).read_text()); [x0.setdefault(n,v) for n,v in (("loss_pow",1.0),("grain",0.0),("veil_cv",0.0),("veil_pow",1.0))]; cam=camera_of({**BASE,**places(x0)}); K=load(sys.argv[1],["2001","2005","6001"])
def one(a):
    s=list(map(float,a.split(":"))); s=s+[x0["n1_off"],1.0][len(s)-2:]; x={**x0,"n1_off":s[2],"n1_30":x0["n1_30"]*s[3]}
    R=[PN.stats(np.asarray(picture(k,x,cam,k["unit"],k["pitch"],s[0],s[1],int(e)),float)) for e,k in K.items()]; return [np.mean([r[t] for r in R]) for t in T]
if __name__=="__main__":
    A=np.array([[PN.stats(get(C+f"/controls_deep/{q}.png"))[t] for t in T] for q in ("sacconi","singer","terheyden","zheng")]); V=[a for a in sys.argv[3:]]
    with Pool(2) as p: M=np.array(p.map(one,V,chunksize=1))
    print(" "*27+"lowest highest | "+" ".join(a.rjust(11) for a in V))
    for j,t in enumerate(T): lo,hi=A[:,j].min(),A[:,j].max(); print(t.ljust(27)+f"{lo:6.3f} {hi:6.3f} | "+" ".join((f"{m[j]:7.3f}"+("  in" if lo<=m[j]<=hi else "    ")).rjust(11) for m in M))
