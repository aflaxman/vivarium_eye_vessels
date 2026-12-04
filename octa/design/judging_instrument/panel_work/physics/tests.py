"""Bench tests of the instrument model against published numbers, and the tests of the interface.

    python tests.py OUT_DIR [test names]

Writes OUT_DIR/tests.json (one entry per test) and a few pictures for the sheets.
"""

from __future__ import annotations

import json
import resource
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
import pandas as pd
from PIL import Image
from scipy import ndimage

import channels
import labels
import measure
import octa_instrument as oi

SU_PUBLISHED = {8: 0.278, 12: 0.303, 24: 0.338, 32: 0.342, 64: 0.362}
MO_LUMENS = [3.6, 5.0, 6.5, 8.0, 10.0, 12.0, 14.0, 17.0, 20.0, 25.0, 30.0, 38.7]


def empty_network() -> tuple[pd.DataFrame, pd.DataFrame]:
    nodes = pd.DataFrame({"x": [90.0, 90.1], "y": [90.0, 90.1], "depth": [0.05, 0.05]})
    segments = pd.DataFrame({"a": [0], "b": [1], "radius": [0.003], "kind": [3], "bed": [1], "flow": [np.nan], "speed": [np.nan]})
    return nodes, segments


def test_su_phantom() -> dict:
    base = oi.ANGIOVUE_3MM
    out = {"published": {str(k): v / SU_PUBLISHED[64] for k, v in SU_PUBLISHED.items()}}
    for name, preset in (("scan across the channel", base), ("no scan blur", oi.replace(base, scan_duty=0.0))):
        values = channels.su_phantom(preset)
        out[name] = {str(int(k)): v / values[64.0] for k, v in values.items()}
    out["as the device (mean of the two)"] = {k: 0.5 * (out["scan across the channel"][k] + out["no scan blur"][k]) for k in out["no scan blur"]}
    steps = {}
    for step in (11.5, 17.4, 23.0):
        steps[str(step)] = channels.su_phantom(oi.replace(base, scan_duty=0.0), widths_um=(64,), step_um=step)[64.0]
    out["plateau_by_step"] = {k: v / steps["11.5"] for k, v in steps.items()}
    out["plateau_by_step_published"] = {"11.5": 1.0, "17.4": 0.33 / 0.37, "23.0": 0.31 / 0.37}
    return out


def test_widening(out_dir: Path) -> dict:
    out = {}
    for label, noisy in (("without noise", False), ("with noise", True)):
        rows = channels.widening(oi.ANGIOVUE_3MM, MO_LUMENS, noisy=noisy, slab="superficial")
        d = np.array([r["picture_derivative_um"] - r["lumen_um"] for r in rows])
        f = np.array([r["picture_fwhm_um"] - r["lumen_um"] for r in rows])
        out[label] = {
            "rows": rows,
            "derivative_rule_mean": float(np.nanmean(d)),
            "derivative_rule_sd": float(np.nanstd(d)),
            "half_height_mean": float(np.nanmean(f)),
            "smallest_apparent_derivative_um": float(np.nanmin([r["picture_derivative_um"] for r in rows])),
            "smallest_apparent_half_height_um": float(np.nanmin([r["picture_fwhm_um"] for r in rows])),
        }
    out["published"] = {"mean": 5.7, "sd": 3.2, "smallest_um": 11.0, "source": "Mo 2016, AngioVue 3 mm, lumens 3.6 to 38.7 um"}
    # the rule of Yao 2021 on the PLEX presets
    for name in ("plex_3mm", "plex_6mm"):
        rows = channels.widening(oi.PRESETS[name], [40.0, 50.0, 60.0, 50.0, 60.0, 70.0], depth_um=60.0)
        out[name + "_otsu_minus_lumen"] = {"values": [r["otsu_um"] - r["lumen_um"] for r in rows], "mean": float(np.mean([r["otsu_um"] - r["lumen_um"] for r in rows]))}
    out["published_yao"] = {"10 um sampling": 4.7, "18 um sampling": 4.2, "source": "Yao 2021, PLEX Elite, Otsu after bilinear upsampling"}
    # pictures for the sheet
    nodes, segments, xs = channels.parallel_vessels([6.0, 15.0, 40.0], 45.0, 3.0)
    for name in ("angiovue_3mm", "triton_3mm", "plex_3mm"):
        for tag, strengths in (("clean", oi.Strengths.clean()), ("noisy", oi.Strengths(motion=0.0, blink=0.0))):
            picture = oi.render(nodes, segments, oi.LayerModel(), oi.PRESETS[name], seed=5, strengths=strengths, slabs=("superficial",))["slabs"]["superficial"]["picture"]
            Image.fromarray(picture).save(out_dir / f"channels_{name}_{tag}.png")
    return out


