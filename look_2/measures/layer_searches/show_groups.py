"""The numbers of some groups: python show_groups.py FOLDER GROUP[,GROUP] NAME..."""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
from numbers14 import targets_14
m, sd, G = targets_14(); runs = {}
for p in sorted(Path(sys.argv[1]).glob("*.json")):
    r = json.loads(p.read_text()); runs.setdefault(r["name"], []).append(r["numbers"])
np.set_printoptions(linewidth=200, suppress=True)
for g in sys.argv[2].split(","):
    print(g); print("   prints     ", np.round(m[g], 3)); print("   spread     ", np.round(sd[g], 3))
    for n in sys.argv[3:]:
        q = np.array([v[g] for v in runs[n]], float); print(f"   {n:11s}", np.round(np.nanmean(q, 0), 3))
