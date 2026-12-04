## 1. What is built

### 1.1 Modules and public functions

All under `src/vivarium_eye_vessels/retina/`. Type hints on everything, black at 94.

| Module | Holds | Imports from this list |
|---|---|---|
| `tissue.py` | randomness fixed in the tissue (6.1) | - |
| `layers.py` | the layer model (section 2) | `tissue` |
| `hemo.py` | blood (5.4) | - |
| `beds.py` | the two generators, which know nothing of the retina (3.1, 3.6) | `tissue` |
| `fields.py` | the parameter dictionary of this work, and what a generator and the plan both read of one eye: the cut, the outline of the ring, where each bed is, its density, direction and kinds of places, the sleeves of kept arteries, the depth of a drawn vessel before crossings (section 4; 2.4, item 3; 3.2, steps 1 to 3; 3.4, rules 1 and 2) | `tissue`, `layers` |
| `wiring.py` | what is decided once per eye (5.1, 5.2, 5.4 "per eye") | `tissue`, `layers`, `fields`, `hemo` |
| `capillaries.py` | one field: beds, ties, depth, lumens, flow, tables | all of the above, `interchange` |
| `interchange.py` | files of format version 1 (1.3) | - |

No module imports from one below it in this table (version 1 had the plan read kinds and
depths that only `capillaries` built: attack, fault 4).

Public names; everything else is private to its module:

