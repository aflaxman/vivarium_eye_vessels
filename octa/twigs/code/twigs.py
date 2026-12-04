"""Rules for the thin twigs of the trees in the three-dimensional network of a field.

A rule is a function network -> network. A network is what the designs of round 2 write (the exchange
format of design/kit/interchange.py with the columns `role`, `unit`, `link` and a layer file):

    net = load(PREFIX)                    # nodes, segments, meta, layers
    out = apply(net, "T1+T2")             # see RULES below; the node table of the eye is grown or read
    save(OUT_PREFIX, out)                 # the four files, readable by every tool that reads the format

No rule changes the node table of the eye. It is read (eyes.node_table(seed), grown once with the pinned
engine and kept) for three things that a field cannot know by itself: which row of the node table a
drawn piece lies on, how far a point of a twig is from where the twig leaves a kept vessel, and how far
from its tip. With these a twig that the box of a field cuts gets the same lumen, course and depth as
in a larger field: every number is a function of the place of a node in the eye, of the node table and
of hashes of whole numbers (eye, vessel type, tissue site, wave number).

Words. A *drawn piece* is a row of the segment table with role "drawn vessel" (a part of at most 12 um
of a segment of the node table). Its *average lumen* is its lumen divided by the calibre trait of the
eye (and by the vein-to-artery trait for a vein): the lumen its flow has in an eye of average calibre.
A drawn piece is a *pathway piece* when its average lumen is below the cut (15 um unless said), a *kept
piece* otherwise. Lumens never grow away from the root, so the pathway pieces form subtrees: a *twig* is
one of them, from its *base* (the node where it leaves a kept vessel) to its tips. `s` is the length
along the tree from the base of the twig to a point, `to_tip` the length from the point to the farthest
tip beyond it.

The rules (each is said exactly in its function):

    T0  as specified: the twig keeps course, lumen and depth; pathway pieces get the role "pathway vessel"
    T1  lumen: taper from the lumen at the base to that of a first-order vessel at the tip ("taper"),
        or a cap at the lumen of a second-order vessel ("cap"), or both
    T2  course: a tissue-fixed wave across the twig, as fine as the waves of the bed's capillaries, ends fixed
    T3  depth: a twig whose unit feeds or drains no superficial bed dives to the bed it serves
    T5  the cut at another lumen (18, 20 um): a parameter of every rule, written "T1+T6@20"
    T6  course: the same wave as T2 with the amplitude and wavelengths of real small vessels (not in the task)
    (T4, the twig replaced by a chain of bed capillaries, is not built: log.md says why.)
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field, replace
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

CUT_UM = 15.0
PATHWAY_ROLE = "pathway vessel"
# lumens of the orders of An 2020 over the lumen of a capillary there (6.9 um): a1 8.4, v1 9.8, a2 10.9, v2 12.1
FIRST_ORDER = {1: 8.4 / 6.9, 2: 9.8 / 6.9}
SECOND_ORDER = {1: 10.9 / 6.9, 2: 12.1 / 6.9}
MASK = (1 << 64) - 1


# ----------------------------------------------------------------------------- hashes of whole numbers


def splitmix(x: np.ndarray | int) -> np.ndarray:
    """splitmix64 of unsigned 64-bit whole numbers."""
    z = (np.asarray(x, dtype=np.uint64) + np.uint64(0x9E3779B97F4A7C15)) & np.uint64(MASK)
    with np.errstate(over="ignore"):
        z = (z ^ (z >> np.uint64(30))) * np.uint64(0xBF58476D1CE4E5B9)
        z = (z ^ (z >> np.uint64(27))) * np.uint64(0x94D049BB133111EB)
    return z ^ (z >> np.uint64(31))


def hash_of(*parts) -> np.ndarray:
    """One hash of several whole numbers (arrays broadcast): each part is mixed into the hash of the ones
    before it. Negative whole numbers are taken modulo 2^64."""
    out = np.uint64(0x1234567)
    for part in parts:
        with np.errstate(over="ignore"):
            out = splitmix(np.asarray(out, dtype=np.uint64) ^ splitmix(np.asarray(part, dtype=np.int64).astype(np.uint64)))
    return out


def unit_interval(h: np.ndarray) -> np.ndarray:
    """A hash as a number in [0, 1)."""
    return (np.asarray(h, dtype=np.uint64) >> np.uint64(11)).astype(np.float64) / float(1 << 53)


# ----------------------------------------------------------------------------- a network


@dataclass
class Network:
    nodes: pd.DataFrame
    segments: pd.DataFrame
    meta: dict
    layers: dict = field(default_factory=dict)

    def copy(self) -> "Network":
        return Network(self.nodes.copy(), self.segments.copy(), json.loads(json.dumps(self.meta)), dict(self.layers))


def load(prefix: str | Path) -> Network:
    prefix = str(prefix)
    nodes = pd.read_parquet(prefix + "_nodes.parquet")
    segments = pd.read_parquet(prefix + "_segments.parquet")
    meta = json.loads(Path(prefix + ".json").read_text())
    layers = {}
    if Path(prefix + "_layers.npz").exists():
        with np.load(prefix + "_layers.npz") as z:
            layers = {k: z[k] for k in z.files}
    return Network(nodes, segments, meta, layers)


def save(prefix: str | Path, net: Network) -> None:
    prefix = str(prefix)
    Path(prefix).parent.mkdir(parents=True, exist_ok=True)
    net.nodes.to_parquet(prefix + "_nodes.parquet")
    net.segments.to_parquet(prefix + "_segments.parquet")
    Path(prefix + ".json").write_text(json.dumps(net.meta, indent=1, default=float) + "\n")
    if net.layers:
        np.savez_compressed(prefix + "_layers.npz", **net.layers)


def layer_depth(net: Network, name: str, x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """A boundary of the layer file at places (bilinear on its 20 um grid; mm below the ILM)."""
    gx, gy, z = net.layers["x"], net.layers["y"], net.layers[name]
    u = np.clip((x - gx[0]) / (gx[1] - gx[0]), 0, len(gx) - 1.001)
    v = np.clip((y - gy[0]) / (gy[1] - gy[0]), 0, len(gy) - 1.001)
    iu, iv = u.astype(int), v.astype(int)
    fu, fv = u - iu, v - iv
    return ((1 - fv) * (1 - fu) * z[iv, iu] + (1 - fv) * fu * z[iv, iu + 1] + fv * (1 - fu) * z[iv + 1, iu] + fv * fu * z[iv + 1, iu + 1]).astype(float)


# ----------------------------------------------------------------------------- the trees of the eye


@dataclass
class Tree:
    """The node table of an eye with what the rules need of it, for one cut."""

    cut_um: float
    x: np.ndarray
    y: np.ndarray
    parent: np.ndarray
    vtype: np.ndarray
    lumen_um: np.ndarray
    average_um: np.ndarray
    length: np.ndarray  # mm, of the segment from the parent to the row
    pathway: np.ndarray  # the row is below the cut (and has a parent)
    base: np.ndarray  # for a pathway row: the row of its twig that leaves a kept vessel; -1 otherwise
    s_end: np.ndarray  # mm along the tree from the base of the twig to the node of the row
    to_tip: np.ndarray  # mm from the node of the row to the farthest tip beyond it
    name: np.ndarray  # the tissue site that names the twig (the first site on its main course); -1 if none
    children: np.ndarray  # number of rows that hang on the row


def average_lumen_um(eye: pd.DataFrame) -> np.ndarray:
    traits = eye.attrs["anat"]["eye"]
    trait = np.where(eye["vtype"].to_numpy() == 2, traits["caliber"] * traits["vein_to_artery"], traits["caliber"])
    return 2000.0 * eye["radius"].to_numpy() / trait


def tree_of(eye: pd.DataFrame, cut_um: float = CUT_UM) -> Tree:
    x, y = eye["x"].to_numpy(float), eye["y"].to_numpy(float)
    parent = eye["parent"].to_numpy().astype(np.int64)
    n = len(eye)
    has = parent >= 0
    safe = np.maximum(parent, 0)
    vtype = eye["vtype"].to_numpy().astype(np.int64)
    lumen = 2000.0 * eye["radius"].to_numpy(float)
    average = average_lumen_um(eye)
    length = np.where(has, np.hypot(x - x[safe], y - y[safe]), 0.0)
    pathway = has & (average < cut_um)
    # a pathway row whose parent row is kept (or is a root) is the base of a twig
    is_base = pathway & ~pathway[safe]
    # rows in an order in which a parent comes before its children
    depth = np.zeros(n, dtype=np.int64)
    pointer = parent.copy()
    while (pointer >= 0).any():
        depth += pointer >= 0
        pointer = np.where(pointer >= 0, parent[np.maximum(pointer, 0)], -1)
    order = np.argsort(depth, kind="stable")
    base = np.full(n, -1, dtype=np.int64)
    s_end = np.zeros(n)
    for row in order:
        if not pathway[row]:
            continue
        if is_base[row]:
            base[row], s_end[row] = row, length[row]
        else:
            base[row], s_end[row] = base[parent[row]], s_end[parent[row]] + length[row]
    to_tip = np.zeros(n)
    children = np.bincount(parent[has], minlength=n)
    flow = eye["flow"].to_numpy(float)
    site = eye["site"].to_numpy().astype(np.int64)
    # the main child of a row: the child of the larger flow, then of the lower site, then of the lower row
    main = np.full(n, -1, dtype=np.int64)
    for row in np.lexsort((-np.arange(n), -site, flow)):  # ascending flow: the last writer has the largest
        if has[row]:
            main[parent[row]] = row
    for row in order[::-1]:
        if has[row]:
            to_tip[parent[row]] = max(to_tip[parent[row]], to_tip[row] + length[row])
    name = np.full(n, -1, dtype=np.int64)
    for row in np.nonzero(is_base)[0]:
        here = row
        while here >= 0 and site[here] < 0:
            here = main[here]
        name[row] = site[here] if here >= 0 else -1
    name = np.where(base >= 0, name[np.maximum(base, 0)], -1)
    return Tree(cut_um, x, y, parent, vtype, lumen, average, length, pathway, base, s_end, to_tip, name, children)


@dataclass
class Drawn:
    """The drawn pieces of a network on the trees of its eye."""

    index: np.ndarray  # rows of the segment table that are drawn pieces
    row: np.ndarray  # the row of the node table each lies on
    child: np.ndarray  # its node on the side of the tip
    par: np.ndarray  # its node on the side of the root
    t_child: np.ndarray  # place of the child node along the segment of the row (0 at the parent, 1 at the row)
    t_par: np.ndarray
    pathway: np.ndarray  # the piece is below the cut
    tree: Tree

    def s(self, t: np.ndarray) -> np.ndarray:
        """Length along the tree from the base of the twig to the place t of each piece's row (mm)."""
        return self.tree.s_end[self.row] - (1.0 - t) * self.tree.length[self.row]

    def to_tip(self, t: np.ndarray) -> np.ndarray:
        return self.tree.to_tip[self.row] + (1.0 - t) * self.tree.length[self.row]


