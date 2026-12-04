import json, sys, collections
path, keys = sys.argv[1], set(sys.argv[2:])
c = collections.Counter()
with open(path) as h:
    for line in h:
        r = json.loads(line)
        if str(r.get("key")) in keys:
            c[(str(r.get("key")), str(r.get("variant", r.get("label", r.get("source", r.get("case", "?"))))), str(r.get("part", "")))] += 1
for k, n in sorted(c.items()):
    print("  ", k, n)
