"""Stage 2: the joint fit of the instrument's free numbers on real layouts, per device and candidate form.

What is here (the colleague's tool, octa/forms/code, is used as it is and not changed):
  FORMS            the four candidate forms and the numbers each has free
  BOX              the box of every free number per device (wider than the raw data's range of the CV, so that
                   a fit that wants to leave the range can be seen leaving it)
  form_of          a point of the box -> (forms.Form, forms.Display, shift of the thin lumens)
  gain_of          the unit V of a form (forms.unit_v with fewer Monte Carlo draws; test_fit.py holds it
                   against forms.unit_v)
  cost_measure     the statistics of the cost and their neighbours, by the lines of stats.measure without its
                   bed statistics (test_fit.py: equal to stats.measure, number for number)
  master_design    a Latin hypercube of M points in the box of a form; each picture is rendered at m of them

Everything that reads ROSE-1 writes under octa/restricted/forms/fit/ (out_dir).
"""
from __future__ import annotations

import json
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi
from scipy.stats import qmc

HERE = Path(__file__).resolve().parent
FIT = HERE.parent
TOOL = FIT.parent / "code"
OCTA = FIT.parents[1]
sys.path.insert(0, str(TOOL))
import cases as C  # noqa: E402
import forms as F  # noqa: E402
import layouts as L  # noqa: E402
import stats  # noqa: E402

R = F.R
pc, ms, cm = stats.pc, stats.ms, stats.cm
OUT = FIT / "out"
RESTRICTED = OCTA / "restricted" / "forms" / "fit"
DEVICE = {"giarratano": "angiovue_3mm", "rose1": "angiovue_3mm", "octagon": "triton_3mm", "aroma": "plex_3mm"}
START_PAIRS = {"angiovue_3mm": 1, "triton_3mm": 3, "plex_3mm": 3}  # the estimator's start value (the amendment; the renderer update's start_pairs)
LIGHT = {"angiovue_3mm": F.Looks("light", 10.7, 6.9, 0.4), "triton_3mm": F.Looks("light", 6.0, 2.9, 0.5), "plex_3mm": F.Looks("light", 6.0, 2.9, 0.5)}  # the band's numbers (stage 1's start values; not fitted here)
CV_RAW = {"angiovue_3mm": (0.37, 0.77), "triton_3mm": (0.25, 0.39), "plex_3mm": (0.41, 0.46)}  # the raw data's range for the device's estimator (amendment of 19:05)
B_PUBLISHED = {"angiovue_3mm": 0.32, "triton_3mm": 0.50, "plex_3mm": 0.55}


def out_dir(name: str) -> Path:
    """Where the rows of a set go: ROSE-1's under the restricted folder, the others under fit/out."""
    path = RESTRICTED if name == "rose1" else OUT
    path.mkdir(parents=True, exist_ok=True)
    return path


# ----------------------------------------------------------------------------- the forms and their free numbers

# name -> law, rule of looks, follow?; the dims free on scans and on regions (dlum: the shift of every thin
# lumen, a nuisance carried on regions; lmax is not seen on a region and stays 8 there)
FORMS = {
    "W-D17": {"law": "weibull", "looks": "d17", "scan": ("cv", "lnb", "depth", "smooth", "lmax", "pairs"), "region": ("cv", "lnb", "depth", "smooth", "pairs", "dlum")},
    "W-I1": {"law": "weibull", "looks": "i1", "scan": ("cv", "lnb", "depth", "smooth", "lmax", "pairs"), "region": ("cv", "lnb", "depth", "smooth", "pairs", "dlum")},
    "W-light": {"law": "weibull", "looks": "light", "scan": ("cv", "lnb", "smooth", "pairs", "wcap", "twide"), "region": ("cv", "lnb", "smooth", "pairs", "wcap", "dlum")},
    "LN-D17": {"law": "lognormal", "looks": "d17", "scan": ("cv", "lnb", "smooth"), "region": ("cv", "lnb", "smooth", "dlum")},
}
DEFAULT = {"depth": 0.0, "smooth": 0.0, "lmax": 8.0, "wcap": 0.20, "twide": 1.0, "dlum": 0.0}
DISCRETE = {"pairs": (1.0, 2.0, 3.0), "dlum": (-1.5, 0.0, 1.5)}
_AV = {"cv": (0.30, 0.90), "lnb": (float(np.log(0.08)), float(np.log(0.50))), "depth": (0.0, 22.0), "smooth": (0.0, 0.40), "lmax": (4.0, 14.0), "pairs": (1.0, 3.0), "wcap": (0.0, 0.40), "twide": (0.6, 1.4), "dlum": (-1.5, 1.5)}
_TR = dict(_AV, cv=(0.15, 0.60), lnb=(float(np.log(0.20)), float(np.log(0.80))), depth=(0.0, 20.0))
BOX = {"angiovue_3mm": _AV, "triton_3mm": _TR, "plex_3mm": dict(_TR)}
BOX_LN_CV = {"angiovue_3mm": (0.25, 0.75), "triton_3mm": (0.12, 0.50), "plex_3mm": (0.12, 0.50)}


