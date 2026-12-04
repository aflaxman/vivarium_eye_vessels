"""Beam against smoothing: noise-free straight channels for a grid of (beam, smoothing, B).

    python -I fit_optics.py PRESET

Printed per combination: widening between the steepest points for lumens of 20 and 38.7 um (Mo 2016:
+5.7), width at half height and between steepest points of a capillary of 5.6 um, rise from 20 to 80 %
at the edge of a vessel of 60 um, and the plateau of channels 8 and 12 um wide and 17 um deep relative
to one of 64 um at steps of 11.5 um (Su 2016: 0.77 and 0.84).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
from scipy import ndimage as ndi

import channels as ch
import instrument as oi


def edge_width(profile: np.ndarray) -> float:
    smooth = ndi.gaussian_filter1d(profile, 1.0)
    top = smooth.max()
    left = smooth[: len(smooth) // 2]
    return float(np.argmax(left >= 0.8 * top) - np.argmax(left >= 0.2 * top))


def su_ratio(preset: oi.Preset, pitch_um: float = 11.5) -> list[float]:
    widths = [8.0, 12.0, 24.0, 32.0, 64.0]
    pixels = int(round(3500.0 / pitch_um))
    field = pixels * pitch_um / 1000.0
    # channels 17 um deep fill the depth cell alike: the fill is given through the flow response
    fill = float(oi.axial_fill(np.array([0.017]), preset)[0])
    p = oi.with_preset(preset, field_mm=field, pixels=pixels, export_pixels=pixels, axial_fwhm_um=0.0, alpha0_per_ms=1.0, speed0_mm_s=1.0, interscan_ms=1.0)
    values = {w: [] for w in widths}
    for angle in (0.0, 90.0, 30.0):
        nodes, segments, meta, offsets, t, normal = ch.channel_network(widths, 420.0, angle, field)
        segments["speed"] = -np.log(1.0 - fill)
        scene = oi.Scene(nodes, segments, meta, p)
        linear = oi.render(scene, seed=0, strengths=ch.QUIET, slabs=("superficial",)).linear["superficial"]
        profiles = ch.mean_profiles(linear.astype(float), pitch_um, offsets, t, normal, 150.0, 1500.0, 1.2)
        for index, width in enumerate(widths):
            profile = profiles[index][0]
            values[width].append(float(profile[profile >= 0.5 * profile.max()].mean()))
    mean = [float(np.mean(values[w])) for w in widths]
    return [m / mean[-1] for m in mean]


def main() -> None:
    base = oi.PRESETS[sys.argv[1]]
    lumens = [5.6, 20.0, 38.7, 60.0]
    um = 1000.0 * base.field_mm / base.export_pixels
    print(f"{'beam':>5s} {'smooth':>6s} {'B':>5s} | Mo 20  Mo 38.7 | cap fwhm steep peak | edge60 | Su 8:64 12:64 24:64")
    combos = [tuple(float(v) for v in a.split(",")) for a in sys.argv[2:]] or [(base.beam_fwhm_um, base.smooth_px, base.overlap_b)]
    for beam, smooth, b in combos:
        preset = oi.with_preset(base, beam_fwhm_um=beam, smooth_px=smooth, overlap_b=b)
        steep, half, peak, edge = ({d: [] for d in lumens} for _ in range(4))
        for angle in (10.0, 25.0, 40.0, 65.0):
            nodes, segments, meta, offsets, t, normal = ch.channel_network(lumens, 420.0, angle, preset.field_mm)
            scene = oi.Scene(nodes, segments, meta, preset)
            shot = oi.render(scene, seed=0, strengths=ch.QUIET, slabs=("superficial",))
            profiles = ch.mean_profiles(shot.linear["superficial"].astype(float), um, offsets, t, normal, 110.0, 1500.0, 1.5)
            for i, d in enumerate(lumens):
                steep[d].append(ch.steepest_width(profiles[i][0]))
                half[d].append(ch.half_width(profiles[i][0]))
                peak[d].append(profiles[i][0].max())
                edge[d].append(edge_width(profiles[i][0]))
        su = su_ratio(preset)
        print(
            f"{beam:5.1f} {smooth:6.2f} {b:5.2f} | {np.mean(steep[20.0]) - 20:5.1f} {np.mean(steep[38.7]) - 38.7:6.1f}  | {np.mean(half[5.6]):7.1f} {np.mean(steep[5.6]):5.1f} {np.mean(peak[5.6]):5.2f} | "
            f"{np.mean(edge[60.0]):5.1f}  | {su[0]:6.2f} {su[1]:5.2f} {su[2]:5.2f}"
        )


if __name__ == "__main__":
    main()
