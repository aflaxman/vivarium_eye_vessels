"""The lean round the fovea by the size of what leans and the distance from the rim, for the upper layer and the deep one: python lean_sizes.py up|deep NAME=PATTERN ..."""
import sys, glob; from scatter_up import *
import scatter
LS=[4.8,6.7,9.5,13.5,19.,27.]; BB=scatter.bank(LS); BI=[(0,200),(200,400),(400,700),(700,1200)]
def row(d,inner=None):
    d=d.astype(float); m,um=middle(d/255.); r=np.where(m,-1.,nd.distance_transform_edt(~m)*um); base=(~CORNER)&(E>=6)&(r>=0); y0,x0=nd.center_of_mass(m); th=np.arctan2(yy-y0,xx-x0); q=np.sqrt(d); q=np.pad(q-q.mean(),pad,mode="reflect"); F=np.fft.fft2(q); o=[]
    for lam in LS:
        A=np.array([np.abs(np.fft.ifft2(F*BB[lam,l]))[pad:-pad,pad:-pad] for l in range(L)]); z=(A*np.exp(2j*np.pi*np.arange(L)/L)[:,None,None]).sum(0); t=A.sum(0); c=(z*np.exp(-2j*th)).real
        o+=[c[base&(r>=a)&(r<b)].sum()/t[base&(r>=a)&(r<b)].sum() for a,b in BI]
    return np.array(o)
if __name__=="__main__":
    real=UP if sys.argv[1]=="up" else REAL; f=lambda v:" | ".join(" ".join(f"{x:+.3f}" for x in v[4*i:4*i+4]) for i in range(len(LS)))
    print("lean by size (um)",[int(10*x) for x in LS],"each at",BI); P=np.array([row(g(b)) for b in real.values()]); print(f"{'published':11s}",f(P.mean(0))); print(f"{'  least':11s}",f(P.min(0))); print(f"{'  most':11s}",f(P.max(0)))
    for a in sys.argv[2:]:
        n0,p=a.split("="); V=np.array([row(g(x)) for x in sorted(glob.glob(p)) if "export" not in x and (("deep" in x)==(sys.argv[1]=="deep"))]); print(f"{n0:11s}",f(V.mean(0)),len(V)); print(f"{'  spread':11s}",f(V.std(0)))
