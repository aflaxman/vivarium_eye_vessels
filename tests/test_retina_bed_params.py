"""The parameters of the capillary beds: one dictionary of numbers, and its merge.

The dictionary is stated here a second time, name for name and number for number, a
whole number where it counts something. A default that changes changes the beds of
every eye, and this table with it.
"""

import ast
import dataclasses
import json
import math
import re
from pathlib import Path
from types import MappingProxyType
from typing import Any

import numpy as np
import pytest

from vivarium_eye_vessels.retina import (
    bed_params,
    crowns,
    downhill,
    drains,
    geometry,
    layers,
    lines,
    plexus,
    side_trees,
)

# One entry per line: its name, then its number or its numbers. A number that is written
# without a point is a whole number.
THE_TABLE = """
    margin 0.4
    halo 1.5
    fine_inset 0.2
    piece 0.0125
    tree_piece 0.012
    axis_pitch 0.020

    step 0.010
    cell 0.012
    rounds 24
    lattice 0.020
    hard 0.45
    greatest_gap 0.5
    least_length 3.0
    drive 1.30 0.53 0.40
    response 0.55 0.55 0.78
    seed_c 0.15 0.30 0.30
    seed_dev_deg 18.0 45.0 18.0
    seed_dev_tight 0.5
    third 0.10 0.40 0.25
    third_angle_deg 70.0 110.0 60.0 120.0 60.0 110.0
    far 1.15 1.05 1.00
    far_even 0.0 0.5 0.5
    second_at 12
    second_dev_deg 25.0
    branch_least 4
    branch_mean 14.0 9.0 9.0
    branch_angle_deg 50.0 85.0 50.0 85.0 40.0 70.0
    branch_until 14
    room 0.81
    room_probes 0.4 0.7 1.0
    room_least 0.02
    room_most 0.08
    dive 1 1 0
    life 12 30
    reach 0.024
    cone_deg 45.0 75.0 55.0
    tip_reach 0.011
    own_after 6
    birth_clear 0.004
    last_reach 0.024
    align 0.35 0.22 0.35
    align_cross 0.06
    wobble_deg 4.0 12.0 12.0
    wobble_steps 6 4 6
    turn_cap_deg 40.0
    barrier_turn_deg 38.0
    rim_split 0.3
    tiny 0.0006
    gather 0.8
    gather_power 0.4
    gather_reach 0.30
    widest_venous 1.75
    widest_arterial 1.3
    lumen_base 0.95
    lumen_sd 0.14 0.10 0.10
    ripple 0.11
    ripple_lengths 0.025 0.07
    ring_depth 0.08
    ring_warp 0.15

    density_noise 0.12
    density_lengths 0.25 0.7
    foveal_dip 0.17 0.03 0.27 0.75
    vessel_band 0.012
    ring_spacing 0.032
    ring_band 0.004
    ring_shift 1.0
    ring_offset 0.0015
    ring_lumen 1.0
    ring_arc_nodes 6
    ring_warp_reach 0.004 0.034
    ring_spoke_every 0.11
    ring_spoke_lean_deg 35.0 70.0
    edge_band 0.020 0.045
    edge_shift 0.15
    edge_rough 0.020 0.022
    edge_rough_lengths 0.06 0.18
    zone_keep_deep 0.015
    axis_lengths 0.4 1.0
    axis_noise 0.25 0.35 0.10
    axis_av 1.0 0.5
    axis_av_reach 0.3
    axis_radial 0.25
    axis_rim_from 0.02 0.08
    axis_rim 0.08 0.16
    axis_rim_share 0.5 0.5
    axis_rim_lengths 0.15 0.4
    axis_around 0.3 0.6
    axis_radial_reach 0.35 0.7
    axis_vortex 2.5
    axis_vortex_reach 0.3 0.5
    swirl_deg 30.0
    axis_foot_lean 0.5
    rise_reach 0.05
    under_gap_um 2.0
    under_reach_um 4.0 20.0
    icp_levels 0.8 0.2
    icp_keep_um 4.5
    icp_level_run 0.025
    sleeve_scale 1.0
    sleeve_ragged 0.3 0.1 0.3
    sleeve_kept_um 12.0 20.0
    sleeve_twig_um 15.0 20.0
    sleeve_from_ring 0.05 0.15
    sleeve_least_um 2.0
    sleeve_band 0.002
    artery_on_top 0.77 0.62
    crossing_cell 0.020
    crossing_gap_um 2.0
    warp_um 4.5
    warp_lengths 0.045 0.14
    sinuous 0.05

    points 240.0
    twig_reach 0.3
    apart 0.10
    vein_strip_from_um 15.0
    spare_drains 0.12
    twig_ports_under_um 15.0
    ring_twig_reach 0.035
    arms_icp_feed 3 0.085
    arms_icp_drain 2 0.085
    arms_dcp_feed 2 0.085
    arms_dcp_drain 3 0.085
    arms_dcp_foot 3 0.085
    landings 1 2
    flow_per_landing 0.0006
    collecting_begins 0.8
    bridges 9.0 1.7
    bridges_edge 8.5
    deep_inlets 25.0 0.09
    tip_tie_reach 0.08
    a1 1.22
    a2 1.58
    a3 2.2
    v1 1.42
    v2 1.75
    v3 2.9
    lumen_clip 0.62 1.45
    vessel_lumen_sd 0.10
    prune_reach 0.5
    prune_check_shrink 0.3

    stems 1
    keep_um 15.0 23.5
    keep_radii 0.8 1.2
    stem_give 1.2
    stem_tip_share 0.5
    stem_piece 0.025
    stem_least 0.008
    label_um 15.0

    artery_fed_straight 0.21
    venous_kinds 0.33 0.25 0.155 0.18 0.05 0.025 0.01
    deep_cover 0.45
    collecting_apart 0.40
    collecting_from_terminal 0.26

    side_trees 0
    side_tree_knee_um 1.0
    side_tree_knee_powers 1.0 1.05
    side_tree_held_um 9.0 90.0
    side_tree_meander_um 30.0
    side_tree_meander_lengths 0.45 1.0
    side_tree_meander_fade 0.3
    side_tree_course_mm 0.05
    side_tree_course_um 32.0
    side_tree_keep_um 18.0
    side_tree_end_apart 0.12
    side_tree_end_turn_deg 48.0
    side_tree_end_leave_deg 125.0
    side_tree_end_twin 0.186
    side_tree_lost_taper_um 12.0
    side_tree_taper_um 23.0 26.7
    side_tree_zone_um 11.7
    side_tree_zone_rise_um 53.1
    side_tree_stem_taper_um 30.3

    side_tree_step 0.008
    side_tree_every 0.17
    side_tree_every_branch 0.19
    side_tree_uneven 0.415
    side_tree_shortest 0.08
    side_tree_longest 0.367
    side_tree_power 1.46
    side_tree_per_lumen 35.1
    side_tree_of_host 0.597
    side_tree_leave_long 60.0
    side_tree_leave_short 70.0
    side_tree_leave_sd 9.0
    side_tree_bend_within 0.08
    side_tree_wind 10.0
    side_tree_wind_long 0.66
    side_tree_wind_kept 0.72
    side_tree_back 0.07
    side_tree_room 0.0605
    side_tree_turn_run 50.0
    side_tree_turn 50.0
    side_tree_curve_long 0.16
    side_tree_curve_short 0.05
    side_tree_even 12
    side_tree_even_long 24
    side_tree_fork_from 0.12
    side_tree_fork_low 0.45
    side_tree_fork_high 0.8
    side_tree_fork_deg_low 24.0
    side_tree_fork_deg_high 46.7
    side_tree_generations 4
    side_tree_farthest 1.4
    side_tree_fill_long 1.67
    side_tree_fill_short 0.406
    side_tree_fill_ratio 0.72
    side_tree_fill_apart 0.235
    side_tree_fill_same 1.39
    side_tree_fill_every 0.998
    side_tree_fill_least 0.6
    side_tree_fill_per_lumen 61.2
    side_tree_fill_farthest 0.21
    side_tree_fill_rounds 6
    side_tree_fill_turn 60.0
    side_tree_fill_leave 72.5
    side_tree_fill_reach 0.31
    side_tree_fill_fan 0.16
    side_tree_clear_short 0.0195
    side_tree_clear_long 0.0506
    side_tree_run_low 0.4
    side_tree_run_high 0.75
    side_tree_aim_from 2.2
    side_tree_aim_deg 0.0
    side_tree_aim_low 0.55
    side_tree_aim_high 0.95
    side_tree_aim_most 1.2
    side_tree_end_lumen 1.2
    side_tree_beyond 0.0364
    side_tree_law 4.0
    side_tree_widest 5.54
    side_tree_of_wall 0.8
    side_tree_ease 0.42
    side_tree_thin 0.0379
    side_tree_waviness 0.32
    side_tree_pull_um 16.0
    side_tree_pull_mm 0.11

    side_tree_rim_ends 0.488
    side_tree_rim_apart 0.372
    side_tree_rim_gap 0.782
    side_tree_rim_from_low 0.1
    side_tree_rim_from_high 1.3
    side_tree_rim_lumen 1.17
    side_tree_rim_lumen_out 1.8
    side_tree_rim_over 0.35
    side_tree_rim_slope 0.042
    side_tree_rim_pull 0.1
    side_tree_rim_turn 65.0
    side_tree_rim_clear 0.022
    side_tree_rim_bare 0.16
    side_tree_rim_keep 0.1
    side_tree_rim_aside 0.6
    side_tree_rim_deepest 0.08
    side_tree_rim_taut 0.15
    side_tree_rim_wavy 0.016
    side_tree_ring_lumen 1.25
    side_tree_ring_farther 0.035
    side_tree_ring_broken 0.1

    line_cell 0.005
    line_amount 0.75
    line_between 0.024 0.2
    line_uneven 0.0
    line_uneven_lengths 0.368 0.84
    line_edge_between 0.09
    line_edge_between_mm 0.174
    line_edge_sides 1.0
    line_distance_sd 0.1
    line_level 0.22
    line_direction_sd_deg 31.1
    line_directions 16
    line_steer 6.4
    line_steer_uneven 0.088
    line_steer_lengths 0.5 1.2
    line_steer_wall 1.19
    line_steer_wall_mm 0.06
    line_steer_edge 8.0
    line_sight 0.622
    line_way_lumen 1.5
    line_lean 1.8
    line_lean_mm 0.12
    line_smooth 0.053
    line_wander_deg 4.1
    line_wander_lengths 0.25 0.6
    line_wiggle_deg 7.3
    line_wiggle_lengths 0.106 0.234
    line_edge_mm 0.133
    line_edge_level 0.6
    line_edge_contrast 0.5
    line_edge_lengths 0.35 0.8
    line_around 0.9
    line_around_mm 0.98
    line_edge_calm 0.6
    line_edge_calm_mm 0.3
    line_beyond_artery 0.0185
    line_beyond_vein 0.0116
    line_beyond_uneven 0.588
    line_beyond_lengths 0.4 0.9
    line_beyond_lumens 1.0
    line_left_out 0.00348
    line_left_out_most 0.12
    line_shortest 0.03
    line_join_mm 0.045
    line_join_share 0.908
    line_dive_every 0.35
    line_rung_mm 0.0545
    line_rung_aside 2.5
    line_tip_mm 0.09
    line_tip_aside 2.0
    line_gap 1.3
    line_gap_most 0.028
    line_gap_outside 0.35
    line_gap_edge 0.055
    line_gap_bow 0.004
    line_gap_lumen 1.0
    line_gap_lumen_sd 0.25
    line_ease_rounds 30
    line_ease 0.2
    line_piece 0.0125
    line_lumen 0.9
    line_foot 0.425
    line_foot_mm 0.074
    line_edge_lumen 0.5
    line_edge_lumen_mm 0.5
    line_lumen_sd 0.22
    line_lumen_held 0.6 1.7
    line_lumen_along 0.14
    line_lumen_tie 0.85
    line_sink 0.05
    line_waviness 0.4
    superficial_patch_sd 0.06
    superficial_patch_lengths 0.8 2.0

    middle_line_amount 1.8
    middle_line_edge_level 0.2
    middle_line_lean 1.0
    middle_line_dive_every 0.0
    middle_line_gap 0.0
    middle_line_lumen 0.80
    middle_level_um 12.0
    middle_level_lengths 0.2 0.5
    middle_patch_sd 0.1
    middle_patch_lengths 0.4 1.6
    middle_patch_lumens 0.22 1.5
    middle_edge_farther 0.13

    deep_line_amount 0.9
    deep_line_uneven 0.12
    deep_line_edge_between 0.12
    deep_line_edge_between_mm 0.6
    deep_line_distance_sd 0.33
    deep_line_level 0.376
    deep_line_steer 4.0
    deep_line_steer_wall 1.93
    deep_line_steer_uneven 0.586
    deep_line_way_lumen 0.7
    deep_line_sight 0.9
    deep_line_lean 1.16
    deep_line_smooth 0.113
    deep_line_wander_deg 14.0
    deep_line_wander_lengths 0.15 0.45
    deep_line_wiggle_deg 9.0
    deep_line_edge_level 0.4
    deep_line_edge_calm 0.0
    deep_line_around 0.6
    deep_line_around_mm 2.0
    deep_line_left_out 0.0
    deep_line_left_out_most 0.0
    deep_line_gap 0.75
    deep_line_gap_most 0.0
    deep_line_gap_outside 0.35
    deep_line_gap_edge 0.06
    deep_line_gap_lumen 0.52
    deep_line_join_mm 0.0476
    deep_line_join_share 0.1
    deep_line_rung_mm 0.06
    deep_line_tip_mm 0.0877
    deep_line_edge_lumen -0.4
    deep_line_edge_lumen_mm 0.2
    deep_line_lumen 0.9
    deep_line_lumen_sd 0.2
    deep_line_lumen_held 0.45 1.8
    deep_line_lumen_along 0.3
    deep_line_lumen_tie 0.7
    deep_line_foot 0.0816
    deep_line_foot_mm 0.055
    deep_edge_farther 0.0
    deep_edge_wide 0.13
    deep_edge_rough 0.1
    deep_edge_lengths 0.25 0.9
    deep_points_from_edge_mm 0.15
    deep_crowns_from_edge_mm 0.06
    deep_patch_sd 0.18
    deep_patch_lengths 0.3 0.9
    deep_rim_wider 0.0
    deep_rim_wider_mm 0.8
    deep_sway_sd 0.2
    deep_sway_lengths 0.12 0.40
    deep_held_um 5.5 12.0

    deep_drain_power 0.18
    deep_drain_unit 0.1
    deep_drain_held 0.55 1.9

    downhill_from_mm2 0.0016
    downhill_road 0.7
    downhill_reach 0.9
    downhill_weak 0.3
    downhill_weak_mm 0.3 1.2
    downhill_edge_mm 0.16
    downhill_around 0.75
    downhill_around_edge 0.45
    downhill_around_edge_mm 0.25
    downhill_from_edge 2.5
    downhill_from_edge_mm 0.30
    downhill_hold_mm 0.03 0.30
    downhill_hold_over_mm 0.10
    downhill_free 1.0
    downhill_free_deg 35.0
    downhill_free_lengths 0.14 0.45
    downhill_across 0.15
    downhill_shortest_mm 0.0

    deep_eyes_differ 0

    crown_arms 2 4
    crown_fans 0.9
    crown_long 0.16
    crown_spread 0.35
    crown_longest 0.48
    crown_shortest 0.045
    crown_unequal 0.8
    crown_trunks 1.0
    crown_trunk 0.12 0.4
    crown_clear 0.024
    crown_free 0.05
    crown_wander_deg 10.0
    crown_bend_deg 45.0
    crown_outward 0.12
    crown_fork 0.12 0.45
    crown_fork_deg 18.0 34.0
    crown_fork_again 0.85
    crown_widest 1.46
    crown_lumen 0.77
    crown_more 0.0
    crown_more_mm 0.5
    crown_more_power 0.6
    crown_trunk_lumen 0.77
    crown_venule 2.08
    pathway_lumen 0.6

    rpc_spacing_um 46.0 0.065 30.0
    rpc_full_um 38.0
    rpc_more 0.75
    rpc_length 0.45
    rpc_length_range 0.25 0.70
    rpc_depth 0.25 0.90
    rpc_join 0.09
    rpc_reach 0.30

    demand_kernel 0.35
    haematocrit 0.42 0.36
    artery_pressure 62.0
    vein_pressure 18.0
    cell_free_layer 0.9
"""
# The rules of growth that differ between the beds: one value, or one pair, for the
# superficial, the intermediate and the deep bed.
BY_BED = """
    drive response seed_c seed_dev_deg third far far_even branch_mean dive cone_deg align
    wobble_deg wobble_steps lumen_sd
""".split()
A_PAIR_BY_BED = ("third_angle_deg", "branch_angle_deg")
SWITCHES = ("dive", "stems", "side_trees", "deep_eyes_differ")
# The numbers of a field with side trees that are of none of the five rules: those of its
# drawn vessels, the share of the waviness that a node of a tree takes, how far a branch draws
# its vessel and three of its terminal ring; what the depth of the intermediate bed, the inner
# edge and the lumens of the deep bed do, and what keeps from that edge; and the lumen of a
# venule that goes up from a crown and the share of their lumens that the vessels between the
# beds have.
OF_THE_VESSELS_BETWEEN_SIDE_TREES = """
    side_tree_knee_um side_tree_knee_powers side_tree_held_um side_tree_meander_um
    side_tree_meander_lengths side_tree_meander_fade
    side_tree_course_mm side_tree_course_um side_tree_keep_um side_tree_end_apart
    side_tree_end_turn_deg side_tree_end_leave_deg side_tree_end_twin side_tree_lost_taper_um
    side_tree_taper_um side_tree_zone_um side_tree_zone_rise_um side_tree_stem_taper_um
""".split()
OF_THE_FIELD_WITH_SIDE_TREES = """
    side_tree_waviness side_tree_pull_um side_tree_pull_mm side_tree_ring_lumen
    side_tree_ring_farther side_tree_ring_broken
""".split()
OF_THE_SUPERFICIAL_BED_IN_LINES = ["superficial_patch_sd", "superficial_patch_lengths"]
OF_THE_DEEPER_BEDS_IN_LINES = """
    middle_level_um middle_level_lengths middle_patch_sd middle_patch_lengths
    middle_patch_lumens middle_edge_farther deep_edge_farther deep_edge_wide deep_edge_rough
    deep_edge_lengths deep_points_from_edge_mm deep_crowns_from_edge_mm
    deep_patch_sd deep_patch_lengths
    deep_rim_wider deep_rim_wider_mm deep_sway_sd deep_sway_lengths deep_held_um
""".split()
# The entries that are given in micrometres, where every other length is in mm.
IN_MICROMETRES = """
    under_gap_um under_reach_um icp_keep_um sleeve_kept_um sleeve_twig_um sleeve_least_um
    crossing_gap_um warp_um vein_strip_from_um twig_ports_under_um keep_um label_um
    side_tree_knee_um side_tree_held_um side_tree_meander_um side_tree_course_um
    side_tree_keep_um side_tree_lost_taper_um side_tree_taper_um side_tree_zone_um
    side_tree_zone_rise_um side_tree_stem_taper_um side_tree_pull_um middle_level_um
    deep_held_um rpc_spacing_um rpc_full_um cell_free_layer
""".split()
# Names that an earlier generator of the beds had and that nothing of the pattern reads,
# or that the rules never open with the values in force: they are not carried.
NOT_CARRIED = """
    packing path_noise extra_links forward crossing_cost straighten ring_ease
    vein_clearance_um points_per_capillary trunk_exponent junction_exponent capillary_flow
    narrow_exponent narrowest widest thin_clearance_um rim_site_every icp_planes_um
    icp_plane_lengths icp_link_reach icp_link_share icp_dive_share ring_spoke_dev_deg
    free_zone_taper regress_below regress_rounds icp_spread_um link seek_cap_deg
    rim_arrive_sin rim_far rim_ends stop_turn_deg stop_turn_share under_artery_every
    under_artery_probe under_artery_reach drop_undrained axis_rim_always axis_across
    start_spread second_turn_deg branch_room floor_lumens wave_um wave_lengths wave_rise
    branches grow arms
""".split()
# Names that the same generator had for numbers of the layer model, which has them
# under names of its own.
OF_THE_LAYER_MODEL = """
    icp_from_um dcp_from_um foveal_rise foveal_reach icp_axes icp_fade svp_fall dcp_fall
    ring_wobble svp_level svp_level_thin dcp_spread_um vessel_cover_um artery_above_um
    vein_below_um rpc_from_um length rise_power
""".split()


