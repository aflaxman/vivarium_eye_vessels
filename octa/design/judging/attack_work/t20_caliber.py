"""T20: test 20 of the specification says "a seed grown with eye_caliber_sd 0 and with 0.2 has the
same trees and other calibres: the same flags". Is the node table the same rows in both?"""
import json, time
import numpy as np
from vivarium_eye_vessels.retina import plexus, network
out = {}
tables = {}
for sd in (0.0, 0.2):
    t = time.time()
    state = plexus.run(57, {"eye_caliber_sd": sd})
    nodes = network.vessel_network(state, 57)
    tables[sd] = nodes
    out[str(sd)] = dict(rows=int(len(nodes)), caliber=float(state["anat"]["eye"]["caliber"]), seconds=round(time.time() - t, 1),
                        flow_sum=float(nodes["flow"].sum()), kept=int((nodes["flow"] >= 0.205).sum()))
a, b = tables[0.0], tables[0.2]
out["same_number_of_rows"] = len(a) == len(b)
if len(a) == len(b):
    out["same_parent"] = bool((a["parent"].to_numpy() == b["parent"].to_numpy()).all())
    out["same_flow"] = bool((a["flow"].to_numpy() == b["flow"].to_numpy()).all())
    out["same_site"] = bool((a["site"].to_numpy() == b["site"].to_numpy()).all())
    out["largest_move_um"] = float(1e3 * np.hypot(a["x"] - b["x"], a["y"] - b["y"]).max())
else:
    sa, sb = a[a["site"] >= 0], b[b["site"] >= 0]
    out["site_rows"] = [int(len(sa)), int(len(sb))]
    out["same_sites_drawn"] = bool(set(zip(sa["site"], sa["vtype"])) == set(zip(sb["site"], sb["vtype"])))
print(json.dumps(out, indent=1)); json.dump(out, open("t20_caliber.json", "w"), indent=1)
