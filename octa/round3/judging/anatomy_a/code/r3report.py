"""Round 3, judge A: report.md and report.json from the gathered numbers and the judge's texts.

    python r3report.py

Reads work/table3.json (r3table.py), work/rules3.json (r3rules_summary.py), work/flow3.json, work/third3.json,
work/extra3.json, work/cost3.json, work/prune_reach.json, work/removal_share.json, work/places3.json and the
texts below (written by the judge by hand; every number in them is in one of those files or in log.md).
Writes report.md, report.json and work/structured_output.json (the short form handed back to the workflow:
the same cells, fewer rows, shorter names).
"""
from __future__ import annotations

import json
from pathlib import Path

J = Path(__file__).resolve().parent.parent
W = J / "work"
FOLDER = "octa/round3/judging/anatomy_a"

RULES = [
    dict(rule="A1 the same tissue in every field (field proper and saved margin; concentric, shifted, odd)",
         result="Kept in every test. Fourteen eyes (6001 to 6008, 6101 to 6104, 6201, 6202), each with 3 mm in 6 mm, 3 mm against 4 mm about (0.5, 0) and 3 mm about (0.137, -0.291) in 6 mm, field proper and what is saved: 84 comparisons of 69,405 to 155,340 pieces, in none a piece, a lumen or a label that differs, the nerve fibre bed included. 27 fields of 1 mm at nine centres over the 3 mm field of eyes 6001, 6102 and 6104: 0 in 54 comparisons. Two places away from the fovea in eyes 6001 and 6101 (towards the nerve head; the temporal field): 0 in the field proper; in what is saved one piece of the nerve fibre bed 5 um inside the saved edge.",
         kept=True),
    dict(rule="A2 randomness fixed in the tissue; the same bytes from fresh processes",
         result="Kept. The eight delivered 3 mm fields and the delivered 6 mm field came out of an unchanged copy of the prototype byte for byte (node table, segment table, layer file), each in a fresh process under another PYTHONHASHSEED (0, 86 to 92, 4242, 225). No generator with state is added (only units' layers.py, plan.py, tissue.py, seeded by eye, stream and tile, as in every round 2 design); no hash() or id() of Python; no rule found that takes things in turn (the removal works on sets, ties take the nearest and then the smaller coordinates).",
         kept=True),
    dict(rule="A3 a bounded reach, stated, measured with a smaller halo, built with room to spare",
         result="Kept as sprouts kept it: measured, not stated as a bound. 30 builds with less tissue (halo 0.6 mm in 13 eyes, 0.3 mm in 5, none in 12): the farthest change of a grown bed lies 0.80 mm from the edge of a built box (lumens of the deep bed, eye 6001), of the nerve fibre bed (round 1's) 0.93 mm; 1.0 mm is built: 0.2 mm of room for the grown beds, next to none for the nerve fibre bed. With a halo of 0.6 mm the field proper is unchanged in 13 of 13 eyes; with 0.3 mm in 4 of 5 (eye 6201: 17 pieces of the nerve fibre bed).",
         kept=True),
    dict(rule="A4 joined to both sides, by a rule with a bounded reach or shown not to change with the box",
         result="Kept as a demonstration, not as a bound. Twelve eyes, field proper: 0 vessels on no way from a drawn artery to a drawn vein, 0 blind ends, 0 islands, 0 parts joined to one side, 0 tips of drawn vessels with nothing; by the flow solve (eyes 6001, 6006) no vessel of a grown bed is without flow (four capillaries of the nerve fibre bed cut by the saved edge are). The removal reads the whole built graph; what is saved did not change with the box in any of 146 comparisons, and the prototype's own check (cut 0.7 mm outside the saved edge) finds 0 pieces in all 74 default builds. Run with nearer cuts on twelve eyes it decides pieces of what is saved otherwise from a cut 0.5 mm outside the saved edge (one eye), 0.4 mm (three eyes), 0.3 mm (seven): the removal alone reaches 0.5 to 0.6 mm, the halo is 1.0 mm.",
         kept=True),
    dict(rule="A5 cost: 3 mm in at most 20 s and 1 GB, 6 mm in at most 60 s and 2 GB",
         result="Kept. 3 mm at the fovea 9.5 to 12.4 s (median 10.2; 15 fields) and 0.35 to 0.43 GB; 4 mm 12.6 to 15.0 s and up to 0.49 GB; 6 mm 19.4 to 26.0 s (14 fields) and 0.56 to 0.64 GB; flow=True adds 2 s. Load of the other jobs 3 to 4.5 throughout.",
         kept=True),
    dict(rule="Unseen eyes 6101 to 6104 (declared zones 0.236, 0.070, 0.354, 0.440 mm2)",
         result="All built. Zone of the graph over the declared outline 1.008, 1.018, 1.006, 1.005; deepest vessel inside the outline 0.4 to 1.9 um; ring one closed chain in 4 of 4; no vessel on no way, no blind end, no bare tip; same-bed crossings at one depth 7, 8, 6, 9. Superficial bed in its largest part 0.929, 0.942, 0.937, 0.933: all four under the 0.95 asked.",
         kept=True),
    dict(rule="C3 no lumen, place or vessel from a flow solve of one field",
         result="Kept. No solve runs in a build. Eyes 6001 and 6006 built with flow=True against the build without: 0 pieces, 0 lumens, 0 labels differ in field and margin, the arrays of radius and of both ends are identical; flow and speed are written for every piece and a pressure for every junction (in eye 6001, 26,216 nodes of two segments along vessels carry none).",
         kept=True),
    dict(rule="No number of the generator leans on a test part",
         result="None found. The one script that opens tracings (measure/ringdir.py) names regions 1 to 30 one by one; work/look.py and work/probe_look.py open OCTAGON and AROMA (in no test); no script of the builder opens ROSE or OCTA-500. A leftover of round 1 in proto/ (rose_sheet.py, unchanged, called by nothing, not run in round 3) names the test folder of ROSE-1 and should not travel with the prototype.",
         kept=True),
]

