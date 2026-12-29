"""apart.py JOURNAL.jsonl KEY.json [VERSION]: how far readers tell the two kinds of whole pictures apart, whatever they call them: for
every reader the share of the pairs of a published and a simulated picture in which the simulated one is held the more real
(alike counts half), its distance from one half times two, and the mean over the readers; and how often each kind was called
real, how many calls were right, and what readers who guess would give (a million tests). VERSION (the name in
the key before the last "_") takes the simulated pictures of that version alone."""
import json, sys
import numpy as np

names, results = {}, {}
for line in open(sys.argv[1], encoding="utf-8"):
    e = json.loads(line)
    if e["type"] == "started":
        names[e["agentId"]] = int(e["label"].split(":")[0].split()[-1])
    elif e["type"] == "result" and e.get("result"):
        results[names[e["agentId"]]] = e["result"]
key = {(k["reader"], k["picture"]): k for k in json.load(open(sys.argv[2], encoding="utf-8"))}
shares, calls, right = [], {"real": [0, 0], "simulated": [0, 0]}, 0
for r in sorted(results):
    lean = {"real": [], "simulated": []}
    for p in results[r]["pictures"]:
        k = key[r, p["picture"]]
        if len(sys.argv) > 3 and k["is"] == "simulated" and k["name"].rsplit("_", 1)[0] != sys.argv[3]:
            continue
        lean[k["is"]].append(p["sure"] if p["call"] == "real" else 100 - p["sure"])
        calls[k["is"]][0] += p["call"] == "real"
        calls[k["is"]][1] += 1
        right += p["call"] == k["is"]
    a, b = (np.array(lean[k], float) for k in ("real", "simulated"))
    d = b[:, None] - a[None, :]
    shares.append(float(((d > 0) + 0.5 * (d == 0)).mean()))
apart = np.abs(np.array(shares) - 0.5) * 2
print("share of pairs in which the simulated one is held the more real, reader by reader:", [round(s, 3) for s in shares])
print("told apart", round(float(apart.mean()), 3), "| simulated called real", calls["simulated"], "| published called real", calls["real"], "| right", right, "of", sum(v[1] for v in calls.values()))
print("readers who put every published one before every simulated one:", sum(s == 0.0 for s in shares), "; the other way round:", sum(s == 1.0 for s in shares))
rng = np.random.default_rng(1)
n, m = calls["real"][1] // len(results), calls["simulated"][1] // len(results)
order = rng.random((200000, len(results), n + m))
wins = (order[..., n:, None] > order[..., None, :n]).mean((-1, -2))
guess = (np.abs(wins - 0.5) * 2).mean(1)
print("readers who guess: mean", round(float(guess.mean()), 3), "; one test of twenty reaches", round(float(np.quantile(guess, 0.95)), 3), "; as much as here in", float((guess >= apart.mean() - 1e-12).mean()), "of the tests")
