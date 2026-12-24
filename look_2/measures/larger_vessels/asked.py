import json, pickle, sys
nd, sg, meta, grid = pickle.load(open(sys.argv[1], "rb"))
print(sorted(meta)); s = meta.get("side_trees") or meta.get("description", {}).get("side_trees"); print(type(s)); print(json.dumps(s, default=str)[:3500])
print(json.dumps({k: v for k, v in meta.items() if "dens" in k or "bed" in k}, default=str)[:3000])