REPAIRED = [
    "Sprouts 1, vessels that no blood can pass (36 per field, 107 in an unseen eye; parts joined to veins only): none in twelve eyes by the graph; by the solve no vessel of a grown bed without flow (eyes 6001, 6006). The price: the removal takes 1.1 % of the length that is not drawn out of what is saved (0.5 to 1.6 %).",
    "Sprouts 2, the superficial bed in pieces (0.69): 0.956 +- 0.019 on the eight eyes, 0.935 on four unseen eyes. Repaired in kind (the bed passes under veins and thin vessels: 0.79 to 1.03 of the plateau within 20 um of a vein, 0.74 to 1.0 under its lumen); the 0.95 asked is met on the mean of the eight eyes only (see what is left).",
    "Sprouts 3, the leaking and narrow zone beside arteries (0.18 of the plateau within 20 um; 10 to 14 um a side): 0.048 within 20 um of arteries of 20 to 30 um and 29.6 um a side by the missing length (28.5 / 31.8 / 33 um for 20-30 / 30-45 / 45-70 um in the 6 mm field), inside the tolerance of 25 to 45 and under the published 36 to 39. No fence at its edge (lobules' fault): the profile rises without a peak. No lane beside veins or twigs (fitted's fault): half of the plateau at 0 um.",
    "Sprouts 4, the band of capillaries round the fovea behind the ring (cos^2 to the radius 0.32 / 0.36 / 0.38): gone (0.65 / 0.52 / 0.43), replaced by the opposite fault in the first 60 um (see what is left).",
    "The zone: graph over declared outline 1.008 +- 0.002 (sprouts 1.04 +- 0.06; unseen eyes 1.005 to 1.018 where sprouts had 1.01 to 1.15), deepest vessel inside the outline 1.0 um, most 1.95 (sprouts 11 um, fitted 16), ring one closed chain in 12 of 12 eyes.",
    "Tips of drawn twigs with nothing at the tip (lobules 12.8, fitted 8, sprouts 2.4 per field): none in twelve eyes.",
    "A capillary that runs along the artery (cos^2 to its axis within 30 um: sprouts 0.63, fitted 0.74): 0.51.",
    "Sprouts 5, beds 1 and 2 thin at 300 to 400 um (26 mm/mm2): 30.1 +- 8, inside 35 +- 20 %.",
    "The intermediate bed as a flat closed net (inclination 7 to 9 degrees, 0.96 to 1.00 of the window in closed loops): 17 degrees and 0.62 in projection, with the two planes crossing 77 times per mm2 at a median gap of 14 um between the walls. Repaired in kind only: see the first two faults of section 7.",
    "Length over chord of the two deeper beds (sprouts 1.09 / 1.09, just under 1.10): 1.13 / 1.12.",
    "The deep bed at the foot of a collecting venule: 3.7 segments at a foot (sprouts 2.1), order towards the foot at 15 to 50 um 0.66 (sprouts 0.57, lobules 0.69).",
]