def test_plateau() -> dict:
    out = {}
    for name in ("angiovue_3mm", "triton_3mm", "plex_3mm"):
        table = labels.response(oi.PRESETS[name], cache=Path(__file__).resolve().parent / f"response_{name}.json")
        out[name] = {"lumen_um": table["lumen_um"], "peak": table["peak"], "width_um": table["width_um"]}
    return out


def _pit_layers() -> oi.LayerModel:
    return oi.LayerModel(pit_radii_mm=(0.32, 0.42))


def test_background_law() -> dict:
    """Background of the maximum projection from ILM to IS/OS inside the avascular zone against
    signal strength (Gao 2016, AngioVue 6 x 6 mm, 304 x 304)."""
    preset = oi.replace(oi.ANGIOVUE_3MM, name="angiovue_6mm_304", field_mm=6.0, lines_per_volume=0.0, blink_rate=0.0)
    nodes, segments = empty_network()
    rows = []
    for offset in (-300.0, -150.0, -75.0, 0.0, 75.0, 150.0):
        strengths = oi.Strengths(signal_offset=offset, motion=0.0, blink=0.0)
        out = oi.render(nodes, segments, _pit_layers(), preset, seed=7, strengths=strengths, slabs=("retina",), outer=True)
        d = ndimage.gaussian_filter(out["slabs"]["retina"]["decorrelation"], preset.export_smooth_px)
        yy, xx = np.mgrid[:304, :304]
        disc = (yy - 151.5) ** 2 + (xx - 151.5) ** 2 <= (300.0 / (6000 / 304)) ** 2
        s = oi.S_REFERENCE + offset
        rows.append({"S": s, "mean": float(d[disc].mean()), "sd": float(d[disc].std()), "gao_mean": 5.60e-5 * s - 0.0391, "gao_sd": 5.58e-6 * s + 0.00215})
    reference = next(r for r in rows if r["S"] == oi.S_REFERENCE)
    for r in rows:
        r["mean_rel"] = r["mean"] / reference["mean"]
        r["gao_mean_rel"] = r["gao_mean"] / reference["gao_mean"]
        r["sd_over_mean"] = r["sd"] / r["mean"]
        r["gao_sd_over_mean"] = r["gao_sd"] / r["gao_mean"]
    return {"rows": rows, "unit": "model: vessel plateau = 1, after the smoothing of the export; Gao: decorrelation"}


def test_empty_slab(out_dir: Path) -> dict:
    nodes, segments = empty_network()
    out = {}
    for name in ("angiovue_3mm", "triton_3mm", "plex_3mm"):
        preset = oi.PRESETS[name]
        result = oi.render(nodes, segments, oi.LayerModel(), preset, seed=3, strengths=oi.Strengths(motion=0.0, blink=0.0), slabs=("superficial", "deep_complex"))
        entry = {}
        for slab in ("superficial", "deep_complex"):
            picture = result["slabs"][slab]["picture"].astype(float)
            um = 1000.0 * preset.field_mm / preset.export_px
            ridges = measure.ridge_profiles(picture, um, floor=float(picture.mean()), plateau=255.0)
            lines = measure.line_events(picture)
            entry[slab] = {
                "grey_mean": float(picture.mean()),
                "grey_sd": float(picture.std()),
                "grey_max": float(picture.max()),
                "ridges_found": len(ridges),
                "line_events": lines["rows"]["bright"] + lines["rows"]["dark"] + lines["cols"]["bright"] + lines["cols"]["dark"],
                "signal_max": float(result["slabs"][slab]["signal"].max()),
            }
            if slab == "superficial":
                Image.fromarray(result["slabs"][slab]["picture"]).save(out_dir / f"empty_{name}.png")
        out[name] = entry
    return out


def test_clean_field() -> dict:
    import interchange as ix
    import measure_render

    nodes, segments, meta = ix.load(measure_render.STANDIN / "eye2001_3mm")
    layers = measure_render.standin_layers(meta)
    out = {}
    for name in ("angiovue_3mm", "triton_3mm", "plex_3mm"):
        preset = oi.PRESETS[name]
        result = oi.render(nodes, segments, layers, preset, seed=1, strengths=oi.Strengths.clean())
        entry = {}
        for slab in ("superficial", "deep_complex"):
            picture = result["slabs"][slab]
            expected = oi.export(picture["signal"], preset)
            lab = labels.make(result, layers, preset, slab, meta=meta, table=labels.response(preset, cache=Path(__file__).resolve().parent / f"response_{name}.json"))
            lines = measure.line_events(picture["picture"].astype(float))
            core = measure.avascular_core(picture["picture"].astype(float), 1000.0 * preset.field_mm / preset.export_px)
            entry[slab] = {
                "picture_equals_noise_free_signal": bool(np.array_equal(picture["picture"], expected)),
                "largest_difference_grey": int(np.abs(picture["picture"].astype(int) - expected.astype(int)).max()),
                "line_events": lines["rows"]["bright"] + lines["rows"]["dark"] + lines["cols"]["bright"] + lines["cols"]["dark"],
                "background_grey_in_zone": float(picture["picture"][core["mask"]].mean()),
                "label_replica_pixels": int(lab["replica"].sum()),
                "label_motion_pixels": int((lab["motion_lines"] > 0).sum()),
                "label_blink_pixels": int(lab["blink"].sum()),
                "events": sum(len(e) for e in lab["events"]),
            }
        out[name] = entry
    return out


