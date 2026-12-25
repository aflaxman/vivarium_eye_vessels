import json, sys
from collections import defaultdict
import numpy as np
T="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/"
import glob
def leans(j,k,only=None):
    names,res={},{}
    for l in open(j):
        e=json.loads(l)
        if e["type"]=="started": names[e["agentId"]]=int(e["label"].split(":")[0].split()[-1])
        elif e["type"]=="result" and e.get("result"): res[names[e["agentId"]]]=e["result"]
    key={(q["reader"],q["picture"]):q for q in json.load(open(k))}; out=defaultdict(list)
    for r,v in res.items():
        real=np.mean([p["sure"] if p["call"]=="real" else 100-p["sure"] for p in v["pictures"] if key[(r,p["picture"])]["is"]=="real"])
        for p in v["pictures"]:
            q=key[(r,p["picture"])]
            if q["is"]=="simulated": s=p["sure"] if p["call"]=="real" else 100-p["sure"]; out[q["name"].split("_")[-1]].append(abs(real-s))
    return out
for name,j,k in (("test 12",glob.glob(T+"as_read/deep_test_12_as_read_*/journal.jsonl")[0],T+"tiles/deep_12/key/key.json"),("test 11",glob.glob(T+"as_read/deep_test_11_as_read_20261225t13*/journal.jsonl")[0],T+"tiles/deep_11/key/key.json"),("mixed 1","/dev/shm/look2/mixed_1_part.jsonl",T+"tiles/mixed_1/key/key.json")):
    o=leans(j,k); print(name,"distance from the published ones of the same reader, by eye:",{e:round(float(np.mean(v))) for e,v in sorted(o.items())}, "mean",round(float(np.mean([x for v in o.values() for x in v]))))
