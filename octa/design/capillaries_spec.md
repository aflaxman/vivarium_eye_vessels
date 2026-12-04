# Capillary beds and the depth of every vessel: the specification

Version 2, 3 December 2026. It says what is to be built in `vivarium_eye_vessels`, in a form
that can be implemented without the designs at hand.

**How this version came about.** Version 1 (kept unchanged beside this file as
`capillaries_spec_v1.md`) was written from three designs ("mesh", "units", "growth"), the
reports of the anatomy judge and of the engineering judge, a blind panel, and ten experiments.
An independent reader then tried to break it and reported 32 faults
(`judging/spec_attack.md`). All 32 were checked by running or reading what they cite, and all
32 are real. For one (31) part of the size that was reported is the luck of one eye's hashes.
Of the remedies that the reader proposed, one was run and refuted (22) and three were run and
replaced by another cure (14, 20, 21). The cure of fault 6 costs one target, which the chosen
generator cannot meet and which is declared as missed, not loosened (C3: the far end of the
intermediate bed). Six more faults were found while answering (N1 to N6 of the answers). Every
fault and what was changed for it is in `judging/spec_answers.md`; the experiments made for
the answers (X2 to X10, W1) are in the running log `judging/spec_answers_log.md`, with scripts
and numbers in `judging/answer_work/`.

Evidence, all under
`/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/judging/`:
`anatomy.md` (one code on all three designs, 8 eyes), `engineering.md` (the prototypes on unseen
eyes), `panel.md` (the panel, scored), `spec_log.md` (the experiments E1 to E11 of version 1,
scripts in `spec_work/`), `spec_attack.md` with `spec_attack_log.md` (the attack, scripts in
`attack_work/`), `spec_answers.md` with `spec_answers_log.md` (this version).

Three kinds of statement are kept apart throughout:
- **from a prototype**: a design built it and a judge measured it;
- **from the rig**: no prototype has it, but the rule was run in a test rig (the reader's
  `attack_work/speclib.py`, a literal reading of sections 2 and 3 built from byte copies of
  units' layers and growth's generator, and `answer_work/rig2.py`, the same with the remedies).
  A rig number is of the rig: single beds, straight capillaries, ideal ties unless said;
- **untested**: nobody has run it. Each such item says so.

Words used throughout. **Node table**: the table of drawn arterioles and venules that the
package makes today; it is not changed. **Network**: the new three-dimensional structure of one
field of one eye. **Bed**: one of four capillary beds: of the nerve fibre layer (0), superficial
(1), intermediate (2), deep (3). **Kept vessel**: a row of the node table at or above the cut of
section 4. **Pathway vessel**: a row of the node table below it. **Piece**: a part of at most
12 um of a segment of the node table (3.4), or of at most 10 um of any other vessel.
**Tip**: a node of the node table that has a parent and no child. **Place**: a junction of a
bed where blood enters it (feeding) or leaves it (draining). **Tie**: the vessel between a
place and the trees. **Root**: the point of a segment of the node table where a tie hangs.
**Strand**: the vessel between two junctions. **Outline of the ring**: the closed line on
which the terminal ring of capillaries about the fovea is laid (2.4).

Lengths are mm unless um is written; depths are below the inner limiting membrane (ILM) of the
layer model at the same (x, y); the frame is the engine's (fovea at the origin, disc at
positive x, +y superior). `smoothstep(t)` = 3t^2 - 2t^3 on t clipped to 0..1.

## 0. The decisions, each with its source and its evidence

| # | Decision | Taken from | Evidence that decided |
|---|---|---|---|
| D1 | Code base, tissue-fixed hashing, flow solver, boundary conditions of the flow | growth | Engineering judge: flow of a place the same in every field for 99.9 % of segments to 2 % (mesh 45 %, units 66 %), balanced at every junction, typed and staged code; units gives another network on another numpy code path |
| D2 | Contract of the bed generator: fields in (density, direction, where the bed is absent), rules of bounded reach, no flow in the geometry | mesh | Engineering judge: the only prototype in which a lesion stays local (every segment in place from 0.3 mm outside a dropout) and one bed can be changed alone |
| D3 | Pattern inside that contract: honeycomb between hard-core cells at absolute lattice places | growth | Anatomy judge: nearest length per area in every bed at 2 mm nasal, loop areas within a fifth, most closed meshes (0.88 to 0.91). E4: under one physics no pattern is more even than another. Rig (attack, F1): made over asked 0.99 to 1.02 from 11 to 44 mm/mm2, closed down to 5 mm/mm2 |
| D4 | No remodelling by solved flow. Cross vessels go by a rule without flow, one threshold per bed | idea of mesh; form untested in a prototype | Engineering judge: remodelling is 79 % of growth's time and makes a lesion non-local. E4: growth's remodelled beds are as uneven as the others (1.2). E10c: on a synthetic bed the rule without flow lowers the slow share from 6 to 4 to 5 % |
| D5 | Layer model, traits of the layers; the outer boundaries that an instrument reads, and the inner surface raised over wide vessels, added in version 2 | units; the outer boundaries from the instrument prototype's own list, with shares that are assumed | E7: nearest to Najeeb 2022 (rms 1.56 um over 40 sector means; mesh 1.89, growth 2.72). Anatomy judge: bed depths by the source's own method 67.6 / 113 / 149 against 67 / 115 / 157. Rig (X8): with a surface of its own for what a device fits, each preset's rule puts the deep bed in its deep slab (99.9 to 100 % between 1 and 3 mm); with Bruch's membrane in its place 40 % |
| D6 | Avascular zone: the contour on which the inner retina has the critical thickness of the eye, inside the engine's zone and inside every drawn vessel; its label is the polygon through the terminal ring | contour: units; ring: growth, with its two rows laid by arc length on a smoothed outline (version 2); label rule from the engineering judge | Anatomy judge: zone of the graph over declared outline 0.995, acircularity 1.13, areas of 300 eyes 0.271 ± 0.108 against 0.278 ± 0.101. Rig (X6, X9b): at the cap of version 1 a drawn vessel lies up to 29 um inside the ring in one eye of 24, and growth's rule for the rows leaves the ring open in 1 eye of 8; as specified now the ring is one closed chain in 8 of 8 and no drawn wall comes nearer than 30 um |
| D7 | Capillary-free zone beside kept arteries only, made with empty cells of the generator; none beside veins | where it is and how wide: units; the way of making it: new | Anatomy judge: units has 2 to 4 % of the plateau density within 20 um of the wall (growth 32 to 63 %). Rig (attack B1, 8 eyes): beside kept arteries 0.04 / 0.01 / 0.03 of the plateau within 20 um and a width of 35 / 39 / 42 um for three classes of calibre; the same sleeves beside veins made a zone that is not there and cut the bed into 33 parts per field |
| D8 | Depth of drawn vessels and their crossings, drawn vessels cut into pieces of 12 um | units | Both judges: 0 to 2 crossings per field with overlapping lumens (mesh 18 to 75, growth 4 to 32); artery on top 0.73 / 0.64 against 0.74 / 0.60 |
| D9 | The drawn twigs below 15 um (by flow) are pathway vessels of the superficial bed: course and lumen kept, no capillary-free zone | new (the task allows it); no prototype | E5 on eight eyes of average calibre: 20.5 ± 3.8 artery-vein crossings among kept vessels (marked on real images: 17.2 ± 8.4; all twigs: 76), 4.2 mm/mm2 of kept vessel (drawn wide on real labels: 4.4), 8.4 + 8.5 pathways per mm2 (9 to 11.6, 10 to 11) |
| D10 | Beds meet the trees at places that alternate on a tissue-fixed lattice. A place is a junction of its bed. Every cell first takes a free tip of a drawn vessel; a tip that no cell took dives straight to the intermediate bed | ties and "every drawn tip is tied": units; the lattice: new (E10); tips first and the take-over: new (version 2) | E4, E8, E9: no pattern, no lumen rule and no joining along the twigs makes flow even (SD over mean 1.1 to 1.5). E10: alternating places 0.77 to 0.87, places at random 1.06. Rig (X4, 4 eyes): places on junctions 0.86 to 0.92, on the middle of a capillary 1.01 to 1.03. Rig (W1, 4 eyes): tips bare after the lattice 27 to 29 % (as written in version 1: 59 to 63 %), extra straight vessels 1.8 to 2.1 per mm2 (4.5), share of pathways that meet the intermediate bed first 16 to 19 % (measured 21 %) |
| D11 | Bed of the nerve fibre layer: capillaries traced along the fibres in sheets, joined to their neighbours; kept inside its layer; onto the nerve head, where it has places of its own | growth; the nerve head from units; the limits in depth from mesh; places on the nerve head: new, untested | Anatomy judge: spacing 31 to 33 um against 30 to 42 (units 39 to 48, mesh 35 to 47), 22.9 mm/mm2 at 2 mm nasal against 21.0 (mesh 9.0); only units has capillaries on the nerve head; only mesh keeps the bed in its layer (0.4 % below; growth 9.6 %) |
| D12 | Deep bed: one feeding place under each diving arteriole; collecting venules where pathways drain it; arterioles and venules inside the bed are ways of the mesh itself, wider by what they carry | counts: units and growth; widening by what is gathered: mesh; the feeding side: new (version 2) | Anatomy judge: 3.6 to 4.1 collecting venules per mm2 against 3.5 to 4.3. Panel: growth's stars with straight spokes named by all raters. E10b: converging venules along the mesh 0.85 to 0.90 against 1.10. Rig (X2): the 25 straight terminal arterioles per mm2 of version 1 give 0.91; one place per feeding cell with arterioles along the mesh 0.90 to 0.92 and no straight vessel |
| D13 | No lumen follows solved flow. A lumen follows from what a vessel is | against units and growth | E4: lumens set from flow and not solved again make any of the three networks look even (0.68 to 0.93); solved again, units has 1.4 to 1.5; solved until flow and lumen agree 1.5 to 3.8. E9: the opposite sign fails too. E11: the lumen a tie needs for the blood it carries |
| D14 | Courses of capillaries: smooth curves through the junctions, swung and warped by tissue-fixed waves, pieces of 10 um; swing and warp calibrated on the measured length over chord | units | Anatomy judge: length over chord 1.12 in units (mesh 1.09, growth 1.06; measured 1.31 on chosen segments). Rig (X7): on this mesh units' values give 1.05, a swing of 0.10 and a warp of 7 um give 1.11 |
| D15 | Exchange format version 1: slabs by depth with a layer file, `role`, `strand`, `pathway`, node `pressure`, `tree_node`, one definition of `kind` and `bed` | proposals of all three, listed in 1.3 | All three ask for the first four; the engineering judge asks for the definitions |

Where a row names two designs, the parts are separate things and each is taken whole; nothing
is an average of two designs.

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

## 2. The layer model (from units)

### 2.1 Thicknesses

For a point (x, y): r = hypot(x, y), theta = atan2(y, x) (0 is nasal). R_e(theta) =
`plexus.avascular_zone_radius(anat, theta)`; R_0 = `engine_params["faz_radius"]` (0.42).
Traits in *italics* are those of 2.3.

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

- **Outer retina** (`outer`: OPL/ONL border to Bruch's membrane), um:
  150 - 22 (1 - exp(-(r / 3)^2)) + (*outer_centre* - 150) exp(-(r / (0.62 sigma))^1.6).
- **Inside the outer retina** (new in version 2; an instrument reads these, the beds do not).
  E(r) = 80 + 9 exp(-(r / 0.5)^2) um is the distance from the external limiting membrane to
  Bruch's membrane (Najeeb 2022: the total less the sum of the layers of the same table is 89 um
  in the centre, 81 in the inner ring, 79 in the outer ring). With N = `outer` - E, the outer
  nuclear layer with Henle's fibres:
  z_hfl_onl = z_opl_onl + 0.36 N; z_elm = z_opl_onl + N; z_ez = z_elm + 0.31 E; z_rpe = z_bm -
  0.25 E; z_bm = z_opl_onl + `outer`.
  The three shares are the proportions of the instrument prototype's flat layers (25 of 69,
  25 of 80, 20 of 80 um) and are **assumed**: no table of these sublayers was verified. The
  last one decides where the Zeiss slab rule cuts (7, target K1; question 4).
- **Boundaries** of the inner layers are the running sums from the ILM; `inner` = `z_opl_onl`.
- **Direction of the nerve fibres** (from growth, whose bed of the nerve fibre layer uses it):
  with p = (x, y) - c, q = (x, y) - (-8, 0), w = 1 - smoothstep((x - (c_x - 2)) / 3):
  e = p / |p|^2 - w q / |q|^2 - 0.08 (x, y) / r^2; the axis is atan2(e_y, e_x): field lines of a
  source at the disc and a sink far along the raphe, pushed round the fovea, radial nasal of the
  disc.

Sources of the constants: fitted by the units designer to Najeeb 2022 (sector means of eyes
under 30), Gabriele 2007 (ring at 1.7 mm), Jia 2017 (48 um on the arcades at 5 to 5.5 mm), Lavia
2020 (separations out to 8 mm), Chui 2014 (66 to 68 um at the edge of the zone). Checked in E7:
rms error 1.56 um over the 40 ring sectors of five layers, largest 3.8 um (nfl, inner nasal).

### 2.2 Where each bed is, how much of it, and how deep

Three things are said of a bed at a place p, by three methods of `Layers`, and they are kept
apart because version 1 mixed them (attack, faults 6, 9 and 11):

- `bed_present(b, p)`: whether the bed is there at all. It says where a bed **ends**: at a
  closed line about the fovea, at the nerve head, and nowhere else. It is never a condition on
  how thick the retina is at p.
- `bed_length(b, p)`: the target length of vessel per area, L_b(p), by a formula that has a
  value at **every** place, present or not, so that an empty cell beside a bed knows how large
  to be (3.2, step 1).
- `bed_depth(b, p)`.

F(r) = smoothstep((r - 0.9) / 0.6): 0 on the foveal slope, 1 where its rules no longer apply.
`inner_um` is the inner retina in um. n_0, n_1, n_2 are smooth tissue-fixed noises of unit
variance (wavelengths 0.06 to 0.25 mm). d_c is the distance from the disc centre in disc radii.

| Bed | Present where | L_b: target length per area (mm/mm2) | Depth |
|---|---|---|---|
| nerve fibre layer (0) | d_c > 0.55; r > `zone_radius(theta)`; and the sheet in question is there: sheet 0 from an nfl of 17.9 um (Jia 2017), sheet 1 from 62 um, sheet 2 from 125 um | all sheets together 30 (1 - exp(-(nfl_um - 17.9) / 24)), 0 below 17.9 um; divided equally among the sheets present | with s_1 = smoothstep((nfl_um - 57) / 10) and s_2 = smoothstep((nfl_um - 120) / 10), as shares of the layer: sheet 0 at 0.62 - 0.24 s_1 - 0.11 s_2, sheet 1 at 0.78 - 0.23 s_2, sheet 2 at 0.83; never above 10 um under the ILM nor below 4 um above the NFL/GCL border |
| superficial (1) | d_c > 1.0; outside the outline R_w of 2.4 (in a grown eye: outside the outline of the ring) | L_1 fall_1(r) sqrt(g_1) | level = clip(0.15 + 0.75 smoothstep((gcl_um - 15) / 25) + 0.18 n_0, 0.1, 1.05); sheet = z_nfl_gcl + level gcl; w = max(smoothstep((inner_um - *t_crit*) / 45), F); depth = (1 - w) one + w sheet |
| intermediate (2) | d_c > 1.0; r > `zone_radius(theta, 20)` | L_2 exp(-(e / 0.685)^2.2) sqrt(g_2), e = hypot(x / a_x, y / a_y) with a_x = 7.9 mm temporal of the fovea (x < 0) and 10 mm nasal, a_y = 8.5 mm superior (y > 0) and 7.0 mm inferior | z = z_ipl_inl + (1.5 + 5 n_1) um, held between z_gcl_ipl + 0.6 ipl and z_ipl_inl + 0.45 inl; w = max(smoothstep((inner_um - *t_crit* - 20) / 30), F); depth = (1 - w)(one - 2 um) + w z |
| deep (3) | d_c > 1.0; r > `zone_radius(theta, 32)` | L_3 fall_3(r) sqrt(g_3) | z_inl_opl + (-1 + 2 n_2) um |

- `zone_radius(theta, extra)` is the radius, found by bisection on [0, 1.2] to 1e-9, at which
  `inner_um` = *t_crit* + extra in the direction theta: a closed line about the fovea. Only for
  extra = 0 is it capped (2.4). Beds 2 and 3 are present **everywhere outside their line**, also
  where the retina far from the fovea is thinner than *t_crit* + 20 or + 32 um (the inner retina
  of the model is 98 um at 6 mm and 80 um at 8 mm temporal; read at every place, as version 1
  wrote it, the condition took the deep bed away from 54 % of the fine retina beyond 1.5 mm).
- `one` = (z_ipl_inl + z_inl_opl) / 2: at the edge of the zone there is one sheet, in the middle
  of the inner nuclear layer, and the superficial and the intermediate bed converge on it.
- **The fill-in.** g_b = least + (1 - least) smoothstep((inner_um - *t_crit* - start) / span),
  then g_b + (1 - g_b) F, with (least, span, start) = `rise_svp` (0.15, 45, 0), `rise_icp` (0.4,
  40, 20), `rise_dcp` (0.4, 40, 32). g_b is the share of the **cells** of a bed that exist near
  its inner edge (units: "the share of the points"), so the cells per area carry g_b and the
  length carries its square root, as the table has it. Version 1 put g_b on the length (0.08
  of the plateau at the ring where units has 0.28) and missed B2 with 0.67. From the rig (X9, 8
  eyes, no sleeves): units' constants (0.08, 60), (0.3, 50) give B2 = 0.73 ± 0.09; the values
  above give 0.79 ± 0.09 (target 0.78 ± 0.08), B1 = 30.6 ± 0.8 and B3 = 28 and 53. They are
  start values: `rise_*` are calibrated on B2 and B3 in work package 11.
