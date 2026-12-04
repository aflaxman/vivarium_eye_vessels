"""The rows of the summary table that is handed back: a choice of the printed rows of every device
and slab, with the cause of a miss written out.

    python -I final_rows.py  -> work/tables/final_rows.json (and a count on the screen)

Cause of a miss: the reading of tables.py from the four families of networks (instrument: no
network helps; network: one of the four networks reaches the real value; both), followed, for the
quantities that were probed further, by what the lumen series, the flow and signal experiments and
the phantoms showed (work/notes.json, written by hand from those results).
"""
from __future__ import annotations

import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parent / "work"
TABLES = WORK / "tables"

# first key of the printed row -> shown for which slabs ("s": superficial slabs only, "a": every slab, "d": deeper slabs
# only, "c": combined slabs only, which have no row for the copy of wide vessels)
CHOSEN = {
    "grey_p50_rel": "a", "zone_black_share": "s",
    "wide_edge_10_90_um": "s", "wide_grain_cv": "s",
    "ridge_brightness_rel": "s", "ridge_beading_cv": "s",
    "acf_x1": "s",
    "pair_correlation": "c", "pair_copy_of_wide_vessels": "d",
    "lines_rows_events": "s",
    "density": "a", "skeleton_mm_per_mm2": "s", "zone_area_mm2": "s",
}  # fmt: skip
BY_DESIGN = {"density", "skeleton_mm_per_mm2", "zone_area_mm2"}  # item 7: every design under every instrument
SUPERFICIAL = ("superficial",)
NOTE_ON_DEEPER = {"pair_correlation"}


SHORT = {
    "Optovue AngioVue 3 mm (real: ROSE-1)": "AngioVue 3 mm (ROSE-1)", "Optovue AngioVue 3 mm, cut-outs of 91 x 91 px (real: Giarratano et al.)": "AngioVue 3 mm, cut-outs of 91 x 91 px (Edinburgh regions)",
    "Optovue AngioVue HD 6 mm (real: Edmond controls)": "AngioVue HD 6 mm (Edmond controls)", "Topcon Triton 3 mm (real: OCTAGON)": "Triton 3 mm (OCTAGON)", "Topcon Triton 6 mm (real: OCTAGON)": "Triton 6 mm (OCTAGON)",
    "Zeiss PLEX Elite 3 mm (real: AROMA, scans graded Good)": "PLEX Elite 3 mm (AROMA, Good)", "Zeiss PLEX Elite 6 mm (real: AROMA, scans graded Good)": "PLEX Elite 6 mm (AROMA, Good)",
}  # fmt: skip
FAMILY = re.compile(r"^(\S+) \[(\S+), (\S+), (\S+)\]; (\S+)$")


def spell(cell: str, by_design: bool = True) -> str:
    """'0.144 [0.144, 0.148, 0.135]; 0.143' -> 'designs 0.144 (mesh 0.144, units 0.148, growth 0.135); stand-in 0.143'."""
    m = FAMILY.match(cell)
    if m:
        if m.group(1) == "-":
            return "not rendered" if m.group(5) == "-" else f"designs -; stand-in {m.group(5)}"
        if not by_design:
            return f"designs {m.group(1)}; stand-in {m.group(5)}"
        return f"designs {m.group(1)} (mesh {m.group(2)}, units {m.group(3)}, growth {m.group(4)}); stand-in {m.group(5)}"
    if "; " in cell:
        designs, standin = cell.split("; ", 1)
        return f"designs {designs}; stand-in {standin}"
    return cell


def main() -> None:
    rows = json.loads((TABLES / "verdict_rows.json").read_text())
    notes_path = WORK / "notes.json"
    notes = json.loads(notes_path.read_text()) if notes_path.exists() else {}
    out = []
    for r in rows:
        if r["slab"] == "superficial_region" and r["device"] == "angiovue_3mm":
            continue  # the ROSE-1 cut-outs repeat the ROSE-1 pictures; they are in measure.md
        rule = CHOSEN.get(r["keys"][0])
        if rule is None:
            continue
        superficial = r["slab"] in SUPERFICIAL or r["device"] == "angiovue_regions"
        if (rule == "s" and not superficial) or (rule in ("d", "c") and superficial) or (rule == "c" and r["slab"] in ("deep", "deep_raw")):
            continue
        key = r["keys"][0]
        rates = key == "lines_rows_events"
        cause = r["cause_of_miss"]
        if cause == "-":
            cause = "no miss: both are near"
        else:  # the unit of the distance in brackets, written out
            cause = cause.replace(" SD)", " standard errors)" if rates else " real SD)")
        note = notes.get(key, {})
        # the evidence is written once, where it was measured: on the superficial slab of that device
        # (the relation of slabs: on the combined slab)
        extra = note.get(r["device"]) if (superficial or key in NOTE_ON_DEEPER) else None
        if extra:
            cause = f"{cause}. {extra}"
        nearer = r["nearer"] if r["nearer"] in ("physics", "export", "tie", "neither is near") else "neither is near"
        name, slab = r["device_and_slab"].rsplit(": ", 1)
        slab = {"deep, with the device's removal of projections": "deep (device's removal of projections)", "deep, projections not removed": "deep (no removal of projections)"}.get(slab, slab)
        real = r["real"].rsplit(", ", 1)
        if " to " in real[0] and "(" in real[0]:
            centre = real[0].replace("(", "(quartiles ", 1)
        else:
            centre = f"{real[0]} ({'means per picture' if rates else 'medians'})"
        out.append({"quantity": r["quantity"], "device_and_slab": f"{SHORT.get(name, name)}: {slab}", "real": f"{centre}, n {real[1]}", "physics": spell(r["physics"], key in BY_DESIGN), "export": spell(r["export"], key in BY_DESIGN), "nearer": nearer, "cause_of_miss": cause})
    (TABLES / "final_rows.json").write_text(json.dumps(out, indent=1) + "\n")
    size = len(json.dumps(out))
    print(len(out), "rows,", size, "characters")
    counts: dict = {}
    for r in out:
        counts[r["nearer"]] = counts.get(r["nearer"], 0) + 1
    print(counts)


if __name__ == "__main__":
    main()
