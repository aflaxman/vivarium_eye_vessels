"""The first judge's rows of the bed (jm_bed.py, jm_ends.py, jm_through.py: his scripts, unchanged) in three columns: round 1's bed
(his files of the delivered refined prototype), the first rebuild (his files of his builds), the mended bed (my files of my
builds); eyes 6001 to 6008, 3 mm at the fovea, and the window at 2 mm nasal of the 4 mm fields. Mean +- SD over the eyes.
    python jc_bed.py OUT.json"""
import json, sys
from pathlib import Path
import numpy as np
J = Path(__file__).resolve().parent.parent
J1 = J.parents[1] / "nfl" / "judge"
EYES = range(6001, 6009)
def load(p):
    return json.loads(p.read_text()) if p.exists() else None
def g(d, *keys):
    for k in keys:
        if not isinstance(d, dict): return None
        d = d.get(k)
    return d
def cell(v):
    v = [float(x) for x in v if x is not None and np.isfinite(x)]
    return None if not v else dict(mean=float(np.mean(v)), sd=float(np.std(v, ddof=1)) if len(v) > 1 else 0.0, n=len(v), by_eye=[round(x, 4) for x in v])
BED = {
    "ring 0.5 to 1.4 mm (mm/mm2)": ("length per area (mm/mm2)", "bed", "ring 0.5 to 1.4 mm"),
    "ring, nasal": ("length per area (mm/mm2)", "bed", "ring, nasal"), "ring, temporal": ("length per area (mm/mm2)", "bed", "ring, temporal"),
    "ring, superior": ("length per area (mm/mm2)", "bed", "ring, superior"), "ring, inferior": ("length per area (mm/mm2)", "bed", "ring, inferior"),
    "ring 0.50 to 0.75 mm": ("length per area (mm/mm2)", "bed", "ring 0.50 to 0.75 mm"), "ring 0.75 to 1.00 mm": ("length per area (mm/mm2)", "bed", "ring 0.75 to 1.00 mm"),
    "ring 1.00 to 1.25 mm": ("length per area (mm/mm2)", "bed", "ring 1.00 to 1.25 mm"), "ring 1.25 to 1.50 mm": ("length per area (mm/mm2)", "bed", "ring 1.25 to 1.50 mm"),
    "field proper": ("length per area (mm/mm2)", "bed", "field proper"), "links in the ring (label 4, beside the bed)": ("length per area (mm/mm2)", "links", "ring 0.5 to 1.4 mm"),
    "a capillary between its ends: mean (um)": ("courses", "capillaries: length between ends (um)", "mean"), "the same: median": ("courses", "capillaries: length between ends (um)", "median"),
    "the same: 95 %": ("courses", "capillaries: length between ends (um)", "95 %"),
    "length over chord of a capillary (weighted by length)": ("courses", "capillaries: length over chord, weighted by length"),
    "angle of the capillaries to the fibre axis (degrees)": ("courses", "capillaries: angle to the fibre axis, mean weighted by length (degrees)"),
    "share of the bed's length within 10 degrees of the fibre axis": ("courses", "bed's length: share within 10 degrees of the fibre axis"),
    "share within 10 degrees of the perpendicular": ("courses", "bed's length: share within 10 degrees of the perpendicular"),
    "joins per mm of capillary": ("courses", "joins per mm of capillary"), "joins: length, mean (um)": ("courses", "joins: length (um)", "mean"),
    "joins: angle to the fibre axis (degrees)": ("courses", "joins: angle to the fibre axis, mean weighted by length (degrees)"), "share of the bed's length in joins": ("courses", "share of the bed's length in joins"),
    "vessel between junctions of the bed's own graph: mean (um)": ("courses", "vessels between junctions of the bed's own graph: length (um)", "mean"),
    "junctions of the bed's own graph per mm2": ("courses", "junctions of the bed's own graph per mm2 (three or more of its pieces)"), "free ends of the bed's own graph per mm2": ("courses", "free ends of the bed's own graph per mm2 (one piece of the bed)"),
    "links per mm of capillary": ("where the bed meets other vessels", "links per mm of capillary"), "links per mm2": ("where the bed meets other vessels", "links per mm2"),
    "link: length in space (um)": ("where the bed meets other vessels", "link: length in space, mean (um)"), "link: inclination to the plane (degrees)": ("where the bed meets other vessels", "link: inclination to the plane, mean weighted by length (degrees)"),
    "capillaries without a link: share by number": ("where the bed meets other vessels", "capillaries without a link: share by number"), "capillaries without a link: share by length": ("where the bed meets other vessels", "capillaries without a link: share by length"),
    "share of length below the border to the ganglion cell layer": ("depth", "share of length with the centre below the border to the ganglion cell layer"),
    "share of length nearer than 10 um under the inner limiting membrane": ("depth", "share of length nearer than 10 um under the inner limiting membrane (0.3 um allowed)"),
    "largest step of depth over two pieces (um)": ("depth", "largest step of depth over two pieces in a row (um)"),
}
ENDS = {"ends of parts per mm2": ("ends", "per mm2"), "share of the ends 3 to 6 um from the wall of a drawn vessel of the layer": ("ends", "to the wall of a drawn vessel in the layer", "between 3 and 6 um"),
        "share of the ends nearer than 8 um to such a wall": ("ends", "to the wall of a drawn vessel in the layer", "nearer than 8 um"), "share of ALL points of the bed nearer than 8 um to such a wall": ("all points of the bed", "to the wall of a drawn vessel in the layer", "nearer than 8 um"),
        "nearest piece of the bed to the foveal centre (mm)": ("distance from the foveal centre (mm)", "nearest piece")}
