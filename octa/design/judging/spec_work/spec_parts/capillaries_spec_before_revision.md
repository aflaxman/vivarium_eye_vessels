# Capillary beds and the depth of every vessel: the specification

Written 3 December 2026 from three designs ("mesh", "units", "growth"), the reports of the
anatomy judge and of the engineering judge, a blind panel, and nine experiments made while
writing. It says what is to be built in `vivarium_eye_vessels`, in a form that can be
implemented without the designs at hand.

Evidence, all under `scratchpad/octa/design/judging/` of this session:
`anatomy.md` (one code on all three designs, 8 eyes), `engineering.md` (the prototypes on unseen
eyes), `panel.md` (the panel, scored), `spec_log.md` (the running log of the experiments E1 to
E10 quoted below, with scripts and numbers in `spec_work/`).

Words used throughout. **Node table**: the table of drawn arterioles and venules that the
package makes today; it is not changed. **Network**: the new three-dimensional structure of one
field of one eye. **Bed**: one of four capillary beds: of the nerve fibre layer (0), superficial
(1), intermediate (2), deep (3). **Kept vessel**: a row of the node table at or above the cut of
section 4. **Pathway vessel**: a row of the node table below it. **Place**: a point of the
tissue where blood enters a bed (feeding) or leaves it (draining). **Tie**: the vessel between a
place and the trees. "Untested" marks whatever no prototype showed; for each such item the text
says what, if anything, an experiment of this session showed instead.

Lengths are mm unless um is written; depths are below the inner limiting membrane (ILM) at the
same (x, y); the frame is the engine's (fovea at the origin, disc at positive x, +y superior).

## 0. The decisions, each with its source and its evidence

| # | Decision | Taken from | Evidence that decided |
|---|---|---|---|
| D1 | Code base, tissue-fixed hashing, flow solver, boundary conditions of the flow | growth | Engineering judge: flow of a place the same in every field for 99.9 % of segments to 2 % (mesh 45 %, units 66 %), balanced at every junction, typed and staged code; units gives another network on another numpy code path |
| D2 | Contract of the bed generator: fields in (density, direction, void), rules of bounded reach, no flow in the geometry | mesh | Engineering judge: the only prototype in which a lesion stays local (every segment in place from 0.3 mm outside a dropout) and one bed can be changed alone |
| D3 | Pattern inside that contract: honeycomb between hard-core cells at absolute lattice places | growth | Anatomy judge: nearest length per area in every bed at 2 mm nasal, loop areas within a fifth, most closed meshes (0.88 to 0.91). E4: under one physics no pattern is more even than another, so flow does not choose |
| D4 | No remodelling by solved flow. Cross vessels go by a rule without flow | idea of mesh; form untested in a prototype | Engineering judge: remodelling is 79 % of growth's time and makes a lesion non-local (31 % of segments in place next to a dropout). E4: growth's remodelled beds are as uneven as the others (1.2). E10c: on a synthetic bed the rule without flow lowers the slow share from 6 to 4 to 5 % |
| D5 | Layer model, traits of the layers | units | E7: nearest to Najeeb 2022 (rms 1.56 um over 40 sector means; mesh 1.89, growth 2.72). Anatomy judge: bed depths by the source's own method 67.6 / 113 / 149 against 67 / 115 / 157 |
| D6 | Avascular zone: the contour on which the inner retina has the critical thickness of the eye, inside the engine's zone; its label is the polygon through the innermost capillaries | units; label rule from the engineering judge | Anatomy judge: zone of the graph over declared outline 0.995, acircularity 1.13, areas of 300 eyes 0.271 ± 0.108 against 0.278 ± 0.101, zones by bed nearest. Engineering judge: the zone can change without the pit; in all three the ring wanders 18 to 43 um inside the smooth outline, so the smooth outline is not the label |
| D7 | Capillary-free zone beside kept arteries | where it is and how wide: units; made with empty cells of the generator: new, untested | Anatomy judge: units has 2 to 4 % of the plateau density within 20 um of the wall (growth 32 to 63 %), flat with calibre (mesh grows to 70 um and more). Growth's zone leaks because an empty cell and a cell of the bed share a border half way between their centres; 3.2, step 3, closes that |
| D8 | Depth of drawn vessels and their crossings, drawn vessels cut into pieces of 12 um | units | Both judges: 0 to 2 crossings per field with overlapping lumens (mesh 18 to 75, growth 4 to 32); artery on top 0.73 / 0.64 against 0.74 / 0.60 |
| D9 | The drawn twigs below 15 um (by flow) are pathway vessels of the superficial bed: course and lumen kept, no capillary-free zone | new (the task allows it); no prototype | E5 on eight eyes of average calibre: 20.5 ± 3.8 artery-vein crossings among kept vessels (marked on real images: 17.2 ± 8.4; all twigs: 76), 4.2 mm/mm2 of kept vessel (drawn wide on real labels: 4.4), 8.4 + 8.5 pathways per mm2 (9 to 11.6, 10 to 11) |
| D10 | Beds meet the trees at places that alternate on a tissue-fixed lattice; every place and every drawn tip is tied to the nearest vessel of its kind | ties and "every drawn tip is tied": units; kinds of pathways: units and growth; the lattice: new, untested in a prototype | Both judges: units leaves 0 to 2 % of twig tips bare (mesh, growth 27 to 42 %). E4, E8, E9: no pattern, no lumen rule and no joining along the twigs makes flow even (SD over mean 1.1 to 1.5). E10: the same mesh with alternating places 0.77 to 0.87, with cross vessels removed 0.68 to 0.81; places at random 1.06 |
| D11 | Bed of the nerve fibre layer: capillaries traced along the fibres in sheets, joined to their neighbours; kept inside its layer; onto the nerve head | growth; the nerve head from units; the limits in depth from mesh | Anatomy judge: spacing 31 to 33 um against 30 to 42 (units 39 to 48, mesh 35 to 47), 22.9 mm/mm2 at 2 mm nasal against 21.0 (mesh 9.0); only units has capillaries on the nerve head; only mesh keeps the bed in its layer (0.4 % below; growth 9.6 %) |
| D12 | Deep bed: collecting venules where pathways drain it; converging venules are ways of the mesh itself, wider by what they gather | counts: units and growth; widening by what is gathered: mesh; form untested in a prototype | Anatomy judge: 3.6 to 4.1 collecting venules per mm2 against 3.5 to 4.3. Panel: growth's stars with straight spokes named by all raters. E10b: with converging venules along the mesh SD over mean 0.85 to 0.90 against 1.10 |
| D13 | No lumen follows solved flow. A lumen follows from what a vessel is | against units and growth | E4: lumens set from flow and not solved again make any of the three networks look even (0.68 to 0.93); solved again, units has 1.4 to 1.5; solved until flow and lumen agree 1.5 to 3.8. E9: the opposite sign fails too. Engineering judge: a third of units' lumens depend on the field |
| D14 | Courses of capillaries: smooth curves through the junctions, swung and warped by tissue-fixed waves, pieces of 10 um | units | Anatomy judge: length over chord 1.12 (mesh 1.09, growth 1.06; measured 1.31 on chosen segments) |
| D15 | Exchange format version 1: slabs by depth with a layer file, `role`, `strand`, `pathway`, node `pressure`, `tree_node`, one definition of `kind` and `bed` | proposals of all three, listed in 1.3 | All three ask for the first four; the engineering judge asks for the definitions |

Where a row names two designs, the parts are separate things and each is taken whole; nothing
is an average of two designs.

## 1. What is built

### 1.1 Modules and public functions

All under `src/vivarium_eye_vessels/retina/`. Type hints on everything, black at 94.

| Module | Holds | Public |
|---|---|---|
| `tissue.py` | randomness fixed in the tissue (6.1) | `seed_key(seed: int) -> np.uint64`; `hash_u64(key: np.uint64, stream: int, *keys: np.ndarray) -> np.ndarray`; `hash01(...) -> np.ndarray`; `hash_normal(...) -> np.ndarray`; `trait(key: np.uint64, index: int) -> float`; `lattice(key, stream: int, spacing: float, box: tuple[float, float, float, float], jitter: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]`; `square_lattice(key, stream, pitch: float, angle: float, box, jitter: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]`; `waves(key, stream, lengths: tuple[float, float], count: int = 24) -> tuple[np.ndarray, np.ndarray]`; `noise(xy: np.ndarray, field: tuple[np.ndarray, np.ndarray]) -> np.ndarray`; `STREAMS: dict[str, int]` |
| `layers.py` | the layer model (section 2) | `LAYER_PARAMS: dict[str, Any]`; `parameters(params: dict[str, Any] | None) -> dict[str, Any]`; `class Layers` (below) |
| `hemo.py` | blood (section 5.4) | `relative_viscosity(diameter_um: np.ndarray, haematocrit: float) -> np.ndarray`; `conductance(radius: np.ndarray, length: np.ndarray, haematocrit: float) -> np.ndarray`; `path_sum(parent: np.ndarray, cost: np.ndarray) -> np.ndarray`; `solve(n_nodes: int, a: np.ndarray, b: np.ndarray, g: np.ndarray, source: np.ndarray, fixed: np.ndarray, fixed_value: np.ndarray) -> tuple[np.ndarray, np.ndarray]` |
| `beds.py` | the two generators, which know nothing of the retina (3.1, 3.6) | `plexus_mesh(key: np.uint64, stream: int, box, cells_per_area: Field, axis: Field, stretch: Field, kind_of_place: Field, always: PointSet | None = None, params: dict[str, Any] | None = None) -> BedMesh`; `radial_bed(key, stream, box, length_per_area: Field, axis: Field, present: Field, params) -> Polylines`; `Field = Callable[[np.ndarray], np.ndarray]` (points (n, 2) in, one value each out) |
| `wiring.py` | what is decided once per eye (sections 4 and 5) | `eye_plan(state: dict[str, Any], nodes: pd.DataFrame, params: dict[str, Any] | None = None, layer_params: dict[str, Any] | None = None) -> EyePlan` |
| `capillaries.py` | one field: beds, ties, depth, lumens, flow, tables | `PARAMS: dict[str, Any]`; `parameters(params) -> dict[str, Any]`; `network(state, nodes, centre: tuple[float, float], side: float, params=None, layer_params=None, plan: EyePlan | None = None, flow: bool = True) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any]]`; `check_field(state, centre, side, params) -> None` |
| `interchange.py` | files of format version 1 (1.3) | `save(prefix: str | Path, nodes: pd.DataFrame, segments: pd.DataFrame, meta: dict[str, Any], layer_grid: dict[str, np.ndarray]) -> None`; `load(prefix) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any], dict[str, np.ndarray]]`; `validate(nodes, segments, meta) -> None`; `layer_grid(layers: Layers, centre, side: float, margin: float, step: float = 0.02) -> dict[str, np.ndarray]` |

