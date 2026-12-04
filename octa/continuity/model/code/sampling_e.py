"""Mechanism e, sampling alone: a rendered picture against itself at every second pixel, as the colleague did
with real 3 mm Triton scans (which then have the measures of the real 6 mm scans of the same eyes).

    python sampling_e.py DEVICE VARIANT [VARIANT ...]     -> out/sampling_e.json

Real (the colleague's report, 8.5; OCTAGON 3 mm, superficial, sampled at every second pixel): free ends per mm
at 0.4 W 36.0 -> 27.8, length at 0.4 W 11.3 -> 10.5 mm/mm2, closed share at 0.3 W 0.320 -> 0.217, grain of the
floor 0.055 -> 0.026 W.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent.parent
OCTA = HERE.parents[1]
sys.path.insert(0, str(OCTA / "continuity" / "real" / "code"))
sys.path.insert(0, str(OCTA / "design" / "judging_instrument" / "measure_code"))
import pairs  # noqa: E402
import pictures as pc  # noqa: E402
import run_pairs as rp  # noqa: E402

device, variants = sys.argv[1], sys.argv[2:]
um = pc.rd.UM[device]
path = HERE / "out" / "sampling_e.json"
out = json.loads(path.read_text()) if path.exists() else {}
for variant in variants:
    for file in sorted((HERE / "work" / "renders" / device / variant).glob("*_6001_3__s1__superficial.png")):
        net = file.name.split("__")[0]
        key = f"{device}/{variant}/{net}"
        if key in out:
            continue
        a = np.asarray(Image.open(file).convert("L"), float)
        reg = pc.regions(a, um, device)
        one = rp.brief(a, um, reg["ring"])
        two = rp.brief(pairs.twin(a, 2.0, "point"), um, reg["ring"])
        i3, i4 = one["cuts"].index(0.3), one["cuts"].index(0.4)
        out[key] = {"ends_per_mm_0.4": [one["by_cut_ends_per_mm"][i4], two["by_cut_ends_per_mm"][i4]], "length_0.4": [one["by_cut_length_mm_per_mm2"][i4], two["by_cut_length_mm_per_mm2"][i4]],
                    "closed_0.3": [one["cc_closed"][i3], two["cc_closed"][i3]], "floor_grain": [one["floor_grain"], two["floor_grain"]], "rater": [one["cc_rater_rule"], two["cc_rater_rule"]]}
        print(key, {k: [round(x, 3) for x in v] for k, v in out[key].items()}, flush=True)
        path.write_text(json.dumps(out, indent=1) + "\n")
