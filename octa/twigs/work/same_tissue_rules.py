"""Every rule on the 3 mm field and on the 6 mm field of eye 6001: are the pieces of the 3 mm field proper the same?"""
import json, sys, time, resource
import twigs as T, eyes, same_tissue as S
R2 = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round2"
pairs = {"lobules": (R2 + "/lobules/networks/6001_fovea3mm", R2 + "/lobules/networks/6001_fovea6mm"), "fitted": (R2 + "/fitted/networks/6001_fovea3mm", R2 + "/fitted/networks/6001_fovea6mm")}
rules = sys.argv[2:] or ["T0", "T1", "T1cap", "T2", "T3", "T6", "T1+T6", "T1+T6+T3", "T1@20", "T1+T6+T3@20"]
import os
eye = eyes.node_table(6001)
out = json.load(open("work/same_tissue_6001.json")) if os.path.exists("work/same_tissue_6001.json") else {}
for design in [sys.argv[1]] if len(sys.argv) > 1 else list(pairs):
    small, large = T.load(pairs[design][0]), T.load(pairs[design][1])
    base = S.compare(small, large)
    print(design, "as delivered:", base, flush=True)
    out.setdefault(design, {})["as delivered"] = base
    for rule in rules:
        t = time.time(); a = T.apply(small, rule, eye); t3 = time.time() - t
        t = time.time(); b = T.apply(large, rule, eye); t6 = time.time() - t
        c = S.compare(a, b)
        c["seconds_3mm"], c["seconds_6mm"] = round(t3, 2), round(t6, 2)
        c["t3_small"], c["t3_large"] = a.meta.get("t3"), b.meta.get("t3")
        out[design][rule] = c
        print(f"  {rule:14s} 3 mm {t3:4.1f} s, 6 mm {t6:4.1f} s | small in large: drawn {c['small_in_large']['drawn']} other {c['small_in_large']['other']} | large in small: drawn {c['large_in_small']['drawn']} other {c['large_in_small']['other']}", flush=True)
    json.dump(out, open("work/same_tissue_6001.json", "w"), indent=1)
print("peak MB", round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024))
