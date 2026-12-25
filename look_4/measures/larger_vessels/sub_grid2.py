"""As sub_grid.py, with the ways in which the noise of the removal can enter: python sub_grid2.py KEPT X.json 'MODE:SUB:RES[:OFF:SCALE]' ...  add: added after the composition; max: stands against flow and noise as they stand against each other; floor: added to the static noise before that"""
import sys; sys.path[:0]=["/dev/shm/look2"]
import sub_grid as G; from fast import _a, as_print
from sub_grid import *  # noqa: F401,F403
T=["in0-80 ridge 2.2 elong","in0-80 ridge 3.2 elong","in0-80 ridge 4.7 elong","in0-80 ridge 2.2 along rim","in0-80 ridge 3.2 along rim","in0-80 p97","in0-80 p90","in0-80 p75","in0-80 p50","in0-80 black","in0-80 band 1.0 sd","in0-80 band 2.2 sd","in0-80 coh 0.7","in80+ black","in80+ mean","in80+ p97","in80+ band 1.0 sd","in80+ band 2.2 sd","in80+ coh 1.0","in80+ coh 1.0 sd","in80+ band 0.7 skew","rim0-150 ridge 0.7 top","rim0-150 p50","rim0-150 coh 0.7","rim0-150 band 3.2 sd","outer p50","outer p97","outer black","outer coh 0.7","outer coh 1.0","outer coh 1.5","outer bands 1.0-1.5","outer band 4.7 sd"]
def picture2(k,x,preset,unit,pitch,mode,sub,res,seed):
    A=np.minimum(k["above"]/unit,1.0); lost=1.0-x["loss"]*A**x["loss_pow"]; g=x["n1_g"]; scale=x["n1_30"]/(1+30*g); noise=np.maximum(x["n1_off"]+scale*(1.0+g*k["held"])*k["q"],0.0)*unit*lost; flow=k["flow"]*lost
    left=x["residue"]*k["tail"]; own=res*unit*A*k["z2"]
    if mode=="floor": noise=np.maximum(noise+own,0.0)
    shown=np.maximum(np.maximum(np.where(flow>left,x["gain"]*flow,0.0),left),noise)
    if mode=="max": shown=np.maximum(shown,own)
    if mode=="add": shown=shown+own
    shown=np.maximum(shown-sub*unit*A,0.0)
    if x["veil"]>0: shown=shown+x["veil"]*unit*A**x["veil_pow"]
    d=preset.display; p=_a.processed(shown/unit,d,1.0,pitch); return as_print(_a.exported(_a.grey_levels(p,d.black,_a.white_of_shot(d,d.black,None),d.gamma,d.levels),preset.export_pixels,d.jpeg_quality))
def one2(a):
    q=a.split(":"); s=list(map(float,q[1:])); s=s+[x0["n1_off"],1.0][len(s)-2:]; x={**x0,"n1_off":s[2],"n1_30":x0["n1_30"]*s[3]}
    R=[PN.stats(np.asarray(picture2(k,x,cam,k["unit"],k["pitch"],q[0],s[0],s[1],int(e)),float)) for e,k in K.items()]; return [np.mean([r[t] for r in R]) for t in T]
if __name__=="__main__":
    A=np.array([[PN.stats(get(C+f"/controls_deep/{q}.png"))[t] for t in T] for q in ("sacconi","singer","terheyden","zheng")]); V=[a for a in sys.argv[3:]]
    with Pool(2) as p: M=np.array(p.map(one2,V,chunksize=1))
    w=max(12,max(map(len,V))+1); print(" "*27+"lowest highest | "+" ".join(a.rjust(w) for a in V))
    for j,t in enumerate(T): lo,hi=A[:,j].min(),A[:,j].max(); print(t.ljust(27)+f"{lo:6.3f} {hi:6.3f} | "+" ".join((f"{m[j]:7.3f}"+("  in" if lo<=m[j]<=hi else "    ")).rjust(w) for m in M))
