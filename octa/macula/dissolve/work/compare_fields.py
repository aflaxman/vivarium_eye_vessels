"""Two fields of one eye compared piece for piece with the judge's same_tissue.compare, as the harness's rule
test does it (mh_rules), for a pair that the harness does not build: e.g. 3 mm in 6 mm.

    HARNESS/py.sh work/compare_fields.py PREFIX_SMALL PREFIX_LARGE OUT.json
"""
import json, sys
from pathlib import Path

H = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/harness")
sys.path.insert(0, str(H))
import mh_paths as P  # noqa: E402
import mh_rules as MR  # noqa: E402

small, large, out = sys.argv[1], sys.argv[2], Path(sys.argv[3])
st = P.colleague("same_tissue")
result = {"smaller": small, "larger": large}
worst = 0
for region in ("field", "saved"):
    r = st.compare(small, large, region)
    result[region] = {"box": r["box"], "smaller_in_larger": MR._summary(r["a_in_b"]), "larger_in_smaller": MR._summary(r["b_in_a"])}
    for way in (r["a_in_b"], r["b_in_a"]):
        count = (way.get("without_the_same_piece") or 0) + (way.get("with_another_lumen") or 0) + (way.get("with_another_kind_bed_or_role") or 0)
        if region == "field":
            worst = max(worst, count)
result["largest count of differing pieces in the field proper"] = worst
out.write_text(json.dumps(result, indent=1) + "\n")
for region in ("field", "saved"):
    for way in ("smaller_in_larger", "larger_in_smaller"):
        s = result[region][way]
        print(region, way, {k: s[k] for k in ("pieces", "without_the_same_piece", "with_another_lumen", "with_another_kind_bed_or_role")}, "without by bed", s["without_by_bed"])
print("largest count of differing pieces in the field proper:", worst)
