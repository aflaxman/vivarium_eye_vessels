"""spec_saved.py NUMBER SEED A=FOLDER B=FOLDER ... EYES REFERENCES OF_EYES deep|up : kit and key of a comparison of versions with saved scans as references"""
import json, os, subprocess, sys, glob, re
S = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); a = sys.argv[1:]; nn, seed, versions, eyes, n, of, layer = a[0], int(a[1]), a[2:-4], a[-4].split(","), int(a[-3]), int(a[-2]), a[-1]
tail, kind = ("_deep", "deep") if layer == "deep" else ("", "superficial")
real = {re.findall(r"good\d{3}", f)[0]: f for f in sorted(glob.glob(f"{S}/real/aroma_open/good*_{kind}.png")) if "good062" not in f}
spec = {"seed": seed, "readers": 8, "references": n, "of_eyes": of, "real": real, "eyes": {e: {v.split("=")[0]: f"{v.split('=')[1]}/pk_{e}{tail}.png" for v in versions} for e in eyes}}
p = f"{S}/kits_keys/spec_{nn}.json"; assert not os.path.exists(p), p; json.dump(spec, open(p, "w"), indent=1)
subprocess.run([sys.executable, "-B", f"{S}/tools/make_rank_saved.py", p, f"/dev/shm/d/kits/rank_{nn}", f"{S}/kits_keys/rank_{nn}"], check=True)