def as_written(number: str) -> int | float:
    return float(number) if "." in number else int(number)


def the_defaults() -> dict[str, Any]:
    """The table above as a dictionary: a number, or a tuple of several."""
    defaults: dict[str, Any] = {}
    for line in THE_TABLE.split("\n"):
        if not line.strip():
            continue
        name, *numbers = line.split()
        assert name not in defaults, name
        values = tuple(as_written(number) for number in numbers)
        defaults[name] = values if len(values) > 1 else values[0]
    return defaults


def entries(value: Any) -> tuple[Any, ...]:
    return value if isinstance(value, tuple) else (value,)


def the_comments() -> dict[str, list[str]]:
    """For every entry of the dictionary, in its order, the lines of the comment that
    stands above it in the module; entries that follow each other under one comment
    share it."""
    source = Path(bed_params.__file__).read_text(encoding="utf-8")
    table = source[source.index("PARAMS: dict[str, Any] = dict(") :]
    table = table[: table.index("\n)\n")]
    comments: dict[str, list[str]] = {}
    above: list[str] = []
    begun = False
    for line in table.split("\n")[1:]:
        text = line.strip()
        if text.startswith("#"):
            if not begun:
                above, begun = [], True
            above.append(text[1:].strip())
        else:
            comments[text.split("=")[0]] = above
            begun = False
    return comments


