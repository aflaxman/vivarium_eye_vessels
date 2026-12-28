"""A field with other halos than 1.5 and 2.0 mm, held against the one with 2.0 mm: is that of 2.0
mm the end of it, and which halo would have been enough?

other_halos.py SEED X Y SIDE HALO ..."""
import os
import pickle
import sys
import traceback

import fields_of as f
from compare import compare, pieces, told

seed, x, y, side = int(sys.argv[1]), *map(float, sys.argv[2:5])
wide = pickle.load(open(f"{f.OUT}/{f.name_of(seed, (x, y), side, 2.0)}.pkl", "rb"))
for halo in map(float, sys.argv[5:]):
    f.PARAMS[halo] = {"side_trees": 1, "halo": halo}
    path = f"{f.OUT}/{f.name_of(seed, (x, y), side, halo)}.pkl"
    if not os.path.exists(path):
        child = os.fork()
        if child == 0:
            try:
                f.build(seed, (x, y), side, halo, f.eye(seed), f.plan(seed, halo))
            except BaseException:
                print("FAILED", traceback.format_exc(), flush=True)
            os._exit(0)
        os.waitpid(child, 0)
    one = pickle.load(open(path, "rb"))
    p, q = (pieces(d["net"], wide["saved"], edge=-1.0) for d in (one, wide))
    print(f"eye {seed} ({x:g}, {y:g}) {side:g} mm, halo {halo:g} against 2.0 ({one['seconds']:.0f} s): {told(p, q, compare(p, q))}", flush=True)
