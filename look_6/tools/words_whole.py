"""words_whole.py JOURNAL KEY [FROM TO]: what every reader of a whole-picture test wrote, with the truth of every picture beside the call"""
import json, sys
J, K = sys.argv[1:3]; lo, hi = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 3 else (1, 99)
key = json.load(open(K)); print("KEY", str(key)[:300]) if "-k" in sys.argv else None
res = []
for l in open(J):
    e = json.loads(l)
    if e.get("type") == "result": res.append(e)
print(len(res), "results", list(res[0])[:8])
json.dump(res, open("/dev/shm/d/words_tmp.json", "w"))
for e in res[lo - 1: hi]:
    r = e["result"]; print("=" * 30, e.get("agentId") or e.get("label") or "")
    for k, v in r.items():
        if k == "pictures":
            for p in v: print("  ", p)
        else: print("--", k, ":", v)
