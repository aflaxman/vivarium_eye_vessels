import sys; sys.path[:0]=["/dev/shm/look2"]
import numpy as np
from PIL import Image
from haze_get import get, C
out=sys.argv[1]; gain=float(sys.argv[2]); S=520; items=[a.rsplit("@",1) for a in sys.argv[3:]]; cols=3; rows=(len(items)+cols-1)//cols
W=Image.new("L",(cols*S+(cols-1)*8,rows*S+(rows-1)*8),255)
for i,(p,at) in enumerate(items):
    y,x=(int(v) for v in at.split(",")); d=get(p.replace("C/",C+"/")); d=np.clip(d*255*gain/np.percentile(d,99.5),0,255); im=Image.fromarray(d[y:y+104,x:x+104].astype(np.uint8)).resize((S,S),Image.BICUBIC); W.paste(im,((i%cols)*(S+8),(i//cols)*(S+8)))
W.save(out)
