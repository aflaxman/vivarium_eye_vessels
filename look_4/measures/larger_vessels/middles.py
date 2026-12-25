"""Crops of .6 mm at the middle of the dark centre of deep pictures, their greys stretched to the 99.5th percentile of the crop, enlarged 8 times: python middles.py OUT.png NAME=PATTERN ... (published first)"""
import sys, glob; sys.path[:0]=["/dev/shm/look2"]
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from haze_where import get
from haze_fit import pairs
from stars_now import middle
R=30; Z=7
def crop(d):
    d=np.asarray(d,float); m,um=middle(d/255.); y,x=np.unravel_index(nd.distance_transform_edt(m).argmax(),m.shape); y,x=np.clip([y,x],R,299-R); c=d[y-R:y+R,x-R:x+R]; return np.uint8(np.clip(c/np.percentile(c,99.5)*230,0,255))
rows=[("published",[crop(get(p[1])) for p in pairs.values()])]
for a in sys.argv[2:]: n,p=a.split("="); rows.append((n,[crop(get(f)) for f in sorted(glob.glob(p))[:4]]))
S=2*R*Z+6; im=Image.new("L",(4*S,len(rows)*(S+18)),40); dr=ImageDraw.Draw(im)
for j,(n,C) in enumerate(rows):
    dr.text((4,j*(S+18)+3),n,fill=255)
    for i,c in enumerate(C): im.paste(Image.fromarray(c).resize((2*R*Z,2*R*Z),Image.BICUBIC),(i*S,j*(S+18)+18))
im.save(sys.argv[1]); print(im.size)
