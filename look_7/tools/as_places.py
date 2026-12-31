"""as_places.py NUMBERS.json : the numbers of a fit (fit_cam.py) as places of a preset, on one line, for draw.py"""
import json, sys
n = json.load(open(sys.argv[1]))
for short, field in (("bw", "display.background_wide"), ("lb", "display.local_background"), ("near", "noise_beside_flow")):
    if short + ".a" in n:
        a, um = n.pop(short + ".a"), n.pop(short + ".um")
        if a > 0: n[field] = [a, um]
print(json.dumps(n))
