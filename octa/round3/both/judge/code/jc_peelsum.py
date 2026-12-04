"""(second agent) the peel counts of rec/peel (jb_peel.py), one line each"""
import glob, json, os
from pathlib import Path
J = Path(__file__).resolve().parent.parent
rows = []
for p in sorted(glob.glob(str(J / "rec" / "peel" / "*.json"))):
    r = json.load(open(p)); name = os.path.basename(p)[:-5]
    rows.append(f"{name}: {r['peeled_pieces']} pieces, {r['peeled_mm']} mm in {r['rounds']} rounds ({r['in_what_is_saved']['pieces']} pieces in what is saved)")
print("  Counted on more fields by me (state_eye_field): " + ("; ".join(rows) if rows else "none yet") + ".")
