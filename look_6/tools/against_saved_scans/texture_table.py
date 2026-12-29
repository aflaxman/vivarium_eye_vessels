"""texture_table.py FILE.json NAME ... [-n N] [-k PREFIX,PREFIX] : what is farthest from the real ones in the first version named, in robust SD between real eyes, and the same in the others; at the end the root mean square over all statistics"""
import json, sys, numpy as np
a = sys.argv[1:]; n = int(a[a.index("-n") + 1]) if "-n" in a else 40; k = a[a.index("-k") + 1].split(",") if "-k" in a else None; names = [x for i, x in enumerate(a[1:], 1) if not x.startswith("-") and a[i - 1] not in ("-n", "-k")]
r = json.load(open(a[0])); K = list(next(iter(r["real"].values()))); X = np.array([[e[c] for c in K] for e in r["real"].values()]); m = np.median(X, 0); s = (np.percentile(X, 75, 0) - np.percentile(X, 25, 0)) / 1.349 + 1e-9
D = {v: (np.median([[e[c] for c in K] for e in r[v].values()], 0) - m) / s for v in names}; o = np.argsort(-np.abs(D[names[0]])); o = [i for i in o if not k or any(K[i].startswith(p) for p in k)]
print(" " * 16 + f"{'real':>9s}" + "".join(f"{v:>8s}" for v in names))
for i in o[:n]: print(f"{K[i]:16s}{m[i]:9.3f}" + "".join(f"{D[v][i]:+8.1f}" for v in names))
print(f"{'rms':25s}" + "".join(f"{np.sqrt(np.mean(np.clip(D[v], -6, 6) ** 2)):8.2f}" for v in names))