def drawn_role(net: Network) -> list[int]:
    roles = net.meta.get("roles", [])
    return [k for k, name in enumerate(roles) if name in ("drawn vessel", PATHWAY_ROLE, "kept vessel of the node table", "pathway vessel of the node table")]


def drawn_of(net: Network, eye: pd.DataFrame, cut_um: float = CUT_UM, tree: Tree | None = None) -> Drawn:
    """Put every drawn piece on its row of the node table (it lies on the straight segment from the
    parent of the row to the row; found by the place of its middle, to 1e-7 mm)."""
    tree = tree_of(eye, cut_um) if tree is None else tree
    seg = net.segments
    index = np.nonzero(np.isin(seg["role"].to_numpy(), drawn_role(net)))[0]
    a, b = seg["a"].to_numpy()[index], seg["b"].to_numpy()[index]
    kind = seg["kind"].to_numpy()[index]
    nx, ny = net.nodes["x"].to_numpy(float), net.nodes["y"].to_numpy(float)
    mx, my = 0.5 * (nx[a] + nx[b]), 0.5 * (ny[a] + ny[b])
    has = tree.parent >= 0
    lo = (mx.min() - 0.3, my.min() - 0.3) if len(index) else (0.0, 0.0)
    hi = (mx.max() + 0.3, my.max() + 0.3) if len(index) else (0.0, 0.0)
    rows = np.nonzero(has & (tree.x > lo[0]) & (tree.x < hi[0]) & (tree.y > lo[1]) & (tree.y < hi[1]))[0]
    px, py = tree.x[tree.parent[rows]], tree.y[tree.parent[rows]]
    cx, cy = tree.x[rows], tree.y[rows]
    finder = cKDTree(np.c_[0.5 * (cx + px), 0.5 * (cy + py)])
    k = min(16, len(rows))
    _, near = finder.query(np.c_[mx, my], k=k)
    near = near.reshape(len(index), k)
    best = np.full(len(index), np.inf)
    which = np.full(len(index), -1, dtype=np.int64)
    for j in range(k):
        r = near[:, j]
        ux, uy = cx[r] - px[r], cy[r] - py[r]
        l2 = np.maximum(ux * ux + uy * uy, 1e-30)
        t = ((mx - px[r]) * ux + (my - py[r]) * uy) / l2
        off = np.abs((mx - px[r]) * uy - (my - py[r]) * ux) / np.sqrt(l2)
        off = np.where((t > -1e-9) & (t < 1.0 + 1e-9) & (tree.vtype[rows[r]] == kind), off, np.inf)
        better = off < best
        best[better], which[better] = off[better], rows[r[better]]
    if len(index) and not (best < 1e-7).all():
        raise ValueError(f"{int((best >= 1e-7).sum())} drawn pieces lie on no segment of the node table of the eye")
    # which end of a piece is on the side of the tip: the one farther along its row
    pr, pc = tree.x[tree.parent[which]], tree.y[tree.parent[which]]
    ux, uy = tree.x[which] - pr, tree.y[which] - pc
    l2 = np.maximum(ux * ux + uy * uy, 1e-30)
    ta = ((nx[a] - pr) * ux + (ny[a] - pc) * uy) / l2
    tb = ((nx[b] - pr) * ux + (ny[b] - pc) * uy) / l2
    a_is_child = ta > tb
    child, par = np.where(a_is_child, a, b), np.where(a_is_child, b, a)
    t_child, t_par = np.clip(np.where(a_is_child, ta, tb), 0.0, 1.0), np.clip(np.where(a_is_child, tb, ta), 0.0, 1.0)
    return Drawn(index, which, child, par, t_child, t_par, tree.pathway[which], tree)