out = {"3 mm": {}, "window at 2 mm nasal (4 mm field)": {}, "lumens in space (3 mm)": {}}
cols = {"round 1's bed": lambda kind, e, suf: J1 / "work" / kind / f"before_{e}_{suf}.json", "first rebuild": lambda kind, e, suf: J1 / "work" / kind / f"now_{e}_{suf}.json", "mended": lambda kind, e, suf: J / "work" / kind / f"now_{e}_{suf}.json"}
def table(title, rows, kind, suf, extra=None):
    print("##", title)
    for name, keys in rows.items():
        cells = {}
        for col, path in cols.items():
            cells[col] = cell([g(load(path(kind, e, suf)) or {}, *keys) for e in EYES])
        out[title][name] = cells
        f = lambda c: "-" if c is None else f"{c['mean']:.4g} +- {c['sd']:.3g} (n {c['n']})"
        print(name, "|", " | ".join(f(cells[c]) for c in cols))
    if extra:
        extra()
def lumen():
    for i, label in ((0, "lumen of the bed: mean by length (um)"), (1, "lumen of the bed: SD (um)")):
        cells = {col: cell([(g(load(path("bed", e, "fovea3")) or {}, "lumen of the bed (um): mean by length; SD") or [None, None])[i] for e in EYES]) for col, path in cols.items()}
        out["3 mm"][label] = cells
        print(label, "|", " | ".join("-" if c is None else f"{c['mean']:.4g} +- {c['sd']:.3g}" for c in cells.values()))
    cells = {col: cell([(g(load(path("bed", e, "fovea3")) or {}, "depth", "depth of the bed (um): mean; least; most") or [None])[0] for e in EYES]) for col, path in cols.items()}
    out["3 mm"]["depth of the bed, mean (um)"] = cells
table("3 mm", BED, "bed", "fovea3", lumen)
for name, keys in ENDS.items():
    cells = {col: cell([g(load(path("ends", e, "fovea3")) or {}, *keys) for e in EYES]) for col, path in cols.items()}
    out["3 mm"][name] = cells
    print(name, "|", " | ".join("-" if c is None else f"{c['mean']:.4g} +- {c['sd']:.3g} (n {c['n']})" for c in cells.values()))
WK = "window 1 x 1 mm at (2, 0)"
W4 = {"bed in the window 1 x 1 mm at (2, 0) (mm/mm2)": ("length per area (mm/mm2)", "bed", WK), "links in the window (mm/mm2)": ("length per area (mm/mm2)", "links", WK)}
W4.update({k: v for k, v in BED.items() if v[0] in ("courses", "where the bed meets other vessels")})
W4["lumen of the bed in the 4 mm field: mean by length (um)"] = None
print("## window at 2 mm nasal (4 mm field): first rebuild (the first judge's files) | mended (mine); the first judge has no file of round 1's bed there")
for name, keys in W4.items():
    cells = {}
    for col, path in cols.items():
        if keys is None:
            cells[col] = cell([(g(load(path("bed", e, "m4")) or {}, "lumen of the bed (um): mean by length; SD") or [None])[0] for e in EYES])
        else:
            cells[col] = cell([g(load(path("bed", e, "m4")) or {}, *keys) for e in EYES])
    out["window at 2 mm nasal (4 mm field)"][name] = cells
    print(name, "|", " | ".join("-" if cells[c] is None else f"{cells[c]['mean']:.4g} +- {cells[c]['sd']:.3g} (n {cells[c]['n']})" for c in cols))
# lumens in space (jm_through): mine are named <eye>_fovea3.json, the first judge's now_/before_
tcols = {"round 1's bed": lambda e: J1 / "work" / "through" / f"before_{e}_fovea3.json", "first rebuild": lambda e: J1 / "work" / "through" / f"now_{e}_fovea3.json", "mended": lambda e: J / "work" / "through" / f"{e}_fovea3.json"}
print("## lumens in space (3 mm), pieces per field")
for label, keys in (("the bed: pieces whose lumen overlaps another, beyond 20 um of a shared junction", ("what", "the nerve fibre bed", "beyond 20 um: pieces with any overlap")),
                    ("the bed: of these with an axis inside the other lumen", ("what", "the nerve fibre bed", "beyond 20 um: pieces that run through another lumen or have one run through them")),
                    ("the bed against a drawn artery or vein: pieces (any distance)", None), ("the bed against the superficial bed: pieces (any distance)", ("what", "the nerve fibre bed", "against", "the superficial bed", "pieces")),
                    ("links: pieces whose lumen overlaps another, beyond 20 um", ("what", "links", "beyond 20 um: pieces with any overlap")), ("links: of these with an axis inside", ("what", "links", "beyond 20 um: pieces that run through another lumen or have one run through them")),
                    ("links against the superficial bed: pieces (any distance)", ("what", "links", "against", "the superficial bed", "pieces")), ("links against the intermediate or the deep bed", ("what", "links", "against", "the intermediate or the deep bed", "pieces"))):
    cells = {}
    for col, path in tcols.items():
        vals = []
        for e in EYES:
            d = load(path(e))
            if d is None: continue
            if keys is None:
                ag = g(d, "what", "the nerve fibre bed", "against") or {}
                vals.append((g(ag, "a drawn artery", "pieces") or 0) + (g(ag, "a drawn vein", "pieces") or 0))
            else:
                vals.append(g(d, *keys))
        cells[col] = cell(vals)
    out["lumens in space (3 mm)"][label] = cells
    print(label, "|", " | ".join("-" if c is None else f"{c['mean']:.4g} ({min(c['by_eye']):.0f} to {max(c['by_eye']):.0f}; n {c['n']})" for c in cells.values()))
Path(sys.argv[1]).write_text(json.dumps(out, indent=1) + "\n")
