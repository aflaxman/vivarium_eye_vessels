## 2. Input

### 2.1 The network

Exchange format version 1 of `capillaries_spec.md`, section 1.3: `nodes`, `segments`, `meta` and the layer
grid, as `retina.interchange.load` and `retina.capillaries.network` return them. Read, and only these:

| Table | Column or key | Use |
|---|---|---|
| nodes | `x`, `y` (mm) | place |
| nodes | `depth` (mm below the ILM of the layer model at (x, y), of the centre of the lumen; may be negative) | cells, slabs |
| segments | `a`, `b` | end nodes |
| segments | `radius` (mm, of the lumen) | occupancy, looks, labels |
| segments | `kind` (1 artery, 2 vein, 3 capillary) | labels |
| segments | `bed` (0 to 3; 4 between beds) | labels |
| segments | `role` (index into `meta["roles"]`; 0 kept vessel, 1 pathway vessel of the node table) | large-vessel labels |
| segments | `speed` (mm/s, mean over the lumen; NaN if not solved) | flow response |
| segments | `strand` (the vessel between two junctions; -1 for roles 0 and 1) | policy labels that keep or drop a whole vessel |
| segments | `tree_segment` (for roles 0 and 1 the row of the node table the piece lies on) | the same, for the drawn vessels |
| meta | `format_version` (must be 1), `field` (`centre`, `side`, `margin`) | checks |
| meta | `avascular_zone["outline_mm"]` (a closed polygon, or null) | zone label |
| meta | `flow["cell_free_layer_um"]`; where it is absent, 0.9 um and a note in `scene.notes` (section 12, Q12) | speed of the red cells (3.3) |
| meta | `seed`, `anat`, `traits` | copied into the record of a shot |

Columns that the instrument does not know are ignored; a `kind`, `bed` or `role` outside the lists above is
refused.

`check_network` raises `ValueError` with a message that names the entry, before any memory is taken, for:
a missing column or key of the table above (`flow` and `traits` excepted); a coordinate, depth or radius
that is not finite; a radius of 0 or less, or above 0.2 mm (a table in um); a depth outside -0.3 to 1.5 mm
(a table in um); a negative speed (the format has none: `speed` is an absolute value); `format_version`
other than 1; an empty segment table. `build_scene` calls it first, then raises when the field with its
border is not inside `meta["field"]` (centre, side and margin), so a field outside the network cannot give
a picture of noise without a word. The **border** is 8 pitches plus 3 sigmas of the nominal beam (11
um): the fine grid reaches 8 A-scans beyond the field (6 for the largest displacement of a B-scan, 3.5,
and the rest for the beam with its travel, whose filter ends at 4 sigmas), and a lumen that reaches into
the grid from just outside has to be in the tables. That is 86 um (T3),
90 (A3), 91 (P3), 107 (P6), 131 (A6) and 161 um (T6). (Version 1 checked 0.1 mm, which leaves the outer 20
to 50 um of the grid of A6 and T6 empty for a displaced B-scan to read.)

The seventeen cases of the engineering judge's `tools/edge_cases.py`, and where each is decided:

| Case | What happens | Decided in |
|---|---|---|
| baseline | accepted | - |
| seed -1; seed 1.5 | `ValueError` | `acquire` (and `draw`, `write_dataset`): 1.3, point 3 |
| seed 2^64 + 5 | accepted; a seed of its own | the same |
| field outside the network (centre 30 mm away) | `ValueError` | `build_scene` |
| segment table without rows; one node with x = NaN; radius 0; negative radius; signed speed; kind 7; bed 9; no `speed` column; no `bed` column; depth in micrometres | `ValueError` naming the entry | `check_network` |
| an acquisition setting that does not exist | `TypeError` | the constructor of `Acquisition` (a frozen dataclass) |
| a slab that the preset does not have | `ValueError` naming the slab and the slabs of the preset | `acquire` and `labels` |

