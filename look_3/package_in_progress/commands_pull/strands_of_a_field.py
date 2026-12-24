"""strands_of_a_field.py EYE X Y SIDE NAME: the graphs of the three beds in lines of a field at the time when their lumens are drawn, kept in
/dev/shm/pull_g/builds/strands_NAME.pkl: for every bed the _Whole, the held nodes, the key of the bed and what _pieces was given."""
import pickle
import sys

import numpy as np
from build_a_field import made

from vivarium_eye_vessels.retina import lines

kept, plain = [], lines._pieces


def noted(key, whole, walls, lumen, outside, rule):
    """The pieces, and what they are made of written down."""
    found = plain(key, whole, walls, lumen, outside, rule)
    kept.append(dict(key=key, whole=whole, walls=walls, lumen=lumen, rule=rule, pieces=found, links=whole.places.links))
    return found


lines._pieces = noted
seed, (x, y, side), name = int(sys.argv[1]), map(float, sys.argv[2:5]), sys.argv[5]
build = made(seed, x, y, side, side_tree_pull_um=16.0, line_lumen_along=0.15, line_lumen_tie=0.7)
with open(f"/dev/shm/pull_g/builds/strands_{name}.pkl", "wb") as file:
    pickle.dump(dict(beds=kept, saved=build.saved, box=build.box), file, protocol=5)
print(name, [len(one["whole"].a) for one in kept])
