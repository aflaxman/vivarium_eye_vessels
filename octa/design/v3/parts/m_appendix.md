
## Appendix: the parameters

Every number of sections 2 to 5 that a user may want to change is an entry of one of two
dictionaries, `layers.LAYER_PARAMS` (built) and `bed_params.PARAMS` (new; a module of its
own so that the plan, the fields, the places and the field builder can all read it, 1.1;
given again as `fields.PARAMS` and `capillaries.PARAMS`), so that it can be configured and
checked. An entry is a number or a flat tuple of numbers. Lengths are mm unless um is said.

**Where a number comes from.** "v2": version 2's table, with its source there. For the
pattern, the letters of its builders' accounts, checked against the code where a value is
given:

- **S**: the design of the second round from which the pattern starts, as delivered: **L**
  set while its builder looked at his beds, **C8** calibrated by him on eyes 6001 to 6008
  with the measurers' code, **M** measured by him on his own growth, **D** a choice;
- **U**: the design of the first round whose layer model, plan and nerve fibre bed the
  pattern carries; **T**: a target of version 2;
- **J**: set by the builders of the pattern on eyes 6001 to 6008 with the measurers' code
  (first stage: mostly eye 6001; second stage: eyes 6001 and 6006, the densest and the
  sparsest of the eight, and 6002);
- **G**: set on hand tracings of capillaries, regions 1 to 30 of Giarratano's set (its
  development part; eight of them hold a zone);
- **P**: set on rendered pictures beside real scans of two devices (OCTAGON, healthy eyes;
  AROMA, 3 mm scans from its training folders graded good). Neither is a test part. No
  number of a picture was fitted; the builders looked.
- **X**: the drawn table of section 4: set by the builder of its design on the snapshot of
  the bed generator, on one acquisition of four eyes or fewer, beside counts on pictures of
  the training folder of ROSE-1 and of OCTAGON (neither a test part); not varied by the
  comparison that chose the design. **Start values**: they have not run on this pattern.

**What was set on data, and on which.** Everything marked C8, J, G, P or X. Eight further eyes
(6101 to 6104, 6201, 6202, 6301, 6302) were not tuned on, with two exceptions: `zone_keep_deep`
was set after a fault seen in eye 6104, and the decisions not to keep two rules that were
tried (capillaries under an artery, tips that turn back at a sleeve) looked at one target in
eyes 6102 and 6104. **No number leans on a test part**: regions 31 to 55 of Giarratano's set,
the test folders of ROSE-1 and all of OCTA-500 were opened by no script of the pattern
(checked by the second measurement, which read the scripts). One number has a history that
touches a test part: the life of a tip (`life`) was first set by the builder of the second
round at 4 to 12 steps with traced free ends of all 55 regions in view, the test part among
them, and then set again at 12 to 30 steps from target A4, with no traced number; the value
in force is the second. Two other numbers that he had set in the same way (a band along the
zone and a pull to the fovea) are not in the pattern: they were replaced from regions 1 to 30
(`axis_radial`, `axis_rim_from`, `axis_rim`; no pull to the fovea).

### A.1 `layers.LAYER_PARAMS` (built; the entries that the port changes are marked)

