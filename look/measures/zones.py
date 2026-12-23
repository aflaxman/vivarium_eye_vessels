"""The declared avascular zone of eyes against the line from tip to tip of the trial."""
import json, sys
sys.path.insert(0, ".")
import numpy as np
import chain
from vivarium_eye_vessels.retina import capillaries, plexus, layers
def area(p):
    x, y = np.asarray(p).T; return 0.5 * abs(np.dot(x, np.roll(y, 1)) - np.dot(y, np.roll(x, 1)))
s = json.load(open(sys.argv[1]))
lay = {k[6:]: v for k, v in s.items() if k.startswith("layer.")}; print(lay)
d = []
for seed in list(range(2001, 2041)):
    m = layers.Layers.of_seed(seed, None, lay or None)
    o = m.zone_outline(); o = o if isinstance(o, np.ndarray) else np.asarray(o)
    d.append(area(o))
d = np.array(d); print("declared, 40 eyes: area mean", d.mean().round(3), "sd", d.std().round(3), "diameter", (2 * np.sqrt(d / np.pi)).mean().round(3))
for e in (6001, 2003, 2004, 2005, 2006, 2007, 2008, 11, 12):
    m = layers.Layers.of_seed(e, None, lay or None); print(e, "declared across", round(2000 * np.sqrt(area(m.zone_outline()) / np.pi)))
m0 = [area(layers.Layers.of_seed(e, None, None).zone_outline()) for e in range(2001, 2041)]
print("package defaults: area mean", np.mean(m0).round(3), "sd", np.std(m0).round(3))
