"""Width, height and tilt of the dark middle: python shape_now.py NAME:PATTERN:EYES ..."""
import sys; sys.path[:0]=["/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from haze_get import get, C
from grain_mid import middle
def row(d):
    m,um=middle(d/255.); y,x=np.nonzero(m); s=um/1000; c=np.cov(np.vstack([x,y]))*s*s; w,v=np.linalg.eigh(c); a,b=4*np.sqrt(w[1]),4*np.sqrt(w[0]); t=np.degrees(np.arctan2(-v[1,1],v[0,1]))
    return [a,b,a/b,(t+90)%180-90,4*np.sqrt(c[0,0]),4*np.sqrt(c[1,1]),2*np.sqrt(m.sum()*s*s/np.pi)]
if __name__=="__main__":
    print("long axis, short axis, ratio, tilt of the long one (degrees from the horizontal), width, height, mean across: mm")
    import glob
    for a in sys.argv[1:]:
        n,p,e=a.split(":"); R=[row(get(p.replace("*",q))) for q in e.split(",")]
        for q,r in zip(e.split(","),R): print((n+" "+q).ljust(18)," ".join(f"{v:6.2f}" for v in r))
        print((n+" mean").ljust(18)," ".join(f"{v:6.2f}" for v in np.mean(R,0)))
