"""The grain of the vessel-free middle of superficial pictures: mean, spread, share of black and the correlation of its greys at one, two and three pixels, over the white"""
import sys; sys.path[:0]=["/dev/shm/look2"]
import numpy as np
from PIL import Image
from scipy import ndimage as nd
N="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/"
g=lambda f: np.asarray(Image.open(f).convert("L"),float)/255
def mid(d):
    s=nd.gaussian_filter(d,3.); low=s<0.5*np.median(s[60:240,60:240]); lab,n=nd.label(low); yy,xx=np.mgrid[:300,:300]
    best=max(range(1,n+1),key=lambda k:(lab==k).sum()*np.exp(-(((yy[lab==k].mean()-150)**2+(xx[lab==k].mean()-150)**2)/2/40**2)))
    m=nd.binary_fill_holes(lab==best); return nd.binary_erosion(m,iterations=5)
def row(d):
    m=mid(d); v=d[m]; c=[]
    for k in (1,2,3):
        a=[]
        for ax in (0,1):
            r=np.roll(d,-k,ax); q=m&np.roll(m,-k,ax); a.append(np.corrcoef(d[q],r[q])[0,1])
        c.append(np.mean(a))
    return [m.sum()*1e-4, v.mean(), v.std(), np.percentile(v,95), (v<0.02).mean(), *c]
if __name__=="__main__":
    fam={"published":[N+"look10_reader_kit/real/real_1.png",N+"look10_reader_kit/real/real_2.png",N+"controls_19/terheyden.png",N+"controls_19/zheng.png"]}
    for a in sys.argv[1:]:
        n,p,e=a.split(":"); fam[n]=[p.replace("*",x) for x in e.split(",")]
    print(f"{'':14s}  area mm2   mean    sd    95 %   black   c1    c2    c3")
    for n,fs in fam.items():
        R=np.array([row(g(f)) for f in fs]); 
        for t,f in (("least",np.min),("mean",np.mean),("most",np.max)): print(f"{n:10s}{t:6s}"+" ".join(f"{x:7.3f}" for x in f(R,0)))