def test_the_dictionary_is_the_table_of_the_parameters() -> None:
    """Name for name, number for number and kind for kind."""
    defaults = the_defaults()
    assert len(defaults) == 455
    assert set(bed_params.PARAMS) == set(defaults)
    for name, default in defaults.items():
        value = bed_params.PARAMS[name]
        assert type(value) is type(default), name
        assert value == default, name
        kinds = [type(entry) for entry in entries(value)]
        assert kinds == [type(entry) for entry in entries(default)], name


def test_every_default_is_a_number_or_a_flat_tuple_of_numbers() -> None:
    """So that the dictionary can be written into a model specification and into the
    description of a network, and checked entry by entry."""
    for name, value in bed_params.PARAMS.items():
        assert type(name) is str and name.isidentifier() and name == name.lower()
        assert type(value) in (int, float, tuple), name
        if isinstance(value, tuple):
            assert len(value) >= 2, name
        for entry in entries(value):
            assert type(entry) in (int, float), name
            assert math.isfinite(entry), name
    # the whole numbers are those that count something, and a switch is 0 or 1
    whole = {
        name
        for name, value in bed_params.PARAMS.items()
        if all(type(entry) is int for entry in entries(value))
    }
    assert whole == {
        "rounds",
        "second_at",
        "branch_least",
        "branch_until",
        "dive",
        "life",
        "own_after",
        "wobble_steps",
        "ring_arc_nodes",
        "landings",
        "stems",
        "side_trees",
        "side_tree_even",
        "side_tree_even_long",
        "side_tree_generations",
        "side_tree_fill_rounds",
        "line_directions",
        "line_ease_rounds",
        "crown_arms",
        "deep_eyes_differ",
    }
    counted_and_measured = {
        name
        for name, value in bed_params.PARAMS.items()
        if {type(entry) for entry in entries(value)} == {int, float}
    }
    assert counted_and_measured == {
        "arms_icp_feed",
        "arms_icp_drain",
        "arms_dcp_feed",
        "arms_dcp_drain",
        "arms_dcp_foot",
    }
    for name in SWITCHES:
        assert set(entries(bed_params.PARAMS[name])) <= {0, 1}, name
    # a network draws kept segments and stems unless it is told to draw every row
    assert bed_params.PARAMS["stems"] == 1
    # and a field is built without side trees unless it is told to build with them
    assert bed_params.PARAMS["side_trees"] == 0
    # and all eyes have one set of numbers unless they are told to differ
    assert bed_params.PARAMS["deep_eyes_differ"] == 0