def drawn_of_any(net: Network, eye: pd.DataFrame, cut_um: float = CUT_UM) -> Drawn:
    """`drawn_of` for a network that a rule may have changed: a course rule moves nodes off their rows, so
    the pieces are put on their rows by the unchanged places that the rule kept in `meta` (none kept: the
    network is unchanged in the plane)."""
    moved = net.meta.get("twig_rule_moved")
    if not moved:
        return drawn_of(net, eye, cut_um)
    plain = net.copy()
    x, y = plain.nodes["x"].to_numpy().copy(), plain.nodes["y"].to_numpy().copy()
    x[np.array(moved["node"], dtype=np.int64)] -= np.array(moved["dx"])
    y[np.array(moved["node"], dtype=np.int64)] -= np.array(moved["dy"])
    plain.nodes["x"], plain.nodes["y"] = x, y
    return drawn_of(plain, eye, cut_um)


# ----------------------------------------------------------------------------- the rules


def _with_role(net: Network, drawn: Drawn) -> Network:
    """Pathway pieces get the role "pathway vessel" (appended to the list of roles if it is not there)."""
    out = net.copy()
    roles = list(out.meta.get("roles", []))
    if PATHWAY_ROLE not in roles:
        roles.append(PATHWAY_ROLE)
    out.meta["roles"] = roles
    role = out.segments["role"].to_numpy().copy()
    kept_role = roles.index("drawn vessel") if "drawn vessel" in roles else 0
    role[drawn.index] = np.where(drawn.pathway, roles.index(PATHWAY_ROLE), kept_role)
    out.segments["role"] = role.astype(out.segments["role"].dtype)
    return out