def test_determinism() -> dict:
    import interchange as ix
    import measure_render

    nodes, segments, meta = ix.load(measure_render.STANDIN / "eye2001_3mm")
    layers = measure_render.standin_layers(meta)
    before = (nodes.copy(), segments.copy())
    preset = oi.ANGIOVUE_3MM
    a = oi.render(nodes, segments, layers, preset, seed=11)
    b = oi.render(nodes, segments, layers, preset, seed=11)
    c = oi.render(nodes, segments, layers, preset, seed=12)
    same = all(np.array_equal(a["slabs"][s]["picture"], b["slabs"][s]["picture"]) for s in a["slabs"])
    differ = any(not np.array_equal(a["slabs"][s]["picture"], c["slabs"][s]["picture"]) for s in a["slabs"])
    return {
        "same_seed_same_pictures": bool(same),
        "other_seed_other_pictures": bool(differ),
        "network_unchanged": bool(before[0].equals(nodes) and before[1].equals(segments)),
    }


COST_SCRIPT = """
import sys, time, resource, json
sys.path.insert(0, {proto!r})
import interchange as ix, labels, measure_render, octa_instrument as oi
from pathlib import Path
preset = oi.PRESETS[{name!r}]
eye = {eye!r}
nodes, segments, meta = ix.load(measure_render.STANDIN / eye)
layers = measure_render.standin_layers(meta)
table = labels.response(preset, cache=Path({proto!r}) / ("response_" + preset.name + ".json"))
def peak_mb():
    # high-water mark of this process (ru_maxrss carries the parent's over fork and exec)
    for line in open("/proc/self/status"):
        if line.startswith("VmHWM"):
            return float(line.split()[1]) / 1024
base = peak_mb()
t = time.time()
out = oi.render(nodes, segments, layers, preset, seed=1)
render = time.time() - t
t = time.time()
for slab in out["slabs"]:
    labels.make(out, layers, preset, slab, meta=meta, table=table)
label = time.time() - t
print(json.dumps({{"render_seconds": render, "label_seconds": label, "pictures": sum(2 if "picture_no_removal" in e else 1 for e in out["slabs"].values()),
                  "peak_rss_mb": peak_mb(), "rss_before_render_mb": base,
                  "segments": int(len(out["net"]["radius"]))}}))
"""


def test_cost() -> dict:
    proto = str(Path(__file__).resolve().parent)
    out = {}
    for name, eye in (("angiovue_3mm", "eye2001_3mm"), ("triton_3mm", "eye2001_3mm"), ("plex_3mm", "eye2001_3mm"), ("angiovue_6mm_hd", "eye2001_6mm"), ("triton_6mm", "eye2001_6mm"), ("plex_6mm", "eye2001_6mm")):
        done = subprocess.run([sys.executable, "-c", COST_SCRIPT.format(proto=proto, name=name, eye=eye)], capture_output=True, text=True)
        if done.returncode:
            out[name] = {"error": done.stderr[-400:]}
        else:
            out[name] = json.loads(done.stdout.strip().splitlines()[-1])
    return out


TESTS = {
    "su_phantom": lambda d: test_su_phantom(),
    "widening": test_widening,
    "plateau": lambda d: test_plateau(),
    "background_law": lambda d: test_background_law(),
    "empty_slab": test_empty_slab,
    "clean_field": lambda d: test_clean_field(),
    "determinism": lambda d: test_determinism(),
    "cost": lambda d: test_cost(),
}


def main() -> None:
    out_dir = Path(sys.argv[1])
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / "tests.json"
    results = json.loads(path.read_text()) if path.exists() else {}
    for name in sys.argv[2:] or list(TESTS):
        start = time.time()
        results[name] = TESTS[name](out_dir)
        print(f"{name}: {time.time() - start:.0f} s", flush=True)
        path.write_text(json.dumps(results, indent=1, default=float))


if __name__ == "__main__":
    main()
