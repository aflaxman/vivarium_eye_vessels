"""final_pair.py OUT EYE[,EYE]: for every eye the field of 3 mm that the package builds (its middle up to 0.3 mm beside the fovea)
and one scan of it as the package draws it for the seed of the eye under plex_3mm_matched, without a blink, a shadow, a defocus
or a tilt: OUT/pk_EYE.png and pk_EYE_deep.png, prints of 300 pixels, .export.png, and the network. PYTHONPATH names the tree.
Nobody looks at these pictures before the readers do."""
import os
import pickle
import sys
import time
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from print3 import as_print3

from vivarium_eye_vessels.octa import acquire, presets, randomise, scene, surfaces
from vivarium_eye_vessels.retina import capillaries, network, plexus

ONLY = ("signal", "display_gain", "black_shift", "speckle", "background", "motion")
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
for e in (int(v) for v in sys.argv[2].split(",")):
    t = time.time()
    if (out / f"pk_{e}_deep.png").exists():
        continue
    state = plexus.run(e)
    nodes = network.vessel_network(state, e)
    fx, fy = np.clip(0.12 * np.random.default_rng([13, e]).normal(size=2), -0.3, 0.3)
    net = capillaries.network(state, nodes, (float(fx), float(fy)), 3.0, {"side_trees": 1})
    (out / f"pk_{e}.pkl").write_bytes(pickle.dumps(net))
    preset = presets.PRESETS["plex_3mm_matched"]
    nd, sg, meta, grid = net
    s = scene.build_scene(nd, sg, meta, surfaces.from_layer_grid(grid), preset, tuple(float(v) for v in meta["field"]["centre"]))
    settings = randomise.draw(preset, e, only=ONLY)
    shot = acquire.acquire(s, e, settings, slabs=("superficial", "deep"))
    for slab, tail in (("superficial", ""), ("deep", "_deep")):
        Image.fromarray(shot.images[slab]).save(out / f"pk_{e}{tail}.export.png")
        Image.fromarray(as_print3(shot.images[slab], e * 2)).save(out / f"tmp_{e}{tail}.png")
        os.replace(out / f"tmp_{e}{tail}.png", out / f"pk_{e}{tail}.png")
    print(e, len(sg), "pieces", settings, round(time.time() - t), "s", flush=True)
