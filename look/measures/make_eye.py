"""One eye with the settings of a file, built as the package builds it: trees over the whole fine
mesh, the halo and the margin of the package; the picture as exported and the way of a print.

    python make_eye.py EYE SETTINGS.json OUT_PREFIX SEED [net]
"""
import json, sys, time
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import chain
from PIL import Image
eye, s, out, seed = sys.argv[1], json.load(open(sys.argv[2])), sys.argv[3], int(sys.argv[4])
s.pop("halo", None); s.pop("margin", None)
t = time.time()
chain.capillaries._grown_fine_trees = chain.GROWN_TREES
made = chain.built(eye, s, whole=True)
raw = chain.scanned(made, s, seed)
Image.fromarray(raw).save(out + "_device.png")
Image.fromarray(chain.as_print(raw)).save(out + "_print.png")
if "net" in sys.argv:
    from vivarium_eye_vessels.retina import interchange
    interchange.save(out + "_net", *made)
f = made[2]["fine_trees"]
print(eye, f"{time.time() - t:.0f} s", {k: f["forest"][k] for k in ("trees", "branches", "arrivals", "longest_tree_mm")})