def test_the_parameters_of_the_side_trees_are_a_part_of_their_own() -> None:
    """Entries between the plan of an eye and the bed of the nerve fibre layer, in one
    run: the switch, the 18 numbers of the drawn vessels under side trees, those of the
    rule of the trees, those of the superficial bed in lines with the two by which its lumens
    go up and down from place to place, those in which the intermediate and the deep bed in
    lines differ from it, those of the drainage of the deep bed, those of the ways by which
    its lines run to the feet, the switch by which eyes differ in them, those of the crowns, and the share of their lumens that the
    vessels between the beds have. The five rules know no parameters, and their numbers stand
    here a second time: every number of ``side_trees.Rule`` under ``side_tree_`` and its name,
    every number of ``lines.Rule`` under ``line_`` and its name, every number of
    ``drains.Rule`` under ``deep_drain_`` and its name, every number of ``downhill.Rule``
    under ``downhill_`` and its name and every number of ``crowns.Rule`` under ``crown_`` and
    its name, with the defaults of the rules and in their kinds."""
    names = list(bed_params.PARAMS)
    first, last = names.index("side_trees"), names.index("rpc_spacing_um")
    part = names[first:last]
    assert names[first - 1] == "collecting_from_terminal"
    prefixes = ("side_tree", "line_", "middle_", "deep_line_", "deep_edge_", "deep_patch_")
    prefixes += ("deep_rim_", "deep_sway_", "deep_held_", "deep_drain_", "downhill_")
    prefixes += ("deep_points_", "deep_crowns_", "deep_eyes_")
    prefixes += ("superficial_patch_", "crown_", "pathway_lumen")
    assert [name for name in names if name.startswith(prefixes)] == part
    assert part[1:19] == OF_THE_VESSELS_BETWEEN_SIDE_TREES
    apart = {*OF_THE_VESSELS_BETWEEN_SIDE_TREES, *OF_THE_FIELD_WITH_SIDE_TREES}
    apart |= {"crown_venule", "pathway_lumen"}
    for rule, prefix, count in (
        (side_trees.Rule(), "side_tree_", 79),
        (lines.Rule(), "line_", 71),
        (drains.Rule(), "deep_drain_", 3),
        (downhill.Rule(), "downhill_", 18),
        (crowns.Rule(), "crown_", 23),
    ):
        of_the_rule = {prefix + n: v for n, v in dataclasses.asdict(rule).items()}
        assert len(of_the_rule) == count, prefix
        assert not apart & set(of_the_rule), prefix
        assert {n for n in part if n.startswith(prefix)} - apart == set(of_the_rule)
        for name, value in of_the_rule.items():
            assert bed_params.PARAMS[name] == value, name
            assert type(bed_params.PARAMS[name]) is type(value), name
    of_the_deeper_beds = [n for n in part if n.startswith(("middle_", "deep_"))]
    assert [
        n for n in part if n.startswith("superficial_")
    ] == OF_THE_SUPERFICIAL_BED_IN_LINES
    assert len(part) == 1 + 18 + 6 + 79 + 71 + 2 + len(of_the_deeper_beds) + 18 + 23 + 2


