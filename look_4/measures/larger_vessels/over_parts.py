"""Outer squares of a picture beside the same squares with the vessels of the deep slice drawn over it by what they are: python over_parts.py OUT.jpg PICTURE NET.pkl [TOP_UM_ABOVE_IPL]"""
import sys,pickle,os; os.environ["LOOK2_SRC"]="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole/src"; sys.path[:0]=["/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p",os.environ["LOOK2_SRC"]]
import numpy as np
from PIL import Image, ImageDraw
out,pic,net=sys.argv[1:4]; d=Image.open(pic).convert("L"); nd_,sg,meta,grid=pickle.load(open(net,"rb")); cx,cy=meta["field"]["centre"]; h=1.5; f=d.width/3.0
X,Y=(nd_.x.to_numpy()-cx+h)*f,(h-(nd_.y.to_numpy()-cy))*f; A,B=sg.a.to_numpy(),sg.b.to_numpy(); role=sg.role.to_numpy(); bed=sg.bed.to_numpy(); r=sg.radius.to_numpy()*1e3
COL={"crown":(255,90,90),"deep line":(120,200,255),"riser":(255,220,0),"feeder":(255,140,0),"between":(190,120,255),"middle":(110,230,110)}
def kind(k):
    if bed[k]==3 and role[k]==3: return "crown"
    if bed[k]==3: return "deep line"
    if role[k]==5: return "riser"
    if role[k]==4: return "feeder"
    if role[k]==11: return "between"
    if bed[k]==2: return "middle"
    return None
K=np.array([kind(k) or "" for k in range(len(sg))]); U=5; S=int(1.0*f); sq=[(round(x*f/100),round(y*f/100)) for x,y in ((196,4),(4,196),(196,196))]; big=Image.new("RGB",(3*S*U+16,2*S*U+8),(60,60,60))
for i,(x0,y0) in enumerate(sq):
    a=d.crop((x0,y0,x0+S,y0+S)).resize((S*U,S*U),Image.BICUBIC).convert("RGB"); big.paste(a,(i*(S*U+8),0)); b=a.point(lambda v:v//2); w=ImageDraw.Draw(b)
    for name in ("middle","deep line","between","feeder","riser","crown"):
        for k in np.flatnonzero(K==name):
            p=((X[A[k]]-x0)*U,(Y[A[k]]-y0)*U,(X[B[k]]-x0)*U,(Y[B[k]]-y0)*U)
            if max(p[0],p[2])<0 or min(p[0],p[2])>S*U or max(p[1],p[3])<0 or min(p[1],p[3])>S*U: continue
            w.line(p,fill=COL[name],width=max(1,int(round(r[k]*2*f*U/1000*1.0))))
    big.paste(b,(i*(S*U+8),S*U+8))
big.save(out,quality=88); print(out,big.size,f)
for n in COL: q=K==n; print(f"{n:10s} {q.sum():6d} pieces, lumen median {2*np.median(r[q]) if q.any() else 0:.1f} um, 99th {2*np.percentile(r[q],99) if q.any() else 0:.1f}")
