"""pairs_of_rank.py KEY.json JOURNAL : for every two versions, in how many orders the first of them came before the second, by eye and by reader too"""
import json, sys, itertools
from collections import defaultdict
key = {(k["reader"], k["eye_number"], k["letter"]): (k["eye"], k["version"]) for k in json.load(open(sys.argv[1]))}
orders = []
for l in open(sys.argv[2]):
    r = json.loads(l)
    if r.get("type") == "result":
        v = r["result"]; v = json.loads(v) if isinstance(v, str) else v
        if isinstance(v, dict) and "eyes" in v:
            n = int(v["reader_number"])
            for e in v["eyes"]:
                o = [key[n, int(e["eye"]), q.strip().upper()] for q in e["from_most_to_least_like_the_real_ones"]]
                orders.append((n, o[0][0], [q[1] for q in o]))
names = sorted({v for _, _, o in orders for v in o})
print(len(orders), "orders; mean place (1 is the most alike):", "  ".join(f"{v} {sum(o.index(v) + 1 for _, _, o in orders) / len(orders):.2f}" for v in names))
for a, b in itertools.combinations(names, 2):
    of = [(n, e, o.index(a) < o.index(b)) for n, e, o in orders]
    by = lambda at: " ".join(f"{k}:{sum(w for *q, w in of if q[at] == k)}/{sum(1 for *q, w in of if q[at] == k)}" for k in sorted({q[at] for q in of}))
    print(f"{a} before {b}: {sum(w for *_, w in of)} of {len(of)} | eyes {by(1)} | readers {by(0)}")
