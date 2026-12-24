import numpy as np
import test_retina_drawn_table as T
from common import eye

from vivarium_eye_vessels.retina import wiring
from vivarium_eye_vessels.retina.layers import Layers

others = {name: T.RULES[name] for name in T.OF_THE_STEMS}
for seed in (12, 11):
    state, nodes = eye(seed)
    of_eye = Layers.of_state(state)
    drawn = wiring.drawn_with_side_trees(nodes, of_eye, {})
    p = {**T.UNDER_SIDE_TREES, **others}
    stated = T.under_side_trees_by_the_text(nodes, of_eye, p)
    off = np.flatnonzero(np.abs(drawn["radius"].to_numpy() - stated["radius"]) > 1e-12 * stated["radius"])
    print(seed, len(off), off[:12])
    before = wiring.drawn_with_side_trees(nodes, of_eye, {"side_tree_stem_taper_um": 1e6})
    for row in off[:6]:
        up = drawn["parent"].to_numpy()[row]
        hang = np.flatnonzero(drawn["parent"].to_numpy() == up)
        print(row, "hangs on", up, [(int(k), repr(float(before["radius"][k])), repr(float(drawn["x"][k])), repr(float(stated["x"][k])), int(drawn["segment"][k])) for k in hang])
