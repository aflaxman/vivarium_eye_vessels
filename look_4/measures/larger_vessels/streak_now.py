"""The grain of the dark middle (more than 120 um inside its rim): its correlation along the rows (dx) and down the columns (dy), and how its strength goes from the centre to the rim: python streak_now.py NAME:PATTERN ..."""
import sys; sys.path[:0]=["/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from scipy import ndimage as nd
from haze_get import get, C
from grain_mid import middle
yy,xx=np.mgrid[:300,:300]; CORNER=(yy<45)&(xx<45)
def row(d,deep=120):
    d=d.astype(float); m,um=middle(d/255.); ins=nd.distance_transform_edt(m)*um; k=m&(ins>deep); w=d[(~m)&(nd.distance_transform_edt(~m)*um>400)&~CORNER].mean(); z=(d-d[k].mean())/d[k].std(); out=[]
    def c(dy,dx):
        a=k[max(0,-dy):300-max(0,dy),max(0,-dx):300-max(0,dx)]; b=k[max(0,dy):300+min(0,dy),max(0,dx):300+min(0,dx)]; q=a&b
        return (z[max(0,-dy):300-max(0,dy),max(0,-dx):300-max(0,dx)][q]*z[max(0,dy):300+min(0,dy),max(0,dx):300+min(0,dx)][q]).mean()
    out+=[c(0,j) for j in (1,2,3,4,5,6,8)]+[c(i,0) for i in (1,2,3,4,5,6,8)]+[.5*(c(1,1)+c(1,-1)),.5*(c(2,2)+c(2,-2))]
    # strength by distance from the rim, over the net; share of zero pixels; row means' spread (bands)
    out+=[d[m&(ins>a)&(ins<=b)].mean()/w for a,b in ((0,60),(60,120),(120,200),(200,300),(300,900))]
    out+=[(d[k]<=1).mean(),np.percentile(d[k],99)/w]
    rows=[d[i][k[i]].mean() for i in range(300) if k[i].sum()>25]; cols=[d[:,j][k[:,j]].mean() for j in range(300) if k[:,j].sum()>25]; n=np.mean([k[i].sum() for i in range(300) if k[i].sum()>25]); out+=[np.std(rows)/np.mean(rows),np.std(cols)/np.mean(cols)]
    return out
if __name__=="__main__":
    print(" "*11+"along the rows 1 2 3 4 5 6 8 | down the columns 1 2 3 4 5 6 8 | across both 1 2 | strength over the net 0-60 60-120 120-200 200-300 300+ um inside | black, 99 % | spread of rows, of columns")
    s=lambda r: " ".join(f"{v:5.2f}" for v in r[:7])+" | "+" ".join(f"{v:5.2f}" for v in r[7:14])+" | "+" ".join(f"{v:5.2f}" for v in r[14:16])+" | "+" ".join(f"{v:4.2f}" for v in r[16:21])+" | "+" ".join(f"{v:4.2f}" for v in r[21:23])+" | "+" ".join(f"{v:4.2f}" for v in r[23:])
    R=[(n,row(get(C+f"/controls_deep/{n}.png"))) for n in ("sacconi","singer","terheyden","zheng")]
    for n,r in R: print(n.ljust(11)+s(r))
    print("mean".ljust(11)+s(np.mean([r for _,r in R],0)))
    for a in sys.argv[1:]: n,p=a.split(":"); print(n.ljust(11)+s(np.mean([row(get(p.replace("*",e))) for e in ("2001","2005","6001")],0)))
