"""score_parts.py KEY JOURNAL [WORDS.txt] : a test of pieces, place by place: how often each kind was called real, and how far
the readers told them apart (share of pairs in which the simulated piece is held the more real, distance from one half times two,
mean over the readers); with WORDS all their words, sorted by place."""
import json, sys
from collections import defaultdict
import numpy as np
names, results = {}, {}
for line in open(sys.argv[2], encoding="utf-8"):
    e = json.loads(line)
    if e["type"] == "started": names[e["agentId"]] = int(e["label"].split(":")[0].split()[-1])
    elif e["type"] == "result" and e.get("result"): results[names[e["agentId"]]] = e["result"]
key = {(k["reader"], k["picture"]): k for k in json.load(open(sys.argv[1], encoding="utf-8"))}
lean, called, right, words = defaultdict(list), defaultdict(list), defaultdict(list), []
for r, res in sorted(results.items()):
    for p in res["pictures"]:
        k = key[r, p["picture"]]; s = p["sure"] if p["call"] == "real" else 100 - p["sure"]; v = (k["place"], k["is"], k["name"].split(":")[0] if k["is"] == "simulated" and ":" in k["name"] else "")
        lean[r, v].append(s); called[v].append(p["call"] == "real"); right[k["place"]].append(p["call"] == k["is"])
        words.append((k["place"], k["is"], f"R{r} {k['place']:6s} {k['is']:9s} {k['name']:16s} called {p['call']:9s} {p['sure']:3d}: {p['what_tells']}"))
versions = sorted({v[2] for _, v in lean if v[1] == "simulated"})
for place in ("corner", "side", "edge"):
    for w in versions:
        a = [(np.array(lean[r, (place, "real", "")]), np.array(lean[r, (place, "simulated", w)])) for r in sorted(results) if (r, (place, "simulated", w)) in lean]
        win = np.array([((s[:, None] > t[None]) + 0.5 * (s[:, None] == t[None])).mean() for t, s in a])
        c, d = called[place, "real", ""], called[place, "simulated", w]
        print(f"{place:7s} {w:10s} published called real {sum(c):2d} of {len(c):2d}, simulated {sum(d):2d} of {len(d):2d}; the simulated one held the more real in {win.mean():.2f} of the pairs; told apart {np.mean(np.abs(win - 0.5) * 2):.2f}")
print("right", {p: f"{sum(v)} of {len(v)}" for p, v in right.items()}, "readers", len(results))
if len(sys.argv) > 3:
    words.sort(); text = [w[2] for w in words]
    for r, res in sorted(results.items()): text += [f"\n[R{r} {a}]\n{t}" for a, t in res.items() if a != "pictures"]
    open(sys.argv[3], "w", encoding="utf-8").write("\n".join(text) + "\n")