- fall_1: 1 to 2.5 mm, 0.77 at 4, 0.50 at 8, 0.36 at 10, 0.30 from 13 mm; fall_3: 1 to 2.5 mm,
  0.88 at 4.5, 0.79 at 8, 0.66 at 10, 0.60 from 13 mm; linear between (Lavia 2020,
  Torres-Villaros 2026).
- L_1, L_2, L_3 are the parameters `length_svp`, `length_icp`, `length_dcp`. They are inputs of
  the generator, calibrated in work package 11 so that the 8-eye mean at 2 mm nasal is 26.9,
  23.6 and 21.7 (Chan 2012); start from 28.0, 26.0, 22.5, with which growth measures 25.8, 24.3,
  21.0. Two things that the calibration has to absorb are known from the rig: the sleeves of
  kept arteries take 13 to 24 % of the superficial bed of a field (X5), and the courses of 3.2,
  step 9, add about a tenth to every length (X7). Every L_b is multiplied by the traits
  *density* and *density_bed*.
- **Where a bed is too thin to be a mesh it ends.** `least_length` = 5 mm/mm2: a bed of the
  planar generator (1, 2, 3) is built where it is present and L_b >= `least_length`
  (`fields.target_length` is L_b there and 0 elsewhere; for bed 0, whose generator has no such
  limit, it is L_0 wherever the bed is present). From the rig (attack F1; X5): the generator
  makes a closed mesh with all junctions three-way from 5 mm/mm2 up and a broken one at 3.7.
  Version 1 built down to 1.5 mm/mm2 and cut the intermediate bed at e = 0.93, where its
  target is 3.7. Within the fine part of the retina only the intermediate bed reaches the
  least length: it ends at e = 0.86, 6.8 mm temporal and 7.0 mm on the temporal-superior
  diagonal. **This misses target C3** (below a tenth of the plateau at 8.2 ± 0.8 mm) by about
  0.4 mm: the generator of 3.1 cannot draw a bed of 2.4 to 5 mm/mm2, which in tissue is no
  mesh but single capillaries between the two neighbouring beds (risk 18).
- On the nerve head (d_c <= 1.0) there is no bed but bed 0, which reaches in to d_c = 0.55;
  inside that, in the cup, there is none. Version 1 had 0.98 disc radii for bed 1 and none
  stated for beds 2 and 3; units has 0.98 and 1.0.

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
| 2 | `pit_floor` (um) | clip(8 - 8 size + 4 z, 0, 40), size = (ln(`anat["eye"]["faz_radius"]` / R_0) + 0.085 z_0) / hypot(`engine_params["faz_radius_sd"]`, 0.085), z_0 the normal number of trait 0 | central thickness against zone (Shiihara 2018) |
| 3 | `outer_centre` (um) | 222 - 9 size + 8 z | same |
| 4 | `layer_scale` | exp(0.05 z) | Najeeb 2022 |
| 5 | `nfl_scale` | exp(0.07 z) | Gabriele 2007. Units has 0.10; E7: its nfl varies 1.5 times as much between eyes as Najeeb's. 0.07 is untested |
| 6, 7 | `hump_shift_superior`, `_inferior` (degrees) | 9 z | assumed |
| 8 | `density` | exp(0.10 z) | CV 0.10 in vivo (Pinhas 2014). Units has 0.08 and measures 0.064 between 8 eyes; mesh and growth have 0.10 and measure 0.12 |
| 9 to 12 | `density_bed` (beds 0 to 3) | exp(0.05 z) | assumed |
| 13 | `lumen` (um) | 6.5 exp(0.06 z) | between adaptive optics (4.3 to 7.3) and An 2020 (6.9 ± 0.9); see 5.3 |
| 14 | `free_zone` (um) | 30 exp(0.20 z) | Balaratnasingam 2018; subject means of Arthur 2019 |
| 15 | `blood_flow` (uL/min) | 46 exp(0.18 z) caliber^2.8, caliber = `anat["eye"]["caliber"]` | 12 flow studies (33 to 49); Riva 1985 for the power |
| 16 | `ring_phase` | uniform 0..1 (the hash itself) | - |
| 17 | `lattice_angle` | uniform 0..pi/2 | - |

