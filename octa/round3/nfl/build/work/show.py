import json, sys
d = json.load(open(sys.argv[1]))
g = d["growth"]; n = g["nfl"]
print("seconds of the field", d["seconds"], "peak MB", d["peak_memory_mb"], "| bed", n.get("seconds"), "| wiring", g["wiring"]["seconds"])
for k in ("starting_places", "capillaries", "joins", "links", "nerve_head", "length_in_what_is_saved_step_by_step", "made"):
    print(" ", k, n.get(k))
r = n.get("removal", {})
print("  removal", {k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()})
