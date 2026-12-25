"""Several beds with one removal on the signs of parts_now.py: python bed_grid.py X.json SUB:RES[:OFF:SCALE] EYES OUT NAME=KEPT ... ; writes the pictures into OUT"""
import sys; sys.path[:0]=["/dev/shm/look2"]; _a_=sys.argv[:]; sys.argv=[_a_[0],_a_[5].split("=")[1],_a_[1]]
import sub_grid as G
from sub_grid import *  # noqa: F401,F403
sys.argv=_a_
def bed(a):
    n,folder=a.split("="); K=load(folder,sys.argv[3].split(",")); s=list(map(float,sys.argv[2].split(":"))); s=s+[x0["n1_off"],1.0][len(s)-2:]; x={**x0,"n1_off":s[2],"n1_30":x0["n1_30"]*s[3]}; out=Path(sys.argv[4]); out.mkdir(exist_ok=True); R=[]
    for e,k in K.items():
        p=picture(k,x,cam,k["unit"],k["pitch"],s[0],s[1],int(e)); Image.fromarray(p).save(out/f"{n}_{e}_deep.png"); Image.fromarray(k["up"].astype(np.uint8)).save(out/f"{n}_{e}.png"); R.append(PN.stats(np.asarray(p,float)))
    return [np.mean([r[t] for r in R]) for t in T]
if __name__=="__main__":
    A=np.array([[PN.stats(get(C+f"/controls_deep/{q}.png"))[t] for t in T] for q in ("sacconi","singer","terheyden","zheng")]); V=sys.argv[5:]
    with Pool(3) as p: M=np.array(p.map(bed,V,chunksize=1))
    print(" "*27+"lowest highest | "+" ".join(a.split("=")[0].rjust(11) for a in V))
    for j,t in enumerate(T): lo,hi=A[:,j].min(),A[:,j].max(); print(t.ljust(27)+f"{lo:6.3f} {hi:6.3f} | "+" ".join((f"{m[j]:7.3f}"+("  in" if lo<=m[j]<=hi else "    ")).rjust(11) for m in M))
