"""How much of the fine structure of the upper picture stands in the deep one outside the dark middle: correlation of the two at the fine sizes (8 to 40 um) at no shift, and the mean over shifts of 60 to 130 um; by thirds of the local brightness of the upper picture; the regression slope of the deep fine structure on the upper one in units of the deep field: python copy_fine.py NAME=SUP|DEEP ..."""
import sys, os; from lean import *
fine=lambda a,s=4.: nd.gaussian_filter(a,.8)-nd.gaussian_filter(a,s)
def row(sup,deep):
    d=grey(deep).astype(float); s=grey(sup).astype(float); m,um=middle(d/255.); f=~m&(~CORNER)&(E>=8)&(nd.distance_transform_edt(~m)*um>200); g=d/d[f].mean(); u=s/np.percentile(s[f],99); a,b=fine(g),fine(u); wide=nd.gaussian_filter(np.minimum(u,1.),2.); q=np.percentile(wide[f],(33,67)); o=[]
    for w in (f,f&(wide<q[0]),f&(wide>=q[0])&(wide<q[1]),f&(wide>=q[1])):
        c=np.corrcoef(a[w],b[w])[0,1]; sh=np.mean([np.corrcoef(a[w],np.roll(b,(dy,dx),(0,1))[w])[0,1] for dy,dx in ((7,3),(-7,3),(3,8),(-3,-9),(10,-6),(-9,9),(12,2),(1,-11))]); o+=[c,sh]
    w=f; k=np.cov(a[w],b[w]); o.append(k[0,1]/k[1,1]); return np.array(o)
if __name__=="__main__":
    print("all | darkest third of the upper picture | middle | brightest: correlation, the same shifted | slope"); V=[]; f=lambda v:" | ".join(f"{v[2*i]:+.3f} {v[2*i+1]:+.3f}" for i in range(4))+f" | {v[8]:+.3f}"
    for k,(a,b) in PAIRS.items(): V.append(row(a,b)); print(f"{k:11s}",f(V[-1]))
    print(f"{'published':11s}",f(np.mean(V,0)))
    for a in sys.argv[1:]:
        n0,p=a.split("="); sp,dp=p.split("|"); V=[row(sp.replace("*",str(e)),dp.replace("*",str(e))) for e in range(186,195) if os.path.exists(dp.replace("*",str(e)))]; print(f"{n0:11s}",f(np.mean(V,0)),len(V)); print(f"{'  spread':11s}",f(np.std(V,0)))
