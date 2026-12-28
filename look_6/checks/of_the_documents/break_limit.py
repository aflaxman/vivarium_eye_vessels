"""break_limit.py IN EYES: from which fall of the correlation of two neighbouring rows a break counts, six robust standard
deviations of the falls over a superficial picture, under plex_3mm_matched with and without its drift: medians of four nominal scans."""
import dataclasses, pickle, sys, warnings
from pathlib import Path
import numpy as np
from scipy import ndimage
warnings.filterwarnings("ignore")
from vivarium_eye_vessels.octa import acquire, presets, randomise, scene, surfaces
from vivarium_eye_vessels.vnv import octa_measures as om
folder, eyes = Path(sys.argv[1]), [int(e) for e in sys.argv[2].split(",")]
M = presets.PRESETS["plex_3mm_matched"]; still = dataclasses.replace(M, motion=dataclasses.replace(M.motion, drift_um=0.0))
def limit(img):
    corr = np.array([np.corrcoef(img[i], img[i + 1])[0, 1] for i in range(len(img) - 1)])
    return 6.0 * om.robust_sd(ndimage.median_filter(corr, size=13, mode="nearest") - corr)
for eye in eyes:
    nd, sg, meta, grid = pickle.loads((folder / f"net_{eye}.pkl").read_bytes())
    centre = tuple(float(v) for v in meta["field"]["centre"]); layers = surfaces.from_layer_grid(grid); said = []
    for p in (M, still):
        s = scene.build_scene(nd, sg, meta, layers, p, centre)
        said.append(float(np.median([limit(np.asarray(acquire.acquire(s, seed, randomise.Acquisition(), slabs=("superficial",)).images["superficial"], dtype=float)) for seed in (1, 2, 3, 4)])))
    print(eye, "with the drift %.3f, without it %.3f" % tuple(said), flush=True)
