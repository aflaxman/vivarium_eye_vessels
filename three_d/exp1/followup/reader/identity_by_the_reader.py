"""B.5 says: the largest noise over a zone is the zone's value, A-scan by A-scan, at every
r above 0. Held here from outside the maker's parts, on the composed noise of made scans:
the largest of N over the samples that overlap a zone (the sample that the lower border of
the outer zone cuts among them) must be the larger of the two zones' own values, where
the value of a zone is formed by the reader from the zone's own field (stream 4, key
(zone, 16)) and its count K. Eyes 6001 to 6006 only.

    identity_by_the_reader.py OUT_JSON EYE:Q:FAMILY[;EYE:Q:FAMILY...]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage
from scipy.special import ndtr, ndtri

HERE = Path(__file__).resolve().parent
EXP = HERE.parents[1]
sys.path.insert(0, str(EXP / "volumes"))
sys.path.insert(0, str(HERE))
import reader_checks as mine  # noqa: E402
import volumes  # noqa: E402

NETWORKS = EXP.parents[1] / "octa" / "round3" / "combined" / "networks"
rows = []
for item in sys.argv[2].split(";"):
    number, q, family = item.split(":")
    number, q = int(number), int(q)
    assert number in (6001, 6002, 6003, 6004, 6005, 6006)
    eye = volumes.open_eye(NETWORKS / f"eye{number}_3mm_fovea")
    made = volumes.scan(eye, family, q, with_chain=False)
    physics = made.physics
    rules = eye.scene.preset.noise
    tops = [np.maximum(np.asarray(z.top_um, dtype=np.float64), 0.0) for z in eye.scene.zones]
    bottoms = [np.maximum(np.asarray(z.bottom_um, dtype=np.float64), 0.0) for z in eye.scene.zones]
    centre = (mine.SAMPLE_UM * (np.arange(mine.SAMPLES) + 0.5))[:, None, None]
    top, bottom = centre - mine.SAMPLE_UM / 2, centre + mine.SAMPLE_UM / 2
    values, overlaps = [], []
    for zone in (0, 1):
        rule = rules[zone]
        seed = physics["generator_seed"] + [4, zone, mine.SAMPLES]
        field = ndimage.gaussian_filter(
            np.random.default_rng(seed).standard_normal(tops[0].shape),
            (rule.corr_slow_px, rule.corr_fast_px),
            mode="wrap",
        )
        share = np.clip(ndtr(field / field.std()), 1e-9, 1 - 1e-9)
        thickness = bottoms[zone] - tops[zone]
        count = rule.cells_min + rule.cells_per_um * thickness
        at = np.clip(share ** (1.0 / count), 1e-300, 1 - 1e-16)
        if physics["noise_family"] == "normal":
            quantile = ndtri(at)
        else:
            quantile = np.where(at >= 0.5, -np.log(2.0 * (1.0 - at)), np.log(2.0 * at))
        values.append(rule.scale * quantile * float(physics["f"]))
        held = np.minimum(bottom, bottoms[zone][None]) - np.maximum(top, tops[zone][None])
        place = (thickness == 0)[None] & (top <= tops[zone][None]) & (tops[zone][None] < bottom)
        overlaps.append((held > 0) | place)
    either = overlaps[0] | overlaps[1]
    largest = np.where(either, made.noise.astype(np.float64), -np.inf).max(axis=0)
    wanted = np.maximum(values[0], values[1])
    gap = np.abs(largest - wanted)
    scale = np.maximum(np.abs(wanted), 1e-3)
    rows.append(
        {
            "script": "followup/reader/identity_by_the_reader.py",
            "eye": number,
            "q": q,
            "family": family,
            "instrument_seed": physics["instrument_seed"],
            "generator_seed": physics["generator_seed"],
            "noise_r": physics["noise_r"],
            "noise_p": physics["noise_p"],
            "a_scans": int(gap.size),
            "largest_difference_v": float(gap.max()),
            "largest_relative_difference": float((gap / scale).max()),
            "a_scans_apart_by_more_than_1e-6_relative": int(((gap / scale) > 1e-6).sum()),
        }
    )
    print(rows[-1], flush=True)
Path(sys.argv[1]).write_text(json.dumps(rows, indent=1))
