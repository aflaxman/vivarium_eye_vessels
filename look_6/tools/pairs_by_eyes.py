"""pairs_by_eyes.py KEY.json JOURNAL EYES : as pairs_of_rank.py, over the eyes that are named alone and over the others"""
import json, sys, itertools
key = {(k["reader"], k["eye_number"], k["letter"]): (k["eye"], k["version"]) for k in json.load(open(sys.argv[1]))}
orders, clean = [], set(sys.argv[3].split(","))
for l in open(sys.argv[2]):
    r = json.loads(l)
    if r.get("type") == "result":
        v = r["result"]; v = json.loads(v) if isinstance(v, str) else v
        if isinstance(v, dict) and "eyes" in v:
            n = int(v["reader_number"])
            for e in v["eyes"]:
                o = [key[n, int(e["eye"]), q.strip().upper()] for q in e["from_most_to_least_like_the_real_ones"]]
                orders.append((o[0][0], [q[1] for q in o]))
names = sorted({v for _, o in orders for v in o})
for said, of in (("these eyes", [o for e, o in orders if e in clean]), ("the others", [o for e, o in orders if e not in clean])):
    print(said, len(of), "orders; mean place", "  ".join(f"{v} {sum(o.index(v) + 1 for o in of) / len(of):.2f}" for v in names))
    print("   ", "  ".join(f"{a}<{b} {sum(o.index(a) < o.index(b) for o in of)}" for a, b in itertools.combinations(names, 2)))
