"""Both pictures of eyes as the package made them before side trees and lines (grown beds, preset plex_3mm), as printed: python before.py EYE,EYE OUT_FOLDER"""
import pickle
from whole_camera import *
from PIL import Image
import check14
from vivarium_eye_vessels.retina import capillaries
from numbers14 import as_print
if __name__ == "__main__":
    out = Path(sys.argv[2]); out.mkdir(exist_ok=True); cam = presets.preset("plex_3mm")
    for e in sys.argv[1].split(","):
        state, nodes = check14.any_eye(e); net = capillaries.network(state, nodes, (0.0, 0.0), 3.0, {"side_trees": 0}); of = pictures(net, cam, 7000 + int(e))
        for slab, pic in of.items():
            Image.fromarray(as_print(pic)).save(out / f"before_{e}_{slab}.png")
        print(e, flush=True)
