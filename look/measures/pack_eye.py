"""An eye as the package stands on the development branch: its own beds and its own preset plex_3mm, nominal scan.
   python pack_eye.py EYE_PICKLE OUT_STEM"""
import pickle, sys, time
sys.path.insert(0, "/home/user/vivarium_eye_vessels/src")
import numpy as np
from PIL import Image
from vivarium_eye_vessels.octa import acquire, presets, randomise, scene, surfaces
from vivarium_eye_vessels.retina import capillaries, network
import vivarium_eye_vessels; assert "/home/user/vivarium_eye_vessels/src" in vivarium_eye_vessels.__file__
t = time.time()
state = pickle.load(open(sys.argv[1], "rb"))
state = state if isinstance(state, dict) and "anat" in state else state["state"]
nodes = network.vessel_network(state, int(state["seed"]))
n, seg, meta, grid = capillaries.network(state, nodes, (0.0, 0.0), 3.0)
p = presets.preset("plex_3mm")
one = scene.build_scene(n, seg, meta, surfaces.from_layer_grid(grid), p, (0.0, 0.0))
shot = acquire.acquire(one, 77, randomise.draw(p, 77, amount=0.0), slabs=["superficial"])
im = np.asarray(shot.images["superficial"]); Image.fromarray(im).save(sys.argv[2] + "_device.png")
big = Image.fromarray(im).resize((1024, 1024), Image.BICUBIC).resize((512, 512), Image.BICUBIC)
big.resize((300, 300), Image.LANCZOS).save(sys.argv[2] + "_print.png"); print(sys.argv[1][-16:], f"{time.time() - t:.0f} s")
