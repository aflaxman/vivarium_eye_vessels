"""The plan of the panel: which real scans, and where each simulated field is centred.  (python -I)

    python -I plan_panel.py DATA REAL_CENTRES_JSON OUT_JSON

Everything is decided by rule and by one generator with a fixed seed, before any simulated
tile of the panel is looked at:

Real scans.  A candidate is a right eye (the simulated eyes are right eyes: the optic disc lies
to the right) whose fovea lies within 0.25 mm of the picture's centre on both axes (the
simulated networks reach 0.4 mm beyond the field, which allows a field to be moved by that
much) and whose sharpness is at least 0.75 of the median of its set (leaves out defocused
scans; the instrument model renders none).  AROMA: graded "Good", one scan per person.
The candidates are shuffled and the first N_REAL taken.

Simulated fields.  A real scan is not centred on the fovea.  Each simulated eye gets, per
device, the displacement of one candidate scan of that device drawn at random; all designs of
that eye share it, with the same seed of the instrument.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

import numpy as np

DATA = Path(sys.argv[1])
CENTRES = json.loads(Path(sys.argv[2]).read_text())
OUT = Path(sys.argv[3])
SEED = 20261203
N_REAL = 8
REACH_MM = 0.25
SHARP_SHARE = 0.75

rng = np.random.default_rng(SEED)

# OCTAGON
rows = CENTRES["octagon"]
floor = SHARP_SHARE * float(np.median([r["sharpness"] for r in rows]))
octagon = [r for r in rows if r["eye"] == "OD" and abs(r["dx_mm"]) <= REACH_MM and abs(r["dy_mm"]) <= REACH_MM and r["sharpness"] >= floor]
left_out = [(r["age_group"], r["subject"], "sharpness" if r["sharpness"] < floor else "fovea off centre") for r in rows if r["eye"] == "OD" and r not in octagon]
order = rng.permutation(len(octagon))
octagon_pick = [octagon[i] for i in order[:N_REAL]]
print(f"OCTAGON: 36 scans, 18 right eyes, {len(octagon)} candidates (sharpness floor {floor:.3f}); left out: {left_out}")
print("  picked:", [(r["age_group"], r["subject"]) for r in octagon_pick])

# AROMA: person codes are needed for 'one scan per person'; they are hashed at once
person_of = {}
for part in ("AROMA_train", "AROMA_test"):
    for folder in (DATA / "aroma/unpacked" / part).iterdir():
        if folder.is_dir():
            short = hashlib.sha256(folder.name.encode()).hexdigest()[:8]
            person = re.sub(r"(_OD|_OG|_OS|-M3|-M6)$", "", folder.name)
            person_of[short] = hashlib.sha256(person.encode()).hexdigest()[:8]
rows = [r for r in CENTRES["aroma"] if r["quality"] == "Good"]
floor_a = SHARP_SHARE * float(np.median([r["sharpness"] for r in rows]))
aroma = [r for r in rows if r["eye"] == "OD" and abs(r["dx_mm"]) <= REACH_MM and abs(r["dy_mm"]) <= REACH_MM and r["sharpness"] >= floor_a]
n_good_right = sum(r["eye"] == "OD" for r in rows)
order = rng.permutation(len(aroma))
aroma_pick, seen = [], set()
for i in order:
    person = person_of[aroma[i]["id"]]
    if person in seen:
        continue
    seen.add(person)
    aroma_pick.append(dict(aroma[i], person=person))
    if len(aroma_pick) == N_REAL:
        break
print(f"AROMA 3 mm: 137 scans, {len(rows)} graded Good, {n_good_right} of them right eyes, {len(aroma)} candidates (sharpness floor {floor_a:.3f}), persons among candidates {len({person_of[r['id']] for r in aroma})}")
print("  picked:", [(r["id"], r["part"]) for r in aroma_pick])

# simulated fields
presets = {"triton_3mm": (1, octagon), "plex_3mm": (2, aroma)}
eyes = {"2001": 1, "57": 2, "2003": 3}
fields = {}
for preset, (number, pool) in presets.items():
    for eye, index in eyes.items():
        source = pool[int(rng.integers(len(pool)))]
        fields[f"{eye}|{preset}"] = {
            "instrument_seed": 100 * number + index,
            "fovea_in_picture_mm": [round(source["dx_mm"], 3), round(source["dy_mm"], 3)],
            "centre_mm": [round(-source["dx_mm"], 3), round(-source["dy_mm"], 3)],
        }
        print(f"  simulated eye {eye}, {preset}: seed {100 * number + index}, fovea at ({source['dx_mm']:+.3f}, {source['dy_mm']:+.3f}) mm from the picture centre")

plan = {
    "seed": SEED,
    "rule": {"n_real_per_device": N_REAL, "reach_mm": REACH_MM, "sharpness_share_of_median": SHARP_SHARE},
    "octagon": [{"age_group": r["age_group"], "subject": r["subject"], "eye": r["eye"], "dx_mm": r["dx_mm"], "dy_mm": r["dy_mm"], "sharpness": r["sharpness"]} for r in octagon_pick],
    "octagon_candidates": len(octagon),
    "octagon_left_out": left_out,
    "aroma": [{"id": r["id"], "part": r["part"], "eye": r["eye"], "person": r["person"], "dx_mm": r["dx_mm"], "dy_mm": r["dy_mm"], "sharpness": r["sharpness"]} for r in aroma_pick],
    "aroma_candidates": len(aroma),
    "aroma_good": len(rows),
    "aroma_good_right": n_good_right,
    "simulated_fields": fields,
}
OUT.write_text(json.dumps(plan, indent=1))
for name, pick in (("OCTAGON", octagon_pick), ("AROMA", aroma_pick)):
    d = np.hypot([r["dx_mm"] for r in pick], [r["dy_mm"] for r in pick])
    print(f"{name} picked: distance of the fovea from the centre: median {np.median(d):.3f}, max {d.max():.3f} mm")
d = np.array([np.hypot(*f["fovea_in_picture_mm"]) for f in fields.values()])
print(f"simulated: distance median {np.median(d):.3f}, max {d.max():.3f} mm")