Not varied: age, sex, axial length; two eyes of one person are unrelated (owner's question 9).

### 2.4 The avascular zone (contour from units, ring from growth)

1. **The smooth contour** (`Layers.zone_radius(theta)`): the radius at which `inner_um` =
   *t_crit*, and never more than `zone_cap` = 0.93 of R_e(theta).
2. **The outline with its wobble**, R_w(theta) (`Layers.zone_outline`): at the point of the
   smooth contour in the direction theta the local critical thickness is *t_crit* (1 + 0.09
   n_ring) (n_ring: a noise of 0.10 to 0.40 mm); R_w is the radius at which the inner retina
   has that thickness in that direction, capped as in 1. Items 1 and 2 need no node table; the
   statistics of eyes that are not grown (D1, D2) are made on R_w.
3. **The outline of the ring** (`fields.ring_outline`; new in version 2). The ring cannot be
   laid on R_w as it is, for two reasons found in the rig. A drawn vessel can lie inside it:
   the engine lets a channel come to 0.90 R_e and the wall of a drawn vessel to 0.874 (24 grown
   eyes, X6), so that at the cap of 0.93 one eye of 24 had 0.14 mm of drawn vessel up to 29 um
   inside (attack, fault 14); a lower cap cannot be made safe (at 0.86 it leaves 5 um, less than
   the ring strays). And R_w bends with radii down to 20 um, less than the 24 um by which the
   two rows of the ring are set off from it. So:
   a. sample R_w at theta_j = 2 pi j / 2880;
   b. keep it inside the drawn vessels: for every piece i of a kept or pathway vessel within
      1.2 mm of the fovea, at polar place (rho_i, phi_i) with radius a_i:
      r_j = min(r_j, rho_i - a_i - `ring_from_vessel` + `ring_notch` rho_i |theta_j - phi_i|),
      the angle wrapped to [-pi, pi], `ring_from_vessel` = 0.045 mm, `ring_notch` = 0.5;
   c. low-pass the closed polygon (r_j cos theta_j, r_j sin theta_j) along its arc: x and y are
      convolved, wrapping round, with a Hann window (`numpy.hanning`, normalised) of 2 h + 1
      samples, h = round(`ring_smooth` / mean distance of neighbouring samples), `ring_smooth`
      = 0.12 mm.
   The result is a closed polygon of 2880 points. "Inside the outline" is inside this polygon,
   and a distance from the outline is the distance to it. From the rig (X9b, 8 eyes with their
   vessels): step b moved the outline in 3 eyes (on 2.6, 5 and 13 % of its length, by up to
   33, 16 and 74 um); the least distance from a drawn wall to a node of the ring was 30 to
   160 um. For an eye that is not grown, step b is left out, and its outline is said to be
   without it.
4. **The terminal ring** is laid on this outline, between two rows of cells (3.2, step 4). It
   is one closed chain of capillaries, role 10, bed 1, at the depth `one`.
5. **The label of the zone** is the polygon through the nodes of the ring as they are written
   (`meta["avascular_zone"]["outline_mm"]`), not any of the three lines above. The instrument
   model draws its zone label from it. So that the polygon is closed in every network that
   holds a piece of the ring: when the built region of a field touches the outline of the
   ring, the box that bed 1 is generated on is enlarged to hold the whole outline and 0.2 mm
   round it.
6. Statistics to expect, measured by the anatomy judge on units: area of 300 eyes 0.271 ± 0.108
   mm2, acircularity 1.13, axis ratio 1.17, interquartile range of the long axis 44 degrees;
   R_w of 300 eyes in the rig: 0.265 ± 0.104 mm2 (X6). Known faults of the model that are taken
   over with it (its designer): the slope of the pit varies too little between eyes (1.1
   against 2.3 to 3.2 degrees), the area depends on *t_crit* more than measured (r 0.51 against
   0.26) and falls more steeply with central thickness (-0.0048 against -0.0029 mm2 per um).

## 3. The beds

The order in which `capillaries.network` builds a field, each step with its section. The
built region is field + margin (0.4 mm) + halo (1.1 mm).

1. the plan of the eye, if none is given (sections 4, 5.1, 5.2, 5.4 "per eye");
2. the drawn vessels in pieces, their depth and crossings (3.4);
3. beds 1, 2 and 3: cells and mesh (3.2, steps 1 to 5); blind ends and small parts out (3.2,
   step 6);
4. bed 0: capillaries and joins (3.6, items 1 to 6);
5. places put on junctions; in bed 3 the terminal arterioles and converging venules marked
   (5.1, item 5; 5.2, items 7 and 8);
6. cross vessels out, blind ends out again (3.2, step 7);
7. ties, vessels between beds, links of bed 0 (5.2; 3.6, item 7);
8. parts without a way; blind ends of bed 0 (3.2, step 8; 3.6, item 7);
9. courses, dips, lumens (3.2, steps 9 to 11; 5.3);
10. the solve (5.4 "per field");
11. the tables, cut to field and margin by the middles of the pieces, the layer grid and the
    description (1.3).

### 3.1 The generator of a planar bed (`beds.plexus_mesh`): pattern of growth, contract of mesh

Inputs are fields, functions of the place: cells per area n(p), an axis a(p) and a stretch
s(p) >= 1 along it, and the kind of the place k(p): 0 a cell of the bed may have its centre
here; 1 empty (a cell with its centre here holds no bed); 2 no centre here; 3 empty and never
thinned. The caller gives n(p) in empty places too, as the density of the bed beside them, and
n(p) = 0 where no candidate is to stand. Plus `always`: centres that stay whatever happens (the
two rows of a ring). Output: `BedMesh` (1.1). The generator knows nothing of the retina and
solves nothing.

1. **Candidates.** `tissue.lattice`: a triangular lattice of 23 um at absolute coordinates over
   the box and a pad of 0.75 mm. The point of cell (i, j) is 0.023 (i + (j mod 2) / 2,
   j sqrt(3) / 2), displaced by 0.45 x 0.023 x sqrt(u_1) in the direction 2 pi u_2 (u_1, u_2:
   hashes of the cell). With n' = max(n, (0.70 / 0.12)^2), a candidate of kind 0 or 1 with n > 0
   stays when a hash of its cell is below 8 n' / (lattice points per area); every candidate of
   kind 3 stays; none stays where k = 2 or n = 0.
2. **Hard core.** Every candidate has the gap g = 0.70 / sqrt(n'), which is at most 0.12 mm,
   and a priority (a hash of its cell). Two candidates clash when one lies inside the gap of
   the other: for the candidate at p with gap g, axis a and stretch s, the one at q is inside
   when hypot(along / s, across x s) < g, along and across being the parts of q - p along and
   across a. `always` centres and candidates of kind 3 are chosen, and every candidate that
   clashes with one of them is out. Then, in each of two passes, every candidate still open
   that clashes with no open candidate of higher priority is chosen, and every open candidate
   that clashes with a newly chosen one is out. What is still open after the second pass is
   out. Places are rounded to 1 nm before distances are compared.
3. **Thin beds.** Where n < n', a chosen candidate that is neither an `always` centre nor of
   kind 3 stays when a second hash of its cell is below n / n'.
4. **Foam.** Delaunay triangulation of the centres that stay. A junction is the circumcentre of
   a triangle. A triangle is sound when its circumradius is below 2.2 times the mean over its
   corners of sqrt(2 / (sqrt(3) n)), the spacing of a lattice of that density, and below 0.5 mm.
   Two junctions are joined by an edge when their triangles share a side and both are sound;
   the edge runs between the two cells of that side. A cell is empty when its centre has k = 1
   or 3 or is an empty `always` centre. Edges between two empty cells are dropped; an edge
   between an empty cell and a cell of the bed is a border edge, and the mesh gives the centre
   of its empty cell (`empty_xy`), so that the caller can tell the border of the zone from the
   border of a sleeve.
5. **Reach.** Whether a candidate stays is decided by the candidates within three to four gaps
   of it (a candidate is open or not by the neighbours of its neighbours; times the stretch),
   a junction by the centres within its circumradius: about 0.4 mm in the macula, at most 1 mm.
   The generator pads its box by 0.75 mm and returns what lies in the box. A box inside a
   larger box gives the same edges in what is saved, because the saved region lies a further
   1.1 mm inside the box (test 18). The limit of 0.5 mm on a sound triangle is what bounds the
   reach, and it is new: growth has none. It acts below about 4.5 mm/mm2 (rig, attack F1: at
   5 to 9 mm/mm2 the mesh is closed and 5 % longer than asked, at 3.7 it has lost half of its
   length); no bed is built that thin (2.2).

Cells of this kind make a honeycomb of 1.945 sqrt(n) of length per area (`foam_length`,
measured by the growth designer and again in the rig: made over asked 0.99 to 1.02 from 11 to
44 mm/mm2, 0.97 at 60; a regular honeycomb has 1.86, cells at random 2.0), which is how n
follows from a target length.

Parameters: `cell_lattice` 0.023, `cell_jitter` 0.45, `cell_candidates` 8, `cell_gap` 0.70,
`cell_gap_most` 0.12, `cell_passes` 2, `foam_length` 1.945, `foam_radius` 2.2 (all growth;
"assumption" by its designer, calibrated on Chan's loop areas), `foam_radius_most` 0.5 (new).

### 3.2 Superficial, intermediate and deep bed, step by step

Steps 1 to 3 are functions of `fields.BedFields` (the plan reads them too); the others are in
`capillaries`. For bed b in the built region:

1. **Cells per area.** With p* = p, but for a place inside the inner edge of the bed (bed 1:
   the outline of the ring; beds 2 and 3: their closed line of 2.2) the point `edge_probe` =
   0.06 mm outside the edge in the same direction from the fovea (growth):

   n(p) = (max(L_b(p*), `least_length`) excess_b patch(p) / 1.945)^2, and n(p) = 0 where
   L_b(p*) < `least_length` / 2.

   L_b is `bed_length` of 2.2 (it holds the fill-in as sqrt(g_b), so n carries g_b itself).
   excess = 1.07, 1.09, 1.10 (`primitive_excess`; the share that step 7 takes out again;
   growth). patch = exp(0.10 m - 0.005), m a noise of 0.25 to 0.7 mm (`density_noise`; mesh has
   0.16; assumed, to be judged on pictures: the raters ask for density that varies over the
   field). Every empty place thereby has a density: inside an inner edge that of the bed just
   outside; in the sleeve of a kept artery, on the nerve head and in a hole of a changed layer
   model what the formula gives at the place, as if the bed were there; beyond the end of the
   intermediate bed that of the end, out to where the formula has fallen to half the least
   length (about 1.3 mm beyond the end: three or four rows of empty cells). Version 1 gave an
   empty place a density at an inner edge and in a sleeve only, so that a bed had no border at
   the nerve head and at its end (attack, fault 6). From the rig (X5): the end of the
   intermediate bed is one part without a blind end, with 3.5 to 5 % of two-way junctions.
2. **Axis and stretch.** Within 0.7 mm outside the inner edge of a bed the axis is radial about
   the fovea, and s falls linearly from 1.5 (bed 1) or 1.3 (beds 2 and 3) at 0.05 mm from the
   edge to 1 at 0.7 mm (growth; `radial_stretch`, `radial_reach`; assumed). In bed 3, within
   0.2 mm of the foot of a collecting venule (the feet of the plan are passed in), the axis
   points to the foot and s falls linearly from 2.0 at the foot to 1 at 0.2 mm; this goes
   before the other (`vortex_stretch`; the idea is mesh's, which has 2.6; untested in this
   generator). Elsewhere s = 1.
3. **Kinds of places.**
   - Beds 2 and 3: empty (k = 1) where the bed is not present (inside its closed line, on the
     nerve head, in a hole) and where L_b < `least_length`; k = 0 elsewhere.
   - Bed 1: empty (k = 1) likewise (its inner edge is the outline of the ring), and in the
     sleeve of a kept artery; empty and never thinned (k = 3) on the axis of a kept artery; no
     centre (k = 2) in a band round the sleeve and in a band about the outline of the ring.
     In full, for the piece of a kept **artery** nearest to the place, at the distance d from
     its axis, with its radius R and its clearance c = *free_zone* times a share that is 0.25
     for a lumen up to 6 um and rises linearly to 1 at 22 um (`free_zone_taper`; units):
     f = f_depth f_ring;
     f_depth = 1 - smoothstep((depth of the sheet of bed 1 - depth of the lower wall of the
     artery - 30 um) / 40 um), the depth of the artery by rule 2 of 3.4 alone, before any
     crossing (so that the plan can compute it): 1 where the vessel lies in the bed, 0 where
     the bed passes 70 um or more below it;
     f_ring = smoothstep((distance of the piece outside the outline of the ring - 0.05) / 0.10)
     (`sleeve_from_ring`): no sleeve within 50 um of the ring, the whole sleeve from 150 um.
     k = 3 where d < 12 um and f > 0.5 (about one candidate per 20 um of vessel);
     else k = 1 where d < (R + c) f;
     else k = 2 where d < [2 (R + c (1 + 0.3 m')) + 12 um] f, m' a noise of 0.1 to 0.3 mm
     clipped to [-2, 2];
     else k = 2 where the place is within 1.9 `ring_offset` of the outline of the ring (the
     rows of the ring stand there);
     else as for beds 2 and 3.
   - Inside the outline of the ring no bed is built, whatever `Layers.bed_present` says there
     (where the outline was smoothed or moved by a vessel it can lie a little outside R_w):
     every place inside it is empty for beds 1, 2 and 3, and `target_length` is 0.
   - Bed 0 has no kinds: a place can hold it where `target_length(0, p)` > 0.

   Why three kinds. The border between an empty cell and a cell of the bed is a capillary, and
   it lies half way between the two centres. In growth an empty cell may have its centre
   anywhere in the sleeve of an artery and a cell of the bed just outside it, so the border
   runs through the sleeve: a third to two thirds of the plateau density within 20 um of the
   wall. Here the empty centres that border the bed lie within 12 um of the axis and the
   nearest centre of the bed 2 (R + c) or more away, so the border lies about R + c from the
   axis and never over the vessel; the clearance is wider and narrower along the vessel by 30 %
   (measured along real vessels: SD 25 um on a mean of 67 um, Arthur 2019). Where the zone is
   and how wide is units'; this way of making it is new. From the rig (attack B1, 8 eyes):
   beside kept arteries of 20 to 30 / 30 to 45 / 45 to 70 um the capillary length within 20 um
   of the wall is 0.04 / 0.01 / 0.03 of the plateau and the zone is 35 / 39 / 42 um wide;
   beside pathway vessels the density is that of the plateau.

   **Kept veins have no sleeve.** Version 1 gave them one with a clearance of 7 um, which in
   units keeps junctions off a vein and here became a wall: half of the plateau only 13 to 17 um
   from the wall, a capillary along both sides of every vein, the bed in 33 parts per 3 mm
   field, 9 % of it without a way to both trees (attack, fault 10). Beside a kept vein the bed
   is as anywhere, and step 10 keeps its capillaries out of the lumen. Beds 0, 2 and 3 have no
   capillary-free zone: histology finds the two deeper beds under arteries in all cases, and
   all three designs have them there. Pathway vessels (section 4) have none either.

   Why the sleeve ends before the ring. Where a kept artery comes near the outline (33 um in one
   eye of 8), the empty cells of its sleeve met the empty cells of the zone, and the ring was
   no longer a closed chain (X9b). A vessel so near the zone is a terminal arteriole, whatever
   its flow says.
4. **The terminal ring (bed 1 only)** (growth's two rows; laid by arc length in version 2).
   Let the outline of the ring (2.4, item 3) have the length U, and let Q(s) be its point at
   the arc length s from its first sample, counter-clockwise, with the outward unit normal
   N(s) (the tangent by central difference over 8 um, turned by -90 degrees). count =
   max(round(U / 0.058), 12) (`ring_pitch`); step = U / count. For k = 0 to count - 1, with
   four hashes h_0 to h_3 of k in [0, 1):
   - an outer centre, of the bed, at Q(s) + 0.024 (0.8 + 0.5 h_2) N(s), s = (k + *ring_phase* +
     0.5 + 0.3 (h_0 - 0.5)) step;
   - an inner centre, empty, at Q(s) - 0.024 (0.8 + 0.5 h_3) N(s), s = (k + *ring_phase* + 0.3
     (h_1 - 0.5)) step
   (`ring_offset` 0.024, `ring_jitter` 0.3). Both rows are `always` centres, with
   1 / (0.058 x 0.048) cells per area for the hard core. The rows stand half a step apart, so
   that every cell of one borders two of the other and no four centres lie on one circle.
   **The ring is the set of border edges whose empty cell has its centre inside the outline of
   the ring** (`empty_xy`); they get role 10. This is the border between the zone and the bed,
   a closed chain whichever centres take part in it. Version 1 had growth's rule: rows at equal
   steps of angle with a jitter of ± 0.25 step, and the ring "the edges between the two rows".
   On units' outline neighbours of a row were then 8 to 111 um apart, a centre that is not of
   the ring got between the rows, and the chain had a hole in 1 eye of 8 as soon as cells
   stood behind the ring (which the fill-in of version 1 prevented). From the rig (X9b, 8 eyes
   with their vessels): one closed chain in 8 of 8; its nodes stray from the outline by 8 um in
   the median, 13 to 16 um at the 95th percentile, 23 um at most.
   Beds 2 and 3 end at their inner edges with the border edges that their empty cells give.
5. **Mesh.** `plexus_mesh` with the fields of steps 1 to 3. Junctions get the depth of the bed
   (2.2).
6. **Blind ends and small parts go.** Vessels that end at a junction with one vessel are removed
   until none is left; inside field and margin this removes nothing from a sound mesh (test 17).
   Then every connected part of the mesh of one bed whose extent (the larger side of the box
   round its junctions) is below `part_extent` = 0.5 mm, and which lies wholly more than
   `part_rim` = 0.3 mm inside the built region, is removed, and its length is written to
   `meta["removed"]`. Such parts are pockets of one to four cells between the sleeves of two
   arteries. A part of that size that touches the saved region lies at least 0.6 mm inside the
   built region, so every field sees it whole and decides alike. From the rig (X5): 2 to 4 per
   3 mm field at the fovea, 0.4 to 1.9 % of bed 1, about 0.3 % of all capillary length; none
   in beds 2 and 3. They go before the places are put on junctions, so that no place lands on
   one.
7. **Cross vessels go, by a rule without flow.** Places and, in bed 3, the terminal arterioles
   and converging venules are marked first (5.1, item 5; 5.2). A *vessel* here is the chain of
   edges between two junctions with three or more vessels. For each junction phi = d_f / (d_f
   + d_d), d_f and d_d its distances in the plane to the nearest feeding and the nearest
   draining place of the bed (in bed 3: to the nearest feeding place or junction on a terminal
   arteriole, and to the nearest foot of a collecting venule or junction on a converging
   venule). For each vessel of length l between junctions A and B: score = abs(phi_A - phi_B)
   (d_f + d_d at its middle) / l, which is about 1 along the way of the blood and 0 across it.
   A vessel is a candidate when its score is below `cross_score` of its bed (start 0.25 for
   each), it is not of the ring, not a border edge, not a terminal arteriole or converging
   venule, neither of its two junctions is a place, and each of its two junctions has three
   vessels at the start of the round. In each of two rounds a candidate goes when no candidate
   that shares a junction with it has a lower score (scores rounded to 1e-9; of two equal ones
   the lower name), and when its two junctions stay joined by a way of at most six vessels in
   the mesh without any candidate of the round. Blind ends that this leaves go as in step 6.
   `cross_score` is one number per bed, each calibrated so that the share of length that goes
   is the excess of step 1 less one (7, 9 and 10 %).
   Untested in a prototype. E10c tested a sequential form on a synthetic bed: with alternating
   places a tenth of the length gone lowers SD over mean of speed from 0.77 to 0.68 and the
   share of length below a tenth of the mean speed from 6 to 4.5 %; more than a tenth raises
   the slow share again; with places at random it does nothing. What it does to the loop areas
   and to how closed the mesh is must be measured (growth's remodelling, which removed as
   much, left both on target).
8. **No part without a way.** After the ties of 5.2 and the links of 3.6 are made, look at
   every connected part of the vessels of roles 2 to 12 that lies wholly more than `part_rim`
   inside the built region:
   - it reaches no root on an artery: it carries no blood of the plan. It is removed with its
     ties, its length is written to `meta["removed"]`, and its places are listed as dropped;
   - it reaches roots on arteries and none on a vein: the flow that enters could not leave. A
     postcapillary venule (role 3) is made from the junction of the part that is nearest in the
     plane to a piece of a vein, to that piece, within `tie_reach`; listed in `meta["flow"]`
     (`repaired`). With no vein in reach the part stays, is not solved, and is listed
     (`unsolved`).
   A part that reaches the rim is left as it is; if it has no root on a vein inside the built
   region it is not solved in this field (`hemo.solve` says so) and is listed.
   From the rig (X5, 16 fields): after step 6 no part wholly inside was left without a feeding
   or without a draining place. The rule is there so that the case is defined, and target H3
   counts what it removes. An artery that crosses a whole field cuts the superficial bed of
   that field in two; that is geometry, not a fault (in the temporal and disc fields the
   largest part held 0.24 to 0.98 of the bed, at the fovea 0.98 to 0.996).
9. **Courses** (from units; the first sentence is growth's). Junctions with two vessels of the
   bed move 0.4 of the way to the middle of their neighbours, junctions with three (a place
   counts by its vessels of the bed) 0.15, twice. Each vessel between two junctions is a
   centripetal Catmull-Rom curve through its nodes (a vessel of one edge is its chord), swung
   to one hashed side by `swing` = 0.10 of its length times sin(pi t), then displaced by a
   two-component tissue-fixed noise of `warp` = 7 um (wavelengths 0.045 to 0.14 mm) that is
   taken off linearly at its two ends so that junctions stay in place, and cut into pieces of
   at most 10 um. Depth is interpolated along it. The ring and the border edges get half the
   swing and half the warp. Units has a swing of 0.05 and a warp of 4.5 um on vessels that
   pass through several mesh points; on this mesh, where a vessel is one edge of 48 um (60 um
   once cross vessels are out), those values give a length over chord of 1.05 and the values
   here 1.11 (rig, X7). Both are calibrated on target A7 in work package 11, and the result is
   to be looked at before a panel sees it (risk 4).
10. **Dips** (from units, in the form of its rule for crossing vessels). For every node of
    beds 1 to 3, of a tie or of a vessel between beds, and every piece of a kept or pathway
    vessel whose wall is nearer than 30 um in the plane: depth = max(depth, depth of the
    vessel + (R + r + 2 um) smoothstep(1 - clear / 0.03)), clear being the distance in the
    plane from the node to the wall (0 under the vessel) and r the radius of the capillary. By
    rule 5 of 3.4 that is no deeper than the deep bed. A tie is exempt from the vessel it
    enters. After this step no centreline of a capillary lies inside the lumen of a drawn
    vessel (all three prototypes have 29 to 56 mm of capillary inside drawn lumens in a 6 mm
    field; growth lowers whole beds under wide vessels instead, which puts 7 % of the capillary
    length of a disc field into near-vertical pieces).
11. **Lumens** (5.3).

### 3.3 The capillary-free zone, said once more as a requirement

Beside a kept artery of 20 um or more the superficial capillary length within 20 um of the wall
is at most a tenth of the plateau, and the width of the zone does not depend on the calibre
from 22 um upward. Beside pathway vessels (section 4) and beside veins of any calibre there is
none: the bed reaches half of its plateau within 5 um of the wall. Units meets the first two
with a rule of its own generator (no junction of the bed in the zone; a capillary crosses it
only below the vessel). Here they follow from step 3 of 3.2, which the rig has shown on eight
eyes and no prototype has; and no prototype has the third, because none demotes twigs.
One difference from units is meant: there a capillary of the superficial bed may pass under an
artery inside the zone; here the superficial bed is open along every kept artery that lies in
it, and blood passes from one side to the other round the tips, through the pathway vessels
and through the two deeper beds. The capillary that borders the zone runs beside the artery as
an unbroken line (18 % of the length of bed 1 in the rig), where a real zone is bordered by
the ends of loops. Taking a share of those border capillaries out does not make loops: the
margin of a closed mesh is a chain again, one cell further out, and the zone becomes 60 to 87
um wide (rig, X10). So the line stays, and the next panel is to see it (risk 16).

### 3.4 Depth of drawn vessels and their crossings (from units)

1. Every segment of the node table is cut into pieces of at most 12 um on its straight line
   (`tree_piece`; `fields.pieces`, about 320,000 in an eye). In a network the end nodes carry
   `tree_node`, the pieces `tree_segment`. Radius, type and place are the node table's. A
   piece that holds a root of the plan is cut at the root, so that the root is a node of the
   network (`tree_node` -1) and the flow can step there (5.4, rule 5).
2. Centre depth before crossings (`Layers.vessel_depth`), radius R, nfl thickness N at the
   place, d_c the distance from the disc centre in disc radii:
   boundary = z_nfl_gcl - 3 um (artery) or + 8 um (vein);
   riding = R + 6 um + 0.3 max(N - 2R - 6 um, 0);
   large = max(smoothstep((2R in um - 20) / 40), 1 - smoothstep((d_c - 1) x disc radius / 0.3));
   depth = max(R + 6 um, (1 - large) boundary + large riding).
   Thin vessels lie at the top of the ganglion cell layer, arterioles in front of venules
   (Nesper 2018); wide ones ride under the ILM in the nerve fibre layer (An 2020); on the nerve
   head all ride, and a thin vessel sinks to its border over the first 0.3 mm outside the disc
   (version 1 had "large = 1 on the disc", a step of 118 to 151 um between two neighbouring
   pieces at the edge of the disc: attack, fault 17).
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
   6 um, down to nothing, and below nothing: its `depth` less its radius is then negative.
   This is not rare where the retina is thin: single vessels by rule 2 already have their
   lower wall below the limit on 18 to 38 % of the kept length of the temporal field, where
   arcade vessels of 95 um run in an inner retina of 100 um (rig, attack G1).
6. **The inner surface** (`z_ilm` of the layer file; new, a minimal shape). At a grid point p,
   over the pieces of drawn vessels whose axis is nearer than R + 40 um in the plane, at the
   distance d: lift = max(0, R + 6 um - depth of the piece); z_ilm(p) = - max over those pieces
   of lift x (1 if d <= R, else smoothstep(1 - (d - R) / 40 um)). It is 0 wherever every
   vessel keeps its cover of 6 um. The instrument starts its slabs there (1.3).
7. `meta["crossings"]` lists place and order.

### 3.5 What is not modelled in depth

The shape of the bulge over wide vessels beyond rule 6, the narrowing of a vein at a crossing
(16 to 22 %, Tomita 2023), the depth of the nerve head (an artery and a vein in one plexus edge
of the nerve head, in a few eyes of a hundred, are taken apart by rule 4 like any pair).

### 3.6 The bed of the nerve fibre layer (`beds.radial_bed`; from growth)

For each sheet k of 2.2, with `length_per_area` the share of the sheet in L_0 and `present`
as below:

1. Starting places: triangular lattice of 35 um (`rpc_lattice`), jitter 0.5; a place stays with
   probability 3 (target of the sheet) / (mean length x lattice density).
2. Each has a length uniform in 0.25 to 0.70 mm (hash) and a gap across the fibres of
   clip(0.48 / target, 0.014, 0.15) mm.
3. No two side by side: two places up to 0.35 mm apart clash when, in the frame of the fibre
   axis at the one of higher priority, they are nearer across than the mean of their gaps and
   nearer along than a quarter of the sum of their lengths. Which stay is decided as in 3.1,
   step 2, with three passes.
4. Each capillary is traced from its place both ways along `fibre_axis` in steps of 20 um for
   half its length. It ends where `present` says no: where the sheet is not (2.2: the layer too
   thin for it, the zone, the cup inside 0.55 disc radii), and 4 um before the wall of a drawn
   vessel whose lumen holds the depth of the sheet at that place (new, untested). In the
   network every step of 20 um is two straight pieces of 10 um (role 11, bed 0).
5. Depth by 2.2 with its two limits (the limits are mesh's: its bed has 0.4 % of its length
   below the layer, growth's 9.6 %). The levels of the sheets move over 10 um of thickness
   where a sheet is added (version 1 let them jump there: steps of 15, 14 and 29 um in one
   piece of 20 um; attack, fault 23).
6. Joins: along each capillary, every 0.14 mm (the first at a hashed offset), a capillary to
   the nearest point of another capillary of the same sheet within 0.07 mm, if there is one.
   Every capillary reaches out at each of these places. In growth only the one of two
   neighbours whose name comes first does, every 0.125 mm, and its bed is closed to 0.15 to
   0.21 only (anatomy judge). Two joins between the same two capillaries less than 40 um apart
   are one: the one that leaves the capillary whose name comes first. A join is a straight
   capillary of role 11 and bed 0, in pieces of at most 10 um, at the depths of its two ends.
   `rpc_join_every` 0.14 follows from Chan's loop area of 4,940 um2 at a spacing of 35 um.
   Untested.
7. **Where the bed meets the others** (version 1 gave no reach and nothing for the nerve head:
   attack, fault 7).
   - Off the nerve head the bed hangs on bed 1: at each end of a capillary and at every point
     of it whose step number is a multiple of 15 (0.30 mm; `rpc_link_every`), a *link* (role
     12, the lumen of a capillary) runs to the nearest point of an edge of bed 1 within
     `rpc_link_reach` = 0.12 mm in the plane, kept a fifth of the edge's length away from its
     two junctions; the edge is split there (a junction of three vessels). A second link that
     would land nearer than 10 um to one already on that edge is left out. Where no edge is in
     reach there is no link. The bed has no place of its own here: blood runs through it
     between the points where it hangs on bed 1.
   - On the nerve head (beds 1 to 3 are not there) the plan gives the bed places of its own
     (5.1, item 4) and ties to the drawn vessels (5.2, item 9): a place is put on the nearest
     point of a capillary of any sheet within `place_reach`.
   - A connected part of the bed (capillaries with their joins) that has neither a link nor a
     place falls under step 8 of 3.2 and is removed.
   - What is left of a capillary beyond its last join, link or place is a blind end and goes,
     as in step 6 of 3.2 (version 1 said this for every vessel in its step 8). Its length is
     not counted in `meta["removed"]`; `length_nfl` is calibrated on what stays (A1).
   Untested in a prototype and in the rig; how much of the bed the last rule takes on the
   nerve head, where no link holds an end, is not known (risk 5).

## 4. The thinnest drawn twigs

**Decision.** A segment of the node table whose `flow` is below `twig_cut` = 0.205 mm2 of
tissue is a *pathway vessel* (role 1); the others are *kept vessels* (role 0). 0.205 mm2 is six
tissue sites and 15 um of lumen in an eye of average calibre. The cut is on flow so that it
means the same vessels in an eye of thin and of wide calibres (a cut in um would move a large
number of twigs across it with the calibre trait, the effect that made fundus drawings of thin
eyes sparse). A pathway vessel keeps its course, its lumen, its type and its flow label. It
differs from a kept vessel in three ways: it has no capillary-free zone; it does not count as
a drawn arteriole or venule in the labels of large vessels, crossings and bifurcations that the
instrument model makes; and its tip is what the cells of the lattice take first (5.2).
Nothing is replaced and no row of the node table is left out. The cut is made once per eye,
in `fields.BedFields` (`kept`). A tip of a kept vessel (rare: a vessel of six sites that ends)
is treated as any tip.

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

**What the rig added.** On the plan of four eyes (W1) the twigs below the cut are what makes
the wiring work: 58 to 66 % of the feeding cells end on the tip of one, 98 to 99.5 % of the
arterial and 99 % of the venous pathways of the node table get something attached, and the
pathways per mm2 by the judge's definition (E6) come to 7.6 feeding and 8.5 draining on
average, inside the tolerance of 7 to 13 that no prototype met.

## 5. Connections and flow

### 5.1 Places (new; E10 on a synthetic bed; in the rig on real eyes, bed by bed)

Decided once per eye in `wiring.eye_plan`, over the whole finely meshed part of the retina
(the ellipse `fine_axes` of the engine about the fovea), so that nothing depends on a field.
The plan reads the fields of 3.2, steps 1 to 3 (`fields.BedFields`) and never builds a bed.

1. **The lattice.** A square lattice of pitch `place_pitch` = 0.25 mm at absolute coordinates,
   turned by *lattice_angle* (`tissue.square_lattice`). Cell (i, j) is a feeding cell when
   i + j is even, else a draining cell. Its point c is the cell centre displaced uniformly in
   a disc of `place_jitter` = 0.2 pitches (hash of the cell). A cell belongs to the plan when
   c lies in the ellipse.
   A lattice with so little jitter repeats (attack, fault 20), and more jitter costs the
   evenness that the lattice is there for. Rig, SD over mean of capillary speed in the
   superficial bed of four real eyes (X4, places on junctions) / on the synthetic bed of E10
   (X3) / first peak of the lattice in the feeding places as they end up, after the move of
   item 2 and on their junctions (X3b; 1 is a perfect lattice): jitter 0.2: 0.86 to 0.92 /
   0.87 / 0.45 to 0.59; jitter 0.3: 0.92 to 0.93 / 0.90 / 0.29 to 0.47; jitter 0.4: 0.94 to
   0.97 / 0.95 / not measured. So 0.2 stays, and the period that is left in the ends of the
   ties is risk 20. Work package 7 measures 0.2 and 0.3 with cross vessels out and takes 0.3
   only if F4 and F5 hold with it in every bed (the order of the two aims is question 13).
2. **Where a place exists is decided by the fields, and by nothing a field of view builds.**
   A point q *can hold a place of bed b* when `fields.target_length(b, q)` > 0 (the bed is
   present there with at least the least length) and `fields.kind(b, q)` = 0 (for bed 1 that
   excludes the sleeves of kept arteries, the bands round them and the band of the ring). The
   *move*: if a point cannot hold a place, the points q + 0.02 k (cos(a + 2 pi m / 8), sin(a +
   2 pi m / 8)) mm are tried ring by ring, k = 1 to 6, and within a ring m = 0 to 7 (a = 2 pi
   times a hash of the cell), and the first that can is taken; if none can, there is no place
   (`place_move`).
   - Place of bed 1, p1: c, moved if need be.
   - Place of bed 2, p2: the point 20 um (`place_pair`) from p1 in a hashed direction (from c
     if there is no p1), moved if need be.
   - Place of bed 3, p3, in a feeding cell only: the point 20 um from p2 in another hashed
     direction (from p1, or from c, if there is no p2), moved if need be; and none within
     `deep_from_venule` = 0.14 mm of the foot of a collecting venule (5.2, item 2).
   - Place of bed 0, p0: where none of the three exists, c lies on the nerve head (within 1.0
     disc radius of its centre) and `fields.target_length(0, c)` > 0 (bed 0 has no kinds): c
     itself, not moved.
   A draining cell has no place in bed 3: that bed drains through its collecting venules.
   Version 1 let a place exist "where g_b >= 0.5 and the place is of kind 0 or 2" and made
   `network` raise when a place found no capillary within 0.12 mm, which happened in the
   temporal field, on the disc and in 1 macular field of 8 (attack, fault 2). From the rig (X5:
   16 fields, about 11,000 places): 31 to 44 % of the cells of bed 1 have their point where no
   centre may stand and are moved by 40 to 120 um; after the move 0 to 3 % of the cells of a
   field have no place of bed 1 (5 % in one disc field).
3. **A cell without any place** (in the zone, in the cup of the nerve head) hands its demand
   on (5.4).
4. **The nerve head.** Beds 1 to 3 are not there and bed 0 is; a cell has one place, p0, tied
   like any other (5.2, item 9). The demand of the nerve head, which the engine sets three
   times as high per area as that of the retina, enters there (version 1 had no way in for it).
5. **In a field, a place is put on a junction.** For beds 1 to 3: the junction of three
   vessels of its bed, not of the ring, that is nearest in the plane, within `place_reach` =
   0.40 mm. Places are served in the order of their distance (rounded to 1 nm, then by the
   name of the cell), and a junction that a place has taken is passed over by the next. With
   its tie the junction has four vessels. The foot of a collecting venule is put on a junction
   of bed 3 in the same way, in the same queue. For bed 0: the nearest point of a capillary of
   the bed (of any sheet), which becomes a junction.
   - Why a junction. Version 1 put a place "to the middle of the nearest capillary; the
     junction made there has three vessels", so that blood leaves a place through two half
     capillaries; E10, on which the lattice rests, put it on a junction, where it leaves
     through three. Same beds, same places, four eyes (rig, X4): SD over mean of speed 1.01 to
     1.03 in the middle of a capillary, 0.86 to 0.92 on a junction. Junctions of four vessels
     are then 3 to 4 % of the junctions of a bed, inside target A6.
   - How far. Rig (X5): the nearest junction of three vessels lies 24 to 40 um away in the
     median in a full bed, 64 to 81 um in the thin part of the intermediate bed; farther than
     0.30 mm twice in 11,000 (0.32 and 0.34 mm, where the bed has 5.0 and 5.1 mm/mm2); never
     farther than 0.40 mm.
   - If none is in reach. `network` does not raise. The place is put on the nearest junction
     of three vessels of its bed in the built region, however far, and is listed with its
     distance in `meta["flow"]["places_far"]`; target H4 wants that list empty. (Such a place
     may differ between two fields; nothing else is affected, and every flow stays balanced.)
     If the built region holds no junction of the bed at all although the plan has a place
     there, plan and field were made from different layer models, and `network` raises
     `ValueError` with that message.

Why a lattice. E4 put the delivered beds of the three designs under one physics: SD over mean
of capillary speed 1.2 to 1.4 with 8 to 13 % of the capillary length below a tenth of the mean,
whatever the pattern. E10 on a synthetic honeycomb of 26 mm/mm2: places at random (16 + 11 per
mm2, as the prototypes have) 1.06; places that alternate on a jittered lattice 0.87 (8 + 8 per
mm2), 0.77 (15 + 15), 0.67 (32 + 32); one pressure gradient over the whole mesh, which is the
best an isotropic mesh can do, 0.53 with 6 % slow. Measured in people: 0.50 ± 0.056. The rig
repeated E10 on the generator of 3.1: 0.87, as on E10's own mesh, with or without the density
noise (attack A3).
Why this pitch. The flow of one capillary is (flow per area) x (way of the blood in
capillaries) / (capillary length per area). The measured 19.9 pL/s needs a way of about 0.43 mm
at 46 uL/min; growth has 0.28 mm and 11 pL/s, units 0.36 mm and 19 pL/s. Fewer places make the
way longer and the flow less even (E10d: 0.68 at 0.18 mm, 0.81 at 0.25 mm, 0.90 at 0.30 mm, all
with 5 % slow once cross vessels are out). 0.25 mm is expected to give about 0.35 mm, 16 pL/s
and 0.8 to 0.9. It is the first thing work package 7 calibrates.

### 5.2 Pathways, ties and vessels between beds

**Pathways.** A pathway is (a) a maximal subtree of pathway vessels of the node table, or (b)
a tie that hangs on a kept vessel; names in 1.3. The *tip of a pathway* of kind (a) is the tip
at the end of its main course.

**Kinds.**
- A venous pathway of the node table draws its kind once, by a hash of its name, by the beds
  it drains: S 0.33, SI 0.25, SID 0.155, ID 0.18, I 0.05, D 0.025, SD 0.01 (between An 2020 and
  Cabral 2022; the table of units). A letter of a bed that is not built at the tip of the
  pathway (`fields.target_length` is 0 there) is struck (beyond the end of the intermediate
  bed "ID" is "D"); if no letter is left, the kind is "S". On the nerve head every kind is
  "S", and S there means bed 0. Every tip of a pathway has the kind of its pathway. The tip of
  a kept vein belongs to no pathway of the node table: in items 5 and 6 it takes part as a tip
  of kind "SI", and it gets no collecting venule.
- An arterial pathway draws nothing. It is "I" (dives straight to the intermediate bed) when
  every tie on it is a diving arteriole that took over a place (item 4), else "SI". An 2020
  counts 31 of 150 arterioles that dive straight (Cabral 2022: 22 %); here their share is an
  outcome: 16 to 19 % of the arterial pathways with a tie in the rig (W1, 4 eyes), by ties
  18.5 to 20 %; `tip_reach` moves it (0.25 mm: 12 to 17 %). Version 1 drew "I" by hash for 21 %
  and took the place of bed 1 away from every feeding cell on such a pathway, which put the
  superficial bed back to where places at random leave it (SD over mean 0.98, 10 % slow:
  attack, fault 12).
- A tie on a kept vessel is a pathway of its own and has the kind that the tie gives it; it
  never gets a collecting venule.

**Three rules for every tie.** (1) It runs from a root to a place, or from a point on another
tie to a place. (2) It is not made when its straight line in the plane passes inside the
outline of the ring (`fields.enters_zone`); the candidate is skipped. (3) "Nearest pairs
first" means: all candidate pairs within the reach are sorted by their distance in the plane
(rounded to 1 nm), then by the tissue site of the tip, then by the name of the place; they are
gone through once, and a pair is taken when neither of the two is taken yet. "The nearest
piece" of a set is the piece of 12 um whose middle is nearest in the plane, within `tie_reach`
= 0.30 mm of true distance; a piece of a pathway vessel is preferred to a piece of a kept
vessel when it is no more than 1.5 times as far (`tie_prefer_pathway`).

**The order.** Version 1's order could not be carried out (draining ties needed trunks that
needed pathways that draining ties made: attack, fault 3); this one has no step that needs a
later one. The places of 5.1 are made between items 2 and 3 (a place of bed 3 keeps away from
the feet of item 2). Lumens are for an eye with *lumen* 6.5 um.

1. *Kinds of the venous pathways of the node table.*
2. *Collecting venules* (role 7, 18.8 um), on venous pathways of the node table alone. Every
   such pathway whose kind holds D, and every one whose tip is farther than `collecting_cover`
   = 0.45 mm from the tip of any pathway whose kind holds D (units' rule of cover), is a
   candidate. Its foot is the point at the distance 0.26 sqrt(h_1) mm (`collecting_from_tip`)
   from its tip in the direction 2 pi h_2 (two hashes of its name), if bed 3 is built there
   (`fields.target_length(3, foot)` > 0); else it is no candidate. Feet nearer to each other
   than `collecting_apart` = 0.20 mm clash; which stay is decided as in 3.1, step 2, with
   three passes (`collecting_passes`) and a hashed priority. The trunk rises from the foot, a
   junction of bed 3 when a field is built (5.1, item 5), to the tip of its pathway, which is
   thereby tied. Afterwards the kinds are set right, each change recorded as widened: a
   pathway that keeps a foot and had no D gets it; a pathway that has no foot loses its D, and
   if no letter is left it becomes "S".
   The trunk is wider than the twig it enters (10 to 17 um): the calibres of the node table
   follow flow, and the venules of this order are wider in histology than their flow asks
   (18.8 ± 4.0 um, An 2020; 20.5 ± 2.5 on OCT, Cabral 2022). The measured lumen is kept; the
   designs measure 14.3 (units), 16.1 (growth) and 16.4 um (mesh).
   From the rig (W1, 4 eyes, feet per mm2 in the ring 0.5 to 1.4 mm; measured 3.5 to 4.3):
   3.4 on average with a least distance of 0.25 mm (version 1), 4.3 with 0.15 mm, 4.5 with
   0.10 mm. `collecting_apart` and `collecting_cover` are calibrated on E4.
3. *Feeding cells.* The anchor of a feeding cell is its first place in the order p1, p2, p3,
   p0. (a) Tips first: cells and free arterial tips within `tip_reach` = 0.20 mm of the anchor,
   nearest pairs first; the root of the cell is the tip. (b) Every other cell: the nearest
   arterial piece; the root is its middle. (c) A cell with no arterial piece in reach has no
   tie and is listed as dropped. From the root:
   - with p1: a *feeding arteriole* (role 2, 10.9 um) from the root to p1; with p0 instead, to
     p0;
   - with p2: a *diving arteriole* (role 4, 10.9 um) to p2. It leaves the feeding arteriole
     `dive_before_end` = 15 um before its end (at its start if it is shorter), or the root
     itself if the cell has no p1;
   - with p3: a second leg of the diving arteriole (role 4, 8.4 um) to p3. It leaves the first
     leg 15 um before its end; without a p2 it leaves the feeding arteriole or the root in the
     same way. Nothing else feeds the deep bed (An 2020, Cabral 2022, Bonnin 2024; units and
     growth have it, mesh in 75 % of the blood).
   The feeding arteriole carries the blood of all three beds of its cell, about 330 pL/s in
   the macula: at 10.9 um that costs 3.5 mmHg per 0.1 mm at 3.6 mm/s, at 8.4 um it would cost
   13 mmHg per 0.1 mm at 6 mm/s (E11). The second leg carries the deep share alone, about 110
   pL/s over 40 um of depth.
4. *Arterial tips that are still bare take over.* A tip is bare when no root lies within
   `tip_tie` = 30 um of it. Bare arterial tips and the places p2 of feeding cells that have a
   root and a p1, within `tie_reach`, nearest pairs first: the diving arteriole of that cell
   then runs from the tip to p2 (its second leg to p3 as before) and no longer leaves the
   feeding arteriole. The tip is a root, and its pathway dives straight to the intermediate
   bed.
5. *Draining cells.*
   - p1 (or p0): a *postcapillary venule* (role 3, 9.8 um). (a) Tips first: places and free
     venous tips whose kind holds S, within `tip_reach`, nearest pairs first (a tip takes one
     place of bed 1). (b) Else the nearest piece among the pathway vessels whose kind holds S
     and the kept veins. (c) Else the nearest venous piece of any kind; its pathway's kind
     gets the S and is recorded as widened. (d) Else no tie; the place is listed as dropped.
   - p2: a *venule of the intermediate bed* (role 6, 12.1 um). (a) Tips first, among the venous
     tips whose kind holds I and which have no place of bed 2 yet (a tip may carry one place
     of bed 1, one of bed 2 and a trunk). (b) Else the trunk of a collecting venule whose
     pathway's kind holds I and whose straight course in the plane, from its foot to its tip,
     passes within `venule_to_trunk` = 0.12 mm of p2: the venule enters the trunk at the point
     whose depth is nearest to that of p2, and has no root of its own. (c) Else the nearest
     piece among the pathway vessels whose kind holds I and the kept veins. (d) Else the
     nearest venous piece of any kind; its pathway's kind gets the I and is recorded as
     widened. (e) Else no tie; the place is listed as dropped.
6. *Tips that are bare even now.* An arterial one: a feeding arteriole to the nearest place p1
   (on the nerve head p0) of a feeding cell with a root, within `tie_reach`; that place then
   has two ties. A venous one: a venule (role 3 or 6) to the nearest draining place, within
   `tie_reach`, of a bed that its kind holds. A tip with no place in reach stays bare and is
   listed (target E1). From the rig (W1): 0 to 0.1 such arterial ties and 0.6 to 1.0
   such venous ties per mm2; no arterial tip and at most 1 % of the venous tips stayed bare.
7. *Terminal arterioles of the deep bed* (role 5, 8.4 um, bed 3), made when a field is built:
   the ways of the deep mesh out of a feeding place. Every junction of the deep mesh belongs
   to the nearest, along the mesh, of the feeding places p3 and the feet of collecting venules
   (lengths rounded to 1 nm, of two equal ones the lower name). From every junction that
   belongs to a feeding place and lies within `diverge_reach` = 0.15 mm of it along the mesh,
   take the shortest way to it; these ways form a tree. A vessel of that tree beyond which,
   seen from the place, at least `diverge_count` = 4 of its junctions lie is a terminal
   arteriole.
8. *Converging venules* (role 8, bed 3), likewise: from every junction that belongs to a foot
   and lies within `converge_reach` = 0.18 mm of it along the mesh, the shortest way to the
   foot; a vessel on such ways through which at least 12 junctions drain has 12.1 um, one
   with at least 4 has 9.8 um (`converge_counts`); the others stay capillaries of role 9.
   No straight spoke is drawn on either side (the raters named the stars of growth with their
   straight spokes): arterioles and venules inside the deep bed are the curved ways of the
   mesh and taper by what they carry. Version 1 had this for the venules only and fed the deep
   bed at 25 places per mm2 through straight terminal arterioles, 3.1 from each diving
   arteriole, 139 um long, 3.4 mm/mm2 (attack, fault 19). From the rig (X2, the setting of
   E10b, SD over mean of capillary speed / share below a tenth of the mean): version 1: 0.91 /
   7.6 %; one place per feeding cell and nothing widened: 0.99 / 7.7 %; with terminal
   arterioles as here and converging venules within 0.18 mm: 0.90 / 7.2 %, with 1.0 mm/mm2 of
   arteriole and 0.85 mm/mm2 of venule along the mesh. Untested in a prototype and through the
   instrument.
9. *On the nerve head* the same items 3, 5 and 6 act on the places p0; nothing dives.
10. No capillary links are made between the superficial and the intermediate bed and none
    between the intermediate and the deep bed: the sources give no count, the three designs
    differ by a factor of ten, and the simpler option is taken. (Role 12 is used by the links
    of bed 0 alone.)

What this order does on real trees (rig W1, 4 eyes, within 3 mm of the fovea), against the
order of version 1 (attack C3): feeding cells on a tip 58 to 66 % (0), on a kept artery 14 to
17 % (27 to 36 %); feeding tie 109 to 126 um in the median (73 to 79 um, but those were side
branches, these are the twigs going on); arterial tips bare after the lattice 27 to 29 % (59 to
63 %); extra arterial vessels 1.8 to 2.1 per mm2, 0.33 to 0.38 mm/mm2, all but a few of them
diving arterioles that carry a share of their own (4.5 per mm2, 0.73 mm/mm2 of ties that share
a place); venous tips bare after the lattice 9 to 14 % (49 to 61 %); arterial and venous
pathways of the node table with something attached 98 to 99.5 % and 99 % (68 %); pathways per
mm2 by the definition of E6 6.0 to 9.3 feeding and 7.1 to 10.1 draining (5.8 and 7.6 in the
one eye counted before). New and untested in a prototype; no flow was solved on it.

**The course of a tie.** A tie or a vessel between beds runs straight in the plane, with the
warp of 3.2, step 9 (taken off at its two ends), in pieces of at most 10 um. Its depth stays
at z_0, the depth where it starts, and goes to z_1, the depth of its place, over its last
part: z_0 + (z_1 - z_0) smoothstep((s - (l - d)) / d), s the distance along it, l its length
and d = min(l, max(20 um, 2 abs(z_1 - z_0))). So a tie that continues a twig runs at the
level of the twig and dives at its end, as an arteriole does, and shows in the slab of the
twig. (Version 1 let it dive first and run level in the plane of its bed.) The trunk of a
collecting venule rises over its whole length: z_0 + (z_1 - z_0) smoothstep(s / l) from the
depth of its foot to that of its tip. Step 10 of 3.2 applies.

Lumens above are for an eye with *lumen* 6.5 um; they scale with the trait.

### 5.3 Lumens

- Capillaries (roles 9 to 12): *lumen* x clip(exp(0.13 z), 0.62, 1.45), z a normal number
  hashed from the `strand` (An 2020: SD 0.9 um). One lumen per vessel between two junctions.
- Vessels of roles 2 to 8: the values of 5.2, times *lumen* / 6.5 and a spread of exp(0.10 z)
  per vessel, z hashed from the `strand` (An 2020: SD 0.8 to 1.6 um for these orders).
- Kept and pathway vessels: the node table's.
- No lumen is a function of solved flow. E4 on the delivered networks: lumens set from the flow
  of one solve and not solved again (units) make speed look even in any of the three (SD over
  mean 0.68 to 0.93); the same lumens solved again give 1.4 to 1.5 in units; the rule solved
  until lumen and flow agree gives 1.5 to 2.1 and does not settle in 40 rounds; a rule that
  makes the cross-section follow the flow gives 2.5 to 3.8. E9: a lumen that works against
  uneven flow gives 1.3 to 1.4 and pressures of hundreds of mmHg.
- Why 6.5 um: with a cell-free layer of 0.9 um the measured 19.9 pL/s then runs at 1.15 mm/s
  of the red cells (measured 1.18 to 1.49). With 6.9 um it runs at 0.97, with 6.0 um at 1.44.

### 5.4 Flow

**Law.** Poiseuille in every piece with the in vivo viscosity of Pries and Secomb (plasma 1.2
cP; discharge haematocrit 0.42 in the vessels of the node table, 0.36 in every other vessel),
true three-dimensional length (`hemo`, from growth).

**Per eye, in the plan.**
1. Demand per area rho(p): the demands of the tissue sites (`plexus.site_demand`, at the
   places `state["pts"]`) spread with a quartic kernel of 0.35 mm (weight (1 - (d / 0.35)^2)^2,
   normalised to 1 over the plane).
2. Each feeding cell of the plan asks for rho(c) x 2 pitch^2. A cell without a place, or whose
   tie failed, hands its demand to the nearest feeding cell with a root within two pitches;
   with none there it is lost before the scaling of 4. Outside the planned part of the retina
   a node of the node table keeps the demand that the node table gives it: its `flow` less
   that of its children.
3. The demand of a cell is divided among its places by the target lengths at c: with L_1' =
   L_1 + L_0 (the bed of the nerve fibre layer hangs on bed 1) the share of p1 is L_1' over the
   sum of L_1', L_2 and L_3 as far as the cell has a place in that bed, likewise p2 and p3; a
   p0 has it all. Every arterial tie hangs, directly or through other ties, on one root. The
   demand enters at the roots: at a root, the shares of
   the places that its ties reach; a place with two ties (5.2, item 6) counts half for each.
   So a cell with one root brings all of its demand there, and a cell whose p2 was taken over
   brings the share of p1 to its own root and the shares of p2 and p3 to the tip that took
   over.
4. All demands are scaled so that their sum over the eye is *blood_flow*.
5. The flow of every arterial segment of the node table, where it leaves its parent node
   (`tree_flow`), is the sum of the demands that enter at its roots and downstream of it.
   Along a segment the flow steps down at each of its roots: the flow of the piece at the
   position t is `tree_flow` less the demands of the roots of the row with a position below t
   (`plan.roots` holds them in order; version 1 had one number per row, which cannot balance
   a segment that a tie leaves in its middle: attack, fault 29). These flows replace the scaled
   `flow` of the node table in the network (the node table is not changed).
6. On the venous side every draining place stands for the share of the demand about it that
   its bed carries: a place p1, p2 or p0 for rho x 2 pitch^2 x its share as in 3, at its point;
   the foot of a collecting venule for rho x L_3 / (L_1' + L_2 + L_3) at the foot x the area
   that is nearer to it than to any other foot and within `collecting_territory` = 0.5 mm
   (counted on the points of a square grid of 0.05 mm at absolute coordinates). A place with
   two ties counts half at each root. Scaled so that their sum is *blood_flow* and summed
   downstream with their steps as in 5, these give the nominal flow of every venous piece, and
   with it the pressure along the venous tree by Poiseuille from 18 mmHg at the disc. The
   arterial tree from 62 mmHg is computed the same way from the flows of 5 and reported, not
   imposed.

**Per field.** A tie is built when its place lies in the built region, with its root, also
when the root lies outside. Unknown: the pressure at every *junction* that a vessel of roles 2
to 12 touches: every node where three or more such vessels meet, every place, every point
where a tie or a link hangs, every arterial root. Given: the demand of rule 3 above as an
inflow at every arterial root (the shares of the places that the ties built in this field
reach from it; for a root within field and margin that is all of them, because a place lies
within 0.6 mm of its root, a tie of at most 0.30 mm and two more places at most 0.14 mm each,
and the halo is 1.1 mm); the pressure of the venous tree at every venous root. The pieces of a
vessel between two junctions are in series: one conductance, the reciprocal of the sum of the
reciprocals. One sparse direct solve. Junctions are put in the order of their places rounded
to 1 nm before the matrix is made. The pressure of a node inside a vessel follows from the two
ends by its share of the resistance; the flow is the same in all pieces of a vessel. Nothing
is removed for lack of flow. (Version 1 made every node of every piece an unknown: 716,000
where 87,000 do for a 6 mm field, 660 MB where 383 MB do; attack, fault 28.)

In the table a node of the trees (of a piece of role 0 or 1) has the pressure of its tree from
the plan: at a node of the node table `tree_pressure`, and along a segment the pressure of its
parent node less (on a vein: plus) the sum over the pieces between of flow over conductance,
with the stepped flows of rule 5. Every other node has the solved pressure. The pressure that
the solve needs at an arterial root is not the pressure that the arterial tree has there,
because flows are given and not pressures. `meta["flow"]` holds, beside the total and the
haematocrits: for every root both pressures (`roots`); the share of arterial roots whose tree
pressure lies below the solved one (`roots_below`); delivered over nominal flow per tile of 1
mm2 on the veins (`delivered`); the lists `places_far`, `repaired` and `unsolved` of 5.1 and
of 3.2, step 8. The pieces of an arterial tie next to its root are where the pressures of the
table do not follow from the flows. In the rig the trees left 14 to 29 mmHg (median of four
eyes) between neighbouring roots, where one bed takes about 12 mmHg and its two ties 5; in one
eye less than 15 mmHg were left at 55 % of the places and less than nothing at 7 % (attack,
fault 30). Nothing in this specification cures that; it is reported (risk 19, question 11).

**Why these conditions** (growth): every boundary condition is local, so the flow of a place
does not depend on the field (99.9 % of segments within 2 %; with the pressure held only where
the box cuts a vein, as in mesh, 45 %, and blood runs away from the disc on 11 to 16 % of the
drawn vein length). The rig put the spread of venous pressure that real trees have between
neighbouring roots (3.4 to 7.5 mmHg) on the draining places of a synthetic bed: SD over mean
0.87 without it, 0.89 with it, no draining place gave blood (attack A4).

**What is conserved.**
- At every node that is not on a venous vessel of the node table: inflow equals outflow to
  1e-9 of the throughput. That includes every arterial node and every arterial root of the
  node table, by rule 5 (no prototype has this: 6 to 50 % of the nodes where beds meet trees
  are out of balance).
- At a venous root the bed delivers what the solve gives, and the tree is labelled with the
  nominal flow. The two agree in sum, not tie by tie. Exact balance on the veins would need
  the flow of the whole eye in one solve, which costs the independence of the field; the
  simpler option is taken.
- Over the eye: the arterial root carries *blood_flow*.

**The two known faults.**
- *Low speed* has three causes, and each is met separately. (1) The unit: networks give the
  mean over the lumen, measurements and the instrument's reference are of red cells: the format
  now names the conversion (factor 1.9 at 6.5 um). (2) The way of the blood in capillaries: set
  by the pitch of the places (5.1), target 19.9 pL/s per capillary within 25 %; the demand of
  a feeding cell is 330 to 500 pL/s in the macula on real trees (attack C3), as assumed. (3)
  The lumen (5.3).
- *Uneven flow* is cured as far as E10 shows it can be, by the layout of the places, by
  putting them on junctions and by taking out cross vessels, and bounded by targets F4 and F5
  of section 7: SD over mean of capillary speed at most 0.90 in beds 1 and 2 and 0.95 in bed
  3, and at most 6 % of the capillary length of a bed below a tenth of its mean speed (the
  prototypes under one physics: 1.2 to 1.4 and 8 to 13 %; measured in people 0.50 and about 2
  % of capillaries without red cells; an isotropic mesh cannot go below 0.53 and 6 %). In the
  rig the superficial bed of four real eyes, alone, with ideal ties and before cross vessels
  are out, has 0.86 to 0.92 and 5.7 to 6.4 % slow; the deep bed on a synthetic mesh 0.90 and
  7.2 %. So in the rig F4 is met without room to spare (0.92, 0.86, 0.89 and 0.91 in the four
  eyes: a mean of 0.895 against a bound of 0.90 on the mean), and F5 is at its bound in the
  superficial bed (5.9, 5.7, 6.4 and 6.1 %: a mean of 6.0 %) and above it in the deep bed. F5
  leans on step 7 of 3.2, which took the slow share of a synthetic bed from 6 to 4.5 % (E10c)
  and has not been run on these beds. Three beds with real ties have not been solved by
  anyone; work package 7 is the test, and its fallback is named there.

## 6. Randomness, independence of the field, variation between eyes

### 6.1 Randomness fixed in the tissue (from growth)

- `seed_key(seed)`: the first 64-bit word of `numpy.random.SeedSequence(seed)`, so that seeds
  of any length are different eyes (the prototypes take the seed modulo 2^63 or 2^64).
- `hash_u64(key, stream, *keys)`: h = mix(key xor mix(stream)); for each integer key k: h =
  mix(h xor mix(k)); mix is the finaliser of splitmix64 (z += 0x9E3779B97F4A7C15; z = (z xor (z
  >> 30)) x 0xBF58476D1CE4E5B9; z = (z xor (z >> 27)) x 0x94D049BB133111EB; z xor (z >> 31)).
  `hash01` = (h >> 11) / 2^53. `hash_normal` = the inverse normal distribution function
  (`scipy.special.ndtri`) of hash01 clipped to [2^-53, 1 - 2^-53]: one hash and one compiled
  routine per number, as units makes its normal numbers; growth takes two hashes, a logarithm
  and a cosine of numpy, whose last digit can depend on the processor.
- `lattice` returns the points (n, 2) that fall in the box and the two indices of the cell of
  each (3.1, step 1). `square_lattice` does the same for a square lattice turned by an angle
  about the origin: cell (i, j) stands at pitch x (i + 0.5, j + 0.5), turned, and is displaced
  by up to `jitter` pitches (uniform in the disc, as in `lattice`: radius jitter x pitch x
  sqrt(u_1), direction 2 pi u_2).
- Keys are identities of the tissue and nothing else: the indices of a lattice cell at absolute
  coordinates, a tissue site with the type of its vessel, the pair of cells of an edge, the
  20 um cell of a crossing, the number of a centre of the ring. Never a row number of the node
  table (growth keys feeding places and crossings by row: a renumbered table gives other
  draws) and never a floating-point number.
- A noise "of a to b mm" is sqrt(2 / 24) times the sum over 24 waves of cos(2 pi (x cos psi +
  y sin psi) / lambda + phi) at absolute coordinates, psi and phi uniform in 0 to 2 pi and
  lambda log-uniform between a and b, all three hashes of (key, stream, wave number) (the form
  of units; unit variance). A noise of several components has one stream for each. It is
  evaluated element by element, not by a matrix product, so that a place gives the same number
  wherever it stands in an array.
- No generator of `numpy.random` is made or used.
- One stream per use, never reused. `tissue.STREAMS` gives each a number, in this order from
  0: `traits`; `ring_noise`; `ring_cells`; per bed 1, 2, 3: `cells`, `cell_keep`,
  `cell_priority`, `cell_thin`, `patch`, `depth_noise` (18 streams); `sleeve_ragged`;
  `rpc_cells`, `rpc_keep` and `rpc_priority` per sheet (9); `rpc_length`; `rpc_join`; `places`;
  `place_move`; `place_pair`; `venous_kind`; `collecting_foot`; `collecting_priority`;
  `crossing`; `swing_side`; `warp_x`; `warp_y`; `lumen`; `edge`; `strand`; `pathway` (47 in
  all). Where one use needs several numbers of one key (the two of a lattice point, the four
  of a centre of the ring, the two directions of `place_pair`), the number of the draw is the
  last key. A new use gets a new name at the end.

### 6.2 Independence of the field

- Per eye and independent of any field by construction: traits, layers, the outline of the
  ring, the cut, the fields of 3.2 (steps 1 to 3), pathways and their kinds, places, ties,
  collecting venules, demands, tree flows and pressures.
- Per field: the meshes, which junction a place is put on, the arterioles and venules inside
  the deep bed, the links of bed 0, courses, lumens, the solve. Every rule has a reach: cells
  about 0.4 mm in the macula and at most 1 mm (3.1); radial capillaries 1.1 mm (three passes
  of half the longest capillary); small parts 0.5 mm; a place to its junction 0.4 mm; cross
  vessels six vessels; arterioles and venules of the deep bed 0.18 mm along the mesh; links
  0.12 mm; courses two vessels; parts without a way 0.3 mm from the rim; the solve about the
  distance between draining places. The network is built on field + margin (0.4 mm) + halo
  (1.1 mm; growth builds 1.15 mm beyond its margin) and saved on field + margin. `halo` is a
  parameter, and test 47 says whether it is wide enough, on three fields.
- Two things are not bounded by the halo and are reported instead of hidden: a place that
  finds no junction within its reach (5.1, item 5: `places_far`), and a part of a bed without
  a root on a vein that reaches from the rim of the built region into what is saved (3.2,
  step 8: `unsolved`). Neither occurred in the rig.
- A network saved for a small field is, piece for piece, the part of the network of a larger
  field (1.2, rule 3).

### 6.3 Variation between eyes

From the engine: landmarks, the zone it keeps free, calibres, the demand of the macula. From
2.3: the pit and its floor, the critical thickness, the scale of the layers and of the nerve
fibre layer, capillary density overall and per bed, capillary lumen, the capillary-free zone,
total flow. From the tissue: every pattern. A wider zone is asked for through layer parameters
(*t_crit*); the zone can widen without the layers changing, as in units. A local change that
no number expresses (a region without capillaries of one bed) is asked for with a subclass of
`Layers` (1.1), from which the plan and the field are both made: the places of that bed in the
region then do not exist, and the network is in place outside the reach of the rules above,
which is what the engineering judge found in mesh and not in growth.

## 7. Targets

Definitions are those of the anatomy judge (`judging/anatomy_code/`), to be ported as
`vnv/capillary_anatomy.py`. "Capillary": a piece of roles 9 to 12; "vessel of bed b": a piece
with that bed label (1.3). "8 eyes": eight grown eyes of average calibre, 4 x 4 mm at (0.5, 0)
unless said. "3 mm at the fovea" and "the temporal field" are the standard fields: 3 x 3 mm at
(0, 0) and at (-4.24, 4.24). The last column says which prototype met the target by the
judge's numbers, and what the rig gave for the rules that no prototype has; "none" marks what
the implementation has to do that nobody has shown. These are diagnostics, each with its
definition; there is no sum of them and none is to be made. No tolerance was widened in
version 2; where the chosen algorithm cannot meet a target the row says "declared miss".

| # | Quantity, and how it is measured on the graph | Target | Tolerance for the mean of 8 eyes | Met by |
|---|---|---|---|---|
| A1 | Length of the vessels of each bed per area, by bed label, in a 1 x 1 mm window at (2, 0): projected centreline length over area | 21.0 / 26.9 / 23.6 / 21.7 mm/mm2 (Chan 2012) | ± 12 % each | growth (22.9 / 25.8 / 24.3 / 21.0) |
| A2 | The same by depth, in the layers of the layer file | same | ± 12 % each | units, growth |
| A3 | Mean area of enclosed loops from wall to wall, per bed, same window | 4,940 / 3,954 / 5,424 / 6,867 um2 (Chan 2012) | ± 25 % each | units; growth in three beds |
| A4 | How closed a mesh is: share of the window inside enclosed loops over what a closed mesh of that loop size gives | 1 | beds 1 to 3: at least 0.85; bed 0: at least 0.60 | beds 1 to 3: growth; bed 0: none (0.15 to 0.21) |
| A5 | Capillary lumen, length-weighted mean and SD within the window | 6.5; 0.9 um | ± 0.4; ± 0.3 | set by parameter |
| A6 | Share of junctions with four or more vessels; capillary length between junctions | three-way junctions; between 40 um (every projected loop closed) and 230 um (tracked segments) | at most 0.10; reported | mesh (0.07); units 0.52, growth 0.19. Here the places have four by rule: 3 to 4 % of the junctions of a bed |
| A7 | Capillary length over chord between junctions, mean per vessel | 1.31 ± 0.40 on chosen segments | at least 1.10 | units (1.12). Rig: 1.05 with units' swing and warp on this mesh, 1.11 with the start values of 3.2, step 9 |
| B1 | Superficial capillary length per area in a 45 um band outside the outline of the ring | 30.3 to 34.0 (Tam 2010) | 28 to 37 | all three (about 35). Rig: 30.5 ± 0.8 |
| B2 | Beds 1 and 2 together: first 200 um outside the outline over the plateau at 400 to 1000 um | 0.78 (Rosen 2019) | ± 0.08 | units (0.85). Rig: 0.67 as version 1 wrote the fill-in, 0.79 ± 0.09 with the start values of 2.2 |
| B3 | Beds 1 and 2 together in the rings 300 to 400 and 400 to 800 um from the centre | 35; 46 (Pinhas 2014, one focus) | ± 20 % | units for the second (28.6; 45.5). Rig: 28 ± 20; 53 ± 5 |
| C1 | Depths at 1 mm temporal: the three highest maxima of the depth profile of all vessels not of the node table, blurred to 6.3 um | 67 / 115 / 157 um (Lavia 2020) | ± 12 um | units (67.6 / 113 / 149) |
| C2 | Separations there by label | 48 / 42 um | ± 8 um | mesh, units |
| C3 | Intermediate bed below 26 % and below 10 % of its plateau on the temporal-superior diagonal | about 6.0 and 8.2 mm | ± 0.8 mm | units, growth. **Declared miss for the second number**: the bed ends at its least length, about 7.0 mm (2.2); the first is expected at 6.4 mm |
| C4 | Bed 0: spacing across the fibres on circles 0.25 to 1.0 mm beyond the disc edge | 30 to 42 um (Yu 2015) | inside | growth (31 to 33) |
| C5 | Bed 0: share of its length below the NFL/GCL border | 0 | at most 1 % | mesh (0.4 %) |
| C6 | Capillaries on the nerve head | present | more than 5 mm/mm2 | units |
| C7 | New. Share of the temporal field on which the deep bed is built, and the intermediate bed at 6 mm temporal, in the eyes with the largest *t_crit* of the eight and in one made with *t_crit* at + 2 SD | 1; present (Lavia 2020: the deep bed at 0.83 of its plateau at 8 mm) | at least 0.99; present | rig: 1.00 in four eyes, among them one with 84.5 um (version 1 as written: 0.04 to 0.83) |
| D1 | Zone area over at least 200 eyes that are not grown (outline R_w of 2.4, item 2) | 0.278 ± 0.101 mm2 (Linderman 2018) | mean ± 0.025; SD 0.08 to 0.12 | all three. Rig: 0.265 ± 0.104 |
| D2 | Acircularity of the polygon through the innermost capillaries at 10 um; axis ratio; interquartile range of the long axis | 1.13 to 1.19; 1.19 ± 0.12; 47.6 degrees | 1.10 to 1.22; 1.12 to 1.24; 40 to 56 | units, growth |
| D3 | Deepest point of any vessel, drawn or made, inside the declared outline | 0 | at most 3 um | none (20 to 37 um). Rig: no drawn wall nearer than 30 um to a node of the ring in 8 eyes |
| D4 | Inner retina at the innermost capillary, over eyes | 68 and 66 ± 9 um (Chui 2014) | mean 62 to 72 | by construction |
| D5 | Largest circle that fits the zone of each bed label | 515 / 522 / 740 um (Bonnin 2024, 10 eyes) | ± 120 um; weigh lightly | units (519 / 623 / 695) |
| D6 | New. The terminal ring is one closed chain of capillaries of role 10 | yes | every eye | rig: 8 of 8 (version 1's rule with cells behind the ring: 7 of 8) |
| E1 | Tips of kept and pathway vessels in the field with no root within 30 um | 0 | 0 | none exactly (units 0 to 2 %). Rig (plan of 4 eyes): no arterial tip, 0 to 1 % of venous tips before kind "D" without a foot became "S" |
| E2 | Arterial pathways with a tie, by the first bed that their blood meets, superficial : intermediate : deep | 79 : 21 : 0 (An 2020) | ± 7 points | units, growth (by hash). Rig: 81 to 84 : 16 to 19 : 0 |
| E3 | Share of the inflow of bed 3 that does not come through a diving arteriole | 0 where bed 2 exists | at most 1 % | units, growth |
| E4 | Collecting venules per mm2 of the ring 0.5 to 1.4 mm; their lumen | 3.5 to 4.3; 18.8 ± 4.0 um | 3 to 5; 15 to 21 | all three; mesh and growth. Rig: 3.4 at a least distance of 0.25 mm, 4.3 at 0.15 mm |
| E5 | Venous pathways that carry blood of bed 3 | 35 to 39 % | 28 to 46 % | mesh (36 %). Rig: 44 to 52 % of the pathways of the node table with a tie, 25 to 28 % if every tie on a kept vein counts as a pathway; the judge's definition lies between; knobs: `venous_kinds`, `collecting_cover`, `collecting_apart` |
| E6 | Pathways per mm2: parts thinner than 20 um that leave a vessel of 20 um or more, with something attached; feeding, draining | 9 to 11.6; 10 to 11 | 7 to 13 | none (4.5 to 7.2). Rig: 7.6 and 8.5 on average of 4 eyes (6.0 to 9.3; 7.1 to 10.1) |
| F1 | Nodes not on a venous vessel of the node table out of balance by more than 1e-9 of their throughput | 0 | 0 | none (arterial tree nodes are out of balance in all) |
| F2 | Blood delivered to the veins over nominal, per tile of 1 mm2 | 1 | 0.9 to 1.1 | new |
| F3 | Flow per capillary within 0.75 mm of the fovea (mean per vessel between junctions); speed of red cells there | 19.9 pL/s; 1.18 to 1.49 mm/s | ± 25 %; 1.0 to 1.6 | flow: mesh, units; speed: none (0.54 to 0.99) |
| F4 | SD over mean of capillary speed per vessel between junctions, per bed | 0.50 ± 0.056 (Bedggood and Metha 2012) | at most 0.90 (beds 1, 2), 0.95 (bed 3) | none (0.87 to 1.16; 1.2 to 1.4 under one physics). Rig, single beds with ideal ties, cross vessels not yet out: bed 1 of four eyes 0.86 to 0.92; bed 3 on a synthetic mesh 0.90 |
| F5 | Share of the capillary length of a bed below a tenth of its mean speed | about 2 % of capillaries without red cells | at most 6 % | none (8 to 13 % under one physics). Rig as F4: bed 1 of four eyes 5.7 to 6.4 % (mean 6.0 %); bed 3 on a synthetic mesh 7.2 % |
| F6 | Speed in bed 3 over that in beds 1 and 2 | 0.7 (Hwang 2023) | ± 0.15 | units (0.79) |
| F7 | Pressure from the arterial roots to the venous roots, flow-weighted; share of arterial roots whose tree pressure lies below the solved one | order of 5 to 15 mmHg; no measurement in man | reported, with the highest node pressure | none (20 to 27) |
| F8 | Ties on veins that give blood to the beds | 0 | at most 1 % | mesh; growth 1.6 %, units 3.8 % |
| F9 | New. Mean speed in the terminal ring over that of bed 1 at 400 to 1000 um outside it | about 1 (no measurement; the ring is not dimmer than the bed in images) | at least 0.6 | rig, four eyes: 0.72, 1.12, 0.71, 0.83 (version 1 as written: 0.37 to 0.66) |
| G1 | 3 mm at the fovea: artery-vein crossings among kept vessels | 17.2 ± 8.4 marked on 39 images (ROSE-O: Ma 2021, Hao 2022, doi:10.5281/zenodo.12775880) | 10 to 28 | none (80; every design adds its own) |
| G2 | Same field: crossings between any two vessels of kinds 1 and 2 with lumens of 15 um or more | same | 10 to 28 | none |
| G3 | Kept arterioles and venules across the 1.2 mm circle | 9 pairs; 7 on OCTA | reported; expected 14 pairs: a declared miss | none |
| G4 | Pairs of an artery and a vein of the node table whose lumens overlap in space | 0 | 0 | none exactly (units 0 to 2 per field) |
| H1 | Capillary length inside the lumen of a kept or pathway vessel | 0 | 0 | none (29 to 56 mm in a 6 mm field) |
| H2 | Length of kept and pathway vessels whose wall is below z_inl_opl | 0 | 0 | none (6 to 18 % in a peripheral field) |
| H3 | Length taken out as small parts and as parts without a way (3.2, steps 6 and 8), over the capillary length of the field | 0 | at most 0.5 % | new. Rig: about 0.3 % (small parts of bed 1); version 1 as written: about 3 % |
| H4 | New. Places of the plan in field and margin that found no junction within `place_reach` | 0 | 0 | rig: none of about 11,000 in 16 fields (two beyond 0.30 mm) |
| H5 | New. 3 mm at the fovea: share of the length of bed 1 in its largest connected part | near 1 | at least 0.95 | rig: 0.98 to 0.996 (version 1 as written: 0.57 ± 0.13). Other fields: reported; an artery across a field cuts the bed |
| I1 | Beside kept arteries of 20 to 70 um: superficial capillary length within 20 um of the wall over the plateau | near 0 | at most 0.10 | units (0.02 to 0.04). Rig: 0.04 / 0.01 / 0.03 |
| I2 | The same arteries: width of the zone by the length that is missing; spread of it between the classes 20 to 30, 30 to 45, 45 to 70 um | 36 to 39 um a side (Tang 2021); none | 25 to 45; at most 8 um | units (25 to 30; flat). Rig: 35 / 39 / 42 |
| I3 | Beside pathway vessels: distance from the wall at which the density reaches half of its plateau | 0 | at most 5 um | none (no design has them). Rig: 0 |
| I4 | New. Beside kept veins under 45 um: the same distance | 0 (research table: no zone beside veins) | at most 5 um | rig: 0 (version 1 as written: 13 to 17 um) |
| J1 | Two fields of one eye: pieces of the smaller without the same piece in the larger; with another lumen; pieces of the smaller field proper with a flow more than 2 % off | 0; 0; at most 0.1 % | as stated | growth (0; 4 pieces of 42,589; 0.08 %) |
| K1 | New. Between 1 and 3 mm from the fovea: share of the deep bed that lies in the slab a device calls deep, by the rule of each preset and the layer file. Reported beside it: the slab of the intermediate bed | 1 | at least 0.95 for each rule | rig: 0.999 (Zeiss, with `z_rpe`), 1 (Topcon), 1 (Optovue); with Bruch's membrane in the place of `z_rpe` 0.40 for Zeiss. Intermediate bed: superficial slab of Zeiss and Topcon, deep complex of Optovue |

The slab rules for K1, as the instrument prototype has them from the sources of the research
notes (depths in the names of the layer file; an offset is added downward):

| Preset | Superficial slab | Deep slab |
|---|---|---|
| Optovue (AngioVue) | `z_ilm` to `z_ipl_inl` - 9 um | to `z_opl_onl` + 9 um |
| Topcon (Triton) | `z_ilm` + 2.6 um to `z_ipl_inl` + 15.6 um | to `z_ipl_inl` + 70.2 um |
| Zeiss | `z_ilm` to 0.7 (`z_rpe` - 110 um) | to `z_rpe` - 110 um |

## 8. Tests

Each is a function of a test file. Version 1 ran nearly all of them on one field of 1.2 mm at
the fovea, which holds no bed of the nerve fibre layer, no disc, no thin bed, no vessel near
the limits in depth and in most eyes hardly a kept artery, so that many passed empty (attack,
fault 24). There are now three fixtures of one grown eye, built once per test session:

- **fovea**: 1.2 x 1.2 mm at (0, 0);
- **disc edge**: 1.5 x 1.5 mm centred on the temporal edge of the disc (disc centre less one
  disc radius in x);
- **periphery**: 1.5 x 1.5 mm at (-4.24, 4.24).

The eye is chosen and pinned in work package 9 so that the fovea fixture holds at least 1 mm
of kept artery of 20 um or more, the disc-edge fixture all three sheets of bed 0 and a vessel
thinner than 60 um across the disc edge, and the periphery fixture a kept vessel whose wall
by rule 2 of 3.4 lies below z_inl_opl - 6 um. A test that needs something a fixture lacks
fails; it does not pass empty. "network" is `capillaries.network` on a fixture; "all three"
means the test runs on each.

**tissue** (`tests/test_retina_tissue.py`)
1. `hash_u64` of fixed keys equals pinned numbers (catches any change of the hash).
2. `seed_key` differs for seeds 1, 2^63 + 1, 2^64 + 1 and 10^30.
3. `lattice` and `square_lattice` of a box are the points of a larger box that fall in it,
   exactly.
4. `noise` of a point is the same number wherever the point stands in the array.
5. The module holds no call that makes a generator (`default_rng`, `RandomState`, `Generator`).
6. The names of `STREAMS` are those of 6.1 in their order, each number once.

**layers** (`tests/test_retina_layers.py`)
7. Boundaries are in order at 10,000 random places of 20 eyes, the outer ones included; all
   thicknesses positive.
8. The inner retina on `zone_radius` is *t_crit* to 1e-6 mm wherever the cap does not act, and
   `zone_radius` <= 0.93 `avascular_zone_radius` everywhere; `zone_radius(theta, 20)` and
   `(theta, 32)` are closed lines outside it.
9. Sector means of 40 eyes are within 4 um of Najeeb's table in every ring sector of every
   layer (pinned from E7: largest today 3.8), and the distance from `z_elm` to `z_bm` is
   within 3 um of 89, 81 and 79 um in the centre, the inner and the outer ring.
10. Traits of a seed are the same with the grown state and with `plexus.eye_anatomy(seed)`;
    and an eye grown with `faz_radius` 0.5 has the pit of that parameter (its `sigma` at the
    fovea is *pit_width* R_e / 0.5), which a copied constant would miss.
11. `plexus.run(seed)` and the node table are bit for bit the same before and after a
    `Layers` and a `network` of that seed; the state of the engine's generator is unchanged.
12. An unknown parameter name, a string for a number and a list of another length raise
    `ValueError`.
13. `bed_present` of beds 2 and 3 is true at (-6, 0) and of bed 3 at (-8, 0) in a model with
    *t_crit* at 85 um and `layer_scale` at exp(-0.1) (the retina is thinner there than
    *t_crit* + 32 um); the levels of the sheets of bed 0 are continuous in the thickness of
    the layer (no step above 2 um per um of thickness); `vessel_depth` of a vessel of 12 um
    along a straight line through the edge of the disc changes by less than 20 um between
    places 12 um apart (version 1 stepped by 118 to 151 um there: attack, fault 17).

**hemo** (`tests/test_retina_hemo.py`)
14. A ladder of known conductances gives the pressures of the closed form.
15. Relative viscosity at 6 um and haematocrit 0.45 is 10.0 within 0.1 (Secomb and Pries).
16. A component without a fixed node is returned as not solved, not as a wrong number.

**beds** (`tests/test_retina_beds.py`)
17. `plexus_mesh` on a uniform density: length per area is 1.945 sqrt(n) within 3 % from 11 to
    44 mm/mm2 and within 6 % at 5 mm/mm2; every junction has three edges away from the border
    of the box.
18. With a density that falls from 30 to 5 mm/mm2 across the box: the mesh of a box agrees
    with the mesh of a box 1 mm larger, in the part of the smaller box more than 0.6 mm inside
    it: same edges by their pair of cells, same junction places to 1e-9 mm. (Version 1 tested
    a uniform density, where the reach is smallest.)
19. No edge runs between two empty cells; every edge between an empty cell and a cell of the
    bed is flagged as a border edge with the centre of its empty cell, and the border edges
    about an empty region are closed chains.
20. With two rows of `always` points by the rule of 3.2, step 4, on a circle and on an outline
    with bends of 0.1 mm radius, and cells of the bed behind them: the border edges whose
    empty cell lies inside are one closed chain within 30 um of the outline.
21. `radial_bed`: no two capillaries of a sheet nearer than their gap side by side; none
    present where `present` is false.
22. The sleeve of 3.2, step 3, on a straight line through a uniform bed, with R + c = 40 um
    (kind 1 within 40 um of the line, kind 3 within 12 um, kind 2 within 92 um): no point of an
    edge lies nearer than 30 um to the line.

**fields** (`tests/test_retina_fields.py`)
23. Every segment of the node table is either kept or pathway by its flow; the cut does not
    depend on the calibre trait: a seed grown with `eye_caliber_sd` 0 and with 0.2 has the
    same flag for every row that has a site, compared by (site, type) (the two node tables
    have another number of rows: attack, fault 26).
24. The outline of the ring is a closed polygon that does not cross itself and whose area is
    within 3 % of that of R_w in an eye whose vessels do not move it; no piece of a drawn
    vessel has its wall nearer to it than 30 um; for a seed that has a twig inside
    R_w (seed 3003 of the rig is one) the outline differs from the one made without the node
    table, by the share and the distance that `meta["avascular_zone"]["moved_by_vessels"]`
    reports.
25. `kind` of bed 1 on the fovea fixture: 0 at every place within 60 um of a kept vein that
    lies farther than 0.3 mm from every kept artery and from the outline of the ring; 0 at
    every place within 60 um of a piece of a kept artery that lies within 50 um of the
    outline, as far as the place is farther than 46 um from the outline itself; where
    `target_length` is 0 the kind is 1, or 2 in the band about the outline; where it is
    positive the kind is 1 or 3 only within R + c of the axis of a kept artery.
26. `fields` does not import `wiring` or `capillaries` (the import graph of 1.1).

**wiring** (`tests/test_retina_wiring.py`)
27. Feeding and draining cells alternate; every place of the plan can hold a place by 5.1,
    item 2; every place has a tie or is listed as dropped; no tie is longer than its reach;
    no tie passes inside the outline of the ring.
28. Over 20 eyes the venous kinds drawn have their shares within 0.03 of the table. (The
    share of arterial pathways that dive straight is target E2, not a test: it is no longer
    drawn.)
29. Arterial tree flow: at every arterial node of the node table, and at every root, flow in
    equals the flows of the children plus the demands that enter there, to 1e-12; the root of
    the tree carries *blood_flow*.
30. The plan of an eye is the same object whatever field is asked for afterwards.
31. A node table with its rows in another order gives the same plan (pathway names, kinds,
    places, roots), and a network of the fovea fixture from it has the same crossings with the
    same vessel on top.
32. The order of 5.2 needs nothing from a later step: the plan made with the collecting
    venules, then the feeding ties, then the draining ties is the same when the feeding and
    the draining ties are made in the other order.
33. A plan made with a subclass of `Layers` that takes bed 3 away from a disc of 0.3 mm has no
    place and no foot there and the same places of beds 1 and 2 as the plan without it.

**capillaries** (`tests/test_retina_capillaries.py`)
34. `validate` passes on all three: ids valid, no piece of no length, no piece twice, no node
    unused, dtypes and roles as in 1.3, `kind` and `bed` as their definitions.
35. Pieces of roles 0 and 1 lie on the segments of the node table (within 1e-9 mm) with its
    radii, and cover all of their length inside field and margin (all three).
36. No node with one vessel inside field and margin, but for the tips of the node table and
    the two nodes of the node table that have no parent; no tip without a root within 30 um
    (E1) (all three).
37. Every piece that is not of the node table is joined to a drawn artery and to a drawn
    vein (all three).
38. F1 on all three; every piece has a finite flow; in every piece of roles 2 to 12 the flow
    is what the law of 5.4 gives for the pressures of the table (to 1e-9 of the flow), but
    for the pieces of an arterial tie between its root and its first junction.
39. No piece of any role but 0 and 1 inside the ring polygon, and no piece of roles 0 and 1
    with its wall inside it (D3); the ring is one closed chain (D6) (fovea).
40. H1, H2 and G4 on all three, as counts that must be 0; on the periphery fixture at least
    one kept vessel has a negative depth less radius, and `z_ilm` is negative there.
41. Every node of bed b lies between the boundaries that 2.2 names for it (all three; on the
    disc-edge fixture bed 0 has nodes of three sheets).
42. No junction of roles 2 to 12 has more than three vessels, but for the places, which have
    four, and the feet of collecting venules.
43. Every place of the plan inside field and margin is a junction of its bed with its tie;
    `places_far`, `repaired` and `unsolved` of `meta["flow"]` are empty on all three (H4).
44. A network made with a plan and a `layers` argument of another model raises `ValueError`.
45. Twice in one process and in two processes with different hash seeds: identical bytes.
46. `flow=False` gives the same geometry and lumens as `flow=True`.
47. On each of the three fixtures, the field against a field twice as wide about the same
    centre: J1. (Version 1 compared two fields at the fovea, where the reach of every rule is
    smallest.)
48. With `NPY_DISABLE_CPU_FEATURES` set to drop AVX-512 where the processor has it: the same
    rows, values within the tolerances of 1.2 (the test that units fails). Where the processor
    has no such feature the test is skipped, not passed.
49. A pinned network of the fovea fixture: the hash of what is whole (the names of the
    strands, roles, beds, kinds, the pairs of nodes of the graph by their names) equals a
    pinned number, and places, lumens and flows agree with a stored table to the tolerances
    of 1.2 (to catch a change of scipy's triangulation or solver; a hash of rounded numbers
    would differ between code paths of numpy though nothing is wrong: attack, fault 25).
50. `check_field` accepts the four standard fields of 1.1, a 6 mm field on the disc and a 12
    mm field at the fovea, and raises `ValueError` for a field at (13, 3) and for a 12 mm field centred
    between fovea and disc; `network` of the temporal field runs and reports `to_fine_edge`.
51. With a subclass of `Layers` that takes bed 3 away from a disc of 0.3 mm (and the plan made
    from it): the capillaries of beds 1 and 2 are the same piece for piece in place and lumen;
    bed 3 is the same from 0.7 mm outside the hole; `network` does not raise.
52. I1 on the fovea fixture as a bound: beside its kept arteries of 20 um or more the
    capillary length of bed 1 within 20 um of the wall is below a fifth of the plateau (the
    target is a tenth; the test is there to catch a sleeve that leaks, as growth's does); and
    I4: beside its kept veins the bed reaches half of its plateau within 10 um of the wall.
53. The layer grid holds the eleven arrays of 1.3 in order of depth at every grid point; by
    each of the three slab rules of section 7 at least 95 % of the length of the deep bed of
    the periphery fixture lies in the deep slab (K1 itself is measured between 1 and 3 mm, in
    the report).

**targets** (`tests/test_vnv_capillary_anatomy.py`)
54. Each measuring function of section 7 on a synthetic network with a known answer (a
    honeycomb of known length per area and loop area; a ladder of known speeds).
55. The functions reproduce the anatomy judge's numbers on one network of each prototype kept
    as test data (outside the package if it is large).

## 9. Work packages

Order: 0 to 3 at once; then 4, 5 and 10 at once; then 6 (needs 4); then 7 (the gate; needs 1,
2, 5, 6); then 8; then 9; then 11; then 12.

| # | Package | Files | In, out | Tests | Can run beside |
|---|---|---|---|---|---|
| 0 | Engine interface | `retina/plexus.py`, `retina/__init__.py`, `tests/test_retina_engine.py`, `docs/model.md` | adds `site_demand` and `eye_anatomy`; documents them and `state["seed"]`, which the state holds today without the interface naming it; no eye changes | existing engine tests; two new ones; `eye_anatomy(seed)` equals `run(seed)["anat"]` for 20 seeds | 1, 2, 3 |
| 1 | `tissue.py` | `retina/tissue.py`, `tests/test_retina_tissue.py` | start from growth's `tissue.py` (119 lines); replace its three uses of `default_rng` by hashes; add `seed_key`, `square_lattice`, the list of streams | 1 to 6 | 0, 2, 3 |
| 2 | `hemo.py` | `retina/hemo.py`, `tests/test_retina_hemo.py` | growth's `hemo.py` nearly as it is (98 lines) | 14 to 16 | 0, 1, 3 |
| 3 | Format | `retina/interchange.py`, `tests/test_retina_interchange.py` | `save`, `load`, `validate` of 1.3; round trip | 34 on hand-made tables; round trip bit for bit | 0, 1, 2 |
| 4 | Layers | `retina/layers.py`, `tests/test_retina_layers.py` | section 2 but 2.4, item 3: units' closed forms as a class with a checked parameter dictionary; `bed_present` and `bed_length` kept apart; the outer boundaries; fibre axis of growth | 7 to 13 | 5, 10 |
| 5 | Bed generators | `retina/beds.py`, `tests/test_retina_beds.py` | 3.1 and 3.6 (items 1 to 6) as pure functions of fields; start from growth's `foam`, `hard_core`, `keep_apart`, `radial_capillaries` | 17 to 22 | 4, 10 |
| 6 | Fields | `retina/fields.py`, `tests/test_retina_fields.py` | the parameter dictionary with its checks; section 4 (the cut), 3.4 rules 1 and 2 (pieces and their depth), 2.4 item 3 (the outline of the ring), 3.2 steps 1 to 3 | 23 to 26 | 5, 10 |
| 7 | **Wiring experiment (a gate)** | a script and a note under `docs/vnv/` or the scratchpad; no package code beyond 1, 2, 4, 5, 6 | on three grown eyes, a 3 mm field at the fovea and the temporal field: beds 1 to 3 from 5 with the fields of 6, places of 5.1 on junctions, the ties of 5.2 as straight vessels with their lumens (feeding cells take tips first; bare tips take over), terminal arterioles and converging venules along the deep mesh, one solve. Report F3, F4, F5 **bed by bed**, F7 and F9, for pitches 0.18, 0.25, 0.30 and jitters 0.2 and 0.3, with and without step 7 of 3.2, and the loop areas and closedness after step 7 (A3, A4); E1, E2, E4, E6 of the plan | passes if F4 and F5 hold in every bed at a pitch at which F3 holds. If one bed fails, the note says which and by how much, and that bed alone is reconsidered. If all fail: take the places of growth (arterial nodes that carry tissue, thinned to 0.11 mm with tips first; venous ones no nearer than 0.108 mm to a feeding place), keep everything else, and write into the documentation that flow is as uneven as in the prototypes | after 1, 2, 4, 5, 6 |
| 8 | The plan of an eye | `retina/wiring.py`, `tests/test_retina_wiring.py` | 5.1 (items 1 to 4), 5.2 (items 1 to 6, 9), 5.4 "per eye", with what the gate decided | 27 to 33 | - |
| 9 | One field | `retina/capillaries.py`, `tests/test_retina_capillaries.py`, the fixtures | 3.4 rules 3 to 7 (crossings, limits, the inner surface); 3.2 steps 4 to 11; 3.6 item 7; 5.1 item 5; 5.2 items 7 and 8; 5.3; 5.4 "per field"; tables, layer grid and meta | 34 to 53 | 10 |
| 10 | Targets | `vnv/capillary_anatomy.py`, `tests/test_vnv_capillary_anatomy.py` | section 7 as functions on (nodes, segments, meta, layer grid); a port of the anatomy judge's code with its self-tests; the new targets C7, D6, F9, H4, H5, I4, K1 | 54, 55 | 4 to 9 |
| 11 | Calibration and report | a command `vnv_capillary_report` in `vnv/`, a section of `docs/validation.md` | 8 grown eyes and 200 that are not grown: the table of section 7 with tolerances; calibrates only the parameters marked "cal" in the appendix, in this order, and says so: `length_*` on A1 (after the courses); `rise_*` on B2 and B3; `cross_score` per bed on the share removed; `swing` and `warp` on A7; `collecting_apart` and `collecting_cover` on E4; `tip_reach` on E2; `free_zone` on I2; the spread of *nfl_scale* on Najeeb's SD. Writes pictures of a superficial slab with its capillary-free zones and of a deep bed alone for the next panel | the report runs; no target is made a test threshold beyond the invariants | - |
| 12 | Into the simulation, documentation | `components/` (an observer option that writes networks of listed fields), `model_spec.yaml`, `setup.py`, `MANIFEST.in`, `docs/model.md`, `CLAUDE.md`, `README.rst` | configuration defaults generated from the two dictionaries; counts of tests and parameters in the documents | `tests/test_packaging.py`; a `simulate run` with one field | - |

Sizes to expect, from the prototypes: 1 and 2 about 250 lines together; 4 about 400; 5 about
500; 6 about 300; 8 about 600; 9 about 1,000; 10 about 1,600 with its tests. Cost: the plan of
an eye is cheap (61,700 rows, 3.4 m of vessel, 320,000 pieces of 12 um; the rig makes the part
of it within 3 mm of the fovea in a few seconds). Three planar beds over 37 mm2 take 1.5 s in
growth and 3 to 10 s in the rig for a 3 mm field; without growth's remodelling a 3 mm field
should take 5 to 10 s and under 500 MB. For a 12 mm field the built region is 15 x 15 mm:
about 1.9 million pieces of capillary and 240,000 junctions; with the solve on junctions (5.4;
measured for 9 x 9 mm: 87,000 unknowns, 0.3 s, 383 MB) it should stay under 1.5 GB, which is
to be measured in work package 9 and is a limit to respect on a machine that shares its
memory.

## 10. Open risks, and questions for the owner

### Risks

1. **The lattice of places is the centre of the flow design and no prototype has it.** It was
   tested on a synthetic single bed with ideal ties (E10) and, in the rig, on the superficial
   bed of four real eyes alone (SD over mean 0.86 to 0.92 against a bound of 0.90, and 5.7 to
   6.4 % slow against a bound of 6 %, before cross vessels are out). On real trees, in three
   beds at once, with ties of real length and a superficial bed that is open along its
   arteries, nobody has solved a flow. Work package 7 is the gate and names the fallback.
2. **Even at its best the flow stays more uneven than measured** (expected 0.8 to 0.9 against
   0.50), and the instrument dims slow capillaries. An isotropic mesh cannot go below 0.53. If
   the pictures still show gaps, the next step is a mesh whose cells are long along the way of
   the blood (the direction field of 3.1 exists for it), not a lumen rule.
3. **The rule for cross vessels in its local form is untested**, and its effect on loop areas
   and closedness is unknown (A3, A4). The targets F4 and F5 lean on it for their last 0.06.
4. **The look.** The panel names "regular polygons" for every simulated bed, the stand-in's
   even honeycomb worst. A honeycomb of hard-core cells is regular; what works against it here
   (density noise, removed cross vessels, stretch, courses) is set by assumption. The courses
   now have twice the swing and half as much warp again as in units, to reach the measured
   length over chord on a mesh of short vessels: nobody has seen them. No panel has seen any
   of it, nor the arterioles and venules inside the deep bed, nor one deep bed alone.
5. **The bed of the nerve fibre layer** as a closed mesh (A4, bed 0): no design has one; the
   joins of 3.6 are a guess from one loop area. Its links to the superficial bed, its places
   and ties on the nerve head and the end of a capillary before a drawn vessel are untested in
   any prototype and in the rig.
6. **The superficial bed by label is 10 um shallow in all three designs** (57 to 58 against
   67); by the source's method units is on target. If slabs are cut at fixed offsets this
   matters.
7. **The pit of units** varies too little in slope, and its zone depends on the critical
   thickness more than measured (2.4).
8. **Drawn vessels above the inner surface.** Where the inner retina is thinner than a wide
   vessel (arcade vessels of 95 um in 100 um of inner retina at 6 mm), the vessel rises above
   the ILM of the layer model (3.4, rule 5): 18 to 24 % of the kept vessel length of the
   temporal field in the rig. `z_ilm` gives the instrument a surface for it, of a minimal
   shape that nobody has rendered; the instrument prototype starts its slabs at depth 0 and
   would cut such vessels off.
9. **Rows and memory.** Kept vessels in pieces of 12 um and capillaries in pieces of 10 um give
   about 170,000 pieces for a 3 mm field (units) and about 1.9 million for the built region of
   a 12 mm field; expected under 1.5 GB with the solve on junctions, not measured.
10. **Determinism across versions of scipy** (Delaunay, SuperLU) was not tried by anyone; test
    49 is there to catch it, not to prevent it.
11. **The engine has moved under the prototypes once already** (3 December). Only public
    functions are used; work package 0 has to be merged before 4.
12. **Veins are labelled with a nominal flow** that the beds deliver only in sum (F2).
13. **Which fields.** On the nerve head there is bed 0 only. No field outside the fine part of
    the retina: a 12 mm field at the fovea is accepted, one centred between fovea and disc is
    not (the engine's `fine_axes`). In the part of a halo that lies outside the fine part the
    beds have no places; what is saved lies at least 0.2 mm inside.
14. **The evidence itself.** Eight eyes per design; raters that are AI models; two of the three
    judges did not look through an instrument. The anatomy numbers quoted for a part hold for
    the design it comes from, not for the combination specified here. The rig that tested the
    combination (the reader's and its extension) is not the package: it stops before the cross
    vessels, the courses, bed 0 and the solve in three beds; its flows are of single beds with
    ideal ties; its eyes are eight (24 for one count, four for the plan).
15. **Counts that stay wrong**: 14 pairs of kept vessels across the 1.2 mm circle against 9
    (G3); the calibre hierarchy of the node table (smooth tubes of few calibres, named by all
    raters) is the engine's and is not touched here.
16. **The capillary-free zone.** It is made in a new way, shown in the rig beside arteries
    (I1 to I3 met on eight eyes). Three things follow from it that nobody has judged: the
    superficial bed is open along every kept artery, so an artery that crosses a field cuts
    the bed in two (largest part 0.24 to 0.98 of the bed in disc and temporal fields); the
    sleeves take 13 to 24 % of the bed, which the calibration has to give back; and the
    capillary that borders the zone runs beside the artery as an unbroken line, where a real
    border is made of the ends of loops. Opening that line was tried and makes the zone two to
    three times too wide (X10). The picture `judging/answer_work/x10_4242_chains.png` goes to
    the next panel.
17. **A collecting venule (18.8 um) is wider than the twig it enters** (10 to 17 um), because
    the thin venules of the node table follow flow and histology's are wider than their flow
    asks. The trunk is a dot in a slab, so it may never show; if it does, the choices are a
    limit on the trunk (units has one in effect and misses the lumen: 14.3 um) or letting it
    enter the nearest kept vein.
18. **The thin end of the intermediate bed is not drawn.** The bed ends where its target falls
    to 5 mm/mm2, about 7.0 mm on the temporal-superior diagonal, because the generator cannot
    make a mesh thinner than that; measured, it fades to a tenth of its plateau at 8.2 mm
    (target C3, a declared miss of about 0.4 mm beyond its tolerance). What is missing is 2.4
    to 5 mm/mm2 of single capillaries on a ring about 1.2 mm wide. No rater has looked at a
    field there.
19. **The trees leave less pressure than the beds need in some eyes.** Flows are given where
    beds meet arteries, so the pressure of an arterial root in the table (from the tree) and
    the pressure the solve needs there differ; in one eye of four the tree had less than the
    venous side at 7 % of the places. Reported per field (`roots_below`), not cured; whoever
    uses pressures has to know it (question 11).
20. **The lattice shows.** With a jitter of 0.2 the feeding places as drawn keep 0.45 to 0.59
    of the first peak of a perfect lattice (rig X3b), after sleeves and junctions have moved
    them. A network trained on the pictures could learn the period from the ends of the ties
    and from the dots of the diving arterioles. More jitter costs evenness (0.3: + 0.03 in SD
    over mean, peak 0.29 to 0.47).
21. **Tips first, and the take-over, are new.** Shown in the rig on the plan of four eyes, with
    no flow solved. The share of arterioles that dive straight is now an outcome (16 to 19 %
    against 21 %); the take-over draws 1.8 to 2.1 diving arterioles per mm2 that run 0.2 mm at
    the level of the twig before they dive; ties to tips are 0.11 to 0.13 mm long in the
    median. Nobody has seen them in a slab.
22. **Where the Zeiss rule cuts depends on 20 um that are assumed** (the distance of the
    surface a device fits from Bruch's membrane): with 20 um the deep bed lies 12 um below the
    cut and wholly in the deep slab, with 0 um the cut passes through the bed (K1; question 4).
23. **The deep bed is fed at about 6 places per mm2**, with arterioles along its mesh: on a
    synthetic mesh SD over mean 0.90 against a bound of 0.95, and 7.2 % slow against a bound
    of 6 %, before cross vessels are out; untested on a bed whose places follow real feeding
    cells.
24. **The instrument prototype cannot read what this specification writes**: it has flat
    layers of its own, a fixed volume and slabs from depth 0 (1.3). Until it reads the layer
    file, no picture is a picture of this specification's depths.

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
   7 fails or takes long?
4. **What a "deep slab" is, and which surface a Zeiss device fits.** The panel's deep tiles
   held the intermediate and the deep bed; by the presets' own depth rules the intermediate
   bed lies in the superficial slab of Topcon and Zeiss and in the deep complex of Optovue.
   Which labels and slabs should the dataset carry: beds, device slabs, or both? And the Zeiss
   rule counts 110 um up from a fitted surface: this specification assumes that surface 20 um
   above Bruch's membrane, which puts the deep bed in the deep slab; if it is Bruch's membrane
   itself, the rule cuts through the deep bed, and either the layer model or the preset's rule
   has to give before deep slabs are rendered for Zeiss.
5. **The lumen.** 6.5 um is chosen for the speed of red cells; histology has 6.9 to 8.3, and
   Chan's area fractions are met only with 8.3. Is the living lumen the right one for the
   images?
6. **Two functions added to the engine's public interface, and one entry of the state named
   in it** (`site_demand`, `eye_anatomy`; `state["seed"]`: work package 0), with their place in
   `CLAUDE.md` and `docs/model.md`: agreed?
7. **A cut on flow changes what "drawn" means** in the 3D network while the node table and the
   fundus validation stay as they are. Is one eye with two readings of its thin twigs
   acceptable in the documentation?
8. **The next panel**: one tile per simulated eye, slabs cut by depth with the network's layer
   file, the deep bed alone beside the deep complex, a rendering at full signal beside the one
   with speeds, the same for the control, and a superficial slab that shows the border of the
   capillary-free zone. Human graders, or AI raters again?
9. **Variation not modelled**: age, sex, axial length, left eyes, fellow eyes. Needed for the
   first dataset?
10. **The ROSE-O counts** (17.2 crossings, 80.5 bifurcations, 4.4 mm/mm2 of vessel drawn wide)
    are used here as targets: numbers measured on ROSE (Ma et al. 2021, Hao et al. 2022,
    doi:10.5281/zenodo.12775880), which may be published with that citation. No image or label
    of ROSE is in this document or in anything it asks to be built.
11. **Pressures.** Where the trees leave less pressure than the beds need (risk 19), should the
    total flow of the eye give, or the calibres of the pathway vessels in the network (the node
    table staying as it is), or is a table whose arterial pressures are the trees' and whose
    flows are the beds' acceptable as long as it says so?
12. **The thin end of the intermediate bed** (risk 18): is a bed that ends at 7 mm acceptable
    for the first dataset, whose fields are 3 and 6 mm at the fovea, or should single
    capillaries between the superficial and the deep bed be designed for it?
13. **Evenness or no visible lattice** (risk 20): this specification puts the evenness of
    flow first: the jitter of the places stays at 0.2 and goes to 0.3 only if F4 and F5 still
    hold in every bed. Is that the right order, or does a period that a network could learn
    from the pictures weigh more than 0.03 in SD over mean?
14. **Widefield placement.** A 12 mm field centred between fovea and disc, as some devices
    place it, needs a larger fine part of the engine's mesh (another `fine_axes`, which is
    another eye for every seed). Is it needed?

## Appendix: the parameters with their defaults

Every number of sections 2 to 5 is an entry of one of two dictionaries, so that it can be
configured and checked. Lengths in mm unless um is said. "g", "u", "m" say which design the
value comes from (growth, units, mesh); "new" has no prototype behind it; "rig" was run in the
rig for the answers to the attack; "cal" is calibrated in work package 7 or 11 and the value
given is where to start. A parameter that is a table or a list of pairs is one flat tuple of
numbers, row after row, so that the rule of 1.1 holds (`svp_fall`: the six radii, then the six
values; `venous_kinds`: the seven shares in the order given). A name that version 1 had and
this version has not is listed at the end.

**`layers.LAYER_PARAMS`**

| Name | Default | Used in | From |
|---|---|---|---|
| `macula_gcl`, `macula_ipl`, `macula_inl`, `macula_opl` | the rows (a, b, rho, gamma, far, mid, width, h1, h2, q) of the table in 2.1 | 2.1 | u |
| `pit_scale_reach`, `pit_floor_reach` | 1.0, 0.33 | 2.1 | u |
| `nfl_ring`, `nfl_base`, `nfl_nasal` | 1.7, 70.5 um, 9.2 um | 2.1 | u |
| `nfl_hump`, `nfl_hump_angle`, `nfl_hump_kappa` | (91.9, 109.0) um superior, inferior; (88.3, 88.3) degrees; 8 | 2.1 | u |
| `nfl_bend`, `nfl_bend_floor` | 15 degrees per mm, 43.8 degrees | 2.1 | u |
| `nfl_fall`, `nfl_fovea`, `nfl_floor`, `nfl_taper`, `nfl_disc_floor` | (1.106, 1.539); (0.932, 1.6); 9 um; (5.5, 4.0); 0.85 disc radii | 2.1 | u |
| `outer`, `outer_reach`, `outer_power` | (222, 150, 128) um; (0.62, 3.0); 1.6 | 2.1 | u |
| `elm_to_bm` | (80 um, 9 um, 0.5): E(r) | 2.1 | new; Najeeb 2022, derived |
| `hfl_share`, `ez_share`, `rpe_share` | 0.36 of the outer nuclear layer with Henle's fibres; 0.31 and 0.25 of E | 2.1 | new; assumed (the instrument prototype's proportions) |
| `fibre_raphe`, `fibre_fovea`, `fibre_nasal` | (-8, 0); 0.08; from 2 mm temporal to 1 mm nasal of the disc centre | 2.1 | g |
| `t_crit`, `pit_width_sd`, `pit_floor`, `outer_centre` | (67, 9) um; 0.085; (8, 8, 4, 0, 40) um; (222, 9, 8) um | 2.3 | u |
| `layer_scale_sd`, `nfl_scale_sd`, `hump_shift_sd` | 0.05; 0.07 (u: 0.10; cal); 9 degrees | 2.3 | u |
| `density_sd`, `density_bed_sd` | 0.10 (g, m; u: 0.08); 0.05 | 2.3 | g, u |
| `lumen`, `free_zone`, `blood_flow` | (6.5 um, 0.06) (u: 6.6); (30 um, 0.20) (cal); (46 uL/min, 0.18, power 2.8) | 2.3 | u |
| `zone_cap`, `ring_wobble` | 0.93; (0.09, 0.10, 0.40) | 2.4 | u |
| `length_nfl`, `length_svp`, `length_icp`, `length_dcp` | 30.0, 28.0, 26.0, 22.5 mm/mm2 | 2.2 | g; cal |
| `svp_fall`, `dcp_fall` | at (0, 2.5, 4, 8, 10, 13) mm: (1, 1, 0.77, 0.50, 0.36, 0.30); at (0, 2.5, 4.5, 8, 10, 13): (1, 1, 0.88, 0.79, 0.66, 0.60) | 2.2 | u |
| `icp_axes`, `icp_fade` | (7.9, 10.0, 8.5, 7.0) temporal, nasal, superior, inferior; (0.685, 2.2) | 2.2 | u |
| `rise_svp`, `rise_icp`, `rise_dcp` | (least, span um, start um): (0.15, 45, 0), (0.4, 40, 20), (0.4, 40, 32); g_b is a share of cells | 2.2 | u: (0.08, 60, 0), (0.3, 50, 20), (0.4, 40, 32); rig; cal |
| `foveal_reach` | (0.9, 1.5): F(r) | 2.2 | u |
| `disc_edge`, `disc_inner` | 1.0 and 0.55 disc radii: beds 1 to 3 outside the first, bed 0 outside the second | 2.2 | u (0.98 and 1.0 for beds 1 and 2, 3; 0.55) |
| `rpc_from`, `rpc_rise`, `rpc_sheets`, `rpc_sheet_blend`, `rpc_levels`, `rpc_limits` | 17.9 um; 24 um; sheets from 62 and 125 um; 10 um; with one sheet 0.62, with two 0.38 and 0.78, with three 0.27, 0.55 and 0.83; 10 um under the ILM, 4 um above the NFL/GCL border | 2.2, 3.6 | g; limits m; the blend new |
| `svp_level`, `svp_blend` | (0.15, 0.75, 15 um, 25 um, 0.18, 0.1, 1.05); 45 um | 2.2 | u |
| `icp_depth`, `icp_limits`, `icp_blend`, `one_offset` | (1.5, 5.0) um; (0.6 of the IPL, 0.45 of the INL); (20, 30) um; 2 um | 2.2 | u |
| `dcp_depth`, `depth_noise` | (-1, 2) um; noises of 0.06 to 0.25 mm | 2.2 | u |
| `boundary_offset`, `cover`, `ride`, `large`, `large_from_disc` | (-3, 8) um artery, vein; 6 um; 0.3; (20, 40) um; 0.3 mm | 3.4 | u; the last new |

**`fields.PARAMS`**, given again as `capillaries.PARAMS` (read by `fields`, `wiring` and `capillaries`)

| Name | Default | Used in | From |
|---|---|---|---|
| `margin`, `halo`, `fine_inset` | 0.4, 1.1, 0.2 | 1.1, 6.2 | g |
| `cell_lattice`, `cell_jitter`, `cell_candidates`, `cell_gap`, `cell_gap_most`, `cell_passes` | 0.023, 0.45, 8, 0.70, 0.12, 2 | 3.1 | g |
| `foam_length`, `foam_radius`, `foam_radius_most` | 1.945, 2.2, 0.5 | 3.1 | g; the last new |
| `primitive_excess`, `edge_probe`, `least_length` | (1.07, 1.09, 1.10), 0.06, 5.0 mm/mm2 | 2.2, 3.2 | g; the last rig (g: 1.5) |
| `density_noise` | (0.10, 0.25, 0.7): spread, wavelengths | 3.2 | new (m has 0.16) |
| `radial_stretch`, `radial_reach`, `vortex_stretch` | (1.5, 1.3, 1.3); (0.05, 0.7); (2.0, 0.2) | 3.2 | g; the last new (m has 2.6) |
| `free_zone_taper` | (6 um, 22 um, 0.25) | 3.2 | u |
| `sleeve_fade`, `sleeve_strip`, `sleeve_ragged`, `sleeve_from_ring` | (30, 70) um; 12 um; (0.3, wavelengths 0.1 to 0.3); (0.05, 0.15) | 3.2 | new; rig |
| `ring_pitch`, `ring_offset`, `ring_clear`, `ring_jitter` | 0.058, 0.024, 1.9, 0.3 | 3.2 | g; the last rig (g: 0.5) |
| `ring_from_vessel`, `ring_notch`, `ring_smooth` | 0.045, 0.5, 0.12 | 2.4 | rig |
| `part_extent`, `part_rim` | 0.5, 0.3 | 3.2 | rig; new |
| `cross_score`, `cross_rounds`, `cross_way` | (0.25, 0.25, 0.25) per bed (cal), 2, 6 | 3.2 | new |
| `corner_pull`, `corner_rounds` | (0.4, 0.15), 2 | 3.2 | g |
| `swing`, `warp`, `piece`, `dip` | 0.10 (cal); (7 um, 0.045, 0.14) (cal); 0.010; (30 um, 2 um) | 3.2 | u: 0.05 and 4.5 um; rig |
| `tree_piece`, `artery_on_top`, `crossing_cell`, `lower_reach`, `lower_gap`, `swap_reach`, `above_opl`, `ilm_reach` | 0.012; (0.77, 0.62) temporal, nasal; 0.020; 0.030; 2 um; (20 um, 1.5); 6 um; 40 um | 3.4 | u; the last two new |
| `rpc_lattice`, `rpc_jitter`, `rpc_candidates`, `rpc_length`, `rpc_gap`, `rpc_gap_limits`, `rpc_passes`, `rpc_step` | 0.035, 0.5, 3, (0.25, 0.70), 0.48, (0.014, 0.15), 3, 0.020 | 3.6 | g |
| `rpc_join_every`, `rpc_join_reach`, `rpc_join_same`, `rpc_wall` | 0.14 (g: 0.125), 0.07, 0.040 (new), 4 um (new) | 3.6 | g |
| `rpc_link_every`, `rpc_link_reach`, `rpc_link_apart` | 0.30, 0.12, 0.010 | 3.6 | g; the last two new |
| `twig_cut` | 0.205 mm2 of tissue | 4 | new (E5) |
| `place_pitch`, `place_jitter`, `place_pair`, `place_reach`, `place_move` | 0.25 (cal), 0.2 (cal), 0.020, 0.40, (0.02, 6, 8): step, rings, directions | 5.1 | new (E10); rig |
| `deep_from_venule` | 0.14 | 5.1 | new (E10b); m has 0.12 |
| `venous_kinds` | S 0.33, SI 0.25, SID 0.155, ID 0.18, I 0.05, D 0.025, SD 0.01 | 5.2 | u |
| `tie_reach`, `tie_prefer_pathway`, `tip_reach`, `tip_tie` | 0.30, 1.5, 0.20 (cal), 0.030 | 5.2 | new; `tip_reach` rig |
| `dive_before_end`, `venule_to_trunk` | 0.015, 0.12 | 5.2 | new |
| `collecting_cover`, `collecting_from_tip`, `collecting_apart`, `collecting_passes` | 0.45 (cal), 0.26, 0.20 (cal), 3 | 5.2 | u; the last two rig |
| `converge_reach`, `converge_counts`, `diverge_reach`, `diverge_count` | 0.18, (4, 12), 0.15, 4 | 5.2 | new (E10b; counts after m); the last two rig |
| `lumen_sd`, `lumen_clip`, `vessel_lumen_sd` | 0.13 (u: 0.15), (0.62, 1.45), 0.10 | 5.3 | u |
| `a1`, `a2`, `v1`, `v2`, `v3` | 8.4, 10.9, 9.8, 12.1, 18.8 um in an eye of lumen 6.5 um: a1 role 5 and the second leg of role 4; a2 role 2 and the first leg of role 4; v1 role 3 and converging venules that gather 4 to 11 junctions; v2 role 6 and those that gather 12 or more; v3 role 7 | 5.2, 5.3 | An 2020; which vessel has which: new (E11 for role 2) |
| `demand_kernel`, `collecting_territory`, `territory_grid` | 0.35, 0.5, 0.05 | 5.4 | new |
| `plasma`, `haematocrit`, `artery_pressure`, `vein_pressure`, `cell_free_layer` | 1.2 cP, (0.42, 0.36) trees, beds, 62 mmHg, 18 mmHg, 0.9 um | 5.4 | g; the last from the tile maker |

Names of version 1 that are gone: `icp_end` (the bed ends at its least length), `vein_clearance`
(no sleeve beside veins), `arterial_kinds` (no kind is drawn for arteries), `tie_tip_bonus`
(tips are taken first), `deep_pitch` (the deep bed is fed under the feeding cells),
`rpc_sheets` as a jump (now with `rpc_sheet_blend`), `disc_inner` as the one disc radius (now
with `disc_edge`).
