"""Marks of the web-or-tree test by kind of picture: python score_web.py JOURNAL KEY [WORDS.txt]"""
import json, sys
import numpy as np
key = {(k["reader"], k["picture"]): k for k in json.load(open(sys.argv[2]))}; readers = {}
order = []
for l in open(sys.argv[1]):
    r = json.loads(l)
    if r["type"] == "started": order.append((r["agentId"], int(r["label"].split()[1].rstrip(":"))))
of = dict(order)
for l in open(sys.argv[1]):
    r = json.loads(l)
    if r["type"] == "result": readers[of[r["agentId"]]] = r["result"]
kinds = {}; by = {}
for k in sorted(readers):
    for p in readers[k]["pictures"]:
        q = key[(k, p["picture"])]; kinds.setdefault(q["kind"], []).append((p["web_or_tree"], p["alive"])); by.setdefault((k, q["kind"]), []).append((p["web_or_tree"], p["alive"]))
print("kind: pictures | web 1 .. 7 tree, mean (sd) | laid out 1 .. 7 grown, mean (sd)")
for n, v in kinds.items(): v = np.array(v, float); print(f"{n:8s} {len(v):3d} | {v[:,0].mean():.2f} ({v[:,0].std(ddof=1):.2f}) | {v[:,1].mean():.2f} ({v[:,1].std(ddof=1):.2f})")
print("reader by reader, mean of web_or_tree:"); names = list(kinds)
for k in sorted(readers): print(k, " ".join(f"{n} {np.mean([a for a, b in by[(k, n)]]):.2f}" for n in names), "| most like a web:", [key[(k, i)]["kind"] for i in readers[k]["most_like_a_web"]], "| most like trees:", [key[(k, i)]["kind"] for i in readers[k]["most_like_trees"]])
if len(sys.argv) > 3:
    with open(sys.argv[3], "w") as f:
        for k in sorted(readers):
            f.write(f"\n===== READER {k}\n")
            for p in readers[k]["pictures"]: q = key[(k, p["picture"])]; f.write(f"  {q['kind']:7s} {q['name']:15s} web/tree {p['web_or_tree']} alive {p['alive']}: {p['what_tells']}\n")
            f.write("  [difference] " + readers[k]["what_the_difference_is"] + "\n  [refused] " + readers[k]["refused_by_a_safeguard"] + "\n")
