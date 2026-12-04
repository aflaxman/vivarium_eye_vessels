"""Point 5: what the code does with z, layer and link, and with rows that are not the
vessels of the two trees.

A stand-in for a capillary bed is made from what the growth state has: the perfused
channels below q_min, one row per channel, at the mesh positions of their sites, with
the caliber that the caliber law gives their flow. It is appended to the node table in
several ways, and the package's own readers are run on the result. Nothing in the
repository is changed.

Usage: experiment_tables.py [SEED]; writes cache/experiment_tables_<seed>.json
"""

from __future__ import annotations

import json
import sys
import time
from types import SimpleNamespace

import numpy as np
import pandas as pd

import common as c
from vivarium_eye_vessels.components import vessel_visualizer
from vivarium_eye_vessels.components.vasculature import RetinalVasculature
from vivarium_eye_vessels.retina import ARTERY, VEIN, VESSEL_TYPES, geometry, network
from vivarium_eye_vessels.vnv import anatomy, observation, panel

sys.path.insert(0, "/home/user/vivarium_eye_vessels/tests")
from test_retina_engine import reaches, same_type_crossings  # noqa: E402  the checks of the tests

FRAME = "07_h"  # a mask drawn in smooth strokes
FRAME_HAND = "12_h"  # a mask painted by hand: its edges wobble with random numbers


def with_channels(
    state: dict, nodes: pd.DataFrame, layer: int = 0, vtype: dict | None = None, z: float = 0.0
) -> pd.DataFrame:
    """The node table with one more row per perfused channel below q_min."""
    vtype = vtype or {ARTERY: ARTERY, VEIN: VEIN}
    g = geometry._of_eye(geometry.parameters(None), state["anat"])
    pts = state["pts"]
    n_sites = len(pts)
    site = nodes["site"].to_numpy()
    kind = nodes["vtype"].to_numpy()
    frames = [nodes]
    next_id = int(nodes.index.max()) + 1
    for vt in (ARTERY, VEIN):
        tree = state["trees"][vt]
        id_of_site = np.full(n_sites, -1, dtype=np.int64)
        at = (site >= 0) & (kind == vt)
        id_of_site[site[at]] = nodes.index.to_numpy()[at]
        low = np.flatnonzero(tree.attached & (tree.par >= 0) & (id_of_site < 0))
        ids = next_id + np.arange(len(low))
        next_id += len(low)
        id_of_site[low] = ids
        frames.append(
            pd.DataFrame(
                {
                    "x": pts[low, 0],
                    "y": pts[low, 1],
                    "z": z,
                    "parent": id_of_site[tree.par[low]],
                    "radius": geometry.diameter_um(tree.flow[low], vt, g) / 2000.0,
                    "vtype": vtype[vt],
                    "layer": layer,
                    "link": -1,
                    "flow": tree.flow[low],
                    "site": low,
                },
                index=ids,
            )
        )
    table = pd.concat(frames)
    table.attrs = dict(nodes.attrs)
    return table


def invariants(nodes: pd.DataFrame) -> dict:
    """The checks of tests/test_retina_engine.py on a node table, as numbers."""
    parent = nodes["parent"].to_numpy()
    has_parent = parent >= 0
    row_of_parent = nodes.index.get_indexer(parent[has_parent])
    vtype = nodes["vtype"].to_numpy()
    radius, flow = nodes["radius"].to_numpy(), nodes["flow"].to_numpy()
    parent_row = np.full(len(nodes), -1)
    parent_row[has_parent] = row_of_parent
    out = {
        "rows": int(len(nodes)),
        "vtypes": sorted(int(v) for v in set(vtype)),
        "vtypes_within_1_2": bool(set(vtype) <= set(VESSEL_TYPES)),
        "roots_per_vtype": {int(k): int(((vtype == k) & ~has_parent).sum()) for k in sorted(set(vtype))},
        "parent_of_another_vtype": int((vtype[row_of_parent] != vtype[has_parent]).sum()),
        "every_node_leads_to_a_root": bool((parent[reaches(parent_row)] == -1).all()),
        "wider_than_parent": int((radius[has_parent] > radius[row_of_parent] * (1 + 1e-9)).sum()),
    }
    monotone = {}
    for k in sorted(set(vtype)):
        of_kind = nodes[nodes["vtype"] == k].sort_values(["flow", "radius"])
        monotone[int(k)] = bool((np.diff(of_kind["radius"]) >= 0).all())
        at_site = of_kind[of_kind["site"] >= 0]
        out.setdefault("site_unique_per_vtype", {})[int(k)] = bool(at_site["site"].is_unique)
    out["radius_monotone_in_flow_per_vtype"] = monotone
    t0 = time.perf_counter()
    out["same_type_crossings"] = int(same_type_crossings(nodes))
    out["same_type_crossings_s"] = time.perf_counter() - t0
    return out