FAULTS = [
    "The intermediate bed is thin and broken in sparse eyes (new; B4, B10). At 2 mm nasal 24.9, 23.5, 19.1, 21.6, 20.7, 12.6, 15.1, 27.3 mm/mm2 in the eight eyes (target 23.6 +- 12 %; mean 20.6, 12.7 % under; sprouts 26.0 to 21.1), share of the window in closed loops 0.23 to 0.94, SD over mean over tiles of 0.3 mm 0.31 (sprouts 0.10). Where from: each plane is grown with half the length (field.py, the loop over icp_names with plateau = 0.5 length; beds.py drive 0.48): a quarter to a third of the sprouts of a plane end without meeting a vessel (the growth record's 'unfused': 26 to 33 %), and the removal then takes 5 to 7 % of what is left of this bed in the built box.",
    "The two planes are not inside the thickness the layer model gives the bed, and their lumens run through other beds (new; B2). 19 % of the bed's capillary length has its centre outside z_gcl_ipl + 0.6 ipl to z_ipl_inl + 0.45 inl (13 to 25 % by eye; 22 % at 2 mm nasal) and 38 % has its lumen reaching outside, by up to 14 um above and 17.5 um below (sprouts 0.1 % and 2 %); 25 % lies above z_ipl_inl - 9 um and 12 % below z_ipl_inl + 15.6 um, the slab borders of two instrument presets (sprouts 1.5 % and 0). Capillaries of the intermediate and the deep bed cross with their lumens through each other 10.6 times per field (2 to 21; none in any round 2 design), intermediate and superficial 3.9 times (sprouts 0.9), a capillary of the intermediate bed and a vessel between beds 47 times (sprouts 28.5). Where from: field.depth_icp_plane (field.py lines 243 to 254) puts the planes 6.5 to 14.5 um to either side of units' sheet, which is clipped to the limits, and does not clip them again; beds.py line 513 says they stay inside.",
    "Flow is as uneven as in round 2 and needs more pressure (left; C1, C2). Eight eyes by the judge's solve: SD over mean of the speed per vessel 1.34 / 1.15 / 1.07 (at most 0.90 / 0.90 / 0.95), 12.9 / 10.9 / 9.8 % of the length below a tenth of the mean speed (at most 6 %), 3.9 % of the venous roots give blood (at most 1 %), red-cell speed within 0.75 mm 0.85 +- 0.26 mm/s (1.0 to 1.6; by eye 0.46 to 1.28), pressure needed at the arterial roots 67.5 +- 16 mmHg (38 to 94) where the tree has 46.8, single roots 108 to 840 mmHg (eye 6001: 64 against sprouts' 58). With every lumen 6.5 um the spread stays (1.31). Where from: the design takes none of the specification's places, pathways, ties and lumens (5.1 to 5.3; design.md section 1, 'not taken'); places are where growth happens to meet a twig.",
    "The removal of vessels on no way has no bound (new; A4, C3 in the coordinator's words). It is shown not to change what is saved in every field built (146 comparisons, 74 own checks), and measured by its own check it reaches 0.5 to 0.6 mm in the worst of twelve eyes where 1.0 mm is built; the widest part it takes out that touches what is saved is 0.18 to 0.63 mm across in 32 default fields (the builder: at most 0.2 to 0.4). It takes 1.1 % of the length not drawn out of what is saved (specification H3: at most 0.5 %), 1.9 to 4.2 % of the built box, 4.2 to 7.1 % in the temporal field. Where from: wire.prune_dead / wire._no_blood on the whole built graph; a growth that leaves that much dead length (sprouts had 0.4 % and left it in).",
    "All rules together reach 0.80 mm (grown beds) and 0.93 mm (nerve fibre bed) of the 1.0 mm built (left from sprouts, which measured 0.78). Most of the far changes lie at the nasal edge of a field, towards the nerve head. No strict bound is stated. The nerve fibre bed is round 1's code (unchanged; the note of 13:45 hands it to the refiner): 14 % over its target at 2 mm nasal (24.0 against 21.0), 166 crossings with lumens through each other per field involve it.",
    "The superficial bed holds together just at the mark (left in part; B1). 0.956 on the eight eyes the numbers were set on (0.949 and 0.921 in two of them), 0.929 to 0.942 in the four unseen eyes: six of twelve eyes under 0.95. Where from: nothing crosses the sleeve of a kept artery (field.py svp_stop, sleeve_barrier; depth_svp_clear lowers the sheet under every other drawn vessel only), so what lies behind an artery that leaves the field falls off.",
    "Round the zone: spokes on the ring and an edge that is too full (new; B7, B4). cos^2 of the superficial capillaries to the radius 0.65 at 10 to 30 um and 0.52 at 30 to 60 um behind the ring (about 0.4 asked; lobules' fault of round 2 was 0.57 / 0.66): 10.4 vessels per mm leave the ring, each within 35 degrees of the radius by rule (sprouts 8.3 per mm). The 45 um band outside the outline holds 38.3 mm/mm2 of superficial capillary (tolerance 28 to 37; the ring itself is 58 % of that length, as in the round 2 designs). Beds 1 and 2 in the first 200 um over the plateau 0.88 +- 0.08 (0.78 +- 0.08; sprouts 0.76); the superficial bed has a hump at 500 to 600 um (31.4 against 25.7 mm/mm2 at 1.0 to 1.4 mm); beds 1 and 2 at 400 to 800 um 55.1 (tolerance up to 55.2). The ring is the smooth outline: acircularity 1.097 (tolerance from 1.10), SD of the lumen over its sides 0.43 um, the most even of all designs. Where from: field.py lines 611 to 631 (chain on the outline, spokes by ring_spoke_every 70 um and ring_spoke_dev_deg 35) and the foveal_rise, rise_power and edge_band values set on eye 6001.",
    "Lumens through lumens off the drawn vessels (left and worse): a capillary of a bed against a vessel between beds 88 per field (sprouts 64, lobules 91, fitted 129); same-bed crossings at one depth 4.4 per field on the mean but 13 in eye 6002 (10 allowed); of the 690 crossings of the two planes per field 1.4 overlap in depth, 2.1 in space and 8 more pass within 2 um.",
    "Deep bed (left; B5, B9): loop area 8,895 um2, 30 % over 6,867 (25 % allowed; sprouts 9,868); the order towards the foot beyond 50 um is sprouts' (0.62 / 0.60 / 0.60 against lobules' 0.65 / 0.62 / 0.62).",
    "No gain in rows and in vessels that run on (left; B8): a random place lies on a through vessel of 190 +- 14 um (sprouts 181 +- 12, lobules 228), neighbours side by side 0.092 (sprouts 0.087). The direction from artery to vein is kept (0.66).",
    "Inherited from units in every design and still there: 15.9 vessels per mm2 that are not drawn pass through the lumen of a drawn vessel, drawn arteries through drawn veins in 6 of 623 crossings, 2.9 % of the length not drawn lies inside another lumen.",
    "proto/rose_sheet.py (round 1's, unused) names the test folder of ROSE-1; it was not run, and it should not go into the package with the prototype.",
]