| Name | Default | Used in | From |
|---|---|---|---|
| `macula_gcl`, `macula_ipl`, `macula_inl`, `macula_opl` | the rows of the table in 2.1 (ten numbers each) | 2.1 | U; Najeeb 2022, Lavia 2020 |
| `pit_scale_reach`, `pit_floor_reach` | 1.0, 0.33 | 2.1 | U |
| `nfl_ring`, `nfl_base`, `nfl_nasal` | 1.7, 70.5 um, 9.2 um | 2.1 | U; Gabriele 2007 |
| `nfl_hump`, `nfl_hump_angle`, `nfl_hump_kappa` | (91.9, 109.0) um; (88.3, 88.3) degrees; 8 | 2.1 | U |
| `nfl_bend`, `nfl_bend_floor` | 15 degrees per mm, 43.8 degrees | 2.1; 3.6 item 3 | U |
| `nfl_fall`, `nfl_fovea`, `nfl_floor`, `nfl_taper`, `nfl_disc_floor` | (1.106, 1.539); (0.932, 1.6); 9 um; (5.5, 4.0); 0.85 disc radii | 2.1 | U; Jia 2017 |
| `outer`, `outer_reach`, `outer_power` | (150, 128) um; (0.62, 3.0); 1.6 | 2.1 | U (the first number of version 2's triple is the trait `outer_centre`) |
| `elm_to_bm` | (77 um, 14 um, 1.0 mm) | 2.1 | fitted on the base to Najeeb 2022 (version 2: (80, 9, 0.5)) |
| `hfl_share`, `ez_share`, `rpe_share` | 0.36; 0.31; 0.25 | 2.1; K1 | assumed (v2) |
| `fibre_raphe`, `fibre_fovea`, `fibre_nasal` | (-8, 0); 0.08; (2.0, 1.0) | 2.1 | v2. The rule of 3.6 that is carried does not read them |
| `t_crit`, `pit_width_sd`, `pit_floor`, `outer_centre` | (67, 9) um; 0.085; (8, 8, 4, 0, 40) um; (222, 9, 8) um | 2.3 | U; Chui 2014, Dubis 2012, Shiihara 2018 |
| `layer_scale_sd`, `nfl_scale_sd`, `hump_shift_sd` | 0.05; 0.07; 9 degrees | 2.3 | U (the prototype's eyes had 0.10 for the second) |
| `density_sd`, `density_bed_sd` | 0.10; 0.05 | 2.3 | v2 (the prototype's eyes had 0.08 for the first) |
| `lumen`, `free_zone`, `blood_flow` | (6.5 um, 0.06); (30 um, 0.20); (46 uL/min, 0.18, 2.8) | 2.3 | v2 (the prototype's eyes had a lumen of 6.6 um) |
| `zone_cap`, `ring_wobble` | 0.93; (0.09, 0.10, 0.40) | 2.4 | U |
| `length_nfl` | 30.0 mm/mm2 | 2.2 | v2; read by the text of 3.6 only |
| **`length_svp`, `length_icp`, `length_dcp`** | **26.9, 23.6, 21.7 mm/mm2** (base: 28.0, 26.0, 22.5) | 2.2; 3.1 step 1 | T (A1; Chan 2012). The prototype's `length` |
| `svp_fall`, `dcp_fall` | at (0, 2.5, 4, 8, 10, 13) mm: (1, 1, 0.77, 0.50, 0.36, 0.30); at (0, 2.5, 4.5, 8, 10, 13): (1, 1, 0.88, 0.79, 0.66, 0.60) | 2.2 | U; Lavia 2020, Torres-Villaros 2026 |
| `icp_axes`, `icp_fade` | (7.9, 10.0, 8.5, 7.0) mm temporal, nasal, superior, inferior; (0.685, 2.2) | 2.2 | U |
| **`rise_svp`, `rise_icp`, `rise_dcp`** | **(0.30, 60, 0), (0.25, 60, 2), (0.25, 60, 32)**: least, span um, start um (base: (0.15, 45, 0), (0.4, 40, 20), (0.4, 40, 32)) | 2.2; 2.4 item 3 | superficial J (eye 6001: beds 1 and 2 at 300 to 400 um); the two deeper P, with the published width of the intermediate zone (522 +- 120 um). The prototype's `foveal_rise`, `icp_from_um`, `dcp_from_um` |
| **`rise_power`** (new) | **(0.75, 0.5, 0.5)** | 2.2 | S (C8) for the first; J for the others |
| `foveal_reach` | (0.9, 1.5) mm | 2.2 | U |
| `disc_edge`, `disc_inner` | 1.0 and 0.55 disc radii | 2.2 | v2. The pattern has four numbers of its own at the nerve head (constants, below) |
| `rpc_from`, `rpc_rise`, `rpc_sheets`, `rpc_sheet_blend`, `rpc_levels`, `rpc_limits` | 17.9 um; 24 um; (62, 125) um; 20 um; (0.62, 0.38, 0.78, 0.27, 0.55, 0.83); (10, 4) um | 2.2; the text of 3.6 | v2; the blend as built |
| `svp_level`, `svp_blend` | (0.15, 0.75, 15 um, 25 um, 0.18, 0.1, 1.05); 45 um | 2.2 | U. The prototype's `svp_level` and `svp_level_thin` |
| `icp_depth`, `icp_limits`, **`icp_blend`**, `one_offset` | (1.5, 5.0) um; (0.6, 0.45); **(2, 30) um** (base: (20, 30)); 2 um | 2.2; 3.2 step 8 | U; the start of the blend goes with that of `rise_icp` |
| `dcp_depth`, `depth_noise` | (-1, 2) um; (0.06, 0.25) mm | 2.2 | U. The prototype's `dcp_spread_um` |
| `boundary_offset`, `cover`, `ride`, `large`, `large_from_disc` | (-3, 8) um; 6 um; 0.3; (20, 40) um; 0.3 mm | 3.4 | U; the last from version 2 (0 gives the prototype's step at the rim of the disc). The prototype's `artery_above_um`, `vein_below_um`, `vessel_cover_um` |

Struck from `layers.TRAITS`: `lattice_angle` (1.1).

### A.2 `bed_params.PARAMS`

The prototype keeps the rules of a tip in three places (`sprout.GROW`, and in its `PARAMS`
the entry `grow` with the rules of all beds and of each); the package keeps them in this one
dictionary. A rule of a tip is an entry whose name is in `beds.GROW_NAMES`. Where its
value differs between the beds, the entry holds the values of the superficial, the
intermediate and the deep bed one after the other and its name is in `beds.BY_BED` (marked
"by bed"); a pair by bed is six numbers. `beds.rules(params, bed)` gives the rules of one bed.

**The field**

| Name | Default | Used in | From; set on |
|---|---|---|---|
| `margin`, `halo`, `fine_inset` | 0.4, 1.0, 0.2 | 3.0, 6.2, 1.1 | v2; the halo M: the measured reach (6.2). Version 2 had 1.1 |
| `piece`, `tree_piece` | 0.0125, 0.012 | 3.2 step 13; 3.4 | U |
| `axis_pitch` | 0.020 | 3.1 | S (L) |

**Growth: the rules of a tip** (`beds.GROW_NAMES`)

| Name | Default | Used in (3.1) | From; set on |
|---|---|---|---|
| `step`, `cell`, `rounds`, `lattice`, `hard`, `least_length` | 0.010, 0.012, 24, 0.020, 0.45, 3.0 mm/mm2 | steps 2, 6, 7 | S (D: the rounds bound the reach) |
| `drive` (by bed) | 1.30, 0.53, 0.40 | step 1 | the first J (eye 6001: the density in the ring; the design before had 1.62); the others S (C8). All three with every row drawn: the first is to be set again with the drawn table (4; its design had 1.04 on the snapshot, which did not hold the length in every eye) |
| `response` (by bed) | 0.55, 0.55, 0.78 | step 1 | S (M: the length that growth leaves follows what it is driven for by this power) |
| `seed_c` (by bed) | 0.15, 0.30, 0.30 | step 2 | S (C8) |
| `seed_dev_deg` (by bed), `seed_dev_tight` | 18, 45, 18 degrees; 0.5 | step 3 | S (L); the third J (eye 6001) |
| `third` (by bed), `third_angle_deg` (by bed) | 0.10, 0.40, 0.25; (70, 110), (60, 120), (60, 110) degrees | step 3 | S (L) |
| `far` (by bed), `far_even` (by bed), `second_at`, `second_dev_deg` | 1.15, 1.05, 1.00; 0, 0.5, 0.5; 12; 25 degrees | step 5; the second wave | the first bed S (C8); the two deeper J (eyes 6001, 6006: the length at 2 mm nasal and the loops of a sparse eye) |
| `branch_least`, `branch_mean` (by bed), `branch_angle_deg` (by bed), `branch_until` | 4; 14, 9, 9 steps; (50, 85), (50, 85), (40, 70) degrees; 14 | steps 6, 7.6 | S (L); 14 for the first bed J |
| `room`, `room_probes`, `room_least`, `room_most` | 0.81; (0.4, 0.7, 1.0); 0.02; 0.08 | 7.6 | S (M: the density follows the room) |
| `dive` (by bed), `life` | 1, 1, 0; (12, 30) steps | step 6, 7.2 | S (L, and target A4). History: above |
| `reach`, `cone_deg` (by bed), `tip_reach`, `own_after`, `birth_clear`, `last_reach` | 0.024; 45, 75, 55 degrees; 0.011; 6 steps; 0.004; 0.024 | 7.1, step 8 | S (L); 45 for the first bed J (eye 6001: the length of through vessels) |
| `align` (by bed), `align_cross` | 0.35, 0.22, 0.35; 0.06 | 7.3 | S (L); the third J (eye 6001: the order towards the foot) |
| `wobble_deg` (by bed), `wobble_steps` (by bed) | 4, 12, 12 degrees; 6, 4, 6 steps | 7.3 | S (L); 12 for the two deeper beds T (A7) |
| `turn_cap_deg`, `barrier_turn_deg` | 40, 38 degrees | 7.3 | S (L) |
| `rim_split` | 0.3 | 7.5 | S (L) |
| `tiny` | 6.0e-4 mm2 | step 9c | S (L) |
| `gather`, `gather_power`, `gather_reach`, `widest_venous`, `widest_arterial` | 0.8 mm; 0.4; 0.30 mm; 1.75; 1.3 | step 9e | S; the reach J (the design before had 0.45 and no limit on the search; set when the reach of a field was measured, eye 6001) |
| `lumen_base`, `lumen_sd` (by bed), `ripple`, `ripple_lengths` | 0.95; 0.14, 0.10, 0.10; 0.11; (0.025, 0.07) | step 9f | T (A5) and U; **0.14 P** (the spread of the brightness of lines in 16 real scans of one device) |
| `ring_depth`, `ring_warp` | 0.08; 0.15 | steps 9h, 9i | S (D); T (D3) |

**What the beds read of an eye** (3.2 to 3.4)

| Name | Default | Used in | From; set on |
|---|---|---|---|
| `density_noise`, `density_lengths` | 0.12; (0.25, 0.7) | 3.2 step 5 | S (C8) |
| `foveal_dip` | (0.17, 0.03, 0.27, 0.75) | 3.2 step 5 | **J** (second stage: the measurers' rings about the fovea, eye 6001) |
| `vessel_band` | 0.012 | 3.2 step 3 | S (U) |
| `ring_spacing`, `ring_band`, `ring_shift`, `ring_offset`, `ring_arc_nodes`, `ring_warp_reach` | 0.032; 0.004; 1.0; 0.0015; 6; (0.004, 0.034) | 2.4; 3.2 steps 3, 4, 13 | U; T (D3: 3 um) |
| `ring_spoke_every`, `ring_spoke_lean_deg` | 0.11; (35, 70) degrees | 3.2 step 4 | **J** (second stage: eyes 6001 and 6002, the measurers' bands behind the ring) |
| `edge_band`, `edge_shift`, `edge_rough`, `edge_rough_lengths` | (0.020, 0.045); 0.15; (0.020, 0.022); (0.06, 0.18) | 3.2 step 3 | S (L); the bands J (eye 6001); **0.020 P** (the look of the hollow of a deep slab) |
| `zone_keep_deep` | 0.015 | 3.2 step 3 | T (D3), **after a fault seen in eye 6104** |
| `axis_lengths`, `axis_noise` | (0.4, 1.0); (0.25, 0.35, 0.10) | 3.2 step 6 | S (L); the third J (eye 6001) |
| `axis_av`, `axis_av_reach` | (1.0, 0.5); 0.3 | 3.2 step 6 | S (L) |
| `axis_radial`, `axis_rim_from`, `axis_rim` | 0.25; (0.02, 0.08); (0.08, 0.16) | 3.2 step 6 | **G** (regions 1 to 30, eye 6001 drawn like a tracing) |
| `axis_rim_share`, `axis_rim_lengths` | (0.5, 0.5); (0.15, 0.4) | 3.2 step 6 | S (L) |
| `axis_around`, `axis_radial_reach` | (0.3, 0.6); (0.35, 0.7) | 3.2 step 6 | S (L) |
| `axis_vortex`, `axis_vortex_reach`, `swirl_deg`, `axis_foot_lean` | 2.5; (0.3, 0.5); 30 degrees; 0.5 | 3.2 step 6; 5.1 | S (L: hand tracings and pictures of deep slabs); the last **J** (eye 6001: the order towards the foot) |
| `rise_reach` | 0.05 | 3.0 | S (D) |
| `under_gap_um`, `under_reach_um` | 2; (4, 20) um | 3.2 step 2 | T (version 2's 3.2, step 10) |
| `icp_levels`, `icp_keep_um`, `icp_level_run` | (0.8, 0.2); 4.5 um; 0.025 | 3.2 step 8 | D (the thickness that the layer model gives the bed, and the widest lumens); nothing measured |
| `sleeve_scale`, `sleeve_ragged`, `sleeve_kept_um`, `sleeve_twig_um`, `sleeve_from_ring`, `sleeve_least_um`, `sleeve_band` | 1.0; (0.3, 0.1, 0.3); (12, 20) um; (15, 20) um; (0.05, 0.15); 2 um; 0.002 | 3.3 | T (I1, I3, I4; Arthur 2019 for the raggedness); the scale **J** (eye 6001: the width of the zone by the missing length) |
| `artery_on_top`, `crossing_cell`, `crossing_gap_um` | (0.77, 0.62) temporal, nasal; 0.020; 2 um | 3.4 | U; Feist 1992 |
| `warp_um`, `warp_lengths`, `sinuous` | 4.5 um; (0.045, 0.14); 0.05 | 3.2 step 13 | U |

**Places, vessels between beds, lumens, the removal** (5.1 to 5.3; 3.2 steps 11, 12)

| Name | Default | Used in | From; set on |
|---|---|---|---|
| `points`, `twig_reach`, `apart` | 240 per mm2; 0.3; 0.10 | 5.1 | U |
| `vein_strip_from_um`, `spare_drains`, `twig_ports_under_um`, `ring_twig_reach` | 15 um; 0.12; 15 um; 0.035 | 5.1 | U; the last two S (L) |
| `arms_icp_feed`, `arms_icp_drain`, `arms_dcp_feed`, `arms_dcp_drain`, `arms_dcp_foot` | (3, 0.085), (2, 0.085), (2, 0.085), (3, 0.085), (3, 0.085): number, length mm | 5.1 | U; the last **J** (eye 6001; the count of vessels at a foot in another design of the second round). The entries of a stem are to be set again with the drawn table (4; its design had (6, 0.085), (5, 0.085), (3, 0.085) for the first three, not carried) |
| `landings`, `flow_per_landing` | (1, 2); 6.0e-4 mm3/s | 5.1 | U. Likewise to be set again (its design had (1, 6) and 0.8e-4, not carried) |
| `collecting_begins` | 0.8 | 5.1 | S; T (E4) |
| `bridges`, `bridges_edge`, `deep_inlets` | (9.0, 1.7) per mm2; 8.5 per mm; (25 per mm2, 0.09 mm) | 5.2 | U; the last S |
| `tip_tie_reach` | 0.08 | 5.2 | D |
| `a1`, `a2`, `a3`, `v1`, `v2`, `v3` | 1.22, 1.58, 2.2, 1.42, 1.75, 2.9 capillary lumens | 5.3 | An 2020 (8.4, 10.9, 9.8, 12.1 um on a capillary of 6.9 um); `a3` U; `v3` T (E4: 18.8 um) |
| `lumen_clip`, `vessel_lumen_sd` | (0.62, 1.45); 0.10 | 5.2, 5.3; 3.2 step 4 | U |
| `prune_reach`, `prune_check_shrink` | 0.5; 0.3 | 3.2 step 11 | D (with 0.35 mm one test build left a strand of 0.25 mm standing) |

**The drawn table** (section 4: "Decision" and "The rule, step by step")

| Name | Default | Used in | From; set on |
|---|---|---|---|
| `stems` | 1 (0 until work package M is merged, and in the reference test) | 4: 1 the drawn table, 0 every row of the node table | the decision of section 4; the pattern was measured with 0 |
| `keep_um` | (15, 23.5) um of average lumen: inside, outside | 4, item 2; step 2 | 23.5 um is the anchor `twig` of `geometry.GEOMETRY_PARAMS` (0.485 mm2, the thinnest twig that a fundus photograph shows); 15 um the label cut of version 2 (0.205 mm2). The prototype's `cut_inner_um`, `cut_um` |
| `keep_radii` | (0.8, 1.2) mm from the fovea | 4, item 2; step 2 | **X**. The prototype's `cut_radii` |
| `stem_give` | 1.2 mm2 of tissue per mm of stem | 4, item 3; step 5 | **X** (0.6 and 2.4 were tried on one or two eyes; unverified). The prototype's `give_per_mm` |
| `stem_tip_share` | 0.5 | 4, item 3; step 5 | **X** (0.2 and 0.7 were tried; unverified). The prototype's `tip_share` |
| `stem_piece`, `stem_least` | 0.025; 0.008 | 4, step 5 | D. The prototype's `step`, `least` |
| `label_um` | 15 um of average lumen | 4, item 5 | version 2's label cut. Read by no rule of the network: it is written into the description for whoever makes labels |

**The plan of an eye** (section 4, "What the plan makes of the drawn table")

| Name | Default | Used in | From |
|---|---|---|---|
| `artery_fed_straight` | 0.21 | 4, the plan, item 4 | U; An 2020, Cabral 2022 |
| `venous_kinds` | (0.33, 0.25, 0.155, 0.18, 0.05, 0.025, 0.01): S, SI, SID, ID, I, D, SD | 4, the plan, item 4 | U |
| `deep_cover`, `collecting_apart`, `collecting_from_terminal` | 0.45; 0.40; 0.26 | 4, the plan, items 4, 5 | U |

**The bed of the nerve fibre layer** (3.6, the rule that is carried: these go when the rule goes)

| Name | Default | Used in | From; set on |
|---|---|---|---|
| `rpc_spacing_um`, `rpc_full_um`, `rpc_more` | (46, 0.065, 30) um; 38 um; 0.75 | 3.6, item 2 | U (Yu 2015, Jia 2017); the last **J** (the measured 24.0 mm/mm2 at 2 mm nasal of the first version) |
| `rpc_length`, `rpc_length_range`, `rpc_depth` | 0.45; (0.25, 0.70); (0.25, 0.90) | 3.6, items 3, 4 | U; the range T (version 2's 3.6) |
| `rpc_join`, `rpc_reach` | 0.09; 0.30 | 3.6, item 6 | U |

**Flow** (5.4)

| Name | Default | Used in | From |
|---|---|---|---|
| `demand_kernel` | 0.35 | 5.4 | v2 |
| `haematocrit`, `artery_pressure`, `vein_pressure`, `cell_free_layer` | (0.42, 0.36); 62 mmHg; 18 mmHg; 0.9 um | 5.4; 1.3 | v2 (`hemo.PLASMA` is 1.2 cP) |

### A.3 Names of the prototype that are not carried

| Names | Why |
|---|---|
| `packing`, `path_noise`, `extra_links`, `forward`, `crossing_cost`, `straighten`, `ring_ease`, `vein_clearance_um`, `points_per_capillary`, `trunk_exponent`, `junction_exponent`, `capillary_flow`, `narrow_exponent`, `narrowest`, `widest`, `thin_clearance_um`, `rim_site_every`, `icp_planes_um`, `icp_plane_lengths`, `icp_link_reach`, `icp_link_share`, `icp_dive_share`, `ring_spoke_dev_deg` | read by nothing (23 names) |
| `free_zone_taper` | read only by a function that nothing calls |
| `regress_below`, `regress_rounds` | read only by the prototype's own solve, which is not carried (5.4) |
| `icp_spread_um`; the second number of `spare_drains`; the second number of the prototype's `rpc_length`; the entries of `points` and of `branches` for the deeper beds | read by nothing, or only by a function that nothing calls |
| `link`, `seek_cap_deg` | the turn towards a found vessel never acts while `link` equals `reach` (0.2, item 3) |
| `rim_arrive_sin`, `rim_far`, `rim_ends` | the branch along an inner edge is never opened: a tip that arrives there ends (3.1, 7.5) |
| `stop_turn_deg`, `stop_turn_share`, `under_artery_every`, `under_artery_probe`, `under_artery_reach`, `drop_undrained`, `axis_rim_always`, `axis_across`, `start_spread`, `second_turn_deg` | switched off or 0 in the pattern that was measured; the two rules that the first three and the next three belong to were tried and not kept |
| `branch_room` | the two probes of a branch where `grow` is given no room function, and (its larger number, 0.030) a pad of the occupancy that `room_most` exceeds. The pattern always gives the function (`room` / D), so in the port `side_room` is required and the pad is `room_most` + `cell` |
| of the design of the drawn table: `floor_lumens`, `wave_um`, `wave_lengths`, `wave_rise` | off in the design (a floor of capillary lumens for a stem; a swing of a stem about the course of the node table, which was tried and moved no count) |
| of the same design: its bed parameters (`landings` (1, 6), `flow_per_landing` 0.8e-4, six, five and three short vessels, the drive 1.04 of the superficial bed) | the need is carried (section 4, what has to be set again); the numbers were set for the snapshot of the generator and are not |
| `branches` (2 tips at a place on a twig) | written into the rule (5.1, item 4) |
| `icp_from_um`, `dcp_from_um`, `foveal_rise`, `foveal_reach`, `icp_axes`, `icp_fade`, `svp_fall`, `dcp_fall`, `ring_wobble`, `svp_level`, `svp_level_thin`, `dcp_spread_um`, `vessel_cover_um`, `artery_above_um`, `vein_below_um`, `rpc_from_um`, `length`, `rise_power` | entries of `layers.LAYER_PARAMS` under the names of A.1; the pattern reads them from the layer model, so that no number is kept twice |
| the streams `inlet`, `tie` | read by nothing in the pattern |

### A.4 Numbers that are written into a rule

Not parameters: each stands in its rule in the text, and a change of it is a change of the
rule.

- *Growth (3.1)*: the jitter of a lattice 0.45; a seed at least 16 um from every place and
  where the barrier is below 0.3; the gain of a tip 0.6 + 0.8 h; fusion with the end of a
  tip only when the headings are opposed beyond -0.5 or by rank; the ages of 3 steps; the
  turn at a barrier (weights 1.5 d and 2d - 1); the eight tries of 25 to 100 degrees; a
  branch asked again 2 steps later; a first branch 2 steps later; nodes equal within 1e-7
  mm; crossings inside (1e-9, 1 - 1e-9); lengths rounded to 1e-9 mm; 720 directions and five
  samples for the innermost vessels; the factor 0.98 x `a1` from which a grown piece is an
  arteriole or a venule.
- *The nerve head*: no tip within 0.98 disc radii; the superficial kind only within 1.02; no
  place of a deeper bed within 1.03; no beginning of a collecting venule within 1.05.
- *The fovea (3.2)*: the rules of the fovea neutral 0.75 mm outside their line; the spacings
  0.040 and 0.042 mm of the two deeper edges; the pad of 0.07 mm for the nodes of the ring;
  the padded box 0.08 mm; the drawn rows 0.25 mm beyond the built box.
- *Sleeves and crossings (3.3, 3.4)*: the lower wall within 30 um of the sheet and the fade
  over 40 um; the search of 0.2 mm; the sheet lowered within 0.08 mm of a drawn node, by
  0.75 lumens; a crossing changes roles within 0.020 mm + 1.5 x both radii; three nearest
  nodes within 0.3 mm; the fade over 0.03 mm; two passes.
- *Places (5.1, 5.2)*: the point 14 um beside a terminal; the spread of arms 0.5 radians;
  the angles 25 + 30 u and 75 + 30 u degrees; the free steps of a tip that leaves a drawn
  vessel; the lower wall of a vein within 5 um of the sheet; the hub 0.15 mm and 0.10 - 0.5 d;
  the rings of 0.06 and 0.11 mm for landings, 0.10 and 0.08 mm apart; the bow 0.12 of a
  collecting venule; the margins 0.02 and 0.03 mm at the inner edges; fall_2^2 above 0.04; a
  capillary between beds within 0.045 mm, an inlet within 0.06 mm.
- *Courses (3.2, step 13)*: the bow 0.16; the turns 0.7 + 0.8 h of a swing and its size 0.5
  + h; the share 0.35 of the waviness in the nerve fibre bed.
- *The plan (4)*: 0.7 x 0.26 x (0.25 + 0.75 h) for the beginning of a collecting venule;
  twelve rounds, each move 0.25 of the lack; no deep bed where the inner retina has less than
  *t_crit* + 45 um within 1.5 mm of the fovea.
- *The drawn table (4)*: the cube root below the least flow of the node table in the law of
  lumen against flow; a stem never wider than the row it lies on nor than the piece it
  hangs on.
- *The nerve fibre bed (3.6)*: 520 candidates per mm2 in tiles of 0.25 mm; the ellipse 0.55 x
  `rpc_length` by 0.567 over the number per mm; steps of 0.012 mm; the wave of 1.6 um over
  0.12 to 0.5 mm; vessels of 30 um and more, their radius + 4 um; at least 8 points; none
  within 0.55 disc radii, a side ends within 0.5; the fibre direction of item 3 (1.7 mm and
  43.8 degrees are `nfl_ring` and `nfl_bend_floor` of the layer model).
- *The solve (5.4)*: the grid of 20 um for the demand of a root; a segment of a tree not
  shorter than 1e-5 mm and a piece of the solve not shorter than 1e-6 mm.
