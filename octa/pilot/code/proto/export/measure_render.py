"""The matched measurements on renderings of one preset.

    python -I measure_render.py PRESET OUT.json [N_SEEDS] [N_LINE_SEEDS]

1 every measurement of analysis.py on N_SEEDS acquisitions of each stand-in eye (default strengths:
  the median scan of the preset with its own motion), grouped as the real pictures are;
2 line statistics of the superficial slab over N_LINE_SEEDS acquisitions drawn with randomise.draw
  (motion as it differs between scans), and the same counts on the real pictures of the device;
3 width at half height across vessels whose lumen is known (rendered pictures only).
"""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np

import analysis as an
import fit_show
import fitlib
import instrument as oi
import randomise
import realdata as rd
import summarise
import truthwidths

STEPS = (10, 15, 20, 30, 45, 60, 90, 130)


def line_record(img: np.ndarray, valid: np.ndarray) -> dict:
    stats = an.line_statistics(img, valid)
    out = {}
    for name, axis in (("rows", 1), ("columns", 0)):
        difference, _ = an.line_scores(img, axis, 2, valid)
        out[name] = {**{k: stats[name][k] for k in ("bright", "dark", "jitter", "pairs_below_0.4", "lines_below_0.4", "bright_step", "bright_width")}, "steps": [int((difference > s).sum()) for s in STEPS]}
    return out


def line_summary(records: list[dict]) -> dict:
    out = {"n": len(records)}
    for name in ("rows", "columns"):
        bright = np.array([r[name]["bright"] for r in records], float)
        steps = np.array([r[name]["steps"] for r in records], float)
        out[name] = {
            "bright_per_picture": float(bright.mean()),
            "pictures_with_bright": float((bright > 0).mean()),
            "bright_variance": float(bright.var()),
            "bright_step_median": float(np.median([r[name]["bright_step"] for r in records if r[name]["bright"] > 0])) if (bright > 0).any() else 0.0,
            "bright_width": float(np.mean([r[name]["bright_width"] for r in records if r[name]["bright"] > 0])) if (bright > 0).any() else 0.0,
            "dark_per_picture": float(np.mean([r[name]["dark"] for r in records])),
            "jitter_median": float(np.median([r[name]["jitter"] for r in records])),
            "pairs_below_0.4": float(np.mean([r[name]["pairs_below_0.4"] for r in records])),
            "lines_below_0.4": float(np.mean([r[name]["lines_below_0.4"] for r in records])),
            "steps_above": {str(s): float(v) for s, v in zip(STEPS, steps.mean(axis=0))},
        }
    return out


def main() -> None:
    name, out_path = sys.argv[1], Path(sys.argv[2])
    n_seeds = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    n_lines = int(sys.argv[4]) if len(sys.argv) > 4 else 30
    preset = oi.PRESETS[name]
    eyes = ("eye2001_6mm",) if preset.field_mm > 4 else ("eye2001_3mm", "eye2003_3mm")
    started = time.time()
    data = fitlib.records(preset, eyes=eyes, seeds=tuple(range(1, n_seeds + 1)), slabs=("superficial", "deep", "deep_raw", "all"), widths=True)
    out = {"preset": name, "eyes": eyes, "seeds": n_seeds, "summary": summarise.summarise(data)}
    print(name, "measured", f"{time.time() - started:.0f} s", flush=True)

    # lines: acquisitions that differ as scans differ
    rendered = {"superficial": [], "deep": []}
    um = 1000.0 * preset.field_mm / preset.export_pixels
    for eye in eyes:
        scene = fitlib.scene_for(eye, preset)
        for seed in range(100, 100 + n_lines):
            shot = oi.render(scene, seed=seed, strengths=randomise.draw(preset, seed), slabs=("superficial", "deep"))
            valid = an.icon_mask(shot.images["superficial"].shape, preset.device, False)
            for slab in rendered:
                rendered[slab].append(line_record(shot.images[slab].astype(np.float32), valid))
    out["lines_rendered"] = {slab: line_summary(records) for slab, records in rendered.items()}
    real_lines = {}
    wanted = {slab: key for slab, key in fit_show.REAL[name].items()}
    for e in rd.everything():
        for slab, key in wanted.items():
            if f"{e.device}/{e.field}/{e.slab}/{e.dataset}" == key:
                img = rd.read(e).astype(np.float32)
                valid = an.icon_mask(img.shape, e.device, e.dataset in ("ut_fsocta", "edmond", "rose1"))
                real_lines.setdefault(slab, []).append(line_record(img, valid))
    out["lines_real"] = {slab: {"group": wanted[slab], **line_summary(records)} for slab, records in real_lines.items()}
    print(name, "lines", f"{time.time() - started:.0f} s", flush=True)

    # vessels of known lumen
    known = {}
    for eye in eyes:
        scene = fitlib.scene_for(eye, preset)
        for seed in (1, 2):
            shot = oi.render(scene, seed=seed, slabs=("superficial",))
            known[f"{eye}/{seed}"] = truthwidths.known_lumen_widths(scene, shot, "superficial")
    bins = sorted({b for k in known.values() for b in k["bins"]}, key=lambda b: float(b.split("-")[0]))
    out["known_lumen"] = {
        b: {field: float(np.median([k["bins"][b][field] for k in known.values() if b in k["bins"]])) for field in ("lumen_um", "fwhm_um", "steepest_um", "widening_fwhm_um", "widening_steepest_um", "peak_over_V")}
        | {"n": int(sum(k["bins"][b]["n"] for k in known.values() if b in k["bins"]))}
        for b in bins
    }
    out_path.write_text(json.dumps(out, indent=1, default=float))
    print(name, "done", f"{time.time() - started:.0f} s")


if __name__ == "__main__":
    main()
