"""The findings, the claims that were not reproduced and the verdict in structured form, for
anatomy.json (the same statements as in the report, shortened)."""

from __future__ import annotations

import json
from pathlib import Path

OUT = Path(__file__).parent / "report_text" / "50_structured.json"

data = {
    "eyes": {"delivered": "eyes 2001 and 57, five networks per design", "eight_eyes": "2001, 57 and seeds 1 to 6: 4 x 4 mm fields at (0.5, 0) for seeds 1 to 6 and 57 (delivered by growth; built by the judge with unchanged copies of the prototypes for mesh and units), the 6 mm field for 2001"},
    "what_each_design_gets_wrong_that_its_designer_did_not_say": {
        "mesh": [
            "35 +- 3 % of the blood of the beds (8 eyes) appears at nodes that no vessel feeds (18 +- 3 per mm2), a quarter of the blood of the deep bed in the deep bed itself: the demand of sites without a port is injected at the nearest node of any feeding vessel",
            "blood runs away from the disc on 11 to 16 % of the drawn vein length; two closed circuits of flow per 3 mm field",
            "lumens of drawn arteries and veins run through each other at 29 to 48 % of crossing pairs (26 of 76, 104 of 228, 13 of 27, 36 of 125)",
            "34 mm of capillary inside drawn lumens in the 6 mm field (0.67 mm per mm of drawn vessel of 40 um or more)",
            "15 to 38 % of venous end twigs collect nothing; a quarter of the thin venous parts of the trees have nothing attached",
            "superficial bed at 0.18 to 0.47 of its plateau from 5.5 to 8 mm temporal-superior (device ratio 0.49 to 0.54 at 8 mm)",
            "the zone of the graph is 7 +- 6 % larger than the outline the network declares",
        ],
        "units": [
            "52 % of the junctions of its beds join four or more vessels (mesh 7 %, growth 19 %)",
            "14 % of the capillaries in the ganglion cell slab at 2 mm nasal carry the label of the nerve fibre layer: by label the superficial bed has 21.6 mm/mm2, by depth 25.3",
            "pressure at 15 to 19 % of capillary nodes only, relative to its drains",
            "4.4 % of connections on arteries take blood out of the beds, 3.8 % of those on veins give blood to them",
            "adds the most arterioles and venules of its own: crossings between vessels of 12 um or more 85 and 76 per 3 mm field (node table 56 and 30)",
            "18 % of the drawn length in the temporal-superior field reaches below the inner retina of its layer model; 25 mm of capillary inside drawn lumens there",
            "spacing of nerve fibre layer capillaries 39 to 48 um, not 30.5 to 38.1",
            "390 to 960 unused nodes per network",
        ],
        "growth": [
            "lumens of drawn arteries and veins run through each other at 14 to 36 % of crossing pairs in three fields of four (16 of 76, 33 of 228, 45 of 125)",
            "56 mm of capillary inside drawn lumens in the 6 mm field (1.07 mm per mm of drawn vessel of 40 um or more), mostly the nerve fibre layer bed and the superficial bed",
            "the capillary-free zone is not free: 32 to 63 % of the plateau density within 20 um of the wall of arteries of 20 um or more; 5 to 14 um wide by what is missing (measured 36 to 39)",
            "29 to 40 % of venous end twigs collect nothing; 38 % of the thin venous parts of the trees have nothing attached",
            "no rise of density at the foveal edge: first 200 um at 0.99 of the plateau (measured 0.78)",
            "further eyes of the designer break its invariants: a blind end (eye 3), an island of 0.69 mm (eye 5)",
            "186 and 138 bifurcations of vessels of 10 um or more per 3 mm field (node table 98 and 63; 80.5 marked on real images)",
            "1.8 % of the inflow of the deep bed arrives through vessels labelled venule; 1.6 % of connections on veins give blood to the beds",
            "10 % of the nerve fibre layer bed lies below that layer in the disc field",
        ],
        "all_three": [
            "the bed of the nerve fibre layer is not a mesh of loops (13 to 16 % of a window in enclosed loops against 61 to 76 % in the other beds)",
            "speed in drawn arterioles of 20 to 40 um 1.3 to 2.9 mm/s against 8.9 measured (only mesh says so)",
            "capillaries inside the lumens of wide drawn vessels (0.2 to 1.9 mm per mm of drawn vessel of 40 um or more)",
            "flow out of balance where the beds meet the trees (6 to 8 % of those nodes in mesh and units, 50 % in growth)",
        ],
    },
    "claims_not_reproduced": {
        "mesh": [
            "deep bed supplied from the intermediate bed 97 to 100 %: true of the blood that vessels bring; a quarter of its blood is injected into it",
            "inflow equals outflow, residual 1.9e-13: not at 18 nodes per mm2, which bring in 35 % of the flow",
            "feeding pathways 8.3 to 15.3 and draining 8.3 to 12.7 per mm2: 6.6 +- 0.9 and 7.2 +- 1.0 by the drawn vessels (the claim counts channels that are not drawn)",
            "speed deep over superficial and intermediate 0.69 to 0.87: 0.94 +- 0.10",
            "radial bed everywhere above 40 um of nerve fibre layer: 67 to 87 % of that tissue within 50 um of a capillary",
            "zone statistics of 208 grown eyes: not repeated; designed outline reproduced (0.280 +- 0.097), its long axes cluster more (IQR 32 deg)",
        ],
        "units": [
            "spacing of nerve fibre layer capillaries 30.5 to 38.1 um: 39 to 48 um (sectors 34 to 60)",
            "flow of one capillary 14.2 and 13.6 pL/s: 18.7 and 17.3 per vessel between junctions, 11.9 and 12.6 per piece labelled capillary",
            "tortuosity 1.20: 1.12",
        ],
        "growth": [
            "no blind end, a flow in every segment: 11 pieces with zero flow (3 mm, eye 2001); in its further eyes one blind end and one island of 0.69 mm",
            "none with another lumen between two fields: 4 pieces of 42,589",
            "only terminal arterioles feed the deep bed: 98 % of its inflow",
            "capillaries pass under wide vessels: 56 mm inside drawn lumens in the 6 mm field",
            "the lower vessel dips under at a crossing: lumens run through each other at 14 to 36 % of crossing pairs",
            "speed deep over the two beds above 0.81 +- 0.06: 0.96 +- 0.06 (1.00 to 1.03 by length)",
            "draining patterns 36/23/17/15/5/3 % and 35 % with deep blood (as assigned): 28/25/31/9/3/2 % and 44 % by the blood that arrives",
        ],
    },
    "verdict": (
        "No design is nearest throughout, and 'nearest' is often not 'right'. units is nearest in the most rows (29 of 115, growth 20, mesh 9; a reading aid, not a score): "
        "wiring (something hangs on every twig, feeding shares 73:27, collecting venules), the capillary-free zone (empty, flat with calibre), flow (19 pL/s per capillary, the least uneven, conserved inside the beds), "
        "crossings resolved in depth. growth is nearest in the bed anatomy at 2 mm nasal (lengths 22.9 / 25.8 / 24.3 / 21.0, loop areas within a fifth, the most closed meshes) and is the only design whose two fields are one network; "
        "its faults are in space and at the edges: arteries and veins run through each other at 14 to 36 % of crossings, capillaries run through wide vessels, the free zone is not free, the beds are full right at the foveal ring, a third of the venous twigs collect nothing, flow is slowest. "
        "mesh is nearest in depth at 1 mm, in the rise of density from the foveal edge and in adding fewest vessels of its own, but has the most serious faults: a third of the blood of its beds appears at nodes without a vessel, "
        "arteries and veins run through each other at 29 to 48 % of crossings, feeding goes 37:63 to the intermediate bed, superficial loops are 40 % too small and deeper loops 30 to 50 % too large, and the nerve fibre layer bed is missing at 2 mm nasal. "
        "Common to all: flow twice as uneven as measured, capillaries a quarter as long between junctions as tracked ones, no mesh in the nerve fibre layer, every twig of the node table kept (25 arterioles and 23 venules across the 1.2 mm circle; those of 20 um or more are 10 and 9, the 9 pairs of histology), and with all beds 60 to 71 mm/mm2 of capillary at 400 to 800 um from the centre against 46 seen at one focus."
    ),
}
OUT.write_text(json.dumps(data, indent=1) + "\n")
print("written", OUT)