Accepted on purpose: unknown columns, a missing `flow` entry of the meta, NaN speeds.

What is required of the network (the list with the state of each requirement is in section 12):

- complete to the border above (86 to 161 um) beyond the field on every side (the format gives 0.4 mm);
- straight pieces no longer than 15 um (the format gives 10 and 12 um), so that a piece lies in one or two
  cells and in one B-scan;
- `radius` is the lumen. Whether the instrument should draw the lumen or the column of red cells is the
  setting `scatter_inset_um` (3.2);
- `speed` for every segment, at the level that is measured in people (red cells in capillaries at 1.0 to 1.6
  mm/s); the instrument dims what is slow (3.3);
- `depth` consistent with the surfaces: the same ILM, everything that moves a bed in depth already in
  `depth`.

### 2.2 The surfaces

{{V1 300 326}}

### 2.3 Networks from before the exchange format had a version

The designs' networks as the measuring judge cached them (`judging_instrument/work/nets/`: nodes `x`, `y`,
`depth`; segments `a`, `b`, `radius`, `kind`, `bed`, `flow`, `speed`; a JSON with `seed`, `field`, `anat`,
`avascular_zone_outline_deg_mm`, `bed_coding`, `source`; no layer file) are what the first checkpoint and
the early work packages run on. `check_network` refuses them as they are (no `role`, `strand`,
`tree_segment`, `format_version`, `avascular_zone`). `legacy_network(nodes, segments, meta, depths_um, layer_grid)`
returns copies of the tables that it accepts, and surfaces:

- segments: `role` = 0 where `kind` is 1 or 2 and 9 where `kind` is 3 (a `role` column that exists is of
  a design's own list and is kept as `role_legacy`); `strand` = -1 and `tree_segment` = -1 on every row.
  Other columns are left alone.
- meta: `format_version` = 1; `roles` = the thirteen names of the capillary specification;
  `avascular_zone` = `{"outline_mm": polygon}` with the polygon of `avascular_zone_outline_mm` where the
  JSON has that key, else made from `avascular_zone_outline_deg_mm` (pairs of an angle in degrees, from +x
  towards +y, and a radius in mm about `anat["fovea"]`), or `{"outline_mm": None}` where both are absent;
  `legacy` = True. No `flow` entry is made (the cell-free layer is then 0.9 um, with the note of 2.1).
- surfaces without a layer grid: `flat(depths_um)`; the default is the measuring judge's cut, in um: ILM
  0, NFL_GCL 30, GCL_IPL 62, IPL_INL 111, INL_OPL 130, OPL_ONL 181, HFL_ONL 230, ELM 270, EZ 290, RPE 310, BM
  330. With it the AngioVue and Triton slabs are cut at 102 and 190 um and the Zeiss slabs at 140 and 200
  um, between the depth ranges of the bed-coded networks.
- surfaces with a layer grid of before version 2 of the capillary specification (the files of the units
  design: `x`, `y`, `z_nfl_gcl`, `z_gcl_ipl`, `z_ipl_inl`, `z_inl_opl`, `z_opl_onl`, and a `z_rpe` that is
  Bruch's membrane): `from_layer_grid` of the grid completed with `z_ilm` = 0, `z_bm` = its `z_rpe`, and
  `z_rpe` = `z_bm` - 0.25 x (80 + 9 exp(-(r / 0.5)^2)) um, r the distance from `anat["fovea"]` in mm (the
  formula of the capillary specification, 2.1). `HFL_ONL`, `ELM` and `EZ` are not in such a file; nothing
  in the chain reads them, and asking for one raises.

A scene built from such a network has `scene.notes` say so. `labels` makes every label for it but the
policy labels of 6.5, which keep or drop a whole vessel and need `strand` and `tree_segment`: with
`policies=True` it raises for a legacy scene, with a message that names the reason. The data set command
reads such networks only with `--legacy-networks` (section 7). The adapter is part of work package 4 and is
removed from the package when the capillary model is in it.
