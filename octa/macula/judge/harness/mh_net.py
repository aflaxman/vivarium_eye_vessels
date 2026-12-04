"""A network of one field in the exchange format, as the harness reads it, and the grown eye behind it.

The files are those the designs of round 2 and the bed generator of this study write
(PREFIX_nodes.parquet, PREFIX_segments.parquet, PREFIX.json, PREFIX_layers.npz). What the harness takes
from them: nodes x, y, depth; pieces a, b, radius, kind, bed, role; the names of the roles
(`meta["roles"]`); field, seed and the two calibre traits of the eye (`meta["anat"]["eye"]`); the layer
file. Nothing else: no column that only one design writes.

Words used by every module of the harness

drawn piece     a piece whose ROLE NAME is one of `TREE_ROLES`: a vessel that the network draws as an
                arteriole or venule of the trees. (Round 2 has one such role, "drawn vessel", index 0;
                the thin-twigs code adds "pathway vessel"; the specification has "kept vessel of the
                node table" and "pathway vessel of the node table". A design that draws arterioles or
                venules of its own and wants them counted with the trees names their roles in
                `meta["tree_roles"]`.)
lumen           2000 x radius, um: the lumen the eye has (what a picture can show).
average lumen   the lumen over the calibre trait of the eye, a vein's also over its vein-to-artery
                trait: the lumen the same flow has in an eye of average calibre. The label cut of the
                specification (15 um, 0.205 mm2 of flow) is a cut of the average lumen.
kept piece      a drawn piece that the labels call an arteriole or venule: average lumen of
                `LABEL_CUT_UM` or more and no pathway role. A pathway piece is the other drawn pieces.
superficial     a piece whose middle lies above the lower bound of the superficial slab of the
slab            AngioVue and Triton presets of the chain: 9 um above the IPL/INL border of the layer
                file at its place (`chainm.Scene`: `cut = ipl_inl - 9.0`). By depth, not by bed label.
field proper    the field without its margin; ring: 0.5 to 1.4 mm from the fovea (the origin).
"""
from __future__ import annotations

import json
import pickle
import sys
import time
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.interpolate import RegularGridInterpolator

TREE_ROLES = ("drawn vessel", "kept vessel of the node table", "pathway vessel", "pathway vessel of the node table")
PATHWAY_ROLES = ("pathway vessel", "pathway vessel of the node table")
LABEL_CUT_UM = 15.0
SLAB_ABOVE_IPL_INL_MM = 0.009
RING_MM = (0.5, 1.4)
EYES = Path(__file__).resolve().parent / "work" / "eyes"


