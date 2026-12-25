"""Scores a ranking: python score_rank.py JOURNAL.jsonl KEY.json"""
import json, sys
from collections import defaultdict
import itertools
key = {(k["reader"], k["eye_number"], k["letter"]): (k["eye"], k["version"]) for k in json.load(open(sys.argv[2]))}
got = []
for l in open(sys.argv[1]):
    r = json.loads(l)
    if r.get("type") == "result": v = r["result"]; got.append(json.loads(v) if isinstance(v, str) else v)
rank, wins, of, said = defaultdict(list), defaultdict(int), defaultdict(int), []
for v in got:
    n = int(v["reader_number"])
    for e in v["eyes"]:
        order = [key[n, int(e["eye"]), q.strip().upper()] for q in e["from_most_to_least_like_the_real_ones"]]
        for i, (eye, version) in enumerate(order): rank[version].append(i + 1)
        for (i, a), (j, b) in itertools.combinations(enumerate(order), 2): wins[a[1], b[1]] += 1; of[frozenset((a[1], b[1]))] += 1
        said.append((n, order[0][0], [q[1] for q in order], e["why"][:260]))
names = sorted(rank, key=lambda k: sum(rank[k]) / len(rank[k]))
for k in names: print(f"{k:12s} mean place {sum(rank[k]) / len(rank[k]):.2f} of {len(names)}   first {rank[k].count(1)} of {len(rank[k])}   " + "  ".join(f"over {b}: {wins[k, b]}/{of[frozenset((k, b))]}" for b in names if b != k))
for q in sorted(said): print(*q)
for v in got: print("READER", v["reader_number"], v["what_to_change_first"][:1200])
