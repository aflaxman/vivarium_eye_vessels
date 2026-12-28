"""alignment_now.py IN OUT.json EYE[,EYE]: how parallel different lines of a block of 0.15 mm are in the deep pictures of the
fields IN/net_EYE.pkl, one nominal scan each, at 11 mm of line per mm2 (docs/validation.md, 7.11), under plex_3mm_matched and
plex_3mm_export, and under both without what the display and the removal take away as a local background."""
import dataclasses, json, pickle, sys, warnings
from pathlib import Path
import numpy as np
warnings.filterwarnings("ignore")
from vivarium_eye_vessels.octa import acquire, presets, randomise, scene, surfaces
from vivarium_eye_vessels.vnv import octa_continuity as oc, octa_measures as om
folder, out, eyes = Path(sys.argv[1]), Path(sys.argv[2]), [int(e) for e in sys.argv[3].split(",")]
M, X = presets.PRESETS["plex_3mm_matched"], presets.PRESETS["plex_3mm_export"]
def plain(p): return dataclasses.replace(p, removal_background=(0.0, 0.0), display=dataclasses.replace(p.display, local_background=(0.0, 0.0), background_wide=(0.0, 0.0), background_most=0.0))
RUNS = [("matched", M), ("export", X), ("matched, nothing taken away", plain(M)), ("export, nothing taken away", plain(X))]
def read(picture, um, length=11.0, block=150.0):
    valid = om.valid_mask(None, picture.shape); region = oc.parafovea(picture, um, valid); w = oc.white(picture)
    crest = oc.crests(picture, um, region, w); s = oc.strands(crest["crest"], crest["brightness"]); units = oc.strand_image(s, picture.shape)
    cut, _ = oc.cut_for_length(crest, w, region, um, units, length)
    lines = oc.line_set(crest, cut * w, region, um, units=units)
    a = oc.alignment(crest, lines, um, block); b = oc.alignment(crest, oc.line_set(crest, cut * w, region, um), um, block)
    return {"length": lines["length_mm_per_mm2"], "strands": a.get("alignment_between"), "stretches": b.get("alignment_between"), "blocks": a.get("blocks")}
found = []
for eye in eyes:
    nd, sg, meta, grid = pickle.loads((folder / f"net_{eye}.pkl").read_bytes())
    centre = tuple(float(v) for v in meta["field"]["centre"]); layers = surfaces.from_layer_grid(grid)
    for name, p in RUNS:
        shot = acquire.acquire(scene.build_scene(nd, sg, meta, layers, p, centre), 10 * eye, randomise.Acquisition(), slabs=("superficial", "deep"))
        picture = np.asarray(shot.images["deep"], dtype=float)
        found.append({"eye": eye, "run": name, **read(picture, 3000.0 / picture.shape[0])}); print(found[-1], flush=True)
out.write_text(json.dumps(found))
for name, _ in RUNS:
    r = [f for f in found if f["run"] == name]
    print(f"{name:32s} strands {np.mean([f['strands'] for f in r]):+.3f} stretches {np.mean([f['stretches'] for f in r]):+.3f} length {np.mean([f['length'] for f in r]):.2f}")
