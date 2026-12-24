"""trunks_as_found.py: of 400 crowns that stand alone, how many ask for a trunk and how many get one, in crowns.py as it was
found; and the same with the free stretch of the other branches given to the trunk."""
import numpy as np

from vivarium_eye_vessels.retina import crowns, tissue

key = tissue.seed_key(3)
names = tissue.hash_u64(key, tissue.STREAMS["crown"], np.arange(400))
rule = crowns.Rule()
none = np.zeros((0, 2))
far = lambda x, y: np.full(np.shape(x), 9.0)
real = crowns._Crown.branch
for said, branch in (("as found", real), ("with the free stretch", lambda self, name, start, angle, length, free: real(self, name, start, angle, length, free or rule.free))):
    crowns._Crown.branch = branch
    asks = gets = 0
    long = []
    for name in names:
        c = crowns._Crown(name, np.zeros(2), none, far, rule)
        asks += c.number(5) < rule.trunks
        _, trunk = c.plan(1.0, 1.0)
        gets += len(trunk) > 0
        long.append(len(trunk))
    print(said, ": ask", asks, "get", gets, "longest", max(long), "nodes")
crowns._Crown.branch = real