CLAIMS = [
    "design.md, B4: 'first 200 um over plateau 0.70 +- 0.07' against the target 0.78 +- 0.08. The target and the judge's row are for beds 1 and 2 together, and there the eight eyes have 0.88 +- 0.08 (0.76 to 0.98 by eye): outside the tolerance, on the full side. 0.70 is the judge's key for all beds together.",
    "design.md section 2 and proto/beds.py line 513: 'the two planes stay within the 29 um the layer model allows the bed'. 19 % of the bed's length has its centre outside those limits (13 to 25 % by eye) and 38 % its lumen, by up to 14 um above and 17.5 um below (22 % and 40 % at 2 mm nasal).",
    "design.md, A3: 'with a halo of 0.6 mm the pieces of the grown beds change in eye 6201 only'. In 13 eyes they change in five (6003, 6007, 6008, 6102, 6201) and lumens in nine; and 'with 0.3 mm the field proper is unchanged' holds in four of five eyes (eye 6201: 17 pieces of the nerve fibre bed inside the field proper). His two reach numbers, 0.80 and 0.93 mm, reproduce.",
    "design.md section 3: 'the parts the rule takes out of what is saved are at most 0.2 to 0.4 mm across'. 0.18 to 0.63 mm in 32 default fields (0.56 mm in the delivered eye 6006).",
    "design.md, B7 'meets' behind the ring. By the judge's bands the first 60 um behind the ring are spokes (0.65 / 0.52; about 0.4 asked, and the task names spokes on the ring as lobules' fault). The builder's 0.277 against 0.255 for tracings is by his own code, which draws the stroke of the ring into its first band; I opened no tracing and did not repeat it.",
    "design.md, B2: the planes 'cross in projection ... at least 13 um apart in depth'. True of the two planes as sheets (distance of the centres at a crossing: median 20.9 um; gap between the walls: 5 % point 6.9 um, median 14.1 um); not of every crossing: 1.4 per field have lumens that overlap in depth, 2.1 in space, and 8 more pass within 2 um (the steep capillaries between the planes and what they pass).",
    "design.md, B10 (2), 'closed share 0.62, met by 0.02'. The number reproduces (0.62 +- 0.28), but it is the smallest of the three beds in five of eight eyes only (0.23 to 0.94 by eye), and it is a projection: each plane alone closes 1 % of the window.",
    "design.md, C2 and section 6: the pressure is worse than sprouts' 'because the sleeve takes every place off the arteries of 20 um and more'. The counts do not carry that: 1.6 vessels per mm2 leave arteries of 15 um and more where sprouts had 2.6, of about 60; 97.5 % leave arteries under 15 um against 95.6 % in sprouts. Not tested further.",
    "Not repeated, so neither confirmed nor contradicted (none is by the judge's code): the bright centres of a deep slab (B9: 25 per mm2 against 39 real, by the sprouts designer's counter), the evenness of the bed and the probe of the note of 14:21 (the twig experiment's counter), the places and ways of section 9 (his own code), the looks on the sheets, and everything measured on tracings or pictures.",
]

