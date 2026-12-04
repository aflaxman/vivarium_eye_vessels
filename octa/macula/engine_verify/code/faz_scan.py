"""The planned avascular zone of twenty seeds (7001 to 7020), by the engine's own anatomy():
which has the smallest and which the largest. Nothing is grown."""
import json, sys
import numpy as np
from vivarium_eye_vessels.retina import plexus
print(plexus.__file__)
p = plexus.parameters()
rows = []
for seed in range(7001, 7021):
    anat = plexus.anatomy(np.random.default_rng(seed), p)
    eye = anat["eye"]
    rows.append((seed, eye["faz_radius"], eye["faz_oval"], eye["h_macula"], eye["caliber"]))
rows.sort(key=lambda r: r[1])
for r in rows:
    print("seed %d faz_radius %.4f mm oval %.3f h_macula %.4f caliber %.3f" % r)
json.dump({"seeds": [r[0] for r in rows], "faz_radius": [r[1] for r in rows]}, open(sys.argv[1], "w"))