def test_a_number_of_the_lines_of_a_deeper_bed_is_one_of_the_superficial_bed_again() -> None:
    """``deep_line_*`` and ``middle_line_*`` name the numbers in which the two deeper beds
    differ from the superficial one, each by the name of a number of ``lines.Rule`` and in
    its kind, so that one rule lays all three. A name that is none of the rule would be set
    without a word."""
    of_the_rule = dataclasses.asdict(lines.Rule())
    of_the_beds = [n for n in bed_params.PARAMS if n.startswith(("middle_", "deep_"))]
    found = []
    for prefix in ("middle_line_", "deep_line_"):
        for name in (n for n in of_the_beds if n.startswith(prefix)):
            of_all, value = of_the_rule[name.removeprefix(prefix)], bed_params.PARAMS[name]
            assert type(value) is type(of_all), name
            kinds = [type(entry) for entry in entries(value)]
            assert kinds == [type(entry) for entry in entries(of_all)], name
            found.append(name)
    assert len(found) >= 10
    # what is left of the deeper beds is no number of a line, and one is of the grown bed
    left = [name for name in of_the_beds if name not in found]
    of_the_drainage = [
        f"deep_drain_{field.name}" for field in dataclasses.fields(drains.Rule)
    ]
    of_the_beds_alone = [*OF_THE_DEEPER_BEDS_IN_LINES, *of_the_drainage]
    of_the_beds_alone.append("deep_eyes_differ")
    assert left == ["deep_inlets", "deep_cover", *of_the_beds_alone]


