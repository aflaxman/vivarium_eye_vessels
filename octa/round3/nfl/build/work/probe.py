"""A probe: one field built with other numbers of the bed (a network changed for a test; never delivered).

    probe.py NAME SEED SIDE CX CY KEY=VALUE [KEY=VALUE ...]     -> work/probes/NAME (the four files) and its record
KEY is an entry of beds.PARAMS["nfl"]; VALUE is read as JSON, else as a word."""
import json, sys, time
from pathlib import Path
import assemble as A
from beds import PARAMS

name, seed, side, cx, cy = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])
change = {}
for item in sys.argv[6:]:
    k, v = item.split("=", 1)
    assert k in PARAMS["nfl"], k
    try:
        change[k] = json.loads(v)
    except ValueError:
        change[k] = v
out = Path(__file__).resolve().parent / "probes"
out.mkdir(exist_ok=True)
t = time.time()
res = A.make(seed, (cx, cy), side, 0.4, prefix=str(out / name), params={"nfl": {**PARAMS["nfl"], **change}})
rec = res["meta"]["growth"]["nfl"]
(out / f"{name}.record.json").write_text(json.dumps(dict(probe=name, changed=change, seconds=round(time.time() - t, 1), nfl=rec), indent=1, default=str))
print(name, change, "seconds", round(time.time() - t, 1))
print(" ", rec["length_in_what_is_saved_step_by_step"])
print("  capillaries", rec["capillaries"], "| joins", rec["joins"].get("joins"), "| links", rec["links"].get("links"))
print("  removal", {k: v for k, v in rec["removal"].items() if k in ("share_of_the_bed_taken_out_in_what_is_saved", "widest_branch_taken_out_mm", "left_standing_on_no_way_in_what_is_saved")})