VERDICT = (
    "No composite score. The combined prototype keeps every rule in every test I could make: the same tissue in 146 comparisons of two fields on fourteen eyes (concentric, shifted, odd, small fields, away from the fovea), the same bytes, no lumen from a solve, cost. Two things about the rules are demonstrations and not bounds, which the builder says himself: the removal of vessels on no way reads the whole built graph (it has not changed what is saved in any field; by its own check it reaches 0.5 to 0.6 mm where 1.0 mm is built), and all rules together reach 0.80 mm, the nerve fibre bed of round 1 0.93 mm. "
    "It repairs what round 2 found wrong in sprouts' wiring: no vessel without a way, no bare tip, a superficial bed that passes under veins, an empty zone of 30 um beside arteries without a fence and none beside veins, a ring that is the declared outline. The superficial bed holds together for 0.956 of its length on the eight eyes it was set on and for 0.935 on four unseen eyes, so the 0.95 asked is met only just and not everywhere. "
    "It does not repair flow, which is where round 2 left it and needs more pressure. And the way it gives the intermediate bed a third dimension brings faults that no round 2 design had: the bed has half to two thirds of the published density in the two sparse eyes of the eight, a fifth of it lies outside the thickness the layer model gives it and a quarter beyond a slab border, and its capillaries run through those of the deep bed ten times per field. Round the zone it trades sprouts' second ring for spokes on the ring and an edge that is too full. "
    "In plain words: the wiring and the superficial and deep beds can go on from here; the two planes of the intermediate bed, the bound of the removal and flow are the refiner's work, and three of the builder's sentences (first 200 um 0.70, planes inside the 29 um, B7 meets) should not be passed on as they stand."
)

