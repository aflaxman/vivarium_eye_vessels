"""Beam, overlap law and smoothing of a preset against the published widening and the picture widths.

    python -I fit_geometry.py PRESET "beam,B,smooth,duty;beam,B,smooth,duty;..."
Prints, per candidate: Mo's test on straight channels (noise-free), and the matched picture
measurements on the stand-in (superficial slab) beside the real group.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np

import channels
import fitlib
import instrument as oi
import summarise

REAL = {
    "angiovue_3mm": "angiovue/3.0/superficial/rose1",
    "triton_3mm": "triton/3.0/superficial/octagon",
    "plex_3mm": "plex/3.0/superficial/aroma",
}
LABELS = ["width.all_p10", "width.all_p25", "width.thin_median", "width.thin_steepest", "width.thin_peak_over_V", "width.thin_contrast_over_V", "width.wide_edge", "width.wide_peak_over_V", "vessel.cv", "vessel.acf_x1", "vessel.acf_y1", "surround.far_mean_over_V"]


def mo_clean(preset: oi.Preset) -> tuple[list[float], list[float]]:
    lumens = [3.6, 5.6, 8.0, 14.2, 25.0, 38.7, 60.0]
    um = 1000.0 * preset.field_mm / preset.export_pixels
    gain, half = {d: [] for d in lumens}, {d: [] for d in lumens}
    for angle in (12.0, 33.0, 58.0, 80.0):
        nodes, segments, meta, offsets, t, normal = channels.channel_network(lumens, 300.0, angle, preset.field_mm)
        scene = oi.Scene(nodes, segments, meta, preset)
        shot = oi.render(scene, seed=0, strengths=channels.QUIET, slabs=("superficial",))
        profiles = channels.mean_profiles(shot.linear["superficial"].astype(float), um, offsets, t, normal, 120.0, 1500.0, 1.5)
        for index, lumen in enumerate(lumens):
            gain[lumen].append(channels.steepest_width(profiles[index][0]) - lumen)
            half[lumen].append(profiles[index][0].max())
    return [float(np.mean(gain[d])) for d in lumens], [float(np.mean(half[d])) for d in lumens]


def main() -> None:
    name = sys.argv[1]
    real = fitlib.real_summary()["images"][REAL[name]]
    print("real", REAL[name], {k: round(real[k]["median"], 3) for k in LABELS if real[k]["n"]})
    for text in sys.argv[2].split(";"):
        beam, b, smooth, duty = (float(v) for v in text.split(","))
        preset = oi.with_preset(oi.PRESETS[name], beam_fwhm_um=beam, overlap_b=b, smooth_px=smooth, scan_duty=duty)
        widening, peak = mo_clean(preset)
        print(f"beam {beam} B {b} smooth {smooth} duty {duty}")
        print("   straight channels 3.6/5.6/8/14.2/25/38.7/60 um: widening", np.round(widening, 1).tolist(), "width of the smallest", round(widening[0] + 3.6, 1), "peak value", np.round(peak, 2).tolist())
        data = fitlib.records(preset, seeds=(1,), slabs=("superficial",), strengths={"motion": 0.0})
        entry = next(iter(summarise.summarise(data)["images"].values()))
        print("   pictures:", {k: round(entry[k]["median"], 3) for k in LABELS if entry[k]["n"]})


if __name__ == "__main__":
    main()
