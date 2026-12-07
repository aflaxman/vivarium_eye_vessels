"""Counts for the reader of the draft of addendum 2, from the truth files and the tail labels
of simulated eyes 6001 to 6006 in ``harness/cache_few`` (made by the maker as it holds
addendum 1). No method is scored, no network is loaded, no test eye is opened.

    python counts_on_truth.py OUT_JSON

1. The two parts of the corrected rate e (draft, 6.3) by sample, in the held scans of the
   few volumes; where the deep voxels of the second part lie; the mean byte of each part.
2. The pixels at which the 2D references are taught no kind (draft, 1.3).
3. K2 without the largest vessel in the two readings (draft, 1.5), eyes 6001 to 6006.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

CACHE = Path(__file__).resolve().parents[3] / "harness" / "cache_few"
SHAPE = (16, 304, 304)
TEST_EYES = (6007, 6008)
HELD_SCANS = ((6006, 0), (6004, 0))
EYES = (6001, 6002, 6003, 6004, 6005, 6006)


def truth_of(field: int) -> dict[str, np.ndarray]:
    if field in TEST_EYES:
        raise ValueError("no test eye")
    with np.load(CACHE / "truth" / f"field{field}.npz") as held:
        return {name: held[name] for name in held.files}


def scan_of(family: str, field: int, q: int) -> tuple[np.ndarray, np.ndarray, dict]:
    if field in TEST_EYES:
        raise ValueError("no test eye")
    with np.load(CACHE / "volumes" / family / f"field{field}_q{q}.npz") as held:
        bits = np.unpackbits(held["tail_bits"])[: int(np.prod(SHAPE))]
        return (
            held["volume"],
            bits.reshape(SHAPE).astype(bool),
            json.loads(str(held["physics"])),
        )


def by_sample(chosen: np.ndarray) -> list[int]:
    return [int(v) for v in chosen.sum(axis=(1, 2))]


def mean_byte(volume: np.ndarray, chosen: np.ndarray) -> list[float | None]:
    return [
        round(float(volume[s][chosen[s]].mean()), 2) if chosen[s].any() else None
        for s in range(volume.shape[0])
    ]


def parts_of_e(field: int, q: int) -> dict:
    truth = truth_of(field)
    volume, tail, physics = scan_of("held", field, q)
    klass, under = truth["klass"], truth["under"].astype(bool)
    away = ndimage.distance_transform_edt(klass == 0) > 2.0
    first, second = tail & away, ~tail & away
    first_u = first & under
    n1, n2 = np.array(by_sample(first)), np.array(by_sample(second))
    column_without_class = ~(klass > 0).any(axis=0)
    deep = second[8:]
    deep_columns = deep.any(axis=0)
    both_500 = [int(s) for s in range(16) if n1[s] >= 500 and n2[s] >= 500]
    both_500_u = [int(s) for s in range(16) if by_sample(first_u)[s] >= 500 and n2[s] >= 500]
    # what an arm that marks every voxel away from vessels at one rate in each sample would
    # read: arithmetic on the counts, a false-mark rate that rises linearly from 0 in
    # sample 0 to 0.10 in sample 15, the same for tail and no tail (no volume is read)
    rate = np.linspace(0.0, 0.10, 16)
    e_of_depth_alone = float((rate * n1).sum() / n1.sum() - (rate * n2).sum() / n2.sum())
    return {
        "eye": field,
        "q": q,
        "family": "held",
        "instrument_seed": physics["instrument_seed"],
        "generator_seed": physics["generator_seed"],
        "maker_sha256": physics["maker_sha256"],
        "noise_r": physics.get("noise_r"),
        "first_part_tail_and_away": {"voxels": int(n1.sum()), "by_sample": n1.tolist()},
        "second_part_no_tail_and_away": {"voxels": int(n2.sum()), "by_sample": n2.tolist()},
        "first_part_inside_the_mask": {
            "voxels": int(first_u.sum()),
            "by_sample": by_sample(first_u),
        },
        "second_part_inside_the_mask": int((second & under).sum()),
        "share_of_second_part_in_samples_0_to_2": round(float(n2[:3].sum() / n2.sum()), 4),
        "share_of_first_part_in_samples_0_to_2": round(float(n1[:3].sum() / n1.sum()), 4),
        "mean_sample_of_first_part": round(float((np.arange(16) * n1).sum() / n1.sum()), 2),
        "mean_sample_of_second_part": round(float((np.arange(16) * n2).sum() / n2.sum()), 2),
        "samples_with_500_voxels_of_both_parts": both_500,
        "samples_with_500_voxels_of_first_part_inside_mask_and_of_second": both_500_u,
        "second_part_in_samples_8_to_15": {
            "voxels": int(deep.sum()),
            "a_scans": int(deep_columns.sum()),
            "of_these_a_scans_without_any_class_voxel": int(
                (deep_columns & column_without_class).sum()
            ),
            "a_scans_without_any_class_voxel_in_the_field": int(column_without_class.sum()),
        },
        "mean_byte_first_part_by_sample": mean_byte(volume, first),
        "mean_byte_second_part_by_sample": mean_byte(volume, second),
        "mean_byte_first_part_all": round(float(volume[first].mean()), 2),
        "mean_byte_second_part_all": round(float(volume[second].mean()), 2),
        "e_of_an_arm_whose_false_marks_rise_with_depth_alone_0_to_0.10": round(
            e_of_depth_alone, 4
        ),
    }


def untaught_pixels(field: int) -> dict:
    truth = truth_of(field)
    lumen, large, cap, k2 = (
        truth["label_lumen"],
        truth["label_large"],
        truth["label_capillary"],
        truth["k2"],
    )
    one_kind = (k2 == 1) | (k2 == 2)
    taught = one_kind | cap
    wide_shown = ((truth["klass"] == 1) | (truth["klass"] == 2)) & truth["shown"]
    return {
        "eye": field,
        "pixels_lumen": int(lumen.sum()),
        "pixels_large": int(large.sum()),
        "pixels_capillary": int(cap.sum()),
        "pixels_taught_a_kind": int(taught.sum()),
        "lumen_pixels_taught_no_kind": int((lumen & ~taught).sum()),
        "large_pixels_taught_no_kind": int((large & ~one_kind).sum()),
        "share_of_large_pixels_taught_no_kind": round(
            float((large & ~one_kind).sum() / large.sum()), 4
        ),
        "capillary_label_pixels_that_hold_a_shown_wide_voxel_under_15_um": int(
            (cap & wide_shown.any(axis=0)).sum()
        ),
        "pixels_with_a_shown_wide_voxel_and_not_large": int(
            (wide_shown.any(axis=0) & ~large).sum()
        ),
        "pixels_not_lumen": int((~lumen).sum()),
    }


def largest_run(of_kind: np.ndarray) -> np.ndarray:
    labels, n = ndimage.label(of_kind, structure=np.ones((3, 3, 3), dtype=bool))
    if n == 0:
        return np.zeros_like(of_kind)
    sizes = np.bincount(labels.ravel())[1:]
    return labels == (int(np.argmax(sizes)) + 1)


def k2_second_form(field: int) -> dict:
    truth = truth_of(field)
    k, k2 = truth["k"], truth["k2"]
    first = (k2 == 1) | (k2 == 2)
    big_a, big_v = largest_run(k == 1), largest_run(k == 2)
    gone = big_a | big_v
    draft = first & ~gone.any(axis=0)
    left = np.where(gone, 0, k)
    a, v = (left == 1).any(axis=0), (left == 2).any(axis=0)
    again = (a & ~v) | (v & ~a)
    again_kind = np.where(a & ~v, 1, np.where(v & ~a, 2, 0))
    both = draft & again
    return {
        "eye": field,
        "pixels_first_form": int(first.sum()),
        "pixels_with_both_kinds": int((k2 == 3).sum()),
        "voxels_of_k": [int((k == 1).sum()), int((k == 2).sum())],
        "largest_run_voxels": [int(big_a.sum()), int(big_v.sum())],
        "pixels_second_form_as_the_draft_rules": int(draft.sum()),
        "pixels_second_form_as_built_made_again": int(again.sum()),
        "counted_as_built_only": int((again & ~draft).sum()),
        "of_these_not_in_the_first_form": int((again & ~draft & ~first).sum()),
        "of_these_in_the_first_form_with_another_vessel_of_the_same_kind": int(
            (again & ~draft & first).sum()
        ),
        "counted_by_the_draft_only": int((draft & ~again).sum()),
        "counted_by_both_with_another_kind": int((both & (again_kind != k2)).sum()),
    }


def main(out: str) -> None:
    found = {
        "what": "counts on the truth and the tail label of simulated eyes 6001 to 6006 "
        "(harness/cache_few, the maker as it holds addendum 1); no method scored",
        "parts_of_e": [parts_of_e(field, q) for field, q in HELD_SCANS],
        "untaught_pixels_of_the_2d_references": [untaught_pixels(f) for f in EYES],
        "k2_without_the_largest_vessel": [k2_second_form(f) for f in EYES],
    }
    Path(out).write_text(json.dumps(found, indent=1) + "\n")
    print(json.dumps(found, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
