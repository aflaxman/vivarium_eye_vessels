"""flowshow.py FLOW.json [...] : the numbers of the judge's flow solve that requirements C1 and C2 name"""
import json, sys
def find(d, *subs):
    out = []
    def walk(dd, pre=""):
        for k, v in dd.items():
            key = pre + k
            if isinstance(v, dict):
                walk(v, key + " / ")
            elif all(s in key for s in subs):
                out.append((key, v))
    walk(d)
    return out
for f in sys.argv[1:]:
    d = json.load(open(f))
    c = d["cases"]
    print(f, "cases:", list(c.keys()))
    for name, case in c.items():
        if not name.startswith("A"):
            continue
        print(" case", name[:80])
        for k, v in case.items():
            if isinstance(v, dict):
                for kk, vv in v.items():
                    s = json.dumps(vv)
                    print("    ", (k[:70] + " / " + kk)[:150], "=", s[:330])
            else:
                print("    ", k[:150], "=", json.dumps(v)[:330])
