"""The planted cases of stage 1 and what they are rendered with: one place for run_planted.py, first_look.py
and tell_apart.py.

A case is a form on a layout. FORMS are forms on the layout as built; LAYOUTS are changes of the layout (an
assumption varied) under the form "base". The base is the settled law (I2: one Weibull variate for an
AngioVue, the mean of three for a Triton) with the specification's looks (D17), limit and published constant.
"""
from __future__ import annotations

import json
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import forms as F  # noqa: E402
import layouts as L  # noqa: E402

R = F.R
OUT = HERE.parent / "out"
EXPORT = {"giarratano": ("angiovue_3mm", "giarratano"), "rose1": ("angiovue_3mm", "rose1"), "octagon": ("triton_3mm", "octagon"), "aroma": ("plex_3mm", "aroma")}
BASE = {"angiovue_3mm": F.Form("weibull", 1, 0.60, F.Looks("d17"), 8.0, 0.32), "triton_3mm": F.Form("weibull", 3, 0.35, F.Looks("d17"), 8.0, 0.50), "plex_3mm": F.Form("weibull", 3, 0.35, F.Looks("d17"), 8.0, 0.55)}
LOW_CV = {"angiovue_3mm": 0.45, "triton_3mm": 0.26, "plex_3mm": 0.26}  # AngioVue: the task's 0.45 against 0.60; the others in the same ratio


def display_of(name: str) -> F.Display:
    """Floor and display for every form on a set: those the renderer update fitted for its form "vl" and the
    export of the set (one display for all planted cases, so that only the form differs)."""
    device, export = EXPORT[name]
    return F.Display.of(R.form_device(R.device(device), "vl", export=export))


def matched_b(device: str) -> float | None:
    """The overlap constant at which I1 gives the base's mean brightness of a capillary (match_b.py)."""
    path = OUT / "matched_b.json"
    if not path.exists():
        return None
    return json.loads(path.read_text()).get(device, {}).get("b_i1")


def forms_of(device: str) -> dict:
    base = BASE[device]
    light = F.candidates(device)["light (follow)"]
    out = {
        "base": base,
        "i1": replace(base, looks=F.Looks("i1")),
        "cv_low": replace(base, cv=LOW_CV[device]),
        "max6": replace(base, looks_max=6.0),
        "depth11": replace(base, speckle_depth_um=11.0),
        "depth18": replace(base, speckle_depth_um=18.0),
        "lognormal": replace(base, law="lognormal"),
        "b_low": replace(base, overlap_b=round(0.75 * base.overlap_b, 3)),
        "light8": replace(base, looks=light.looks),
        "follow": replace(light, cv=base.cv, pairs=base.pairs, overlap_b=base.overlap_b),
        "follow_w61": replace(light, cv=base.cv, pairs=base.pairs, overlap_b=base.overlap_b, tail_weight=0.61),
    }
    b = matched_b(device)
    if b is not None:
        out["i1_b"] = replace(base, looks=F.Looks("i1"), overlap_b=b)
    return out


LAYOUTS = {
    "lumen-1": lambda lay: L.shift_capillary(lay, -1.0),
    "lumen+1": lambda lay: L.shift_capillary(lay, 1.0),
    "less_random": lambda lay: L.remove_stretches(lay, 0.1, "random"),
    "less_dimmest": lambda lay: L.remove_stretches(lay, 0.1, "dimmest"),
    "depth30": lambda lay: L.change_depth(lay, 30.0),
    "all_thin": lambda lay: L.change_capillary(lay.take(np.ones(lay.pieces(), dtype=bool)), L.CAPILLARY_UM).with_lumen(np.full(lay.pieces(), L.CAPILLARY_UM), L.DEPTH_UM),
    "blobs_wide": lambda lay: L.load_layout(L.layout_path(lay.what["set"], lay.what["key"], "hand_blobs")),
    "smooth3": lambda lay: L.load_layout(L.layout_path(lay.what["set"], lay.what["key"], "hand_smooth3")),
    "wide-4": lambda lay: L.change_wide(lay, -4.0),
    "wide+4": lambda lay: L.change_wide(lay, 4.0),
}
# Cases that are neither a form nor a layout: the base form with more blur after the merge (smooth_px + 0.2 px:
# the number that was fitted on the width of ridges), and the base form without speckle (what a layout's own
# course and the floor give of beading and breaks).
EXTRA = {"blur+": {"smooth_add": 0.2}, "no_speckle": {"speckle": False}}
RULES = lambda device: tuple({form.looks.key: form.looks for form in forms_of(device).values()}.values())  # noqa: E731