def t0(net: Network, drawn: Drawn) -> Network:
    """As specified: nothing but the role of the pathway pieces changes."""
    return _with_role(net, drawn)


def t1_lumen(net: Network, drawn: Drawn, taper: bool = True, cap: bool = False) -> Network:
    """The lumen of a pathway piece.

    taper: at the middle of the piece, lumen = tip + (base - tip) x to_tip / (s + to_tip), where base is
           the lumen that the node table gives the twig where it leaves the kept vessel, tip is the lumen
           of a first-order vessel in this eye (An 2020: 8.4 um arterial, 9.8 um venous, over their
           capillary of 6.9 um, times the capillary lumen of the eye: what hangs on a tip has that
           lumen), s the length along the tree from the base and to_tip the length to the farthest tip
           beyond. On a side branch of a twig to_tip is that of the branch, so a branch is never wider
           than the twig it leaves.
    cap:   lumen = at most that of a second-order vessel in this eye (10.9 um arterial, 12.1 um venous,
           over 6.9 um, times the capillary lumen of the eye).
    A piece never gets wider than the node table has it. Course, depth and labels do not change."""
    out = _with_role(net, drawn)
    tree = drawn.tree
    capillary = float(net.meta["traits"]["lumen_um"])
    pick = drawn.pathway
    idx = drawn.index[pick]
    row = drawn.row[pick]
    kind = tree.vtype[row]
    t_mid = 0.5 * (drawn.t_child[pick] + drawn.t_par[pick])
    s = tree.s_end[row] - (1.0 - t_mid) * tree.length[row]
    to_tip = tree.to_tip[row] + (1.0 - t_mid) * tree.length[row]
    old = 2000.0 * out.segments["radius"].to_numpy()[idx]
    new = old.copy()
    if taper:
        base = tree.lumen_um[tree.base[row]]
        tip = np.where(kind == 2, FIRST_ORDER[2], FIRST_ORDER[1]) * capillary
        share = to_tip / np.maximum(s + to_tip, 1e-12)
        new = np.minimum(new, np.where(base > tip, tip + (base - tip) * share, old))
    if cap:
        new = np.minimum(new, np.where(kind == 2, SECOND_ORDER[2], SECOND_ORDER[1]) * capillary)
    radius = out.segments["radius"].to_numpy().copy()
    radius[idx] = new / 2000.0
    out.segments["radius"] = radius
    return out


