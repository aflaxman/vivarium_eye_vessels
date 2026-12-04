"""Pictures of this stage: networks of work/nets/<TAG> through the fixed renderer of round 3 (octa/round3/render_v1, unchanged),
devices triton_3mm and plex_3mm, form "all", noise seeds 1 and 2 (two acquisitions), superficial slab (and deep) as 8-bit PNG.
The name of a render is DESIGN_SEED__DEVICE with DESIGN = TAG for noise seed 1 and TAG + "s2" for noise seed 2, as the second
judge named his. One scene at a time, resumable.

    python render_queue.py TAG [SEED ...]        (default eyes 6001 6002 6003 6004)
"""
import json
import sys
import time
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
OCTA = HERE.parents[3]
sys.path.insert(0, str(OCTA / "round3" / "render_v1"))
import octa_render as R  # noqa: E402

OUT = HERE / "renders"
OUT.mkdir(exist_ok=True)
tag = sys.argv[1]
seeds = [int(s) for s in sys.argv[2:]] or [6001, 6002, 6003, 6004]
for seed in seeds:
    prefix = HERE.parent / "work" / "nets" / tag / f"eye{seed}_3mm_fovea"
    if not Path(f"{prefix}_segments.parquet").exists():
        print("not there:", prefix, flush=True)
        continue
    net = None
    for device in ("triton_3mm", "plex_3mm"):
        names = {1: f"{tag}_{seed}__{device}", 2: f"{tag}s2_{seed}__{device}"}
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
            (OUT / f"{name}__record.json").write_text(json.dumps({"design": tag if noise == 1 else tag + "s2", "seed": seed, "device": device, "form": "all", "noise_seed": noise,
                                                                "prefix": str(prefix), "seconds": round(time.time() - start, 1)}) + "\n")
        print(time.strftime("%H:%M:%S", time.gmtime()), tag, seed, device, f"{time.time() - start:.0f} s", flush=True)
        del scene
print("render queue done", tag, seeds, flush=True)
