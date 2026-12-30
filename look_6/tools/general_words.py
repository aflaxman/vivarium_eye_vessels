"""general_words.py JOURNAL [READERS]: what every reader of a strict test says in general, without the picture by picture part."""
import json, sys
names, results = {}, {}
for line in open(sys.argv[1], encoding="utf-8"):
    e = json.loads(line)
    if e["type"] == "started": names[e["agentId"]] = int(e["label"].split(":")[0].split()[-1])
    elif e["type"] == "result" and e.get("result"): results[names[e["agentId"]]] = e["result"]
some = [int(v) for v in sys.argv[2].split(",")] if len(sys.argv) > 2 else sorted(results)
for r in some:
    if r not in results: continue
    print(f"===== reader {r}")
    for k, v in results[r].items():
        if k in ("pictures", "refused_by_a_safeguard"): continue
        print(f"[{k}]", v if isinstance(v, str) else json.dumps(v))