# rows of the short table handed back: (number of the row in work/table3.json, short name, the target in short)
SHORT = [
    (2, "Capillary length at 2 mm nasal, eight eyes, superficial / intermediate / deep (mm/mm2)", "26.9 / 23.6 / 21.7, each +- 12 % (Chan 2012; spec A1); nerve fibre bed 21.0"),
    (99, "Intermediate bed at 2 mm nasal, eye by eye, 6001 to 6008 (mm/mm2)", "23.6 +- 12 % for the mean of eight eyes"),
    (5, "Length against distance from the foveal centre, rings 300-400 / 400-500 / 500-600 / 600-800 / 800-1000 / 1000-1200 / 1200-1400 um: superficial; intermediate; deep (mm/mm2)", "flat from about 400 um outside the margin of the zone (Rosen 2019, Lavia 2020); no tolerance"),
    (8, "Lumen of the capillaries, mean; SD within the ring (um)", "6.5 +- 0.4; SD 0.9 +- 0.3 (spec A5)"),
    (11, "Loop area wall to wall at 2 mm nasal, padded raster (um2)", "3,954 / 5,424 / 6,867, each +- 25 % (Chan 2012; spec A3)"),
    (16, "Share of the window at 2 mm nasal in closed loops: superficial with drawn / superficial alone / intermediate / deep", "1 (spec A4); round 3 asks the intermediate bed to be the least closed"),
    (96, "Intermediate bed plane by plane at 2 mm nasal: share of the window in closed loops, both planes projected / upper part alone / lower part alone", "'few closed loops within the plane' (Chan 2012, An 2020; no number)"),
    (18, "Capillary between two junctions, mean (median), um", "40 to 230 um (spec A6)"),
    (19, "Length over chord in space; farthest point from the chord over the chord", "at least 1.10 (spec A7)"),
    (20, "Vessel followed straight through junctions: length a random place lies on (um); share of length in ones over 200 um; length over chord", "no number (real slabs: long smooth rows)"),
    (21, "Junctions of four or more, share; by bed; where labels meet", "at most 0.10 (spec A6)"),
    (28, "Direction to the way from the nearest artery to the nearest vein (cos^2): superficial / intermediate / deep; superficial at 60 to 250 um", "above 0.5 in the superficial bed (no number)"),
    (30, "Rows: neighbours side by side (mean cos 2 of the difference of directions)", "positive in the superficial bed (no number)"),
    (33, "Zone of the graph over the declared outline (area ratio)", "1, within 5 %"),
    (34, "Acircularity of the outline at 10 um (at 2 um); axis ratio", "1.13 to 1.19, tolerance 1.10 to 1.22; 1.19 +- 0.12 (Linderman 2018; spec D2)"),
    (35, "Deepest vessel inside the declared outline (um); length more than 3 um inside (mm)", "at most 3 um (spec D3)"),
    (38, "Ring closed by junctions: eyes of eight (within 4 / 30 / 60 um of the zone)", "every eye (spec D6)"),
    (43, "Behind the ring: cos^2 of superficial capillaries to the radius at 10-30 / 30-60 / 60-100 / 100-150 um", "about 0.4 (designers' tracing numbers); above 0.5 is spokes on the ring, well below is a second ring"),
    (45, "Superficial length in the 45 um band outside the outline (mm/mm2)", "30.3 to 34.0 (Tam 2010); tolerance 28 to 37 (spec B1)"),
    (46, "Beds 1 and 2 together: first 200 um outside the outline over the plateau", "0.78 +- 0.08 (Rosen 2019; spec B2)"),
    (47, "Beds 1 and 2 together at 300-400 and at 400-800 um from the centre (mm/mm2)", "35; 46, each +- 20 % (Pinhas 2014; spec B3)"),
    (48, "Collecting venules of the deep bed per mm2 of the ring; their lumen (um)", "3 to 5; 15 to 21 (spec E4)"),
    (50, "Deep capillaries towards the foot of the nearest collecting venule (cos^2 at 15-50 / 50-100 / 100-150 / 150-250 um)", "above 0.5 (no number); round 3 asks lobules' level"),
    (57, "Draining places of the intermediate bed per mm2; over collecting venules of the deep bed; share of those venules that drain it too", "1.53 (An 2020); 85 to 97 %"),
    (60, "Zone beside arteries of 15-20 / 20-30 / 30-45 / 45-70 um by the missing length (um a side)", "36 to 39 (Tang 2021); tolerance 25 to 45 for arteries of 20 to 70 um (spec I2)"),
    (61, "Superficial length within 20 um of the wall of such arteries over the plateau; under the lumen", "at most 0.10 for arteries of 20 to 70 um (spec I1)"),
    (63, "Beside veins of 15-20 / 20-30 / 30-45 um: half-plateau distance (um); density within 20 um over plateau", "0, at most 5 um (spec I4)"),
    (65, "Vessels on no way from a drawn artery to a drawn vein per eye; their length (mm); share of length; loops on one node", "0"),
    (67, "Share of a bed in its largest connected part: superficial / intermediate / deep (eight eyes)", "at least 0.95 for the superficial bed (spec H5)"),
    (98, "Superficial bed in its largest part, eye by eye: 6001 to 6008; unseen 6101 to 6104", "at least 0.95 (spec H5)"),
    (68, "Tips of drawn vessels with nothing at the tip per eye; drawn vessel beyond its last junction (mm; longest um)", "0"),
    (69, "Same-bed crossings without a junction at one depth per mm2, superficial / intermediate / deep; all three per eye", "0; round 3 allows 10 per field"),
    (86, "Two capillaries of one bed that cross en face without a common node, at any depth, per mm2: superficial / intermediate / deep", "allowed at different depths inside the bed's thickness (round 3, B2)"),
    (87, "Of these, lumens that overlap per field (superficial / intermediate / deep): in depth (round 2's count); in space; walls within 2 um in space", "0 (round 3, B2)"),
    (89, "Intermediate bed against the thickness of the layer model, 1.5 mm and more from the centre: thickness allowed (um); share of length with the centre outside; with the lumen outside; farthest above / below (um)", "inside z_gcl_ipl + 0.6 ipl to z_ipl_inl + 0.45 inl (spec 2.2; round 3, B2)"),
    (91, "Intermediate bed beyond two slab borders: share of length above z_ipl_inl - 9 um / below z_ipl_inl + 15.6 um", "no target (for the instrument)"),
    (92, "Capillaries of two different beds with lumens through each other per field: superficial x intermediate / intermediate x deep / superficial x deep; where (rings 0-0.5 / 0.5-0.75 / 0.75-1 / 1-1.5 / beyond, sum of eight fields)", "0"),
    (93, "Capillary of a bed against a vessel between beds, lumens through each other per field: superficial / intermediate / deep", "0"),
    (94, "Inclination in the ring, superficial / intermediate / deep (degrees); share of length steeper than 45 degrees; SD of depth about the local sheet (um)", "the intermediate bed the most three-dimensional (Chan 2012, An 2020; no number)"),
    (97, "Length taken out as vessels on no way, over the length not drawn: of what is saved / of the built box", "at most 0.5 % (spec H3)"),
    (100, "F3: red-cell speed within 0.75 mm, mean (mm/s); combined over eight eyes", "1.0 to 1.6 (spec F3)"),
    (101, "F3: flow per capillary within 0.75 mm (pL/s); combined over eight eyes", "19.9 +- 25 %"),
    (102, "F4: SD over mean of the speed per vessel, superficial / intermediate / deep; combined over eight eyes", "at most 0.90 / 0.90 / 0.95"),
    (103, "F5: share of length below a tenth of the mean speed, superficial / intermediate / deep; combined over eight eyes", "at most 0.06"),
    (104, "F6: speed in the deep bed over the two beds above; combined over eight eyes", "0.7 +- 0.15"),
    (105, "F7: pressure the solve needs at the arterial roots; pressure of the tree there; highest single root (mmHg); combined over eight eyes", "reported"),
    (106, "F8: share of venous roots that give blood; combined over eight eyes", "at most 0.01"),
    (83, "Case C, eye 6001 (every lumen 6.5 um, the pattern alone): median; mean (mm/s); SD over mean; share below a tenth; deep over upper", "as F3 to F6"),
]

