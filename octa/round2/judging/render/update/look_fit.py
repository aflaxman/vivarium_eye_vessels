"""Print the candidates of a grid step of fit_vl.py: python -I -B look_fit.py DEVICE [inner|outer] [N]"""
import json, sys
name, step, n = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else "inner"), int(sys.argv[3]) if len(sys.argv) > 3 else 12
r = json.load(open(f"out/fit_vl_{name}.json"))
slab = "superficial" if step == "inner" else "deep"
st = r[step]
keys = ["cont_floor_level", "cont_floor_grain", "extra_absres_mean", "extra_absres_p90", "cont_black_share", "cont_specks_per_mm2_0.4", "ring_mean_rel", "ring_sd_rel", "ring_black_share", "grey_black_share", "zone_mean_rel", "zone_sd_rel", "zone_black_share", "zone_p95_rel"]
cont, extra = r["continuity_reference"][slab], json.load(open("out/real_floor_extra.json"))[name][slab]
judge = json.load(open("../out/real_reference.json"))[name]["slabs"][slab]
def real(k):
    t = cont.get(k[5:]) if k.startswith("cont_") else (extra.get(k[6:]) if k.startswith("extra_") else judge.get(k))
    return t["median"] if t else float("nan")
print("targets:", st["targets"])
print("real".ljust(46), " ".join(f"{real(k):8.4g}" for k in keys))
print(" " * 46, " ".join(k.replace("cont_", "").replace("extra_", "").replace("_per_mm2", "")[:8].rjust(8) for k in keys))
for c in sorted(st["candidates"], key=lambda c: c["cost"])[:n]:
    label = ", ".join(f"{k.split('.')[-1]} {v:g}" for k, v in c["numbers"].items() if k != "white")
    print(f"{label[:36]:36s} {c['cost']:8.2f}", " ".join(f"{c['rendered'].get(slab + '.' + k, float('nan')):8.4g}" for k in keys))
if "best_in_the_family_of_the_specification" in st:
    c = st["best_in_the_family_of_the_specification"]
    label = "family: " + ", ".join(f"{k.split('.')[-1]} {v:g}" for k, v in c["numbers"].items())
    print(f"{label[:36]:36s} {c['cost']:8.2f}", " ".join(f"{c['rendered'].get(slab + '.' + k, float('nan')):8.4g}" for k in keys))
