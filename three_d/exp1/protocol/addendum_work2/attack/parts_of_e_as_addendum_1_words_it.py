"""The second part of the rate e as addendum 1 words it (voxels with neither tail label nor
class voxel), counted again on the held scan 0 of simulated eye 6006 as the maker makes it
with addendum 1 (``harness/cache_few``), beside the numbers of the draft of addendum 2
(6.3), which were counted on version 2's forms. Truth and tail label only.

    parts_of_e_as_addendum_1_words_it.py OUT_JSON
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

import counts_on_truth as counts


def main(out: str) -> None:
    truth = counts.truth_of(6006)
    _, tail, physics = counts.scan_of("held", 6006, 0)
    klass, under = truth["klass"], truth["under"].astype(bool)
    is_class = klass > 0
    beside = ndimage.maximum_filter(is_class.astype(np.uint8), size=3, mode="constant") > 0
    neither = ~tail & ~is_class
    with_tail = tail & ~is_class
    inside = neither & under
    found = {
        "eye": 6006,
        "q": 0,
        "family": "held",
        "instrument_seed": physics["instrument_seed"],
        "maker_sha256": physics["maker_sha256"],
        "neither_tail_nor_class_voxel": int(neither.sum()),
        "of_them_beside_a_class_voxel": round(float(beside[neither].mean()), 4),
        "of_them_with_any_lumen": round(float((truth["lumen"][neither] > 0).mean()), 4),
        "tail_and_no_class_voxel": int(with_tail.sum()),
        "of_them_beside_a_class_voxel_": round(float(beside[with_tail].mean()), 4),
        "neither_inside_the_mask": int(inside.sum()),
        "of_them_beside_a_class_voxel__": round(float(beside[inside].mean()), 4),
        "of_them_with_any_lumen_": round(float((truth["lumen"][inside] > 0).mean()), 4),
        "the_draft_prints": "421,387 (52 %, 16 %); 945,368 (40 %); 4,463 (100 %, 95 %)",
        "half_to_the_power_1.328": round(0.5**1.328, 4),
        "half_to_the_power_1.38": round(0.5**1.38, 4),
    }
    Path(out).write_text(json.dumps(found, indent=1) + "\n")
    print(json.dumps(found, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