def main() -> None:
    table = json.loads((W / "table3.json").read_text())
    rules3 = json.loads((W / "rules3.json").read_text())
    flow3 = json.loads((W / "flow3.json").read_text())
    third3 = json.loads((W / "third3.json").read_text())
    extra3 = json.loads((W / "extra3.json").read_text())
    cost3 = json.loads((W / "cost3.json").read_text())
    prune = json.loads((W / "prune_reach.json").read_text())
    removal = json.loads((W / "removal_share.json").read_text())
    places = json.loads((W / "places3.json").read_text())
    head = (J / "report_parts" / "head.md").read_text()
    middle = (J / "report_parts" / "after_rules.md").read_text()
    tail = (J / "report_parts" / "tail.md").read_text()
    lines = [head, "", "## 2. The rules", "", "| Rule | What I found | Kept |", "|---|---|---|"]
    for r in RULES:
        lines.append(f"| {r['rule']} | {r['result']} | {'yes' if r['kept'] else 'NO'} |")
    lines += ["", middle, "", "## 4. The table", "", (J / "report_parts" / "table_notes.md").read_text(), (W / "table3.md").read_text()]
    # flow, eye by eye
    lines += ["", "## 5. Flow, eye by eye (the judge's solve of round 2, unchanged: the specification's solver and boundary conditions, case A)", "",
              "| Eye | F3 speed within 0.75 mm, mean (median), mm/s | F3 flow per capillary, pL/s | F4 SD over mean, superficial / intermediate / deep | F5 share of length below a tenth of the mean | F6 deep over upper | F7 pressure needed, mean (median; highest root) beside the tree, mmHg | F8 venous roots that give blood |",
              "|---|---|---|---|---|---|---|---|"]
    g = lambda v, d=2: "n/a" if v is None else f"{v:.{d}f}"  # noqa: E731
    for key, v in flow3.items():
        name = f"combined {key}" if key.isdigit() else key
        lines.append(f"| {name} | {g(v['F3_speed_within_0.75mm_mean_mm_s'])} ({g(v['F3_speed_within_0.75mm_median_mm_s'])}) | {g(v['F3_flow_per_capillary_pl_s'], 1)} | {' / '.join(g(x) for x in v['F4_sd_over_mean_by_bed'])} | {' / '.join(g(x, 3) for x in v['F5_share_below_a_tenth_by_bed'])} | {g(v['F6_deep_over_upper'])} | "
                     f"{g(v['F7_pressure_needed_mmhg_mean'], 1)} ({g(v['F7_pressure_needed_mmhg_median'], 1)}; {g(v['F7_highest_root_mmhg'], 0)}) beside {g(v['F7_tree_pressure_there_mmhg'], 1)} | {g(v['F8_venous_roots_that_give_blood'], 3)} |")
    lines += ["| target | 1.0 to 1.6 | 19.9 ± 25 % | at most 0.90 / 0.90 / 0.95 | at most 0.06 | 0.7 ± 0.15 | reported | at most 0.01 |", "", (J / "report_parts" / "flow_notes.md").read_text()]
    lines += ["", "## 6. Faults of round 2 that are repaired", ""] + [f"- {x}" for x in REPAIRED]
    lines += ["", "## 7. Faults that are left, and faults that are new (most serious first; no sum is made of them)", "",
              "The order is mine: first what is new with this prototype and changes what a picture of some eyes shows, then what round 2 left, then what is a risk and has not shown, then what every design inherits.", ""]
    lines += [f"{i + 1}. {x}" + "\n" for i, x in enumerate(FAULTS)]
    lines += ["", "## 8. Claims of the builder that I could not reproduce", ""] + [f"{i + 1}. {x}" for i, x in enumerate(CLAIMS)]
    lines += ["", "## 9. Verdict", "", VERDICT, "", tail]
    (J / "report.md").write_text("\n".join(lines) + "\n")
    report = dict(
        what="Round 3, anatomy judge A: the combined prototype measured with the round 2 judge's code (unchanged in its definitions) and tested against the rules. No composite score.",
        date="3 December 2026", folder=FOLDER, rules=RULES, rules_numbers=rules3, removal_by_its_own_check=prune, removal_share_of_what_is_saved=removal, cost=cost3,
        table=table, flow_eye_by_eye=flow3, third_dimension=third3, eye_by_eye=extra3, vessels_that_leave_drawn_vessels=places,
        faults_of_round2_repaired=REPAIRED, faults_left_or_new=[f"{i + 1}. {x}" for i, x in enumerate(FAULTS)], claims_not_reproduced=CLAIMS, verdict=VERDICT,
    )
    (J / "report.json").write_text(json.dumps(report, indent=1, default=float) + "\n")
    rows = {r["number"]: r for r in table["rows"]}
    clean = lambda s: str(s).replace("±", "+-")  # noqa: E731
    short = [dict(quantity=name, target_or_real=target, combined=clean(rows[n]["combined"]), sprouts=clean(rows[n]["sprouts"]), lobules=clean(rows[n]["lobules"]), fitted=clean(rows[n]["fitted"]), verdict=rows[n]["verdict"]) for n, name, target in SHORT]
    structured = dict(report_path=str(J / "report.md"), rules=RULES, table=short, faults_of_round2_repaired=REPAIRED, faults_left_or_new=[f"{i + 1}. {x}" for i, x in enumerate(FAULTS)], claims_not_reproduced=CLAIMS, verdict=VERDICT)
    (W / "structured_output.json").write_text(json.dumps(structured, indent=1) + "\n")
    print("report.md", len((J / "report.md").read_text()), "characters; report.json", (J / "report.json").stat().st_size, "bytes; short table", len(short), "rows")


if __name__ == "__main__":
    main()
