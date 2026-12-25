"""One place of a deep picture with parts of the network taken out: python parts_of_place.py OUT.png"""
import sys, runpy, pickle, zlib; a_=sys.argv[1]; sys.argv=["fill_try.py","/dev/shm/look2/f8.json","/dev/shm/look2/zz","2001","pk2/pk_","1"]
G=runpy.run_path("/dev/shm/look2/fill_try.py",run_name="m"); filled,shaped,camera_of,pictures=G["filled"],G["shaped"],G["camera_of"],G["pictures"]
import numpy as np
from PIL import Image, ImageDraw
from numbers14 import as_print
net=pickle.load(open("/dev/shm/look2/pk2/pk_2001.pkl","rb")); s=zlib.crc32(b"2001"); q,_,_=filled(shaped(net,s,arms=.9,bend=6.,bend_um=80.,beads=.3,beads_um=60.),seed=s,to=25.,lumen=.6)
sg=q[1]; cut=lambda k:(q[0],sg[k].reset_index(drop=True),q[2],q[3]); V={"whole":q,"no feeders":cut(sg.role!=4),"no risers":cut(sg.role!=5),"no caps between":cut(sg.role!=11),"no middle":cut(sg.bed!=2),"no crowns":cut(~((sg.bed==3)&(sg.role==3))),"no upper":cut(~sg.bed.isin([0,1])),"deep alone":cut(sg.bed==3)}
R=[]
for n,v in V.items():
    p=as_print(pictures(v,camera_of({}),9001)["deep"]); c,r=int((785+1500)/10),int((1500+835)/10); z=Image.fromarray(np.ascontiguousarray(p[r-25:r+25,c-25:c+25])).resize((250,250),Image.BICUBIC); ImageDraw.Draw(z).text((4,4),n,fill=255); R.append(z)
b=Image.new("L",(4*256,2*256),128); [b.paste(z,((i%4)*256,(i//4)*256)) for i,z in enumerate(R)]; b.save(a_)
x,y,d=(q[0][c].to_numpy() for c in ("x","y","depth")); cx,cy=q[2]["field"]["centre"]; X,Y=(x-cx)*1e3,(y-cy)*1e3; m=(np.abs(.5*(X[sg.a]+X[sg.b])-735)<90)&(np.abs(.5*(Y[sg.a]+Y[sg.b])+812)<22)
for i in np.flatnonzero(m)[:]:
    r=sg.iloc[i]
    if r.radius*2e3>5: print(int(r.bed),int(r.role),"lumen",round(r.radius*2e3,1),"x",round(X[int(r.a)]),round(X[int(r.b)]),"y",round(Y[int(r.a)]),round(Y[int(r.b)]),"depth",round(d[int(r.a)]*1e3),round(d[int(r.b)]*1e3))
