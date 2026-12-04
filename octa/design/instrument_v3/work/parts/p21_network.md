## 2. Input

### 2.1 The network

Exchange format version 1 as `capillaries_spec_v3.md`, section 1.3, has it and as `retina/interchange.py`
defines it: `nodes`, `segments`, `meta` and the layer grid, as `retina.interchange.load` and
`retina.capillaries.network` return them. The format is built in the base (`interchange.py`: `validate`,
`save`, `load`); the port changes its roles before it writes its first network (the base has thirteen,
the port twelve), and by the base's own rule that needs no new version number. Read, and only these:

| Table | Column or key | Use |
|---|---|---|
| nodes | `x`, `y` (mm) | place |
| nodes | `depth` (mm below the ILM of the layer model at (x, y), of the centre of the lumen; the format allows a negative value) | cells, slabs |
| segments | `a`, `b` | end nodes |
| segments | `radius` (mm, of the lumen) | occupancy, looks, labels |
| segments | `kind` (1 artery, 2 vein, 3 capillary; it follows from the role) | labels |
| segments | `bed` (0 to 3; 4 between beds) | labels |
| segments | `role` (a place in the roles of the format) | read through `interchange.TREE_ROLES` only: is the piece a drawn vessel (a kept segment or a stem of the node table) or not |
| segments | `speed` (mm/s, mean over the lumen; NaN if not solved) | flow response |
| segments | `strand` (the vessel between two junctions; -1 on a drawn piece) | policy labels that keep or drop a whole vessel |
| segments | `tree_segment` (for a drawn piece the row of the node table on whose segment it lies; -1 else) | the same, for the drawn vessels |
| meta | `format_version` (must be 1), `field` (`centre`, `side`, `margin`) | checks |
| meta | `roles` (the names of the roles; where it is absent, those of `interchange.ROLES`) | the range of `role` |
| meta | `avascular_zone["outline_mm"]` (a closed polygon, or null) | zone label |
| meta | `flow["cell_free_layer_um"]`; where it is absent, 0.9 um and a note in `scene.notes` | speed of the red cells (3.3) |
| meta | `flow["solved"]` (false for a network that was made without a solve: every speed is then NaN) | a note in `scene.notes` (package C) |
| meta | `seed`, `anat`, `traits` | copied into the record of a shot |

Columns and keys that the instrument does not know are ignored (`pressure`, `tree_node`, `flow` of a piece,
`pathway`, and of the description `pathways`, `collecting_venules`, `crossings`, `removed`, `parameters`,
`provenance`, `drawn`); a `kind`, `bed` or `role` outside its list is refused.

**Roles are read by what they are, never by a number or a name** (D24). The roles as the port writes them
(`interchange.ROLES`, `ROLE_KINDS`, `ROLE_BEDS` after its work package A):

| Role | Name | `kind` | `bed` |
|---|---|---|---|
| 0 | kept segment of the node table | 1 or 2 | 1 |
| 1 | stem | 1 or 2 | 1 |
| 2, 3 | arteriole, venule of a bed | 1, 2 | 0 to 3 |
| 4, 5 | arteriole, venule between beds | 1, 2 | 4 |
| 6 | collecting venule of the deep bed | 2 | 3 |
| 7 | capillary of a bed | 3 | 1 to 3 |
| 8 | terminal ring | 3 | 1 |
| 9 | innermost capillary of a deeper bed | 3 | 2, 3 |
| 10 | radial capillary of the nerve fibre layer | 3 | 0 |
| 11 | capillary between beds | 3 | 4 |

`TREE_ROLES` = (0, 1): the drawn vessels. A capillary is a piece of `kind` 3 (the roles 7 to 11 of the
port; 9 to 12 of the base as built). The instrument uses three things of this table and nothing else:
`kind` for what a vessel is, `bed` for where it lies, and `role in interchange.TREE_ROLES` for "a vessel
of the node table" (the vessels that a label keeps or drops by `tree_segment`, 6.5). Where the instrument
has to write a role (the adapter of 2.3, the phantoms of the bench, the networks of the tests), it writes
one of two, each read from the format's own tables: **a drawn vessel**, `interchange.TREE_ROLES[0]`, and
**a capillary of a bed**, the first role of the format whose only kind is the capillary and whose beds
hold the superficial bed (`ROLE_KINDS`, `ROLE_BEDS`: role 9 of the base, role 7 of the port). The same
code is then right under the thirteen roles of the base and under the twelve of the port, the stand-in
networks keep the roles that they have today, and no picture depends on it (the chain reads no role).
The built core finds the two roles by their names, the first of which the port changes; package C
replaces that (10.2).

