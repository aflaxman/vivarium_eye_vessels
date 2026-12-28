"""The grain of the dark middle of a deep picture by the distance from its rim inwards (field = 1): mean, fine structure (sd of 8-26 um), its size (lag-1 and lag-2 correlation along rows and columns): python grain_deep.py NAME=DEEP_PATTERN ..."""
import sys, os; from lean import *
B=[(0,50),(50,100),(100,170),(170,250),(250,350),(350,600)]
def row(deep):
    d=grey(deep).astype(float); m,um=middle(d/255.); r=nd.distance_transform_edt(m)*um; field=~m&(~CORNER)&(E>=6)&(nd.distance_transform_edt(~m)*um>150); g=d/d[field].mean(); b=nd.gaussian_filter(g,.6)-nd.gaussian_filter(g,2.6); o=[]
    for a,c in B: w=(r>a)&(r<=c); o.append(g[w].mean() if w.sum()>60 else np.nan)
    for a,c in B: w=(r>a)&(r<=c); o.append(b[w].std() if w.sum()>60 else np.nan)
    w=r>120; x=np.where(w,b-b[w].mean(),0.); v=(x**2).sum()
    for dy,dx in ((0,1),(1,0),(0,2),(2,0),(0,3),(3,0)): o.append((x*np.roll(x,(dy,dx),(0,1))).sum()/v)
    return np.array(o)
if __name__=="__main__":
    print("mean by um inside the rim",B,"| fine structure | correlation 1 col, 1 row, 2 col, 2 row, 3 col, 3 row"); V=[]
    f=lambda v:" ".join(f"{x:.3f}" for x in v[:6])+" | "+" ".join(f"{x:.3f}" for x in v[6:12])+" | "+" ".join(f"{x:+.2f}" for x in v[12:])
    for k,(a,b) in PAIRS.items(): V.append(row(b)); print(f"{k:11s}",f(V[-1]))
    print(f"{'published':11s}",f(np.nanmean(V,0)))
    for a in sys.argv[1:]:
        n0,p=a.split("="); V=[row(p.replace("*",str(e))) for e in range(177,195) if os.path.exists(p.replace("*",str(e)))]; print(f"{n0:11s}",f(np.nanmean(V,0)),len(V)); print(f"{'  spread':11s}",f(np.nanstd(V,0)))