def wave(seed: int, kind: np.ndarray, name: np.ndarray, s_mm: np.ndarray, wavelengths_um: tuple[float, float], waves: int = 3) -> np.ndarray:
    """A tissue-fixed wave along a twig, of root mean square 1: the sum of `waves` sines of the length
    s along the tree from the base of the twig. Wavelength and phase of wave k are hashes of (eye,
    vessel type, the tissue site that names the twig, k); the wavelengths are spread evenly in the
    logarithm between the two given ones."""
    total = np.zeros(len(s_mm))
    lo, hi = np.log(wavelengths_um[0]), np.log(wavelengths_um[1])
    for k in range(waves):
        u = unit_interval(hash_of(seed, 7101, kind, name, k))
        phase = 2.0 * np.pi * unit_interval(hash_of(seed, 7102, kind, name, k))
        wavelength_mm = np.exp(lo + (hi - lo) * (k + u) / waves) / 1000.0
        total += np.sin(2.0 * np.pi * s_mm / wavelength_mm + phase)
    return total * np.sqrt(2.0 / waves)


def t2_course(net: Network, drawn: Drawn, amplitude_um: float = 12.0, wavelengths_um: tuple[float, float] = (90.0, 300.0), ease_um: float = 40.0) -> Network:
    """The course of a twig: every node of a pathway piece moves across its row of the node table by

        amplitude x ease x wave(s),    ease = min(1, s / ease_um) x min(1, to_tip / ease_um)

    (root mean square `amplitude_um` away from the ends; nothing at the base and at a tip, so the twig
    still leaves its kept vessel and still ends where it ended: ends fixed). "Across" is the direction
    of the row turned by a quarter turn. A node has one row (the one it ends, or lies on), so what
    hangs on a node moves with it and stays joined. Lumen, depth and labels do not change."""
    out = _with_role(net, drawn)
    tree = drawn.tree
    seed = int(net.meta["seed"])
    pick = drawn.pathway
    # the child node of every pathway piece (its parent node is the child node of the piece before, or the base)
    node = drawn.child[pick]
    row = drawn.row[pick]
    t = drawn.t_child[pick]
    s = tree.s_end[row] - (1.0 - t) * tree.length[row]
    to_tip = tree.to_tip[row] + (1.0 - t) * tree.length[row]
    ease = np.minimum(1.0, 1000.0 * s / ease_um) * np.minimum(1.0, 1000.0 * to_tip / ease_um)
    shift = amplitude_um / 1000.0 * ease * wave(seed, tree.vtype[row], tree.name[row], s, wavelengths_um)
    ux, uy = tree.x[row] - tree.x[tree.parent[row]], tree.y[row] - tree.y[tree.parent[row]]
    norm = np.maximum(np.hypot(ux, uy), 1e-12)
    x, y = out.nodes["x"].to_numpy().copy(), out.nodes["y"].to_numpy().copy()
    place = out.nodes.index.get_indexer(node) if not _plain_index(out.nodes) else node
    dx, dy = shift * (-uy / norm), shift * (ux / norm)
    x[place] += dx
    y[place] += dy
    out.nodes["x"], out.nodes["y"] = x, y
    # what was moved, so that a later reader can put the pieces back on their rows (drawn_of_any)
    before = out.meta.get("twig_rule_moved", {"node": [], "dx": [], "dy": []})
    out.meta["twig_rule_moved"] = {"node": before["node"] + [int(v) for v in place], "dx": before["dx"] + [float(v) for v in dx], "dy": before["dy"] + [float(v) for v in dy]}
    return out


