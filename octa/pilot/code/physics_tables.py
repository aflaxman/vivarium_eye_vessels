"""The sampler of the thin-volume prototype for the pilot's acquisitions, and the response table that
its labels need (apparent width and peak signal of a round vessel against its lumen).

The table depends on the preset, and the sampler changes the preset in nine acquisitions of ten, so
128 acquisitions need about 115 tables. They are made in a process of their own
(03_render_physics.py responses) and stored under work/physics_responses/, one file per preset, named
by a hash of the key that labels.response itself uses (every field of the preset).

Import this only after the folder of the prototype is on the import path.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np

import channels  # the prototype's
import common as c
import labels as lb  # the prototype's
import octa_instrument as oi  # the prototype's

PRESET = oi.PRESETS["angiovue_3mm"]
SAMPLER_STREAM = 31  # the sampler's generator is default_rng([acquisition seed, SAMPLER_STREAM])
RESPONSES = c.WORK / "physics_responses"
SMALL_SCANS = 100  # A-scans of the small calibration field (same pitch as the preset)


def sampled(acquisition_seed: int) -> tuple[oi.Preset, oi.Strengths]:
    """One acquisition as the prototype's own sampler for training data draws it."""
    return oi.randomise(PRESET, np.random.default_rng([acquisition_seed, SAMPLER_STREAM]))


def key_of(preset: oi.Preset) -> str:
    """The key of labels.response: every field of the preset."""
    return json.dumps({k: (v if not isinstance(v, dict) else sorted(v)) for k, v in preset.__dict__.items()}, sort_keys=True, default=str)


def path_of(preset: oi.Preset, kind: str = "full") -> Path:
    return RESPONSES / f"{kind}_{hashlib.sha1(key_of(preset).encode()).hexdigest()[:20]}.json"


def full_table(preset: oi.Preset) -> dict:
    """labels.response as the prototype has it (15 straight vessels on the full scan pattern), stored."""
    RESPONSES.mkdir(parents=True, exist_ok=True)
    return lb.response(preset, cache=path_of(preset, "full"))


def small_table(preset: oi.Preset, store: bool = True) -> dict:
    """The same table from the same code (channels.widening, the rows that labels.response keeps), with
    the straight vessels rendered on a field of SMALL_SCANS x SMALL_SCANS A-scans at the preset's pitch."""
    path = path_of(preset, "small")
    key = key_of(preset)
    if store and path.exists():
        stored = json.loads(path.read_text())
        if stored.get("key") == key:
            return stored
    small = oi.replace(preset, field_mm=SMALL_SCANS * preset.field_mm / preset.a_scans, a_scans=SMALL_SCANS, b_scans=SMALL_SCANS, export_px=SMALL_SCANS)
    rows = [r for r in channels.widening(small, lb.CALIBRATION_LUMENS) if np.isfinite(r["picture_fwhm_um"])]
    table = {"key": key, "calibration_field_mm": small.field_mm, "lumen_um": [r["lumen_um"] for r in rows], "width_um": [r["picture_fwhm_um"] for r in rows],
             "peak": [r["peak"] for r in rows]}
    if store:
        RESPONSES.mkdir(parents=True, exist_ok=True)
        c.write_json(path, table)
    return table


def stored_table(preset: oi.Preset, kind: str) -> dict:
    """The table of a preset as the responses stage stored it; the render stage never makes one."""
    path = path_of(preset, kind)
    if not path.exists():
        raise FileNotFoundError(f"no response table {path.name}: run '03_render_physics.py responses' first")
    stored = json.loads(path.read_text())
    if stored.get("key") != key_of(preset):
        raise ValueError(f"{path}: stored for another preset")
    return stored