def box_of(device: str, form_name: str) -> dict:
    box = dict(BOX[device])
    if FORMS[form_name]["law"] == "lognormal":
        box["cv"] = BOX_LN_CV[device]
    return box


def dims_of(form_name: str, whole: bool) -> tuple:
    return FORMS[form_name]["scan" if whole else "region"]


def tail_function(wcap: float, twide: float):
    """The tail's weight by calibre: the raw volume's points, with the weight under a capillary `wcap` and the
    weights of vessels of 19 um and more times `twide`."""
    points = ((8.0, float(wcap)),) + tuple((c, float(w * twide)) for c, w in F.TAIL_POINTS[1:])
    return F.tail_by_calibre(points)


def form_of(device: str, form_name: str, theta: dict, display: F.Display, preset_smooth: float) -> tuple:
    """(Form, Display, shift of the thin lumens in um) of a point `theta` (missing numbers: DEFAULT, and the
    device's start value for the pairs)."""
    t = {**DEFAULT, "pairs": float(START_PAIRS[device]), **theta}
    spec = FORMS[form_name]
    b = float(np.exp(t["lnb"]))
    shown = replace(display, smooth_px=preset_smooth + float(t["smooth"]))
    if spec["law"] == "lognormal":
        form = F.Form("lognormal", 1, float(t["cv"]), F.Looks("d17"), 8.0, b, 0.0)
    elif spec["looks"] == "light":
        form = F.Form("weibull", int(round(t["pairs"])), float(t["cv"]), LIGHT[device], None, b, 0.0, tail_function(t["wcap"], t["twide"]))
    else:
        form = F.Form("weibull", int(round(t["pairs"])), float(t["cv"]), F.Looks(spec["looks"]), float(t["lmax"]), b, float(t["depth"]))
    return form, shown, float(t["dlum"])


_GAIN: dict = {}


def gain_of(form: F.Form, slab_bottom_um: float, draws: int = 20_000) -> float:
    """The unit V of a form: forms.unit_v, with `draws` Monte Carlo draws where it needs a Monte Carlo (a
    correlation along depth; "follow") instead of 200,000, and the same number for every rule of looks with a
    limit (their unit does not depend on the rule)."""
    slab_below = max(0.0, slab_bottom_um - 70.0)
    follow = form.looks_max is None
    tail = (float(form.tail_weight(np.array([40.0]))[0]) if callable(form.tail_weight) else float(form.tail_weight)) if follow else 0.0
    key = (form.law, form.pairs if form.law == "weibull" else 0, round(form.cv, 9), form.looks.key if follow else None, form.looks_max, round(form.speckle_depth_um, 9), round(tail, 9), slab_below if follow else None)
    if key in _GAIN:
        return _GAIN[key]
    if form.cv <= 0:
        value = 1.0
    elif not follow and form.speckle_depth_um <= 0:
        value = float(R.looks_gain(form.cv, float(form.looks_max), form.pairs if form.law == "weibull" else 0))
    elif not follow:
        per_cell = F.DZ / form.looks.per_look_um
        full = int(np.floor(form.looks_max / per_cell + 1e-9))
        looks = np.r_[np.full(full, per_cell), form.looks_max - full * per_cell]
        value = F.column_gain(form, np.ones(len(looks)), looks, draws=draws)
    else:
        per_cell = F.DZ / form.looks.per_look_um
        lumen = int(round(40.0 / F.DZ))
        below = max(0, int(round(slab_below / F.DZ)))
        value = F.column_gain(form, np.ones(lumen), np.full(lumen, float(form.looks.count(40.0)) / lumen), np.full(below, tail), np.full(below, per_cell), draws=draws)
    _GAIN[key] = value
    return value


