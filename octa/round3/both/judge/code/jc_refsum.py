"""(second agent) What a reference network of the delivered pattern loses and gains under each order (rec/ref, jd_diff.py): by bed, in what is saved.
    python jc_refsum.py"""
import glob, json, os
from pathlib import Path
J = Path(__file__).resolve().parent.parent
rows = []
for p in sorted(glob.glob(str(J / "rec" / "ref" / "D_*_e6001_*.json"))):
    r = json.load(open(p)); name = os.path.basename(p)[:-5]; _, st, eye, fld = name.split("_")
    t, a = r["taken_out (in the field before, not after)"], r["added (in the field after, not before)"]
    def bed(block, b, key="mm"):
        return block["by_bed"].get(b, {}).get(key, 0.0)
    tot = t["length_not_drawn_mm_by_bed"]
    rows.append(f"| eye 6001, {fld[0]} mm at the fovea | {'A after' if st == 'A' else 'G first, may go'} | {bed(t, 'superficial'):.2f} ({100 * bed(t, 'superficial') / tot['superficial']:.2f} % of that bed; {bed(t, 'superficial', 'mm_in_the_field_proper'):.2f} mm in the field proper) | {bed(a, 'superficial'):.2f} | "
                f"{bed(t, 'nerve fibre layer'):.1f} out, {bed(a, 'nerve fibre layer'):.1f} in | {bed(t, 'between beds'):.2f} out, {bed(a, 'between beds'):.1f} in | {bed(t, 'intermediate'):.2f}; {bed(t, 'deep'):.2f} out, {bed(a, 'intermediate'):.2f}; {bed(a, 'deep'):.2f} in | "
                f"{t['with_another_lumen']} |")
if rows:
    print("| reference network (`combined/networks`) | order | superficial bed that the reference holds and the order does not, mm | that the order holds and the reference does not, mm | bed of the nerve fibre layer, mm (round 1's out, the mended bed in) | between beds, mm (the links and ties of the mended bed in) | intermediate; deep bed, mm | pieces that both hold with another lumen |")
    print("|---|---|---|---|---|---|---|---|")
    print("\n".join(rows))
else:
    print("(no record yet)")
