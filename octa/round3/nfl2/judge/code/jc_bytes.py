"""The same bytes from fresh processes with different PYTHONHASHSEED: every field of which there are two build records or more
(nets/nfl2/*.build.json: same eye, side, centre, halo), and my fourteen builds against the delivered networks.
    python jc_bytes.py OUT.json"""
import json, sys
from pathlib import Path
J = Path(__file__).resolve().parent.parent
groups = {}
for p in sorted((J / "nets" / "nfl2").glob("*.build.json")):
    r = json.loads(p.read_text())
    key = (r["seed"], r["side"], round(r["centre"][0], 9), round(r["centre"][1], 9), r["halo"])
    groups.setdefault(key, []).append((p.name.replace(".build.json", ""), r.get("pythonhashseed"), tuple(r["md5"][k] for k in ("_nodes.parquet", "_segments.parquet", "_layers.npz"))))
pairs, same = [], 0
for key, items in groups.items():
    seeds = {i[1] for i in items}
    if len(items) < 2 or len(seeds) < 2:
        continue
    ok = len({i[2] for i in items}) == 1
    same += ok
    pairs.append(dict(eye=key[0], side=key[1], centre=[key[2], key[3]], halo=key[4], builds=[dict(name=i[0], hashseed=i[1]) for i in items], same_bytes=ok))
d = json.loads((J / "work" / "bytes_vs_delivered.json").read_text())
out = dict(fields_built_more_than_once_here=len(pairs), of_these_the_same_bytes=same, rows=pairs, against_the_delivered=dict(pairs=d["pairs"], same=d["same"]),
           judging_eyes_among_them=sorted({p["eye"] for p in pairs if p["eye"] > 6008}))
Path(sys.argv[1]).write_text(json.dumps(out, indent=1) + "\n")
print("fields built twice or more here under different hash seeds:", len(pairs), "the same bytes:", same, "| eyes:", sorted({p["eye"] for p in pairs}), "| against the delivered:", d["same"], "of", d["pairs"])
for p in pairs:
    if not p["same_bytes"]:
        print("DIFFERENT:", p)
