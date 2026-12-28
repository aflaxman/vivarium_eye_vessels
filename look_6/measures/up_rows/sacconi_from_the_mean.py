"""sacconi_from_the_mean.py : what the picture of Sacconi as it was cut on the first day gave. That file is lost, but runs of 24 December kept the mean and the spread over the four pictures (proto/look_3/settings/prints_five.json, prints_nb.json), and the other three
come back exactly with their cuts of the first day: so its value is four times the mean less the sum of the three. The spread is the check: it must come out as kept (where it is not held at a floor). Run through diagnosis/first.py"""
import json, sys
import numpy as np
from outline import G
import threads5, neighbours2, betti
S = "SCRATCH"; K = S + "/proto/look_3/settings/"; R = S + "/real/up/"
five, nb = json.load(open(K + "prints_five.json")), json.load(open(K + "prints_nb.json"))["neighbours"]
print("levels of betti.py", betti.LEVELS[:10])
V = {}
for n in ("singer", "terheyden", "zheng", "sacconi"):
    raw = G(R + n + ".png"); t = threads5.threads(raw); b = betti.of_picture(raw); f = np.array(neighbours2.fine(raw)).reshape(-1, 3)
    V[n] = {"followed, um": 100 * t[9], "brightness 80 um along": t[5], "parallel 30-34": f[4, 1], "parallel 46-50": f[8, 1], "closed holes a mm2": b[13]}
at = {"followed, um": ("run on", 6, 100.), "brightness 80 um along": ("run on", 4, 1.), "closed holes a mm2": ("closed", 3, 1.)}
for r in V["singer"]:
    if r in at: g, i, k = at[r]; m, sd = k * five[g]["mean"][i], k * five[g]["sd"][i]
    else: i = {"parallel 30-34": 4, "parallel 46-50": 8}[r] - 3; m, sd = nb["mean"][i], nb["sd"][i]
    three = [V[n][r] for n in ("singer", "terheyden", "zheng")]; s = 4 * m - sum(three)
    print(f"{r:26s} kept mean {m:9.4f} spread {sd:8.4f} | Singer, Terheyden, Zheng " + " ".join(f"{q:9.4f}" for q in three) + f" | Sacconi, first day {s:9.4f} (spread then {np.std(three + [s], ddof=1):8.4f}), file of today {V['sacconi'][r]:9.4f}")
