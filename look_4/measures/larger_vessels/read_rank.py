"""python read_rank.py NUMBER RUN_ID [CHANGE_LENGTH] : the readers of a ranking as far as they are back"""
import json,collections,sys
n_,run=sys.argv[1:3]; L=int(sys.argv[3]) if len(sys.argv)>3 else 700
J=f"/root/.claude/projects/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/subagents/workflows/{run}/journal.jsonl"
key=json.load(open(f"/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/rank_{n_}/key/key.json")); of={(k["reader"],k["eye_number"],k["letter"]):(k["eye"],k["version"]) for k in key}; R=collections.defaultdict(list); by=collections.defaultdict(lambda: collections.defaultdict(list))
for l in open(J):
    d=json.loads(l)
    if d.get("type")=="result":
        r=d["result"]; n=r["reader_number"]
        for e in r["eyes"]:
            ey=of[(n,e["eye"],"A")][0]; o=[of[(n,e["eye"],c)][1] for c in e["from_most_to_least_like_the_real_ones"]]; print(n,ey,o,e["how_clear"],"|",e["why"][:230])
            for i,v in enumerate(o,1): R[v].append(i); by[ey][v].append(i)
        if L: print("  change:",r["what_to_change_first"][:L].replace("\n"," "))
print({v:round(sum(x)/len(x),2) for v,x in sorted(R.items(),key=lambda z:sum(z[1])/len(z[1]))},len(next(iter(R.values()))) if R else 0)
for ey in by: print(" ",ey,{v:round(sum(x)/len(x),2) for v,x in sorted(by[ey].items(),key=lambda z:sum(z[1]))})