def test_a_rule_that_differs_between_the_beds_holds_one_value_for_each() -> None:
    """In the order superficial, intermediate, deep; a pair for each bed is six
    numbers."""
    for name in BY_BED:
        assert len(bed_params.PARAMS[name]) == 3, name
    for name in A_PAIR_BY_BED:
        pairs = bed_params.PARAMS[name]
        assert len(pairs) == 6, name
        assert all(low < high for low, high in zip(pairs[::2], pairs[1::2])), name
    # tips leave the plane of the superficial and of the intermediate bed, not of the deep
    assert bed_params.PARAMS["dive"] == (1, 1, 0)


def test_what_is_in_micrometres_says_so_in_its_name_but_for_one_entry() -> None:
    """A length is in mm unless its name ends in ``_um``. One entry is in micrometres
    without that ending, and the module says which where it says its units: a number
    read as mm that is in micrometres is wrong a thousand times over."""
    by_name = {name for name in bed_params.PARAMS if name.endswith("_um")}
    assert len(by_name) == 27
    without_the_ending = set(IN_MICROMETRES) - by_name
    assert by_name <= set(IN_MICROMETRES) and without_the_ending == {"cell_free_layer"}
    units = " ".join(bed_params.__doc__.split())
    assert "Lengths are mm" in units and "ends in ``_um``" in units
    for name in without_the_ending:
        assert f"``{name}`` is in micrometres too" in units, name

    # The comment above an entry gives its unit first: micrometres above these 28 and
    # above no other entry. (A line that goes on with "um)" closes a bracket.)
    comments = the_comments()
    assert list(comments) == list(bed_params.PARAMS)
    said_in_the_comment = {
        name
        for name, lines in comments.items()
        if any(re.match(r"um\b(?!\))", line) for line in lines)
    }
    assert said_in_the_comment == set(IN_MICROMETRES)


def test_parameters_that_the_beds_do_not_have_are_refused() -> None:
    with pytest.raises(ValueError, match="Unknown parameters of the capillary beds.*'hallo'"):
        bed_params.parameters({"hallo": 1.2})
    with pytest.raises(
        ValueError, match=r"\['a0', 'drives'\]. bed_params.PARAMS has: \['a1'"
    ):
        bed_params.parameters({"drives": (1.3, 0.5, 0.4), "halo": 1.2, "a0": 1.0})
    # the dictionary itself is the list of names, and the defaults come back as a copy
    assert bed_params.parameters() == bed_params.PARAMS
    assert bed_params.parameters() == bed_params.parameters({}) == bed_params.parameters(None)
    merged = bed_params.parameters()
    assert merged is not bed_params.PARAMS
    merged["halo"] = 5.0
    assert bed_params.PARAMS["halo"] == 1.5 and bed_params.parameters()["halo"] == 1.5


def test_what_is_no_dictionary_of_overrides_is_refused_by_name() -> None:
    """The parameters are a dictionary of overrides, or None. A name alone, a number,
    a list of pairs or nothing of another kind is refused in a sentence that says so,
    wherever the parameters of the beds are taken: text would otherwise be read letter
    by letter, and an empty list for the defaults."""
    no_dictionaries: list[Any] = [
        "halo",
        "",
        1.2,
        0,
        True,
        False,
        ("halo", 1.2),
        [("halo", 1.2)],
        [],
        {"halo"},
        np.array([1.2]),
    ]
    for given in no_dictionaries:
        with pytest.raises(
            ValueError,
            match="parameters of the capillary beds are given as a dictionary of overrides "
            f"of bed_params.PARAMS, .* or as None for the defaults; got {type(given).__name__}",
        ):
            bed_params.parameters(given)
    # a mapping that is no dict is read as one, and what was given is left as it was
    given = MappingProxyType({"halo": 1.2})
    assert bed_params.parameters(given)["halo"] == 1.2 and dict(given) == {"halo": 1.2}
    # names that are no text are unknown parameters, listed whatever their kinds
    with pytest.raises(
        ValueError,
        match=r"Unknown parameters of the capillary beds: \[\(1, 2\), 5, 'hallo'\]",
    ):
        bed_params.parameters({5: 1.0, "hallo": 1.0, (1, 2): 3})


@pytest.mark.parametrize("name", NOT_CARRIED + OF_THE_LAYER_MODEL)
def test_what_no_rule_reads_is_not_a_parameter(name: str) -> None:
    """A name that nothing reads would be set without a word, and a number of the layer
    model that stood here too would be kept twice."""
    assert name not in bed_params.PARAMS
    with pytest.raises(
        ValueError, match=f"Unknown parameters of the capillary beds.*{name!r}"
    ):
        bed_params.parameters({name: 1.0})


