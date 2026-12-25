"""How far fine vessels of a deep print keep one direction: the correlation of the local direction (doubled angle, structure tensor over 20 um) with that at a distance, outside the dark middle. python sheaves.py FILE..."""
import sys,numpy as np; from PIL import Image; from scipy import ndimage as nd
C="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/controls_deep/"
D=(3,5,7,10,14,20,30,45)
def load(f):
    a=np.asarray(Image.open(f).convert("L"),float); n=a.shape[0]; return nd.zoom(a,300/n,order=1) if n!=300 else a
def field(a,s=2.0,mid=80,edge=8):
    b=nd.gaussian_filter(a,.8); c=nd.gaussian_filter(a,6.); v=np.sqrt(nd.gaussian_filter((b-c)**2,10.))+1e-6; b=(b-c)/v
    gx,gy=nd.sobel(b,1),nd.sobel(b,0); z=nd.gaussian_filter(gx*gx-gy*gy,s)+2j*nd.gaussian_filter(gx*gy,s); e=nd.gaussian_filter(gx*gx+gy*gy,s)
    yy,xx=np.mgrid[:300,:300]; w=(np.hypot(yy-149.5,xx-149.5)>mid)&(yy>edge)&(xx>edge)&(yy<300-edge)&(xx<300-edge); return z/e,w
def corr(a,**k):
    z,w=field(a,**k); m=np.abs(z)+1e-9; u=z/m; q=np.where(w,m,0.); A=u*q; F=np.fft.fft2(A,(600,600)); W=np.fft.fft2(q,(600,600)); c=np.real(np.fft.ifft2(np.abs(F)**2)); n=np.real(np.fft.ifft2(np.abs(W)**2)); y=np.minimum(np.arange(600),600-np.arange(600)); r=np.hypot(*np.meshgrid(y,y))
    out=[]
    for d in D: k=(r>=d-.7)&(r<d+.7)&(n>1); out.append(c[k].sum()/n[k].sum())
    return out,float(m[w].mean())
if __name__=="__main__":
    print("%-24s"%"um"+" ".join("%5d"%(10*d) for d in D)+"  anisotropy")
    for f in [C+x+".png" for x in ("sacconi","singer","terheyden","zheng","kawai")]+sys.argv[1:]:
        o,m=corr(load(f)); print("%-24s"%f.split("/")[-1].replace("_deep.png","")+" ".join("%5.2f"%v for v in o)+"   %.2f"%m)
