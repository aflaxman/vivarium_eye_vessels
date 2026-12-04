"""Two networks of one eye compared piece for piece with the anatomy judge's same_tissue.compare (unchanged),
over the field proper and over field and margin of the smaller, and byte for byte when asked.

    harness/py.sh code/compare_fields.py OUT.json NAME PREFIX_A PREFIX_B [--bytes]
Appends one entry NAME to OUT.json.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "harness"))
import mh_paths as P  # noqa: E402


def digest(path: str) -> str:
    return hashlib.md5(Path(path).read_bytes()).hexdigest()


def main() -> None:
    out_path, name, a, b = Path(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4]
    st = P.colleague("same_tissue")
    entry: dict = {"a": a, "b": b}
    for region in ("field", "saved"):
        result = st.compare(a, b, region)
        block = {}
        for way in ("a_in_b", "b_in_a"):
            w = result[way]
            block[way] = {k: w.get(k) for k in ("pieces", "without_the_same_piece", "with_another_lumen", "with_another_kind_bed_or_role", "largest_difference_of_lumen_um")}
            block[way]["without_by_bed"] = {bed: v["without"] for bed, v in w.get("by_bed (pieces that are not drawn)", {}).items()}
            block[way]["drawn_without"] = w.get("drawn_vessels", {}).get("without")
            block[way]["um_inside_the_edge (least, median, 90 %, most)"] = w.get("pieces_without_a_partner: um inside the edge of the region (least, median, 90 %, most)")
            block[way]["more_than_100um_inside"] = w.get("pieces_without_a_partner_more_than_100um_inside")
            block[way]["examples"] = w.get("examples (x, y, bed, role, um inside)")
        entry[region] = block
    if "--bytes" in sys.argv:
        entry["bytes"] = {s: digest(a + s) == digest(b + s) for s in ("_nodes.parquet", "_segments.parquet", "_layers.npz")}
    done = json.loads(out_path.read_text()) if out_path.exists() else {}
    done[name] = entry
    out_path.write_text(json.dumps(done, indent=1) + "\n")
    f, s = entry["field"], entry["saved"]
    print(name, "| field proper: pieces", f["a_in_b"]["pieces"], "without", f["a_in_b"]["without_the_same_piece"], "/", f["b_in_a"]["without_the_same_piece"], "lumen", f["a_in_b"]["with_another_lumen"], "label", f["a_in_b"]["with_another_kind_bed_or_role"],
          "| field and margin: pieces", s["a_in_b"]["pieces"], "without", s["a_in_b"]["without_the_same_piece"], "/", s["b_in_a"]["without_the_same_piece"], "lumen", s["a_in_b"]["with_another_lumen"], "label", s["a_in_b"]["with_another_kind_bed_or_role"], "| bytes", entry.get("bytes"))


if __name__ == "__main__":
    main()
