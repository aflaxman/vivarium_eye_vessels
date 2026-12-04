"""exp.py SEED PREFIX PARAMS_JSON [SIDE CX CY] : build one field with changes to beds.PARAMS (an experiment; the prototype's files are not touched)"""
import json, sys, time, resource
import assemble as A
seed, prefix, params = int(sys.argv[1]), sys.argv[2], json.loads(sys.argv[3])
side = float(sys.argv[4]) if len(sys.argv) > 4 else 3.0
centre = (float(sys.argv[5]), float(sys.argv[6])) if len(sys.argv) > 6 else (0.0, 0.0)
t = time.time()
res = A.make(seed, centre, side, 0.4, prefix=prefix, params=params)
s = res["meta"]["growth"]
print(json.dumps(dict(seconds=round(time.time() - t, 1), segments=len(res["segments"]), peak_mb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024),
                      mm={k: round(s[k]["length_mm"]) for k in ("svp", "icp", "dcp")}, under=s.get("capillaries_under_an_artery"), wiring={k: v for k, v in s["wiring"].items() if k in ("share_of_the_length_not_drawn_in_what_is_saved", "left_standing_on_no_way_in_what_is_saved", "what_is_saved_decided_otherwise_with_a_box_smaller_by_mm")})))
