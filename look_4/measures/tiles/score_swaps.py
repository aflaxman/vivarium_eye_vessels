"""Scores the swap test: python score_swaps.py JOURNAL.jsonl KEY.json WORDS.txt AGENTS_FOLDER"""
import json, re, sys
from collections import defaultdict
from pathlib import Path
key = {(k["reader"], k["tile"]): k for k in json.load(open(sys.argv[2]))}; got = []
for l in open(sys.argv[1]):
    r = json.loads(l)
    if r.get("type") == "result":
        a = Path(sys.argv[4]) / f"agent-{r['agentId']}.jsonl"; n = int(re.search(r"reader_(\d+)/sheet_1", a.read_text()[:20000]).group(1)); v = r["result"]; got.append((n, json.loads(v) if isinstance(v, str) else v))
real, of, score, words = defaultdict(int), defaultdict(int), defaultdict(list), []
for n, v in got:
    for q in v["squares"]:
        k = key[n, int(q["tile"])]; g = (k["kind"], "own grain" if k["grain"] == "its own" else "grain of the other kind"); called = q["call"] == "real"; real[g] += called; of[g] += 1; score[g].append(q["sure"] if called else 100 - q["sure"]); words.append(f"{g[0]:10s}{g[1]:24s}{k['picture']:10s}{k['grain']:10s} reader {n} called {q['call']:10s}{q['sure']:3d}  {q['what_tells']}")
for g in sorted(of): print(f"{g[0]:10s} vessels, {g[1]:24s} called real {real[g]:2d} of {of[g]:2d}   how real, 0 to 100: {sum(score[g]) / len(score[g]):.0f}")
Path(sys.argv[3]).write_text("\n".join(sorted(words)) + "\n" + "".join(f"\n===== READER {n}\n" + "\n\n".join(f"[{q}]\n{v[q]}" for q in v if q != "squares") + "\n" for n, v in got))
