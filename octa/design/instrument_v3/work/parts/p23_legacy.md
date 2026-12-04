### 2.3 Networks from before the exchange format had a version

The designs' networks as the measuring judge cached them (`judging_instrument/work/nets/`: nodes `x`, `y`,
`depth`; segments `a`, `b`, `radius`, `kind`, `bed`, `flow`, `speed`; a JSON with `seed`, `field`, `anat`,
`avascular_zone_outline_deg_mm`, `bed_coding`, `source`; no layer file) are what the first checkpoint and
the work packages up to 8 and 10 run on (10.1). `check_network` refuses them as they are (no `role`,
`strand`, `tree_segment`, `format_version`, `avascular_zone`). `legacy_network(nodes, segments, meta,
depths_um, layer_grid)` (built) returns copies of the tables that it accepts, and surfaces:

- segments: `role` = the role of a drawn vessel where `kind` is 1 or 2 and that of a capillary of a bed
  where `kind` is 3, both found as 2.1 says (a `role` column that exists is of a design's own list and is
  kept as `role_legacy`); `strand` = -1 and `tree_segment` = -1 on every row. Other columns are left alone.
- meta: `format_version` = 1; `roles` = the names of `interchange.ROLES` (a list that the description
  had is kept as `roles_legacy`); `avascular_zone` = `{"outline_mm": polygon}` with the polygon of
  `avascular_zone_outline_mm` where the JSON has that key, else made from `avascular_zone_outline_deg_mm`
  (pairs of an angle in degrees, from +x towards +y, and a radius in mm about `anat["fovea"]`), or
  `{"outline_mm": None}` where both are absent; `legacy` = True. No `flow` entry is made (the cell-free
  layer is then 0.9 um, with the note of 2.1).
- surfaces without a layer grid: `flat(depths_um)`; the default is `scene.FLAT_DEPTHS_UM`, the measuring
  judge's cut, in um: ILM 0, NFL_GCL 30, GCL_IPL 62, IPL_INL 111, INL_OPL 130, OPL_ONL 181, HFL_ONL 230, ELM
  270, EZ 290, RPE 310, BM 330. With it the AngioVue and Triton slabs are cut at 102 and 190 um and the
  Zeiss slabs at 140 and 200 um, between the depth ranges of the bed-coded networks.
- surfaces with a layer grid of before version 2 of the capillary specification (the files of the units
  design: `x`, `y`, `z_nfl_gcl`, `z_gcl_ipl`, `z_ipl_inl`, `z_inl_opl`, `z_opl_onl`, and a `z_rpe` that is
  Bruch's membrane): `from_layer_grid` of the grid completed, only where it lacks something, with `z_ilm`
  = 0, `z_bm` = its `z_rpe`, and `z_rpe` = `z_bm` - 0.25 x (80 + 9 exp(-(r / 0.5)^2)) um, r the distance
  from `anat["fovea"]` in mm, computed on the points of the grid. These are the numbers of the layer model
  as it was when those files were written and as the runs of 3.7 and 3.9 had it; the layer model of the
  package has others since (2.2), and the adapter keeps its own so that the stand-in pictures stay what
  they were. A grid of the exchange format is taken as it is. `HFL_ONL`, `ELM` and `EZ` are not in an old
  file; nothing in the chain reads them, and asking for one raises.

The adapter ends by calling `check_network` on what it made, and raises when both `depths_um` and
`layer_grid` are given, or where an outline in degrees or an old layer file needs `anat["fovea"]` and
there is none. A scene built from such a network has `scene.legacy` true and says so in `scene.notes`.
`labels` makes every label for it but the policy labels of 6.5, which keep or drop a whole vessel and
need `strand` and `tree_segment`: with policies asked for it raises for a legacy scene, with a message
that names the reason. The data set command reads such networks only with `--legacy-networks` (section
7). The adapter is removed from the package when the capillary model writes networks and the three
tests that read the cached files (T-A18 (b), T-A19, T-L3) have been measured again on networks of the
port (package 11).
