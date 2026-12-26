import json, sys, textwrap
PART = sys.argv[1]
for l in open("/root/.claude/projects/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/subagents/workflows/wf_8cf20c58-40a/journal.jsonl"):
    d = json.loads(l)
    if d.get("type") == "started" and d.get("label") == "review:" + PART: who = d["agentId"]
for l in open("/root/.claude/projects/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/subagents/workflows/wf_8cf20c58-40a/journal.jsonl"):
    d = json.loads(l)
    if d.get("type") == "result" and d["agentId"] == who:
        r = d["result"]
        for i, f in enumerate(r["findings"], 1):
            print(f"[{i}] {f['file']}:{f['line']} | {f['kind']} | {f['weight']}\n  WHAT {f['what']}\n  CASE {f['consequence']}\n  MEND {f['mending']}\n  CHECKED {f['checked'][:500]}\n")
        print("LOOKED AT", r["looked_at"][:2500])
