"""The judge of round 3's third stage, pictures: eyes 6001 to 6004 through the fixed renderer of this round
(octa/round3/render_v1, unchanged; noise seed 1), devices triton_3mm and plex_3mm, forms "all" and "loss":
  before   the delivered refined combined prototype (octa/round3/combined/networks)
  now      the same prototype with the nerve fibre bed by rule 3.6, built by the judge (judge/nets/nfl)
  probe    a PROBE, no model: the judge's build with no bed of the nerve fibre layer at all (judge/nets/probe_no_bed0)
Superficial and deep slab as 8-bit PNG. One scene at a time, resumable; a network that is not there is passed over.

    python jrender_queue.py [SEED ...]
"""
import json
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
OCTA = HERE.parents[3]
sys.path.insert(0, str(OCTA / "round3" / "render_v1"))
import octa_render as R  # noqa: E402

OUT = HERE / "renders"
OUT.mkdir(exist_ok=True)
PREFIX = {
    "before": lambda s: OCTA / "round3" / "combined" / "networks" / f"eye{s}_3mm_fovea",
    "now": lambda s: HERE.parent / "nets" / "nfl" / f"{s}_fovea3",
    "probe": lambda s: HERE.parent / "nets" / "probe_no_bed0" / f"{s}_fovea3",
}
seeds = [int(s) for s in sys.argv[1:]] or [6001, 6002, 6003, 6004]
for seed in seeds:
    for design, where in PREFIX.items():
        prefix = where(seed)
        if not Path(f"{prefix}_segments.parquet").exists():
            print("not there:", prefix, flush=True)
            continue
        net = None
        for device in ("triton_3mm", "plex_3mm"):
            forms = ("all", "loss") if design != "probe" else ("all",)
            names = {form: f"{design}{'' if form == 'all' else 'loss'}_{seed}__{device}" for form in forms}
            if all((OUT / f"{n}__record.json").exists() for n in names.values()):
                continue
            start = time.time()
            if net is None:
                net = R.load_network(str(prefix))
            scene = R.build_scene(net, device)
            shots = {form: R.render(scene, seed=1, form=form) for form in forms}
            same = bool(np.array_equal(shots["all"].images["superficial"], shots["loss"].images["superficial"])) if "loss" in shots else None
            for form, name in names.items():
                for slab in ("superficial", "deep"):
                    Image.fromarray(shots[form].images[slab]).save(OUT / f"{name}__{slab}.png")
                (OUT / f"{name}__record.json").write_text(json.dumps({"design": f"{design}{'' if form == 'all' else 'loss'}", "seed": seed, "device": device, "form": form, "noise_seed": 1,
                                                                    "prefix": str(prefix), "loss_picture_equals_all_picture": same, "seconds": round(time.time() - start, 1)}) + "\n")
            print(time.strftime("%H:%M:%S", time.gmtime()), design, seed, device, f"{time.time() - start:.0f} s", "loss = all" if same else "", flush=True)
            del scene, shots
print("render queue done", seeds, flush=True)
