"""The capillary beds and the depth of every vessel of one field of one eye.

    python build.py SEED CX CY SIDE OUT_PREFIX

makes the network of the field (centre CX, CY and side SIDE in mm) of the eye of SEED in the
interchange format: the arterioles and venules of the node table with their depth, the
channels below the drawn level as terminal arterioles and venules, four capillary beds as
planar meshes fixed in the tissue, the vessels that connect them, and the flow.
"""

from __future__ import annotations

import json
import resource
import sys
import time
from typing import Any

import numpy as np
import pandas as pd
from scipy import sparse
from scipy.sparse import csgraph
from scipy.sparse.linalg import spsolve
from scipy.spatial import cKDTree

import hashing
import interchange as ix
import layers as layer_model
import mesh as mesh_model
import trees as tree_model
from grow import grown
from vivarium_eye_vessels.retina import ARTERY, VEIN, geometry

# roles of a segment (column "role")
TREE, CHANNEL, CAPILLARY, A1, V1, DIVE, ICP_VENULE, COLLECTING, FEEDER, LINK, SPOKE = range(11)
ROLE_NAMES = ("tree", "channel", "capillary", "a1", "v1", "dive", "icp_venule", "collecting", "feeder", "link", "spoke")
BED_STREAM = {"rpc": 300, "svp": 400, "icp": 500, "dcp": 600}
BED_CODE = {"rpc": ix.NFL_BED, "svp": ix.SUPERFICIAL, "icp": ix.INTERMEDIATE, "dcp": ix.DEEP}

PARAMS: dict[str, Any] = {
    "margin": 0.4,  # mm of network kept around the field
    "halo": 0.5,  # mm built beyond that and thrown away: the reach of the rules
    "min_density": 4.0,  # mm per mm^2: below it a bed is not made (its seeds would be further apart than the halo allows)
    "max_radius": 0.22,  # mm, the exclusion radius of the seeds at that density
    "total_flow_ul_min": 44.0,  # whole retina; 33 to 49 in twelve studies
    "capillary_um": (6.5, 0.18, 4.2, 9.5),  # lumen: mean, log sd within an eye, limits
    "cfz_um": (44.0, 14.0, 18.0),  # capillary-free zone beside an artery: width for wide arteries, lumen at which it starts, scale
    "cfz_from_faz": 0.12,  # mm: within this distance of the outline of the avascular zone arterioles have no zone
    "vein_gap_um": 3.0,  # the superficial mesh stays this far from the wall of a vein
    "big_vein_um": 40.0,  # veins from this lumen on are obstacles of the superficial mesh
    "density_noise": (0.16, (0.25, 0.4, 0.7)),  # sd and wavelengths (mm) of the patchiness of every bed
    "svp": {"kappa": 1.5, "stars": (0.15, 0.40, 0.30, 0.15), "pair": 0.5, "wobble": (0.006, (0.035, 0.06, 0.1)), "c": 1.50, "absorb": 0.15, "ring_kappa": 1.7, "ring_width": 0.10, "of_layer": 1.20, "rounds": 2, "ring_void": 0.014},
    "icp": {"kappa": 1.2, "stars": (0.05, 0.25, 0.35, 0.35), "pair": 0.7, "wobble": (0.009, (0.03, 0.05, 0.09)), "c": 1.37, "rounds": 3},
    "dcp": {"kappa": (1.15, 2.6, 0.20), "stars": (0.05, 0.30, 0.35, 0.30), "pair": 0.7, "wobble": (0.007, (0.035, 0.06, 0.1)), "c": 1.42, "rounds": 3},
    "rpc": {"kappa": 6.0, "stars": (0.45, 0.40, 0.15, 0.0), "pair": 0.2, "wobble": (0.003, (0.05, 0.09, 0.15)), "c": 1.62, "cell": 0.008, "cfz_share": 0.5},
    # wiring
    "icp_only": 0.21,  # arteriolar pathways that dive to the intermediate bed without feeding the superficial one (An 2020; Cabral 2022)
    "dive_share": 0.40,  # sites of the other pathways that also send a branch down
    # venous pathways by the beds they drain: (superficial, intermediate, deep): share (mean of An 2020 and Cabral 2022)
    "venous_patterns": (((1, 0, 0), 0.33), ((1, 1, 0), 0.245), ((1, 1, 1), 0.155), ((0, 1, 1), 0.18), ((0, 1, 0), 0.05), ((0, 0, 1), 0.025), ((1, 0, 1), 0.015)),
    "venule_share": 0.3,  # sites of a pathway, beside its first, that also take an intermediate venule
    "vortex_min": 0.20,  # mm, least distance between two collecting venules of the deep bed
    "feeder_radius": 0.15,  # mm, exclusion between the terminal arterioles that feed the deep bed
    "feeder_clear": 0.12,  # mm that they keep from a collecting venule
    "link_radius": 0.09,  # mm, exclusion between capillary links of the superficial and the intermediate bed
    "port_separation": 0.18,  # mm between a feeding and a draining port of one bed
    "port_spacing": 0.035,  # mm between two ports of one kind in one bed
    "cross": {"svp": (0.85, 0.40, 0.45), "icp": (0.75, 0.40, 0.45), "dcp": (0.90, 0.45, 0.45), "rpc": (0.0, 0.4, 0.45)},  # cross strands: chance, threshold, reach (mm)
    "port_reach": 0.11,  # mm from a vessel to the mesh node it is tied to
    "port_levels": 2,  # a site has ports if it is on a drawn vessel or this many channels from one
    "stub_longest": 0.065,  # mm that a terminal arteriole or venule runs towards the site of its channel
    "vortex_along": 0.4,  # the collecting venule of a site off its venule starts this share of the way to the site
    "rpc_port_share": 1.0,
    "rpc_riser_radius": 0.12,  # mm, exclusion between the capillaries that tie the radial bed to the superficial one
    "connector_um": {"a1": 7.5, "v1": 8.5, "dive": 8.0, "icp_venule": 9.0, "collecting": 16.0, "feeder": 7.5},
    "collecting_tree": (0.25, 0.10, 0.25, 2.3, 1.3),
    "draining_tree": (0.15, 0.08, 0.25, 1.6, 1.25),  # the same towards the venules of the other beds
    "feeding_tree": (0.12, 0.08, 0.25, 1.5, 1.25),  # and from the terminal arterioles  # reach along the mesh (mm), drained length at which a strand starts to widen (mm), power, largest factor, factor from which it is a venule
    # blood
    "haematocrit": 0.40,
    "plasma_cp": 1.2,
    "venous_mmhg": 17.0,
    "supply_reach": 0.4,  # mm: the demand of a site whose arteriole has no port goes to the nearest arteriole that has one
}


# ----------------------------------------------------------------------------------------------
# the network under construction
# ----------------------------------------------------------------------------------------------
class Net:
    def __init__(self) -> None:
        self.xy: list[np.ndarray] = []
        self.depth: list[np.ndarray] = []
        self.count = 0
        self.seg: dict[str, list[np.ndarray]] = {k: [] for k in ("a", "b", "radius", "kind", "bed", "role", "strand", "path")}
        self.strands = 0

    def nodes(self, xy: np.ndarray, depth: np.ndarray) -> np.ndarray:
        xy = np.atleast_2d(np.asarray(xy, dtype=float))
        ids = self.count + np.arange(len(xy))
        self.xy.append(xy)
        self.depth.append(np.broadcast_to(np.asarray(depth, dtype=float), (len(xy),)).copy())
        self.count += len(xy)
        return ids

    def segments(self, a, b, radius, kind, bed, role, strand=-1, path=-1) -> None:
        a = np.atleast_1d(np.asarray(a, dtype=np.int64))
        n = len(a)
        if n == 0:
            return
        self.seg["a"].append(a)
        self.seg["b"].append(np.atleast_1d(np.asarray(b, dtype=np.int64)))
        for name, value, dtype in (("radius", radius, float), ("kind", kind, np.int8), ("bed", bed, np.int8), ("role", role, np.int8), ("strand", strand, np.int64), ("path", path, np.int64)):
            self.seg[name].append(np.broadcast_to(np.asarray(value, dtype=dtype), (n,)).copy())

    def new_strands(self, count: int) -> np.ndarray:
        ids = self.strands + np.arange(count)
        self.strands += count
        return ids

    def tables(self) -> tuple[pd.DataFrame, pd.DataFrame]:
        xy = np.vstack(self.xy)
        nodes = pd.DataFrame({"x": xy[:, 0], "y": xy[:, 1], "depth": np.concatenate(self.depth)})
        segs = pd.DataFrame({k: np.concatenate(v) for k, v in self.seg.items()})
        return nodes, segs


