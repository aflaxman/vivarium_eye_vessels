"""Judge B, pictures: every delivered 3 mm network of the combined prototype and of the three round 2 designs
through the fixed renderer of this round (octa/round3/render_v1, unchanged), devices triton_3mm and plex_3mm,
form "all", noise seed 1; the superficial and the deep slab are kept as 8-bit PNG. One process, one scene at a
time, eye by eye (all four designs of an eye before the next eye), resumable.

    python render_queue.py [first_seed last_seed]
"""
import json
import sys
import time
from pathlib import Path

from PIL import Image

OCTA = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(OCTA / "round3" / "render_v1"))
import octa_render as R  # noqa: E402

OUT = Path(__file__).resolve().parent / "renders"
PREFIX = {
    "combined": lambda s: OCTA / "round3" / "combined" / "networks" / f"eye{s}_3mm_fovea",
    "sprouts": lambda s: OCTA / "round2" / "sprouts" / "networks" / f"eye{s}_3mm_fovea",
    "lobules": lambda s: OCTA / "round2" / "lobules" / "networks" / f"{s}_fovea3mm",
    "fitted": lambda s: OCTA / "round2" / "fitted" / "networks" / f"{s}_fovea3mm",
}
first, last = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (6001, 6008)
for seed in range(first, last + 1):
    for design, where in PREFIX.items():
        net = None
        for device in ("triton_3mm", "plex_3mm"):
            name = f"{design}_{seed}__{device}"
            record = OUT / f"{name}__record.json"
            if record.exists():
                continue
            start = time.time()
            if net is None:
                net = R.load_network(str(where(seed)))
            scene = R.build_scene(net, device)
            shot = R.render(scene, seed=1, form="all")
            for slab in ("superficial", "deep"):
                Image.fromarray(shot.images[slab]).save(OUT / f"{name}__{slab}.png")
            record.write_text(json.dumps({"design": design, "seed": seed, "device": device, "form": "all", "noise_seed": 1, "prefix": str(where(seed)), "seconds": round(time.time() - start, 1)}) + "\n")
            print(time.strftime("%H:%M:%S", time.gmtime()), name, f"{time.time() - start:.0f} s", flush=True)
            del scene, shot
print("render queue done", first, last, flush=True)
