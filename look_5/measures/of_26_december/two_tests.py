"""two_tests.py FOLDER...: several line-ups read together: least real, called real, certainty, distance from the middle place"""
import json, sys, math
R = []; pub = []; sim = []; calls = []; pcalls = []
for D in sys.argv[1:]:
    S, A = {}, {}
    for l in open(D + "/journal.jsonl"):
        d = json.loads(l)
        if d["type"] == "started": S[d["agentId"]] = int(d["label"].split(":")[0].split()[-1])
        if d["type"] == "result" and isinstance(d.get("result"), dict): A[S[d["agentId"]]] = d["result"]
    K = {(k["reader"], k["picture"]): k for k in json.load(open(D + "/key.json"))}
    for r in A:
        L = [((p["sure"] if p["call"] == "real" else 100 - p["sure"]), p["call"], K[(r, p["picture"])]["is"][0]) for p in A[r]["pictures"]]; s = [x for x in L if x[2] == "s"][0]; o = [x for x in L if x[2] == "r"]
        R.append(1 + sum(x[0] < s[0] for x in o) + sum(x[0] == s[0] for x in o) / 2); sim.append(s[0]); pub.append(sum(x[0] for x in o) / 4); calls.append(s[1] == "real"); pcalls += [x[1] == "real" for x in o]
n = len(R); d = [a - b for a, b in zip(sim, pub)]; m = sum(d) / n; sd = math.sqrt(sum((x - m) ** 2 for x in d) / (n - 1))
print(f"{n} readers: least real {sum(r < 2 for r in R)} (ties {sum(r == 1.5 for r in R)}), most real {sum(r > 4 for r in R)}, called real {sum(calls)}, published called real {sum(pcalls)} of {len(pcalls)}; mean rank {sum(R)/n:.2f}; certainty {sum(sim)/n:.1f} for {sum(pub)/n:.1f}, difference {m:.1f} (se {sd/math.sqrt(n):.1f}); distance from the middle {sum(abs(r-3)/2 for r in R)/n:.2f}")