@dataclass
class Net:
    prefix: Path
    nodes: pd.DataFrame
    segments: pd.DataFrame
    meta: dict
    layers: dict

    # ------------------------------------------------------------------ columns
    @cached_property
    def xyz(self) -> np.ndarray:
        return self.nodes[["x", "y", "depth"]].to_numpy(float)

    @cached_property
    def a(self) -> np.ndarray:
        return pd.Index(self.nodes.index).get_indexer(self.segments["a"].to_numpy())

    @cached_property
    def b(self) -> np.ndarray:
        return pd.Index(self.nodes.index).get_indexer(self.segments["b"].to_numpy())

    @cached_property
    def radius(self) -> np.ndarray:
        return self.segments["radius"].to_numpy(float)

    @cached_property
    def kind(self) -> np.ndarray:
        return self.segments["kind"].to_numpy().astype(int)

    @cached_property
    def bed(self) -> np.ndarray:
        return self.segments["bed"].to_numpy().astype(int)

    @cached_property
    def role(self) -> np.ndarray:
        return self.segments["role"].to_numpy().astype(int)

    @property
    def roles(self) -> list[str]:
        return list(self.meta["roles"])

    @cached_property
    def tree(self) -> np.ndarray:
        """Drawn pieces (by the name of their role)."""
        names = set(TREE_ROLES) | set(self.meta.get("tree_roles", []))
        return np.isin(self.role, [k for k, name in enumerate(self.roles) if name in names])

    @cached_property
    def lumen_um(self) -> np.ndarray:
        return 2000.0 * self.radius

    @cached_property
    def average_um(self) -> np.ndarray:
        eye = self.meta["anat"]["eye"]
        trait = np.where(self.kind == 2, eye["caliber"] * eye["vein_to_artery"], eye["caliber"])
        return self.lumen_um / trait

    @cached_property
    def kept(self) -> np.ndarray:
        pathway_role = np.isin(self.role, [k for k, name in enumerate(self.roles) if name in PATHWAY_ROLES])
        return self.tree & ~pathway_role & (self.average_um >= LABEL_CUT_UM)

    # ------------------------------------------------------------------ places
    @cached_property
    def mid(self) -> np.ndarray:
        return 0.5 * (self.xyz[self.a] + self.xyz[self.b])

    @cached_property
    def len2(self) -> np.ndarray:
        return np.hypot(*(self.xyz[self.a, :2] - self.xyz[self.b, :2]).T)

    @cached_property
    def len3(self) -> np.ndarray:
        return np.linalg.norm(self.xyz[self.a] - self.xyz[self.b], axis=1)

    @property
    def centre(self) -> tuple[float, float]:
        c = self.meta["field"]["centre"]
        return float(c[0]), float(c[1])

    @property
    def side(self) -> float:
        return float(self.meta["field"]["side"])

    @property
    def margin(self) -> float:
        return float(self.meta["field"].get("margin", 0.0))

    @property
    def seed(self) -> int:
        return int(self.meta["seed"])

    def layer(self, name: str, x: np.ndarray, y: np.ndarray) -> np.ndarray:
        """A boundary of the layer file at places (mm below the inner limiting membrane)."""
        f = RegularGridInterpolator((self.layers["y"], self.layers["x"]), self.layers[name].astype(float), bounds_error=False, fill_value=None)
        return f(np.column_stack([y, x]))

    @cached_property
    def superficial(self) -> np.ndarray:
        """Pieces of the superficial slab of the chain's AngioVue and Triton presets (by depth)."""
        return self.mid[:, 2] < self.layer("z_ipl_inl", self.mid[:, 0], self.mid[:, 1]) - SLAB_ABOVE_IPL_INL_MM

    @cached_property
    def in_field(self) -> np.ndarray:
        cx, cy = self.centre
        return (np.abs(self.mid[:, 0] - cx) <= self.side / 2) & (np.abs(self.mid[:, 1] - cy) <= self.side / 2)

    @cached_property
    def in_ring(self) -> np.ndarray:
        r = np.hypot(self.mid[:, 0], self.mid[:, 1])
        return (r >= RING_MM[0]) & (r <= RING_MM[1])

    def degree(self, pieces: np.ndarray) -> np.ndarray:
        """Number of the chosen pieces (a boolean array over the pieces) at every node."""
        return np.bincount(np.r_[self.a[pieces], self.b[pieces]], minlength=len(self.nodes))


def load(prefix: str | Path) -> Net:
    prefix = Path(prefix)
    nodes = pd.read_parquet(f"{prefix}_nodes.parquet")
    segments = pd.read_parquet(f"{prefix}_segments.parquet")
    meta = json.loads(Path(f"{prefix}.json").read_text())
    with np.load(f"{prefix}_layers.npz") as z:
        layers = {k: z[k] for k in z.files}
    if "roles" not in meta or "role" not in segments:
        raise ValueError(f"{prefix}: the harness needs the column `role` and the names of the roles (meta['roles'])")
    net = Net(prefix, nodes, segments, meta, layers)
    if (net.a < 0).any() or (net.b < 0).any():
        raise ValueError(f"{prefix}: a piece names a node that the node table does not have")
    return net


def grown(seed: int):
    """(state, node table) of an eye, grown once with the pinned engine and kept under work/eyes (the form
    in which the prototypes keep their eyes, so that their builders and the judge's solver read the same
    file). The eye is only read."""
    path = EYES / f"eye{int(seed)}.pkl"
    if path.exists():
        with open(path, "rb") as handle:
            return pickle.load(handle)
    from vivarium_eye_vessels.retina import network, plexus

    start = time.time()
    state = dict(plexus.run(int(seed)))
    nodes = network.vessel_network(state, int(seed))
    state.pop("rng", None)
    EYES.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    with open(tmp, "wb") as handle:
        pickle.dump((state, nodes), handle)
    tmp.rename(path)
    print(f"grew eye {seed} in {time.time() - start:.1f} s ({len(nodes)} rows)", file=sys.stderr, flush=True)
    return state, nodes
