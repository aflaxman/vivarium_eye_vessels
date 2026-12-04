"""Two fields of one eye compared piece for piece where they overlap, by the anatomy judge's same_tissue.compare
(loaded through the harness): python compare_fields.py SMALLER_PREFIX LARGER_PREFIX OUT.json"""
import json, sys
from pathlib import Path
H = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/harness")
sys.path.insert(0, str(H))
import mh_paths as P
st = P.colleague("same_tissue")
a, b, out = sys.argv[1:4]
res = {}
for region in ("field", "saved"):
    r = st.compare(a, b, region)
    res[region] = r
    for way in ("a_in_b", "b_in_a"):
        w = r[way]
        print(region, way, "pieces", w.get("pieces"), "without the same piece", w.get("without_the_same_piece"), "another lumen", w.get("with_another_lumen"), "another label", w.get("with_another_kind_bed_or_role"))
Path(out).write_text(json.dumps(res, indent=1, default=str) + "\n")