class VesselField:
    """Points along the arterioles and venules, for distances and directions."""

    def __init__(self, xy: np.ndarray, diameter_um: np.ndarray, artery: np.ndarray) -> None:
        self.xy, self.d, self.artery = xy, diameter_um, artery
        self.tree = {True: cKDTree(xy[artery]) if artery.any() else None, False: cKDTree(xy[~artery]) if (~artery).any() else None}
        self.bins: dict[bool, list[tuple[cKDTree, np.ndarray]]] = {True: [], False: []}
        for kind in (True, False):
            of_kind = artery == kind
            for lo, hi in ((0, 12), (12, 20), (20, 40), (40, 80), (80, 1e9)):
                pick = of_kind & (diameter_um >= lo) & (diameter_um < hi)
                if pick.any():
                    self.bins[kind].append((cKDTree(xy[pick]), diameter_um[pick]))

    def nearest(self, pts: np.ndarray, artery: bool) -> tuple[np.ndarray, np.ndarray]:
        """Distance to the nearest vessel of the kind and the unit vector from it to the point."""
        tree = self.tree[artery]
        if tree is None:
            return np.full(len(pts), np.inf), np.zeros((len(pts), 2))
        dist, idx = tree.query(pts)
        away = pts - self.xy[self.artery == artery][idx]
        return dist, away / np.maximum(dist, 1e-9)[:, None]

    def beyond_zone(self, pts: np.ndarray, artery: bool, width_um) -> np.ndarray:
        """Distance (mm) of each point beyond the zone that a vessel of the kind keeps free:
        its radius plus ``width_um(diameter)``; negative inside the zone."""
        out = np.full(len(pts), np.inf)
        for tree, diameter in self.bins[artery]:
            dist, idx = tree.query(pts, distance_upper_bound=0.3)
            d = diameter[np.minimum(idx, len(diameter) - 1)]
            out = np.minimum(out, dist - (0.5 * d + width_um(d)) / 1000.0)
        return out


def sample_lines(a: np.ndarray, b: np.ndarray, step: float = 0.008) -> tuple[np.ndarray, np.ndarray]:
    """Points along the segments a -> b about ``step`` apart, and the segment of each."""
    length = np.linalg.norm(b - a, axis=1)
    count = np.maximum(np.ceil(length / step).astype(np.int64), 1)
    which = np.repeat(np.arange(len(a)), count)
    local = np.arange(len(which)) - np.repeat(np.concatenate([[0], np.cumsum(count)[:-1]]), count)
    t = (local + 0.5) / count[which]
    return a[which] + t[:, None] * (b[which] - a[which]), which


def relative_viscosity(d_um: np.ndarray, hd: float) -> np.ndarray:
    """In vivo viscosity law of Pries and Secomb (2005) as printed in Secomb and Pries 2013."""
    d = np.maximum(np.asarray(d_um, dtype=float), 3.0)
    mu45 = 6.0 * np.exp(-0.085 * d) + 3.2 - 2.44 * np.exp(-0.06 * d**0.645)
    c = (0.8 + np.exp(-0.075 * d)) * (-1.0 + 1.0 / (1.0 + 1e-11 * d**12)) + 1.0 / (1.0 + 1e-11 * d**12)
    wall = (d / (d - 1.1)) ** 2
    return (1.0 + (mu45 - 1.0) * ((1.0 - hd) ** c - 1.0) / ((1.0 - 0.45) ** c - 1.0) * wall) * wall


