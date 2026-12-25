"""python read_whole.py NAME RUN_ID [LENGTH]: the readers of a trial of whole pictures as far as they are back"""
import json,sys
n,run=sys.argv[1:3]; L=int(sys.argv[3]) if len(sys.argv)>3 else 900
T="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles"; key=json.load(open(f"{T}/{n}/key/key.json"))
of={(k["reader"],k["picture"]):(k["is"],k["name"]) for k in key} if isinstance(key,list) else None
if of is None: print(type(key),list(key)[:5]); raise SystemExit
J=f"/root/.claude/projects/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/subagents/workflows/{run}"
import glob,re
who={}
for l in open(J+"/journal.jsonl"):
    d=json.loads(l)
    if d.get("type")=="result":
        r=d["result"]; a=d.get("agentId") or d.get("agent_id") or d.get("id"); txt=""
        for f in glob.glob(f"{J}/*{a}*.jsonl"): txt=open(f).read(40000)
        m=re.search(r"reader_(\d+)/picture_1",txt); k=int(m.group(1)) if m else -1; print("== reader",k)
        for p in r["pictures"]: g=of.get((k,p["picture"]),("?","?")); print(f"  {g[0]:9s} {g[1]:10s} called {p['call']:9s} {p['sure']:3d}: {p['what_tells'][:230]}")
        print("  TELLS:",r["what_tells_the_simulated_from_the_real"][:L]); print("  REAL HAVE:",r["what_real_ones_have"][:L//2]); print("  CLOSEST:",r["the_simulated_ones_that_came_closest"][:300])
