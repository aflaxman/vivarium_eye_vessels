"""The rows of the bed for one or more folders of measurements (work/m/TAG), mean over the eyes that are there (and SD):
what item 4 of the task is judged by on the network. Every number comes from the judges' code (jm_bed.py, jm_ends.py,
measure_net.py parts nasal and strands), unchanged.

    python rows.py TAG [TAG ...] [--eyes 6001,6002] [--json OUT.json]"""
import json, sys
from pathlib import Path
import numpy as np

B = Path(__file__).resolve().parent.parent
args = [a for a in sys.argv[1:] if not a.startswith("--")]
eyes = None
if "--eyes" in sys.argv:
    eyes = [int(v) for v in sys.argv[sys.argv.index("--eyes") + 1].split(",")]
    args.remove(sys.argv[sys.argv.index("--eyes") + 1])
out_json = None
if "--json" in sys.argv:
    out_json = sys.argv[sys.argv.index("--json") + 1]
    args.remove(out_json)


def get(d, *keys):
    for k in keys:
        if d is None:
            return None
        d = d.get(k) if isinstance(d, dict) else None
    return d


ROWS = [
    # (label, file kind, field pattern, function of the loaded json)
    ("bed in the ring 0.5-1.4 mm (mm/mm2)", "bed", "3mm_fovea", lambda m: get(m, "length per area (mm/mm2)", "bed", "ring 0.5 to 1.4 mm")),
    ("links in the ring (mm/mm2)", "bed", "3mm_fovea", lambda m: get(m, "length per area (mm/mm2)", "links", "ring 0.5 to 1.4 mm")),
    ("capillary between its ends, mean (um)", "bed", "3mm_fovea", lambda m: get(m, "courses", "capillaries: length between ends (um)", "mean")),
    ("capillary: length over chord", "bed", "3mm_fovea", lambda m: get(m, "courses", "capillaries: length over chord, mean over capillaries with two ends")),
    ("angle to the fibre axis, capillaries (deg)", "bed", "3mm_fovea", lambda m: get(m, "courses", "capillaries: angle to the fibre axis, mean weighted by length (degrees)")),
    ("share of length within 10 deg of the axis", "bed", "3mm_fovea", lambda m: get(m, "courses", "bed's length: share within 10 degrees of the fibre axis")),
    ("share within 10 deg of the perpendicular", "bed", "3mm_fovea", lambda m: get(m, "courses", "bed's length: share within 10 degrees of the perpendicular")),
    ("joins per mm of capillary", "bed", "3mm_fovea", lambda m: get(m, "courses", "joins per mm of capillary")),
    ("join: length, mean (um)", "bed", "3mm_fovea", lambda m: get(m, "courses", "joins: length (um)", "mean")),
    ("join: angle to the fibre axis (deg)", "bed", "3mm_fovea", lambda m: get(m, "courses", "joins: angle to the fibre axis, mean weighted by length (degrees)")),
    ("links per mm of capillary", "bed", "3mm_fovea", lambda m: get(m, "where the bed meets other vessels", "links per mm of capillary")),
    ("links per mm2", "bed", "3mm_fovea", lambda m: get(m, "where the bed meets other vessels", "links per mm2")),
    ("capillaries without a link, by length", "bed", "3mm_fovea", lambda m: get(m, "where the bed meets other vessels", "capillaries without a link: share by length")),
    ("ends of parts per mm2", "ends", "3mm_fovea", lambda m: get(m, "ends", "per mm2")),
    ("share of ends 3-6 um from a wall of the layer", "ends", "3mm_fovea", lambda m: get(m, "ends", "to the wall of a drawn vessel in the layer", "between 3 and 6 um")),
    ("share of ends nearer than 8 um", "ends", "3mm_fovea", lambda m: get(m, "ends", "to the wall of a drawn vessel in the layer", "nearer than 8 um")),
    ("nearest piece to the foveal centre (mm)", "ends", "3mm_fovea", lambda m: get(m, "distance from the foveal centre (mm)", "nearest piece")),
    ("A1 length at 2 mm nasal, by label (mm/mm2)", "nasal", "4mm", lambda m: get(m, "nasal", "1mm", "beds", "nerve fibre layer", "capillaries_by_label_mm_per_mm2")),
    ("A3 loop area wall to wall (um2)", "nasal", "4mm", lambda m: get(m, "nasal", "loops_1mm", "nerve fibre layer", "wall_to_wall", "mean_um2")),
    ("loop area between centrelines (um2)", "nasal", "4mm", lambda m: get(m, "nasal", "loops_1mm", "nerve fibre layer", "between_centrelines", "mean_um2")),
    ("loops: length over width, median (centrelines)", "nasal", "4mm", lambda m: get(m, "nasal", "loops_1mm", "nerve fibre layer", "between_centrelines", "length_over_width_median")),
    ("share of the window in closed loops (centrelines)", "nasal", "4mm", lambda m: get(m, "nasal", "loops_1mm", "nerve fibre layer", "between_centrelines", "share_of_window_in_closed_loops")),
    ("A4 closedness, round 1's rule, wall to wall", "nasal", "4mm", lambda m: get(m, "nasal", "loops_1mm", "nerve fibre layer", "round1_rule_wall_to_wall", "closedness")),
    ("closedness between centrelines", "nasal", "4mm", lambda m: get(m, "nasal", "loops_1mm", "nerve fibre layer", "round1_rule_between_centrelines", "closedness")),
    ("A7 vessel between junctions: length over chord", "nasal", "4mm", lambda m: get(m, "strands", "nasal_window_1mm", "beds", "nerve fibre layer", "length_over_chord_en_face", "mean")),
    ("vessel between junctions: length (um)", "nasal", "4mm", lambda m: get(m, "strands", "nasal_window_1mm", "beds", "nerve fibre layer", "length_um", "mean")),
    ("turn per 100 um (deg)", "nasal", "4mm", lambda m: get(m, "strands", "nasal_window_1mm", "beds", "nerve fibre layer", "turn_deg_per_100um (sum of turns between pieces over length)", "mean") if isinstance(get(m, "strands", "nasal_window_1mm", "beds", "nerve fibre layer", "turn_deg_per_100um (sum of turns between pieces over length)"), dict) else get(m, "strands", "nasal_window_1mm", "beds", "nerve fibre layer", "turn_deg_per_100um (sum of turns between pieces over length)")),
    ("A6 junctions with four or more vessels (window, all)", "nasal", "4mm", lambda m: get(m, "strands", "nasal_window_1mm", "junctions_off_the_drawn_vessels", "share_with_four_or_more_vessels")),
]

