"""What lies about the gathering points of a deep picture (as stars_now.py finds them): mean, black share, 25th and 75th percentile by distance, over those of the field. python knots_now.py NAME:PATTERN:EYES ..."""
import sys; sys.path[:0]=["/dev/shm/look2"]
from stars_now import *  # noqa: F401,F403
B=((0,20),(20,40),(40,60),(60,80),(80,110),(110,150),(150,200),(200,300),(300,450))
def about(d,least=.30,apart=22,most=12):
    d=np.asarray(d,float); m,um=middle(d/255.); o=nd.distance_transform_edt(~m)*um; E=np.minimum.reduce([yy,xx,299-yy,299-xx]); f=(o>60)&(E>8)&~CORNER; w=d[(o>300)&~CORNER].mean(); d=d/w; l,t=tensor(d); s=np.where(f,score(l*(o>0),t,20,160),-1); top=(s==nd.maximum_filter(s,2*apart+1))&(s>least); y,x=np.nonzero(top); order=np.argsort(-s[y,x])[:most]; y,x=y[order],x[order]; out=[]
    g=nd.gaussian_filter(d,1.0)
    for y0,x0 in zip(y,x):
        # the point itself: the brightest place within 40 um of the best score
        q=nd.gaussian_filter(d,2.0)[max(0,y0-4):y0+5,max(0,x0-4):x0+5]; a,b=np.unravel_index(q.argmax(),q.shape); y1,x1=max(0,y0-4)+a,max(0,x0-4)+b; r=np.hypot(yy-y1,xx-x1)*10; ok=(o>0)&~CORNER
        out.append([[d[ok&(r>=p)&(r<n)].mean(),(d[ok&(r>=p)&(r<n)]*w<=1).mean(),np.percentile(g[ok&(r>=p)&(r<n)],25),np.percentile(g[ok&(r>=p)&(r<n)],75)] for p,n in B])
    return np.array(out).mean(0) if out else np.full((len(B),4),np.nan)
if __name__=="__main__":
    V=[(q,[about(get(C+f"/controls_deep/{q}.png"))]) for q in ("sacconi","singer","terheyden","zheng")]
    for a in sys.argv[1:]: q,p,e=a.split(":"); V.append((q,[about(get(p.replace("*",x))) for x in e.split(",")]))
    for j,n in enumerate(("mean","share of black","25th percentile","75th percentile")):
        print(n.ljust(17)+" ".join(f"{a}-{b}".rjust(8) for a,b in B)); [print("  "+q.ljust(15)+" ".join(f"{z:8.3f}" for z in np.nanmean([r[:,j] for r in v],0))) for q,v in V]
