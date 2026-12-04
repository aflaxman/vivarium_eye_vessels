"""Section 5.3 again, with a stand-in built here: one row per perfused channel below q_min."""
import json, time
from types import SimpleNamespace
import numpy as np, pandas as pd
import chk_lib as L
from chk_measure import proper_crossings
from vivarium_eye_vessels.retina import ARTERY, VEIN, geometry, network
from vivarium_eye_vessels.vnv import observation, anatomy
from vivarium_eye_vessels.components.vasculature import RetinalVasculature

SEED = 2001
state, nodes = L.grow(SEED)
pts = np.asarray(state["pts"], float)
n_sites = len(pts)
g = geometry._of_eye(geometry.parameters(), state["anat"])


def stand_in(layer=0, z=0.0, vtype_of=None, only=None):
    """Rows for the channels below q_min. ``only``: 'on_terminals' keeps the rows whose
    chain hangs on a terminal of the table, 'not_on_terminals' the others."""
    frames = []
    next_id = int(nodes.index.max()) + 1
    net = L.Net(nodes)
    for v in (ARTERY, VEIN):
        tree = state["trees"][v]
        par, flow = np.asarray(tree.par), np.asarray(tree.flow)
        of = (nodes["vtype"].to_numpy() == v) & (nodes["site"].to_numpy() >= 0)
        node_at = np.full(n_sites, -1, dtype=np.int64)
        node_at[nodes["site"].to_numpy()[of]] = nodes.index.to_numpy()[of]
        terminal_at = np.zeros(n_sites, bool)
        terminal_at[net.site[of & net.terminal]] = True
        channel = np.flatnonzero(tree.attached & (par >= 0) & (node_at < 0))
        if only is not None:
            # the drawn site that each channel's chain hangs on
            cur = par[channel].copy()
            for _ in range(64):
                up = node_at[cur] < 0
                if not up.any():
                    break
                cur = np.where(up, par[cur], cur)
            on_terminal = terminal_at[cur]
            channel = channel[on_terminal] if only == "on_terminals" else channel[~on_terminal]
        ids = next_id + np.arange(len(channel))
        new_at = node_at.copy()
        new_at[channel] = ids
        frames.append(pd.DataFrame({
            "x": pts[channel, 0], "y": pts[channel, 1], "z": z,
            "parent": new_at[par[channel]],
            "radius": geometry.diameter_um(flow[channel], v, g) / 2000.0,
            "vtype": v if vtype_of is None else vtype_of,
            "layer": layer, "link": -1, "flow": flow[channel], "site": channel,
        }, index=ids))
        next_id += len(channel)
    table = pd.concat([nodes] + frames)
    table.attrs = dict(nodes.attrs)
    return table


def same_type_crossings(table):
    net = L.Net(table)
    total = 0
    for v in sorted(set(net.vtype.tolist())):
        of = np.flatnonzero(net.seg_type == v)
        i, j, _ = proper_crossings(net.p0[of], net.p1[of], net.p0[of], net.p1[of])
        ni, nj = net.seg_node[of][i], net.seg_node[of][j]
        apart = (net.parent[ni] != nj) & (net.parent[nj] != ni) & (net.parent[ni] != net.parent[nj]) & (ni < nj)
        total += int(apart.sum())
    return total


out = {}
plain = nodes
layer0 = stand_in()
layer1 = stand_in(layer=1, z=-0.05)
third = stand_in(vtype_of=3)
out["rows"] = {"as_made": len(plain), "with_channels": len(layer0), "added": len(layer0) - len(plain)}
out["same_type_crossings"] = {"as_made": same_type_crossings(plain), "layer0": same_type_crossings(layer0), "layer1": same_type_crossings(layer1), "vtype3": same_type_crossings(third)}
out["summary"] = {k: {q: network.summary(t)[q] for q in ("nodes", "length_mm", "terminals", "roots")} for k, t in (("as_made", plain), ("layer0", layer0), ("layer1", layer1), ("vtype3", third))}