```
# tissue.py
Box = tuple[float, float, float, float]      # x0, x1, y0, y1
STREAMS: dict[str, int]                      # the names of 6.1, numbered in the order given there
def seed_key(seed: int) -> np.uint64
def hash_u64(key: np.uint64, stream: int, *keys: np.ndarray) -> np.ndarray
def hash01(key: np.uint64, stream: int, *keys: np.ndarray) -> np.ndarray
def hash_normal(key: np.uint64, stream: int, *keys: np.ndarray) -> np.ndarray
def trait(key: np.uint64, index: int) -> float
def lattice(key: np.uint64, stream: int, spacing: float, box: Box, jitter: float
            ) -> tuple[np.ndarray, np.ndarray, np.ndarray]          # points, cell index i, j
def square_lattice(key: np.uint64, stream: int, pitch: float, angle: float, box: Box, jitter: float
                   ) -> tuple[np.ndarray, np.ndarray, np.ndarray]   # points, cell index i, j
def waves(key: np.uint64, stream: int, lengths: tuple[float, float], count: int = 24
          ) -> tuple[np.ndarray, np.ndarray]                        # wave vectors, phases
def noise(xy: np.ndarray, field: tuple[np.ndarray, np.ndarray]) -> np.ndarray

# hemo.py
def relative_viscosity(diameter_um: np.ndarray, haematocrit: float) -> np.ndarray
def conductance(radius: np.ndarray, length: np.ndarray, haematocrit: float) -> np.ndarray
def path_sum(parent: np.ndarray, cost: np.ndarray) -> np.ndarray
def solve(n_nodes: int, a: np.ndarray, b: np.ndarray, g: np.ndarray, source: np.ndarray,
          fixed: np.ndarray, fixed_value: np.ndarray) -> tuple[np.ndarray, np.ndarray]  # pressure, solved

# beds.py
Field = Callable[[np.ndarray], np.ndarray]   # points (n, 2) in, one value each out
def plexus_mesh(key: np.uint64, stream: int, box: Box, cells_per_area: Field, axis: Field,
                stretch: Field, kind_of_place: Field, always: PointSet | None = None,
                params: dict[str, Any] | None = None) -> BedMesh
def radial_bed(key: np.uint64, stream: int, box: Box, length_per_area: Field, axis: Field,
               present: Field, params: dict[str, Any] | None = None) -> Polylines

# layers.py
LAYER_PARAMS: dict[str, Any]
def parameters(params: dict[str, Any] | None) -> dict[str, Any]
class Layers:
    def __init__(self, seed: int, anat: dict[str, Any], engine_params: dict[str, Any],
                 params: dict[str, Any] | None = None) -> None
    seed: int
    anat: dict[str, Any]
    traits: dict[str, float]
    def thickness(self, x, y) -> dict[str, np.ndarray]   # mm: nfl, gcl, ipl, inl, opl, outer
    def boundaries(self, x, y) -> dict[str, np.ndarray]  # mm below the ILM: the arrays of 1.3 without z_ilm (ten)
    def inner(self, x, y) -> np.ndarray                  # mm, ILM to the OPL/ONL border
    def fibre_axis(self, x, y) -> np.ndarray             # radians, modulo pi
    def zone_radius(self, theta: np.ndarray, extra_um: float = 0.0) -> np.ndarray   # the smooth contour
    def zone_outline(self, count: int = 2880) -> np.ndarray     # (count, 2): R_w of 2.4, item 2
    def bed_present(self, bed: int, x, y) -> np.ndarray  # bool: the bed is at this place (2.2)
    def bed_length(self, bed: int, x, y) -> np.ndarray   # target mm of vessel per mm2 by the formula of 2.2,
                                                         # given at every place, present or not
    def bed_depth(self, bed: int, x, y, sheet: int = 0) -> np.ndarray               # mm
    def vessel_depth(self, x, y, radius: np.ndarray, vtype: np.ndarray) -> np.ndarray  # 3.4, rule 2
    def describe(self) -> dict[str, Any]                 # class name, traits and parameters; equal for equal models

# fields.py
PARAMS: dict[str, Any]                                   # the second table of the appendix
def parameters(params: dict[str, Any] | None) -> dict[str, Any]
class BedFields:
    def __init__(self, layers: Layers, nodes: pd.DataFrame, params: dict[str, Any]) -> None
    layers: Layers
    kept: np.ndarray            # (rows of the node table,) bool: at or above the cut of section 4
    pieces: pd.DataFrame        # every segment of the node table in pieces of at most 12 um (about 320,000
                                # in an eye): row, t0, t1 (0 at the parent, 1 at the node), x, y of the
                                # middle, radius, vtype, kept, depth by rule 2 of 3.4
    ring_outline: np.ndarray    # (2880, 2) closed polygon: the outline of the ring (2.4, item 3)
    def outside_ring(self, xy: np.ndarray) -> np.ndarray          # mm, signed: negative inside the outline
    def target_length(self, bed: int, xy: np.ndarray) -> np.ndarray   # bed_length where the bed is built:
                                # present by the layer model, outside `ring_outline`, and (beds 1 to 3)
                                # at least `least_length`; else 0
    def kind(self, bed: int, xy: np.ndarray) -> np.ndarray        # 0, 1, 2, 3 (3.1; 3.2, step 3)
    def cells_per_area(self, bed: int, xy: np.ndarray) -> np.ndarray              # 3.2, step 1
    def axis_stretch(self, bed: int, xy: np.ndarray, feet: np.ndarray | None = None
                     ) -> tuple[np.ndarray, np.ndarray]           # 3.2, step 2
    def enters_zone(self, a: np.ndarray, b: np.ndarray) -> np.ndarray   # the straight line a-b passes inside the outline

# wiring.py
def eye_plan(state: dict[str, Any], nodes: pd.DataFrame, params: dict[str, Any] | None = None,
             layers: Layers | None = None) -> EyePlan

# capillaries.py
PARAMS, parameters                                       # those of fields.py, given again here
def eye_layers(state: dict[str, Any], layer_params: dict[str, Any] | None = None) -> Layers
def check_field(state: dict[str, Any], centre: tuple[float, float], side: float,
                params: dict[str, Any]) -> float                  # mm from the saved region to the edge of the fine part
def network(state: dict[str, Any], nodes: pd.DataFrame, centre: tuple[float, float], side: float,
            params: dict[str, Any] | None = None, layers: Layers | None = None,
            plan: EyePlan | None = None, flow: bool = True
            ) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any], dict[str, np.ndarray]]
            # nodes, segments, meta, layer grid: the four files of 1.3

# interchange.py
def save(prefix: str | Path, nodes: pd.DataFrame, segments: pd.DataFrame, meta: dict[str, Any],
         layer_grid: dict[str, np.ndarray]) -> None
def load(prefix: str | Path
         ) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any], dict[str, np.ndarray]]
def validate(nodes: pd.DataFrame, segments: pd.DataFrame, meta: dict[str, Any]) -> None

@dataclass(frozen=True)
class PointSet:                 # centres that a generator has to keep (the two rows of a ring)
    xy: np.ndarray              # (n, 2) mm
    cell: np.ndarray            # (n, 2) int64: name in the tissue, as a lattice cell has one
    empty: np.ndarray           # (n,) bool: the cell is empty (no bed)
    cells_per_area: np.ndarray  # (n,) the density that the hard core takes for them

@dataclass(frozen=True)
class BedMesh:
    xy: np.ndarray              # (m, 2) junctions, mm
    junction: np.ndarray        # (m,) uint64: name of a junction in the tissue
    a: np.ndarray               # (e,) int64: junction index
    b: np.ndarray               # (e,) int64
    edge: np.ndarray            # (e,) uint64: name of an edge in the tissue
    border: np.ndarray          # (e,) bool: one of its two cells is empty
    empty_xy: np.ndarray        # (e, 2) the centre of that empty cell; NaN where `border` is false

@dataclass(frozen=True)
class Polylines:
    xy: np.ndarray              # (k, 2) points of the capillaries, 20 um apart along each
    line: np.ndarray            # (k,) int64: the capillary a point belongs to
    step: np.ndarray            # (k,) int64: its number along the capillary, 0 at the starting place
    name: np.ndarray            # (lines,) uint64: name of a capillary in the tissue
    joins: np.ndarray           # (j, 2) int64: pairs of points that a join connects

@dataclass(frozen=True)
class EyePlan:                  # what is decided once for an eye; no field enters it
    seed: int
    fields: BedFields           # with the layer model, the cut and the outline of the ring
    pathway: np.ndarray         # (rows,) int64: name of the pathway of a pathway vessel, else -1
    pathways: pd.DataFrame      # name, vessel (1, 2), kind ("SI", "I", "S", "SID", ...), x, y of its tip,
                                # widened (bool), flow (mm3/s)
    places: pd.DataFrame        # index place; cell_i, cell_j, bed, feeding, x, y, flow (mm3/s:
                                # the share of the demand of the cell; nominal on the venous side)
    ties: pd.DataFrame          # index tie; role, place it ends in, where it starts: root (index
                                # into `roots`) or tie (the tie it leaves) with the distance before
                                # that tie's end; pathway
    roots: pd.DataFrame         # index root; row of the node table, t (0 at the parent, 1 at the
                                # node), vessel (1, 2), flow (mm3/s: given on arteries, nominal on
                                # veins), pressure of the tree there (mmHg), on_tip (bool)
    collecting: pd.DataFrame    # x, y of the foot, pathway, root where the trunk enters
    dropped: pd.DataFrame       # cells and places without a tie, tips left bare, each with the reason
    tree_flow: np.ndarray       # (rows,) mm3/s where the segment of the row leaves its parent node
    tree_pressure: np.ndarray   # (rows,) mmHg at the node
```

