"""(second agent) One line per same-tissue record of rec/same: pieces, pieces without the same piece (both ways), other lumen, other label, how far inside what is saved, by bed.
    python jc_samesum.py"""
import glob, json, os
from pathlib import Path
J = Path(__file__).resolve().parent.parent
tot = bad = 0
for f in sorted(glob.glob(str(J / "rec" / "same" / "*.json"))):
    r = json.load(open(f))
    a, b = r["a_in_b"], r["b_in_a"]
    n_bad = a["without_the_same_piece"] + b["without_the_same_piece"] + a["with_another_lumen"] + a["with_another_kind_bed_or_role"]
    tot += 1
    bad += n_bad > 0
    extra = ""
    if n_bad:
        keys = [k for k in a if k not in ("pieces", "without_the_same_piece", "with_another_lumen", "with_another_kind_bed_or_role", "largest_distance_of_matched_ends_mm", "pieces_written_twice_in_this_network", "of_these_within_1um_of_a_piece_of_the_other")]
        extra = " | a: " + json.dumps({k: a[k] for k in keys})[:700] + " | b: " + json.dumps({k: b[k] for k in keys})[:700]
    print(f"{os.path.basename(f)[:-5]:38s} box {r['box']} pieces {a['pieces']}/{b['pieces']} without {a['without_the_same_piece']}+{b['without_the_same_piece']} lumen {a['with_another_lumen']} label {a['with_another_kind_bed_or_role']}" + ("  THE SAME" if not n_bad else "  NOT THE SAME" + extra))
print(tot, "comparisons,", bad, "not the same")
