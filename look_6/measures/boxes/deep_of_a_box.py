"""The deep bed of a large box, for part 3: a field is built up to its deep bed and no further,
and what capillaries.py hands to the drains module is written.

deep_of_a_box.py SEED X Y SIDE HALO"""
import os
import pickle
import sys
import time

import fields_of as f

c = f.capillaries
seed, x, y, side, halo = int(sys.argv[1]), *map(float, sys.argv[2:6])
start = time.time()
state, table = f.eye(seed)
with f.np.errstate(all="ignore"), f.Caught() as caught:
    b = c._begin(state, table, (x, y), side, None, None, f.plan(seed, halo), False, None)
    for step in c._STEPS:
        b = step(b)
        if step is c._deep_bed:
            break
done = {k: caught[k] for k in ("drains", "laid_in", "box", "saved")}
done["given"] = (seed, (x, y), side, halo)
done["raw"] = {3: caught["raw"][3]}
path = f"{f.OUT}/deep_{f.name_of(seed, (x, y), side, halo)}.pkl"
with open(path + ".part", "wb") as file:
    pickle.dump(done, file, protocol=5)
os.replace(path + ".part", path)
print(path, f"{time.time() - start:.0f} s, {len(done['drains']['a'])} pieces, {len(done['drains']['feet'])} feet", flush=True)
