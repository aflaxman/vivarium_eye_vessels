"""A network of the trial as the files of the exchange format.
   python ref_net.py SETTINGS.json OUT_PREFIX EYE X Y SIDE [halo=H]"""
import json, sys, time
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import chain
from vivarium_eye_vessels.retina import interchange
s = json.load(open(sys.argv[1]))
s.pop("halo", None); s.pop("margin", None)
for g in sys.argv[7:]:
    k, v = g.split("="); s[k] = float(v)
chain.capillaries._grown_fine_trees = chain.GROWN_TREES
t = time.time()
made = chain.built(sys.argv[3], s, side=float(sys.argv[6]), whole=True, centre=(float(sys.argv[4]), float(sys.argv[5])))
interchange.save(sys.argv[2], *made)
print(sys.argv[3:], len(made[0]), "nodes", len(made[1]), "pieces", f"{time.time() - t:.0f} s")
