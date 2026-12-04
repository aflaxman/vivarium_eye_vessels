"""Second judge of the mended bed, pictures: eyes 6001 to 6004 through the fixed renderer of the round (octa/round3/render_v1,
unchanged), devices triton_3mm and plex_3mm, form "all", two acquisitions (noise seeds 1 and 2), the superficial and the deep
slab as 8-bit PNG:
  r1       round 1's bed: the delivered refined prototype (octa/round3/combined/networks)
  first    the first rebuild by rule 3.6 (octa/round3/nfl/build/networks; the first judge built the same bytes)
  mended   the mended bed (octa/round3/nfl2/build/networks; my own builds have the same bytes, work/bytes_vs_delivered.json)
One scene (network, device) at a time, both acquisitions from it; resumable.     python jp_render.py [EYE ...]"""
import json, sys, time
from pathlib import Path
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
OCTA = HERE.parents[3]
sys.path.insert(0, str(OCTA / "round3" / "render_v1"))
import octa_render as R  # noqa: E402

OUT = HERE / "renders"
PREFIX = {
    "r1": lambda s: OCTA / "round3" / "combined" / "networks" / f"eye{s}_3mm_fovea",
    "first": lambda s: OCTA / "round3" / "nfl" / "build" / "networks" / f"eye{s}_3mm_fovea",
    "mended": lambda s: OCTA / "round3" / "nfl2" / "build" / "networks" / f"eye{s}_3mm_fovea",
}
eyes = [int(s) for s in sys.argv[1:]] or [6001, 6002, 6003, 6004]
for eye in eyes:
    for design, where in PREFIX.items():
        prefix = where(eye)
        net = None
        for device in ("triton_3mm", "plex_3mm"):
            names = {1: f"{design}_{eye}__{device}", 2: f"{design}s2_{eye}__{device}"}
            if all((OUT / f"{n}__record.json").exists() for n in names.values()):
                continue
            start = time.time()
            if net is None:
                net = R.load_network(str(prefix))
            scene = R.build_scene(net, device)
            for noise, name in names.items():
                shot = R.render(scene, seed=noise, form="all")
                for slab in ("superficial", "deep"):
                    Image.fromarray(shot.images[slab]).save(OUT / f"{name}__{slab}.png")
                (OUT / f"{name}__record.json").write_text(json.dumps({"design": design if noise == 1 else design + "s2", "seed": eye, "device": device, "form": "all", "noise_seed": noise,
                                                                    "prefix": str(prefix), "seconds_scene_and_renders_so_far": round(time.time() - start, 1)}) + "\n")
            print(time.strftime("%H:%M:%S", time.gmtime()), design, eye, device, f"{time.time() - start:.0f} s", flush=True)
            del scene, shot
print("render queue done", eyes, flush=True)