```
class Layers:
    def __init__(self, seed: int, anat: dict[str, Any], params: dict[str, Any] | None = None) -> None
    traits: dict[str, float]
    def thickness(self, x: np.ndarray, y: np.ndarray) -> dict[str, np.ndarray]   # mm: nfl, gcl, ipl, inl, opl, outer
    def boundaries(self, x, y) -> dict[str, np.ndarray]  # mm: z_nfl_gcl, z_gcl_ipl, z_ipl_inl, z_inl_opl, z_opl_onl, z_rpe
    def inner(self, x, y) -> np.ndarray                  # mm, ILM to the OPL/ONL border
    def fibre_axis(self, x, y) -> np.ndarray             # radians, modulo pi
    def zone_radius(self, theta: np.ndarray, extra_um: float = 0.0) -> np.ndarray   # the smooth contour
    def zone_outline(self, extra_um: float = 0.0) -> np.ndarray                     # (k, 2), with its wobble
    def bed_length(self, bed: int, x, y) -> np.ndarray   # target mm of capillary per mm2; 0 where the bed is not
    def bed_depth(self, bed: int, x, y, sheet: int = 0) -> np.ndarray               # mm
    def vessel_depth(self, x, y, radius: np.ndarray, vtype: np.ndarray, on_disc: np.ndarray) -> np.ndarray
    def describe(self) -> dict[str, Any]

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
    ring: np.ndarray            # (e,) bool: it runs between the two rows of a ring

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
    layers: Layers
    kept: np.ndarray            # (rows of the node table,) bool: at or above the cut of section 4
    pathway: np.ndarray         # (rows,) int64: name of the pathway of a pathway vessel, else -1
    pathways: pd.DataFrame      # name, vessel (1, 2), kind ("SI", "I", "S", "SID", ...), x, y
    places: pd.DataFrame        # cell_i, cell_j, bed, feeding, x, y, role of its tie, node-table
                                # row and position on the segment where the tie enters, pathway,
                                # flow (mm3/s; nominal on the venous side)
    collecting: pd.DataFrame    # x, y of the foot, pathway, row and position where the trunk enters
    crossings: pd.DataFrame     # x, y, artery row, vein row, artery_on_top
    tree_flow: np.ndarray       # (rows,) mm3/s in the segment from the parent to the node
    tree_pressure: np.ndarray   # (rows,) mmHg at the node
```

`parameters()` of `layers` and of `capillaries` merge overrides into the defaults and raise
`ValueError` for a name that the defaults do not have, for a value of another kind than its
default and for a list of another length, as `plexus.parameters` does (no prototype does:
engineering judge, section 7). Every parameter is a number or a flat tuple of numbers, so that
`CONFIGURATION_DEFAULTS` and the checks of the components can be generated from the two
dictionaries.

`check_field` raises `ValueError` when any part of the field with its margin and halo lies
outside the finely meshed part of the retina (the ellipse `fine_axes` of the engine about the
fovea, less 0.2 mm). Growth writes a network in pieces there without a word (field at (13, 3)).

Engine entries used, and only these: `state["pts"]`, `state["trees"]`, `state["anat"]`,
`state["params"]`, `plexus.avascular_zone_radius(anat, theta)` (public since commit 5658f0d),
the node table, `geometry.diameter_um`, `geometry.parameters`, and three accessors that are to be
added to `plexus` and to the documented interface (work package 0): `site_demand(state) ->
np.ndarray` (today `state["mesh"]["weight"]`), `on_nerve_head(state) -> np.ndarray` (today
`state["mesh"]["is_disc"]`) and `eye_anatomy(seed: int, params: dict | None = None) -> dict`
(the anatomy of a seed without growing it; today each design calls `plexus.anatomy` with a
generator of its own and relies on the anatomy being the first thing the engine draws). No
private function of the engine and no copied constant of it: on 3 December the private
`_faz_outline` changed its argument and the growth prototype stopped running (spec_log.md).

### 1.2 What is deterministic

1. The same seed, engine parameters, geometry parameters, parameters of this module and field
   give the same three files, byte for byte, in the same numerical environment.
2. In another numerical environment (another code path of numpy or BLAS): the same rows with
   the same `kind`, `bed`, `role`, `strand`; places within 1e-9 mm, lumens within 1e-12 mm,
   flows within 1e-6 of their value or 1e-12 mm3/s. To hold this, a number that decides
   something (which cell stays, which vessel goes, which vessel is on top) is a hash of whole
   numbers or a comparison of places rounded to 1 nm; no hash is ever taken of a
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
| `depth` | float64 | mm below the ILM at (x, y), of the centre of the lumen |
| `pressure` | float64 | mmHg; NaN where it is not solved (`flow=False`) |
| `tree_node` | int64 | the row of the node table that this node is; -1 otherwise |

**`PREFIX_segments.parquet`**, one row per straight piece.

| Column | Type | Meaning |
|---|---|---|
| `a`, `b` | int64 | node ids |
| `radius` | float64 | mm, of the lumen |
| `kind` | int8 | 1 artery, 2 vein, 3 capillary. It follows `role`, never the lumen: 1 for roles 0 and 1 with `vtype` 1 and for roles 2, 4, 5; 2 for roles 0 and 1 with `vtype` 2 and for roles 3, 6, 7, 8; 3 for roles 9 to 12 |
| `bed` | int8 | 0 to 3 for a vessel that lies in the plane of that bed; 4 for a vessel that runs between beds or between a bed and the trees (roles 2 to 7 and 12); 1 for roles 0 and 1 |
| `role` | int8 | index into `meta["roles"]` (below) |
| `flow` | float64 | mm3/s, positive from `a` to `b`; NaN if not solved |
| `speed` | float64 | mm/s, mean over the lumen: abs(flow) / (pi radius^2); NaN if not solved |
| `strand` | int64 | the vessel between two junctions that the piece belongs to: a number that is the same in every field of the eye; -1 for roles 0 and 1 |
| `pathway` | int64 | the tissue site (or, for a tie on a kept vessel, the lattice cell hashed to a negative number below -1) that names the pathway a vessel of roles 1 to 8 belongs to; -1 otherwise |
| `tree_segment` | int64 | for roles 0 and 1 the node-table row whose segment the piece lies on; -1 otherwise |

**Names in the tissue**, from which `strand` and every hashed choice follow (6.1). A cell of a
lattice is named by its two indices; a centre of the terminal ring by (-10^6 - k, 1) or
(-10^6 - k, -1). An edge of a planar mesh is named by the hash of (bed, one of its two cells)
combined by exclusive or with that of the other cell (two cells share one edge); a junction by
the wrapped sum of the names of the edges that meet in it before any is removed. A radial
capillary is named by its sheet and the lattice cell of its starting place, a point on it by
its step number from there (negative backward), a join or a link by the point it leaves. A tie
or a vessel between beds is named by its role, its bed and the lattice cell of its place; a
collecting venule by the name of its pathway. `strand` is the name of the vessel between two
junctions as a non-negative int64 (the hash shifted right by one bit): of a vessel made of
several edges, because junctions between them lost a vessel, the smallest of their names; of a
part of a radial capillary between two joins or links, the hash of the capillary and of the
step number of its first point.

`meta["roles"]`, in this order: 0 "kept vessel of the node table", 1 "pathway vessel of the node
table", 2 "terminal arteriole", 3 "postcapillary venule", 4 "diving arteriole", 5 "terminal
arteriole of the deep bed", 6 "venule of the intermediate bed", 7 "collecting venule of the deep
bed", 8 "converging venule of the deep bed", 9 "capillary of a bed", 10 "terminal ring", 11
"radial capillary of the nerve fibre layer", 12 "capillary between beds".

**`PREFIX_layers.npz`**: `x`, `y` (grid of 20 um over field and margin) and the float32 arrays
`z_nfl_gcl`, `z_gcl_ipl`, `z_ipl_inl`, `z_inl_opl`, `z_opl_onl`, `z_rpe` (mm below the ILM). An
instrument cuts its slabs between these boundaries, as a device does; `bed` is a label, not a
slab.

**`PREFIX.json`**, with these keys fixed: `format_version`; `seed`; `field` (`centre`, `side`,
`margin`, `built_beyond`: all mm; the files hold field and margin, complete and the same in
every field); `anat` (the landmarks, as the node table carries them); `traits` (section 2.3);
`roles`; `avascular_zone` (`outline_mm`: the closed polygon through the nodes of the terminal
ring as written, which is the label of the zone; `smooth_outline_deg_mm`: the contour of 2.4 in
steps of 2 degrees); `pathways` (list: `key`, `vessel`, `beds`, `x`, `y`, `flow_mm3_s`);
`collecting_venules` (list: `x`, `y`, `pathway`); `crossings` (list: `x`, `y`,
`artery_on_top`); `flow` (total, haematocrits, the rule for red cells, the residuals of 5.4);
`parameters`; `provenance`.

`speed` is the mean over the lumen. Red cells run in a column inside a cell-free layer:
`speed_of_red_cells = abs(flow) / (pi (radius - 0.0009)^2)`; adaptive optics and the reference
speed of the instrument model are of red cells, so the instrument has to convert (the tile maker
found that the unit alone took two fifths of the signal that the flow response took away).

What became of each proposal of the designers:

| Proposal | From | Verdict |
|---|---|---|
| Layer boundaries on a grid beside the network; slabs by depth | all three | accepted, in the form of units (names, 20 um) |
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

## 2. The layer model (from units)

### 2.1 Thicknesses

For a point (x, y): r = hypot(x, y), theta = atan2(y, x) (0 is nasal). R_e(theta) =
`plexus.avascular_zone_radius(anat, theta)`; R_0 = `state["params"]["faz_radius"]` (0.42).
Traits in *italics* are those of 2.3. `smoothstep(t)` = 3t^2 - 2t^3 on t clipped to 0..1.

- **Size of the pit.** sigma(theta, r) = 1 + (*pit_width* R_e(theta) / R_0 - 1) exp(-(r / 1.0)^2):
  the pit is as wide and as oval as the zone that growth kept free.
