import json, re, sys
t = open(sys.argv[1]).read()
m = re.search(r"<!-- PLAN-JSON-BEGIN -->\s*```json\n(.*?)\n```\s*<!-- PLAN-JSON-END -->", t, re.S)
plan = json.loads(m.group(1))
json.dump(plan, open(sys.argv[2], "w"), indent=1)
def show(o, depth=0, key="", maxd=2):
    pad = " " * depth
    if isinstance(o, dict):
        print(f"{pad}{key}: dict[{len(o)}] {list(o)[:14]}")
        if depth < maxd:
            for k, v in o.items():
                show(v, depth + 1, k, maxd)
    elif isinstance(o, list):
        s = json.dumps(o)
        print(f"{pad}{key}: list[{len(o)}] {s[:230]}")
    else:
        print(f"{pad}{key}: {json.dumps(o)[:230]}")
show(plan, 0, "plan", 2)
print("after the block:", repr(t[m.end():][:400]))
