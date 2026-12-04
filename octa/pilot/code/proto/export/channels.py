"""Straight channels of known lumen: the tests of the instrument against published numbers.

    python -I channels.py OUT.json

1 Mo 2016 (AngioVue 3 mm, against adaptive-optics fluorescein angiography): width between the
  steepest points of the mean cross-section of segments about 100 um long, minus the lumen:
  +5.7 um (SD 3.2), no relation to calibre from 3.6 to 38.7 um; smallest width 11 um.
2 Yao 2021 (PLEX Elite, against adaptive optics): bilinear upsampling to 0.8 um, Otsu, width:
  +4.7 um at 10 um sampling (below 45 um +4.7, above +4.6); at 18 um sampling +6.1 and +2.7.
3 Su 2016 (AngioVue on a chip, steps of 11.5 um): mean of the pixels above half maximum across
  channels 8, 12, 24, 32, 64 um wide and 17 um deep: 0.278, 0.303, 0.338, 0.342, 0.362.
4 Gao 2016: background of the avascular zone against signal strength; noise threshold.
5 a slab without vessels; 6 a field without artifacts; 7 the same seed gives the same picture.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
import pandas as pd
from scipy import ndimage as ndi
from skimage.filters import threshold_otsu

import analysis as an
import instrument as oi
import labels as lb

QUIET = oi.QUIET


def channel_network(diameters_um: list[float], spacing_um: float, angle_deg: float, side_mm: float, depth_mm: float = 0.045):
    """Parallel straight channels through the field, as a network in the exchange format."""
    angle = np.deg2rad(angle_deg)
    t = np.array([np.cos(angle), np.sin(angle)])
    normal = np.array([-t[1], t[0]])
    offsets = (np.arange(len(diameters_um)) - (len(diameters_um) - 1) / 2) * spacing_um / 1000.0
    rows, seg = [], []
    for i, (diameter, offset) in enumerate(zip(diameters_um, offsets)):
        a = offset * normal - t * side_mm
        b = offset * normal + t * side_mm
        rows += [(a[0], a[1], depth_mm), (b[0], b[1], depth_mm)]
        seg.append((2 * i, 2 * i + 1, diameter / 2000.0, 1, 1, np.nan, np.nan))
    nodes = pd.DataFrame(rows, columns=["x", "y", "depth"])
    nodes.index.name = "node"
    segments = pd.DataFrame(seg, columns=["a", "b", "radius", "kind", "bed", "flow", "speed"])
    meta = {"field": {"centre": [0.0, 0.0], "side": side_mm, "margin": 0.4}, "anat": {"fovea": [100.0, 100.0]}, "avascular_zone_outline_deg_mm": []}
    return nodes, segments, meta, offsets, t, normal


def mean_profiles(img: np.ndarray, um: float, offsets_mm: np.ndarray, t: np.ndarray, normal: np.ndarray, reach_um: float, piece_um: float, span_mm: float):
    """Mean cross-sections of every channel in pieces of piece_um along it: {channel: [profiles]} (1 um samples)."""
    n = img.shape[0]
    coefficients = an.spline(img)
    s = np.arange(-reach_um, reach_um + 0.5, 1.0) / 1000.0
    along = np.arange(-span_mm / 2, span_mm / 2, um / 1000.0)
    per_piece = min(len(along), max(1, int(round(piece_um / um))))
    out = {}
    for index, offset in enumerate(offsets_mm):
        x = offset * normal[0] + along[:, None] * t[0] + s[None, :] * normal[0]
        y = offset * normal[1] + along[:, None] * t[1] + s[None, :] * normal[1]
        cols = (x + n * um / 2000.0) / (um / 1000.0) - 0.5
        rows = (n * um / 2000.0 - y) / (um / 1000.0) - 0.5
        profiles = ndi.map_coordinates(coefficients, [rows, cols], order=3, mode="nearest", prefilter=False)
        out[index] = [profiles[k : k + per_piece].mean(axis=0) for k in range(0, len(along) - per_piece + 1, per_piece)]
    return out


def steepest_width(profile: np.ndarray, limit_um: float | None = None) -> float:
    """Distance (um, 1 um samples) between the steepest rise and the steepest fall of a cross-section,
    looked for within limit_um of its centre."""
    slope = np.gradient(ndi.gaussian_filter1d(profile, 1.5))
    mid = len(profile) // 2
    lo, hi = (0, len(profile)) if limit_um is None else (max(0, mid - int(limit_um)), min(len(profile), mid + int(limit_um) + 1))
    return float((mid + np.argmin(slope[mid:hi])) - (lo + np.argmax(slope[lo:mid])))


def half_width(profile: np.ndarray) -> float:
    smooth = ndi.gaussian_filter1d(profile, 1.0)
    base = 0.5 * (smooth[:5].mean() + smooth[-5:].mean())
    above = np.nonzero(smooth >= 0.5 * (smooth.max() + base))[0]
    return float(above[-1] - above[0] + 1) if above.size else float("nan")


def seen(profile: np.ndarray, lumen_um: float = 0.0) -> bool:
    """A segment can be measured where its cross-section peaks over the lumen (6 um beside it at most)
    and stands four robust spreads above its flanks."""
    smooth = ndi.gaussian_filter1d(profile, 1.5)
    mid = len(profile) // 2
    window = smooth[mid - 40 : mid + 41]
    flanks = np.concatenate([profile[: mid - 45], profile[mid + 46 :]])
    spread = 1.4826 * np.median(np.abs(flanks - np.median(flanks))) + 1e-6
    return bool(abs(int(np.argmax(window)) - 40) <= 6 + lumen_um / 2 and window.max() - np.median(flanks) > 4.0 * spread)


def test_mo(preset: oi.Preset, angles=(10.0, 25.0, 40.0, 65.0), noisy_seeds=(1, 2, 3)) -> dict:
    lumens = [3.6, 5.0, 7.0, 10.0, 14.2, 20.0, 27.0, 38.7]
    clean, noisy, tried, half = {d: [] for d in lumens}, {d: [] for d in lumens}, {d: 0 for d in lumens}, {d: [] for d in lumens}
    profiles_out = {}
    um = 1000.0 * preset.field_mm / preset.export_pixels
    for angle in angles:
        nodes, segments, meta, offsets, t, normal = channel_network(lumens, 260.0, angle, preset.field_mm)
        scene = oi.Scene(nodes, segments, meta, preset)
        shot = oi.render(scene, seed=0, strengths=QUIET, slabs=("superficial",))
        profiles = mean_profiles(shot.linear["superficial"].astype(float), um, offsets, t, normal, 110.0, 1500.0, 1.5)
        for index, lumen in enumerate(lumens):
            clean[lumen].append(steepest_width(profiles[index][0], lumen / 2 + 25) - lumen)
            half[lumen].append(half_width(profiles[index][0]) - lumen)
            if angle == angles[1]:
                profiles_out[str(lumen)] = [round(float(v), 4) for v in profiles[index][0][60:161]]
        for seed in noisy_seeds:
            shot = oi.render(scene, seed=seed, strengths={"motion": 0.0}, slabs=("superficial",))
            profiles = mean_profiles(shot.images["superficial"].astype(float), um, offsets, t, normal, 110.0, 100.0, 1.5)
            for index, lumen in enumerate(lumens):
                tried[lumen] += len(profiles[index])
                noisy[lumen] += [steepest_width(p, lumen / 2 + 25) - lumen for p in profiles[index] if seen(p, lumen)]
    out = {
        "lumen_um": lumens,
        "widening_clean_um": [float(np.mean(clean[d])) for d in lumens],
        "widening_half_height_clean_um": [float(np.mean(half[d])) for d in lumens],
        "widening_segments_mean_um": [float(np.mean(noisy[d])) if noisy[d] else None for d in lumens],
        "widening_segments_sd_um": [float(np.std(noisy[d])) if noisy[d] else None for d in lumens],
        "segments_seen_share": [len(noisy[d]) / max(tried[d], 1) for d in lumens],
        "clean_profiles_25deg_from_minus50um": profiles_out,
    }
    wide = [d for d in lumens if d >= 14.0]
    every = np.concatenate([noisy[d] for d in lumens if noisy[d]])
    widths = np.concatenate([np.array(noisy[d]) + d for d in lumens if noisy[d]])
    out.update(
        {
            "segments_all_mean_um": float(every.mean()),
            "segments_all_sd_um": float(every.std()),
            "segments_from_14um_mean_um": float(np.concatenate([noisy[d] for d in wide]).mean()),
            "segments_from_14um_sd_um": float(np.concatenate([noisy[d] for d in wide]).std()),
            "clean_from_14um_mean_um": float(np.mean([np.mean(clean[d]) for d in wide])),
            "clean_below_14um_mean_um": float(np.mean([np.mean(clean[d]) for d in lumens if d < 14.0])),
            "smallest_segment_width_um": float(widths.min()),
            "segment_width_p05_um": float(np.percentile(widths, 5)),
            "smallest_clean_width_um": float(min(np.mean(clean[d]) + d for d in lumens)),
            "published": {"mean": 5.7, "sd": 3.2, "smallest": 11.0, "source": "Mo 2016"},
        }
    )
    return out


def test_yao(preset: oi.Preset, angles=(15.0, 35.0, 60.0)) -> dict:
    lumens = [30.0, 37.7, 45.0, 60.8, 80.0]
    um = 1000.0 * preset.field_mm / preset.export_pixels
    result = {d: [] for d in lumens}
    for angle in angles:
        nodes, segments, meta, offsets, t, normal = channel_network(lumens, 450.0, angle, preset.field_mm)
        scene = oi.Scene(nodes, segments, meta, preset)
        for seed in (1, 2):
            shot = oi.render(scene, seed=seed, strengths={"motion": 0.0}, slabs=("superficial",))
            up = ndi.zoom(shot.images["superficial"].astype(float), um / 0.8, order=1)
            binary = up > threshold_otsu(up)
            n = up.shape[0]
            along = np.arange(-0.6, 0.6, 0.02)
            s = np.arange(-150, 150.5, 0.8) / 1000.0
            for index, lumen in enumerate(lumens):
                x = offsets[index] * normal[0] + along[:, None] * t[0] + s[None, :] * normal[0]
                y = offsets[index] * normal[1] + along[:, None] * t[1] + s[None, :] * normal[1]
                cols = np.clip(np.round((x + preset.field_mm / 2) / 0.0008 - 0.5).astype(int), 0, n - 1)
                rows = np.clip(np.round((preset.field_mm / 2 - y) / 0.0008 - 0.5).astype(int), 0, n - 1)
                inside = binary[rows, cols]
                mid = inside.shape[1] // 2
                widths = []
                for line in inside:
                    if not line[mid]:
                        continue
                    left = mid - np.argmin(line[mid::-1]) if not line[: mid + 1].all() else 0
                    right = mid + np.argmin(line[mid:]) if not line[mid:].all() else len(line)
                    widths.append((right - left - 1) * 0.8)
                result[lumen].append(float(np.mean(widths)) - lumen if widths else float("nan"))
    out = {"lumen_um": lumens, "widening_um": [float(np.nanmean(result[d])) for d in lumens], "sampling_um": um}
    out["below_45_um"] = float(np.nanmean([np.nanmean(result[d]) for d in lumens if d < 45]))
    out["from_45_um"] = float(np.nanmean([np.nanmean(result[d]) for d in lumens if d >= 45]))
    return out


def test_yao_in_an_eye(preset: oi.Preset, eyes=("eye2001_3mm", "eye2003_3mm")) -> dict:
    """The same rule on the large vessels of the stand-in eyes, where Otsu's threshold has capillaries
    and background to divide as in a real picture (in a field of channels alone it sits lower)."""
    import standin
    import raster

    um = 1000.0 * preset.field_mm / preset.export_pixels
    rows = []
    for eye in eyes:
        nodes, segments, meta = standin.load(eye)
        scene = oi.Scene(nodes, segments, meta, preset)
        seg = scene.segments
        for seed in (1, 2):
            shot = oi.render(scene, seed=seed, strengths={"motion": 0.0}, slabs=("superficial",))
            up = ndi.zoom(shot.images["superficial"].astype(float), um / 0.8, order=1)
            binary = up > threshold_otsu(up)
            n = up.shape[0]
            length = np.hypot(seg.xb - seg.xa, seg.yb - seg.ya)
            xm, ym = 0.5 * (seg.xa + seg.xb), 0.5 * (seg.ya + seg.yb)
            inside = (np.abs(xm - scene.grid.centre[0]) < preset.field_mm / 2 - 0.2) & (np.abs(ym - scene.grid.centre[1]) < preset.field_mm / 2 - 0.2)
            for i in np.nonzero((seg.kind != raster.CAPILLARY) & (seg.radius >= 0.0125) & (length > 0.03) & inside & (scene.layer_model.slab_of(seg.depth) == 0))[0]:
                nx, ny = -(seg.yb[i] - seg.ya[i]) / length[i], (seg.xb[i] - seg.xa[i]) / length[i]
                s = np.arange(-120, 120.5, 0.8) / 1000.0
                cols = np.clip(np.round((xm[i] + s * nx - (scene.grid.centre[0] - preset.field_mm / 2)) / 0.0008 - 0.5).astype(int), 0, n - 1)
                rws = np.clip(np.round(((scene.grid.centre[1] + preset.field_mm / 2) - (ym[i] + s * ny)) / 0.0008 - 0.5).astype(int), 0, n - 1)
                line = binary[rws, cols]
                mid = len(line) // 2
                if not line[mid] or line.all():
                    continue
                left = mid - np.argmin(line[mid::-1]) if not line[: mid + 1].all() else 0
                right = mid + np.argmin(line[mid:]) if not line[mid:].all() else len(line)
                width = (right - left - 1) * 0.8
                if width < 4000.0 * seg.radius[i]:  # a neighbour merged into the run: not this vessel alone
                    rows.append((2000.0 * seg.radius[i], width - 2000.0 * seg.radius[i]))
    table = np.array(rows)
    return {
        "n": int(len(table)),
        "lumen_um_range": [float(table[:, 0].min()), float(table[:, 0].max())],
        "widening_median_um": float(np.median(table[:, 1])),
        "widening_q25_q75_um": [float(np.percentile(table[:, 1], 25)), float(np.percentile(table[:, 1], 75))],
        "below_45_um": float(np.median(table[table[:, 0] < 45, 1])),
        "from_45_um": float(np.median(table[table[:, 0] >= 45, 1])) if (table[:, 0] >= 45).sum() >= 5 else None,
    }


def test_su(preset: oi.Preset, pitch_um: float = 11.5) -> dict:
    """Plateau against channel width. The chip has no eye: once without the blur of the living eye
    (smoothing 0), once with the preset as it is."""
    widths = [8.0, 12.0, 24.0, 32.0, 64.0]
    published = [0.278, 0.303, 0.338, 0.342, 0.362]
    out = {"width_um": widths, "published": published, "published_ratio_to_64": [p / published[-1] for p in published]}
    pixels = int(round(3500.0 / pitch_um))
    field = pixels * pitch_um / 1000.0
    for name, smooth in (("chip", 0.0), ("with_blur_of_the_eye", preset.smooth_px)):
        p = oi.with_preset(preset, field_mm=field, pixels=pixels, export_pixels=pixels, smooth_px=smooth)
        values, peaks = {w: [] for w in widths}, {w: [] for w in widths}
        for angle in (0.0, 90.0, 30.0, 60.0):
            nodes, segments, meta, offsets, t, normal = channel_network(widths, 420.0, angle, field)
            scene = oi.Scene(nodes, segments, meta, p)
            linear = oi.render(scene, seed=0, strengths=QUIET, slabs=("superficial",)).linear["superficial"]
            profiles = mean_profiles(linear.astype(float), pitch_um, offsets, t, normal, 150.0, 1500.0, 1.2)
            for index, width in enumerate(widths):
                profile = profiles[index][0]
                values[width].append(float(profile[profile >= 0.5 * profile.max()].mean()))
                peaks[width].append(float(profile.max()))
        mean = [float(np.mean(values[w])) for w in widths]
        out[name] = {"value": mean, "ratio_to_64": [m / mean[-1] for m in mean], "peak": [float(np.mean(peaks[w])) for w in widths]}
    return out


def empty_scene(preset: oi.Preset) -> oi.Scene:
    nodes, segments, meta, *_ = channel_network([], 100.0, 0.0, preset.field_mm)
    meta["anat"]["fovea"] = [0.0, 0.0]
    meta["avascular_zone_outline_deg_mm"] = [[a, 5.0] for a in range(0, 360, 30)]  # the whole field is pit
    return oi.Scene(nodes, segments, meta, preset)


def test_background(preset: oi.Preset) -> dict:
    """A slab without vessels at three signal strengths: mean, SD, 97.5th percentile (plateau of a wide vessel = 1)."""
    scene = empty_scene(preset)
    out = {"gao_2016": {"S": [900, 1067, 1220], "mean": [0.0113, 0.0207, 0.0292], "sd": [0.0072, 0.0081, 0.0090], "p97.5_all_scans": 0.0347, "plateau_su_2016": 0.37}}
    for slab in oi.SLABS:
        rows = []
        for s in (900, 1067, 1220):
            signal = (s - 1067) / 800.0
            shot = oi.render(scene, seed=3, strengths={"motion": 0.0, "signal": signal}, slabs=(slab,))
            v = shot.linear[slab]
            rows.append({"S": s, "mean": float(v.mean()), "sd": float(v.std()), "p97.5": float(np.percentile(v, 97.5)), "share_0": float((v <= 0).mean()), "threshold": lb.visibility_threshold(preset, slab, signal), "grey_mean": float(shot.images[slab].mean()), "grey_max": int(shot.images[slab].max())})
        out[slab] = rows
    return out


def test_empty(preset: oi.Preset) -> dict:
    """A slab without vessels: every label is empty and the picture is the background alone."""
    scene = empty_scene(preset)
    shot = oi.render(scene, seed=3, strengths={"motion": 0.0})
    labels = lb.labels(scene, shot, fine=False)
    names = [f"{kind}_{slab}" for kind in ("lumen", "visible", "centreline") for slab in oi.SLABS] + ["policy_octa500_large", "policy_rose", "policy_rose_deep", "policy_giarratano", "replica", "replica_left", "calibre"]
    quiet = oi.render(scene, seed=3, strengths=QUIET)
    return {
        "labels_empty": bool(all(not np.asarray(labels[n]).any() for n in names)),
        "zone_share_of_the_field": float(labels["zone_superficial"].mean()),
        "quiet_picture_is_black": bool(all(int(img.max()) == 0 for img in quiet.images.values())),
        "picture_grey_mean": {slab: float(img.mean()) for slab, img in shot.images.items()},
    }


def test_clean(preset: oi.Preset) -> dict:
    """A field without artifacts and noise equals the display of the noise-free signal; seeds repeat."""
    nodes, segments, meta, *_ = channel_network([8.0, 20.0, 50.0], 300.0, 20.0, preset.field_mm)
    scene = oi.Scene(nodes, segments, meta, preset)
    quiet = oi.render(scene, seed=5, strengths=QUIET)
    expected = oi.export(quiet.clean["superficial"], preset, "superficial")
    first, again, other = oi.render(scene, seed=7), oi.render(scene, seed=7), oi.render(scene, seed=8)
    return {
        "quiet_equals_display_of_clean": bool(np.array_equal(quiet.images["superficial"], expected)),
        "same_seed_same_picture": bool(all(np.array_equal(first.images[k], again.images[k]) for k in first.images)),
        "other_seed_other_picture": bool(not np.array_equal(first.images["superficial"], other.images["superficial"])),
        "quiet_has_no_artifact": bool(not quiet.parts["white_lines"].any() and not quiet.parts["blink"].any() and float(quiet.parts["displacement_um"].max()) == 0.0 and not quiet.parts["row_raise"].any()),
        "plateau_of_the_widest_channel": float(quiet.linear["superficial"].max()),
    }


def main() -> None:
    three = {name: preset for name, preset in oi.PRESETS.items() if preset.field_mm == 3.0}
    out = {
        "mo_2016": {name: test_mo(preset) for name, preset in three.items()},
        "su_2016_angiovue": test_su(oi.PRESETS["angiovue_3mm"]),
        "yao_2021_plex_10um": test_yao(oi.PRESETS["plex_3mm"]),
        "yao_2021_plex_18um": test_yao(oi.with_preset(oi.PRESETS["plex_3mm"], field_mm=9.0, pixels=500, export_pixels=500)),
        "yao_2021_plex_in_an_eye": test_yao_in_an_eye(oi.PRESETS["plex_3mm"]),
        "background_angiovue": test_background(oi.PRESETS["angiovue_3mm"]),
        "empty_slab": {name: test_empty(preset) for name, preset in three.items()},
        "clean_field": {name: test_clean(preset) for name, preset in oi.PRESETS.items()},
    }
    Path(sys.argv[1]).write_text(json.dumps(out, indent=1))
    print("wrote", sys.argv[1])


if __name__ == "__main__":
    main()