def readers(nodes: pd.DataFrame, state: dict, reference: dict | None) -> dict:
    """What the package's readers make of a table; ``reference`` holds the results for
    the table as the package makes it, to compare with."""
    out: dict = {}
    summary = network.summary(nodes)
    out["summary"] = {k: summary[k] for k in ("nodes", "segments", "roots", "branch_points", "terminals", "length_mm", "min_radius_mm")}
    try:
        t0 = time.perf_counter()
        volume = network.to_volume(nodes, (300, 300, 30), ((-1.5, 1.5), (-1.5, 1.5), (-0.15, 0.15)))
        out["to_volume_3mm_10um"] = {
            "s": time.perf_counter() - t0,
            "lumen_mm3_artery": float(volume[0].sum() * 1e-6),
            "lumen_mm3_vein": float(volume[1].sum() * 1e-6),
            "slices_with_lumen": int((volume.sum(axis=(0, 1, 2)) > 0).sum()),
        }
    except Exception as error:  # noqa: BLE001
        out["to_volume_3mm_10um"] = {"error": f"{type(error).__name__}: {error}"}
    for frame in (FRAME, FRAME_HAND):
        try:
            t0 = time.perf_counter()
            images = observation.render(nodes, frame, seed=5)
            took = time.perf_counter() - t0
            entry = {"s": took, "vessel_pixels": int(images["all"].sum())}
            if reference is not None:
                same = {k: bool(np.array_equal(images[k], reference["images"][frame][k])) for k in images}
                entry["identical_to_package_table"] = bool(all(same.values()))
                entry["pixels_that_differ"] = int((images["all"] != reference["images"][frame]["all"]).sum())
            out[f"render_{frame}"] = entry
            out.setdefault("images", {})[frame] = images
        except Exception as error:  # noqa: BLE001
            out[f"render_{frame}"] = {"error": f"{type(error).__name__}: {error}"}
    try:
        t0 = time.perf_counter()
        card = anatomy.anatomy_card(nodes)
        entry = {"s": time.perf_counter() - t0}
        if reference is not None:
            changed = {
                k: [reference["card"][k], v]
                for k, v in card.items()
                if not (np.isclose(v, reference["card"][k], rtol=1e-9, atol=1e-12, equal_nan=True))
            }
            entry["quantities_that_change"] = changed
        out["anatomy_card"] = entry
        out["card"] = card
    except Exception as error:  # noqa: BLE001
        out["anatomy_card"] = {"error": f"{type(error).__name__}: {error}"}
    try:
        paths = vessel_visualizer._vessel_paths(nodes)
        painted = int(np.isin(paths.piece_type, VESSEL_TYPES).sum())
        out["viewer"] = {
            "pieces": int(len(paths.piece_type)),
            "pieces_that_would_be_painted": painted,
            "capillary_channels_found_in_state": int(len(vessel_visualizer._capillary_channels(state, nodes))),
            "segments_and_length_mm": list(vessel_visualizer._segment_count_and_length(nodes)),
        }
    except Exception as error:  # noqa: BLE001
        out["viewer"] = {"error": f"{type(error).__name__}: {error}"}
    try:
        n_sites = len(state["pts"])
        fake = SimpleNamespace(n_elements=2 * n_sites, n_sites=n_sites)
        radius = RetinalVasculature._element_radius(fake, nodes)
        out["component_element_radius"] = {"elements_with_radius": int(np.isfinite(radius).sum())}
    except Exception as error:  # noqa: BLE001
        out["component_element_radius"] = {"error": f"{type(error).__name__}: {error}"}
    out["panel_eye_keys"] = panel._eye_of(nodes)
    return out


def strip(result: dict) -> dict:
    return {k: v for k, v in result.items() if k not in ("images", "card")}


