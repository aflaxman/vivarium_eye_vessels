"""print the words of the readers of a whole test, each picture with what it is: words.py JOURNAL KEY [reader ...]"""
import json
import sys

J, K = sys.argv[1:3]
want = [int(a) for a in sys.argv[3:]]
key = {(r["reader"], r["picture"]): r for r in json.load(open(K))}
order, results = [], {}
for line in open(J):
    r = json.loads(line)
    if r.get("type") == "started":
        order.append(r["agentId"])
    if r.get("type") == "result":
        results[r["agentId"]] = r["result"]
for n, agent in enumerate(order, 1):
    if agent not in results or (want and n not in want):
        continue
    res = results[agent]
    print("=" * 100)
    print("reader", n)
    for k, v in res.items():
        if k == "pictures":
            for p in v:
                it = key[(n, p["picture"])]
                print("  ", p["picture"], it["is"], it["name"], "| called", p["call"], p["sure"], "|", p["what_tells"])
        else:
            print("--", k, ":", v)