# ----------------------------------------------------------------------------------------------
# the model
# ----------------------------------------------------------------------------------------------
def make_network(
    seed: int,
    centre: tuple[float, float],
    side: float,
    params: dict[str, Any] | None = None,
    with_flow: bool = True,
    eye: tuple[dict, pd.DataFrame] | None = None,
) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any]]:
    p = dict(PARAMS, **(params or {}))
    clock = {"start": time.time()}
    state, table = eye if eye is not None else grown(seed)
    anat = state["anat"]
    L = layer_model.Layers(seed, anat)
    T = tree_model.read(state, table, p["total_flow_ul_min"])
    caliber = float(anat["eye"]["caliber"])
    clock["eye"] = time.time()

    half = side / 2 + p["margin"]
    out_box = (centre[0] - half, centre[1] - half, centre[0] + half, centre[1] + half)
    build_box = (out_box[0] - p["halo"], out_box[1] - p["halo"], out_box[2] + p["halo"], out_box[3] + p["halo"])
    wide_box = (build_box[0] - 0.2, build_box[1] - 0.2, build_box[2] + 0.2, build_box[3] + 0.2)

    def in_box(xy: np.ndarray, box: tuple[float, float, float, float]) -> np.ndarray:
        return (xy[:, 0] >= box[0]) & (xy[:, 0] <= box[2]) & (xy[:, 1] >= box[1]) & (xy[:, 1] <= box[3])

    net = Net()
    # ------------------------------------------------------------------ arterioles and venules
    drawn = tree_model.drawn_segments(table, wide_box)
    ids = drawn.index.to_numpy()
    parents = drawn["parent"].to_numpy()
    extra = np.setdiff1d(parents[parents >= 0], ids)
    tree_ids = np.concatenate([ids, extra])
    tree_xy = np.vstack([drawn[["x", "y"]].to_numpy(), table.loc[extra, ["x", "y"]].to_numpy()])
    tree_radius = np.concatenate([drawn["radius"].to_numpy(), table.loc[extra, "radius"].to_numpy()])
    tree_artery = np.concatenate([drawn["vtype"].to_numpy(), table.loc[extra, "vtype"].to_numpy()]) == ARTERY
    tree_net = net.nodes(tree_xy, 0.0)
    net_of_table = pd.Series(tree_net, index=tree_ids)
    has_parent = parents >= 0
    seg_child = tree_net[: len(ids)][has_parent]
    seg_parent = net_of_table.reindex(parents[has_parent]).to_numpy()
    net.segments(seg_parent, seg_child, drawn["radius"].to_numpy()[has_parent], drawn["vtype"].to_numpy()[has_parent], ix.SUPERFICIAL, TREE)
    tree_flow = {int(c): (float(f), int(v)) for c, f, v in zip(seg_child, drawn["flow"].to_numpy()[has_parent], drawn["vtype"].to_numpy()[has_parent])}
    root_nodes = {int(v): int(n) for n, v, par in zip(tree_net[: len(ids)], drawn["vtype"].to_numpy(), parents) if par < 0}
    root_flow = {int(v): float(f) for v, f, par in zip(drawn["vtype"].to_numpy(), drawn["flow"].to_numpy(), parents) if par < 0}

    # where each system is at every site: its drawn node, or the drawn vessel the site hangs on.
    # The channels below the drawn level are not drawn as vessels of their own: each gives the
    # beds a port in its direction (see ``wire``).
    n_sites = len(T.pts)
    site_node = {vt: np.full(n_sites, -1, dtype=np.int64) for vt in (ARTERY, VEIN)}
    site_xy = {}
    for vt in (ARTERY, VEIN):
        anchor = T.anchor[vt]
        table_node = T.end_node[vt][anchor]
        have = table_node >= 0
        mapped = net_of_table.reindex(table_node[have]).to_numpy()
        ok = ~np.isnan(mapped)
        site_node[vt][np.flatnonzero(have)[ok]] = mapped[ok].astype(np.int64)
        site_xy[vt] = T.end_xy[vt][anchor]

    nodes_now, segs_now = net.tables()
    vessel_xy = nodes_now[["x", "y"]].to_numpy()
    node_radius = np.zeros(len(vessel_xy))
    np.maximum.at(node_radius, segs_now["a"].to_numpy(), segs_now["radius"].to_numpy())
    np.maximum.at(node_radius, segs_now["b"].to_numpy(), segs_now["radius"].to_numpy())
    node_artery = np.zeros(len(vessel_xy), bool)
    node_artery[segs_now["a"].to_numpy()[segs_now["kind"].to_numpy() == ARTERY]] = True
    node_artery[segs_now["b"].to_numpy()[segs_now["kind"].to_numpy() == ARTERY]] = True
    vessel_depth = L.vessel_depth(vessel_xy, node_radius, node_artery)
    vessel_depth, crossings, artery_on_top = tree_model.crossing_order(
        seed, vessel_xy, node_radius, node_artery, vessel_depth, np.arange(len(vessel_xy)), float(L.disc[0])
    )
    vessel_count = len(vessel_xy)

    # points along all vessels, for the zones and the directions of the meshes
    sa, sb = vessel_xy[segs_now["a"].to_numpy()], vessel_xy[segs_now["b"].to_numpy()]
    sample_xy, which = sample_lines(sa, sb)
    field = VesselField(sample_xy, 2000.0 * segs_now["radius"].to_numpy()[which], segs_now["kind"].to_numpy()[which] == ARTERY)
    clock["trees"] = time.time()

    # ------------------------------------------------------------------ the role of every site
    sites_here = np.flatnonzero(in_box(T.pts, wide_box) & ~L.on_disc(T.pts, 1.0))
    roles = site_roles(seed, sites_here, T, L, p)
    vortex_sites = sites_here[roles["v_dcp"]]
    vortex_xy = port_target(T, site_xy, VEIN, vortex_sites, p["vortex_along"], 1.0)
    vortex_tree = cKDTree(vortex_xy) if len(vortex_xy) else None

    # ------------------------------------------------------------------ the four beds
    w, lumen, scale = p["cfz_um"]
    cfz = lambda d: L.eye["cfz"] * w * (1.0 - np.exp(-np.clip(d - lumen, 0.0, None) / scale))
    vein_gap = lambda d: np.where(d >= p["big_vein_um"], p["vein_gap_um"], -1e3)
    noise_sd, noise_lengths = p["density_noise"]

    def patchy(bed: str, xy: np.ndarray, sheet: int = 0) -> np.ndarray:
        wave = hashing.waves(seed, BED_STREAM[bed] + 90 + sheet, noise_lengths)
        return np.exp(noise_sd * hashing.noise(xy, wave))

    def zone_void(xy: np.ndarray) -> np.ndarray:
        """Spacing of void seeds (mm) where the superficial mesh may not be; 0 elsewhere."""
        beyond_artery = field.beyond_zone(xy, True, cfz)
        beyond_vein = field.beyond_zone(xy, False, vein_gap)
        beyond = np.minimum(beyond_artery, beyond_vein)
        inside = (beyond < 0) & (L.beyond_faz(xy) > p["cfz_from_faz"])  # the terminal ring is not opened by a zone
        return np.where(inside, np.clip(0.012 + 0.5 * (-beyond), 0.012, 0.036), 0.0)

    def rpc_zone_void(xy: np.ndarray) -> np.ndarray:
        """The radial capillaries lie in the nerve fibre layer: veins do not displace them and
        the zone beside an artery is narrower there (Mase 2016)."""
        beyond = field.beyond_zone(xy, True, lambda d: p["rpc"]["cfz_share"] * cfz(d))
        return np.where(beyond < 0, np.clip(0.012 + 0.5 * (-beyond), 0.012, 0.036), 0.0)

    def base_void(xy: np.ndarray, inset: float = 0.0, fine: float = 0.036) -> np.ndarray:
        """Spacing of the void seeds in the avascular zone and on the disc; ``fine`` is the
        spacing at the outline of the zone, where it shapes the innermost capillaries."""
        beyond = L.beyond_faz(xy) + inset
        in_zone = np.clip(fine + 0.4 * (-beyond), fine, 0.036)
        return np.where(beyond < 0, in_zone, np.where(L.on_disc(xy, 1.0), 0.036, 0.0))

    meshes: dict[str, mesh_model.BedMesh] = {}

    def svp_direction(xy: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        _, from_artery = field.nearest(xy, True)
        _, from_vein = field.nearest(xy, False)
        flow = from_artery - from_vein
        strength = np.linalg.norm(flow, axis=1)
        unit = flow / np.maximum(strength, 1e-9)[:, None]
        kappa = 1.0 + (p["svp"]["kappa"] - 1.0) * np.clip(strength / 2.0, 0.0, 1.0)
        # beside the avascular zone the meshes lie along its outline
        beyond = L.beyond_faz(xy)
        near = np.exp(-((np.clip(beyond, 0.0, None) / p["svp"]["ring_width"]) ** 2))
        radial = xy / np.maximum(np.linalg.norm(xy, axis=1), 1e-9)[:, None]
        tangent = np.column_stack([-radial[:, 1], radial[:, 0]])
        mixed = (1.0 - near)[:, None] * unit * (kappa - 1.0)[:, None] + near[:, None] * tangent * (p["svp"]["ring_kappa"] - 1.0) * np.sign((tangent * unit).sum(axis=1) + 1e-12)[:, None]
        strength = np.linalg.norm(mixed, axis=1)
        return mixed / np.maximum(strength, 1e-9)[:, None], 1.0 + strength

    def svp_absorb(xy: np.ndarray) -> np.ndarray:
        return np.where((field.beyond_zone(xy, True, cfz) < 0.07) & (L.beyond_faz(xy) > 0.15), p["svp"]["absorb"], 0.0)

    bound = float(np.exp(3.2 * noise_sd))
    faz_edge = lambda xy, chance: np.where(L.beyond_faz(xy) < 0.25, chance, 0.0)
    # the superficial mesh is the part of the superficial capillaries that the channels and twigs are not
    meshes["svp"] = mesh_model.build(
        seed, BED_STREAM["svp"], build_box,
        lambda xy: p["svp"]["of_layer"] * L.bed_density("svp", xy) * patchy("svp", xy),
        svp_direction,
        lambda xy: np.maximum(base_void(xy, L.p["ring_inset"], p["svp"]["ring_void"]), zone_void(xy)),
        p["svp"]["c"], p["svp"]["stars"], p["svp"]["pair"], svp_absorb, p["svp"]["wobble"], rounds=p["svp"]["rounds"], min_density=p["min_density"], max_radius=p["max_radius"],
        density_bound=lambda xy: bound * p["svp"]["of_layer"] * L.bed_density("svp", xy),
    )

    icp_wave = hashing.waves(seed, BED_STREAM["icp"] + 80, (0.2, 0.35))

    def icp_direction(xy: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        angle = np.pi * hashing.noise(xy, icp_wave)
        return np.column_stack([np.cos(angle), np.sin(angle)]), np.full(len(xy), p["icp"]["kappa"])

    meshes["icp"] = mesh_model.build(
        seed, BED_STREAM["icp"], build_box,
        lambda xy: L.bed_density("icp", xy) * patchy("icp", xy),
        icp_direction, base_void,
        p["icp"]["c"], p["icp"]["stars"], p["icp"]["pair"], lambda xy: faz_edge(xy, 0.35), p["icp"]["wobble"], rounds=p["icp"]["rounds"], min_density=p["min_density"], max_radius=p["max_radius"],
        density_bound=lambda xy: bound * L.bed_density("icp", xy),
    )

    def dcp_direction(xy: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        far, near_k, reach = p["dcp"]["kappa"]
        if vortex_tree is None:
            return np.tile([1.0, 0.0], (len(xy), 1)), np.full(len(xy), 1.0)
        dist, idx = vortex_tree.query(xy)
        towards = vortex_xy[idx] - xy
        unit = towards / np.maximum(dist, 1e-9)[:, None]
        return unit, far + (near_k - far) * np.exp(-((dist / reach) ** 2))

    meshes["dcp"] = mesh_model.build(
        seed, BED_STREAM["dcp"], build_box,
        lambda xy: L.bed_density("dcp", xy) * patchy("dcp", xy),
        dcp_direction, base_void,
        p["dcp"]["c"], p["dcp"]["stars"], p["dcp"]["pair"], lambda xy: faz_edge(xy, 0.35), p["dcp"]["wobble"], rounds=p["dcp"]["rounds"], min_density=p["min_density"], max_radius=p["max_radius"],
        density_bound=lambda xy: bound * L.bed_density("dcp", xy),
    )

    # radial peripapillary capillaries: an isotropic pattern in the plane of straight fibres
    probe = np.column_stack([v.ravel() for v in np.meshgrid(np.linspace(build_box[0], build_box[2], 40), np.linspace(build_box[1], build_box[3], 40))])
    probe_nfl = L.nfl(probe)
    rpc_density_here = L.bed_density("rpc", probe)
    sheets_needed = int(L.rpc_sheets(probe_nfl[rpc_density_here > 7.0]).max()) if (rpc_density_here > 7.0).any() else 0
    kappa = p["rpc"]["kappa"]
    zeta_disc = L._zeta_disc

    def to_fibre_plane(xy: np.ndarray):
        zeta = np.sqrt(xy[:, 0] + 1j * xy[:, 1])
        zeta = np.where(zeta.real < 0, -zeta, zeta)
        rel = zeta - zeta_disc
        rho = np.maximum(np.abs(rel), 1e-9)
        warped = rho ** (1.0 / kappa) * rel / rho
        scale = (rho ** (1.0 / kappa) / rho) / (2.0 * np.maximum(np.abs(zeta), 1e-6)) / np.sqrt(kappa)
        return np.column_stack([warped.real, warped.imag]), scale, np.abs(zeta) > 0.05

    def from_fibre_plane(wxy: np.ndarray):
        wz = wxy[:, 0] + 1j * wxy[:, 1]
        rho = np.maximum(np.abs(wz), 1e-9)
        zeta = zeta_disc + rho**kappa * wz / rho
        z = zeta**2
        return np.column_stack([z.real, z.imag]), zeta.real > 0.02

    for sheet in range(sheets_needed):
        def rpc_density(xy: np.ndarray, sheet: int = sheet) -> np.ndarray:
            t = L.thickness(xy)
            count = L.rpc_sheets(t["nfl"])
            return np.where(sheet < count, L.bed_density("rpc", xy, t) / count, 0.0) * patchy("rpc", xy, sheet)

        meshes[f"rpc{sheet}"] = mesh_model.build(
            seed, BED_STREAM["rpc"] + 7 * sheet, build_box, rpc_density,
            lambda xy: (L.fibre_direction(xy), np.ones(len(xy))),
            lambda xy: np.maximum(np.where(L.on_disc(xy, 1.0), 0.03, 0.0), rpc_zone_void(xy)),
            p["rpc"]["c"], p["rpc"]["stars"], p["rpc"]["pair"], 0.0, p["rpc"]["wobble"],
            cell=p["rpc"]["cell"], warp=(to_fibre_plane, from_fibre_plane), min_density=7.0, max_radius=0.18,
            density_bound=lambda xy, sheet=sheet: bound * np.where(sheet < L.rpc_sheets(L.nfl(xy)), L.bed_density("rpc", xy), 0.0),
        )
    clock["meshes"] = time.time()

    # ------------------------------------------------------------------ meshes into the network
    mean_lumen, lumen_sd, lumen_lo, lumen_hi = p["capillary_um"]
    bed_nodes: dict[str, np.ndarray] = {}
    bed_strand0: dict[str, int] = {}
    for name, m in meshes.items():
        bed = name[:3]
        sheet = int(name[3:]) if len(name) > 3 else 0
        if len(m.xy) == 0:
            bed_nodes[name] = np.zeros(0, np.int64)
            continue
        wave = hashing.noise(m.xy, hashing.waves(seed, BED_STREAM[bed] + 70 + sheet, (0.08, 0.13, 0.2)))
        depth = L.bed_depth(bed, m.xy, sheet, np.clip(wave, -1.5, 1.5) / 1.5)
        ids_ = net.nodes(m.xy, depth)
        bed_nodes[name] = ids_
        strand_ids = net.new_strands(len(m.strand_key))
        bed_strand0[name] = int(strand_ids[0]) if len(strand_ids) else 0
        lumen_um = np.clip(
            mean_lumen * L.eye["lumen"] * np.exp(lumen_sd * hashing.normal(seed, hashing.CALIBRE, m.strand_key)), lumen_lo, lumen_hi
        )
        net.segments(ids_[m.a], ids_[m.b], lumen_um[m.strand] / 2000.0, ix.CAPILLARY, BED_CODE[bed], CAPILLARY, strand_ids[m.strand])

    # ------------------------------------------------------------------ ports and connecting vessels
    stats = wire(seed, net, meshes, bed_nodes, bed_strand0, sites_here, roles, T, L, site_node, site_xy, vessel_depth, vessel_count, p, caliber)
    clock["wiring"] = time.time()

    dropped_strands = stats.pop("dropped_strands")
    nodes, segs = net.tables()
    segs = segs[~np.isin(segs["strand"].to_numpy(), dropped_strands)].reset_index(drop=True)
    nodes.loc[: vessel_count - 1, "depth"] = vessel_depth
    # the depth of a connecting vessel's own nodes was set when it was made

    # ------------------------------------------------------------------ crop
    xy = nodes[["x", "y"]].to_numpy()
    inside = in_box(xy, out_box)
    a, b = segs["a"].to_numpy(), segs["b"].to_numpy()
    is_tree = segs["role"].isin([TREE, CHANNEL]).to_numpy()
    mid_in = in_box(0.5 * (xy[a] + xy[b]), out_box)
    keep = np.where(is_tree, inside[a] | inside[b], mid_in & inside[a] & inside[b])
    # islands of mesh that reach neither an arteriole nor a venule inside the build box are not perfused
    keep &= perfusable(len(nodes), segs, xy, build_box, in_box)
    segs = segs[keep].reset_index(drop=True)
    used = np.zeros(len(nodes), bool)
    used[segs["a"].to_numpy()] = True
    used[segs["b"].to_numpy()] = True
    renumber = np.cumsum(used) - 1
    old_ids = np.flatnonzero(used)
    nodes = nodes[used].reset_index(drop=True)
    segs["a"], segs["b"] = renumber[segs["a"].to_numpy()], renumber[segs["b"].to_numpy()]
    clock["crop"] = time.time()

    # ------------------------------------------------------------------ flow
    flow_stats: dict[str, Any] = {}
    if with_flow:
        # Arterial side: the demand of every tissue site (mm^2 of tissue) enters at the arteriole
        # that the growth state gives it, where that arteriole has ports; the drawn arterioles
        # themselves carry the flow that the growth state has in them and are not solved.
        new_of_old = np.full(len(used), -1, dtype=np.int64)
        new_of_old[old_ids] = np.arange(len(old_ids))
        xy_new = nodes[["x", "y"]].to_numpy()
        inside_new = in_box(xy_new, out_box)
        role, kind = segs["role"].to_numpy(), segs["kind"].to_numpy()
        port_nodes = np.unique(segs["a"].to_numpy()[np.isin(role, [A1, DIVE]) & (kind == ARTERY)])
        has_port = np.zeros(len(nodes), bool)
        has_port[port_nodes] = True
        fed = np.flatnonzero(in_box(T.pts, out_box) & ~L.on_disc(T.pts, 1.0))
        own = np.where(site_node[ARTERY][fed] >= 0, new_of_old[np.maximum(site_node[ARTERY][fed], 0)], -1)
        direct = (own >= 0) & has_port[np.maximum(own, 0)]
        inflow: list[tuple[int, float]] = [(int(n), float(w)) for n, w in zip(own[direct], T.weight[fed[direct]])]
        undelivered = 0.0
        if len(port_nodes) and (~direct).any():
            gap, nearest_port = cKDTree(xy_new[port_nodes]).query(T.pts[fed[~direct]])
            near = gap < p["supply_reach"]
            inflow += [(int(port_nodes[k]), float(w)) for k, w in zip(nearest_port[near], T.weight[fed[~direct]][near])]
            undelivered = float(T.weight[fed[~direct]][~near].sum())
        # Venous side: the pressure that the venous tree has where the edge of the network cuts it
        held: list[tuple[int, float]] = []
        drop = tree_pressure(table, T.perfusion, p)
        table_of_net = pd.Series(tree_ids, index=tree_net)
        venous = lambda old: p["venous_mmhg"] + float(drop.loc[table_of_net.loc[old]])
        given = np.full(len(segs), np.nan)  # flow of the growth state in the drawn arterioles, mm^2
        child_of_segment = pd.Series(np.arange(len(segs)), index=segs["b"].to_numpy())[lambda s: ~s.index.duplicated()]
        for child, parent in zip(seg_child, seg_parent):
            c, q = new_of_old[child], new_of_old[parent]
            if c < 0 or q < 0:
                continue
            f, vt = tree_flow[int(child)]
            if vt == VEIN and inside_new[c] != inside_new[q]:
                outside = child if inside_new[q] else parent
                held.append((int(new_of_old[outside]), venous(outside)))
        tree_rows = np.flatnonzero((role == TREE) & (kind == ARTERY))
        old_of_new = old_ids
        given[tree_rows] = [tree_flow[int(old_of_new[b_])][0] for b_ in segs["b"].to_numpy()[tree_rows]]
        for vt, node in root_nodes.items():
            if vt == VEIN and new_of_old[node] >= 0 and inside_new[new_of_old[node]]:
                held.append((int(new_of_old[node]), p["venous_mmhg"]))
        flow_stats = solve_flow(nodes, segs, inflow, held, given, T.perfusion, p)
        flow_stats["demand_mm2"] = float(T.weight[fed].sum())
        flow_stats["demand_without_a_port_in_reach_share"] = undelivered / max(float(T.weight[fed].sum()), 1e-12)
    clock["flow"] = time.time()

    theta = np.deg2rad(np.arange(0, 360, 2))
    meta = {
        "what": "design 'mesh': planar meshes fixed in the tissue, tied to the trees of the growth state",
        "seed": int(seed),
        "field": {"centre": [float(centre[0]), float(centre[1])], "side": float(side), "margin": float(p["margin"])},
        "anat": geometry.landmarks(anat),
        "avascular_zone_outline_deg_mm": [[float(np.rad2deg(t)), float(r)] for t, r in zip(theta, L.faz_radius(theta))],
        "engine_zone_outline_deg_mm": [[float(np.rad2deg(t)), float(r)] for t, r in zip(theta, L.engine_zone_radius(theta))],
        "layers": L.describe(),
        "roles": list(ROLE_NAMES),
        "perfusion_mm3_per_s_per_mm2_demand": T.perfusion,
        "crossings": {"places": int(crossings), "artery_on_top": int(artery_on_top)},
        "wiring": stats,
        "flow": flow_stats,
        "parameters": {"network": p, "layers": L.p},
        "counts": {"nodes": int(len(nodes)), "segments": int(len(segs))},
        "seconds": {k: round(clock[k] - clock[j], 2) for j, k in zip(list(clock)[:-1], list(clock)[1:])},
    }
    return nodes, segs, meta


def port_target(T: tree_model.Trees, site_xy: dict, vt: int, s: np.ndarray, share: float, longest: float) -> np.ndarray:
    """A point on the way from the drawn vessel of each site towards the site: ``share`` of
    the way, at most ``longest`` mm. For a site on the vessel it is the vessel itself."""
    start = site_xy[vt][s]
    way = T.pts[s] - start
    length = np.linalg.norm(way, axis=1)
    drawn = T.level[vt][s] == 0
    step = np.where(drawn, 0.0, np.minimum(share * length, longest))
    return start + step[:, None] * way / np.maximum(length, 1e-9)[:, None]


def site_roles(seed: int, sites: np.ndarray, T: tree_model.Trees, L: layer_model.Layers, p: dict[str, Any]) -> dict[str, np.ndarray]:
    """Which beds the arteriole feeds and the venule drains at every site: drawn once per
    pathway (a tissue-fixed number of its first site) and once per site."""
    root_a, root_v = T.pathway[ARTERY][sites], T.pathway[VEIN][sites]
    near_a = (T.level[ARTERY][sites] >= 0) & (T.level[ARTERY][sites] <= p["port_levels"])
    near_v = (T.level[VEIN][sites] >= 0) & (T.level[VEIN][sites] <= p["port_levels"])
    has_a, has_v = (root_a >= 0) & near_a, (root_v >= 0) & near_v
    icp_only = hashing.uniform(seed, hashing.PATH_ROLE, root_a, 1) < p["icp_only"]
    a_svp = has_a & ~icp_only
    a_icp = has_a & (icp_only | (root_a == sites) | (hashing.uniform(seed, hashing.SITE_ROLE, sites, 1) < p["dive_share"]))
    shares = np.cumsum([s for _, s in p["venous_patterns"]])
    pattern = np.minimum(np.searchsorted(shares, hashing.uniform(seed, hashing.PATH_ROLE, root_v, 2)), len(shares) - 1)
    beds = np.array([b for b, _ in p["venous_patterns"]], dtype=bool)[pattern]
    first = root_v == sites
    v_svp = has_v & beds[:, 0]
    v_icp = has_v & beds[:, 1] & (first | (hashing.uniform(seed, hashing.SITE_ROLE, sites, 2) < p["venule_share"]))
    v_dcp = has_v & beds[:, 2] & first
    # two collecting venules keep a distance
    idx = np.flatnonzero(v_dcp)
    if len(idx) > 1:
        xy = T.end_xy[VEIN][T.anchor[VEIN][sites[idx]]] + p["vortex_along"] * (T.pts[sites[idx]] - T.end_xy[VEIN][T.anchor[VEIN][sites[idx]]])
        mark = hashing.uniform(seed, hashing.VORTEX, sites[idx])
        pairs = cKDTree(xy).query_pairs(p["vortex_min"] * L.eye["vortex"], output_type="ndarray")
        lost = np.zeros(len(idx), bool)
        lost[np.where(mark[pairs[:, 0]] < mark[pairs[:, 1]], pairs[:, 0], pairs[:, 1])] = True
        v_dcp[idx[lost]] = False
    return {"a_svp": a_svp, "a_icp": a_icp, "v_svp": v_svp, "v_icp": v_icp, "v_dcp": v_dcp, "pattern": np.where(has_v, pattern, -1), "icp_only": has_a & icp_only}


def wire(seed, net, meshes, bed_nodes, bed_strand0, sites, roles, T, L, site_node, site_xy, vessel_depth, vessel_count, p, caliber) -> dict[str, Any]:
    """Tie the beds to the arterioles and venules and to each other."""
    um = p["connector_um"]
    nodes_xy = np.vstack(net.xy)
    nodes_depth = np.concatenate(net.depth)
    nodes_depth[:vessel_count] = vessel_depth
    trees_kd = {name: cKDTree(m.xy) if len(m.xy) else None for name, m in meshes.items()}
    rpc_names = [n for n in meshes if n.startswith("rpc") and len(meshes[n].xy)]
    stats: dict[str, Any] = {}
    feeds: dict[str, list[np.ndarray]] = {n: [] for n in meshes}  # mesh nodes at which blood enters each mesh
    drains: dict[str, list[np.ndarray]] = {n: [] for n in meshes}  # and leaves it

    def site_end(vt: int, s: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """Node and position of the drawn vessel of the system that each site hangs on."""
        return site_node[vt][s], site_xy[vt][s]

    def towards_site(vt: int, s: np.ndarray, drawn_step: float, stream: int) -> np.ndarray:
        """Where the port of each site looks for the mesh: a step from the vessel towards the
        site (for a site on the vessel: away from the vessel of the other system)."""
        target = port_target(T, site_xy, vt, s, 0.5, p["stub_longest"])
        drawn = T.level[vt][s] == 0
        return np.where(drawn[:, None], site_xy[vt][s] + drawn_step * away(vt, s, stream), target)

    def nearest(name: str, target: np.ndarray, anchor: np.ndarray, reach: float, junction_only: bool = False):
        """Mesh node of the bed nearest to each target, and whether it is within reach of the anchor."""
        m, kd = meshes[name], trees_kd[name]
        if kd is None:
            return np.zeros(len(target), np.int64), np.zeros(len(target), bool)
        if junction_only:
            j = np.flatnonzero(m.junction)
            _, idx = cKDTree(m.xy[j]).query(target)
            idx = j[idx]
        else:
            _, idx = kd.query(target)
        dist = np.linalg.norm(m.xy[idx] - anchor, axis=1)
        return idx, dist < reach

    def away(vt: int, s: np.ndarray, stream: int) -> np.ndarray:
        """Unit vector at each site from the vessel of the other system to its own, or a tissue-fixed one."""
        own, other = site_xy[vt][s], site_xy[VEIN if vt == ARTERY else ARTERY][s]
        d = own - other
        length = np.linalg.norm(d, axis=1)
        angle = 2 * np.pi * hashing.uniform(seed, hashing.PORT_MARK, s, stream)
        fallback = np.column_stack([np.cos(angle), np.sin(angle)])
        return np.where((length > 0.005)[:, None], d / np.maximum(length, 1e-9)[:, None], fallback)

    def separate(name: str, feed_nodes, feed_ok, feed_sites, drain_nodes, drain_ok, drain_sites, xy=None):
        """Thin the ports of one bed: a port goes if a port with a higher mark lies within the
        separation (a port of the other kind) or within the spacing (one of its own kind)."""
        xy = meshes[name].xy if xy is None else xy
        fi, di = np.flatnonzero(feed_ok), np.flatnonzero(drain_ok)
        where = np.vstack([xy[feed_nodes[fi]], xy[drain_nodes[di]]])
        if len(where) < 2:
            return feed_ok, drain_ok
        feeds = np.concatenate([np.ones(len(fi), bool), np.zeros(len(di), bool)])
        mark = np.concatenate([hashing.uniform(seed, hashing.PORT_MARK, feed_sites[fi], 11), hashing.uniform(seed, hashing.PORT_MARK, drain_sites[di], 12)])
        pairs = cKDTree(where).query_pairs(max(p["port_separation"], p["port_spacing"]), output_type="ndarray")
        feed_ok, drain_ok = feed_ok.copy(), drain_ok.copy()
        if len(pairs):
            i, j = pairs[:, 0], pairs[:, 1]
            gap = np.linalg.norm(where[i] - where[j], axis=1)
            clash = gap < np.where(feeds[i] != feeds[j], p["port_separation"], p["port_spacing"])
            i, j = i[clash], j[clash]
            loser = np.unique(np.where(mark[i] < mark[j], i, j))
            feed_ok[fi[loser[loser < len(fi)]]] = False
            drain_ok[di[loser[loser >= len(fi)] - len(fi)]] = False
        return feed_ok, drain_ok

    def connect(first: np.ndarray, last: np.ndarray, radius_um, kind: int, bed: int, role: int, path) -> None:
        net.segments(first, last, np.asarray(radius_um) * caliber / 2000.0, kind, bed, role, path=path)

    # ---- superficial bed
    name = "svp"
    s_a, s_v = sites[roles["a_svp"]], sites[roles["v_svp"]]
    na, xa = site_end(ARTERY, s_a)
    nv, xv = site_end(VEIN, s_v)
    fa, ok_a = nearest(name, towards_site(ARTERY, s_a, 0.045, 1), xa, p["port_reach"])
    fv, ok_v = nearest(name, towards_site(VEIN, s_v, 0.030, 2), xv, p["port_reach"])
    ok_a &= na >= 0
    ok_v &= nv >= 0
    ok_a, ok_v = separate(name, fa, ok_a, s_a, fv, ok_v, s_v)
    connect(na[ok_a], bed_nodes[name][fa[ok_a]], um["a1"], ARTERY, ix.SUPERFICIAL, A1, T.pathway[ARTERY][s_a[ok_a]])
    connect(bed_nodes[name][fv[ok_v]], nv[ok_v], um["v1"], VEIN, ix.SUPERFICIAL, V1, T.pathway[VEIN][s_v[ok_v]])
    stats["svp_feeds"], stats["svp_drains"] = int(ok_a.sum()), int(ok_v.sum())
    feeds["svp"].append(fa[ok_a])
    drains["svp"].append(fv[ok_v])

    # ---- radial peripapillary capillaries: fed and drained like the superficial bed
    if rpc_names:
        all_xy = np.vstack([meshes[n].xy for n in rpc_names])
        all_ids = np.concatenate([bed_nodes[n] for n in rpc_names])
        kd = cKDTree(all_xy)
        chosen: dict[int, tuple[np.ndarray, np.ndarray, np.ndarray]] = {}
        for vt, flag, stream in ((ARTERY, roles["a_svp"] | roles["a_icp"], 21), (VEIN, roles["v_svp"] | roles["v_icp"] | roles["v_dcp"], 22)):
            s = sites[flag]
            s = s[hashing.uniform(seed, hashing.PORT_MARK, s, stream) < p["rpc_port_share"]]
            n0, x0 = site_end(vt, s)
            dist, idx = kd.query(towards_site(vt, s, 0.03, stream + 2))
            ok = (np.linalg.norm(all_xy[idx] - x0, axis=1) < p["port_reach"]) & (n0 >= 0)
            chosen[vt] = (s, idx, ok)
        (s_a2, i_a2, ok_a2), (s_v2, i_v2, ok_v2) = chosen[ARTERY], chosen[VEIN]
        ok_a2, ok_v2 = separate("rpc", i_a2, ok_a2, s_a2, i_v2, ok_v2, s_v2, xy=all_xy)
        connect(site_node[ARTERY][s_a2[ok_a2]], all_ids[i_a2[ok_a2]], um["a1"], ARTERY, ix.NFL_BED, A1, T.pathway[ARTERY][s_a2[ok_a2]])
        connect(all_ids[i_v2[ok_v2]], site_node[VEIN][s_v2[ok_v2]], um["v1"], VEIN, ix.NFL_BED, V1, T.pathway[VEIN][s_v2[ok_v2]])
        stats["rpc_feeds"], stats["rpc_drains"] = int(ok_a2.sum()), int(ok_v2.sum())
        offset = np.cumsum([0] + [len(meshes[n].xy) for n in rpc_names])
        for k, n in enumerate(rpc_names):
            for store, picked in ((feeds, i_a2[ok_a2]), (drains, i_v2[ok_v2])):
                mine = picked[(picked >= offset[k]) & (picked < offset[k + 1])] - offset[k]
                store[n].append(mine)
        # capillary links between neighbouring sheets
        links = 0
        for lower, upper in zip(rpc_names[1:], rpc_names[:-1]):
            m = meshes[lower]
            j = np.flatnonzero(m.junction)
            if len(j) == 0 or trees_kd[upper] is None:
                continue
            mark = hashing.uniform(seed, hashing.LINK, m.key[j], 3)
            pairs = cKDTree(m.xy[j]).query_pairs(0.10, output_type="ndarray")
            lost = np.zeros(len(j), bool)
            lost[np.where(mark[pairs[:, 0]] < mark[pairs[:, 1]], pairs[:, 0], pairs[:, 1])] = True
            j = j[~lost]
            dist, idx = trees_kd[upper].query(m.xy[j])
            ok = dist < 0.04
            net.segments(bed_nodes[upper][idx[ok]], bed_nodes[lower][j[ok]], p["capillary_um"][0] / 2000.0, ix.CAPILLARY, ix.NFL_BED, LINK)
            feeds[lower].append(j[ok])
            drains[upper].append(idx[ok])
            links += int(ok.sum())
        stats["rpc_sheet_links"] = links
        # and capillaries that rise from the superficial bed into the radial bed
        risers = 0
        if trees_kd["svp"] is not None:
            for sheet_name in rpc_names:
                m = meshes[sheet_name]
                j = np.flatnonzero(m.junction)
                mark = hashing.uniform(seed, hashing.LINK, m.key[j], 5)
                pairs = cKDTree(m.xy[j]).query_pairs(p["rpc_riser_radius"], output_type="ndarray")
                lost = np.zeros(len(j), bool)
                if len(pairs):
                    lost[np.where(mark[pairs[:, 0]] < mark[pairs[:, 1]], pairs[:, 0], pairs[:, 1])] = True
                j = j[~lost]
                dist, idx = trees_kd["svp"].query(m.xy[j])
                ok = dist < 0.05
                net.segments(bed_nodes["svp"][idx[ok]], bed_nodes[sheet_name][j[ok]], p["capillary_um"][0] / 2000.0, ix.CAPILLARY, ix.CONNECTING, LINK)
                up = hashing.uniform(seed, hashing.LINK, m.key[j[ok]], 6) < 0.5  # half of them carry blood up, half down
                feeds[sheet_name].append(j[ok][up])
                drains[sheet_name].append(j[ok][~up])
                drains["svp"].append(idx[ok][up])
                feeds["svp"].append(idx[ok][~up])
                risers += int(ok.sum())
        stats["rpc_svp_links"] = risers

    # ---- intermediate bed: dives of arterioles, venules, and the collecting venules of the deep bed
    name = "icp"
    s_a, s_v = sites[roles["a_icp"]], sites[roles["v_icp"]]
    na, xa = site_end(ARTERY, s_a)
    nv, xv = site_end(VEIN, s_v)
    angle = 2 * np.pi * hashing.uniform(seed, hashing.PORT_MARK, s_a, 31)
    jitter = 0.03 * np.column_stack([np.cos(angle), np.sin(angle)])
    fa, ok_a = nearest(name, np.where((T.level[ARTERY][s_a] == 0)[:, None], xa + jitter, towards_site(ARTERY, s_a, 0.0, 33)), xa, p["port_reach"])
    fv, ok_v = nearest(name, towards_site(VEIN, s_v, 0.02, 32), xv, p["port_reach"])
    ok_a &= na >= 0
    ok_v &= nv >= 0
    ok_a, ok_v = separate(name, fa, ok_a, s_a, fv, ok_v, s_v)
    connect(na[ok_a], bed_nodes[name][fa[ok_a]], um["dive"], ARTERY, ix.CONNECTING, DIVE, T.pathway[ARTERY][s_a[ok_a]])
    stats["icp_dives"] = int(ok_a.sum())
    feeds["icp"].append(fa[ok_a])

    # collecting venules of the deep bed: from a junction of the deep mesh under the venule
    s_d = sites[roles["v_dcp"]]
    nd, xd = site_end(VEIN, s_d)
    under = port_target(T, site_xy, VEIN, s_d, p["vortex_along"], 1.0)
    fd, ok_d = nearest("dcp", under, under, 0.09, junction_only=True)
    ok_d &= nd >= 0
    stem: dict[int, int] = {}  # site -> node on the collecting venule at the depth of the intermediate bed
    mesh_d = meshes["dcp"]
    for s, node_top, centre in zip(s_d[ok_d], nd[ok_d], fd[ok_d]):
        bottom = bed_nodes["dcp"][centre]
        xy_mid = 0.5 * (mesh_d.xy[centre] + nodes_xy[node_top])
        depth_mid = float(L.bed_depth("icp", xy_mid[None, :])[0]) - 0.006
        middle = int(net.nodes(xy_mid[None, :], depth_mid)[0])
        connect([bottom], [middle], um["collecting"], VEIN, ix.CONNECTING, COLLECTING, T.pathway[VEIN][s])
        connect([middle], [node_top], um["collecting"], VEIN, ix.CONNECTING, COLLECTING, T.pathway[VEIN][s])
        stem[int(s)] = middle
    stats["collecting_venules"] = int(ok_d.sum())
    stats["collecting_xy"] = [[float(v[0]), float(v[1])] for v in mesh_d.xy[fd[ok_d]]] if len(mesh_d.xy) else []
    # venules of the intermediate bed: formed by two capillaries; they join the collecting venule if there is one
    mesh_i = meshes[name]
    icp_venules = 0
    for s, node_top, first, ok in zip(s_v, nv, fv, ok_v):
        if not ok:
            continue
        target = stem.get(int(s), int(node_top))
        connect([bed_nodes[name][first]], [target], um["icp_venule"], VEIN, ix.CONNECTING, ICP_VENULE, T.pathway[VEIN][s])
        drains["icp"].append(np.array([first]))
        dist, idx = trees_kd[name].query(mesh_i.xy[first], k=min(40, len(mesh_i.xy)))
        far = np.flatnonzero((dist > 0.03) & (dist < 0.07))
        if len(far):
            connect([bed_nodes[name][idx[far[0]]]], [target], um["icp_venule"], VEIN, ix.CONNECTING, ICP_VENULE, T.pathway[VEIN][s])
            drains["icp"].append(np.array([idx[far[0]]]))
        icp_venules += 1
    stats["icp_venules"] = icp_venules

    # ---- deep bed: terminal arterioles from the intermediate bed, away from the collecting venules
    if len(mesh_d.xy):
        j = np.flatnonzero(mesh_d.junction)
        if ok_d.any():
            dist, _ = cKDTree(mesh_d.xy[fd[ok_d]]).query(mesh_d.xy[j])
            j = j[dist > p["feeder_clear"]]
        mark = hashing.uniform(seed, hashing.FEEDER, mesh_d.key[j])
        pairs = cKDTree(mesh_d.xy[j]).query_pairs(p["feeder_radius"], output_type="ndarray")
        lost = np.zeros(len(j), bool)
        if len(pairs):
            lost[np.where(mark[pairs[:, 0]] < mark[pairs[:, 1]], pairs[:, 0], pairs[:, 1])] = True
        j = j[~lost]
        from_icp = from_svp = 0
        done = np.zeros(len(j), bool)
        if trees_kd["icp"] is not None:
            dist, idx = trees_kd["icp"].query(mesh_d.xy[j])
            ok = dist < 0.06
            connect(bed_nodes["icp"][idx[ok]], bed_nodes["dcp"][j[ok]], um["feeder"], ARTERY, ix.CONNECTING, FEEDER, -1)
            done |= ok
            from_icp = int(ok.sum())
            drains["icp"].append(idx[ok])
            feeds["dcp"].append(j[ok])
        if trees_kd["svp"] is not None and (~done).any():
            rest = np.flatnonzero(~done)
            dist, idx = trees_kd["svp"].query(mesh_d.xy[j[rest]])
            ok = dist < 0.07
            connect(bed_nodes["svp"][idx[ok]], bed_nodes["dcp"][j[rest[ok]]], um["feeder"], ARTERY, ix.CONNECTING, FEEDER, -1)
            from_svp = int(ok.sum())
            drains["svp"].append(idx[ok])
            feeds["dcp"].append(j[rest[ok]])
        stats["dcp_feeders_from_icp"], stats["dcp_feeders_from_svp"] = from_icp, from_svp

    # ---- capillary links between the superficial and the intermediate bed
    mesh_s = meshes["svp"]
    if len(mesh_s.xy) and trees_kd["icp"] is not None:
        j = np.flatnonzero(mesh_s.junction)
        mark = hashing.uniform(seed, hashing.LINK, mesh_s.key[j], 1)
        pairs = cKDTree(mesh_s.xy[j]).query_pairs(p["link_radius"], output_type="ndarray")
        lost = np.zeros(len(j), bool)
        if len(pairs):
            lost[np.where(mark[pairs[:, 0]] < mark[pairs[:, 1]], pairs[:, 0], pairs[:, 1])] = True
        j = j[~lost]
        dist, idx = trees_kd["icp"].query(mesh_s.xy[j])
        ok = dist < 0.05
        net.segments(bed_nodes["svp"][j[ok]], bed_nodes["icp"][idx[ok]], p["capillary_um"][0] / 2000.0, ix.CAPILLARY, ix.CONNECTING, LINK)
        stats["svp_icp_links"] = int(ok.sum())
        drains["svp"].append(j[ok])
        feeds["icp"].append(idx[ok])
    drains["dcp"].append(fd[ok_d])

    # ---- the cross strands go: a strand that runs across the way from where blood enters its
    # mesh to where it leaves carries little; the meshes become ladders and stars
    dropped = []
    for name, m in meshes.items():
        if len(m.xy) == 0 or name not in bed_strand0:
            continue
        rule = p["cross"][name[:3]]
        into = np.concatenate(feeds[name]) if feeds[name] else np.zeros(0, np.int64)
        out = np.concatenate(drains[name]) if drains[name] else np.zeros(0, np.int64)
        gone = cross_strands(seed, m, into, out, rule)
        dropped.append(bed_strand0[name] + np.flatnonzero(gone))
        stats[f"{name}_cross_strands_removed_share"] = float(m.strand_length[gone].sum() / max(m.strand_length.sum(), 1e-9))
        # towards the nodes where blood leaves a mesh its strands widen with the length of mesh
        # they drain (postcapillary venules; in the deep bed the "vortex"), and likewise from
        # the nodes where it enters (precapillary arterioles)
        port_tree(net, m, bed_strand0[name], into, p["feeding_tree"], ~gone, ARTERY, A1)
        port_tree(net, m, bed_strand0[name], out, p["collecting_tree"] if name == "dcp" else p["draining_tree"], ~gone, VEIN, SPOKE if name == "dcp" else V1)
    stats["dropped_strands"] = np.concatenate(dropped) if dropped else np.zeros(0, np.int64)
    return stats


def cross_strands(seed: int, m: mesh_model.BedMesh, into: np.ndarray, out: np.ndarray, rule) -> np.ndarray:
    """The strands of a mesh that are taken out because they run across the flow.

    With the distance along the mesh from the nearest node where blood enters and to the
    nearest node where it leaves (shortest ways, no further than ``reach``), a strand runs
    across the flow if neither distance changes along it by more than ``threshold`` of its
    length. Such a strand goes with the chance ``share``, if it is the one that each of its
    two junctions gives up (a junction gives up one strand at most, so nothing ends blind)
    and no connecting vessel is tied to it."""
    share, threshold, reach = rule
    strands = len(m.ends)
    gone = np.zeros(strands, bool)
    if share <= 0 or strands == 0 or (len(into) == 0 and len(out) == 0):
        return gone
    n = len(m.xy)
    length = np.linalg.norm(m.xy[m.a] - m.xy[m.b], axis=1)
    graph = sparse.coo_matrix((length, (m.a, m.b)), shape=(n, n)).tocsr()
    u, v = m.ends[:, 0], m.ends[:, 1]
    along = np.maximum(np.bincount(m.strand, weights=length, minlength=strands), 1e-9)
    change = np.zeros(strands)
    known = np.zeros(strands, bool)
    for ports in (into, out):
        if len(ports) == 0:
            continue
        dist = csgraph.dijkstra(graph, directed=False, indices=np.unique(ports), min_only=True, limit=reach)
        both = np.isfinite(dist[u]) & np.isfinite(dist[v])
        du, dv = np.where(both, dist[u], 0.0), np.where(both, dist[v], 0.0)
        change = np.where(both, np.maximum(change, np.abs(du - dv) / along), change)
        known |= both
    tied = np.zeros(strands, bool)
    ports = np.unique(np.concatenate([into, out]))
    inner = m.node_strand[ports]
    tied[inner[inner >= 0]] = True
    candidate = known & (change < threshold) & ~tied & (u != v) & (hashing.uniform(seed, hashing.STAR, m.strand_key, 41) < share)
    mark = hashing.uniform(seed, hashing.STAR, m.strand_key, 42)
    best = np.full(n, -1.0)
    np.maximum.at(best, u[candidate], mark[candidate])
    np.maximum.at(best, v[candidate], mark[candidate])
    degree = np.bincount(np.concatenate([u, v]), minlength=n)
    gone = candidate & (mark == best[u]) & (mark == best[v]) & (degree[u] >= 3) & (degree[v] >= 3)
    return gone


def port_tree(net: Net, m: mesh_model.BedMesh, strand0: int, ports: np.ndarray, rule, stays: np.ndarray, kind: int, role: int) -> None:
    """Widen the strands of a mesh towards the nodes where blood leaves it (or enters it).

    Every node is tied along its shortest way through the mesh to the nearest such node
    within ``reach``; a segment on such a way that carries the blood of more than ``onset``
    mm of mesh is wider by (that length / onset) ** power, up to ``largest``; from the
    factor ``vessel`` on it is a venule (or arteriole) of the given ``kind`` and ``role``.
    ``stays`` says which strands are still there."""
    reach, onset, power, largest, vessel = rule
    if len(ports) == 0 or len(m.xy) == 0:
        return
    n = len(m.xy)
    there = stays[m.strand]
    length = np.linalg.norm(m.xy[m.a] - m.xy[m.b], axis=1)
    graph = sparse.coo_matrix((length[there], (m.a[there], m.b[there])), shape=(n, n)).tocsr()
    dist, pred, _ = csgraph.dijkstra(graph, directed=False, indices=np.unique(ports), min_only=True, return_predecessors=True, limit=reach)
    pred = np.where(np.isfinite(dist) & (pred >= 0), pred, -1)
    step = np.where(pred >= 0, np.linalg.norm(m.xy - m.xy[np.maximum(pred, 0)], axis=1), 0.0)
    carried_by = step.copy()
    jump = pred.copy()
    for _ in range(60):
        below = np.flatnonzero(jump >= 0)
        if len(below) == 0:
            break
        carried_by = carried_by + np.bincount(jump[below], weights=carried_by[below], minlength=n)
        jump = np.r_[jump, -1][jump]
    carried = np.where(pred[m.a] == m.b, carried_by[m.a], np.where(pred[m.b] == m.a, carried_by[m.b], 0.0))
    factor = np.clip((carried / onset) ** power, 1.0, largest)
    # the segments of this bed are the block that was added with its strand numbers
    for strand, radius, seg_kind, seg_role in zip(net.seg["strand"], net.seg["radius"], net.seg["kind"], net.seg["role"]):
        if len(strand) == len(m.a) and len(strand) and strand[0] - strand0 == m.strand[0]:
            radius *= factor
            wide = factor >= vessel
            seg_kind[wide] = kind
            seg_role[wide] = role
            return


def perfusable(n_nodes: int, segs: pd.DataFrame, xy: np.ndarray, box, in_box) -> np.ndarray:
    """False for the segments of connected pieces of mesh that lie wholly inside the build
    box and are not connected to both an arteriole and a venule."""
    a, b = segs["a"].to_numpy(), segs["b"].to_numpy()
    graph = sparse.coo_matrix((np.ones(len(a)), (a, b)), shape=(n_nodes, n_nodes))
    count, label = csgraph.connected_components(graph, directed=False)
    kind = segs["kind"].to_numpy()
    role = segs["role"].to_numpy()
    has_artery = np.zeros(count, bool)
    has_vein = np.zeros(count, bool)
    trunk = np.isin(role, [TREE, CHANNEL])
    has_artery[label[a[trunk & (kind == ARTERY)]]] = True
    has_vein[label[a[trunk & (kind == VEIN)]]] = True
    edge = 0.02
    inner = (xy[:, 0] > box[0] + edge) & (xy[:, 0] < box[2] - edge) & (xy[:, 1] > box[1] + edge) & (xy[:, 1] < box[3] - edge)
    touches = np.zeros(count, bool)
    touches[label[~inner]] = True
    dead = ~(has_artery & has_vein) & ~touches
    return ~(dead[label[a]] & ~trunk)


def tree_pressure(table: pd.DataFrame, perfusion: float, p: dict[str, Any]) -> pd.Series:
    """Pressure drop (mmHg) between every node of the node table and the root of its tree, by
    Poiseuille's law with the flows of the growth state: what the trees themselves say about
    the pressure where a field cuts them."""
    index = table.index.to_numpy()
    row = pd.Series(np.arange(len(index)), index=index)
    parent = table["parent"].to_numpy()
    prow = np.where(parent >= 0, row.reindex(np.where(parent >= 0, parent, index[0])).to_numpy(), -1).astype(np.int64)
    xy = table[["x", "y"]].to_numpy()
    radius = table["radius"].to_numpy()
    length = np.where(prow >= 0, np.linalg.norm(xy - xy[np.maximum(prow, 0)], axis=1), 0.0)
    viscosity = p["plasma_cp"] * relative_viscosity(2000.0 * radius, p["haematocrit"]) * 7.50062e-6
    drop = 8.0 * viscosity * length * table["flow"].to_numpy() * perfusion / (np.pi * radius**4)
    total, jump = drop.copy(), prow.copy()
    for _ in range(40):
        has = jump >= 0
        if not has.any():
            break
        total = total + np.where(has, total[np.maximum(jump, 0)], 0.0)
        jump = np.where(has, jump[np.maximum(jump, 0)], -1)
    return pd.Series(total, index=index)


def solve_flow(
    nodes: pd.DataFrame,
    segs: pd.DataFrame,
    inflow: list[tuple[int, float]],
    held: list[tuple[int, float]],
    given: np.ndarray,
    perfusion: float,
    p: dict[str, Any],
) -> dict[str, Any]:
    """Pressures and flows of the network.

    Poiseuille flow in every segment with the in vivo viscosity law at a uniform discharge
    haematocrit. Boundary conditions from the trees of the growth state: where the edge of
    the network cuts an arteriole, the flow that the growth state has in it enters or
    leaves (``inflow``: node, mm^2 of tissue; times the perfusion); where it cuts a venule
    the pressure is held at the value that the venous tree has there (``held``: node,
    mmHg). The solution is written into ``segs`` (flow in mm^3/s from a to b, speed in
    mm/s) and ``nodes`` (pressure in mmHg). A piece that has no held node is not solved."""
    n = len(nodes)
    a, b = segs["a"].to_numpy(), segs["b"].to_numpy()
    xyz = nodes[["x", "y", "depth"]].to_numpy()
    length = np.maximum(np.linalg.norm(xyz[a] - xyz[b], axis=1), 1e-5)
    radius = segs["radius"].to_numpy()
    viscosity = p["plasma_cp"] * relative_viscosity(2000.0 * radius, p["haematocrit"]) * 7.50062e-6  # mmHg s
    conductance = np.pi * radius**4 / (8.0 * viscosity * length)  # mm^3 / s / mmHg
    solved = ~np.isfinite(given)  # the drawn arterioles carry a given flow and are left out
    graph = sparse.coo_matrix((np.ones(int(solved.sum())), (a[solved], b[solved])), shape=(n, n))
    count, label = csgraph.connected_components(graph, directed=False)
    fixed = np.full(n, np.nan)
    for node, value in held:
        fixed[node] = value
    is_fixed = np.isfinite(fixed)
    has_held = np.zeros(count, bool)
    has_held[label[is_fixed]] = True
    source = np.zeros(n)
    lost = 0.0
    for node, f in inflow:
        if has_held[label[node]] and not is_fixed[node]:
            source[node] += perfusion * f
        elif f > 0:
            lost += f
    part = has_held[label]
    free = part & ~is_fixed
    index = np.full(n, -1, dtype=np.int64)
    index[free] = np.arange(int(free.sum()))
    size = int(free.sum())
    use = part[a] & part[b] & solved
    ua, ub, g = a[use], b[use], conductance[use]
    rhs = source[free].copy()
    rows, cols, vals = [], [], []
    for u, v in ((ua, ub), (ub, ua)):
        mine = free[u]
        rows.append(index[u[mine]])
        cols.append(index[u[mine]])
        vals.append(g[mine])
        both = mine & free[v]
        rows.append(index[u[both]])
        cols.append(index[v[both]])
        vals.append(-g[both])
        edge = mine & is_fixed[v]
        np.add.at(rhs, index[u[edge]], g[edge] * fixed[v[edge]])
    lap = sparse.coo_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(size, size)).tocsc()
    pressure = np.full(n, np.nan)
    pressure[free] = spsolve(lap, rhs)
    pressure[is_fixed & part] = fixed[is_fixed & part]
    flow = np.where(use, conductance * (pressure[a] - pressure[b]), np.nan)
    flow = np.where(solved, flow, perfusion * given)
    # pressure along the drawn arterioles: unknown here (they are not solved)
    segs["flow"] = flow
    segs["speed"] = np.abs(flow) / (np.pi * radius**2)
    nodes["pressure"] = pressure
    residual = np.zeros(n)
    np.add.at(residual, a[use], -flow[use])
    np.add.at(residual, b[use], flow[use])
    residual += source
    entering = perfusion * sum(f for node, f in inflow if f > 0 and has_held[label[node]])
    return {
        "nodes_solved": int(part.sum()),
        "pieces": int(count),
        "arterial_inflow_mm3_per_s": float(entering),
        "arterial_inflow_not_delivered_share": float(lost / max(sum(f for _, f in inflow if f > 0), 1e-12)),
        "venous_outflow_mm3_per_s": float(-residual[is_fixed & part].sum()),
        "largest_residual_over_inflow": float(np.abs(residual[free]).max() / max(entering, 1e-12)),
        "segments_not_solved": int((~use).sum()),
    }


def write_layers(prefix: str, seed: int, anat: dict[str, Any], centre, side: float, margin: float, step: float = 0.05) -> None:
    """Depth of every layer boundary on a grid over the field (the same model defines the slabs)."""
    L = layer_model.Layers(seed, anat)
    half = side / 2 + margin
    axis_x = np.arange(centre[0] - half, centre[0] + half + 1e-9, step)
    axis_y = np.arange(centre[1] - half, centre[1] + half + 1e-9, step)
    gx, gy = np.meshgrid(axis_x, axis_y)
    bounds = L.boundaries(np.column_stack([gx.ravel(), gy.ravel()]))
    np.savez_compressed(
        f"{prefix}_layers.npz", x=axis_x, y=axis_y,
        **{name: bounds[name].reshape(gx.shape).astype(np.float32) for name in ("nfl", "gcl", "ipl", "inl", "opl", "onl", "pr")},
    )


def main() -> None:
    seed, cx, cy, side, prefix = int(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
    start = time.time()
    state, table = grown(seed)
    loaded = time.time()
    nodes, segs, meta = make_network(seed, (cx, cy), side, eye=(state, table))
    meta["seconds"]["network"] = round(time.time() - loaded, 2)
    meta["seconds"]["eye_from_cache"] = round(loaded - start, 2)
    meta["peak_memory_mb"] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1)
    ix.save(prefix, nodes, segs, meta)
    write_layers(prefix, seed, state["anat"], (cx, cy), side, PARAMS["margin"])
    wiring = {k: v for k, v in meta["wiring"].items() if k != "collecting_xy"}
    print(json.dumps({"counts": meta["counts"], "seconds": meta["seconds"], "peak_memory_mb": meta["peak_memory_mb"], "wiring": wiring, "flow": meta["flow"], "crossings": meta["crossings"]}, default=float))
    print(ix.length_per_area(nodes, segs, (cx, cy), side).round(2).to_string(index=False))


if __name__ == "__main__":
    main()
