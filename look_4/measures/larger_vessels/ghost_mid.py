"""Do vessels of the upper picture shine through in the dark middle of the deep one: inside the deep dark middle (its rim left out), the mean deep grey (field = 1) by five steps of the upper picture there, and the correlation of the two there at the fine sizes: python ghost_mid.py NAME=SUP|DEEP (with * for the eye) ..."""
import sys, glob; from lean import *
def row(sup,deep):
    d=grey(deep).astype(float); s=grey(sup).astype(float); m,um=middle(d/255.); r=nd.distance_transform_edt(m)*um; ms,_=middle(s/255.); f=(r>60); field=~m&(~CORNER)&(E>=6)&(nd.distance_transform_edt(~m)*um>150); g=d/d[field].mean(); u=nd.gaussian_filter(s,.8)/np.percentile(s[field],99); u0=u[f]; q=[.03,.08,.16,.3,.5,9]
    fine=lambda a: nd.gaussian_filter(a,.8)-nd.gaussian_filter(a,4.); lit=f&(nd.gaussian_filter(u,3)>.1); o=[]
    a=0
    for b in q: w=f&(u>=a)&(u<b); o.append(g[w].mean() if w.sum()>40 else np.nan); a=b
    c=np.corrcoef(fine(g)[lit],fine(s)[lit])[0,1] if lit.sum()>300 else np.nan; sh=np.nanmean([np.corrcoef(fine(g)[lit],np.roll(fine(s),(dy,dx),(0,1))[lit])[0,1] for dy,dx in ((6,0),(-6,0),(0,6),(0,-6),(9,9),(-9,9))]) if lit.sum()>300 else np.nan
    return np.array(o+[c,sh,f.sum()*1e-4,lit.sum()*1e-4])
if __name__=="__main__":
    print("deep grey inside the dark middle by the upper picture there (<.03 .03-.08 .08-.16 .16-.3 .3-.5 >.5 of its 99th percentile) | correlation of the fine structure, the same shifted | mm2 inside, mm2 with upper vessels"); V=[]
    f=lambda v:" ".join(f"{x:.3f}" for x in v[:6])+" | "+" ".join(f"{x:+.3f}" for x in v[6:8])+" | "+" ".join(f"{x:.2f}" for x in v[8:])
    for k,(a,b) in PAIRS.items(): V.append(row(a,b)); print(f"{k:11s}",f(V[-1]))
    print(f"{'published':11s}",f(np.nanmean(V,0)))
    for a in sys.argv[1:]:
        n0,p=a.split("="); sp,dp=p.split("|"); V=[row(sp.replace("*",str(e)),dp.replace("*",str(e))) for e in range(186,195) if __import__("os").path.exists(dp.replace("*",str(e)))]; print(f"{n0:11s}",f(np.nanmean(V,0)),len(V))
