import sys, json, pickle, cam_lab, numpy as np
from PIL import Image
e=sys.argv[1]; y,x,h,w=map(int,sys.argv[2].split(",")); k=pickle.load(open(f"/dev/shm/look2/labC/{e}.pkl","rb")); C={**json.load(open("cf3.json")),"x1":dict(loss=[.5,1.],grey=[.075,2.5],feet=[.028,85.])}
o=[]
for n in sys.argv[3].split(","):
    p=cam_lab.shown(k,**{a:tuple(b) if isinstance(b,list) else b for a,b in C[n].items()})[1][y:y+h,x:x+w]; o.append(np.asarray(Image.fromarray(p).resize((w*3,h*3),Image.BICUBIC))); o.append(np.full((h*3,8),255,np.uint8))
from numbers14 import as_print
u=as_print(k["sup"])[y:y+h,x:x+w]; o.append(np.asarray(Image.fromarray(u).resize((w*3,h*3),Image.BICUBIC))); Image.fromarray(np.hstack(o)).save("look_k.png")
