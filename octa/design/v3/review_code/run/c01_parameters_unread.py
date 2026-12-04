"""Checks C1 to C4: parameters that the text says no rule reads (0.2, items 2 to 4; appendix A.3). Each variant is the
3 mm field of eye 6001 with such parameters changed; the claim holds if the tables are the delivered ones row for row."""
import os
import sys
import time
from pathlib import Path

import grow

grow.CACHE = Path(os.environ["REVIEW"]) / "work" / "cache"
import assemble as A
from netdiff import differ, load, pieces, same_tables

ref_n, ref_s = load(os.environ["REVIEW"] + "/work/ref/p1_eye6001_3mm")
variants = {
    "C1 seek_cap_deg 50 -> 5 (the turn towards a found vessel)": {"grow": {"all": {"seek_cap_deg": 5.0}}},
    "C2 rim_arrive_sin 0.35 -> 0.95, rim_far 0.045 -> 0.2 (the branch along an inner edge)": {"grow": {"all": {"rim_arrive_sin": 0.95, "rim_far": 0.2}}},
    "C3 icp_spread_um 5 -> 50 (the line of bed_depth(2))": {"icp_spread_um": 50.0},
    "C4 the 23 names 'read by nothing' and the others of A.3, all changed at once": {
        "packing": 0.1, "path_noise": {"svp": (0.9, 0.9), "icp": (0.9, 0.9), "dcp": (0.9, 0.9)}, "extra_links": {"svp": 0.0, "icp": 0.0, "dcp": 0.0},
        "forward": 0.9, "crossing_cost": 1.0, "straighten": (0, 0.0, 0.0), "ring_ease": 1.0, "vein_clearance_um": 70.0, "points_per_capillary": 9.0,
        "trunk_exponent": 0.5, "junction_exponent": 3.0, "capillary_flow": (1e-6, 2e-6), "narrow_exponent": 0.9, "narrowest": 0.1, "widest": 9.0,
        "thin_clearance_um": 40.0, "rim_site_every": 7, "icp_planes_um": (1.0, 1.0), "icp_plane_lengths": (0.5, 0.6), "icp_link_reach": 0.07,
        "icp_link_share": 0.01, "icp_dive_share": 0.9, "ring_spoke_dev_deg": 5.0, "free_zone_taper": (1.0, 2.0, 0.9), "regress_below": 0.5,
        "regress_rounds": 9, "spare_drains": (0.12, 0.9), "rpc_length": (0.45, 0.9), "points": {"icp": 1.0, "dcp": 1.0},
        "branches": {"icp_feed": 9, "icp_drain": 9, "dcp_feed": 9, "dcp_path": 9, "dcp_start": 9},
        "grow": {"all": {"branch_room": (0.001, 0.05), "start_spread": 0, "second_turn_deg": 0.0}, "dcp": {"life": (3, 4)}},
    },
}
only = sys.argv[1:]
for name, params in variants.items():
    if only and not any(name.startswith(k) for k in only):
        continue
    t0 = time.time()
    res = A.make(6001, (0.0, 0.0), 3.0, 0.4, params=params)
    same = same_tables(ref_n, ref_s, res["nodes"], res["segments"])
    line = f"{name}: {'the delivered tables, row for row' if same else 'DIFFERENT'} ({len(res['segments'])} pieces, {time.time() - t0:.0f} s)"
    if not same:
        line += f"; pieces only in the reference / only in the variant / other lumen or label: {differ(pieces(ref_n, ref_s), pieces(res['nodes'], res['segments']))}"
    print(line, flush=True)
