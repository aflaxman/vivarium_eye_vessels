"""Where the largest part of a noise zone lies, and what check C2 (c) reads of it.

By the rule of addendum 1 (B.5) the largest part of a zone over the samples that take part
in it is the zone's value. C2 (c) (B.6) reads the largest noise over the samples whose
centre lies in the zone. The two sets of samples are not the same: the sample at the
border of the two zones takes part in both, and the sample that the lower border of the
outer zone cuts takes part in the outer zone wherever its centre lies. This script counts,
on the noise of the fixed family with r and p set, how often the largest part of a zone
lies in a sample whose centre is outside the zone, and what C2 (c) then reads against the
zone's own value of the same scan. No flow, no tail, no truth; simulated eye, never a test
eye. Nothing is changed by it.

Usage: c2c_which_samples.py OUT_JSON EYE[,EYE...] Q
"""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import trial_eyes  # noqa: E402
import volumes  # noqa: E402


def main(out: str, eyes: list[int], q: int) -> None:
    table = volumes.numbers()
    span_r, span_p = table["draws"]["noise_r"]["range"], table["draws"]["noise_p"]["range"]
    fixed = table["families"]["fixed"]
    pairs = [
        (fixed["noise_r"], fixed["noise_p"]),
        (span_r[1], span_p[0]),
        (span_r[1], span_p[1]),
    ]
    rows = []
    for number in eyes:
        eye = volumes.open_eye(trial_eyes.prefix_of(number))
        for r, p in pairs:
            changed = copy.deepcopy(table)
            changed["families"]["fixed"].update(noise_anew=False, noise_r=r, noise_p=p)
            found = volumes.scan_numbers(eye.field, q, "fixed", changed)
            by_zone = volumes.noise_by_zone(eye, found)
            code = volumes.zones(eye)["code"]
            noise = np.maximum(by_zone["noise"], 0.0)
            for zone in (0, 1):
                parts = by_zone["parts"][zone]
                own = np.maximum(by_zone["zone_value"][zone], 0.0)
                where = parts.argmax(axis=0)
                centre_of_largest = np.take_along_axis(code, where[None], axis=0)[0]
                centred = code == zone
                has = centred.any(axis=0)
                read = np.where(centred, noise, -np.inf).max(axis=0)[has]
                own_part = np.maximum(np.where(centred, parts, -np.inf).max(axis=0)[has], 0.0)
                rows.append(
                    {
                        "script": "volumes/c2c_which_samples.py",
                        "eye": number,
                        "q": q,
                        "instrument_seed": found["instrument_seed"],
                        "generator_seed": found["generator_seed"],
                        "family": "fixed, with r and p set",
                        "noise_r": r,
                        "noise_p": p,
                        "zone": ["inner", "outer"][zone],
                        "a_scans_read_by_c2c": int(has.sum()),
                        "share_of_a_scans_whose_largest_part_lies_in_a_sample_with_its_centre"
                        "_outside_the_zone": round(
                            float((centre_of_largest != zone).mean()), 4
                        ),
                        "of_them_centre_below_the_outer_zone": round(
                            float((centre_of_largest == 2).mean()), 4
                        ),
                        "mean_of_the_zones_own_value_v": round(float(own[has].mean()), 5),
                        "what_c2c_reads_over_the_zones_own_value_mean": round(
                            float(read.mean() / own[has].mean()), 4
                        ),
                        "what_c2c_reads_over_the_zones_own_value_sd": round(
                            float(read.std() / own[has].std()), 4
                        ),
                        "the_zones_own_parts_over_the_samples_by_centre_over_its_value_mean": round(
                            float(own_part.mean() / own[has].mean()), 4
                        ),
                    }
                )
                print(json.dumps(rows[-1]), flush=True)
    with open(out, "w") as handle:
        json.dump(rows, handle, indent=1)


if __name__ == "__main__":
    main(sys.argv[1], [int(v) for v in sys.argv[2].split(",")], int(sys.argv[3]))
