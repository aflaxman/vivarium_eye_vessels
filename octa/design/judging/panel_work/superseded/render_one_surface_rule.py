"""One network through one preset of the copied instrument prototype, slabs by bed label.

    python render_one.py NETWORK PRESET

Reads ../plan.json (seed and centre per eye and preset), writes ../renders/NETWORK__PRESET/:
the device-grid pictures of the two slabs of the panel (superficial; deep_complex with the
preset's removal of projections, and without it for reference), two side pictures that are not
in the panel (the intermediate bed in the superficial slab; the deep bed alone), and
render.json with every setting.  The network tables are read and not changed.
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
import panel_slabs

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
    design, eye, prefix = NETS[key]
    plan = json.loads((WORK / "plan.json").read_text())["simulated_fields"][f"{eye}|{preset_name}"]
    preset = oi.PRESETS[preset_name]
    out_dir = WORK / "renders" / f"{key}__{preset_name}"
    out_dir.mkdir(parents=True, exist_ok=True)
    start = time.time()
    nodes, segments, meta = ix.load(prefix)
    checksum = {name: hashlib.md5(Path(f"{prefix}{name}").read_bytes()).hexdigest() for name in ("_nodes.parquet", "_segments.parquet")}
    if meta["field"]["centre"] != [0.0, 0.0] or meta["field"]["side"] != 3.0:
        raise ValueError(f"{key}: not a 3 mm field at the fovea: {meta['field']}")
    speed = segments["speed"].to_numpy(float)
    if np.nanmin(speed, initial=0.0) < 0:
        raise ValueError(f"{key}: negative speeds")
    panel = panel_slabs.surfaces(nodes, segments)
    layers = panel_slabs.layers_for(meta, preset, panel)
    rules = panel_slabs.rules_for(preset)
    table = panel_slabs.assignment(nodes, segments, layers, preset, rules)
    centre = tuple(plan["centre_mm"])
    strengths = oi.Strengths()
    out = oi.render(nodes, segments, layers, preset, centre=centre, seed=plan["instrument_seed"], strengths=strengths, slabs=tuple(rules), rules=rules)
    record = {
        "network": key,
        "design": design,
        "eye": eye,
        "prefix": str(prefix),
        "checksum_md5": checksum,
        "segments": int(len(segments)),
        "segments_without_speed": int(np.isnan(speed).sum()),
        "preset": preset_name,
        "instrument": str(JUDGING / "instrument/octa_instrument.py"),
        "instrument_md5": hashlib.md5((JUDGING / "instrument/octa_instrument.py").read_bytes()).hexdigest(),
        "instrument_seed": plan["instrument_seed"],
        "centre_mm": list(centre),
        "strengths": asdict(strengths),
        "pit_radii_mm": list(layers.pit_radii_mm),
        "slab_rules": {name: [list(rule[0]), list(rule[1])] for name, rule in rules.items()},
        "surface_between_um": {"p5": float(np.percentile(panel.between, 5)), "median": float(np.median(panel.between)), "p95": float(np.percentile(panel.between, 95))},
        "share_of_lumen_length_by_bed": table,
        "events": out["events"],
        "seconds": time.time() - start,
        "pictures": {},
    }
    for slab, entry in out["slabs"].items():
        names = {"picture": slab}
        if slab == "deep_complex":
            names["picture_no_removal"] = "deep_complex_no_removal"
        for field, name in names.items():
            picture = entry[field]
            Image.fromarray(picture).save(out_dir / f"{name}.png")
            # the slab before the export step (decorrelation, vessel plateau = 1), so that the
            # export can be repeated exactly: oi.export(array, preset) gives the picture
            np.save(out_dir / f"{name}_decorrelation.npy", np.asarray(entry[field.replace("picture", "decorrelation")], dtype=np.float64))
            record["pictures"][name] = {
                "shape": list(picture.shape),
                "mean": float(picture.mean()),
                "median": float(np.median(picture)),
                "p99": float(np.percentile(picture, 99)),
                "zero": float(np.mean(picture == 0)),
                "saturated": float(np.mean(picture == 255)),
            }
    record["peak_memory_mb"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
    record["has_decorrelation"] = True
    (out_dir / "render.json").write_text(json.dumps(record, indent=1))
    beds = {bed: (round(row["superficial"], 4), round(row["deep"], 4)) for bed, row in table.items()}
    print(f"{key} {preset_name}: {record['seconds']:.0f} s, {record['peak_memory_mb']:.0f} MB, seed {plan['instrument_seed']}, centre {centre}, events {sum(len(e) for e in out['events'])}; (superficial, deep) share by bed {beds}; mean grey superficial {record['pictures']['superficial']['mean']:.1f} deep {record['pictures']['deep_complex']['mean']:.1f}", flush=True)


if __name__ == "__main__":
    main()