def _plain_index(nodes: pd.DataFrame) -> bool:
    return bool(len(nodes) == 0 or (nodes.index[0] == 0 and nodes.index[-1] == len(nodes) - 1))


def units_of_twigs(net: Network, tree: Tree) -> dict[int, str]:
    """The pattern of the unit of every twig (which beds it feeds or drains: letters S, I, D), from the
    list of units of the description: a unit stands at the tip of its twig. Keyed by the base row."""
    lookup = cKDTree(np.c_[tree.x, tree.y])
    out: dict[int, str] = {}
    for unit in net.meta.get("units", []):
        d, row = lookup.query([unit["x"], unit["y"]])
        if d < 1e-7 and tree.base[row] >= 0 and tree.vtype[row] == unit["vessel"]:
            out.setdefault(int(tree.base[row]), "")
            out[int(tree.base[row])] += unit["pattern"]
    return out


def twigs_that_serve_the_surface(net: Network, drawn: Drawn) -> set[int]:
    """Base rows of the twigs on which a vessel of the superficial bed or of the bed of the nerve fibre
    layer hangs in this network (a piece that is not drawn, with bed label 0 or 1, at one of its nodes)."""
    seg = net.segments
    is_drawn = np.zeros(len(seg), dtype=bool)
    is_drawn[drawn.index] = True
    surface = ~is_drawn & np.isin(seg["bed"].to_numpy(), (0, 1))
    touched = np.zeros(int(max(seg["a"].max(), seg["b"].max())) + 1, dtype=bool)
    touched[seg["a"].to_numpy()[surface]] = True
    touched[seg["b"].to_numpy()[surface]] = True
    pick = drawn.pathway & touched[drawn.child]
    return set(int(b) for b in np.unique(drawn.tree.base[drawn.row[pick]]))


