"""map_before.py: where the code without eddies brings places of the young eye of the tests: on the tree of before (run.sh before)."""
import numpy as np

import vivarium_eye_vessels.retina.wiring as wiring
from vivarium_eye_vessels.retina import geometry, plexus, tissue
from vivarium_eye_vessels.retina.layers import Layers

state = plexus.init_state(11, {"h": 0.4, "h_macula": 0.3, "h_coarse": 1.0})
for _ in range(40):
    plexus.step(state)
nodes = geometry.vessel_nodes(state)
of_eye, anat = Layers.of_state(state), nodes.attrs["anat"]
places = np.array([(0.5, 0.25), (-0.4, 0.1), (1.1, -0.9), (-1.7, 1.3), (2.9, 0.6), (3.3, -0.2), (-6.0, -4.5), (0.05, 0.02)])
meander = wiring.Meander(tissue.seed_key(11), 12.0, (0.28, 0.7), 0.3, of_eye, anat["disc"], anat["disc_radius"], 0.12, (2.0, 3.6))
print(wiring.__file__, "eddies" in vars(meander), anat["disc"], anat["disc_radius"])
moved, change = np.column_stack(meander.moved(*places.T)), meander.change(*places.T)
for at, to, by in zip(places.tolist(), moved.tolist(), change.tolist()):
    print(f"    ({at[0]!r}, {at[1]!r}): ({to[0]!r}, {to[1]!r}, {by!r}),")
