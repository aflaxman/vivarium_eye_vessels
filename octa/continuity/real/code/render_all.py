"""Render the networks through the core chain, every capillary, for the three devices.

    python render_all.py [NET ...]

Writes work/renders/<device>/<net>__s<seed>__<slab>.png (seeds 1 and 2: two acquisitions of the same
simulated tissue) and, for seed 1, the slabs before the display as work/renders/<device>/<net>__s1__linear.npz.
A network and device whose pictures exist are skipped.
"""
from __future__ import annotations

import json
import resource
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chain

HERE = Path(__file__).resolve().parent.parent
RENDERS = HERE / "work" / "renders"
NETS = HERE / "work" / "nets"
ALL = [f"lobules_{s}_3" for s in range(6001, 6009)] + [f"sprouts_{s}_3" for s in range(6001, 6009)] + ["units_2001_3", "units_57_3"]
DEVICES = ("triton_3mm", "plex_3mm", "angiovue_3mm")
SEEDS = (1, 2)


def main() -> None:
    nets = sys.argv[1:] or ALL
    log = RENDERS / "render_log.jsonl"
    RENDERS.mkdir(parents=True, exist_ok=True)
    for net in nets:
        tables = None
        for device in DEVICES:
            folder = RENDERS / device
            folder.mkdir(parents=True, exist_ok=True)
            slabs = list(chain.PRESETS[device]["slabs"])
            if all((folder / f"{net}__s{seed}__{slab}.png").exists() for seed in SEEDS for slab in slabs) and (folder / f"{net}__s1__linear.npz").exists():
                continue
            start = time.time()
            if tables is None:
                tables = chain.network(net, NETS)
            sig = chain.build(tables[0], tables[1], device, flow=False)
            for seed in SEEDS:
                pictures, linear, white = chain.render(sig, device, seed)
                for slab, img in pictures.items():
                    Image.fromarray(img).save(folder / f"{net}__s{seed}__{slab}.png")
                if seed == 1:
                    np.savez_compressed(folder / f"{net}__s1__linear.npz", white=white, **{k: v.astype(np.float32) for k, v in linear.items()})
            entry = {"net": net, "device": device, "segments": int(len(tables[1])), "seconds": round(time.time() - start, 1), "peak_rss_mb": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1)}
            with log.open("a") as handle:
                handle.write(json.dumps(entry) + "\n")
            print(entry, flush=True)


if __name__ == "__main__":
    main()
