import sys, time, resource
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import octa_render as R
OCTA = Path(__file__).resolve().parents[4]
NETS = OCTA / "design/judging_instrument/work/nets"
E6 = OCTA / "design/judging_instrument/spec_work/e6"
TAG = {"triton_3mm": "triton_3mm_2beds_B0.32_ceil96_gain1.25_localnone_black0", "plex_3mm": "plex_3mm_B0.32_ceil0_gain1_local0.35-6_black0"}
net = R.load_network(NETS / "units_2001_3")
for dev in ("triton_3mm", "plex_3mm"):
    t = time.time()
    scene = R.build_scene(net, dev, flow=True, label_layers=False, mode="experiment")
    print(dev, "scene", round(time.time() - t, 1), "s", scene.seconds)
    for seed in (1, 2):
        shot = R.render(scene, seed, "flow")
        for slab in R.SLABS:
            ref = np.asarray(Image.open(E6 / f"{TAG[dev]}__units_2001_3__c45_flow__s{seed}__{slab}.png"))
            d = shot.images[slab].astype(int) - ref.astype(int)
            print(dev, seed, slab, "max abs diff", int(np.abs(d).max()), "pixels differing", int((d != 0).sum()), "white", round(shot.record["white_linear"], 5), shot.record["seconds"], "s")
print("peak MB", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024)