def t3_depth(net: Network, drawn: Drawn, dive_um: float = 60.0, only_free: bool = True) -> Network:
    """The depth of a twig whose unit feeds or drains no superficial bed (pattern without "S": a
    feeding unit "I", a draining unit "ID", "I" or "D"; a twig with several tips dives only if none of
    its units has an "S"). With `only_free` a twig also stays where it is if, in this network, a vessel
    of the superficial bed or of the bed of the nerve fibre layer hangs on it all the same (the design
    "fitted" ties its superficial bed to every twig whatever the unit says).

    Its nodes go down from the depth they have to the plane of the bed that the unit serves first: the
    intermediate bed (1.5 um below the border of inner plexiform and inner nuclear layer in the layer
    file) for a pattern with "I", otherwise the deep bed (1 um above the border of inner nuclear and
    outer plexiform layer). The descent is a smoothstep over the first `dive_um` of the twig (60 um
    along for about 60 um down: as steep as a vessel between two beds of the designs), beginning at
    the base; from there to the tip the twig lies in the plane of that bed. Its pieces get the bed
    label 4 (a vessel between beds) while they descend and the label of the bed afterwards; what hangs
    on its tip (the vessel between beds of the design) is put on the level of the tip where it lay
    above it. Course and lumen do not change. A twig keeps its depth where the layer file has no room
    for the bed (the target would lie above the twig)."""
    out = _with_role(net, drawn)
    tree = drawn.tree
    if not net.layers:
        raise ValueError("T3 needs the layer file of the network")
    patterns = units_of_twigs(net, tree)
    dives = {b: p for b, p in patterns.items() if "S" not in p}
    if only_free:
        busy = twigs_that_serve_the_surface(net, drawn)
        dives = {b: p for b, p in dives.items() if b not in busy}
    pick = drawn.pathway & np.isin(tree.base[drawn.row], list(dives))
    if not pick.any():
        out.meta["t3"] = {"twigs_that_dive": 0}
        return out
    place = (lambda n: out.nodes.index.get_indexer(n)) if not _plain_index(out.nodes) else (lambda n: n)
    node = drawn.child[pick]
    row = drawn.row[pick]
    t = drawn.t_child[pick]
    s = tree.s_end[row] - (1.0 - t) * tree.length[row]
    x, y = out.nodes["x"].to_numpy(float), out.nodes["y"].to_numpy(float)
    depth = out.nodes["depth"].to_numpy(float).copy()
    p = place(node)
    to_deep = np.array(["I" not in dives[int(b)] for b in tree.base[row]])
    target = np.where(to_deep, layer_depth(net, "z_inl_opl", x[p], y[p]) - 0.001, layer_depth(net, "z_ipl_inl", x[p], y[p]) + 0.0015)
    u = np.clip(1000.0 * s / dive_um, 0.0, 1.0)
    step = u * u * (3.0 - 2.0 * u)
    new = np.where(target > depth[p], depth[p] + (target - depth[p]) * step, depth[p])
    moved = new - depth[p]
    depth[p] = new
    # labels: descending pieces 4, then the bed
    bed = out.segments["bed"].to_numpy().copy()
    idx = drawn.index[pick]
    bed[idx] = np.where(u < 1.0, 4, np.where(to_deep, 3, 2))
    out.segments["bed"] = bed.astype(out.segments["bed"].dtype)
    # what hangs on a node that went down and lay above it comes down to its level (never below its own end)
    seg = out.segments
    a, b = place(seg["a"].to_numpy()), place(seg["b"].to_numpy())
    went = np.zeros(len(depth), dtype=bool)
    went[p[moved > 1e-9]] = True
    is_drawn = np.zeros(len(seg), dtype=bool)
    is_drawn[drawn.index] = True
    frontier = np.nonzero(went)[0]
    level = np.full(len(depth), -np.inf)
    level[frontier] = depth[frontier]
    touched = went.copy()
    between = seg["bed"].to_numpy() == 4
    for _ in range(64):  # walk along the vessels between beds that leave such nodes
        grow = between & ~is_drawn & (touched[a] ^ touched[b])
        if not grow.any():
            break
        src = np.where(touched[a[grow]], a[grow], b[grow])
        dst = np.where(touched[a[grow]], b[grow], a[grow])
        ok = depth[dst] < level[src]
        if not ok.any():
            break
        depth[dst[ok]] = level[src[ok]]
        level[dst[ok]] = level[src[ok]]
        touched[dst[ok]] = True
    out.nodes["depth"] = depth
    out.meta["t3"] = {"twigs_that_dive": int(len(dives)), "pieces": int(pick.sum()), "to_the_deep_bed": int(sum("I" not in v for v in dives.values()))}
    return out


