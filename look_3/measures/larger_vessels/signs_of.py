"""python signs_of.py FOLDER GROUP[,GROUP] KIND... : every number of a group, in units of the spread of the prints, by kind (mean over eyes)."""
import json, glob, sys, numpy as np
from collections import defaultdict
t=json.load(open("/dev/shm/look2/prints_groups33.json")); folder=sys.argv[1]; groups=sys.argv[2].split(","); kinds=sys.argv[3:]
d=defaultdict(list)
for p in glob.glob(f"/dev/shm/look2/{folder}/*.json"):
    n=p.split("/")[-1]
    if n.count(".")>1: continue
    k,e=n[:-5].rsplit("_",1); a=json.load(open(p)).get("numbers",{}); m=p[:-5]+".more.json"
    try: a={**a,**json.load(open(m))}
    except FileNotFoundError: pass
    d[k].append(a)
for g in groups:
    if g not in t: print(g,"not in table"); continue
    mean,sd=np.array(t[g]["mean"]),np.array(t[g]["sd"]); print(f"== {g}: prints", np.round(mean,3)); print("   spread", np.round(sd,3))
    for k in kinds or sorted(d):
        v=[a[g] for a in d[k] if g in a]
        if v: m=np.mean(v,0); print(f"   {k:10s}",np.round(m,3)," | ",np.round((m-mean)/np.maximum(sd,1e-9),1))
