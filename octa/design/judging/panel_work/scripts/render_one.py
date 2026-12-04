"""One network through one preset of the copied instrument prototype, slabs by bed label.

    python render_one.py NETWORK PRESET [saturated | redcell]

Reads ../plan.json (seed and centre per eye and preset) and writes ../renders/NETWORK__PRESET/
(or ../renders_saturated/ with every lumen saturated, the speeds of the network ignored; or
../renders_redcell/ with the speed of the red cells in place of the mean over the lumen:
speed x radius^2 / (radius - 0.9 um)^2, the rule of the units design; the instrument's
reference speed of 1.3 mm/s is a speed of red cells):
device-grid pictures and, for each, the slab before the export step (so that the instrument's
export can be repeated with another display scale), and render.json with every setting.

Pictures: superficial, deep_complex (the panel: beds 0-1 and beds 2-3, the preset's removal of
projections), deep_complex_no_removal; superficial_with_intermediate and deep_bed_alone (beds
0-2 and bed 3: side pictures); device_superficial and device_deep_complex (the preset's own
depth rule in the instrument's flat layers, for reference).
"""
import hashlib
import json
import resource
import sys
import time
from dataclasses import asdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parent
JUDGING = WORK.parent
sys.path.insert(0, str(JUDGING / "instrument"))
sys.path.insert(0, str(HERE))

import numpy as np
from PIL import Image

import interchange as ix
import octa_instrument as oi
import panel_render

DESIGN = JUDGING.parent
NETS = {
    "mesh2001": ("mesh", "2001", DESIGN / "mesh/networks/2001_fovea3"),
    "mesh57": ("mesh", "57", DESIGN / "mesh/networks/57_fovea3"),
    "units2001": ("units", "2001", DESIGN / "units/networks/2001_fovea3mm"),
    "units57": ("units", "57", DESIGN / "units/networks/57_fovea3mm"),
    "growth2001": ("growth", "2001", DESIGN / "growth/networks/2001_fovea3"),
    "growth57": ("growth", "57", DESIGN / "growth/networks/57_fovea3"),
    "standin2001": ("standin", "2001", DESIGN / "standin/eye2001_3mm"),
    "standin2003": ("standin", "2003", DESIGN / "standin/eye2003_3mm"),
}


def main() -> None:
    key, preset_name = sys.argv[1], sys.argv[2]
    mode = sys.argv[3] if len(sys.argv) > 3 else "as_given"
    if mode not in ("as_given", "saturated", "redcell"):
        raise SystemExit(f"unknown mode {mode}")
    saturated = mode == "saturated"
    design, eye, prefix = NETS[key]
    plan = json.loads((WORK / "plan.json").read_text())["simulated_fields"][f"{eye}|{preset_name}"]
    preset = oi.PRESETS[preset_name]
    out_dir = WORK / {"as_given": "renders", "saturated": "renders_saturated", "redcell": "renders_redcell"}[mode] / f"{key}__{preset_name}"
    out_dir.mkdir(parents=True, exist_ok=True)
    start = time.time()
    nodes, segments, meta = ix.load(prefix)
    checksum = {name: hashlib.md5(Path(f"{prefix}{name}").read_bytes()).hexdigest() for name in ("_nodes.parquet", "_segments.parquet")}
    if meta["field"]["centre"] != [0.0, 0.0] or meta["field"]["side"] != 3.0:
        raise ValueError(f"{key}: not a 3 mm field at the fovea: {meta['field']}")
    speed = segments["speed"].to_numpy(float)
    if np.nanmin(speed, initial=0.0) < 0:
        raise ValueError(f"{key}: negative speeds")
    if saturated:
        segments = segments.assign(speed=np.nan)
    if mode == "redcell":
        radius_um = 1000.0 * segments["radius"].to_numpy(float)
        column = np.maximum(radius_um - 0.9, 0.5)  # radius of the column of red cells
        segments = segments.assign(speed=speed * (radius_um / column) ** 2)
    centre = tuple(plan["centre_mm"])
    strengths = oi.Strengths()
    out = panel_render.render(nodes, segments, meta, preset, centre, plan["instrument_seed"], strengths)
    record = {
        "network": key,
        "design": design,
        "eye": eye,
        "prefix": str(prefix),
        "checksum_md5": checksum,
        "segments": int(len(segments)),
        "segments_without_speed_in_the_network": int(np.isnan(speed).sum()),
        "speeds": {"as_given": "as the network gives them (mean over the lumen)", "saturated": "ignored (every lumen saturated)",
                   "redcell": "speed of the red cells: speed x radius^2 / (radius - 0.9 um)^2"}[mode],
        "preset": preset_name,
        "instrument": str(JUDGING / "instrument/octa_instrument.py"),
        "instrument_md5": hashlib.md5((JUDGING / "instrument/octa_instrument.py").read_bytes()).hexdigest(),
        "instrument_seed": plan["instrument_seed"],
        "centre_mm": list(centre),
        "strengths": asdict(strengths),
        "pit_radii_mm": out["pit_radii_mm"],
        "slab_rule": "tissue by the preset's own slabs; vessel voxels (1 % lumen or more in beam and gate) by bed label; see scripts/panel_render.py",
        "preset_slabs": {name: [list(rule[0]), list(rule[1])] for name, rule in preset.slabs.items() if name in ("superficial", "deep_complex")},
        "length_mm_by_bed_and_group": out["length_mm_by_bed_and_group"],
        "diagnostics": out["diagnostics"],
        "events": out["events"],
        "pictures": {},
    }
    for name, picture in out["pictures"].items():
        Image.fromarray(picture).save(out_dir / f"{name}.png")
        np.save(out_dir / f"{name}_decorrelation.npy", np.asarray(out["decorrelation"][name], dtype=np.float64))
        record["pictures"][name] = {
            "shape": list(picture.shape),
            "mean": float(picture.mean()),
            "median": float(np.median(picture)),
            "p99": float(np.percentile(picture, 99)),
            "zero": float(np.mean(picture == 0)),
            "saturated": float(np.mean(picture == 255)),
        }
    record["seconds"] = time.time() - start
    record["peak_memory_mb"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
    (out_dir / "render.json").write_text(json.dumps(record, indent=1))
    d = out["diagnostics"]["panel"]
    p = record["pictures"]
    print(f"{key} {preset_name}{'' if mode == 'as_given' else ' ' + mode}: {record['seconds']:.0f} s, {record['peak_memory_mb']:.0f} MB, seed {plan['instrument_seed']}, centre {centre}, events {sum(len(e) for e in out['events'])}; "
          f"lumen seen in the wrong slab: lower beds {d['lumen_of_lower_beds_seen_in_upper_slab']:.3f}, upper beds {d['lumen_of_upper_beds_seen_in_lower_slab']:.3f}; "
          f"mean grey superficial {p['superficial']['mean']:.1f} deep {p['deep_complex']['mean']:.1f} | with intermediate {p['superficial_with_intermediate']['mean']:.1f} deep bed alone {p['deep_bed_alone']['mean']:.1f} | device rule {p['device_superficial']['mean']:.1f} {p['device_deep_complex']['mean']:.1f}", flush=True)


if __name__ == "__main__":
    main()
