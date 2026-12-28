"""fit_distance.py DOC FOLDER [FOLDER…]: the root mean square over ten groups of rows of the distances of plex_3mm_export
from the real medians (docs/validation.md, 7.11), worked out again from the printed real medians and spreads, for the eyes
2001 to 2008: one nominal scan of each (scan 0), and all three. The rows are those that the section says were asked for."""
import json, re, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
from rows_now import NAMES, value
doc, folders = Path(sys.argv[1]).read_text(encoding="utf-8"), [Path(p) for p in sys.argv[2:]]
a = doc.index("### 7.11"); part = doc[a : doc.index("## 8.", a)]
rows, key = [], None
for line in part.splitlines():
    if not line.startswith("|") or line.startswith("|---") or "What is read" in line: continue
    cells = [c.strip() for c in line.strip("|").split("|")]
    if cells[0]:
        named = re.search(r"\(`(\w[\w.]*)`\)", cells[0]); key = named.group(1) if named else "QUOTIENT"
    rows.append((key, NAMES[cells[1]], float(cells[4]), cells[6]))
# the least spread of a dash, from the distance that 7.8 gives, by its table: |rendered - real| / (|distance| + 0.05)
b = doc.index("### 7.8"); eight = doc[b : doc.index("### 7.9", b)]; least = {}; key = None
for line in eight.splitlines():
    if not line.startswith("|") or line.startswith("|---"): continue
    cells = [c.strip() for c in line.strip("|").split("|")]
    if len(cells) < 5 or cells[1] not in NAMES: continue
    if cells[0]:
        named = re.search(r"\(`(\w[\w.]*)`\)", cells[0]); key = named.group(1) if named else "QUOTIENT"
    try: x, r, d = (float(c.replace("+", "")) for c in cells[2:5])
    except ValueError: continue
    least[key, NAMES[cells[1]]] = abs(x - r) / (abs(d) + 0.05)
def group(key):
    if key in ("ridge_brightness_rel", "ridge_fwhm_um", "ridge_beading_cv", "ridge_beading_r1", "strand_beading_cv"): return "ridges"
    if key == "V": return "plateau"
    if key.startswith("zone_") or key == "ring_black_share": return "dark middle"
    if key in ("floor_level", "ridge_gap_rel", "ridge_contrast") or key.startswith("gap_distance"): return "ground"
    if key.startswith("grey_"): return "greys"
    if key in ("density", "skeleton_mm_per_mm2", "ridge_mm_per_mm2", "ridges"): return "amount"
    if key in ("closed_share", "ends_per_mm", "gap_depth", "run_weighted_um", "largest_piece_share"): return "net"
    if key.endswith("_variance_share"): return "rows and columns"
    if key.startswith("spectrum_") or key.startswith("acf_"): return "power"
    if key.startswith("pair_") or key == "QUOTIENT": return "pairs"
    raise KeyError(key)
NOT = {("zone_inscribed_radius_um", "superficial"), ("zone_inscribed_radius_um", "deep"), ("zone_area_mm2", "superficial"), ("grey_p10", "superficial"),
       ("spectrum_band_40_60", "superficial"), ("ridges", "deep"), ("QUOTIENT", "deep"), ("spectrum_centroid_cyc_per_mm", "deep")}
asked = [(k, s, real, sd) for k, s, real, sd in rows if s != "retina" and (k, s) not in NOT]
print(len([r for r in rows if r[1] != "retina"]), "rows of the two slabs,", len(asked), "asked for;", sum(sd == "-" for *_, sd in asked), "without a spread")
for folder in folders:
    R = [r for e in range(2001, 2009) for r in json.loads((folder / f"rows_{e}.json").read_text()) if r["preset"] == "plex_3mm_export" and not r["drawn"]]
    for name, X in (("one scan", [r for r in R if r["scan"] == 0]), ("three scans", R)):
        found, all_ = {}, []
        for k, s, real, sd in asked:
            sigma = float(sd) if sd != "-" else least.get((k, s))
            if not sigma: continue
            d = (float(np.mean([value(r, s, k) for r in X])) - real) / sigma
            found.setdefault(group(k), []).append(d); all_.append((d, k, s))
        g = {n: float(np.sqrt(np.mean(np.square(v)))) for n, v in found.items()}
        print(folder.name, name, len(all_), "rows; over the groups %.3f, over the rows %.3f" % (np.sqrt(np.mean(np.square(list(g.values())))), np.sqrt(np.mean([d * d for d, *_ in all_]))),
              {n: (round(v, 2), len(found[n])) for n, v in g.items()})
        if name == "three scans": print("   widest:", [(round(d, 1), k, s) for d, k, s in sorted(all_, key=lambda t: -abs(t[0]))[:12]])
