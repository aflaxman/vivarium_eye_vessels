"""Round 3, judge A: how far does the removal of vessels on no way (wire.prune_dead) reach by its own check?

    python r3prune_reach.py PROTO_DIR OUT.json SEED [SEED ...]

The prototype runs its removal again on the built graph cut smaller by `prune_check_shrink` on every side and
counts the pieces of what is saved that are then decided otherwise (0.3 mm by default: a cut 0.7 mm outside
the saved edge). Here the default 3 mm field of each eye is built once with the cuts 0.3 to 0.95 mm, that is
0.7 down to 0.05 mm outside the saved edge; nothing else is changed and nothing is written but the counts.
A count above 0 at a cut d mm outside the saved edge means that the removal reaches farther than d.
"""
import json
import sys
from pathlib import Path

proto, out_path, seeds = Path(sys.argv[1]).resolve(), Path(sys.argv[2]), [int(s) for s in sys.argv[3:]]
sys.path.insert(0, str(proto))
import assemble as A  # noqa: E402

SHRINK = (0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 0.95)
result = json.loads(out_path.read_text()) if out_path.exists() else {}
for seed in seeds:
    if str(seed) in result:
        continue
    res = A.make(seed, (0.0, 0.0), 3.0, 0.4, prefix=None, params={"prune_check_shrink": SHRINK})
    w = res["meta"]["growth"]["wiring"]
    halo = float(res["meta"]["built"]["halo"])
    checks = w["what_is_saved_decided_otherwise_with_a_box_smaller_by_mm"]
    result[str(seed)] = {
        "halo_mm": halo, "taken_out_of_what_is_saved_mm": w.get("taken_out_of_what_is_saved_mm"), "widest_part_taken_out_that_touches_what_is_saved_mm": w.get("widest_such_part_mm_across"),
        "by_cut": {f"{halo - float(k):.2f} mm outside the saved edge": {"pieces": v["pieces"], "mm": round(v["mm"], 4), "by_bed": v["by_bed"], "where": v["where"]} for k, v in checks.items()},
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(result, indent=1) + "\n")
    print(seed, {k: v["pieces"] for k, v in result[str(seed)]["by_cut"].items()}, flush=True)
