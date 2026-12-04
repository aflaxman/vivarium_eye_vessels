"""Which networks of a design are measured, and where they are.

    python manifest.py DESIGN [DESIGN_FOLDER]      prints: set <tab> name <tab> prefix <tab> parts

A design is a folder with networks/ (prefixes in the exchange format) and proto/. The delivered
networks are found by reading every NAME.json of networks/ that has its two tables: a field at the
fovea (centre (0, 0)) of 3 mm is an eye of the design, one of 6 mm the wide field. Fields the judge
built himself with a copy of the prototype are in nets/DESIGN/ (code/queue_builds.sh): the windows
at 2 mm nasal (SEED_m4), the eyes the designer never built (61xx) and, where a design delivered no
networks of the eight eyes (round 1's units), those as well. A delivered network wins over a built
one of the same eye and field.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
JUDGE = HERE.parent
OCTA = JUDGE.parents[2]
FOLDERS = {"combined": OCTA / "round3" / "combined", "units": OCTA / "design" / "units", "lobules": OCTA / "round2" / "lobules", "sprouts": OCTA / "round2" / "sprouts", "fitted": OCTA / "round2" / "fitted"}
EIGHT = tuple(range(6001, 6009))
UNSEEN = (6101, 6102, 6103, 6104)
PARTS_FOVEA3 = "basic,loops,strands,zone,directions,deep,free,wiring"
PARTS_FOVEA6 = "basic,nasal,free"  # the table reads these of a 6 mm field; the other parts take minutes there (deep: 3.5 min) and are measured on the 3 mm fields
PARTS_M4 = "nasal,strands"
PARTS_UNSEEN = "basic,strands,zone,wiring"  # the deep bed of an unseen eye adds one number (collecting venules) and takes minutes on a dense network; it was measured for units, lobules and sprouts


def fields_in(folder: Path) -> dict[tuple[int, int], Path]:
    """(seed, side in mm) -> prefix, for the fields at the fovea in a folder of networks."""
    found: dict[tuple[int, int], Path] = {}
    for path in sorted(folder.glob("*.json")):
        prefix = path.with_suffix("")
        if not Path(f"{prefix}_nodes.parquet").exists() or not Path(f"{prefix}_segments.parquet").exists():
            continue
        try:
            meta = json.loads(path.read_text())
            centre, side, seed = meta["field"]["centre"], float(meta["field"]["side"]), int(meta["seed"])
        except Exception:
            continue
        if abs(centre[0]) < 1e-9 and abs(centre[1]) < 1e-9 and abs(side - round(side)) < 1e-9:
            found.setdefault((seed, int(round(side))), prefix)
    return found


def manifest(design: str, folder: Path | None = None) -> list[tuple[str, str, Path, str]]:
    folder = folder or FOLDERS[design]
    delivered = fields_in(folder / "networks") if (folder / "networks").exists() else {}
    built = JUDGE / "nets" / design
    rows: list[tuple[str, str, Path, str]] = []
    for seed in EIGHT:
        prefix = delivered.get((seed, 3)) or built / f"{seed}_fovea3"
        rows.append(("eight_eyes_3mm", f"{seed}_fovea3", prefix, PARTS_FOVEA3))
    rows.append(("wide_6mm", "6001_fovea6", delivered.get((6001, 6)) or built / "6001_fovea6", PARTS_FOVEA6))
    for seed in EIGHT:
        rows.append(("nasal_window", f"{seed}_m4", built / f"{seed}_m4", PARTS_M4))
    for seed in UNSEEN:
        rows.append(("unseen_3mm", f"{seed}_fovea3", built / f"{seed}_fovea3", PARTS_UNSEEN))
    return rows


if __name__ == "__main__":
    design = sys.argv[1]
    folder = Path(sys.argv[2]) if len(sys.argv) > 2 else None
    for group, name, prefix, parts in manifest(design, folder):
        there = Path(f"{prefix}_segments.parquet").exists()
        print(f"{group}\t{name}\t{prefix}\t{parts}\t{'there' if there else 'MISSING'}")
