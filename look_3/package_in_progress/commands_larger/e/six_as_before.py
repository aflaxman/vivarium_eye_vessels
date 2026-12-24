"""Every array of some scans of the six older presets, as digests, with the package of one tree:

    PYTHONPATH=TREE/src python -B six_as_before.py HELPERS_TREE OUT.json

HELPERS_TREE is the tree whose tests/octa_helpers.py has a network of the exchange format; it may be
another than the one whose package runs. Pictures, maps before the display, noise-free maps,
pictures before the removal, the maps of the record, every label on both grids, what the scan could
show in depth and the truth of the scene; and the digests of the presets."""
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(sys.argv[1]) / "tests"))
from vivarium_eye_vessels.octa import presets, truth
from vivarium_eye_vessels.octa.acquire import acquire
from vivarium_eye_vessels.octa.labels import labels
from vivarium_eye_vessels.octa.randomise import Acquisition, draw
from vivarium_eye_vessels.octa.scene import build_scene
from vivarium_eye_vessels.octa.surfaces import from_layer_grid

network = Path("/dev/shm/larger_f/camera/a_network")
if not Path(f"{network}.json").exists():
    from octa_helpers import eye_in_depth
    from vivarium_eye_vessels.retina import interchange

    interchange.save(network, *eye_in_depth())
from vivarium_eye_vessels.retina import interchange

nodes, segments, meta, grid = interchange.load(network)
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


for name in ("angiovue_3mm", "angiovue_6mm_hd", "triton_3mm", "triton_6mm", "plex_3mm", "plex_6mm"):
    note(f"{name}.digest", presets.digest(presets.PRESETS[name]))
    note(f"{name}.evidence", hashlib.sha256(json.dumps(presets.EVIDENCE[name]).encode()).hexdigest())
    device = presets.preset(name, **PATTERN)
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
Path(sys.argv[2]).write_text(json.dumps(found))
print(len(found), "entries")