def test_no_number_is_kept_twice() -> None:
    """No parameter of the beds is a parameter of the layer model or of the vessel
    geometry. One name is also a name of the growth engine, for another thing: the
    dictionaries are apart."""
    assert not set(bed_params.PARAMS) & set(layers.LAYER_PARAMS)
    assert not set(bed_params.PARAMS) & set(geometry.GEOMETRY_PARAMS)
    assert set(bed_params.PARAMS) & set(plexus.PARAMS) == {"halo"}


@pytest.mark.parametrize(
    "name, value",
    [
        ("halo", "1.0"),
        ("halo", True),
        ("halo", None),
        ("halo", (1.0,)),
        ("halo", [1.0]),
        ("halo", {"mm": 1.0}),
        ("halo", float("nan")),
        ("halo", float("inf")),
        ("halo", 1.0 + 0j),
        ("halo", np.array(1.0)),
        ("halo", np.True_),
        ("halo", 10**400),
        ("drive", ("1.3", 0.53, 0.40)),
        ("drive", (1.3, False, 0.40)),
        ("drive", np.array([True, False, True])),
        ("drive", (1.3, None, 0.40)),
        ("drive", ((1.3,), 0.53, 0.40)),
        ("drive", (1.3, 0.53, float("nan"))),
        ("drive", (1.3, 0.53, -float("inf"))),
        ("ring_lumen", (1.0, 1.0)),
        ("side_tree_every", None),
        ("side_tree_keep_um", [19.2]),
        ("side_tree_farthest", True),
        ("side_tree_taper_um", (21.0, "30.3")),
        ("side_tree_meander_lengths", (0.28, True)),
        ("side_tree_held_um", (float("nan"), 90.0)),
        ("line_amount", "1.16"),
        ("line_between", (0.024, None)),
        ("deep_line_lumen", None),
        ("middle_level_um", [12.0]),
        ("deep_edge_lengths", (0.5, float("inf"))),
        ("crown_venule", "1.6"),
        ("crown_trunk", (True, 0.32)),
    ],
)
def test_a_value_of_another_kind_than_its_default_is_refused(name: str, value: Any) -> None:
    """A word, true or false, nothing, a list for a number and a number that is none:
    each is refused with the name of the parameter."""
    with pytest.raises(
        ValueError, match=f"Parameter '{name}' of the capillary beds takes finite numbers"
    ):
        bed_params.parameters({name: value})


@pytest.mark.parametrize(
    "name, value",
    [
        ("rounds", 23.5),
        ("rounds", "24"),
        ("rounds", True),
        ("rounds", np.True_),
        ("rounds", None),
        ("rounds", float("nan")),
        ("rounds", float("inf")),
        ("rounds", [24]),
        ("stems", 0.5),
        ("stems", False),
        ("life", (12, 30.5)),
        ("life", ("12", 30)),
        ("wobble_steps", (6, 4.5, 6)),
        ("dive", (True, True, False)),
        ("dive", np.array([True, True, False])),
        ("dive", (1, 0.5, 0)),
        ("arms_icp_feed", (3.5, 0.085)),
        ("arms_icp_feed", ("3", 0.085)),
        ("side_trees", 0.5),
        ("side_trees", True),
        ("side_tree_even", 11.5),
        ("side_tree_generations", "4"),
        ("line_directions", 16.5),
        ("line_ease_rounds", True),
        ("crown_arms", (6, 7.5)),
        ("crown_arms", (6, True)),
    ],
)
def test_a_fraction_where_the_default_counts_is_refused(name: str, value: Any) -> None:
    """Rounds, steps and vessels are counted: half a round is none, and true is no
    number of them."""
    with pytest.raises(
        ValueError, match=f"Parameter '{name}' of the capillary beds takes whole numbers"
    ):
        bed_params.parameters({name: value})


def test_a_pair_of_a_count_and_a_length_is_checked_entry_by_entry() -> None:
    with pytest.raises(
        ValueError, match="'arms_dcp_foot' of the capillary beds takes finite"
    ):
        bed_params.parameters({"arms_dcp_foot": (3, "0.085")})
    with pytest.raises(ValueError, match=r"like \(3, 0.085\); got 2.5"):
        bed_params.parameters({"arms_dcp_foot": (2.5, 0.1)})
    assert bed_params.parameters({"arms_dcp_foot": [4, 1]})["arms_dcp_foot"] == (4, 1.0)


@pytest.mark.parametrize(
    "name, value",
    [
        ("drive", 1.3),
        ("drive", (1.3,)),
        ("drive", (1.3, 0.53)),
        ("drive", (1.3, 0.53, 0.40, 0.40)),
        ("drive", "1.3"),
        ("drive", ()),
        ("drive", None),
        ("drive", {"svp": 1.3, "icp": 0.53, "dcp": 0.40}),
        ("third_angle_deg", (70.0, 110.0)),
        ("third_angle_deg", ((70.0, 110.0), (60.0, 120.0), (60.0, 110.0))),
        ("life", 12),
        ("dive", 1),
        ("arms_icp_feed", (3,)),
        ("venous_kinds", bed_params.PARAMS["venous_kinds"][:6]),
        ("keep_um", np.array([15.0, 20.0, 23.5])),
        ("side_tree_knee_powers", 1.4),
        ("side_tree_taper_um", (21.0, 30.3, 30.3)),
        ("side_tree_meander_lengths", 0.28),
        ("line_lumen_held", 1.35),
        ("deep_patch_lengths", 0.36),
        ("superficial_patch_lengths", 0.8),
        ("crown_arms", 8),
        ("crown_fork", (0.3, 0.5, 0.7)),
    ],
)
def test_a_list_of_another_length_than_its_default_is_refused(name: str, value: Any) -> None:
    """One number for the three beds, or three pairs given as three, would be misread
    without a word."""
    count = len(bed_params.PARAMS[name])
    with pytest.raises(
        ValueError, match=f"Parameter '{name}' of the capillary beds takes {count} values"
    ):
        bed_params.parameters({name: value})


