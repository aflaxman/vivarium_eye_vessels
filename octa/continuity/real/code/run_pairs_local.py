"""Whole stretches missing in the other acquisition, with the error of registration taken out
(pairs_local.py), set by set.

    python run_pairs_local.py octagon | cardiff | aroma | rendered DEVICE   -> out/pairs_local__<set>.jsonl

octagon   the first 18 eyes, 3 mm against 6 mm, superficial and deep; beside it, for the superficial slab,
          A against A sampled as B is
cardiff   the first two sessions of every eye
aroma     the first 25 pairs graded Good
rendered  seeds 1 and 2 of every network (no registration needed)
Finished pairs are skipped.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pairs
import pairs_local as pl
import pictures as pc
import run_pairs as rp

rd = pc.rd


def run(name: str, items: list[dict], twin_factor: float | None, registered: bool) -> None:
    path = rp.OUT / f"pairs_local__{name}.jsonl"
    done = rp.done_keys(path)
    start = time.time()
    with path.open("a") as handle:
        for n, item in enumerate(items):
            if (item["key"], "superficial") in done:
                continue
            a = {slab: rd.read_grey(p).astype(float) for slab, p in item["a"].items()}
            b = {slab: rd.read_grey(p).astype(float) for slab, p in item["b"].items()}
            reg = pc.regions(a["superficial"], item["um_a"], item["device"])
            info: dict = {}
            if registered:
                try:
                    m, info = pairs.register(a["superficial"], b["superficial"], item["um_a"], item["um_b"])
                except Exception as error:
                    handle.write(json.dumps({"key": item["key"], "slab": "superficial", "failed": repr(error)}) + "\n")
                    continue
            for slab in a:
                if slab not in b:
                    continue
                if registered:
                    b2, inside = pairs.bring(b[slab], m, a[slab].shape)
                    ring = reg["ring"] & ndi.binary_erosion(inside, iterations=3)
                else:
                    b2, ring = b[slab], reg["ring"]
                entry = {"key": item["key"], "slab": slab, "eye": item.get("eye"), "design": item.get("design"), "ncc_final": info.get("ncc_final"), "ring_mm2": float(ring.sum() * item["um_a"] ** 2 * 1e-6), "local": pl.local(a[slab], b2, item["um_a"], ring)}
                if twin_factor is not None and slab == "superficial":
                    entry["local_twin"] = pl.local(a[slab], pairs.twin(a[slab], twin_factor, "point"), item["um_a"], ring)
                handle.write(json.dumps(entry, default=float) + "\n")
            handle.flush()
            if n % 5 == 0:
                print(f"local {name}: {n + 1} of {len(items)}, {time.time() - start:.0f} s", flush=True)
    print(f"local {name}: done, {time.time() - start:.0f} s")


if __name__ == "__main__":
    which = sys.argv[1]
    if (rp.HERE / "work" / f"SKIP_local_{'_'.join(sys.argv[1:])}").exists():  # a way to leave a queued run out
        raise SystemExit(0)
    if which == "octagon":
        run("octagon", rp.octagon_items()[:18], 2.0, True)
    elif which == "cardiff":
        seen, items = set(), []
        for item in rp.cardiff_items():
            if item["eye"] not in seen:
                seen.add(item["eye"])
                items.append(item)
        run("cardiff", items, None, True)
    elif which == "aroma":
        run("aroma", rp.aroma_items()[:25], 1.2, True)
    elif which == "rendered":
        run(f"rendered_{sys.argv[2]}", rp.rendered_items(sys.argv[2]), None, False)
    else:
        raise SystemExit(__doc__)