`parameters()` of `layers` and of `fields` merge overrides into the defaults and raise
`ValueError` for a name that the defaults do not have, for a value of another kind than its
default and for a list of another length, as `plexus.parameters` does (no prototype does:
engineering judge, section 7). Every parameter is a number or a flat tuple of numbers, so that
`CONFIGURATION_DEFAULTS` and the checks of the components can be generated from the two
dictionaries. The second dictionary is defined in `fields.py`, the lowest module that reads
it, and given again by `capillaries`, where a user looks for it.

**The layer model of an eye, and how a local change gets in.** `eye_layers(state,
layer_params)` is `Layers(state["seed"], state["anat"], state["params"], layer_params)`; for
an eye that is not grown, `Layers(seed, plexus.eye_anatomy(seed, engine_overrides),
plexus.parameters(engine_overrides))`. The constructor reads two engine parameters,
`faz_radius` and `faz_radius_sd` (version 1 gave it neither: attack, fault 5; units copies
them as constants, which the engineering judge named as a fault). `eye_plan` and `network`
take a `Layers` object; with `None` they make the default one. A region without capillaries of
one bed, or any other change that a number cannot express, is asked for with a subclass of
`Layers` that overrides `bed_present` (or `bed_length`); the plan and the field are then both
made from that object (attack, fault 8). When `network` is given a plan, it uses
`plan.fields.layers`; a `layers` argument whose `describe()` differs from the plan's raises
`ValueError`.

