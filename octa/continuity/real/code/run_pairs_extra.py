"""The chain's counterparts of the real pairs, and what a registration error does.

    python run_pairs_extra.py DEVICE      -> out/pairs_extra__DEVICE.jsonl   (DEVICE: triton_3mm, plex_3mm)

Seeds 1 and 2 of one network are two acquisitions of the same simulated tissue on the same grid
(nothing but the speckle and the noise differ, and there is no registration to do). Per network and
slab:
  both_coarse      seed 1 and seed 2 both sampled as the device's 6 mm scan is (every second pixel on
                   the Triton, a pitch 1.2 times larger on the PLEX Elite): the chain's counterpart of
                   "A sampled as B is, against B" of the real 3 mm and 6 mm scans;
  fine_in_coarse   seed 1 as it is against seed 2 sampled coarsely: the counterpart of "A against B";
  shifted_1px, shifted_2px
                   seed 1 against seed 2 moved by one and by two pixels along the rows: what an error
                   of registration of that size adds to the unmatched share.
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
import pictures as pc
import run_pairs as rp

FACTOR = {"triton_3mm": 2.0, "plex_3mm": 1.2}
rd = pc.rd


def run(device: str) -> None:
    path = rp.OUT / f"pairs_extra__{device}.jsonl"
    done = rp.done_keys(path)
    um = rd.UM[device]
    start = time.time()
    with path.open("a") as handle:
        for n, item in enumerate(rp.rendered_items(device)):
            if (item["key"], "superficial") in done:
                continue
            a_slabs = {slab: rd.read_grey(p).astype(float) for slab, p in item["a"].items()}
            b_slabs = {slab: rd.read_grey(p).astype(float) for slab, p in item["b"].items()}
            reg = pc.regions(a_slabs["superficial"], um, device)
            ring = reg["ring"]
            for slab in a_slabs:
                a, b = a_slabs[slab], b_slabs[slab]
                ta, tb = pairs.twin(a, FACTOR[device], "point"), pairs.twin(b, FACTOR[device], "point")
                entry = {
                    "key": item["key"], "slab": slab, "design": item["design"], "device": device,
                    "both_coarse": pairs.compare(ta, tb, um, ring, reg),
                    "fine_in_coarse": pairs.compare(a, tb, um, ring, reg),
                    "shifted_1px": pairs.compare(a, np.roll(b, 1, axis=0), um, ring & ndi.binary_erosion(np.ones(a.shape, dtype=bool), iterations=3, border_value=0), None, full=False),
                    "shifted_2px": pairs.compare(a, np.roll(b, 2, axis=0), um, ring & ndi.binary_erosion(np.ones(a.shape, dtype=bool), iterations=3, border_value=0), None, full=False),
                }  # fmt: skip
                handle.write(json.dumps(entry, default=float) + "\n")
            handle.flush()
            if n % 4 == 0:
                print(f"extra {device}: {n + 1}, {time.time() - start:.0f} s", flush=True)
    print(f"extra {device}: done, {time.time() - start:.0f} s")


if __name__ == "__main__":
    if (rp.HERE / "work" / f"SKIP_extra_{sys.argv[1]}").exists():  # a way to leave a queued run out
        raise SystemExit(0)
    run(sys.argv[1])