`check_network` raises `ValueError` with a message that names the entry and the first row that has it,
before any memory is taken, for: a description that is no dict; a missing key (`format_version`, `field`
with `centre`, `side` and `margin`, `avascular_zone` with `outline_mm`, `seed`, `anat`; `flow` and `traits`
may be absent) or a missing column (`x`, `y`, `depth`; `a`, `b`, `radius`, `kind`, `bed`, `role`, `speed`,
`strand`, `tree_segment`); a `format_version` other than 1; an outline that is neither null nor three or
more finite points; a `cell_free_layer_um` that is no number of 0 or more; tables that are no DataFrames,
a column that holds no numbers, a node index that does not number the rows from 0, an `a` or `b` that
names no node; an empty segment table; a coordinate, depth or radius that is not finite; a radius of 0 or
less, or above 0.2 mm (a table in um); a depth outside -0.3 to 1.5 mm (a table in um); a speed that is
negative (the format has none: `speed` is an absolute value) or infinite; a `kind`, `bed` or `role` that
it does not know. It is the instrument's own check and does not call `interchange.validate`: the stand-in
networks of 10.1 are read by it and would not pass the format's rules. `build_scene` calls it first, then
refuses a preset that cannot be laid out (by the name of the one field that is wrong), then raises when
the field with its border is not inside the square of `meta["field"]` (side + 2 margin about the centre;
1e-9 mm of slack), so a field outside the network cannot give a picture of noise without a word. The
**border** is 8 pitches plus 3 sigmas of the nominal beam (11 um): the fine grid reaches 8 A-scans beyond
the field (6 for the largest displacement of a B-scan, 3.5, and the rest for the beam with its travel,
whose filter ends at 4 sigmas), and a lumen that reaches into the grid from just outside has to be in the
tables. That is `scene.border_um(preset)`: 86 um (T3), 90 (A3), 91 (P3), 107 (P6), 131 (A6) and 161 um
(T6). The room is counted for the nominal beam; 3.5 says what a displaced B-scan of a defocused scan does.

The seventeen cases of the engineering judge's `tools/edge_cases.py`, and where each is decided:

| Case | What happens | Decided in |
|---|---|---|
| baseline | accepted. In the built core the baseline is the scan `Acquisition(background=0, tails=0, motion=0)`; from packages 6 and 7 on, `acquire(scene, seed)` | - |
| seed -1; seed 1.5 | `ValueError` | `acquire` (and `draw`, `write_dataset`): 1.3, point 3 |
| seed 2^64 + 5 | accepted; a seed of its own | the same |
| field outside the network (centre 30 mm away) | `ValueError` | `build_scene` |
| segment table without rows; one node with x = NaN; radius 0; negative radius; signed speed; kind 7; bed 9; no `speed` column; no `bed` column; depth in micrometres | `ValueError` naming the entry | `check_network` |
| an acquisition setting that does not exist | `TypeError` | the constructor of `Acquisition` (a frozen dataclass) |
| a slab that the preset does not have | `ValueError` naming the slab and the slabs of the preset | `acquire` and `labels` |

Accepted on purpose: unknown columns, a missing `flow` entry of the meta, NaN speeds, a piece longer than
15 um (below).

What is required of the network (the list with the state of each requirement is in section 12):

- complete to the border above (86 to 161 um) beyond the field on every side (the format gives 0.4 mm);
- straight pieces no longer than 15 um (the port gives 12 um for a drawn vessel and 12.5 um for any other), so that a piece lies in one or two
  cells and in one B-scan. A longer piece is drawn rightly by the raster and is neither refused nor
  split (every stand-in network has such pieces, up to 166 um); what a long piece spoils is a label
  line through displaced B-scans (6.3), so package C adds the count `segments_over_15um` to
  `scene.counts`, and the data set command writes it into the row of a scan;
- `radius` is the lumen. Whether the instrument should draw the lumen or the column of red cells is the
  setting `scatter_inset_um` (3.2);
- `speed` for every segment, at the level that is measured in people (red cells in capillaries at 1.0 to 1.6
  mm/s); the instrument dims what is slow (3.3). A network without a solve (`capillaries.network` with
  `flow=False`, its default) has NaN everywhere and is rendered with saturated flow, which is how every
  start value of this text was run; the data set command says in its record which it was (7.1);
- `depth` consistent with the surfaces: the same ILM, everything that moves a bed in depth already in
  `depth`.
