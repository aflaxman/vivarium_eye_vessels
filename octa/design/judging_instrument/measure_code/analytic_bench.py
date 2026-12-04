"""An independent calculation of the overlap law on straight vessels (no prototype involved).

    python -I analytic_bench.py OUT.json

A lumen under a Gaussian beam: o(x) = share of the resolution cell that is lumen, signal
s = o / (B (1 - o) + o) (Su 2016, Eq. 5). Two readings of "share of the resolution cell":

  lateral   only the lateral beam counts (a lumen always fills its depth cell): the reading of the
            export prototype (axial_fwhm_um = 0 in its fitted presets);
  volume    lateral beam times an axial gate of FWHM g, round lumen: the reading of the
            thin-volume prototype (AngioVue gate 18 um).

For each (lumen, beam, B, reading):
  bench numbers   widening by Mo's rule on s(x) itself, smallest width, Su's channel values;
  picture numbers the profile s(x) blurred by a Gaussian chosen so that a capillary has the width at
                  half height that real pictures show (argument `picture_fwhm_um`), then the
                  brightness of its ridge relative to a wide vessel, and Mo's rule on the blurred
                  profiles.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi
from scipy.special import erf, ndtr

STEP = 0.1  # um
X = np.arange(-150.0, 150.0 + STEP / 2, STEP)


def overlap_lateral(lumen_um: float, beam_fwhm_um: float) -> np.ndarray:
    sigma = beam_fwhm_um / 2.3548
    return ndtr((X + lumen_um / 2) / sigma) - ndtr((X - lumen_um / 2) / sigma)


def overlap_volume(lumen_um: float, beam_fwhm_um: float, gate_fwhm_um: float) -> np.ndarray:
    """Round lumen, cell = lateral Gaussian x axial Gaussian centred on the lumen's depth."""
    sigma_b, sigma_g = beam_fwhm_um / 2.3548, gate_fwhm_um / 2.3548
    r = lumen_um / 2
    u = (np.arange(400) + 0.5) / 400.0 * 2 * r - r  # lateral position inside the lumen
    chord = np.sqrt(np.maximum(r * r - u * u, 0.0))  # half chord in depth
    axial = erf(chord / (np.sqrt(2.0) * sigma_g))  # share of the gate inside the lumen at that lateral position
    weight = np.exp(-0.5 * ((X[:, None] - u[None, :]) / sigma_b) ** 2) / (sigma_b * np.sqrt(2 * np.pi))
    return (weight * axial[None, :]).sum(axis=1) * (2 * r / 400.0)


def channel_overlap(width_um: float, depth_um: float, beam_fwhm_um: float, gate_fwhm_um: float | None) -> np.ndarray:
    lateral = overlap_lateral(width_um, beam_fwhm_um)
    if gate_fwhm_um is None:
        return lateral
    return lateral * erf(depth_um / 2 / (np.sqrt(2.0) * gate_fwhm_um / 2.3548))


def law(o: np.ndarray, b: float) -> np.ndarray:
    return o / (b * (1.0 - o) + o + 1e-15)


def blur(profile: np.ndarray, fwhm_um: float) -> np.ndarray:
    return ndi.gaussian_filter1d(profile, fwhm_um / 2.3548 / STEP, mode="nearest") if fwhm_um > 0 else profile


def fwhm(profile: np.ndarray) -> float:
    above = np.nonzero(profile >= 0.5 * profile.max())[0]
    return float((above[-1] - above[0] + 1) * STEP)


def derivative_width(profile: np.ndarray) -> float:
    slope = np.gradient(profile, STEP)
    return float(X[np.argmin(slope)] - X[np.argmax(slope)])


def su_value(profile: np.ndarray) -> float:
    return float(profile[profile > 0.5 * profile.max()].mean())