JUDGE = B.parent.parent / "nfl" / "judge" / "work"  # the second judge's own result files (read, never written)


def files(tag, kind, pattern):
    """(seed, path) of the result files of one kind. The tags ``first`` (the first rebuild) and ``round1`` (round 1's bed) read the
    second judge's files of the same code; every other tag reads work/m/TAG."""
    if tag in ("first", "round1"):
        word = "now" if tag == "first" else "before"
        field = "fovea3" if pattern == "3mm_fovea" else "m4"
        if kind == "nasal":
            found = sorted((JUDGE / "m" / "nfl").glob(f"[0-9][0-9][0-9][0-9]_{field}.json")) if tag == "first" else []
            return [(int(q.name[:4]), q) for q in found]
        found = sorted((JUDGE / kind).glob(f"{word}_[0-9][0-9][0-9][0-9]_{field}.json"))
        return [(int(q.name.split("_")[1]), q) for q in found]
    return [(int(q.name.split("eye")[1][:4]), q) for q in sorted((B / "work" / "m" / tag).glob(f"{kind}_*{pattern}*.json"))]


table = {}
for tag in args:
    col = {}
    for label, kind, pattern, fn in ROWS:
        values = {}
        for seed, path in files(tag, kind, pattern):
            if eyes and seed not in eyes:
                continue
            try:
                v = fn(json.loads(path.read_text()))
            except Exception:
                v = None
            if v is not None:
                values[seed] = float(v)
        col[label] = values
    table[tag] = col
width = max(len(r[0]) for r in ROWS)
print(" " * width, " | ".join(f"{t:>18s}" for t in args))
for label, *_ in ROWS:
    cells = []
    for tag in args:
        v = list(table[tag][label].values())
        cells.append(f"{np.mean(v):9.3f} +-{np.std(v, ddof=1) if len(v) > 1 else 0:6.3f} ({len(v)})" if v else f"{'-':>18s}")
    print(f"{label:{width}s}", " | ".join(f"{c:>18s}" for c in cells))
if out_json:
    Path(out_json).write_text(json.dumps(table, indent=1) + "\n")
