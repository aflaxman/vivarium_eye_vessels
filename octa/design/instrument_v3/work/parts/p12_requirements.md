## 12. What the instrument requires of the network and of the layer model

Each requirement, and whether `capillaries_spec_v3.md` (version 3; 441,310 bytes, md5
52e1cf80ac63e94f77e5d593c27b095d) meets it. "Met" means that the specification says it, and "built"
that the package has it: the layer model, the randomness of the tissue, blood and the exchange format
are built (the base, merged into the development branch); the generator of the beds is being ported and
has written no network. Rows Q1 to Q25 keep their numbers from version 2; Q26 to Q30 are new.

| # | Requirement | State |
|---|---|---|
| Q1 | Four objects in exchange format version 1: nodes (`x`, `y`, `depth`), segments (`a`, `b`, `radius`, `kind`, `bed`, `role`, `speed`, `strand`, `tree_segment`), meta, layer grid; `interchange.load` and `capillaries.network` return them | **Met**; the format is built (`interchange.validate`, `save`, `load`). `capillaries.network(state, nodes, centre, side, params, layers, plan, flow, nerve_fibre_bed)` comes with the port's third wave |
| Q2 | Units: mm for places, depths and radii, mm/s for speeds; finite values; `interchange.validate` refuses others | **Met and built** (no depth outside -0.3 to 1.5 mm, no radius above 0.2 mm); the instrument checks again (2.1) |
| Q3 | The network complete to the border of 2.1 beyond the field on every side (86 to 161 um by preset), the same in every field of the eye | **Met**: a margin of 0.4 mm is saved, and a halo of 1.0 mm is built beyond it so that two fields agree where they overlap |
| Q4 | Straight pieces of at most 15 um | **Met**: at most 12 um for a drawn vessel, 12.5 um for any other |
| Q5 | `radius` is the lumen, one meaning for every vessel | **Met** as a format. Which lumen is right for pictures (6.5 um chosen for the speed of red cells; histology 6.9 to 8.3) is its question 5 and this specification's question 3 |
| Q6 | `depth` of the centre of the lumen below the ILM of the layer model, with everything that moves a vessel in depth already in it; negative values allowed and said | **Met and built** in the format |
| Q7 | A lumen never left without a slab: an inner surface over vessels that rise above the layer model | **Met, and simpler than in version 2**: `z_ilm` is 0 everywhere in a network of the port; a lumen above it (a negative depth) is taken by every slab that begins at the ILM (3.7), and the depth axis reaches it (3.1) |
| Q8 | The surfaces `z_ipl_inl`, `z_inl_opl`, `z_opl_onl` on a grid over field and margin | **Met and built** (eleven surfaces on a grid of 20 um at whole multiples of 0.02 mm, so that two fields share their points) |
| Q9 | The surface that a device fits to the pigment epithelium, apart from Bruch's membrane, for the Zeiss rule | **Met** in form: `z_rpe` and `z_bm`. Its place is assumed (a quarter of the distance from the external limiting membrane to Bruch's membrane), and that distance has changed in the base since version 2 (2.2): `z_rpe` lies up to about 1 um otherwise, and the Zeiss cuts with it. Inside 0.9 mm the Zeiss rule still cuts below the deep bed, so that a fifth of the deep bed of a 3 mm field is in the Zeiss superficial slab only; the pictures are the better for it (3.9) |
| Q10 | The beds where each device's slab rule expects them, with a target | **Met** for the deep bed. **Not met** for the Triton as this specification cuts it (D16), and no target says where the intermediate bed lies; new in its version 3: 15 % of the intermediate bed lies above the border at which one preset ends its superficial slab (its question 4) |
| Q11 | `speed` on every piece, as the mean over the lumen, NaN where not solved, 0 only where there is no flow | **Met**; and a network may be made without a solve (`flow=False`, the default of the port): every speed is then NaN, `meta["flow"]["solved"]` is false, and the instrument renders it saturated and says so (2.1, 7.1) |
| Q12 | The thickness of the cell-free layer under a fixed key of the JSON | **Met now**: `meta["flow"]["cell_free_layer_um"]`, written with a solve. Without a solve the key is absent, and nothing reads it (every weight is 1) |
| Q13 | Red-cell speeds at the published level, and few capillaries nearly at rest | **Not met, and declared so**: "flow is owed" (its risk 1): the spread of speed is 1.04 to 1.41 where at most 0.90 to 0.95 is asked, 10 to 13 % of the length of a bed is nearly at rest, and the solve needs more pressure than the trees have. The flow response of 3.3 would dim a tenth of each bed; the default of the data set command is without flow (question 14) |
| Q14 | `kind` and `bed` defined by what a vessel is, not by its lumen | **Met** (by `role`) |
| Q15 | A way to tell drawn vessels from the vessels of the beds, for the labels | **Met, with other numbers than in version 2**: twelve roles, the drawn ones `interchange.TREE_ROLES` = (0, 1): a kept segment of the node table and a stem. The instrument reads the tuple, never a number (D24). The large-vessel label needs no role: it goes by kind and lumen (D22) |
| Q16 | A name for a whole vessel, stable between fields, for labels that keep or drop a vessel whole | **Met**: `strand` on every piece that is not drawn and `tree_segment` on every drawn one (the built format has exactly one of the two on a piece). A strand that leaves what a field saves can have two numbers in two fields; a label of one field does not see that |
| Q17 | The avascular zone as a closed polygon whenever a field holds a piece of the terminal ring | **Met**: `outline_mm` through all nodes of the chain of the ring, written also by a field that holds a part of it, and null for a network that saves no piece of the ring |
| Q18 | Field centre, side and margin, landmarks (fovea) and traits in the JSON | **Met** |
| Q19 | Fields on the disc and in the periphery without steps in depth | **Met** as specified; **untested**, and less is known than in version 2: the pattern was built and measured within 0.5 mm of the fovea only, and its bed of the nerve fibre layer is under revision (R10) |
| Q20 | No reflectance of layers | **Not required** (D15) |
| Q21 | Networks that exist: packages 9 and 11 need eyes of the specification, with fit eyes kept apart from the eyes of reports and panels | **Not met yet**: the port's first network comes with its third wave, the solve and the drawn table with its fourth, the model in the simulation with its fifth. Until then: the stand-ins of 10.1. Fit eyes 9000 to 9007 and calibration eyes 9000 to 9023 are kept from reports and panels |
| Q22 | (was implied by version 1: no lumen of a wide vessel in a slab below the one that shows it) | **Not required.** With the limit on the looks (3.7) an A-scan does not see the lower part of a wide lumen in a deeper slab, and nothing is asked of the network |
| Q23 | The network of a field at any centre, so that the fixation offset of 7.1 can be acquired with the border of 2.1 | **Met** for `fovea` and `disc`: `capillaries.check_field(state, centre, side, params)` says whether a field can be built. **Not met** for `temporal` with a 6 mm preset |
| Q24 | Networks to build and check the instrument on now | **Met from this side** by the adapter of 2.3 and the stand-ins of 10.1, which are in the cache directory |
| Q25 | A source of variation along a capillary | **Open again.** Version 2 asked nothing, because a lumen that varies from piece to piece did not mend the beading (A8). The forms check finds that 58 to 85 % of the judge's beading of a real layout is there without any speckle and that networks have less of it (8.6, item 19): something of a real bed that beads, be it its course, its crossings or its neighbours, is missing in the network, and no experiment says what. Nothing is asked yet; it is named so that it is not put into the instrument |
| Q26 | Roles that a reader can use without knowing their numbers | **Met** by the format's tables `ROLES`, `ROLE_KINDS`, `ROLE_BEDS`, `TREE_ROLES`; asked in addition: that a network carries the names of its roles (`meta["roles"]`) when the tables of the installed format are not the ones it was written with. Until the port's work package A has changed the tables, the base has thirteen roles and the port's text twelve |
| Q27 | To know whether a network carries a solved flow | **Met**: `meta["flow"]["solved"]` |
| Q28 | To know what of the node table a network draws | **Met**: the key `drawn` of the description (`rule`: "stems" or "every row"). The instrument copies it into the record of a data set and reads nothing of it |
| Q29 | A cut for the labels of large vessels | **Not taken from the network.** The capillary specification writes `label_um` (15 um of average lumen) for whoever makes labels of arterioles and venules; the instrument's `lumen_artery`, `lumen_vein` and `centreline_kind` go by `kind`, and its `policy_large` by a cut that is calibrated on pictures (6.7), which is another thing: where the graders of one set stop. Both are said in the README of a data set |
| Q30 | The same eye from the same seed in every field and every run | **Met** as a rule of the port (names in the tissue; two fields agree where they overlap); **to be shown** by its reference test in the third wave |

