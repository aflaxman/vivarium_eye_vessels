import json, sys
for f in sys.argv[1:]:
    with open(f) as h:
        r = json.loads(h.readline())
    print(f.split("/octa/")[-1])
    print("   keys:", list(r.keys()))
    print("   string values:", {k: v for k, v in r.items() if isinstance(v, str)})
