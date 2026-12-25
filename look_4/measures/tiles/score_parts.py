"""Scores a test of parts: python score_parts.py JOURNAL.jsonl KEY.json [WORDS.txt]"""
import json, sys
from collections import defaultdict
key = {(k["reader"], k["tile"]): k for k in json.load(open(sys.argv[2]))}; root = None; got = []
for l in open(sys.argv[1]):
    r = json.loads(l)
    if r.get("type") == "result": v = r["result"]; got.append(json.loads(v) if isinstance(v, str) else v)
# the reader of a result: the one whose tiles fit; results come in the order of the ends, so the reader is found by the number that the agent's prompt names
readers = {}
import re
from pathlib import Path
folder = Path(sys.argv[4]) if len(sys.argv) > 4 else None
order = []
for l in open(sys.argv[1]):
    r = json.loads(l)
    if r.get("type") == "result":
        a = folder / f"agent-{r['agentId']}.jsonl"; m = re.search(r"reader_(\d+)/sheet_1", a.read_text()[:20000]); order.append(int(m.group(1)))
right, of, sure, words = defaultdict(int), defaultdict(int), defaultdict(list), []
for n, v in zip(order, got):
    for q in v["squares"]:
        k = key[n, int(q["tile"])]; ok = q["call"] == k["kind"]; g = (k["part"], k["kind"]); right[g] += ok; of[g] += 1; sure[g, ok].append(q["sure"]); right[k["part"], n] += ok; of[k["part"], n] += 1
        words.append(f"{k['part']:7s}{k['kind']:10s}{k['picture']:10s}{k['where']:12s} reader {n} {'right' if ok else 'WRONG'} {q['sure']:3d}  {q['what_tells']}")
for part in ("outer", "centre"):
    print(part, " ".join(f"{kind}: {right[part, kind]} of {of[part, kind]} right (sure {sum(sure[(part, kind), True]) / max(len(sure[(part, kind), True]), 1):.0f} when right, {sum(sure[(part, kind), False]) / max(len(sure[(part, kind), False]), 1):.0f} when wrong)" for kind in ("real", "simulated")), "| by reader", [f"{right[part, n]}/{of[part, n]}" for n in sorted(order)])
if len(sys.argv) > 3:
    with open(sys.argv[3], "w") as f:
        f.write("\n".join(sorted(words)) + "\n")
        for n, v in zip(order, got):
            f.write(f"\n===== READER {n}\n" + "\n\n".join(f"[{q}]\n{v[q]}" for q in v if q != "squares") + "\n")
