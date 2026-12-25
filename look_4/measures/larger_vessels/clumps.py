"""Bright clumps of a deep print: the share of the square that is brighter than k medians after a blur over 20 um, inside and within .3 mm of the border"""
import sys,numpy as np; from PIL import Image; from scipy import ndimage as nd
C="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/controls_deep/"
def row(f):
    a=np.asarray(Image.open(f).convert("L"),float); n=a.shape[0]; a=nd.zoom(a,300/n,order=1) if n!=300 else a; b=nd.gaussian_filter(a,2.); m=np.median(b); e=np.zeros((300,300),bool); e[30:-30,30:-30]=True
    out=[]
    for t in (2.0,2.4,2.8):
        out+= [100*np.mean(b[e]>t*m),100*np.mean(b[~e]>t*m)]
    lab,k=nd.label(b>2.4*m); s=nd.sum(np.ones_like(b),lab,range(1,k+1)) if k else np.zeros(1); return out+[np.sort(s)[-3:].sum()/100.]
print("%-26s %s"%("","  2.0in 2.0out  2.4in 2.4out  2.8in 2.8out  three largest over 2.4 (hundredths of mm2 x .01)"))
for f in [C+x+".png" for x in ("sacconi","singer","terheyden","zheng","kawai")]+sys.argv[1:]:
    try: print("%-26s"%f.split("/")[-1]+" ".join("%6.2f"%v for v in row(f)))
    except Exception as x: print(f,x)