def picture_blur_for(target_fwhm_um: float, lumen_um: float, beam: float, b: float, gate: float | None) -> float:
    """FWHM of the Gaussian that brings a capillary of that lumen to the target width in the picture."""
    o = overlap_lateral(lumen_um, beam) if gate is None else overlap_volume(lumen_um, beam, gate)
    s = law(o, b)
    lo, hi = 0.0, 60.0
    if fwhm(s) >= target_fwhm_um:
        return 0.0
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        if fwhm(blur(s, mid)) < target_fwhm_um:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def case(beam: float, b: float, gate: float | None, picture_fwhm_um: float, reference_lumen: float = 6.0) -> dict:
    mo_lumens = [3.6, 5.0, 6.0, 7.0, 8.0, 10.0, 12.0, 14.2, 17.0, 20.0, 25.0, 30.0, 38.7]
    capillaries = [4.0, 5.0, 5.6, 6.0, 6.5, 7.0, 7.5, 8.0, 8.5, 9.0]

    def signal(lumen: float) -> np.ndarray:
        return law(overlap_lateral(lumen, beam) if gate is None else overlap_volume(lumen, beam, gate), b)

    out = {"beam_fwhm_um": beam, "overlap_b": b, "gate_fwhm_um": gate, "picture_fwhm_um": picture_fwhm_um}
    bench = [derivative_width(signal(d)) - d for d in mo_lumens]
    out["bench_widening_um"] = {str(d): round(w, 2) for d, w in zip(mo_lumens, bench)}
    out["bench_widening_mean_um"] = float(np.mean(bench))
    out["bench_widening_slope"] = float(np.polyfit(mo_lumens, bench, 1)[0])
    out["bench_smallest_width_um"] = float(min(derivative_width(signal(d)) for d in mo_lumens))
    out["bench_peak"] = {str(d): round(float(signal(d).max()), 3) for d in capillaries}
    wide = su_value(law(channel_overlap(64.0, 17.0, beam, gate), b))
    out["su_relative_to_64um"] = {str(w): round(su_value(law(channel_overlap(float(w), 17.0, beam, gate), b)) / wide, 3) for w in (8, 12, 24, 32)}
    out["su_plateau_64um"] = wide
    sigma = picture_blur_for(picture_fwhm_um, reference_lumen, beam, b, gate)
    out["picture_blur_fwhm_um"] = sigma
    plateau = float(blur(signal(200.0), sigma).max())
    out["picture_ridge_over_plateau"] = {str(d): round(float(blur(signal(d), sigma).max()) / plateau, 3) for d in capillaries}
    out["picture_capillary_fwhm_um"] = {str(d): round(fwhm(blur(signal(d), sigma)), 1) for d in capillaries}
    pictured = [derivative_width(blur(signal(d), sigma)) - d for d in mo_lumens]
    out["picture_widening_um"] = {str(d): round(w, 2) for d, w in zip(mo_lumens, pictured)}
    out["picture_widening_mean_um"] = float(np.mean(pictured))
    out["picture_smallest_width_um"] = float(min(derivative_width(blur(signal(d), sigma)) for d in mo_lumens))
    edge = blur(signal(200.0), sigma)
    half = edge[: len(edge) // 2]
    out["picture_edge_10_90_um"] = float((np.argmax(half >= 0.9 * plateau) - np.argmax(half >= 0.1 * plateau)) * STEP)
    return out


def main() -> None:
    picture_fwhm = float(sys.argv[2]) if len(sys.argv) > 2 else 23.0
    cases = []
    for gate in (None, 6.3, 8.0, 18.0):
        for beam in (8.6, 11.8, 15.0, 20.0):
            for b in (0.15, 0.2, 0.26, 0.32, 0.47, 0.63, 0.75):
                cases.append(case(beam, b, gate, picture_fwhm))
    Path(sys.argv[1]).write_text(json.dumps({"picture_fwhm_um": picture_fwhm, "cases": cases}, indent=1) + "\n")
    for c in cases:
        if c["gate_fwhm_um"] in (None, 18.0) and c["beam_fwhm_um"] in (8.6, 15.0):
            print(
                f"gate {str(c['gate_fwhm_um']):5s} beam {c['beam_fwhm_um']:5.1f} B {c['overlap_b']:.2f}: bench widening {c['bench_widening_mean_um']:5.2f} (slope {c['bench_widening_slope']:+.3f}), "
                f"smallest {c['bench_smallest_width_um']:5.1f}; Su 8/12/24/32 {list(c['su_relative_to_64um'].values())}; peak 5/6/8 um {c['bench_peak']['5.0']}/{c['bench_peak']['6.0']}/{c['bench_peak']['8.0']}; "
                f"picture ridge 5/6/7/8 um {c['picture_ridge_over_plateau']['5.0']}/{c['picture_ridge_over_plateau']['6.0']}/{c['picture_ridge_over_plateau']['7.0']}/{c['picture_ridge_over_plateau']['8.0']} (blur {c['picture_blur_fwhm_um']:.1f})"
            )


if __name__ == "__main__":
    main()
