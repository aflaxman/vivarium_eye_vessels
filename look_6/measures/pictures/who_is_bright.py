"""Which vessels make the bright lines of the deep pictures: for the ridge pixels of a deep picture by classes of brightness, the share whose nearest wide piece of the network (within 15 um in the plane, of the deep bed, the intermediate one or between beds; the widest by lumen less distance) has a role and a bed, and its lumen, um: python who_is_bright.py NETS PICS EYES"""
import sys, pickle; sys.path[:0]=["SCRATCH/agents/pictures/scripts"]
import numpy as np
from scipy.spatial import cKDTree
from haze_where import get, yy, xx, CORNER, middle
from scipy import ndimage as nd
from bed_knows import ridges
R={0:"drawn",1:"stem",2:"arteriole of a bed",3:"venule of a bed",4:"arteriole between",5:"venule between",6:"collecting",7:"capillary",8:"ring",9:"innermost",10:"radial",11:"cap. between"}
nets,pics,eyes=sys.argv[1],sys.argv[2],sys.argv[3].split(","); tot={}; lum={}
for e in eyes:
    n=pickle.load(open(f"{nets}/pk_{e}.pkl","rb")); nodes,seg,meta=n[0],n[1],n[2]; cx,cy=meta["field"]["centre"]; X=nodes[["x","y","depth"]].to_numpy(float); a,b=X[seg["a"]],X[seg["b"]]; role,bed,rad=seg["role"].to_numpy(),seg["bed"].to_numpy(),seg["radius"].to_numpy()*1000
    d=np.asarray(get(f"{pics}/pk_{e}_deep.png"),float); m,um=middle(d/255.); r=nd.distance_transform_edt(~m)*um; f=(~CORNER)&(r>60)&(np.minimum.reduce([yy,xx,299-yy,299-xx])>=6); D,l,t=ridges(d/d[f].mean()); g=nd.gaussian_filter(d,.6); q=np.percentile(g[D&f],(50,80,95,99))
    keep=np.isin(bed,(2,3,4))|np.isin(role,(4,5,6)); mid=.5*(a+b)[keep]; px=(mid[:,0]-cx+1.5)*100-.5; py=(1.5-(mid[:,1]-cy))*100-.5; T=cKDTree(np.c_[py,px]); ro,be,ra=role[keep],bed[keep],rad[keep]
    for name,lo,hi in (("faint half",0,q[0]),("50-80",q[0],q[1]),("80-95",q[1],q[2]),("95-99",q[2],q[3]),("top 1",q[3],1e9)):
        y,x=np.nonzero(D&f&(g>=lo)&(g<hi)); near=T.query_ball_point(np.c_[y,x],1.5)
        for i,c in enumerate(near):
            if not c: k=("none",0); v=np.nan
            else: c=np.array(c); w=ra[c]*2-1.2*np.hypot(py[c]-y[i],px[c]-x[i])*2; j=c[w.argmax()]; k=(R[int(ro[j])],int(be[j])); v=2*ra[j]
            tot.setdefault(name,{}); tot[name][k]=tot[name].get(k,0)+1; lum.setdefault((name,k),[]).append(v)
for name,c in tot.items():
    s=sum(c.values()); print(f"{name:11s}"+"; ".join(f"{k[0]} {k[1]}: {100*v/s:.0f} % ({np.nanmedian(lum[(name,k)]):.1f} um)" for k,v in sorted(c.items(),key=lambda z:-z[1]) if v/s>.015))
