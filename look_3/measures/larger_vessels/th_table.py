import json,glob,sys,numpy as np
from collections import defaultdict
t=json.load(open("/dev/shm/look2/prints_groups33.json")); d=defaultdict(list)
for p in glob.glob(f"/dev/shm/look2/{sys.argv[1]}/*.threads.json"): n,e=p.split("/")[-1].split(".")[0].rsplit("_",1); d[n].append(json.load(open(p)))
print("along 30 40 50 60 80 100 | run50 run80 | at walls 60 100 150"); print("prints     ",np.round(t["run on"]["mean"],3),np.round(t["at walls"]["mean"],3))
for n,v in sorted(d.items()): m=np.mean(v,0); print(f"{n:11s}",np.round([*m[1:7],*m[9:11]],3),np.round(m[11:14],3),len(v))
