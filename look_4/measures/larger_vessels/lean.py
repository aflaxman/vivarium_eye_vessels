"""Which way the lines of a picture run, against the fovea, against the wide vessels of the superficial picture of the same scan and against the rows, by the distance from the rim: python lean.py NAME=SUP_PATTERN|DEEP_PATTERN ... ("published" is always there)"""
import sys, json, glob
sys.argv_keep=sys.argv; from scatter import *
S=C+"/controls_19/"; Q=C+"/look10_reader_kit/real/"; CD=C+"/controls_deep/"
PAIRS={"sacconi":(Q+"real_1.png",CD+"sacconi.png"),"singer":(Q+"real_2.png",CD+"singer.png"),"terheyden":(S+"terheyden.png",CD+"terheyden.png"),"zheng":(S+"zheng.png",CD+"zheng.png")}
BW=bank([9.5,13.5,19.])
def zed(d,lams,b,sig=3.):
    q=np.sqrt(d); q=np.pad(q-q.mean(),pad,mode="reflect"); F=np.fft.fft2(q); z=0; t=0
    for lam in lams:
        A=np.array([nd.gaussian_filter(np.abs(np.fft.ifft2(F*b[lam,l]))[pad:-pad,pad:-pad],sig) for l in range(L)]); z=z+(A*np.exp(2j*np.pi*np.arange(L)/L)[:,None,None]).sum(0); t=t+A.sum(0)
    return z/t,t
BINS=[(0,150),(150,300),(300,450),(450,600),(600,800),(800,1100)]
def row(sup,deep):
    d=grey(deep).astype(float) if isinstance(deep,str) else deep; s=grey(sup).astype(float); m,um=middle(d/255.); r=np.where(m,-1.,nd.distance_transform_edt(~m)*um); base=(~CORNER)&(E>=6)&(r>=0); y0,x0=nd.center_of_mass(m); th=np.arctan2(yy-y0,xx-x0)
    zd,td=zed(d,(4.8,6.7),B1); zs,ts=zed(s,(9.5,13.5,19.),BW); zf,_=zed(s,(4.8,6.7),B1); u=np.exp(-2j*th); far=base&(r>=300)
    o=[(zd*u).real[base&(r>=a)&(r<b)].mean() for a,b in BINS]+[(zf*u).real[base&(r>=a)&(r<b)].mean() for a,b in BINS]
    w=ts*np.abs(zs)>np.percentile((ts*np.abs(zs))[far],70); o+= [(zd*np.conj(zs)/np.abs(zs)).real[far&w].mean(),(zd*np.conj(zs)/np.abs(zs)).real[far&~w].mean(),zd[far].mean().real,zd[far].mean().imag,(zd*np.exp(-4j*th)*0+zd**2*np.exp(-4j*th)).real[far].mean(),np.abs(zd)[far].mean(),(zs*u).real[far].mean()]
    return np.array(o)
if __name__=="__main__":
    print("lean of the lines (+ about the fovea, - towards it) of the deep picture by distance from the rim",BINS,"| of the superficial one | with the wide superficial vessels above: under them, elsewhere (+ along) | with the rows: + upright? , skew | both ways about | strength | wide superficial vessels themselves")
    f=lambda v:" ".join(f"{x:+.3f}" for x in v[:6])+" | "+" ".join(f"{x:+.3f}" for x in v[6:12])+" | "+" ".join(f"{x:+.3f}" for x in v[12:14])+" | "+" ".join(f"{x:+.3f}" for x in v[14:16])+" | "+" ".join(f"{x:+.3f}" for x in v[16:])
    V=[]
    for k,(a,b) in PAIRS.items(): V.append(row(a,b)); print(f"{k:11s}",f(V[-1]))
    print(f"{'published':11s}",f(np.mean(V,0)))
    for a in sys.argv[1:]:
        n0,p=a.split("="); sp,dp=p.split("|"); V=[row(s,s.replace(sp.split("*")[0],dp.split("*")[0]).replace(sp.split("*")[1],dp.split("*")[1])) for s in sorted(glob.glob(sp)) if "deep" not in s and "export" not in s]; print(f"{n0:11s}",f(np.mean(V,0)),len(V)); print(f"{'  spread':11s}",f(np.std(V,0)))