def main() -> None:
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 2001
    state, nodes = c.load(seed)
    record: dict = {"seed": seed}

    record["columns_as_made"] = {
        "z_unique": sorted(float(v) for v in nodes["z"].unique()),
        "layer_unique": sorted(int(v) for v in nodes["layer"].unique()),
        "link_unique": sorted(int(v) for v in nodes["link"].unique()),
        "dtypes": {k: str(v) for k, v in nodes.dtypes.items()},
        "arteries_first": bool((np.diff(nodes["vtype"].to_numpy()) >= 0).all()),
    }

    base = readers(nodes, state, None)
    record["as_made"] = {"invariants": invariants(nodes), **strip(base)}

    variants = {
        "channels_layer0_same_vtype": with_channels(state, nodes, layer=0),
        "channels_layer1_same_vtype": with_channels(state, nodes, layer=1, z=-0.05),
        "channels_layer0_vtype3": with_channels(state, nodes, layer=0, vtype={ARTERY: 3, VEIN: 3}),
    }
    for name, table in variants.items():
        result = readers(table, state, base)
        record[name] = {"invariants": invariants(table), **strip(result)}
        keys = result["panel_eye_keys"]
        record[name]["panel_same_growth_key_as_package_table"] = sorted(set(keys) & set(base["panel_eye_keys"]))
        print(name, json.dumps(strip(result), default=float)[:1500], flush=True)

    # a table whose vessels all dive: z is read by segments and to_volume only
    tilted = nodes.copy()
    tilted.attrs = dict(nodes.attrs)
    tilted["z"] = 0.02 * (tilted["vtype"] == VEIN)
    summary = network.summary(tilted)
    record["veins_at_z_20um"] = {
        "length_mm": summary["length_mm"],
        "length_mm_as_made": base["summary"]["length_mm"],
        "render_identical": bool(
            np.array_equal(observation.render(tilted, FRAME, seed=5)["all"], base["images"][FRAME]["all"])
        ),
    }
    volume = network.to_volume(tilted, (300, 300, 30), ((-1.5, 1.5), (-1.5, 1.5), (-0.15, 0.15)))
    record["veins_at_z_20um"]["slice_of_most_artery_lumen"] = int(volume[0].sum(axis=(0, 1)).argmax())
    record["veins_at_z_20um"]["slice_of_most_vein_lumen"] = int(volume[1].sum(axis=(0, 1)).argmax())

    # a link between the two trees
    linked = nodes.copy()
    linked.attrs = dict(nodes.attrs)
    a = c.node_arrays(nodes)
    thick_a = np.flatnonzero((a["vtype"] == ARTERY) & (a["diameter_um"] > 60))[50]
    thick_v = np.flatnonzero((a["vtype"] == VEIN) & (a["diameter_um"] > 60))[50]
    thin_a = np.flatnonzero(a["terminal"] & (a["vtype"] == ARTERY))[10]
    thin_v = np.flatnonzero(a["terminal"] & (a["vtype"] == VEIN))[10]
    linked.loc[nodes.index[thick_a], "link"] = nodes.index[thick_v]
    linked.loc[nodes.index[thin_a], "link"] = nodes.index[thin_v]
    card = anatomy.anatomy_card(linked)
    record["links"] = {
        "visible_anastomoses_as_made": base["card"]["visible_anastomoses"],
        "visible_anastomoses_with_one_wide_and_one_thin_link": card["visible_anastomoses"],
        "to_volume_reads_link": False,
        "summary_segments_with_links": network.summary(linked)["segments"],
        "summary_segments_as_made": base["summary"]["segments"],
    }

    record["as_made"]["panel_eye_keys"] = [k[:60] for k in base["panel_eye_keys"]]
    for name in variants:
        record[name]["panel_eye_keys"] = [k[:60] for k in record[name]["panel_eye_keys"]]
        record[name]["panel_same_growth_key_as_package_table"] = [
            k[:40] for k in record[name]["panel_same_growth_key_as_package_table"]
        ]
    with open(c.CACHE / f"experiment_tables_{seed}.json", "w") as f:
        json.dump(record, f, indent=1, default=float)
    print(json.dumps(record["as_made"], default=float)[:2500])
    print(json.dumps(record["veins_at_z_20um"], default=float))
    print(json.dumps(record["links"], default=float))


if __name__ == "__main__":
    main()
