"""Whether lines along the rows look other than lines across them in a deep picture: share of the ridge strength by direction (within 22.5 degrees of the rows, of the columns, of the two diagonals), mean length (um) of unbroken bright runs by direction, and the change of brightness along them. python along_rows.py NAME:PATTERN:EYES ..."""
import sys; sys.path[:0]=["/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from scipy import ndimage as nd
from haze_get import get, C
from grain_mid import middle
from stars_now import tensor, CORNER, xx, yy
from strokes_now import arcs
from skimage.morphology import thin
def row(d):
    d=np.asarray(d,float); m,um=middle(d/255.); r=np.where(m,-1.,nd.distance_transform_edt(~m)*um); E=np.minimum.reduce([yy,xx,299-yy,299-xx]); f=(~CORNER)&(r>250)&(E>=8); w=d[f&(r>300)].mean(); g=nd.gaussian_filter(d,.8)/w; l,t=tensor(d/w,1.0); q=np.round(np.mod(t,np.pi)/(np.pi/4)).astype(int)%4; tot=l[f].sum(); a=[l[f&(q==k)].sum()/tot for k in range(4)]
    H=[nd.gaussian_filter(d/w,1.0,order=z) for z in ((2,0),(1,1),(0,2))]; s=-(H[0]+H[2]-np.sqrt((H[0]-H[2])**2+4*H[1]**2))/2; on=thin(s>.05)&f&(g>1.); y,x=np.nonzero(on); b,ang=arcs(g,y.astype(float),x.astype(float),200); z=np.round(np.mod(ang,np.pi)/(np.pi/4)).astype(int)%4; A=f.sum()*1e-4
    c=[((b>1.4)&(z==k)).sum()*.01/A for k in range(4)]; return a+c
if __name__=="__main__":
    R=[(q,row(get(C+f"/controls_deep/{q}.png"))) for q in ("sacconi","singer","terheyden","zheng")]; R+=[("prints",list(np.mean([r for _,r in R],0)))]
    for a in sys.argv[1:]: q,p,e=a.split(":"); R.append((q,list(np.mean([row(get(p.replace("*",x))) for x in e.split(",")],0))))
    print("share of the ridge strength: along rows, diagonal, columns, diagonal | bright strokes of 200 um, mm a mm2, the same"); [print(q.ljust(12)+" ".join(f"{v:.3f}" for v in r[:4])+"  | "+" ".join(f"{v:5.2f}" for v in r[4:])) for q,r in R]
