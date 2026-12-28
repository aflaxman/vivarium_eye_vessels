"""Fields of 0.2 mm (1.0 mm with their margin) of one eye with the default halo, each held against
a large field of the same eye in which its saved square lies at least 1 mm inside what that saves.

small_fields.py REFERENCE X,Y X,Y ...: the name of the large field in out/, and the centres."""
import json
import os
import pickle
import sys
import time
import traceback

import fields_of as f
from compare import compare, pieces, told

np = f.np


def one(seed, centre, of_eye, of_plan, reference):
    start = time.time()
    side = 0.2
    net = f.capillaries.network(*of_eye, centre, side, plan=of_plan)
    half = side / 2 + 0.4
    square = (centre[0] - half, centre[0] + half, centre[1] - half, centre[1] + half)
    p, q = pieces(net, square), pieces(reference, square)
    found = compare(p, q)
    d = found["differs"]
    alone = found["alone"]
    off = np.r_[p["off"][alone[0]], q["off"][alone[1]], p["off"][found["same"][0][d]]]
    row = dict(
        centre=centre, pieces=found["count"], alone=[len(v) for v in alone], lumens=len(d),
        by=float(found["share"][d].max()) if len(d) else 0.0, deepest=float(off.max()) if len(off) else None,
        text=told(p, q, found), seconds=time.time() - start,
    )
    with open(f"{f.OUT}/small_{seed}_{centre[0]:g}_{centre[1]:g}.json", "w") as file:
        json.dump(row, file)
    print(f"{centre}: {row['text']}  ({row['seconds']:.0f} s)", flush=True)


if __name__ == "__main__":
    done = pickle.load(open(f"{f.OUT}/{sys.argv[1]}.pkl", "rb"))
    reference, (seed, at, side, halo) = done["net"], done["given"]
    del done
    of_eye, of_plan, first = f.eye(seed), f.plan(seed, 1.5), True
    room = side / 2 + 0.4 - 0.5 - float(os.environ.get("INSIDE", 1.0))
    for word in sys.argv[2:]:
        centre = tuple(map(float, word.split(",")))
        if os.path.exists(f"{f.OUT}/small_{seed}_{centre[0]:g}_{centre[1]:g}.json"):
            continue
        if max(abs(centre[0] - at[0]), abs(centre[1] - at[1])) > room + 1e-9:
            print(centre, "lies less than 1 mm inside what the large field saves: passed over")
            continue
        if first:
            with np.errstate(all="ignore"):
                c = f.capillaries
                c._side_trees_of_the_eye(
                    c._plan_of_the_eye(c._begin(*of_eye, centre, 0.2, None, None, of_plan, False, None))
                )
            first = False
        child = os.fork()
        if child == 0:
            try:
                one(seed, centre, of_eye, of_plan, reference)
            except BaseException:
                print(centre, "FAILED", traceback.format_exc(), flush=True)
            os._exit(0)
        os.waitpid(child, 0)
    print("ended", time.strftime("%H:%M:%S"), flush=True)
