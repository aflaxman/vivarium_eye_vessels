import sys, time, resource
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import octa_render as R
OCTA = Path(__file__).resolve().parents[4]
NETS = OCTA / "design/judging_instrument/work/nets"
E3 = OCTA / "design/judging_instrument/spec_work/e3"
net = R.load_network(NETS / "units_2001_3")
t = time.time()
scene = R.build_scene(net, "angiovue_3mm", flow=True, label_layers=False, mode="experiment")
print("scene", round(time.time() - t, 1), "s", scene.seconds, {k: v for k, v in scene.counts.items() if k not in ("bed_coding",)})
for label, form in (("c45_ind", "all"), ("c45_ind_flow", "flow")):
    for seed in (1, 2):
        shot = R.render(scene, seed, form)
        for slab in R.SLABS:
            ref = np.asarray(Image.open(E3 / f"units_2001_3__{label}__s{seed}__{slab}.png"))
            d = shot.images[slab].astype(int) - ref.astype(int)
            print(label, seed, slab, "max abs diff", int(np.abs(d).max()), "pixels differing", int((d != 0).sum()), "white", round(shot.record["white_linear"], 5), shot.record["seconds"], "s")
print("peak MB", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024)
