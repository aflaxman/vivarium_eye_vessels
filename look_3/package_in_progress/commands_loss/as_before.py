"""Every array of some scans of the seven presets, as digests, with the package of one tree:

    run.sh before as_before.py before.json; run.sh wt as_before.py wt.json; as_before.py --compare before.json wt.json

plex_3mm_matched is taken without its loss where the tree knows one, so that nothing may differ but its evidence. Pictures, maps before the
display, noise-free maps, pictures before the removal, the maps of the record, every label on both grids, what the scan could show in depth
and the truth of the scene; and the digests of the presets."""
import hashlib
import json
import sys
from pathlib import Path

if sys.argv[1] == "--compare":
    one, other = (json.loads(Path(name).read_text()) for name in sys.argv[2:4])
    apart = sorted(name for name in one.keys() | other.keys() if one.get(name) != other.get(name))
    print(f"{len(one)} and {len(other)} entries, {len(apart)} differ")
    print("\n".join(f"  {name}: {str(one.get(name))[:90]} | {str(other.get(name))[:90]}" for name in apart[:40]))
    sys.exit()

import dataclasses

import numpy as np
from octa_helpers import eye_in_depth

from vivarium_eye_vessels.octa import presets, truth
from vivarium_eye_vessels.octa.acquire import acquire
from vivarium_eye_vessels.octa.labels import labels
from vivarium_eye_vessels.octa.randomise import Acquisition, draw
from vivarium_eye_vessels.octa.scene import build_scene
from vivarium_eye_vessels.octa.surfaces import from_layer_grid

nodes, segments, meta, grid = eye_in_depth()
PATTERN = {"field_mm": 1.0, "a_scans": 100, "b_scans": 100, "export_pixels": 100}
found = {}


def note(name, value):
    if isinstance(value, dict):
        for key, one in value.items():
            note(f"{name}.{key}", one)
    elif isinstance(value, (list, tuple)):
        for number, one in enumerate(value):
            note(f"{name}.{number}", one)
    elif isinstance(value, np.ndarray):
        found[name] = f"{value.dtype.str} {value.shape} {hashlib.sha256(np.ascontiguousarray(value).tobytes()).hexdigest()}"
    else:
        found[name] = repr(value)


for name in presets.PRESETS:
    device = presets.preset(name, **PATTERN)
    if name == "plex_3mm_matched":
        if hasattr(device, "removal_loss"):
            device = dataclasses.replace(device, removal_loss=0.0)
    else:
        note(f"{name}.evidence", hashlib.sha256(json.dumps(presets.EVIDENCE[name]).encode()).hexdigest())
    note(f"{name}.digest", presets.digest(device))
    made = build_scene(nodes, segments, meta, from_layer_grid(grid), device)
    note(f"{name}.truth", truth.volume(nodes, segments, meta, grid, made.grid.centre_mm, 1.0, 100))
    scans = {"nominal": (3, Acquisition()), "moved": (5, Acquisition(motion=4.0, blinks=1)), "out of focus": (9, Acquisition(defocus_um=12.0, motion=3.0, floaters=2, tilt=0.2))}
    scans.update({f"clinic {seed}": (seed, draw(device, seed, 1.0, "clinic")) for seed in (11, 12, 13)})
    for of_scan, (seed, scan) in scans.items():
        shot = acquire(made, seed, scan)
        at = f"{name}.{of_scan}"
        for part in ("images", "linear", "clean", "raw"):
            note(f"{at}.{part}", getattr(shot, part))
        note(f"{at}.record", {key: value for key, value in shot.record.items() if key not in ("forms", "preset_changes")})
        note(f"{at}.labels", labels(made, shot, fine=True))
        note(f"{at}.shown", truth.shown(made, shot, -4, 64))
Path(sys.argv[1]).write_text(json.dumps(found))
print(len(found), "entries")
