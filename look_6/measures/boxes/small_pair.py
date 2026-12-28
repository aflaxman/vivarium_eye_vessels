"""Where a small field saves other lumens than the reference: the same field with the default halo
and with one of 2.0 mm, kept as the twelve are (out/), and what drains through the piece that
differs the most in the two builds.

small_pair.py SEED X Y SIDE"""
import os
import pickle
import sys
import traceback

import fields_of as f
from compare import compare, numbers, pieces, told

np = f.np
seed, x, y, side = int(sys.argv[1]), *map(float, sys.argv[2:5])
for halo in (1.5, 2.0):
    path = f"{f.OUT}/{f.name_of(seed, (x, y), side, halo)}.pkl"
    if os.path.exists(path):
        continue
    child = os.fork()
    if child == 0:
        try:
            f.build(seed, (x, y), side, halo, f.eye(seed), f.plan(seed, halo))
        except BaseException:
            print("FAILED", traceback.format_exc(), flush=True)
        os._exit(0)
    os.waitpid(child, 0)
nets = [pickle.load(open(f"{f.OUT}/{f.name_of(seed, (x, y), side, h)}.pkl", "rb")) for h in (1.5, 2.0)]
one, two = (pieces(d["net"], nets[0]["saved"], edge=-1.0) for d in nets)
found = compare(one, two)
print("halo 1.5 against 2.0:", told(one, two, found))
print(numbers(one, two, found))