def test_a_switch_is_zero_or_one() -> None:
    for name, value in (
        ("stems", 2),
        ("stems", -1),
        ("dive", (1, 2, 0)),
        ("dive", (0, 0, -1)),
        ("side_trees", 2),
        ("side_trees", -1),
    ):
        with pytest.raises(
            ValueError, match=f"Parameter '{name}' .* is a switch and takes 0 or 1"
        ):
            bed_params.parameters({name: value})
    assert bed_params.parameters({"stems": 0})["stems"] == 0
    assert bed_params.parameters({"side_trees": 1.0})["side_trees"] == 1
    # the merge holds a switch by itself: that side trees are built with stems only is
    # refused where a field is begun, by the module that builds one
    both = bed_params.parameters({"side_trees": 1, "stems": 0})
    assert (both["side_trees"], both["stems"]) == (1, 0)
    assert bed_params.parameters({"stems": 0.0, "dive": [0, 1.0, np.int64(1)]})["dive"] == (
        0,
        1,
        1,
    )
    # only what is given is held to it, and the defaults are switches as they stand
    assert bed_params.parameters({"halo": 1.2})["dive"] == (1, 1, 0)


def test_parameters_come_back_as_numbers_and_tuples_of_the_kind_of_their_defaults() -> None:
    """Whatever kind of number, list or array a value was given as: a float where the
    default measures, a whole number where it counts, so that equal settings are
    equal."""
    given = {
        "halo": np.float32(2.25),
        "margin": 1,
        "rounds": np.int64(20),
        "second_at": 10.0,
        "drive": [1, np.float64(0.5), np.int32(2)],
        "life": np.array([10, 26]),
        "wobble_steps": (6.0, 4, np.int16(5)),
        "arms_icp_feed": [np.int64(4), 0.1],
        "venous_kinds": np.array([0.4, 0.2, 0.1, 0.1, 0.1, 0.05, 0.05]),
        "stems": np.int8(0),
    }
    kept = {name: repr(value) for name, value in given.items()}
    merged = bed_params.parameters(given)
    assert merged["halo"] == 2.25 and type(merged["halo"]) is float
    assert merged["margin"] == 1.0 and type(merged["margin"]) is float
    assert merged["rounds"] == 20 and type(merged["rounds"]) is int
    assert merged["second_at"] == 10 and type(merged["second_at"]) is int
    assert merged["drive"] == (1.0, 0.5, 2.0)
    assert merged["life"] == (10, 26) and merged["wobble_steps"] == (6, 4, 5)
    assert merged["arms_icp_feed"] == (4, 0.1)
    assert merged["venous_kinds"] == (0.4, 0.2, 0.1, 0.1, 0.1, 0.05, 0.05)
    assert merged["stems"] == 0 and type(merged["stems"]) is int
    for name, value in merged.items():
        assert type(value) is type(bed_params.PARAMS[name]), name
        kinds = [type(entry) for entry in entries(value)]
        assert kinds == [type(entry) for entry in entries(bed_params.PARAMS[name])], name
    # what was not given is the default, what was given is left as it was given
    for name in set(bed_params.PARAMS) - set(given):
        assert merged[name] == bed_params.PARAMS[name], name
    assert {name: repr(value) for name, value in given.items()} == kept
    assert bed_params.parameters(merged) == merged
    assert bed_params.PARAMS == the_defaults()


def test_the_parameters_come_back_from_a_file_as_they_are() -> None:
    """Tuples are lists in a model specification and in the description of a network;
    read again and merged, they are the parameters that were written."""
    for settings in (
        {},
        {"halo": 1.2, "stems": 0, "drive": (1.04, 0.53, 0.40), "life": (10, 26)},
    ):
        merged = bed_params.parameters(settings)
        written = json.loads(json.dumps(merged))
        assert isinstance(written["drive"], list) and written["rounds"] == 24
        again = bed_params.parameters(written)
        assert again == merged
        for name, value in again.items():
            assert type(value) is type(merged[name]), name
            assert [type(entry) for entry in entries(value)] == [
                type(entry) for entry in entries(merged[name])
            ], name


def test_the_module_imports_nothing_of_the_package_and_makes_no_generator() -> None:
    """Every module of the beds reads this dictionary, so it can read none of them; and
    like them it holds no random generator."""
    tree = ast.parse(Path(bed_params.__file__).read_text(encoding="utf-8"))
    imported = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            assert node.level == 0, "a relative import is an import of the package"
            imported.add(node.module)
    assert {"math", "numbers", "typing"} <= imported, "the module was not read"
    for module in imported:
        assert not module.startswith("vivarium"), module
        assert "random" not in module and module != "networkx", module
    names = {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
    attributes = {node.attr for node in ast.walk(tree) if isinstance(node, ast.Attribute)}
    assert not (names | attributes) & {"default_rng", "RandomState", "Generator", "random"}
    # its public names are the dictionary, its merge, and what of it is an eye's own
    public = {
        node.name
        for node in tree.body
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and not node.name.startswith("_")
    }
    assert public == {"parameters", "of_the_deep_bed"}
    assigned = {
        target.id
        for node in tree.body
        if isinstance(node, ast.AnnAssign)
        for target in [node.target]
        if isinstance(target, ast.Name) and not target.id.startswith("_")
    }
    assert assigned == {"PARAMS", "DEEP_OF_AN_EYE"}
