"""Self-test of jm_through.py on a network drawn by hand, whose answer is known."""
import json, subprocess, sys
from pathlib import Path
import numpy as np, pandas as pd
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
pre = out / "hand"
nodes, segs = [], []
def chain(points, radius, kind, bed, role):
    first = len(nodes)
    nodes.extend(points)
    for k in range(len(points) - 1):
        segs.append((first + k, first + k + 1, radius, kind, bed, role))
    return list(range(first, first + len(points)))
# a capillary of the bed along x at depth 20 um, radius 3 um, 10 pieces of 10 um, from x = -0.05 to 0.05, y = 0
cap = chain([(-0.05 + 0.01 * k, 0.0, 0.020) for k in range(11)], 0.003, 3, 0, 9)
# (1) a drawn artery of radius 10 um across it at x = -0.03, at the same depth: the capillary runs through its lumen
chain([(-0.03, -0.03 + 0.01 * k, 0.020) for k in range(7)], 0.010, 1, 1, 0)
# (2) a superficial capillary across it at x = 0.0, 5 um deeper, radius 3 um: lumens overlap (5 < 6), neither axis inside the other (5 > 3)
chain([(0.0005, -0.03 + 0.01 * k, 0.025) for k in range(7)], 0.003, 3, 1, 3)
# (3) a superficial capillary across it at x = 0.03, 30 um deeper: nothing
chain([(0.0305, -0.03 + 0.01 * k, 0.050) for k in range(7)], 0.003, 3, 1, 3)
# (4) a link from the node at x = 0.02 down to a node of a deeper vessel: shares a node with the capillary: its first piece does not count,
#     its second piece is joined to the capillary by the first: does not count either
l0 = len(nodes); nodes.append((0.02, 0.004, 0.024)); nodes.append((0.02, 0.008, 0.028)); nodes.append((0.02, 0.016, 0.036))
segs.append((cap[7], l0, 0.003, 3, 4, 11)); segs.append((l0, l0 + 1, 0.003, 3, 4, 11)); segs.append((l0 + 1, l0 + 2, 0.003, 3, 4, 11))
# (5) a vein of radius 8 um that a second link runs through: link from far node, crossing the vein at one depth
far = chain([(0.2, 0.2, 0.030), (0.21, 0.2, 0.030), (0.22, 0.2, 0.030), (0.23, 0.2, 0.030)], 0.003, 3, 4, 11)
chain([(0.215, 0.17 + 0.01 * k, 0.030) for k in range(7)], 0.008, 2, 1, 0)
nd = pd.DataFrame(nodes, columns=["x", "y", "depth"]); nd["pressure"] = np.nan; nd.index.name = "node"
sg = pd.DataFrame(segs, columns=["a", "b", "radius", "kind", "bed", "role"]); sg["flow"] = np.nan; sg["speed"] = np.nan; sg["unit"] = -1; sg["link"] = -1
nd.to_parquet(f"{pre}_nodes.parquet"); sg.to_parquet(f"{pre}_segments.parquet")
roles = ['drawn vessel', 'precapillary arteriole', 'postcapillary venule', 'capillary', 'terminal ring', 'collecting venule', 'descending arteriole', 'ascending venule', 'capillary between beds', 'radial peripapillary capillary', 'border arcade', 'capillary between the nerve fibre bed and the superficial bed']
Path(f"{pre}.json").write_text(json.dumps({"field": {"centre": [0.0, 0.0], "side": 1.0, "margin": 0.0}, "roles": roles}))
subprocess.run([sys.executable, str(Path(__file__).parent / "jm_through.py"), str(pre), str(out / "hand.json")], check=True)
r = json.loads((out / "hand.json").read_text())["what"]
bedr, linkr = r["the nerve fibre bed"]["against"], r["links"]["against"]
checks = [
    ("bed through the drawn artery: at least one pair that runs through", bedr["a drawn artery"]["one runs through the other: pairs"] >= 1),
    ("bed pieces in the artery: 2 or 3 pieces (20 um of lumen across a line of 10 um pieces, plus radii)", 2 <= bedr["a drawn artery"]["pieces"] <= 4),
    ("bed x superficial capillary 5 um deeper: overlap", bedr["the superficial bed"]["lumens overlap: pairs"] >= 1),
    ("... and none runs through", bedr["the superficial bed"]["one runs through the other: pairs"] == 0),
    ("deepest overlap there 1 um (3 + 3 - 5)", abs(bedr["the superficial bed"]["deepest overlap (um)"] - 1.0) < 1e-6),
    ("bed against its own link: nothing (they share a node or a piece joins them)", bedr["a link"]["lumens overlap: pairs"] == 0),
    ("bed against a drawn vein: nothing", bedr["a drawn vein"]["lumens overlap: pairs"] == 0),
    ("the far link through the vein: runs through", linkr["a drawn vein"]["one runs through the other: pairs"] >= 1),
    ("links against the bed: nothing", linkr["the nerve fibre bed"]["lumens overlap: pairs"] == 0),
    ("links against the superficial bed: nothing", linkr["the superficial bed"]["lumens overlap: pairs"] == 0),
    ("pieces of the bed in the field: 10", r["the nerve fibre bed"]["pieces in the field proper"] == 10),
    ("pieces of links in the field: 6", r["links"]["pieces in the field proper"] == 6),
]
bad = [name for name, ok in checks if not ok]
print(f"{len(checks) - len(bad)} of {len(checks)} pass"); [print("FAILS:", b) for b in bad]
print(json.dumps({k: {kk: vv for kk, vv in v.items() if "pairs" in kk or kk == "pieces"} for k, v in bedr.items() if v["lumens overlap: pairs"]}))
