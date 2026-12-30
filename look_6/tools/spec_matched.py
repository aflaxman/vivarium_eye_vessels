"""spec_matched.py NUMBER SEED up|deep EYES NAME=FOLDER ... : a kit beside the four published pictures (make_rank_raw.py), every reader all eyes -> /dev/shm/d/kits/rank_NUMBER, kits_keys/rank_NUMBER/key.json"""
import json, subprocess, sys
S = "SCRATCH"
number, seed, layer, eyes = sys.argv[1:5]; tail = "" if layer == "up" else "_deep"
spec = {"seed": int(seed), "readers": 8, "real": {n: f"{S}/real/{layer}/{n}.png" for n in ("sacconi", "singer", "terheyden", "zheng")},
        "eyes": {e: {name: f"{folder}/pk_{e}{tail}.png" for name, _, folder in (a.partition("=") for a in sys.argv[5:])} for e in eyes.split(",")}}
json.dump(spec, open(f"{S}/kits_keys/spec_{number}.json", "w"))
subprocess.run([sys.executable, "-B", f"{S}/tools/make_rank_raw.py", f"{S}/kits_keys/spec_{number}.json", f"/dev/shm/d/kits/rank_{number}", f"{S}/kits_keys/rank_{number}"], check=True)
