"""same_tab.py FILE...: one line per result of jcode/same_tissue.py (the same tissue in two fields)."""
import json
import sys

for path in sys.argv[1:]:
    try:
        d = json.load(open(path))
    except Exception as error:  # noqa: BLE001
        print(path, "unreadable:", error)
        continue
    out = []
    for way in ("a_in_b", "b_in_a"):
        w = d[way]
        out.append(f"{way}: {w['pieces']} pieces, without the same piece {w['without_the_same_piece']}, another lumen {w['with_another_lumen']}, "
                   f"another kind/bed/role {w['with_another_kind_bed_or_role']}, twice {w['pieces_written_twice_in_this_network']}")
        bad = {k: (v["without"], v["another_lumen"]) for k, v in w["by_bed (pieces that are not drawn)"].items() if v["without"] or v["another_lumen"]}
        if bad:
            out.append(f"   by bed (without, another lumen): {bad}")
    print(path.split("/")[-1], d["region"], d["box"])
    for line in out:
        print("   ", line)
