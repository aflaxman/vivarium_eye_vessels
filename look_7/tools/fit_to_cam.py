"""fit_to_cam.py FIT_OUT.json CAMERA.json : the numbers of a fit as places of a preset, as drawn_random.py takes them (NAME=/path/numbers.json)."""
import json, os, sys
S = "SCRATCH"; sys.path[:0] = [S + "/tools_real"]; os.environ.setdefault("TREE", S + "/trial")
import fit9
fit9.PAIRS.update({"ev": ("removal_even", ("k", "um")), "wd": ("removal_wide", ("a", "um")), "rb": ("removal_background", ("a", "um"))})
c = fit9.places(json.load(open(sys.argv[1]))); c.pop("from", None)
json.dump(c, open(sys.argv[2], "w")); print(json.dumps(c))
