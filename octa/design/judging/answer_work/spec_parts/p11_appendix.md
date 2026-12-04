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