extent = ((-1.5, 1.5), (-1.5, 1.5), (-0.15, 0.15))
vol = {}
for k, t in (("as_made", plain), ("layer0", layer0), ("layer1", layer1), ("vtype3", third)):
    v = network.to_volume(t, (300, 300, 30), extent)
    voxel = 0.01 ** 3
    vol[k] = {"artery_mm3": float(v[0].sum() * voxel), "vein_mm3": float(v[1].sum() * voxel), "shape": list(v.shape)}
out["to_volume_3mm_10um"] = vol

renders = {}
for frame in ("07_h", "12_h"):
    base = observation.render(plain, frame, 5)["all"]
    t0 = time.perf_counter(); observation.render(plain, frame, 5); render_s = time.perf_counter() - t0
    r = {"vessel_pixels": int(base.sum()), "shape": list(base.shape), "render_seconds": render_s}
    for other in (6, 7, 8):
        r[f"differ_with_labeller_seed_{other}"] = int((observation.render(plain, frame, other)["all"] != base).sum())
    r["differ_layer0"] = int((observation.render(layer0, frame, 5)["all"] != base).sum())
    r["differ_layer1"] = int((observation.render(layer1, frame, 5)["all"] != base).sum())
    r["differ_vtype3"] = int((observation.render(third, frame, 5)["all"] != base).sum())
    off = {"edge_jitter_px": 0.0, "edge_slow_px": 0.0, "rim_stop_thin": 0.0, "rim_stop_wide": 0.0, "vis_sigma": 0.0, "wander_px": 0.0}
    try:
        quiet = observation.render(plain, frame, 5, params=off)["all"]
        r["vessel_pixels_rules_off"] = int(quiet.sum())
        r["differ_layer0_rules_off"] = int((observation.render(layer0, frame, 5, params=off)["all"] != quiet).sum())
        r["differ_rules_off_rows_not_on_terminals"] = int((observation.render(stand_in(only="not_on_terminals"), frame, 5, params=off)["all"] != quiet).sum())
        r["differ_rules_off_rows_on_terminals"] = int((observation.render(stand_in(only="on_terminals"), frame, 5, params=off)["all"] != quiet).sum())
    except Exception as e:
        r["rules_off_error"] = f"{type(e).__name__}: {e}"
    renders[frame] = r
out["render"] = renders

t0 = time.perf_counter(); card = anatomy.anatomy_card(plain); out["anatomy_card_seconds"] = time.perf_counter() - t0
out["anatomy_card_quantities"] = len(card)
for k, t in (("layer0", layer0), ("layer1", layer1), ("vtype3", third)):
    other = anatomy.anatomy_card(t)
    changed = [q for q in card if not (card[q] == other[q] or (np.isnan(card[q]) and np.isnan(other[q])))]
    out[f"anatomy_card_changed_{k}"] = changed

fake = SimpleNamespace(n_elements=2 * n_sites, n_sites=n_sites)
for k, t in (("as_made", plain), ("layer0", layer0), ("layer1", layer1), ("vtype3", third)):
    try:
        radius = RetinalVasculature._element_radius(fake, t)
        out[f"element_radius_{k}"] = int(np.isfinite(radius).sum())
    except Exception as e:
        out[f"element_radius_{k}"] = f"{type(e).__name__}: {e}"

# veins lifted to z = 0.02 mm
lifted = plain.copy(); lifted.attrs = dict(plain.attrs)
lifted.loc[lifted["vtype"] == VEIN, "z"] = 0.02
v = network.to_volume(lifted, (300, 300, 30), extent)
out["veins_at_z_20um"] = {
    "render_identical": bool((observation.render(lifted, "07_h", 5)["all"] == observation.render(plain, "07_h", 5)["all"]).all()),
    "length_mm": network.summary(lifted)["length_mm"],
    "slice_of_most_artery_lumen": int(v[0].sum(axis=(0, 1)).argmax()),
    "slice_of_most_vein_lumen": int(v[1].sum(axis=(0, 1)).argmax()),
}
if __name__ == "__main__":
    print(json.dumps(out, indent=1))
json.dump(out, open(L.OUT / "tables.json", "w"), indent=1)
