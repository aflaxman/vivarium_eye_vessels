import sys, time
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import octa_render as R
HERE = Path(__file__).resolve().parents[1]
net = R.load_network(HERE / "units_ref/networks/9001_fovea3mm")
tiles = []
for name in ("angiovue_3mm", "triton_3mm", "plex_3mm"):
    t = time.time()
    scene = R.build_scene(net, name, loss_number=0.3)
    print(name, "scene", round(time.time() - t, 1), scene.seconds, scene.counts["capillary_pieces_lost"], scene.counts["noise_thickness_from"], "thickness inner min/median/max", [round(float(v), 1) for v in np.percentile(scene.thickness["inner"], [0, 50, 100])], "outer", [round(float(v), 1) for v in np.percentile(scene.thickness["outer"], [0, 50, 100])])
    row = []
    for form in ("all", "loss"):
        shot = R.render(scene, 1, form)
        print("  ", form, shot.record)
        for slab in ("superficial", "deep"):
            img = shot.images[slab]
            print("     ", slab, "p50", np.percentile(img, 50), "p99", np.percentile(img, 99), "black", round(float((img == 0).mean()), 4), "sat", round(float((img == 255).mean()), 4))
            row.append(np.asarray(Image.fromarray(img).resize((320, 320), Image.BICUBIC)))
    t = time.time(); lab = R.labels(scene, shot); print("  labels", round(time.time() - t, 2), "s", len(lab), "arrays")
    tiles.append(np.concatenate(row, axis=1))
Image.fromarray(np.concatenate(tiles, axis=0)).save(HERE / "work/first_look.png")