- **Ganglion cell (gcl), inner plexiform (ipl), inner nuclear (inl), outer plexiform (opl)
  layer**, in um: with u = (r / (rho sigma))^gamma, A = 1 + h1 cos(theta) + h2 cos(2 theta),
  D = far + (1 - far) / (1 + exp((r - mid) / width)), residue = *pit_floor* exp(-(r / (0.33 sigma))^2):

  t = *layer_scale* [a u e^(1 - u) + b A D (1 - e^(-u))] + q residue

  | | a | b | rho | gamma | far | mid | width | h1 | h2 | q |
  |---|---|---|---|---|---|---|---|---|---|---|
  | gcl | 25.8 | 44.4 | 0.840 | 1.79 | 0.30 | 3.6 | 1.3 | 0.055 | 0.007 | 0.30 |
  | ipl | 28.5 | 24.4 | 0.999 | 1.55 | 0.62 | 5.0 | 1.6 | -0.005 | 0.073 | 0.25 |
  | inl | 17.6 | 33.2 | 0.659 | 1.68 | 0.45 | 7.3 | 0.7 | 0.036 | 0.006 | 0.25 |
  | opl | 14.9 | 27.7 | 0.604 | 1.67 | 0.65 | 6.0 | 1.5 | -0.022 | -0.019 | 0.20 |

- **Nerve fibre layer (nfl)**, in um. c = disc centre, f = -c / |c| (unit vector from the disc
  to the fovea), v = (x, y) - c, d = |v|, d_e = max(d, 0.85 disc radius). phi = atan2(across,
  along) with along = v . f / d and across = (f_y v_x - f_x v_y) / d: 0 is temporal, +90 degrees
  superior. lean = 15 degrees per mm of max(d_e - 1.7, 0). Two bells, superior and inferior:
  B_s = exp(8 (cos(phi - c_s) - 1)), B_i = exp(8 (cos(phi + c_i) - 1)), with c_s = max(88.3 +
  *hump_shift_superior* - lean, 43.8) degrees and c_i likewise with the inferior shift.
  profile = 70.5 + 9.2 (1 - cos phi) / 2 + 91.9 B_s + 109.0 B_i.
  power = 1.106 + 0.433 (1 - cos phi) / 2 (1 - min(B_s + B_i, 1)).

  t = *nfl_scale* max(profile (1.7 / d_e)^power exp(-(max(d - 5.5, 0) / 4.0)^2), 9.0) (1 - exp(-(r / (0.932 sigma))^1.6))