# ----------------------------------------------------------------------------- the statistics of the cost

COST_KEYS = ("W", "V", "V_over_W", "ridge_over_W", "ridge_p10_over_W", "ridge_over_V", "ridge_p10_over_V", "ridge_beading_cv", "ridge_beading_r1", "ridge_fwhm_um", "ridge_mm",
             "wide_grain_cv", "wide_grain_r1", "wide_fwhm_um", "wide_edge_um")  # fmt: skip


def cost_measure(img: np.ndarray, um: float, device: str, whole: bool) -> dict:
    """The judge's statistics of stats.measure (ridges, wide vessels, V and W) without the bed statistics of the
    continuity measures, which cost half the time and are not in the cost: the lines of stats.measure."""
    img = np.asarray(img, dtype=float)
    w = cm.white(img)
    if not whole:
        valid = np.ones(img.shape, dtype=bool)
        v = float(np.percentile(ndi.gaussian_filter(img, 0.7), 99.5))
        exclude = np.zeros(img.shape, dtype=bool)
        exclude[:4] = exclude[-4:] = True
        exclude[:, :4] = exclude[:, -4:] = True
        thin = ms.thin_vessel_measures(img, um, valid, v, exclude)
        wide_m: dict = {}
        plateau = None
    else:
        reg = pc.regions(img, um, device)
        valid = reg["valid"]
        wide = ms.wide_vessels(img, um, valid)
        plateau = wide["V"] if wide is not None else None
        v = float(reg["V"])
        exclude = ~reg["bed"]
        thin = ms.thin_vessel_measures(img, um, valid, v, exclude)
        wide_m = ms.wide_vessel_measures(img, um, valid, wide) if wide is not None else {}
    grey = thin.get("ridge_brightness_grey")
    p10 = thin.get("ridge_brightness_p10_rel")
    out = {
        "W": w, "V": plateau, "V_over_W": plateau / w if plateau else None,
        "ridge_over_W": grey / w if grey is not None else None, "ridge_p10_over_W": p10 * v / w if p10 is not None else None,
        "ridge_over_V": grey / plateau if grey is not None and plateau else None, "ridge_p10_over_V": p10 * v / plateau if p10 is not None and plateau else None,
        "ridge_beading_cv": thin.get("ridge_beading_cv"), "ridge_beading_r1": thin.get("ridge_beading_r1"), "ridge_fwhm_um": thin.get("ridge_fwhm_um"), "ridge_mm": thin.get("ridge_mm_per_mm2"),
        "wide_grain_cv": wide_m.get("wide_grain_cv"), "wide_grain_r1": wide_m.get("wide_grain_r1"), "wide_fwhm_um": wide_m.get("wide_fwhm_um"), "wide_edge_um": wide_m.get("wide_edge_10_90_um"),
    }  # fmt: skip
    return {k: (float(val) if isinstance(val, (int, float, np.floating, np.integer)) and not isinstance(val, bool) else val) for k, val in out.items()}


# ----------------------------------------------------------------------------- the design


def master_design(device: str, form_name: str, whole: bool, points: int, seed: int = 0) -> list[dict]:
    """A Latin hypercube of `points` points in the box of the form's free numbers (the pairs and the shift of
    the lumens take their three levels in equal shares). W-D17 and W-I1 have the same points."""
    dims = dims_of(form_name, whole)
    box = box_of(device, form_name)
    family = {"W-D17": 1, "W-I1": 1, "W-light": 2, "LN-D17": 3}[form_name]
    u = qmc.LatinHypercube(d=len(dims), seed=np.random.default_rng([20261203, family, int(whole), seed])).random(points)
    out = []
    for row in u:
        theta = {}
        for name, x in zip(dims, row):
            if name in DISCRETE:
                levels = DISCRETE[name]
                theta[name] = float(levels[min(len(levels) - 1, int(x * len(levels)))])
            else:
                lo, hi = box[name]
                theta[name] = float(lo + x * (hi - lo))
        out.append(theta)
    return out


def subset(items: list[dict], count: int | None) -> list[dict]:
    """`count` pictures spread evenly over a part in its written order (None: all)."""
    if count is None or count >= len(items):
        return items
    index = np.unique(np.floor(np.arange(count) * len(items) / count).astype(int))
    return [items[i] for i in index]


def load_rows(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []
