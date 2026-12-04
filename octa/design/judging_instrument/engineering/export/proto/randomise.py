"""Randomisation of an acquisition for training data: what differs between scans of one device.

    strengths = randomise.draw(preset, seed, amount=1.0, population="clinic")
    shot = oi.render(scene, seed, strengths)

Every entry of RULES is a distribution with its evidence. `amount` scales the probability and the
size of every departure from the median scan of the preset: 1 gives scans that differ as the real
pictures of the device differ, 0 gives the median scan without motion. `only` keeps the named
entries and leaves the others at the median scan, so that each can be studied by itself.
randomise.NONE is the acquisition without any artifact, noise or processing trace.
"""
from __future__ import annotations

import numpy as np

import instrument as oi

# Share of scans with the artifact. "healthy": Abu-Yaghi 2022, Table 1 (181 healthy eyes, Triton 4.5 mm).
# "clinic": grades above 0 in AROMA (PLEX Elite; 137 scans of 3 mm, 144 of 6 mm; patients and controls).
RATES = {
    "healthy": {"defocus": 0.022, "tilt": 0.039, "shadow": 0.039, "blink": 0.099},
    "clinic_3mm": {"defocus": 0.190, "tilt": 0.073, "shadow": 0.153, "blink": 0.099},
    "clinic_6mm": {"defocus": 0.271, "tilt": 0.368, "shadow": 0.326, "blink": 0.099},
}

# name: (what is drawn, evidence)
RULES = {
    "signal": (
        "log10 of the reflectance relative to the median scan: normal, SD 0.10, cut at -0.35 and +0.20",
        "Gao 2016: the signal strength index S = 800 log10(R) + c ranged over 900 to 1220 round 1067 (-0.21 to +0.19); with "
        "the background law of the same paper this SD spreads the background of the avascular zone by 22 %, as between real "
        "pictures of one device (SD of the logarithm of SD/V: 0.22 to 0.30 in ROSE-1, UT-FSOCTA, OCTAGON, AROMA)",
    ),
    "display_gain": (
        "factor on the linear value before the display curve: log-normal, SD of the logarithm 0.05",
        "brightness V of the large vessels between pictures of one device: SD of the logarithm 0.034 (ROSE-1), 0.052 "
        "(UT-FSOCTA), 0.063 (AROMA 3 mm), 0.013 (OCTAGON 3 mm, clipped at 255)",
    ),
    "speckle": (
        "factor on the speckle of the flow signal: log-normal, SD of the logarithm 0.10",
        "coefficient of variation on large vessels between pictures: SD of the logarithm 0.075 (ROSE-1) to 0.136 (AROMA)",
    ),
    "defocus_um": (
        "added in quadrature to the beam: with the probability of RATES uniform 3 to 10 um, a sixth of those uniform 10 to 20 um",
        "rates: RATES; the size is an assumption bounded by the spread of the median width of thin vessels between pictures "
        "(SD of the logarithm 0.025 to 0.043, about 1 um) and by AROMA, where scans graded decentred are 0.8 um wider",
    ),
    "tilt": (
        "loss of reflectance from one edge to the other (log10): with the probability of RATES uniform 0.05 to 0.30, direction uniform",
        "rates: RATES; size assumed (AROMA scans graded tilted are 8 % darker between vessels)",
    ),
    "vignette": (
        "loss of reflectance at the corners (log10): 3 mm none; 6 mm with probability 0.3 uniform 0 to 0.2",
        "assumed: no measurement",
    ),
    "floaters": ("number of shadows cast by opacities: Poisson with the mean that gives the share of RATES", "rates: RATES; shape and depth of a shadow assumed"),
    "blinks": ("one band of 3 to 12 B-scans without signal, with the probability of RATES", "Abu-Yaghi 2022: blink artifact in 9.9 % of scans; width assumed"),
    "motion": (
        "factor on the rates of the preset (lines, small raises, breaks, bands): gamma with shape 1.5 and mean 1",
        "counts of bright lines per picture are over-dispersed against Poisson: OCTAGON 3 mm mean 0.19, variance 0.21; 6 mm "
        "0.56 and 0.91; line pairs below a correlation of 0.4: mean 2.8, variance 5.6 (negative binomial with shape 1 to 2)",
    ),
    "tails": (
        "factor on the weight of projection tails: normal, SD 0.11, not below 0",
        "replica of large vessels over the brightness of the vessel in deep slabs without removal: quartiles 0.52 and 0.66 round 0.61 (Edmond, 80 pairs)",
    ),
}

NONE = oi.QUIET


def draw(preset: oi.Preset, seed: int, amount: float = 1.0, population: str = "clinic", only: tuple[str, ...] | None = None) -> dict:
    """Strengths of one acquisition (see instrument.DEFAULT_STRENGTHS)."""
    if not 0.0 <= amount <= 1.0:
        raise ValueError("amount must lie between 0 and 1")
    wide = preset.field_mm > 4.0
    rates = RATES["healthy"] if population == "healthy" else RATES["clinic_6mm" if wide else "clinic_3mm"]
    rng = np.random.default_rng([seed, 7919])
    out = dict(oi.DEFAULT_STRENGTHS)
    # every draw is made whatever `amount` and `only` are, so that a seed means the same scan at every setting
    signal = float(np.clip(rng.normal(0.0, 0.10), -0.35, 0.20))
    display = float(np.exp(rng.normal(0.0, 0.05)))
    speckle = float(np.exp(rng.normal(0.0, 0.10)))
    u, size, large = rng.random(), rng.uniform(3.0, 10.0), rng.uniform(10.0, 20.0)
    defocus = (large if u < rates["defocus"] / 6.0 else size) if u < rates["defocus"] * amount else 0.0
    tilt = rng.uniform(0.05, 0.30) if rng.random() < rates["tilt"] * amount else 0.0
    angle = float(rng.uniform(0.0, 2.0 * np.pi))
    vignette = rng.uniform(0.0, 0.2) if (rng.random() < 0.3 * amount and wide) else 0.0
    floaters = int(rng.poisson(-np.log(1.0 - rates["shadow"]) * amount))
    blinks = int(rng.random() < rates["blink"] * amount)
    motion = float(rng.gamma(1.5, 1.0 / 1.5))
    tails = float(max(0.0, rng.normal(1.0, 0.11)))
    drawn = {
        "signal": amount * signal,
        "display_gain": display**amount,
        "speckle": speckle**amount,
        "defocus_um": amount * defocus,
        "tilt": amount * tilt,
        "tilt_angle": angle,
        "vignette": amount * vignette,
        "floaters": floaters,
        "blinks": blinks,
        "motion": amount * motion,
        "tails": 1.0 + amount * (tails - 1.0),
    }
    for name, value in drawn.items():
        if only is None or name in only or (name == "tilt_angle" and "tilt" in only):
            out[name] = value
    if only is not None and "motion" not in only:
        out["motion"] = 0.0
    return out