**Which fields can be built.** `check_field` raises `ValueError` when a corner of the field
with its margin lies outside the finely meshed part of the retina less `fine_inset`: with (a,
b) = `fine_axes` of the engine, the four corners (x, y) of field + margin must have hypot(x /
(a - 0.2), y / (b - 0.2)) <= 1. It returns the least distance from the saved region to the
edge of the fine part, which `network` writes to `meta["field"]["to_fine_edge"]`. The halo is
not tested (version 1 tested it and refused the standard temporal field, every 12 mm field and
a 6 mm field on the disc: attack, fault 1). In the part of the built region that lies outside
the fine part, the beds are built by the same rules (the layer model and the formulas of 2.2
hold at every place of the retina), the drawn vessels are those the node table has there (few:
the engine's mesh is coarse), and there is no place and no tie, because the plan ends at the
ellipse (5.1). Accepted with the default engine: the four standard fields (3 and 6 mm at the
fovea; 4.5 mm on the disc; "the temporal field", 3 mm at (-4.24, 4.24), which is 6 mm from the
fovea toward the temple and upward), a 6 mm field on the disc and a 12 mm field at the fovea
(the largest centred field is 12.75 mm). Refused: a 12 mm field centred between fovea and disc
(its own corner lies at 1.05 of the ellipse); that is a limit of the engine's `fine_axes`, not
of this module. Growth writes a network in pieces
outside the fine part without a word (field at (13, 3)).

Engine entries used, and only these: `state["seed"]` (in the state today; to be named in the
documented interface in work package 0), `state["pts"]`, `state["anat"]`, `state["params"]`,
`plexus.parameters`, `plexus.avascular_zone_radius(anat, theta)` (public since commit
5658f0d), the node table, `geometry.diameter_um` and `geometry.parameters` (only to say the
cut of section 4 in um in reports), and two functions that are to be added to `plexus` and to
the documented interface (work package 0): `site_demand(state) -> np.ndarray` (today
`state["mesh"]["weight"]`; the nerve head's higher demand is in it) and `eye_anatomy(seed:
int, params: dict | None = None) -> dict` (the anatomy of a seed without growing it:
`anatomy(np.random.default_rng(seed), parameters(params))`, which is what `init_state` draws
first; today each design makes that call with a generator of its own). Version 1 also asked
for `on_nerve_head(state)`; nothing in this specification reads it (the nerve head is the disc
of 2.2, by the landmarks), so it is not added. No private function of the engine and no copied
constant of it: on 3 December the private `_faz_outline` changed its argument and the growth
prototype stopped running (spec_log.md).

### 1.2 What is deterministic

1. The same seed, engine parameters, geometry parameters, parameters of this module and field
   give the same four files, byte for byte, in the same numerical environment.
2. In another numerical environment (another code path of numpy or BLAS): the same rows with
   the same `kind`, `bed`, `role`, `strand`; places within 1e-9 mm, lumens within 1e-12 mm,
   flows within 1e-6 of their value or 1e-12 mm3/s. To hold this, a number that decides
   something (which cell stays, which vessel goes, which vessel is on top, which of two
   junctions is nearer) is a hash of whole numbers or a comparison of places and lengths
   rounded to 1 nm, with the lower name winning between equals; no hash is ever taken of a
   floating-point number (the fault of units, traced by the engineering judge to `arctan2`).
3. Two fields of one eye agree where they overlap, margins included, in geometry and lumen to
   the tolerances of 2, and in flow within 2 % for 99.9 % of the pieces of the smaller field
   proper, with a median difference below 1e-4 (what growth reaches: 99.92 % and 3e-6).
4. Nothing reads or advances the generator of the engine; the growth state, the node table and
   numpy's global generator are the same before and after a call. No existing eye changes.

### 1.3 The network: exchange format, version 1

A network is four files. `meta["format_version"]` is 1.

**`PREFIX_nodes.parquet`**, index `node` (int64, 0 to n - 1).

| Column | Type | Meaning |
|---|---|---|
| `x`, `y` | float64 | mm, engine frame |
| `depth` | float64 | mm below the ILM of the layer model at (x, y), of the centre of the lumen. It can be negative: a wide vessel in a thin retina rises above that surface (3.4, rule 5), and `z_ilm` of the layer file is then negative there too |
| `pressure` | float64 | mmHg; NaN where it is not solved (`flow=False`, or a part that 5.4 lists as not solved) |
| `tree_node` | int64 | the row of the node table that this node is; -1 otherwise |

**`PREFIX_segments.parquet`**, one row per straight piece. A piece is saved when its middle,
rounded to 1 nm, lies in the closed box of field + margin, and a node when a saved piece uses
it; so a small field holds exactly the pieces of a larger field whose middles lie in it. The
order of rows and the direction of a piece depend on places and names only: nodes are written
in the order of (x, y, depth) rounded to 1 nm; a piece of the node table has `a` on the side
of the parent, any other piece has `a` < `b`; segments are written in the order of (a, b).

| Column | Type | Meaning |
|---|---|---|
| `a`, `b` | int64 | node ids |
| `radius` | float64 | mm, of the lumen |
| `kind` | int8 | 1 artery, 2 vein, 3 capillary. It follows `role`, never the lumen: 1 for roles 0 and 1 with `vtype` 1 and for roles 2, 4, 5; 2 for roles 0 and 1 with `vtype` 2 and for roles 3, 6, 7, 8; 3 for roles 9 to 12 |
| `bed` | int8 | 0 to 3 for a vessel that lies in the plane of that bed (roles 5 and 8 to 11); 4 for a vessel that runs between beds or between a bed and the trees (roles 2, 3, 4, 6, 7, 12); 1 for roles 0 and 1 |
| `role` | int8 | index into `meta["roles"]` (below) |
| `flow` | float64 | mm3/s, positive from `a` to `b`; NaN if not solved |
| `speed` | float64 | mm/s, mean over the lumen: abs(flow) / (pi radius^2); NaN if not solved |
| `strand` | int64 | the vessel between two junctions that the piece belongs to: a number that is the same in every field of the eye; -1 for roles 0 and 1 |
| `pathway` | int64 | for roles 1 to 8 the name of the pathway the vessel belongs to (below): of a tie that of its root, of a tie that leaves another tie that of the first, of a venule that enters a trunk that of the trunk, of a terminal arteriole or converging venule that of the feeding place or foot it belongs to; -1 otherwise |
| `tree_segment` | int64 | for roles 0 and 1 the node-table row whose segment the piece lies on; -1 otherwise |

"Capillary", wherever this document or a target says it, is a piece of roles 9 to 12; "vessel of
bed b" is a piece with that `bed` (so the arterioles and venules that run inside the deep bed
count with it). Version 1 defined a capillary by a lumen under 10 um, which half of the
postcapillary venules (9.8 um with a spread) crossed by a hashed number (attack, fault 27).

**Names in the tissue**, from which `strand`, `pathway` and every hashed choice follow (6.1).
- A cell of a lattice is named by its two indices; a centre of the terminal ring by (-10^6 -
  k, 1) (outer row) or (-10^6 - k, -1) (inner row).
- An edge of a planar mesh is named by the hash of (bed, one of its two cells) combined by
  exclusive or with that of the other cell (two cells share one edge); a junction by the
  wrapped sum of the names of the edges that meet in it before any is removed.
- A radial capillary is named by its sheet and the lattice cell of its starting place, a point
  on it by its step number from there (negative backward), a join or a link by the point it
  leaves.
- A place is named by its cell of the lattice of 5.1 and its bed.
- A tie or a vessel between beds is named by its role and the name of the place it ends in; a
  second tie into one place (5.2, item 6) by role, place and 1. A collecting venule is named
  by the name of its pathway.
- A pathway of the node table is named by (vessel type, tissue site): the site of the first
  node with a site on its main course, the main course being, at every fork, the child of the
  larger flow, then of the lower site. (A site alone names an arterial and a venous pathway at
  once 22 to 36 times per eye: attack, fault 27.) A tie that hangs on a kept vessel is a pathway
  of its own, named by (vessel type, the name of the place of its tie). `pathway` is the hash
  of that name shifted right by one bit.
- `strand` is the name of the vessel between two junctions as a non-negative int64 (a hash
  shifted right by one bit). A junction here is a node where three or more vessels meet once
  the network is complete, a place, or the point where a link or a tie hangs. In a planar bed
  a strand is made of edges or of parts of edges: an edge that a link of the nerve fibre layer
  bed splits (3.6, item 7) has its parts numbered 0, 1, 2 ... from its end at the junction of
  the lower name, a whole edge is its part 0, and the name of a part is the hash of the edge
  name and that number. The strand is the smallest of the names of its parts (a part belongs
  to one strand, so no two strands share a name). Of a part of a radial capillary between two
  joins, links or places: the hash of the capillary and of the step number of its first
  point. Of a tie: the hash of its name and of 0; where other ties leave it (a diving
  arteriole from a feeding arteriole, a venule into a trunk), its parts are numbered from its
  start and the number takes the place of the 0.

`meta["roles"]`, in this order: 0 "kept vessel of the node table", 1 "pathway vessel of the node
table", 2 "feeding arteriole", 3 "postcapillary venule", 4 "diving arteriole", 5 "terminal
arteriole of the deep bed", 6 "venule of the intermediate bed", 7 "collecting venule of the deep
bed", 8 "converging venule of the deep bed", 9 "capillary of a bed", 10 "terminal ring", 11
"radial capillary of the nerve fibre layer", 12 "capillary between beds".

**`PREFIX_layers.npz`**: `x`, `y` (grid of 20 um over field and margin) and float32 arrays, mm
below the ILM of the layer model, in this order from the inside:

| Array | Surface | Where it comes from |
|---|---|---|
| `z_ilm` | the inner surface with the bulge over wide vessels: 0 nearly everywhere, negative where a drawn vessel rises above the layer model (3.4, rule 6) | new; a minimal shape, assumed |
| `z_nfl_gcl`, `z_gcl_ipl`, `z_ipl_inl`, `z_inl_opl`, `z_opl_onl` | the borders of the inner layers | 2.1 (units; Najeeb 2022) |
| `z_hfl_onl` | Henle's fibres / outer nuclear layer | 2.1; share assumed |
| `z_elm` | external limiting membrane | 2.1; Najeeb 2022 (derived) |
| `z_ez` | ellipsoid zone | 2.1; share assumed |
| `z_rpe` | the surface that a device fits to the pigment epithelium, from which the Zeiss rule counts | 2.1; share assumed (question 4) |
| `z_bm` | Bruch's membrane (version 1 wrote this surface as `z_rpe`) | 2.1 (units; Najeeb 2022) |

An instrument cuts its slabs between these boundaries, as a device does; `bed` is a label, not
a slab. What the instrument has to do with the file, as requirements on its design (its
prototype does none of the three today: it has flat layers of its own, a volume from 45 um
above the ILM to 205 um below it, and slabs that start at depth 0; attack, faults 13 and 23):
(1) read its eleven boundaries from this file; (2) take the top and the bottom of its volume
from the file (least `z_ilm` less 10 um; greatest `z_opl_onl` plus 20 um: on a disc field the
nerve fibre layer is up to 440 um thick and the deep bed lies below 205 um on 15 to 21 % of
the field); (3) start a slab that begins at the ILM at `z_ilm`.

**`PREFIX.json`**, with these keys fixed: `format_version`; `seed`; `field` (`centre`, `side`,
`margin`, `built_beyond`, `to_fine_edge`: all mm; the files hold field and margin, complete and
the same in every field); `anat` (the landmarks, as the node table carries them); `traits`
(section 2.3); `roles`; `avascular_zone` (`outline_mm`: the closed polygon through the nodes
of the terminal ring as written, which is the label of the zone, or null when the built region
does not touch the ring; `ring_outline_deg_mm` and `smooth_outline_deg_mm`: the outline of the
ring and the smooth contour of 2.4 in steps of 2 degrees; `moved_by_vessels`: the share of the
outline that the drawn vessels moved and the largest move); `pathways` (list: `key`, `vessel`,
`kind`, `widened`, `x`, `y`, `flow_mm3_s`); `collecting_venules` (list: `x`, `y`, `pathway`);
`crossings` (list: `x`, `y`, `artery_on_top`); `removed` (length of small parts and of parts
without a way that 3.2, step 8, took out, per bed); `flow` (total, haematocrits, the rule for
red cells, and the items that 5.4 lists); `parameters`; `provenance`.

`speed` is the mean over the lumen. Red cells run in a column inside a cell-free layer:
`speed_of_red_cells = abs(flow) / (pi (radius - 0.0009)^2)`; adaptive optics and the reference
speed of the instrument model are of red cells, so the instrument has to convert (the tile maker
found that the unit alone took two fifths of the signal that the flow response took away).

What became of each proposal of the designers:

| Proposal | From | Verdict |
|---|---|---|
| Layer boundaries on a grid beside the network; slabs by depth | all three | accepted, in the form of units (names, 20 um), with the outer boundaries and the inner surface added |
| Segment `role` with names in the JSON | all three | accepted; one list of 13 |
| The vessel between two junctions as a column (`strand` / `link` / `edge`) | all three | accepted as `strand` |
| The pathway of a vessel (`path` / `unit`) | mesh, units | accepted as `pathway` |
| Node `pressure` | all three | accepted |
| Node `tree_node` | growth | accepted, and `tree_segment` added because kept vessels are cut into pieces |
| Say that `speed` is the mean over the lumen and name the rule for red cells | all three | accepted |
| Fixed JSON keys for the outline, traits, pathways, crossings, margin | all three | accepted (names above) |
| Define `kind` | mesh (by calibre or ancestry), growth (artery or vein from 8 um) | defined, but by role: each design relabelled widened capillaries by its own rule and 6 to 18 % of the vessel length was "artery" or "vein" outside the node table |
| Bed of a drawn vessel is 1 | units | accepted |
| A vessel between two beds cut in its middle, each half with the label of its bed | growth | rejected: label 4, and slabs by depth |
| Node `lowered` (beds lowered under wide vessels) | growth | rejected with the mechanism: it puts 7 % of the capillary length of a disc field into near-vertical pieces |
| Segment `arterial_side`, `exact` | growth | rejected: the first follows from `pressure`, the second is true of every piece by requirement |
| Haematocrit per segment | mesh | rejected: not modelled |
| `deep_complex` beside `deep` in the kit's renderer | mesh | not part of the format; a matter of the instrument |

