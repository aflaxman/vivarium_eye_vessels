"""spec_pair.py NUMBER SEED A=FOLDER B=FOLDER ... EYES : kit and key of a comparison of versions of the deep layer (or "up" as last word: of the upper one)"""
import json, os, subprocess, sys
S = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
args = sys.argv[1:]; layer = "deep"
if args[-1] == "up": layer = "up"; args = args[:-1]
nn, seed, versions, eyes = args[0], int(args[1]), args[2:-1], args[-1].split(",")
tail = "_deep" if layer == "deep" else ""
spec = {"seed": seed, "readers": 8, "real": {n: f"{S}/real/{layer}/{n}.png" for n in ("sacconi", "singer", "terheyden", "zheng")},
        "eyes": {e: {v.split("=")[0]: f"{v.split('=')[1]}/pk_{e}{tail}.png" for v in versions} for e in eyes}}
os.makedirs(f"{S}/kits_keys", exist_ok=True); p = f"{S}/kits_keys/spec_{nn}.json"; assert not os.path.exists(p); json.dump(spec, open(p, "w"), indent=1)
subprocess.run([sys.executable, "-B", f"{S}/tools/make_rank_raw.py", p, f"/dev/shm/d/kits/rank_{nn}", f"{S}/kits_keys/rank_{nn}"], check=True)
