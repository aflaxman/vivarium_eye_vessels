"""debug_lines.py: where the pairs of the tree and of the patch differ, and why."""
import importlib.util
import pickle
import sys

import numpy as np

from vivarium_eye_vessels.retina import beds, lines

spec = importlib.util.spec_from_file_location("patched_lines", "/dev/shm/pull_g/patched/src/vivarium_eye_vessels/retina/lines.py")
old = importlib.util.module_from_spec(spec)
sys.modules["patched_lines"] = old
spec.loader.exec_module(old)
with open("/dev/shm/pull_g/builds/strands_small.pkl", "rb") as file:
    kept = pickle.load(file)
one = kept["beds"][0]
whole = one["whole"]
held = np.zeros(len(whole.x), bool)
held[: len(whole.places.xy)] = True
strand, strands = beds.chains(len(whole.x), whole.a, whole.b, held)[:2]
seen = {}
for title, module in (("new", lines), ("old", old)):
    plain = module._straight_on

    def noted(node, of, way, may, title=title, plain=plain):
        found = plain(node, of, way, may)
        seen[title] = (node.copy(), of.copy(), way.copy(), may.copy(), found.copy())
        return found

    module._straight_on = noted
new = lines._Strands.of(whole, held, strand, strands)
was = old._GoingOn.of(whole, held, strand, strands)
(n1, s1, w1, m1, f1), (n2, s2, w2, m2, f2) = seen["new"], seen["old"]
print("the same nodes", np.array_equal(n1, n2), "strands", np.array_equal(s1, s2), "ways", np.array_equal(w1, w2), "may", np.array_equal(m1, m2))
off = np.flatnonzero(w1 != w2)
print(len(off), "ways differ", [(float(np.degrees(w1[k])), float(np.degrees(w2[k]))) for k in off[:5]])
off = np.flatnonzero(f1 != f2)
for k in off[:4]:
    at = np.flatnonzero(n1 == n1[k])
    print("node", n1[k], "strands", s1[at].tolist(), "ways", np.round(np.degrees(w1[at]), 6).tolist(), "new", [int(np.flatnonzero(at == f)[0]) if f >= 0 else -1 for f in f1[at]], "old", [int(np.flatnonzero(at == f)[0]) if f >= 0 else -1 for f in f2[at]], "long", np.round(new.long[s1[at]], 5).tolist())
