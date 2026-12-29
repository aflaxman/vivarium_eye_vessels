"""to_places.py FIT_OUT.json OUT.json : the numbers of a fit (fit9.py) as places of a preset with the forms that the package has, for drawn.py and unseen.py."""
import json, sys
sys.path.insert(0, "SCRATCH/tools_real")
import fit9
n = json.load(open(sys.argv[1])); n = n.get("numbers", n); f = n.pop("from", None); p = fit9.places(n)
if f: p["display.background_from"] = f
json.dump(p, open(sys.argv[2], "w"), indent=1); print(json.dumps(p)[:1800])