- **Outer retina** (OPL/ONL border to Bruch's membrane), um:
  150 - 22 (1 - exp(-(r / 3)^2)) + (*outer_centre* - 150) exp(-(r / (0.62 sigma))^1.6).
- **Boundaries** are the running sums from the ILM; `inner` = `z_opl_onl`.
- **Direction of the nerve fibres** (from growth, whose bed of the nerve fibre layer uses it):
  with p = (x, y) - c, q = (x, y) - (-8, 0), w = 1 - smoothstep((x - (c_x - 2)) / 3):
  e = p / |p|^2 - w q / |q|^2 - 0.08 (x, y) / r^2; the axis is atan2(e_y, e_x): field lines of a
  source at the disc and a sink far along the raphe, pushed round the fovea, radial nasal of the
  disc.

Sources of the constants: fitted by the units designer to Najeeb 2022 (sector means of eyes
under 30), Gabriele 2007 (ring at 1.7 mm), Jia 2017 (48 um on the arcades at 5 to 5.5 mm), Lavia
2020 (separations out to 8 mm), Chui 2014 (66 to 68 um at the edge of the zone). Checked in E7:
rms error 1.56 um over the 40 ring sectors of five layers, largest 3.8 um (nfl, inner nasal).

### 2.2 Where each bed is, and how deep

F(r) = smoothstep((r - 0.9) / 0.6): 0 on the foveal slope, 1 where its rules no longer apply.
`inner_um` is the inner retina in um. n_0, n_1, n_2 are smooth tissue-fixed noises of unit
variance (wavelengths 0.06 to 0.25 mm).

| Bed | Exists where | Target length per area (mm/mm2) | Depth |
|---|---|---|---|
| nerve fibre layer (0) | nfl thicker than 17.9 um (Jia 2017); farther than 0.55 disc radii from the disc centre; outside the zone | 30 (1 - exp(-(nfl_um - 17.9) / 24)), all sheets together | one sheet at 0.62 of the layer; two from 62 um at 0.38 and 0.78; three from 125 um at 0.27, 0.55, 0.83; never above 10 um under the ILM nor below 4 um above the NFL/GCL border |
| superficial (1) | outside the terminal ring; not on the disc (0.98 disc radii) | L_1 fall_1(r) g_1 | level = clip(0.15 + 0.75 smoothstep((gcl_um - 15) / 25) + 0.18 n_0, 0.1, 1.05); sheet = z_nfl_gcl + level gcl; w = max(smoothstep((inner_um - *t_crit*) / 45), F); depth = (1 - w) one + w sheet |
| intermediate (2) | where inner_um >= *t_crit* + 20; elliptical radius e < 0.93, e = hypot(x / a_x, y / a_y) with a_x = 7.9 mm temporal of the fovea (x < 0) and 10 mm nasal, a_y = 8.5 mm superior (y > 0) and 7.0 mm inferior | L_2 exp(-(e / 0.685)^2.2) g_2 | z = z_ipl_inl + (1.5 + 5 n_1) um, held between z_gcl_ipl + 0.6 ipl and z_ipl_inl + 0.45 inl; w = max(smoothstep((inner_um - *t_crit* - 20) / 30), F); depth = (1 - w)(one - 2 um) + w z |
| deep (3) | where inner_um >= *t_crit* + 32; not on the disc | L_3 fall_3(r) g_3 | z_inl_opl + (-1 + 2 n_2) um |

- `one` = (z_ipl_inl + z_inl_opl) / 2: at the edge of the zone there is one sheet, in the middle
  of the inner nuclear layer, and the superficial and the intermediate bed converge on it.
- g_b = least + (1 - least) smoothstep((inner_um - *t_crit* - start) / span), then g_b + (1 - g_b) F,
  with (least, span, start): superficial (0.08, 60, 0), intermediate (0.3, 50, 20), deep (0.4, 40,
  32). The beds fill in outward from the edge. Evidence: the first 200 um outside the zone hold
  0.85 of the plateau in units against 0.78 measured (mesh 0.69, growth 0.99).
- fall_1: 1 to 2.5 mm, 0.77 at 4, 0.50 at 8, 0.36 at 10, 0.30 from 13 mm; fall_3: 1 to 2.5 mm,
  0.88 at 4.5, 0.79 at 8, 0.66 at 10, 0.60 from 13 mm; linear between (Lavia 2020,
  Torres-Villaros 2026).
- L_1, L_2, L_3 are the parameters `length_svp`, `length_icp`, `length_dcp`. They are inputs of
  the generator, calibrated in work package 11 so that the 8-eye mean at 2 mm nasal is 26.9,
  23.6 and 21.7 (Chan 2012); start from 28.0, 26.0, 22.5, with which growth measures 25.8, 24.3,
  21.0. Every target length is multiplied by the traits *density* and *density_bed*.
- The beds do not exist on the nerve head except bed 0; no depth of beds 1 to 3 is defined
  there.

### 2.3 Traits, and why no existing eye changes

A trait is `tissue.trait(key, index)`: a standard normal number from the hash of (seed, stream
"traits", index), clipped to [-2, 2], as the engine clips its own. The index of a
trait never changes and a new trait gets a new index. Nothing is drawn from the engine's
generator, so `plexus.run(seed)` and the node table are bit for bit what they were (tested).
The landmarks come from the state, or from `plexus.eye_anatomy(seed)` for an eye that is not
grown.

| Index | Trait | Distribution (z: the normal number) | Source |
|---|---|---|---|
| 0 | `pit_width` | exp(0.085 z) | pit diameter SD (Dubis 2012); with the engine's zone it gives the SD of zone area |
| 1 | `t_crit` (um) | 67 + 9 z | Chui 2014 |
| 2 | `pit_floor` (um) | clip(8 - 8 size + 4 z, 0, 40), size = (ln(faz_radius of the eye / R_0) + 0.085 z_0) / hypot(`faz_radius_sd` of the engine, 0.085) | central thickness against zone (Shiihara 2018) |
| 3 | `outer_centre` (um) | 222 - 9 size + 8 z | same |
| 4 | `layer_scale` | exp(0.05 z) | Najeeb 2022 |
| 5 | `nfl_scale` | exp(0.07 z) | Gabriele 2007. Units has 0.10; E7: its nfl varies 1.5 times as much between eyes as Najeeb's. 0.07 is untested |
| 6, 7 | `hump_shift_superior`, `_inferior` (degrees) | 9 z | assumed |
| 8 | `density` | exp(0.10 z) | CV 0.10 in vivo (Pinhas 2014). Units has 0.08 and measures 0.064 between 8 eyes; mesh and growth have 0.10 and measure 0.12 |
| 9 to 12 | `density_bed` (beds 0 to 3) | exp(0.05 z) | assumed |
| 13 | `lumen` (um) | 6.5 exp(0.06 z) | between adaptive optics (4.3 to 7.3) and An 2020 (6.9 ± 0.9); see 5.3 |
| 14 | `free_zone` (um) | 30 exp(0.20 z) | Balaratnasingam 2018; subject means of Arthur 2019 |
| 15 | `blood_flow` (uL/min) | 46 exp(0.18 z) caliber^2.8 | 12 flow studies (33 to 49); Riva 1985 for the power |
| 16 | `ring_phase` | uniform 0..1 (the hash itself) | - |
| 17 | `lattice_angle` | uniform 0..pi/2 | - |

Not varied: age, sex, axial length; two eyes of one person are unrelated (owner's question 9).

### 2.4 The avascular zone (from units)

1. The smooth contour: `zone_radius(theta)` is the radius at which `inner_um` = *t_crit*, found
   by bisection on [0, 1.2] to 1e-9, and never more than 0.93 R_e(theta).
2. The outline with its wobble, R_w(theta): at the point of the smooth contour in the direction
   theta the local critical thickness is *t_crit* (1 + 0.09 n_ring) (n_ring: a noise of 0.10 to
   0.40 mm); R_w is the radius at which the inner retina has that thickness in that direction,
   capped as in 1.
3. The terminal ring is laid on this outline, between two rows of cells (3.2, step 4). It is
   one closed chain of capillaries, role 10, bed 1, at the depth `one`.
4. The label of the zone is the polygon through the nodes of the ring as they are written
   (`meta["avascular_zone"]["outline_mm"]`), not the smooth contour. The instrument model draws
   its zone label from it.
5. Statistics to expect, measured by the anatomy judge on units: area of 300 eyes 0.271 ± 0.108
   mm2, acircularity 1.13, axis ratio 1.17, interquartile range of the long axis 44 degrees.
   Known faults of the model that are taken over with it (its designer): the slope of the pit
   varies too little between eyes (1.1 against 2.3 to 3.2 degrees), the area depends on *t_crit*
   more than measured (r 0.51 against 0.26) and falls more steeply with central thickness
   (-0.0048 against -0.0029 mm2 per um).

## 3. The beds

### 3.1 The generator of a planar bed (`beds.plexus_mesh`): pattern of growth, contract of mesh

Inputs are fields, functions of the place: cells per area n(p), an axis a(p) and a stretch
s(p) >= 1 along it, and the kind of the place k(p): 0 a cell may have its centre here, 1 void,
2 no centre here but not void. Plus `always`: points that are centres whatever happens, each
marked void or not. Output `BedMesh`: junction places, edges as pairs of junctions, and for each
edge the lattice indices of the two cells it runs between (its identity in the tissue), whether
one of them is void (a border edge) and whether both are `always` points of a ring.

1. **Candidates.** A triangular lattice of 23 um at absolute coordinates over the box and a
   halo; the point of cell (i, j) is displaced by 0.45 of the spacing in a hashed direction
   (`tissue.lattice`, stream "cells" + bed). A candidate stays with probability
   min(1, 8 n(p) / lattice density) (hash of the cell).
2. **Kinds.** Candidates with k = 2 go. Candidates with k = 1 stay as void candidates.
3. **Hard core.** gap(p) = min(0.70 / sqrt(n(p)), 0.12 mm). Two candidates are too near when
   hypot(along / s, across s) < gap, along and across taken about the axis of the first. Of two
   that are too near the one with the higher hashed priority stays; a candidate that lost only
   to losers comes back in the second pass (two passes; `always` points stay and keep the others
   at their gap). Places are rounded to 1 nm before distances are compared.
4. **Foam.** Delaunay triangulation of the centres. A junction is the circumcentre of a
   triangle; two junctions are joined when their triangles share a side and both circumradii
   are below 2.2 local spacings. The edge runs between the two cells of the shared side. Edges
   between two void cells are dropped. A honeycomb of n cells per area has 1.945 sqrt(n) of
   length per area, which is how n follows from a target length.
5. **Reach.** Every decision reads candidates within two gaps, and the foam within 2.2
   spacings: 0.36 mm. The caller builds the box 0.36 mm larger than it needs and discards the
   rest. A box inside a larger box gives the same edges (test).

Parameters: `cell_lattice` 0.023, `cell_jitter` 0.45, `cell_candidates` 8, `cell_gap` 0.70,
`cell_gap_most` 0.12, `cell_passes` 2, `foam_length` 1.945, `foam_radius` 2.2 (all growth;
"assumption" by its designer, calibrated on Chan's loop areas).

### 3.2 Superficial, intermediate and deep bed, step by step

For bed b in the built region (field + margin 0.4 + halo 1.1):

1. **Cells per area.** n = (L_b(p) excess_b patch(p) / 1.945)^2, with L_b of 2.2, excess 1.07,
   1.09, 1.10 (`primitive_excess`; the share that step 7 takes out again; growth) and
   patch = exp(0.10 m - 0.005), m a noise of 0.25 to 0.7 mm (`density_noise`; mesh has 0.16;
   assumed, to be judged on pictures: the raters ask for density that varies over the field).
2. **Axis and stretch.** Bed 1: within 0.7 mm outside the zone outline the axis is radial about
   the fovea and s falls from 1.5 at the outline to 1 (growth; `radial_stretch` 1.5, 1.3, 1.3,
   `radial_reach` 0.7; assumed). Bed 3: within 0.2 mm of a collecting venule the axis points to
   it and s falls from 2.0 at the venule to 1 (`vortex_stretch`; mesh has 2.6; assumed).
   Elsewhere s = 1.
3. **Kinds of places.**
   - Void (k = 1): inside the zone outline (bed 1) or where the bed does not exist by 2.2; on
     the disc; where L_b is below 1.5 mm/mm2; in bed 1 within the wall + Z of a kept artery,
     Z = *free_zone* times 0.25 for a lumen up to 6 um rising linearly to 1 from 22 um
     (`free_zone_taper`); in bed 1 within wall + 7 um of a kept vein. Z and the 7 um fade to
     nothing where the sheet of the bed lies 30 to 70 um below the lower wall of the vessel.
   - No centre (k = 2): in bed 1 within 2 (radius + Z)(1 + 0.3 m') of the axis of a kept artery
     and outside its void, m' a noise of 0.1 to 0.3 mm. A border between a void cell and a cell
     of the bed lies half way between their centres, so this keeps every capillary at radius + Z
     or more from the axis, with a ragged edge.
   - Void centres are set on the axis of every kept artery and kept vein (bed 1) at a pitch of
     radius + Z, and on a 0.1 mm lattice inside the other voids.
   - Beds 0, 2 and 3 have no capillary-free zone: histology finds the two deeper beds under
     arteries in all cases, and all three designs have them there.
4. **The terminal ring (bed 1 only).** For each outline point of 2.4 two `always` centres: a
   void one 24 um inside the outline and one of the bed 24 um outside, along the normal
   (`ring_offset`; growth). The border between the two rows is the ring and lies on the outline.
   Beds 2 and 3 end at their own edges with the border arcade that the voids give.
5. **Mesh.** `plexus_mesh`. Junctions get the depth of the bed (2.2).
6. **Places and converging venules** are marked now (5.1, 5.2); they are needed by step 7.
7. **Cross vessels go, by a rule without flow.** For each junction phi = d_f / (d_f + d_d), d_f
   and d_d its distances in the plane to the nearest feeding and the nearest draining place of
   the bed (in bed 3: to the nearest converging or collecting venule). For each vessel between
   two junctions, of length l: score = abs(phi_a - phi_b) (d_f + d_d at its middle) / l, which
   is about 1 along the way of the blood and 0 across it. A vessel is a candidate when its
   score is below `cross_score` (0.25), it is not of the ring, not a border edge, not a
   converging venule, holds no place, and its two junctions each have three vessels. In each of
   two rounds a candidate goes when no candidate that shares a junction with it has a lower
   (score, hash), and when its two junctions stay joined by a way of at most six vessels.
   `cross_score` is calibrated so that the share that goes is the excess of step 1.
   Untested in a prototype. E10c tested a sequential form on a synthetic bed: with alternating
   places a tenth of the length gone lowers SD over mean of speed from 0.77 to 0.68 and the
   share of length below a tenth of the mean speed from 6 to 4.5 %; more than a tenth raises
   the slow share again; with places at random it does nothing. What it does to the loop areas
   and to how closed the mesh is must be measured (growth's remodelling, which removed as
   much, left both on target).
8. **No blind end.** Vessels that end at a junction with one vessel and no place are removed
   until none is left. Inside the field and its margin this may remove nothing (test).
9. **Dips.** A node of a bed that lies within (radius of a drawn vessel + own radius + 2 um) of
   the axis of a kept or pathway vessel in the plane, and whose depth is within that distance
   of the vessel's, moves down to vessel depth + both radii + 2 um, if that stays above
   z_inl_opl; otherwise the place is void and step 3 is repeated for it. No centreline of a
   capillary may lie inside the lumen of a drawn vessel (all three prototypes have 29 to 56 mm
   of capillary inside drawn lumens in a 6 mm field).
10. **Courses** (from units). Junctions with two vessels move 0.4 of the way to the middle of
    their neighbours, junctions with three 0.15, twice. Each vessel between two junctions is a
    centripetal Catmull-Rom curve through its nodes, swung to one hashed side by 0.05 of its
    length times sin(pi t), then displaced by a two-component tissue-fixed noise of 4.5 um
    (wavelengths 0.045 to 0.14 mm), and cut into pieces of at most 10 um. Depth is interpolated
    along it. The ring and the border edges get half the warp.
11. **Lumens** (5.3).

### 3.3 The capillary-free zone, said once more as a requirement

Beside a kept artery of 20 um or more the superficial capillary length within 20 um of the wall
is at most a tenth of the plateau, and the width of the zone does not depend on the calibre
from 22 um upward. Beside pathway vessels (section 4) and beside veins under 15 um there is
none. Units meets the first two; no prototype has the third, because none demotes twigs.

### 3.4 Depth of drawn vessels and their crossings (from units)

1. Every segment of the node table inside the built region is cut into pieces of at most 12 um
   on its straight line (`tree_piece`). The end nodes carry `tree_node`, the pieces
   `tree_segment`. Radius, type and place are the node table's.
2. Centre depth before crossings, radius R, nfl thickness N at the place:
   boundary = z_nfl_gcl - 3 um (artery) or + 8 um (vein);
   riding = R + 6 um + 0.3 max(N - 2R - 6 um, 0);
   large = 1 on the disc, else smoothstep((2R in um - 20) / 40);
   depth = max(R + 6 um, (1 - large) boundary + large riding).
   Thin vessels lie at the top of the ganglion cell layer, arterioles in front of venules
   (Nesper 2018); wide ones ride under the ILM in the nerve fibre layer (An 2020).
3. Crossings: every proper intersection in the plane of an arterial and a venous piece (kept
   and pathway vessels alike). The artery is on top with probability 0.77 temporal of the disc
   centre and 0.62 nasal of it (it gives 0.73 and 0.64 on the graph; Feist 1992: 0.74 and 0.60),
   decided by the hash of the 20 um lattice cell that holds the crossing point rounded to 1 nm.
4. Lowering, two passes: a venous piece under or beside an arterial piece (distance of the
   axes less than both radii + 30 um) goes to at least artery depth + (both radii + 2 um)
   smoothstep(1 - clear / 0.03), clear = distance of the axes less both radii. Within 20 um +
   1.5 (both radii) of a crossing with the vein on top the roles are exchanged.
5. Limits, in this order (the third is untested; units has none and pushes 8 % of the lower
   vessels below the inner retina): the lumens of an artery and a vein never overlap; the lower
   wall of a drawn vessel stays 6 um above z_inl_opl, and what is missing is taken from the
   upper vessel, which rises; the cover of the upper vessel under the ILM may then fall below
   6 um, down to nothing. Where even that does not suffice the upper vessel lies above the ILM
   of the layer model: the instrument has to read this as a bulge of the ILM.
6. `meta["crossings"]` lists place and order.

### 3.5 What is not modelled in depth

The bulge of the ILM over wide vessels as a shape, the narrowing of a vein at a crossing (16 to
22 %, Tomita 2023), the depth of the nerve head (an artery and a vein in one plexus edge of the
nerve head, in a few eyes of a hundred, are taken apart by rule 4 like any pair).

### 3.6 The bed of the nerve fibre layer (`beds.radial_bed`; from growth)

For each sheet k of 2.2:

1. Starting places: triangular lattice of 35 um (`rpc_lattice`), jitter 0.5; a place stays with
   probability 3 (target of the sheet) / (mean length x lattice density), the target being the
   length per area of 2.2 divided among the sheets present.
2. Each has a length uniform in 0.25 to 0.70 mm (hash) and a gap across the fibres of
   clip(0.48 / target, 0.014, 0.15) mm.
3. No two side by side: two places clash when, in the frame of the fibre axis at the first,
   they are nearer across than the mean of their gaps and nearer along than a quarter of the
   sum of their lengths; the higher priority stays; three passes.
4. Each capillary is traced from its place both ways along `fibre_axis` in steps of 20 um for
   half its length. It ends where the sheet is not present, at the zone, at 0.55 disc radii
   from the disc centre, and 4 um before the wall of a drawn vessel whose lumen holds the depth
   of the sheet at that place.
5. Depth by 2.2 with its two limits (the limits are mesh's: its bed has 0.4 % of its length
   below the layer, growth's 9.6 %).
6. Joins: along each capillary, every 0.14 mm (first at a hashed offset), a capillary to the
   neighbour of the same sheet that runs within 0.07 mm on the side that the hash names
   (`rpc_join_every`; growth has 0.125 and a mesh that is closed to 0.15 only; the value follows
   from Chan's loop area of 4,940 um2 at a spacing of 35 um; untested).
7. Ends, and one place every 0.30 mm along each capillary, are joined to the middle of the
   nearest capillary of bed 1 by a capillary between beds (role 12). Where bed 1 does not exist
   (the nerve head) an end is tied to the nearest drawn vessel, the end nearer the disc centre
   to an artery and the other to a vein.

## 4. The thinnest drawn twigs

**Decision.** A segment of the node table whose `flow` is below `twig_cut` = 0.205 mm2 of
tissue is a *pathway vessel* (role 1); the others are *kept vessels* (role 0). 0.205 mm2 is six
tissue sites and 15 um of lumen in an eye of average calibre. The cut is on flow so that it
means the same vessels in an eye of thin and of wide calibres (a cut in um would move a large
number of twigs across it with the calibre trait, the effect that made fundus drawings of thin
eyes sparse). A pathway vessel keeps its course, its lumen, its type and its flow label. It
differs from a kept vessel in three ways: it has no capillary-free zone; it does not count as
a drawn arteriole or venule in the labels of large vessels, crossings and bifurcations that the
instrument model makes; and it is what the places of the beds are tied to first (5.2).
Nothing is replaced and no row of the node table is left out.

**Why a cut, and why there.** Counted on eight eyes of average calibre in a 3 x 3 mm field (E5):

| Cut (um) | Artery-vein crossings among kept vessels | Kept arterioles and venules across the 1.2 mm circle | Kept length (mm/mm2) | Twigs below the cut where they leave a kept vessel, per mm2 (arterial, venous) |
|---|---|---|---|---|
| none | 76.4 ± 10.3 | 25.6 and 23.2 | 7.3 | - |
| 12 | 45.9 ± 7.6 | 20.0 and 19.1 | 5.9 | 6.7, 6.4 |
| **15** | **20.5 ± 3.8** | **14.4 and 14.0** | **4.2** | **8.4, 8.5** |
| 18 | 7.9 ± 3.4 | 10.4 and 10.1 | 3.0 | 7.7, 7.9 |
| 20 | 3.9 ± 1.2 | 9.0 and 8.9 | 2.5 | 6.9, 6.9 |
| measured | 17.2 ± 8.4 marked (ROSE-O, 39 images) | about 9 pairs (histology), 7 (OCTA) | 4.4 in labelled vessels drawn 3 pixels or wider (ROSE-O) | 9 to 11.6, 10 to 11 (An 2020, Cabral 2022) |

At 15 um three of the four numbers are met and the number of pathways is the highest of any cut;
the 9 pairs across the 1.2 mm circle would need 20 um, at which 4 crossings and 2.5 mm/mm2 are
left. The vessels below 15 um are single unbranched twigs (1.1 tips each, 0.2 mm long) that
carry half of the tissue of the field: they are what histology calls the arterioles and venules
of the second order (10.9 and 12.1 um), part of the bed.

**Why not the two other things the task allows.**
- *Joined to every capillary that crosses them* (the twig as a line of supply): tested in E8 on
  the real trees of three eyes. SD over mean of capillary speed stays 1.27 to 1.34 (points:
  1.33 to 1.42) and the way from artery to vein is cut short (pressure over the bed falls from
  19 to 6 mmHg, flow per capillary to a half), because arterial and venous twigs of the node
  table lie at any distance from each other.
- *Replaced by the model's own pathways*: no prototype has a generator of arterioles, and the
  engineering judge found that each prototype makes a whole network from a node table without
  the twigs under 12 um; so the twigs are not needed for a whole network, but nothing shows
  what would be gained by drawing others. The simpler option is taken.

## 5. Connections and flow

### 5.1 Places (new; untested in a prototype; E10)

Decided once per eye in `wiring.eye_plan`, over the whole finely meshed part of the retina, so
that nothing depends on a field.

1. **The lattice.** A square lattice of pitch `place_pitch` = 0.25 mm at absolute coordinates,
   turned by *lattice_angle*. Cell (i, j) is a feeding cell when i + j is even, else a draining
   cell. Its point is the cell centre displaced by up to 0.2 of the pitch (hash of the cell).
2. **Superficial and intermediate bed** use the same cells: a feeding cell has a feeding place
   in bed 1 and one in bed 2, 20 um apart in the plane (hash), a draining cell likewise. A place
   exists where its bed exists (g_b >= 0.5 and not void by 3.2).
3. **Deep bed.** Collecting venules by 5.2. Feeding places on a lattice of its own, pitch 0.20
   mm, every cell, none within 0.14 mm of a collecting venule (mesh: 0.12; units and growth:
   0.10).
4. A place is moved to the middle of the nearest capillary of its bed, within 0.06 mm, when the
   field is built; the junction made there has three vessels.

Why a lattice. E4 put the delivered beds of the three designs under one physics: SD over mean
of capillary speed 1.2 to 1.4 with 8 to 13 % of the capillary length below a tenth of the mean,
whatever the pattern. E10 on a synthetic honeycomb of 26 mm/mm2: places at random (16 + 11 per
mm2, as the prototypes have) 1.06; places that alternate on a jittered lattice 0.87 (8 + 8 per
mm2), 0.77 (15 + 15), 0.67 (32 + 32); one pressure gradient over the whole mesh, which is the
best an isotropic mesh can do, 0.53 with 6 % slow. Measured in people: 0.50 ± 0.056.
Why this pitch. The flow of one capillary is (flow per area) x (way of the blood in
capillaries) / (capillary length per area). The measured 19.9 pL/s needs a way of about 0.43 mm
at 46 uL/min; growth has 0.28 mm and 11 pL/s, units 0.36 mm and 19 pL/s. Fewer places make the
way longer and the flow less even (E10d: 0.68 at 0.18 mm, 0.81 at 0.25 mm, 0.90 at 0.30 mm, all
with 5 % slow once cross vessels are out). 0.25 mm is expected to give about 0.35 mm, 16 pL/s
and 0.8. It is the first thing work package 6 calibrates.

### 5.2 Pathways, ties and vessels between beds

**Pathways.** A pathway is (a) a maximal subtree of pathway vessels, named by the tissue site of
the first node with a site on its main course, or (b) a tie that hangs on a kept vessel, named
by its lattice cell. Each draws its kind once, by a hash of its name:

- arterial: "SI" (feeds the superficial bed and goes on to the intermediate) 0.79, "I" (dives
  straight to the intermediate) 0.21 (An 2020: 119 and 31 of 150 arterioles; Cabral 2022: 78 and
  22 %);
- venous, by the beds it drains: S 0.33, SI 0.25, SID 0.155, ID 0.18, I 0.05, D 0.025, SD 0.01
  (between An 2020 and Cabral 2022; the table of units);
- on the nerve head: S only.

**Ties**, in this order, each to the nearest piece in the plane within `tie_reach` = 0.30 mm; a
pathway vessel is preferred to a kept vessel when it is no more than 1.5 times as far; the tip
of a vessel counts 40 um nearer than it is.

1. Feeding cell. Let P be the arterial pathway that the nearest arterial piece belongs to (a new
   pathway of kind drawn for the cell if that piece is a kept vessel). If P is "SI": a
   *terminal arteriole* (role 2, lumen 8.4 um) from the vessel to the place of bed 1, and a
   *diving arteriole* (role 4, 10.9 um) that leaves the terminal arteriole 15 um before its end
   and runs to the place of bed 2. If P is "I": no feeding place in bed 1 in this cell; a diving
   arteriole from the vessel to the place of bed 2. Where bed 2 does not exist the diving
   arteriole is left out.
2. Draining cell. The place of bed 1 is tied by a *postcapillary venule* (role 3, 9.8 um) to the
   nearest venous pathway whose kind holds S, or kept vein. The place of bed 2 is tied by a
   *venule of the intermediate bed* (role 6, 12.1 um) to the trunk of a collecting venule that
   passes within 0.12 mm and whose pathway holds I, else to the nearest venous pathway whose
   kind holds I, or kept vein. If no pathway of the right kind is within reach the nearest of any
   kind is taken and its kind is widened (recorded in `meta["pathways"]`).
3. *Collecting venules.* Every venous pathway whose kind holds D, and every venous pathway with
   no such pathway within 0.45 mm (units' rule of cover), has one: it begins in bed 3 at a place
   within 0.26 mm of the tip of the pathway (hashed), at least 0.25 mm from the others (the
   higher priority stays), and rises as a trunk (role 7; 18.8 um, but no wider than the vessel
   it enters) to the nearest piece of its pathway.
4. *Converging venules* (role 8): in bed 3, the shortest ways through the mesh to the foot of a
   collecting venule from every junction within 0.18 mm along the mesh. A vessel on such a way
   through which at least 12 junctions drain has 12.1 um, one with at least 4 has 9.8 um, the
   others stay capillaries. No straight spoke is drawn (the panel named the stars of growth in
   every rating of its deep tiles); the venules are the curved ways of the mesh and taper by
   what they gather. Untested in a prototype and through the instrument; E10b: SD over mean of
   speed in a deep bed 0.90 with them (reach 0.15 mm), 1.10 without.
5. *Terminal arterioles of the deep bed* (role 5, 8.4 um): each feeding place of bed 3 is fed
   from the nearest feeding place of bed 2 (it leaves the diving arteriole 15 um above its end);
   where bed 2 does not exist, from the nearest feeding place of bed 1. Nothing else feeds the
   deep bed (An 2020, Cabral 2022, Bonnin 2024; units and growth have it, mesh in 75 % of the
   blood).
6. *Every tip.* A tip of a kept or pathway vessel in the field to which no tie hangs within
   30 um gets a tie of its own to the nearest place of its kind (units: 0 to 2 % of tips bare;
   mesh and growth 27 to 42 %).
7. No capillary links between the superficial and the intermediate bed and none between the
   intermediate and the deep bed in version 1: the sources give no count, the three designs
   differ by a factor of ten, and the simpler option is taken.

A tie runs straight in the plane with the warp of 3.2 step 10, at the depth of its bed except
for its first 20 um, over which it comes from the depth of the vessel; a vessel between beds
changes depth linearly over its course and is at most 60 degrees steep. Step 9 of 3.2 applies.

Lumens above are for an eye with *lumen* 6.5 um; they scale with the trait.

### 5.3 Lumens

- Capillaries (roles 9 to 12): *lumen* x clip(exp(0.13 z), 0.62, 1.45), z a normal number
  hashed from the `strand` (An 2020: SD 0.9 um). One lumen per vessel between two junctions.
- Vessels of roles 2 to 8: the values of 5.2, times a spread of exp(0.10 z) per vessel (An
  2020: SD 0.8 to 1.6 um for these orders).
- Kept and pathway vessels: the node table's.
- No lumen is a function of solved flow. E4 on the delivered networks: lumens set from the flow
  of one solve and not solved again (units) make speed look even in any of the three (SD over
  mean 0.68 to 0.93); the same lumens solved again give 1.4 to 1.5 in units; the rule solved
  until lumen and flow agree gives 1.5 to 2.1 and does not settle in 40 rounds; a rule that
  makes the cross-section follow the flow gives 2.5 to 3.8. E9: a lumen that works against
  uneven flow gives 1.3 to 1.4 and pressures of hundreds of mmHg.
- Why 6.5 um: with a cell-free layer of 0.9 um the measured 19.9 pL/s then runs at 1.15 mm/s
  of the red cells (measured 1.18 to 1.49). With 6.9 um it runs at 0.97, with 6.0 um at 1.43.

### 5.4 Flow

**Law.** Poiseuille in every piece with the in vivo viscosity of Pries and Secomb (plasma 1.2
cP; discharge haematocrit 0.42 in the trees, 0.36 in the beds), true three-dimensional length
(`hemo`, from growth).

**Per eye, in the plan.**
1. Demand per area rho(p): the demands of the tissue sites (`plexus.site_demand`) spread with a
   quartic kernel of 0.35 mm.
2. Each feeding cell asks for rho(its point) x 2 pitch^2; a cell whose tie failed hands its
   demand to the nearest feeding cell with a tie within two pitches. The demand of a cell
   enters at the root of its tie on the arterial tree (for an "I" cell: of its diving
   arteriole). Tissue outside the planned part of the retina keeps the demand of the node table.
3. All demands are scaled so that their sum over the eye is *blood_flow*.
4. The flow of every arterial segment of the node table is the sum of the demands that enter
   downstream of it. It replaces the scaled `flow` of the node table in the network (the node
   table is not changed).
5. The same on the venous side with the draining cells gives the nominal flow of every venous
   segment, and with it the pressure along the venous tree by Poiseuille from 18 mmHg at the
   disc. The arterial tree from 62 mmHg is computed the same way and reported, not imposed.

**Per field.** Unknown: the pressure at every node of roles 2 to 12 in the built region. Given:
the demand of 2 as an inflow at the root of every arterial tie; the pressure of the venous tree
at the root of every venous tie. One sparse direct solve. Nodes are put in the order of their
places rounded to 1 nm before the matrix is made. Nothing is removed for lack of flow.

**Why these conditions** (growth): every boundary condition is local, so the flow of a place
does not depend on the field (99.9 % of segments within 2 %; with the pressure held only where
the box cuts a vein, as in mesh, 45 %, and blood runs away from the disc on 11 to 16 % of the
drawn vein length).

**What is conserved.**
- At every node that is not on a venous vessel of the node table: inflow equals outflow to
  1e-9 of the throughput. That includes every arterial node of the node table, by rule 4 (no
  prototype has this: 6 to 50 % of the nodes where beds meet trees are out of balance).
- At the root of a venous tie the bed delivers what the solve gives, and the tree is labelled
  with the nominal flow. The two agree in sum, not tie by tie. `meta["flow"]` gives, per tile
  of 1 mm2, delivered over nominal. Exact balance on the veins would need the flow of the whole
  eye in one solve, which costs the independence of the field; the simpler option is taken.
- Over the eye: the arterial root carries *blood_flow*.

**The two known faults.**
- *Low speed* has three causes, and each is met separately. (1) The unit: networks give the
  mean over the lumen, measurements and the instrument's reference are of red cells: the format
  now names the conversion (factor 1.9 at 6.5 um). (2) The way of the blood in capillaries: set
  by the pitch of the places (5.1), target 19.9 pL/s per capillary within 25 %. (3) The lumen
  (5.3).
- *Uneven flow* is cured as far as E10 shows it can be, by the layout of the places and by
  taking out cross vessels, and bounded by targets F4 and F5 of section 7: SD over mean of
  capillary speed at most 0.90 in beds 1 and 2 and 0.95 in bed 3, and at most 6 % of the
  capillary length of a bed below a tenth of its mean speed (the prototypes under one physics:
  1.2 to 1.4 and 8 to 13 %; measured in people 0.50 and about 2 % of capillaries without red
  cells; an isotropic mesh cannot go below 0.53 and 6 %). All of it is untested on real trees
  in three beds; work package 6 is the test, and its fallback is named there.

## 6. Randomness, independence of the field, variation between eyes

### 6.1 Randomness fixed in the tissue (from growth)

- `seed_key(seed)`: the first 64-bit word of `numpy.random.SeedSequence(seed)`, so that seeds
  of any length are different eyes (the prototypes take the seed modulo 2^63 or 2^64).
- `hash_u64(key, stream, *keys)`: h = mix(key xor mix(stream)); for each integer key k: h =
  mix(h xor mix(k)); mix is the finaliser of splitmix64 (z += 0x9E3779B97F4A7C15; z = (z xor (z
  >> 30)) x 0xBF58476D1CE4E5B9; z = (z xor (z >> 27)) x 0x94D049BB133111EB; z xor (z >> 31)).
  `hash01` = (h >> 11) / 2^53. `hash_normal` = the inverse normal distribution function of
  hash01 clipped to [2^-53, 1 - 2^-53].
- Keys are identities of the tissue and nothing else: the indices of a lattice cell at absolute
  coordinates, a tissue site, the pair of cells of an edge, the 20 um cell of a crossing. Never
  a row number of the node table (growth keys feeding places and crossings by row: a
  renumbered table gives other draws) and never a floating-point number.
- Smooth fields are sums of 24 plane waves at absolute coordinates whose directions, lengths
  (log-uniform between the two given) and phases are hashes of (key, stream, wave number);
  evaluated element by element, not by a matrix product, so that a place gives the same number
  wherever it stands in an array.
- No generator of `numpy.random` is made or used.
- One stream number per use, in `tissue.STREAMS`, never reused.

### 6.2 Independence of the field

- Per eye and independent of any field by construction: traits, layers, outline, the cut,
  pathways and their kinds, places, ties, collecting venules, demands, tree flows and pressures.
- Per field: the meshes, their courses, lumens, the solve. Every rule has a reach: cells 0.36
  mm, radial capillaries 0.70 mm, ties 0.30 mm, converging venules 0.18 mm, cross vessels two
  vessels, the solve about 0.3 mm (the distance between draining places). The network is built
  on field + margin (0.4 mm) + halo (1.1 mm) and saved on field + margin.
- A network saved for a small field is, piece for piece, the part of the network of a larger
  field (1.2, rule 3).

### 6.3 Variation between eyes

From the engine: landmarks, the zone it keeps free, calibres, the demand of the macula. From
2.3: the pit and its floor, the critical thickness, the scale of the layers and of the nerve
fibre layer, capillary density overall and per bed, capillary lumen, the capillary-free zone,
total flow. From the tissue: every pattern. A local change (a region without capillaries of one
bed, a wider zone through *t_crit*) is asked for through the fields of 3.1 and through layer
parameters, and leaves the network in place outside its reach, which is what the engineering
judge found in mesh and not in growth; the zone can widen without the layers changing, as in
units.

## 7. Targets

Definitions are those of the anatomy judge (`judging/anatomy_code/`), to be ported as
`vnv/capillary_anatomy.py`. "Capillary": a vessel that is not of the node table with a lumen
under 10 um. "8 eyes": eight grown eyes of average calibre, 4 x 4 mm at (0.5, 0) unless said.
The last column says which prototype met the target by the judge's numbers; "none" marks what
the implementation has to do that nobody has shown. These are diagnostics, each with its
definition; there is no sum of them and none is to be made.

| # | Quantity, and how it is measured on the graph | Target | Tolerance for the mean of 8 eyes | Met by |
|---|---|---|---|---|
| A1 | Capillary length per area by bed label in a 1 x 1 mm window at (2, 0): projected centreline length over area | 21.0 / 26.9 / 23.6 / 21.7 mm/mm2 (Chan 2012) | ± 12 % each | growth (22.9 / 25.8 / 24.3 / 21.0) |
| A2 | The same by depth, in the layers of the layer file | same | ± 12 % each | units, growth |
| A3 | Mean area of enclosed loops from wall to wall, per bed, same window | 4,940 / 3,954 / 5,424 / 6,867 um2 (Chan 2012) | ± 25 % each | units; growth in three beds |
| A4 | How closed a mesh is: share of the window inside enclosed loops over what a closed mesh of that loop size gives | 1 | beds 1 to 3: at least 0.85; bed 0: at least 0.60 | beds 1 to 3: growth; bed 0: none (0.15 to 0.21) |
| A5 | Capillary lumen, length-weighted mean and SD within the window | 6.5; 0.9 um | ± 0.4; ± 0.3 | set by parameter |
| A6 | Share of junctions with four or more vessels; capillary length between junctions | three-way junctions; between 40 um (every projected loop closed) and 230 um (tracked segments) | at most 0.10; reported | mesh (0.07); units 0.52, growth 0.19 |
| A7 | Capillary length over chord between junctions | 1.31 ± 0.40 on chosen segments | at least 1.10 | units (1.12) |
| B1 | Superficial capillary length per area in a 45 um band outside the zone outline | 30.3 to 34.0 (Tam 2010) | 28 to 37 | all three (about 35) |
| B2 | Beds 1 and 2 together: first 200 um outside the outline over the plateau at 400 to 1000 um | 0.78 (Rosen 2019) | ± 0.08 | units (0.85) |
| B3 | Beds 1 and 2 together in the rings 300 to 400 and 400 to 800 um from the centre | 35; 46 (Pinhas 2014, one focus) | ± 20 % | units for the second (28.6; 45.5) |
| C1 | Depths at 1 mm temporal: the three highest maxima of the depth profile of all vessels not of the node table, blurred to 6.3 um | 67 / 115 / 157 um (Lavia 2020) | ± 12 um | units (67.6 / 113 / 149) |
| C2 | Separations there by label | 48 / 42 um | ± 8 um | mesh, units |
| C3 | Intermediate bed below 26 % and below 10 % of its plateau on the temporal-superior diagonal | about 6.0 and 8.2 mm | ± 0.8 mm | units, growth |
| C4 | Bed 0: spacing across the fibres on circles 0.25 to 1.0 mm beyond the disc edge | 30 to 42 um (Yu 2015) | inside | growth (31 to 33) |
| C5 | Bed 0: share of its length below the NFL/GCL border | 0 | at most 1 % | mesh (0.4 %) |
| C6 | Capillaries on the nerve head | present | more than 5 mm/mm2 | units |
| D1 | Zone area over at least 200 eyes that are not grown | 0.278 ± 0.101 mm2 (Linderman 2018) | mean ± 0.025; SD 0.08 to 0.12 | all three |
| D2 | Acircularity of the polygon through the innermost capillaries at 10 um; axis ratio; interquartile range of the long axis | 1.13 to 1.19; 1.19 ± 0.12; 47.6 degrees | 1.10 to 1.22; 1.12 to 1.24; 40 to 56 | units, growth |
| D3 | Deepest point of any vessel inside the declared outline | 0 | at most 3 um | none (20 to 37 um) |
| D4 | Inner retina at the innermost capillary, over eyes | 68 and 66 ± 9 um (Chui 2014) | mean 62 to 72 | by construction |
| D5 | Largest circle that fits the zone of each bed label | 515 / 522 / 740 um (Bonnin 2024, 10 eyes) | ± 120 um; weigh lightly | units (519 / 623 / 695) |
| E1 | Tips of kept and pathway vessels in the field with nothing attached | 0 | 0 | none exactly (units 0 to 2 %) |
| E2 | First bed that a vessel leaving the node table's arteries meets, superficial : intermediate : deep | 79 : 21 : 0 (An 2020) | ± 7 points | units, growth |
| E3 | Share of the inflow of bed 3 that does not come through role 5 | 0 where bed 2 exists | at most 1 % | units, growth |
| E4 | Collecting venules per mm2 of the ring 0.5 to 1.4 mm; their lumen | 3.5 to 4.3; 18.8 ± 4.0 um | 3 to 5; 15 to 21 | all three; mesh and growth |
| E5 | Venous pathways that carry blood of bed 3 | 35 to 39 % | 28 to 46 % | mesh (36 %) |
| E6 | Pathways per mm2: parts thinner than 20 um that leave a vessel of 20 um or more, with something attached; feeding, draining | 9 to 11.6; 10 to 11 | 7 to 13 | none (4.5 to 7.2) |
| F1 | Nodes not on a venous vessel of the node table out of balance by more than 1e-9 of their throughput | 0 | 0 | none (arterial tree nodes are out of balance in all) |
| F2 | Blood delivered to the veins over nominal, per tile of 1 mm2 | 1 | 0.9 to 1.1 | new |
| F3 | Flow per capillary within 0.75 mm of the fovea (mean per vessel between junctions); speed of red cells there | 19.9 pL/s; 1.18 to 1.49 mm/s | ± 25 %; 1.0 to 1.6 | flow: mesh, units; speed: none (0.54 to 0.99) |
| F4 | SD over mean of capillary speed per vessel between junctions, per bed | 0.50 ± 0.056 (Bedggood and Metha 2012) | at most 0.90 (beds 1, 2), 0.95 (bed 3) | none (0.87 to 1.16; 1.2 to 1.4 under one physics) |
| F5 | Share of the capillary length of a bed below a tenth of its mean speed | about 2 % of capillaries without red cells | at most 6 % | none (8 to 13 % under one physics) |
| F6 | Speed in bed 3 over that in beds 1 and 2 | 0.7 (Hwang 2023) | ± 0.15 | units (0.79) |
| F7 | Pressure from the roots of arterial ties to the roots of venous ties, flow-weighted | order of 5 to 15 mmHg; no measurement in man | reported, with the highest node pressure | none (20 to 27) |
| F8 | Ties on veins that give blood to the beds | 0 | at most 1 % | mesh; growth 1.6 %, units 3.8 % |
| G1 | 3 x 3 mm at the fovea: artery-vein crossings among kept vessels | 17.2 ± 8.4 marked (ROSE-O) | 10 to 28 | none (80; every design adds its own) |
| G2 | Same field: crossings between any two vessels of kinds 1 and 2 with lumens of 15 um or more | same | 10 to 28 | none |
| G3 | Kept arterioles and venules across the 1.2 mm circle | 9 pairs; 7 on OCTA | reported; expected 14 pairs: a declared miss | none |
| G4 | Pairs of an artery and a vein of the node table whose lumens overlap in space | 0 | 0 | none exactly (units 0 to 2 per field) |
| H1 | Capillary length inside the lumen of a kept or pathway vessel | 0 | 0 | none (29 to 56 mm in a 6 mm field) |
| H2 | Length of kept and pathway vessels whose wall is below z_inl_opl | 0 | 0 | none (6 to 18 % in a peripheral field) |
| I1 | Beside kept arteries of 20 to 70 um: superficial capillary length within 20 um of the wall over the plateau | near 0 | at most 0.10 | units (0.02 to 0.04) |
| I2 | The same arteries: width of the zone by the length that is missing; spread of it between the classes 20 to 30, 30 to 45, 45 to 70 um | 36 to 39 um a side (Tang 2021); none | 25 to 45; at most 8 um | units (25 to 30; flat) |
| I3 | Beside pathway vessels and beside veins under 15 um: distance at which the density reaches half of its plateau | 0 | at most 5 um | none for pathway vessels (no design has them) |
| J1 | Two fields of one eye: pieces of the smaller without the same piece in the larger; with another lumen; with a flow more than 1e-3 off | 0; 0; at most 0.1 % | as stated | growth (0; 4 pieces; 0.08 % at 10 %) |

## 8. Tests

Each is a function of a test file; "network" is `capillaries.network` on a grown eye of the
test fixtures (one eye, fields of 1.2 mm to keep the suite short) unless said.

**tissue** (`tests/test_retina_tissue.py`)
1. `hash_u64` of fixed keys equals pinned numbers (catches any change of the hash).
2. `seed_key` differs for seeds 1, 2^63 + 1, 2^64 + 1 and 10^30.
3. `lattice` and `square_lattice` of a box are the points of a larger box that fall in it,
   exactly.
4. `noise` of a point is the same number wherever the point stands in the array.
5. The module holds no call that makes a generator (`default_rng`, `RandomState`, `Generator`).

**layers** (`tests/test_retina_layers.py`)
6. Boundaries are in order at 10,000 random places of 20 eyes; all thicknesses positive.
7. The inner retina on `zone_radius` is *t_crit* to 1e-6 mm wherever the cap does not act, and
   `zone_radius` <= 0.93 `avascular_zone_radius` everywhere.
8. Sector means of 40 eyes are within 4 um of Najeeb's table in every ring sector of every
   layer (pinned from E7: largest today 3.8).
9. Traits of a seed are the same with the grown state and with `plexus.eye_anatomy(seed)`.
10. `plexus.run(seed)` and the node table are bit for bit the same before and after a
    `Layers` and a `network` of that seed; the state of the engine's generator is unchanged.
11. An unknown parameter name, a string for a number and a list of another length raise
    `ValueError`.

**hemo** (`tests/test_retina_hemo.py`)
12. A ladder of known conductances gives the pressures of the closed form.
13. Relative viscosity at 6 um and haematocrit 0.45 is 10.0 within 0.1 (Secomb and Pries).
14. A component without a fixed node is returned as not solved, not as a wrong number.

**beds** (`tests/test_retina_beds.py`)
15. `plexus_mesh` on a uniform density: length per area is 1.945 sqrt(n) within 3 %; every
    junction has three edges away from the border of the box.
16. The mesh of a box is the part of the mesh of a box 1 mm larger: same edges by their pair of
    cells, same junction places to 1e-9 mm.
17. No edge has a point in a void; edges between a void and a non-void cell are flagged.
18. With two rows of `always` points along a circle, the flagged ring is one closed chain on
    that circle within 2 um.
19. `radial_bed`: no two capillaries of a sheet nearer than their gap side by side; none
    present where `present` is false.

**wiring** (`tests/test_retina_wiring.py`)
20. Every segment of the node table is either kept or pathway by its flow; the cut does not
    depend on the calibre trait (same flags with `eye_caliber` 0.9 and 1.1).
21. Feeding and draining cells alternate; every existing place has a tie or is listed as
    dropped; no tie is longer than `tie_reach`.
22. Over 20 eyes the share of arterial pathways of kind "I" is 0.21 ± 0.03 and the venous kinds
    have their shares within 0.03.
23. Arterial tree flow: at every arterial node of the node table, flow in equals the flows of
    the children plus the demands that enter there, to 1e-12; the root carries *blood_flow*.
24. The plan of an eye is the same object whatever field is asked for afterwards.
25. A node table with its rows in another order gives the same plan (pathway names, kinds,
    crossings).

**capillaries** (`tests/test_retina_capillaries.py`)
26. `validate` passes: ids valid, no piece of no length, no piece twice, no node unused, dtypes
    and roles as in 1.3, `kind` and `bed` as their definitions.
27. Pieces of roles 0 and 1 lie on the segments of the node table (within 1e-9 mm) with its
    radii, and cover all of their length inside field and margin.
28. No node with one vessel inside field and margin except roots and tips of the node table;
    no tip without a tie (E1).
29. Every piece that is not of the node table is joined to a drawn artery and to a drawn vein.
30. F1 on the test field; every piece has a finite flow; blood runs down the pressures.
31. No piece of roles 9 to 12 inside the ring polygon; the ring is one closed chain; D3.
32. H1, H2 and G4 on the test field, as counts that must be 0.
33. Every node of bed b lies between the boundaries that 2.2 names for it.
34. No junction of roles 2 to 12 has more than three vessels, but for a listed set of places.
35. Twice in one process and in two processes with different hash seeds: identical bytes.
36. A field of 1.2 mm against a field of 2.4 mm of the same eye: J1.
37. With `NPY_DISABLE_CPU_FEATURES` set to drop AVX-512: the same rows, values within the
    tolerances of 1.2 (the test that units fails).
38. A pinned network: the hash of the rounded tables of one small field (to catch a change of
    scipy's triangulation or solver).
39. A field outside the fine part of the retina raises `ValueError`.
40. A density field with a hole of 0.3 mm in bed 3 only: beds 1 and 2 unchanged piece for
    piece; bed 3 unchanged from 0.4 mm outside the hole.
41. `flow=False` gives the same geometry and lumens as `flow=True`.

**targets** (`tests/test_vnv_capillary_anatomy.py`)
42. Each measuring function of section 7 on a synthetic network with a known answer (a
    honeycomb of known length per area and loop area; a ladder of known speeds).
43. The functions reproduce the anatomy judge's numbers on one network of each prototype kept
    as test data (outside the package if it is large).

## 9. Work packages

Order: 0 to 3 at once; then 4, 5, 8 and 10 at once; then 6; then 7; then 9; then 11; then 12.

| # | Package | Files | In, out | Tests | Can run beside |
|---|---|---|---|---|---|
| 0 | Engine interface | `retina/plexus.py`, `retina/__init__.py`, `tests/test_retina_engine.py`, `docs/model.md` | adds `site_demand`, `on_nerve_head`, `eye_anatomy`; documents them; no eye changes | existing engine tests; three new ones; `eye_anatomy(seed)` equals `run(seed)["anat"]` for 20 seeds | 1, 2, 3 |
| 1 | `tissue.py` | `retina/tissue.py`, `tests/test_retina_tissue.py` | start from growth's `tissue.py` (119 lines); replace its three uses of `default_rng` by hashes; add `seed_key`, `square_lattice` | 1 to 5 | 0, 2, 3 |
| 2 | `hemo.py` | `retina/hemo.py`, `tests/test_retina_hemo.py` | growth's `hemo.py` nearly as it is (98 lines) | 12 to 14 | 0, 1, 3 |
| 3 | Format | `retina/interchange.py`, `tests/test_retina_interchange.py` | `save`, `load`, `validate`, `layer_grid` of 1.3; round trip | 26 on hand-made tables; round trip bit for bit | 0, 1, 2 |
| 4 | Layers | `retina/layers.py`, `tests/test_retina_layers.py` | section 2: units' closed forms as a class with a checked parameter dictionary; fibre axis of growth | 6 to 11 | 5, 8, 10 |
| 5 | Bed generators | `retina/beds.py`, `tests/test_retina_beds.py` | 3.1 and 3.6 as pure functions of fields; start from growth's `foam`, `hard_core`, `keep_apart`, `radial_capillaries` | 15 to 19 | 4, 8, 10 |
| 6 | **Wiring experiment (a gate)** | a script and a note under `docs/vnv/` or the scratchpad; no package code beyond 1, 2, 5 | on three grown eyes: beds 1 to 3 from 5 with fields from 4, places of 5.1, ties as straight vessels, one solve. Report F3, F4, F5 per bed for pitches 0.18, 0.25, 0.30 and with and without step 7 of 3.2, and the loop areas and closedness after step 7 | passes if F4 and F5 hold at a pitch at which F3 holds. If not: take the places of growth (arterial nodes that carry tissue, thinned to 0.11 mm with tips first; venous ones no nearer than 0.108 mm to a feeding place), keep everything else, and write into the documentation that flow is as uneven as in the prototypes | after 1, 2, 4, 5 |
| 7 | The plan of an eye | `retina/wiring.py`, `tests/test_retina_wiring.py` | section 4 and 5.1, 5.2, 5.4 "per eye" | 20 to 25 | 8 |
| 8 | Drawn vessels in depth | part of `retina/capillaries.py` (`drawn_vessels(...)`), tests 27, G4, H2 | 3.4: pieces, depth, crossings, limits | 27, 32 (G4, H2) | 4, 5, 7, 10 |
| 9 | One field | `retina/capillaries.py`, `tests/test_retina_capillaries.py` | 3.2, 5.2 in the field, 5.3, 5.4 "per field", tables and meta | 26 to 41 | 10 |
| 10 | Targets | `vnv/capillary_anatomy.py`, `tests/test_vnv_capillary_anatomy.py` | section 7 as functions on (nodes, segments, meta, layer grid); a port of the anatomy judge's code with its self-tests | 42, 43 | 4 to 9 |
| 11 | Calibration and report | a command `vnv_capillary_report` in `vnv/`, a section of `docs/validation.md` | 8 grown eyes and 200 that are not grown: the table of section 7 with tolerances; calibrates only the parameters named as calibrated (`length_*`, `cross_score`, `place_pitch`, `free_zone`, *nfl_scale* spread) and says so | the report runs; no target is made a test threshold beyond the invariants | - |
| 12 | Into the simulation, documentation | `components/` (an observer option that writes networks of listed fields), `model_spec.yaml`, `setup.py`, `MANIFEST.in`, `docs/model.md`, `CLAUDE.md`, `README.rst` | configuration defaults generated from the two dictionaries; counts of tests and parameters in the documents | `tests/test_packaging.py`; a `simulate run` with one field | - |

Sizes to expect, from the prototypes: 1 and 2 about 250 lines together; 4 about 350; 5 about
500; 7 about 500; 8 about 250; 9 about 900; 10 about 1,500 with its tests. Cost of a field:
three planar beds over 37 mm2 take 1.5 s in growth; without its remodelling a 3 mm field should
take 3 to 5 s and under 500 MB, a 12 mm field under 1 GB.

## 10. Open risks, and questions for the owner

### Risks

1. **The lattice of places is the centre of the flow design and no prototype has it.** It was
   tested on a synthetic single bed with ideal ties (E10). On real trees, in three beds, with
   ties of real length and voids, it may do less. Work package 6 is the gate and names the
   fallback.
2. **Even at its best the flow stays more uneven than measured** (expected 0.8 against 0.50),
   and the instrument dims slow capillaries. An isotropic mesh cannot go below 0.53. If the
   pictures still show gaps, the next step is a mesh whose cells are long along the way of the
   blood (the direction field of 3.1 exists for it), not a lumen rule.
3. **The rule for cross vessels in its local form is untested**, and its effect on loop areas
   and closedness is unknown (A3, A4).
4. **The look.** The panel names "regular polygons" for every simulated bed, the stand-in's
   even honeycomb worst. A honeycomb of hard-core cells is regular; what works against it here
   (density noise, removed cross vessels, stretch, courses) is set by assumption. No panel has
   seen any of it, nor the converging venules, nor one deep bed alone.
5. **Nerve fibre layer bed as a closed mesh** (A4, bed 0): no design has one; the joins of 3.6
   are a guess from one loop area.
6. **The superficial bed by label is 10 um shallow in all three designs** (57 to 58 against
   67); by the source's method units is on target. If slabs are cut at fixed offsets this
   matters.
7. **The pit of units** varies too little in slope, and its zone depends on the critical
   thickness more than measured (2.4).
8. **Limits in depth of drawn vessels** (3.4, rule 5) are new; in the periphery, where the
   inner retina is thinner than two wide vessels, the upper one will lie above the ILM of the
   layer model.
9. **Rows.** Kept vessels in pieces of 12 um and capillaries in pieces of 10 um give about
   170,000 pieces for a 3 mm field (units) and more than a million at 12 mm.
10. **Determinism across versions of scipy** (Delaunay, SuperLU) was not tried by anyone; test
    38 is there to catch it, not to prevent it.
11. **The engine has moved under the prototypes once already** (3 December). Only public
    functions are used; work package 0 has to be merged before 4.
12. **Veins are labelled with a nominal flow** that the beds deliver only in sum (F2).
13. **Fields on the nerve head and in the far periphery**: bed 0 only on the nerve head; no
    field outside the fine part of the retina.
14. **The evidence itself.** Eight eyes per design; raters that are AI models; two of the three
    judges did not look through an instrument; the experiments of this session are on two or
    three eyes and on synthetic beds. The anatomy numbers quoted for a part hold for the design
    it comes from, not for the combination specified here.
15. **Counts that stay wrong**: 14 pairs of kept vessels across the 1.2 mm circle against 9
    (G3); the calibre hierarchy of the node table (smooth tubes of few calibres, named by all
    raters) is the engine's and is not touched here.

### Questions that only the owner can answer

1. **The cut for thin twigs.** 15 um meets the crossings graders mark, the length of wide
   vessel and the pathways; 20 um would meet the 9 pairs round the fovea instead and leave 4
   crossings. Is 15 um the right trade, and may the labels of "large vessels" exclude pathway
   vessels?
2. **What is the flow for?** For pre-training on segmentation, artery/vein, zone and bed labels
   only the brightness of capillaries depends on it. If uneven flow keeps dimming capillaries
   in the pictures, should the instrument be given the solved speed as it is (physically
   consistent, patchy) or a compressed one (even, no longer the flow of the network)? This
   specification delivers the first and labels it.
3. **May the geometry go first and the flow later** (`flow=False`), if the gate of work package
   6 fails or takes long?
4. **What a "deep slab" is.** The panel's deep tiles held the intermediate and the deep bed;
   by the presets' own depth rules the intermediate bed lies in the superficial slab of Topcon
   and Zeiss. Which labels and slabs should the dataset carry: beds, device slabs, or both?
5. **The lumen.** 6.5 um is chosen for the speed of red cells; histology has 6.9 to 8.3, and
   Chan's area fractions are met only with 8.3. Is the living lumen the right one for the
   images?
6. **Three additions to the engine's public interface** (work package 0) and their place in
   `CLAUDE.md` and `docs/model.md`: agreed?
7. **A cut on flow changes what "drawn" means** in the 3D network while the node table and the
   fundus validation stay as they are. Is one eye with two readings of its thin twigs
   acceptable in the documentation?
8. **The next panel**: one tile per simulated eye, slabs cut by depth with the network's layer
   file, the deep bed alone beside the deep complex, a rendering at full signal beside the one
   with speeds, the same for the control. Human graders, or AI raters again?
9. **Variation not modelled**: age, sex, axial length, left eyes, fellow eyes. Needed for the
   first dataset?
10. **The ROSE-O counts** (17.2 crossings, 80.5 bifurcations, 4.4 mm/mm2) are used here as
    targets: numbers measured on ROSE, to be published with a citation.
