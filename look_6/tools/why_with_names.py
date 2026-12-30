"""why_with_names.py KEY JOURNAL [wishes] : every reader's reason for an eye, with the letters turned into the versions, and the wishes"""
import json, re, sys
k = json.load(open(sys.argv[1])); g = {(x["reader"], x["eye_number"], x["letter"]): x["version"] for x in k}; e = {(x["reader"], x["eye_number"]): x["eye"] for x in k}
for l in open(sys.argv[2]):
    r = json.loads(l)
    if r.get("type") != "result": continue
    v = r["result"]; n = v["reader_number"]
    for y in v["eyes"]:
        m = lambda t: re.sub(r"\b([A-H])\b(?=[:,.;) ]|$)", lambda q: g.get((n, y["eye"], q[1]), q[1]), t)
        print(f"reader {n}, eye {e[(n, y['eye'])]} ({y['how_clear']}): {' > '.join(g[(n, y['eye'], x)] for x in y['from_most_to_least_like_the_real_ones'])}\n     {m(y['why'])}")
    if len(sys.argv) > 3: print("     WISHES:", v["what_to_change_first"], "\n")