RULES = ("T0", "T1", "T1cap", "T1both", "T2", "T3", "T6")
T2_DEFAULTS = {"amplitude_um": 6.0, "wavelengths_um": (70.0, 170.0)}  # measured on the superficial capillaries of the three designs, eye 6001 (bedwave.py; log.md 11:21)
T6_DEFAULTS = {"amplitude_um": 8.0, "wavelengths_um": (150.0, 400.0)}  # a meander fitted to the straightness of real vessels that stand out (log.md)


def apply(net: Network, rule: str, eye: pd.DataFrame | None = None, label_cut_um: float | None = CUT_UM, **options) -> Network:
    """Apply a rule, or several joined by "+", with the cut after "@": "T0", "T1", "T1+T6", "T1+T6+T3@20".

    T0      as specified                              T1      taper to the first order at the tip
    T1cap   cap at the second order                   T1both  taper and cap
    T2      the fine waviness of the bed's capillaries (T2_DEFAULTS)
    T3      dive of the twigs that serve no superficial bed
    T6      a meander fitted to real vessels (T6_DEFAULTS)
    Options (amplitude_um, wavelengths_um, ease_um, dive_um, only_free) go to the rules that take them;
    amplitude and wavelengths given as options replace the defaults of T2 and of T6 alike.

    Two cuts. The cut after "@" says which drawn pieces the rule treats (those below it). `label_cut_um`
    says which drawn pieces get the role "pathway vessel", that is, which are no drawn arterioles and
    venules in the labels of large vessels, crossings and bifurcations: 15 um, the cut of the
    specification, whatever the rule treats, so that the numbers of the table of section 4 stay where they
    are. `label_cut_um=None` moves the labels with the rule (the cut of the specification itself moved)."""
    if eye is None:
        import eyes

        eye = eyes.node_table(int(net.meta["seed"]))
    names, _, cut = rule.partition("@")
    cut_um = float(cut) if cut else CUT_UM
    drawn = drawn_of(net, eye, cut_um)
    labels_at = cut_um if label_cut_um is None else float(label_cut_um)
    out = t0(net, drawn)
    for name in [n for n in names.split("+") if n and n != "T0"]:
        if name in ("T1", "T1cap", "T1both"):
            out = t1_lumen(out, drawn, taper=name != "T1cap", cap=name != "T1")
        elif name in ("T2", "T6"):
            settings = dict(T2_DEFAULTS if name == "T2" else T6_DEFAULTS)
            settings.update({k: v for k, v in options.items() if k in ("amplitude_um", "wavelengths_um", "ease_um")})
            out = t2_course(out, drawn, **settings)
        elif name == "T3":
            out = t3_depth(out, drawn, **{k: v for k, v in options.items() if k in ("dive_um", "only_free")})
        else:
            raise ValueError(f"unknown rule {name!r}; rules are {RULES}")
    if labels_at != cut_um:
        # every rule marks what it treats; the role that stays is the one of the label cut (the rows of the
        # segment table and their order are those of `net`, so the pieces found there are the pieces of `out`)
        out = _with_role(out, drawn_of(net, eye, labels_at))
    out.meta["twig_rule"] = {"rule": rule, "cut_um": cut_um, "label_cut_um": labels_at, "options": {k: (list(v) if isinstance(v, tuple) else v) for k, v in options.items()}}
    return out
