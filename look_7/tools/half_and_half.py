"""half_and_half.py FACTORS.json RUNS SEED OUT.json : a two-level design of RUNS (16, 32, 64) versions for made.py. FACTORS.json = {"base": {"net": .., "ops": {}, "camera": {}}, "factors": {name: {"net": ..} | {"ops": {..}} | {"camera": {..}} ...}}: the change that a factor makes when it is on. Every factor stands in half of the versions, no factor is mixed up with another one, nor (resolution IV, up to RUNS / 2 factors) with a pair of others. -> OUT.json (the versions r01, r02 ..), OUT.design.json (which factor is on where)."""
import itertools, json, sys
import numpy as np
spec, runs, seed, out = json.load(open(sys.argv[1])), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; F = list(spec["factors"]); k = int(np.log2(runs)); assert 2 ** k == runs and len(F) <= runs // 2, (runs, len(F))
base = np.array(list(itertools.product((0, 1), repeat=k)))  # words of odd length alone: no main effect is a pair of others
words = [w for n in (1, 3, 5, 7) for w in itertools.combinations(range(k), n)]; rng = np.random.default_rng(seed); order = rng.permutation(len(F)); D = np.zeros((runs, len(F)), int)
for f, w in zip(order, words): D[:, f] = base[:, list(w)].sum(1) % 2
flip = rng.integers(0, 2, len(F)); D = (D + flip) % 2; D = D[rng.permutation(runs)]
def put(into, change):
    for a, b in change.items():
        if isinstance(b, dict): into.setdefault(a, {}); put(into[a], b)
        else: into[a] = b
V = {}
for i, row in enumerate(D, 1):
    v = json.loads(json.dumps(spec["base"]))
    for f, on in zip(F, row):
        if on: put(v, spec["factors"][f])
    V[f"r{i:02d}"] = v
json.dump(V, open(out, "w"), indent=1); json.dump({"factors": F, "on": {f"r{i:02d}": row.tolist() for i, row in enumerate(D, 1)}}, open(out.replace(".json", ".design.json"), "w"))
c = np.corrcoef(D.T) - np.eye(len(F)); print("versions", len(V), "factors", len(F), "on in", D.sum(0).tolist(), "largest correlation of two", np.abs(c).max().round(3)); pairs = [(a, b, np.corrcoef(D[:, a] ^ D[:, b], D[:, m])[0, 1]) for a, b in itertools.combinations(range(len(F)), 2) for m in range(len(F)) if m not in (a, b)]; print("largest of a pair with a third", max(abs(p[2]) for p in pairs).round(3))
