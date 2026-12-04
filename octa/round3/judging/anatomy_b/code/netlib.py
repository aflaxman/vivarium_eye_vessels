"""Common code of the judge's measurements: one reader and one set of definitions for the
networks of every design. Round 1's file (design/judging/anatomy_code/netlib.py), with one change
for round 2: a network is read by its prefix (a design is a folder with networks/ and proto/), and
`weighted_stats` also gives the quartiles.

Nothing here comes from a designer's measuring script. The only things taken from a network
are the interchange columns (x, y, depth; a, b, radius, kind, bed, flow, speed), the node
column pressure where it is there, and the column role for one purpose: role 0 marks, in all
three designs, the rows of the node table (the drawn arterioles and venules). That reading of
role 0 is checked against a freshly grown eye in trees_check.py.

Definitions used everywhere
- drawn vessel ("tree"): a segment that is a piece of the node table (role 0).
- capillary by calibre: any other vessel with a lumen below 10 um (the definition of Chan 2012:
  no smooth muscle, below 10 um). "capillary by label" is kind == 3; both are reported where
  they differ.
- length per area: projected (en face) length of the centrelines inside a region over the area
  of the region, the length taken exactly by cutting every segment into pieces of at most 2 um
  and counting a piece where its middle lies.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from scipy import ndimage, sparse
from scipy.sparse import csgraph


ARTERY, VEIN, CAPILLARY = 1, 2, 3
BEDS = {0: "nerve fibre layer", 1: "superficial", 2: "intermediate", 3: "deep", 4: "connecting"}
CAPILLARY_BELOW_UM = 10.0


@dataclass
class Net:
    design: str
    name: str
    prefix: Path
    meta: dict[str, Any]
    x: np.ndarray
    y: np.ndarray
    depth: np.ndarray
    pressure: np.ndarray | None
    a: np.ndarray
    b: np.ndarray
    radius: np.ndarray
    kind: np.ndarray
    bed: np.ndarray
    role: np.ndarray
    flow: np.ndarray
    speed: np.ndarray
    extra: dict[str, np.ndarray] = field(default_factory=dict)

    @property
    def n_nodes(self) -> int:
        return len(self.x)

    @property
    def n_segments(self) -> int:
        return len(self.a)

    @property
    def diameter_um(self) -> np.ndarray:
        return 2000.0 * self.radius

    @property
    def tree(self) -> np.ndarray:
        return self.role == 0

    @property
    def capillary(self) -> np.ndarray:
        """Capillary by calibre: not a drawn vessel and a lumen below 10 um."""
        return ~self.tree & (self.diameter_um < CAPILLARY_BELOW_UM)

    @property
    def length2(self) -> np.ndarray:
        return np.hypot(self.x[self.a] - self.x[self.b], self.y[self.a] - self.y[self.b])

    @property
    def length3(self) -> np.ndarray:
        return np.sqrt(self.length2**2 + (self.depth[self.a] - self.depth[self.b]) ** 2)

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

    def degree(self) -> np.ndarray:
        return np.bincount(np.concatenate([self.a, self.b]), minlength=self.n_nodes)


def load(design: str, name: str, prefix: Path | str) -> Net:
    prefix = Path(prefix)
    nodes = pd.read_parquet(f"{prefix}_nodes.parquet")
    segments = pd.read_parquet(f"{prefix}_segments.parquet")
    meta = json.loads(Path(f"{prefix}.json").read_text())
    index = pd.Index(nodes.index)
    if not index.is_unique:
        raise ValueError("node ids are not unique")
    a = index.get_indexer(segments["a"].to_numpy())
    b = index.get_indexer(segments["b"].to_numpy())
    if (a < 0).any() or (b < 0).any():
        raise ValueError("a segment names a node that is not in the node table")
    known = {"a", "b", "radius", "kind", "bed", "role", "flow", "speed"}
    return Net(
        design=design,
        name=name,
        prefix=prefix,
        meta=meta,
        x=nodes["x"].to_numpy(float),
        y=nodes["y"].to_numpy(float),
        depth=nodes["depth"].to_numpy(float),
        pressure=nodes["pressure"].to_numpy(float) if "pressure" in nodes else None,
        a=a,
        b=b,
        radius=segments["radius"].to_numpy(float),
        kind=segments["kind"].to_numpy(int),
        bed=segments["bed"].to_numpy(int),
        role=segments["role"].to_numpy(int) if "role" in segments else np.full(len(segments), -1),
        flow=segments["flow"].to_numpy(float),
        speed=segments["speed"].to_numpy(float),
        extra={c: segments[c].to_numpy() for c in segments.columns if c not in known}
        | {f"node_{c}": nodes[c].to_numpy() for c in nodes.columns if c not in ("x", "y", "depth", "pressure")},
    )


@dataclass
class Pieces:
    """Every segment cut into pieces of at most `step`; a piece is a point with a length."""

    seg: np.ndarray
    x: np.ndarray
    y: np.ndarray
    depth: np.ndarray
    len2: np.ndarray
    len3: np.ndarray


def pieces(net: Net, mask: np.ndarray | None = None, step: float = 0.002) -> Pieces:
    index = np.arange(net.n_segments) if mask is None else np.flatnonzero(mask)
    xa, ya, da = net.x[net.a[index]], net.y[net.a[index]], net.depth[net.a[index]]
    xb, yb, db = net.x[net.b[index]], net.y[net.b[index]], net.depth[net.b[index]]
    len2 = np.hypot(xb - xa, yb - ya)
    len3 = np.sqrt(len2**2 + (db - da) ** 2)
    count = np.maximum(1, np.ceil(len2 / step).astype(int))
    seg = np.repeat(index, count)
    first = np.cumsum(count) - count
    k = np.arange(count.sum()) - np.repeat(first, count)
    n = np.repeat(count, count)
    t = (k + 0.5) / n
    rep = lambda v: np.repeat(v, count)  # noqa: E731
    return Pieces(
        seg=seg,
        x=rep(xa) + t * rep(xb - xa),
        y=rep(ya) + t * rep(yb - ya),
        depth=rep(da) + t * rep(db - da),
        len2=rep(len2) / n,
        len3=rep(len3) / n,
    )


def in_box(x: np.ndarray, y: np.ndarray, centre: tuple[float, float], side: float) -> np.ndarray:
    return (np.abs(x - centre[0]) <= side / 2) & (np.abs(y - centre[1]) <= side / 2)


# ----------------------------------------------------------------------------- rasters


def capsule_mask(
    xa: np.ndarray,
    ya: np.ndarray,
    xb: np.ndarray,
    yb: np.ndarray,
    half_width: np.ndarray | float,
    x0: float,
    y0: float,
    px: float,
    nx: int,
    ny: int,
) -> np.ndarray:
    """True where the centre of a pixel lies within half_width of a segment (exact).

    Pixel (row j, column i) has its centre at (x0 + (i + 0.5) px, y0 + (j + 0.5) px).
    """
    mask = np.zeros((ny, nx), dtype=bool)
    half = np.broadcast_to(np.asarray(half_width, dtype=float), xa.shape)
    ua, va = (xa - x0) / px - 0.5, (ya - y0) / px - 0.5
    ub, vb = (xb - x0) / px - 0.5, (yb - y0) / px - 0.5
    hw = half / px
    lo_u = np.floor(np.minimum(ua, ub) - hw).astype(int)
    hi_u = np.ceil(np.maximum(ua, ub) + hw).astype(int)
    lo_v = np.floor(np.minimum(va, vb) - hw).astype(int)
    hi_v = np.ceil(np.maximum(va, vb) + hw).astype(int)
    keep = (hi_u >= 0) & (lo_u < nx) & (hi_v >= 0) & (lo_v < ny)
    for i in np.flatnonzero(keep):
        u0, u1 = max(lo_u[i], 0), min(hi_u[i], nx - 1)
        v0, v1 = max(lo_v[i], 0), min(hi_v[i], ny - 1)
        if u1 < u0 or v1 < v0:
            continue
        uu = np.arange(u0, u1 + 1)[None, :]
        vv = np.arange(v0, v1 + 1)[:, None]
        du, dv = ub[i] - ua[i], vb[i] - va[i]
        ll = du * du + dv * dv
        if ll > 0:
            t = np.clip(((uu - ua[i]) * du + (vv - va[i]) * dv) / ll, 0.0, 1.0)
        else:
            t = np.zeros((1, 1))
        dist2 = (uu - ua[i] - t * du) ** 2 + (vv - va[i] - t * dv) ** 2
        mask[v0 : v1 + 1, u0 : u1 + 1] |= dist2 <= hw[i] ** 2
    return mask


def raster(
    net: Net,
    seg_mask: np.ndarray,
    box: tuple[float, float, float, float],
    px: float,
    half_width: np.ndarray | float | None = None,
) -> np.ndarray:
    """Lumens (or centrelines of a given half width) of the chosen segments on a pixel grid."""
    x0, y0, x1, y1 = box
    nx, ny = int(round((x1 - x0) / px)), int(round((y1 - y0) / px))
    index = np.flatnonzero(seg_mask)
    xa, ya, xb, yb = net.x[net.a[index]], net.y[net.a[index]], net.x[net.b[index]], net.y[net.b[index]]
    reach = net.radius[index].max() if half_width is None and len(index) else 0.02
    near = (
        (np.maximum(xa, xb) > x0 - reach)
        & (np.minimum(xa, xb) < x1 + reach)
        & (np.maximum(ya, yb) > y0 - reach)
        & (np.minimum(ya, yb) < y1 + reach)
    )
    hw = net.radius[index][near] if half_width is None else half_width
    if isinstance(hw, np.ndarray) and hw.shape == index.shape:
        hw = hw[near]
    return capsule_mask(xa[near], ya[near], xb[near], yb[near], hw, x0, y0, px, nx, ny)


def closed_faces(lines: np.ndarray, px: float) -> tuple[np.ndarray, float]:
    """Areas (mm^2) of the regions that the lines enclose, and the share of the picture in them.

    A region that touches the border of the picture is not enclosed. The pixels of the lines
    are given to the nearest region, so that the areas are those between centrelines.
    """
    labels, count = ndimage.label(~lines)
    if count == 0:
        return np.zeros(0), 0.0
    border = np.unique(np.concatenate([labels[0], labels[-1], labels[:, 0], labels[:, -1]]))
    _, nearest = ndimage.distance_transform_edt(lines, return_indices=True)
    full = labels[nearest[0], nearest[1]]
    area = np.bincount(full.ravel(), minlength=count + 1).astype(float) * px * px
    closed = np.ones(count + 1, dtype=bool)
    closed[border] = False
    closed[0] = False
    return area[closed], float(area[closed].sum() / (lines.size * px * px))


# ----------------------------------------------------------------------------- graph


def adjacency(net: Net, seg_mask: np.ndarray | None = None) -> sparse.csr_matrix:
    index = np.arange(net.n_segments) if seg_mask is None else np.flatnonzero(seg_mask)
    n = net.n_nodes
    data = np.ones(len(index), dtype=np.int8)
    m = sparse.coo_matrix((data, (net.a[index], net.b[index])), shape=(n, n))
    return (m + m.T).tocsr()


def node_components(net: Net, seg_mask: np.ndarray | None = None) -> np.ndarray:
    return csgraph.connected_components(adjacency(net, seg_mask), directed=False)[1]


def strands(net: Net, seg_mask: np.ndarray | None = None, break_nodes: np.ndarray | None = None) -> np.ndarray:
    """Number of the vessel between two junctions that each chosen segment belongs to (-1 else).

    Two segments are one vessel if they share a node at which exactly two of the chosen
    segments meet and which is not one of break_nodes (a boolean array over the nodes).
    """
    index = np.arange(net.n_segments) if seg_mask is None else np.flatnonzero(seg_mask)
    degree = np.bincount(np.concatenate([net.a[index], net.b[index]]), minlength=net.n_nodes)
    m = len(index)
    ends = np.concatenate([net.a[index], net.b[index]])
    which = np.concatenate([np.arange(m), np.arange(m)])
    through = degree[ends] == 2
    if break_nodes is not None:
        through &= ~break_nodes[ends]
    ends, which = ends[through], which[through]
    order = np.argsort(ends, kind="stable")
    ends, which = ends[order], which[order]
    pair_a, pair_b = which[0::2], which[1::2]
    if len(ends) % 2 or (len(ends) and (ends[0::2] != ends[1::2]).any()):
        raise RuntimeError("degree-two bookkeeping failed")
    graph = sparse.coo_matrix((np.ones(len(pair_a), dtype=np.int8), (pair_a, pair_b)), shape=(m, m))
    labels = csgraph.connected_components(graph, directed=False)[1]
    out = np.full(net.n_segments, -1)
    out[index] = labels
    return out


def weighted_quantile(values: np.ndarray, weights: np.ndarray, q: float | list[float]) -> np.ndarray:
    order = np.argsort(values)
    v, w = values[order], weights[order]
    c = np.cumsum(w) - 0.5 * w
    return np.interp(np.atleast_1d(q), c / w.sum(), v)


def weighted_stats(values: np.ndarray, weights: np.ndarray) -> dict[str, float]:
    if len(values) == 0 or weights.sum() == 0:
        return {"mean": float("nan"), "sd": float("nan"), "median": float("nan"), "p5": float("nan"), "p25": float("nan"), "p75": float("nan"), "p95": float("nan")}
    mean = float(np.average(values, weights=weights))
    sd = float(np.sqrt(np.average((values - mean) ** 2, weights=weights)))
    p5, p25, median, p75, p95 = weighted_quantile(values, weights, [0.05, 0.25, 0.5, 0.75, 0.95])
    return {"mean": mean, "sd": sd, "median": float(median), "p5": float(p5), "p25": float(p25), "p75": float(p75), "p95": float(p95)}


def rounded(value: Any, digits: int = 4) -> Any:
    if isinstance(value, dict):
        return {str(k): rounded(v, digits) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [rounded(v, digits) for v in value]
    if isinstance(value, (np.floating, float)):
        v = float(value)
        if not np.isfinite(v):
            return None
        return float(f"{v:.{digits}g}") if abs(v) < 1e4 else round(v, 1)
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, np.bool_):
        return bool(value)
    if isinstance(value, np.ndarray):
        return rounded(value.tolist(), digits)
    return value