**What still does not fit**, in one list:

1. Speeds (Q13): the flow of the pattern is uneven and declared as owed; the instrument's flow response
   is built and tested, and off in effect while networks carry no solve.
2. The Triton rule (Q10), and where the intermediate bed lies against a device's cut.
3. The Zeiss rule near the fovea (Q9), and a `z_rpe` whose place is assumed.
4. Fields off the fovea (Q19, Q23).
5. No network of the specification exists (Q21).
6. The roles of the built format and of the port's text differ until the port's first package is merged
   (Q26); the built core finds two roles by names that the port changes (package C mends that).
7. Rendered beds of the pattern are more closed than real ones (the capillary specification says so of
   its own pattern: 0.385 of a superficial slab inside closed loops where real scans of one device have
   0.158; 8.8 has the measure at equal length of line).

**What changes in the instrument when the port's first network exists** (its third wave), in this
order:

1. Package C must be merged before: the role lookups (T-C9) are what lets the built core read a network
   of twelve roles at all.
2. `check_network` and `build_scene` are run on the port's reference networks (three eyes); what they
   refuse is settled between the two specifications (10.2, last fallback).
3. T-A18 (b), T-A19 and T-L3 get a second form on networks of the port, with windows measured there
   (they are start values of the pair, not targets); the stand-ins stay until package 11.
4. The data set command runs without `--networks` (7.1), first without flow.
5. With the fourth wave (the solve and the drawn table): the fit eyes and the calibration eyes are
   made, and package 9 can run.
6. With the fifth wave: package 11, and `legacy_network` leaves the package.

In the other direction, the capillary specification says three things of an instrument model: that it
reads the four files of its section 1.3 and is specified elsewhere; that a reader which asks for the
drawn arterioles and venules takes both drawn roles; and that one which makes labels of arterioles and
venules applies the label cut of its section 4 by the lumen and the traits of the eye. The first two
are in this specification (2.1, D24); the third is Q29.
