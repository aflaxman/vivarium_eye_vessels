"""The grain of the dark middle and the ground between the lines on the tiles that readers saw: python tiles_grain.py KIT_NUMBER"""
import sys, json; sys.path[:0]=["/dev/shm/look2"]
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from stars_now import middle
n=sys.argv[1]; T="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles"
key=json.load(open(f"{T}/mixed_{n}/key/key.json")); R={}
for k in key:
    im=Image.open(f"/dev/shm/look2/kit_mixed_{n}/reader_{k['reader']}/picture_{k['picture']}.jpg").convert("L"); a=np.asarray(im.resize((300,300),Image.BOX),float); full=np.asarray(im,float)
    m,um=middle(a/255.); r=nd.distance_transform_edt(m)*um; o=nd.distance_transform_edt(~m)*um; f=(o>150); g=a/255.
    c=a[(r>150)]; e=a[(r>30)&(r<=100)]; t=a[f&(a>=0)]; name=k["name"].split("_")[0] if k["is"]=="simulated" else "published "+k["name"]
    b=nd.gaussian_filter(a,.6)-nd.gaussian_filter(a,2.6)
    R.setdefault(name,[]).append([c.mean(),c.std(),e.mean(),e.std(),np.percentile(c,95),np.percentile(c,99),(c<5).mean(),*np.percentile(t,(10,25,40,50,75,95)),b[r>150].std()])
H="mid mean, sd | edge mean, sd | mid 95 %, 99 %, share below 5 | tissue 10 25 40 50 75 95 % | mid fine"
print(H)
pub=[v for k,v in R.items() if k.startswith("published")]; 
for k in sorted(R): v=np.array(R[k]); print(k.ljust(20),len(v)," ".join(f"{x:6.1f}" for x in v.mean(0)[:6]),f"{v.mean(0)[6]:5.2f}"," ".join(f"{x:6.1f}" for x in v.mean(0)[7:]))
v=np.array([np.mean(q,0) for q in pub]); print("published (4)".ljust(20)," ".join(f"{x:6.1f}" for x in v.mean(0)[:6]),f"{v.mean(0)[6]:5.2f}"," ".join(f"{x:6.1f}" for x in v.mean(0)[7:]))
