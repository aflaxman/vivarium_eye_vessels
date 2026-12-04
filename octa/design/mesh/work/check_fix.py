"""Does the corrected density rule of the superficial bed change what the population run measured?"""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, sys.argv[1])
import population
rows = {}
for path in Path(sys.argv[2]).glob("*.jsonl"):
    for line in path.read_text().splitlines():
        if line.strip():
            r = json.loads(line)
            rows[r["seed"]] = r
for seed in (1, 2, 7, 20):
    if seed not in rows:
        print(seed, "not measured yet"); continue
    new = population.measure_eye(seed)
    old = rows[seed]
    worst = ("", 0.0)
    for k, v in old.items():
        if k.startswith("seconds"):
            continue
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            d = abs(float(new[k]) - float(v))
            if d > worst[1]:
                worst = (k, d)
        elif isinstance(v, dict):
            for kk, vv in v.items():
                if isinstance(vv, (int, float)) and abs(float(new[k][kk]) - float(vv)) > worst[1]:
                    worst = (k + "." + kk, abs(float(new[k][kk]) - float(vv)))
    print("seed", seed, "largest difference", worst, "area", old["area"], new["area"])
