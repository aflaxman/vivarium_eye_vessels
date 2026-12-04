"""Extra rows and columns through save_network / load_network, and the link column."""
import json, tempfile
from pathlib import Path
import numpy as np, pandas as pd
import chk_lib as L
from vivarium_eye_vessels.retina import network, ARTERY, VEIN
from vivarium_eye_vessels.vnv import anatomy

state, nodes = L.grow(2001)
out = {}
extra = nodes.iloc[:50].copy()
extra.index = np.arange(len(nodes), len(nodes) + 50)
extra["vtype"] = 3
extra["layer"] = 2
extra["parent"] = -1
table = pd.concat([nodes, extra])
table["plexus"] = np.where(table["vtype"] == 3, 2, 0)
table["depth_um"] = np.linspace(0.0, 120.0, len(table))
table.attrs = dict(nodes.attrs)
with tempfile.TemporaryDirectory() as tmp:
    for suffix in (".parquet", ".csv"):
        paths = network.save_network(table, Path(tmp) / f"eye{suffix}", metadata={"capillaries": "stand-in"})
        back = network.load_network(paths[0])
        same = list(back.columns) == list(table.columns) and all(
            np.allclose(back[c].to_numpy(dtype=float), table[c].to_numpy(dtype=float), rtol=0, atol=1e-12, equal_nan=True) for c in table.columns
        )
        exact = all(np.array_equal(back[c].to_numpy(), table[c].to_numpy()) for c in table.columns)
        description = json.load(open(paths[1]))
        out[suffix] = {"columns_and_values_back": bool(same), "bitwise": bool(exact), "index_back": bool(np.array_equal(back.index.to_numpy(), table.index.to_numpy())), "metadata_entry_in_description": description.get("capillaries"), "anatomy_in_description": sorted(description["anatomy"]), "summary_nodes": description["summary"]["nodes"]}
# links: one from an artery wider than 60 um to a vein, one from an arterial terminal to a venous terminal
net = L.Net(nodes)
linked = nodes.copy(); linked.attrs = dict(nodes.attrs)
wide_a = np.flatnonzero((net.vtype == ARTERY) & (net.diam_um > 60) & (net.parent >= 0))[100]
vein_any = np.flatnonzero((net.vtype == VEIN) & (net.diam_um > 60))[100]
term_a = np.flatnonzero((net.vtype == ARTERY) & net.terminal)[10]
term_v = np.flatnonzero((net.vtype == VEIN) & net.terminal)[10]
linked.iloc[wide_a, linked.columns.get_loc("link")] = nodes.index[vein_any]
linked.iloc[term_a, linked.columns.get_loc("link")] = nodes.index[term_v]
out["visible_anastomoses"] = {"as_made": anatomy.anatomy_card(nodes)["visible_anastomoses"], "with_one_wide_and_one_thin_link": anatomy.anatomy_card(linked)["visible_anastomoses"]}
out["summary_segments"] = {"as_made": network.summary(nodes)["segments"], "with_links": network.summary(linked)["segments"]}
v0 = network.to_volume(nodes, (100, 100, 10)); v1 = network.to_volume(linked, (100, 100, 10))
out["to_volume_reads_link"] = bool(not np.array_equal(v0, v1))
print(json.dumps(out, indent=1))
