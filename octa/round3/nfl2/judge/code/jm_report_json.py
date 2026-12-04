"""The tables of the judge's report as data (second judge of round 3's third stage).

    python jm_report_json.py OUT.json

Every number here is a number of report.md, where its source file is named. No sum of them is made and none is to be made.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

J = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/nfl/judge"

RULES = [
    dict(rule="A1 the same tissue in every field (field proper and saved margin; concentric, shifted, odd; eyes 6001 to 6008, 6101, 6102 and two eyes nobody had built, 6701 and 6702)",
         result="68 of 68 comparisons with judge B's same_tissue.py, 17.5 million pieces both ways: 0 without the same piece, 0 with another lumen, 0 with another label (58 at the fovea of 12 eyes; 10 harder ones: fields that cut the nerve head, the dense nasal field whose border cuts the longest capillaries, a temporal field)",
         kept=True),
    dict(rule="A2 the same bytes from two fresh processes with different PYTHONHASHSEED",
         result="17 of 17 pairs with the same md5 of node table, segment table and layer file: my ten builds against the ten delivered networks (eight 3 mm, the 6 mm and the disc field of eye 6001) and seven pairs of my own (four 3 mm, one 6 mm, one disc field)",
         kept=True),
    dict(rule="A3 a bounded reach, stated and measured with smaller halos",
         result="Kept as measured, not as stated. Halos of 0.2, 0.4, 0.6, 0.8, 1.5 mm against 1.0 at the fovea of eyes 6001, 6003, 6007, 0.4 to 1.5 mm on the dense nasal field of eyes 6001, 6002, 0.6 and 1.5 mm on the disc field of eye 6001 (25 builds): no piece and no lumen of the bed differs in what is saved; links differ in one build (3 and 3 pieces, halo 0.2 mm, 28 um inside the saved edge); from 0.8 mm nothing differs in any bed. The stated bound, 0.5 + 0.51 = 1.01 mm, is not the sum of the builder's own table: it leaves out the blind ends (0.70 mm; the peel has no bound in the code and takes 0 to 3.9 mm per built box) and the 0.12 mm in which a piece reads bed 1",
         kept=True),
    dict(rule="A4 every vessel on a way from an artery to a vein, no blind end, no island",
         result="Not kept. Blind ends 0 everywhere. 3 mm at the fovea: nothing in 13 of 14 eyes (eye 6701: an island of the superficial bed, 0.67 mm, that the delivered prototype has too). Disc fields: eye 6002 an island of the bed (0.28 mm); eye 6003 34 vessels on no way, 3.17 mm (1.03 mm of the bed, 2.14 mm of the superficial bed), where the delivered prototype built here has none; eyes 6001, 6004 nothing. 6 mm: eye 6005 has 44 pieces of the bed (0.43 mm) on no way 2.7 disc radii from the nerve head, one link of them (0.11 mm) in the field proper; 11 other 6 mm fields nothing of the bed in the field proper. The builder states the two disc fields and claims every macular field",
         kept=False),
    dict(rule="A5 cost and peak memory beside the refined prototype's",
         result="At one load: 3 mm 9.3 to 9.6 s before, 9.6 to 11.6 s now, 383 to 447 MB and 400 to 485 MB; 6 mm 24.3 and 24.2 s, 656 and 714 MB. Not at one load: 6 mm 20.1, 20.2 s before, 22.9, 23.5 s now; disc field 13.0 to 14.7 s and 16.6 to 16.9 s, 537 to 542 and 578 to 604 MB. At most 3.9 s and 62 MB more; no build over 715 MB",
         kept=True),
    dict(rule="The other beds piece for piece the delivered ones, apart from edges of bed 1 that a link splits",
         result="Not the delivered ones, and no edge is split. Against a build of this copy with no bed 0 (a probe) every piece of every other bed is identical in four eyes: a link lands on an existing node and changes no piece, lumen, kind, bed, role or unit of bed 1 (its vessel between junctions becomes two with one lumen; the column `link` keeps one number across the new junction). Against the delivered networks: drawn vessels, terminal ring, deep bed identical; superficial bed 122 to 637 pieces per 3 mm field of the delivered missing (1,372 in the 6 mm field of eye 6001), because beds 1 to 3 are now closed before bed 0 (stated, departure 12); one capillary piece of the intermediate bed missing in eye 6005 (not stated)",
         kept=False),
]

ROWS = [
    dict(quantity="Bed length in the ring 0.5 to 1.4 mm about the fovea (mm/mm2), eight eyes", target_or_real="no real number; rule 2.2 by itself 4.92 +- 1.64 with the prototype's layer model (3.77 +- 1.42 with the package's over 300 eyes); 'about 2' was never computed", before="4.71 +- 2.18 (by eye 0.53 to 1.20 of the rule)", now="4.72 +- 1.60 (by eye 0.83 to 1.04 of the rule); links add 1.12 under label 4", verdict="no target"),
    dict(quantity="The same by side: nasal / temporal / superior / inferior", target_or_real="rule 2.2: 6.87 / 1.59 / 5.75 / 5.43", before="7.42 / 0.55 / 5.69 / 5.17", now="6.73 / 1.39 / 5.33 / 5.43", verdict="no target"),
    dict(quantity="The same by ring: 0.5-0.75 / 0.75-1.0 / 1.0-1.25 / 1.25-1.5 mm", target_or_real="rule 2.2: 0.07 / 2.15 / 6.55 / 10.04", before="0.06 / 1.75 / 6.18 / 10.54", now="0.09 / 2.00 / 6.10 / 9.74", verdict="no target"),
    dict(quantity="Length in the window 1 x 1 mm at 2 mm nasal, by label (mm/mm2) (judge B; A1)", target_or_real="21.0 +- 12 % (Chan 2012)", before="20.87 +- 6.33", now="20.57 +- 4.63", verdict="inside the target"),
    dict(quantity="Share of the bed's length below the border to the ganglion cell layer (C5)", target_or_real="0, at most 1 %", before="16.8 +- 2.1 %", now="0", verdict="inside the target"),
    dict(quantity="Largest step of depth over two pieces in a row (um)", target_or_real="none (version 1: 15 to 29)", before="24.5", now="0.35 (1.24 in a 6 mm field)", verdict="no target"),
    dict(quantity="Lumen of the bed (um): mean by length; SD (A5)", target_or_real="6.5 +- 0.4; 0.9 +- 0.3", before="6.81; 0.73", now="6.76; 0.88", verdict="inside the target"),
    dict(quantity="A capillary between its two ends (um): mean; median; 95 %", target_or_real="the rule draws 250 to 700 before walls", before="295; 308; 659", now="190; 163; 443 (56 % of the capillaries cut at a drawn wall, 1.39 parts each)", verdict="no target"),
    dict(quantity="Length over chord: a capillary; a vessel of the bed between junctions at 2 mm nasal (judge B; A7)", target_or_real="A7: at least 1.10", before="1.032; 1.37", now="1.000; 1.07", verdict="near"),
    dict(quantity="Angle of the capillaries to the fibre axis (degrees); share of the bed's length within 10 degrees of the axis; of the perpendicular", target_or_real="0 by the rule", before="16.8; 30.4 %; 2.4 %", now="0.49; 84.5 %; 11.1 %", verdict="no target"),
    dict(quantity="Joins per mm of capillary; their length (um); their angle to the fibre axis", target_or_real="rule: every 0.14 mm from each capillary, within 70 um", before="1.83; 59; 64.5 degrees", now="4.18; 41; 82 degrees", verdict="no target"),
    dict(quantity="Links per mm of capillary; per mm2; length in space (um); inclination; capillaries without a link", target_or_real="rule: each end and every 0.30 mm", before="none (the old bed met other vessels at 3.5 points per mm)", now="11.3; 61; 60; 65 degrees; 3.4 % by number, 0.9 % by length", verdict="no target"),
    dict(quantity="Ends of capillary parts per mm2; share of the ends nearer than 8 um to the wall of a drawn vessel of the layer", target_or_real="none", before="18.9; 1 to 5 %", now="46.9; 24 to 28 %", verdict="no target"),
    dict(quantity="Nearest piece of the bed to the foveal centre (mm), eight eyes", target_or_real="0.9 +- 0.1 on a device (Mase 2016, abstract only)", before="0.66 to 0.85", now="0.63 to 0.84", verdict="near"),
    dict(quantity="How closed the bed is at 2 mm nasal, round 1's rule, wall to wall (judge B; A4)", target_or_real="at least 0.60", before="0.099 +- 0.078", now="0.145 +- 0.072 (between centrelines 0.198)", verdict="outside"),
    dict(quantity="Mean area of closed loops at 2 mm nasal, wall to wall (um2) (judge B; A3)", target_or_real="4,940 +- 25 % (Chan 2012)", before="6,961 +- 2,130", now="3,450 +- 762 (between centrelines 4,464)", verdict="outside"),
    dict(quantity="Share of junctions with four or more vessels, window, all vessels (judge B; A6)", target_or_real="at most 0.10", before="0.045", now="0.020", verdict="inside the target"),
    dict(quantity="Lumens through each other with the bed in the pair, per 3 mm field: crossings en face at one depth (judge B)", target_or_real="0", before="142.4 +- 56.0", now="0 in all eight eyes", verdict="inside the target"),
    dict(quantity="The same in space, a second count of mine: pieces of the bed whose lumen overlaps another beyond 20 um of a junction they share, per 3 mm field", target_or_real="0", before="305 to 996", now="0 to 3 (all with a link, none with an axis inside the other lumen)", verdict="near"),
    dict(quantity="Pieces of links that overlap another lumen in space, the same count, per 3 mm field", target_or_real="0", before="no links", now="12 to 35 (0 to 5 with an axis inside)", verdict="near"),
    dict(quantity="Vessels not drawn through the lumen of a drawn vessel, at one depth, per mm2 (judge B, row 72)", target_or_real="0", before="14.15 +- 4.80", now="1.69 +- 0.59", verdict="near"),
    dict(quantity="Lumens side by side: the bed with itself; any vessel not drawn with a drawn vessel (mm/mm2) (judge B)", target_or_real="0", before="0.174; 0.436", now="0; 0.017", verdict="near"),
    dict(quantity="Crossings en face of the bed with the superficial bed per mm2 (judge B)", target_or_real="none", before="99.0 +- 44.3 (1.03 at one depth)", now="118.8 +- 41.5 (0 at one depth)", verdict="no target"),
    dict(quantity="Blind ends; islands; vessels on no way; one-sided parts: 3 mm field proper, eight eyes (judge B)", target_or_real="0", before="0", now="0 (larger fields and the nerve head: rule A4)", verdict="inside the target"),
    dict(quantity="Flow: red-cell speed in the bed, ring, mean by length (mm/s), seven eyes (judge B's solve)", target_or_real="none for this bed", before="0.83 +- 0.46", now="0.61 +- 0.25", verdict="no target"),
    dict(quantity="Flow: share of the bed's length below a tenth of its mean speed; below 0.1 mm/s", target_or_real="F5 asks at most 0.06 of beds 1 to 3", before="0.085 +- 0.079; 0.118", now="0.094 +- 0.012; 0.165", verdict="outside"),
    dict(quantity="F3 speed within 0.75 mm, three beds (mm/s); F6 deep bed over the two above", target_or_real="1.0 to 1.6; 0.7 +- 0.15", before="0.927; 0.642", now="0.929; 0.649", verdict="near"),
    dict(quantity="F4 SD over mean of the speed per vessel: superficial / intermediate / deep", target_or_real="at most 0.90 / 0.90 / 0.95", before="1.41 / 1.10 / 1.04", now="1.47 / 1.11 / 1.05 (superficial: 1.69 to 1.95 in eye 6002, 1.41 to 1.54 in eye 6004)", verdict="outside"),
    dict(quantity="F5 share of length below a tenth of the mean speed: superficial / intermediate / deep", target_or_real="at most 0.06", before="0.130 / 0.096 / 0.096", now="0.126 / 0.097 / 0.097", verdict="outside"),
    dict(quantity="F7 pressure the solve needs at the arterial roots, weighted by inflow (mmHg); the highest root", target_or_real="reported; the tree has 46.8", before="67.8 +- 15.7; 392", now="64.0 +- 13.3; 317", verdict="no target"),
    dict(quantity="F8 share of venous roots that give blood", target_or_real="at most 0.01", before="0.045", now="0.040", verdict="outside"),
    dict(quantity="Nerve head: bed on the head, 0.55 to 1.0 disc radii (mm/mm2) (C6)", target_or_real="more than 5; rule 2.2 asks 29.6 to 35.2", before="23.6 and 20.0 (eyes 6001, 6003)", now="21.2, 17.8, 15.9, 13.1 (eyes 6001 to 6004); the removal takes 40.7 to 53.5 % of it", verdict="inside the target"),
    dict(quantity="Nerve head: spacing of the capillaries on circles 0.25 to 1.0 mm beyond the disc margin (um) (C4)", target_or_real="30 to 42 (Yu 2015)", before="45.8 to 56.7 (two eyes)", now="31.6 to 38.5 in three eyes; 37.9 to 47.7 in eye 6004", verdict="near"),
    dict(quantity="Nerve head: bed 0 to 1.25 mm beyond the margin over what rule 2.2 asks", target_or_real="1", before="0.64 to 0.75", now="0.84 to 1.02", verdict="no target"),
    dict(quantity="Nerve head: tips of drawn vessels with nothing at them, disc field (judge B; E1)", target_or_real="0", before="18 and 25", now="28, 30, 30, 30", verdict="outside"),
    dict(quantity="Nerve head: pieces of the bed inside a drawn lumen in space, disc field (mine)", target_or_real="0", before="not measured (judge B's count at one depth: 474 and 508)", now="44, 47, 47, 30 (judge B's count: 0, 1, 1, 2)", verdict="outside"),
    dict(quantity="Lane beside a drawn artery that runs along the fibres: density of the bed in the first 10 um / 10 to 20 um over its density far away, 6 mm fields", target_or_real="none; the question was pile or lane", before="0.47 / 0.73 (eye 6001)", now="0.33, 0.38, 0.38 / 0.68, 0.68, 0.58 (eyes 6001, 6002, 6005); no band above 1.33: a lane, no pile", verdict="no target"),
]

PICTURES = [
    dict(quantity="Closed share of the dark ground at 15 mm/mm2 of crest line", slab_and_device="superficial slab, Triton 3 mm (render_v1, form all, mean of two acquisitions; real: 36 OCTAGON scans)", real="0.158 (0.092 to 0.206)", before="0.353, 0.433, 0.395, 0.401", now="0.346, 0.391, 0.401, 0.402 (now less before -0.010, noise 0.015; probe without the bed, no model: 0.315, 0.366, 0.378, 0.366)", verdict="all miss alike"),
    dict(quantity="Share of line in short pieces between two forks at 14 mm/mm2", slab_and_device="superficial slab, Triton 3 mm", real="0.311 (0.272 to 0.348)", before="0.443, 0.449, 0.487, 0.447", now="0.440, 0.447, 0.453, 0.444 (-0.010, noise 0.026)", verdict="unchanged"),
    dict(quantity="Alignment between strands", slab_and_device="superficial slab, Triton 3 mm", real="0.069 (-0.150 to 0.219)", before="-0.160, -0.171, -0.200, -0.104", now="-0.163, -0.146, -0.173, -0.129 (+0.006, noise 0.035)", verdict="unchanged"),
    dict(quantity="Free ends per mm of line", slab_and_device="superficial slab, Triton 3 mm", real="24.7 (21.6 to 26.3)", before="22.4, 21.3, 21.1, 20.3", now="22.7, 20.7, 19.9, 20.1 (-0.4, noise 0.3)", verdict="unchanged"),
    dict(quantity="Straight lines aimed at the fovea per circle, all crossings", slab_and_device="superficial slab, Triton 3 mm", real="2.50 (1.25 to 3.50)", before="6.38, 6.75, 9.12, 6.62", now="6.75, 6.75, 9.25, 6.50 (+0.09; against the probe without the bed +0.16; noise 0.62)", verdict="all miss alike"),
    dict(quantity="Closed share of the dark ground at 15 mm/mm2 of crest line", slab_and_device="superficial slab, PLEX Elite 3 mm (render_v1, mean of two acquisitions; real: 37 AROMA scans graded Good)", real="0.088 (0.062 to 0.124)", before="0.301, 0.280, 0.326, 0.302", now="0.279, 0.246, 0.304, 0.310 (-0.017, noise 0.021)", verdict="all miss alike"),
    dict(quantity="Share of line in short pieces between two forks", slab_and_device="superficial slab, PLEX Elite 3 mm", real="0.303 (0.260 to 0.344)", before="0.424, 0.395, 0.437, 0.402", now="0.416, 0.375, 0.423, 0.406 (-0.010, noise 0.018)", verdict="unchanged"),
    dict(quantity="Alignment between strands", slab_and_device="superficial slab, PLEX Elite 3 mm", real="-0.095 (-0.166 to 0.150)", before="-0.184, -0.120, -0.145, -0.154", now="-0.172, -0.059, -0.060, -0.156 (+0.039, noise 0.051)", verdict="unchanged"),
    dict(quantity="Free ends per mm of line", slab_and_device="superficial slab, PLEX Elite 3 mm", real="19.6 (18.1 to 21.2)", before="20.2, 20.3, 19.9, 19.3", now="20.0, 20.8, 19.8, 19.2 (0.0, noise 0.4)", verdict="unchanged"),
    dict(quantity="Straight lines aimed at the fovea per circle, all crossings", slab_and_device="superficial slab, PLEX Elite 3 mm", real="2.25 (1.40 to 3.50)", before="5.75, 5.25, 7.75, 5.25", now="5.88, 5.62, 8.38, 5.50 (+0.34; against the probe +0.12; noise 0.58)", verdict="all miss alike"),
    dict(quantity="Closed share of the dark ground at equal length of line", slab_and_device="superficial slab, AngioVue 3 mm (harness of the macula study, quick, mean of two acquisitions; real: numbers of the ROSE-1 training folders)", real="0.089 +- 0.035", before="0.319, 0.331, 0.302, 0.320", now="0.257, 0.325, 0.307, 0.303 (-0.020, noise 0.023; probe 0.233, 0.291, 0.261, 0.299)", verdict="all miss alike"),
    dict(quantity="Share of line in links at 14 mm/mm2", slab_and_device="superficial slab, AngioVue 3 mm (harness)", real="0.312 +- 0.026", before="0.426, 0.431, 0.458, 0.416", now="0.385, 0.431, 0.456, 0.419 (-0.010, noise 0.012)", verdict="unchanged"),
    dict(quantity="Alignment between strands", slab_and_device="superficial slab, AngioVue 3 mm (harness)", real="0.187 +- 0.105", before="-0.200, -0.199, -0.154, -0.188", now="-0.114, -0.188, -0.142, -0.166 (+0.033, noise 0.026)", verdict="nearer to real"),
    dict(quantity="Tracer's free ends per mm", slab_and_device="superficial slab, AngioVue 3 mm (harness)", real="10.1 +- 4.4", before="6.67, 7.92, 9.62, 8.70", now="5.80, 7.17, 8.10, 8.36 (-0.87 in the mean and lower in all four eyes, noise 0.28; probe 8.00, 9.04, 10.45, 9.49)", verdict="farther from real"),
    dict(quantity="Spokes among all crossings, sum of four circles; straight radial lines by a second count", slab_and_device="superficial slab, AngioVue 3 mm (harness)", real="9.2; 4.9", before="27.0, 26.5, 36.5, 25.0; 15.5, 17.5, 25.5, 20.0", now="26.0, 27.0, 38.0, 24.0; 16.0, 18.0, 25.0, 20.0 (0.0 and +0.1; noise 2.2 and 3.8)", verdict="all miss alike"),
    dict(quantity="The look of the sheets, seen by the judge, an AI vision model (weak evidence; no person and no panel)", slab_and_device="superficial slab; Triton and PLEX Elite 3 mm, whole field and the nasal edge enlarged (sheets/look_*.png)", real="eight real crops: irregular meshes, nothing at an even pitch", before="at the nasal edge a tangle of fine wavy lines", now="Triton, enlarged, eye 6001 (the densest): fine straight parallel streaks at an even pitch with faint rungs, more regular than any real crop; eyes 6002 to 6004 not told from before; whole field: found at the nasal edge of eyes 6001, 6002 by one who knows where to look; PLEX Elite: before, now and probe not told apart", verdict="all miss alike"),
]

IS_IT_RULE_3_6 = (
    "Yes: rule 3.6 with fourteen departures, all stated in the builder's design.md. Item by item. "
    "(1) Lattice 35 um, jitter 0.5, keeping probability 3 x target / (0.475 mm x 942.6 per mm2), per sheet at absolute coordinates, every draw a hash of (sheet, cell): as the text. "
    "(2) Lengths 0.25 to 0.70 mm and gap clip(0.48 / target, 14, 150 um): as the text; not said: tracing in whole steps of 40 um makes a capillary up to 40 um shorter than drawn (4 %). "
    "(3) Clash within 0.35 mm, three passes: as the text, on a box padded by 2.1 mm (stated, sound and exact: 1.75 mm; 6.2's 1.1 mm is too little). "
    "(4) Tracing in steps of 20 um, two pieces of 10 um: as the text. End where the sheet is not: as the text. At a drawn wall the capillary is INTERRUPTED and goes on, it does not end (departure 1, stated; sound: the text as written makes 0.66 to 0.76 of what 2.2 asks and leaves a fifth of the capillaries without length, reproduced with a probe). Added: no piece within 14 um of a capillary of higher priority (departure 2, stated, sound: item 3 lets two stand on one fibre line; costs 9 %; the alternative 'half' costs a third); off the head a piece only where bed 1 is within the reach of a link (departure 3, stated, sound: without it 54 and 60 pieces left on no way in two eyes); no part under 0.04 mm (stated, sound). "
    "(5) Depth by 2.2 with both limits and the blend over 10 um: as the text; measured 0 below the layer, largest step 0.35 um. "
    "(6) Joins every 0.14 mm to the nearest NODE within 0.07 mm, not through a lumen, one per landing (departure 6, stated, sound, wording right). "
    "(7) Links at each end of every PART and every 0.30 mm, to the nearest reachable node of bed 1, no edge split (departure 5, stated, sound; one link per 88 um). Nerve head: lattice of 0.25 mm turned by a hash, ties to ends of drawn pieces (departure 13, stated; sound as a reading, weak as a result). Removal: the prototype's block rule with a bound of 0.5 mm, then blind ends (departure 8, stated; direction sound, but the peel has no bound, the bound is tested before the peel only, an island is not looked at, and a dead part wider than 0.5 mm is left standing). "
    "Lumens one per vessel between junctions (5.3; no departure). Order: beds 1 to 3 closed before bed 0 (departure 12, stated; sound for independence, with a price only half stated). "
    "Not as stated: the sum of the reach (1.01 mm is not the sum of his table); the wording proposed for the walls (departure 4) is not the rule built (2,102 pieces of eye 6001 decided otherwise; his probe is the rule that has evidence); '(whether or not that piece is itself made)' in the wording for departure 2 is not what the code does. "
    "No generator with a state (every draw is a hash of the eye's key, one of seven new streams, and whole numbers); no order of handling that can change a result (orders of names or of distances rounded to 1 nm; 17 of 17 same bytes); no number set on a test part or on a judge's number (the parameters are the specification's; departures 2, 5, 6 were mended against judge B's counts until those read 0, so a second count in space is held beside them, and it agrees). "
    "The bed reads of the drawn vessels only: per straight piece its two ends with depth, lumen radius, artery or vein, whether the vessel ends there; which nodes are drawn; whether a vessel not drawn stands at a tip."
)

FAULTS_REPAIRED = [
    "The bed lies in its layer: share of length below the border to the ganglion cell layer 16.8 % -> 0 (C5 at most 1 %); largest step of depth over two pieces 24.5 um -> 0.35 um",
    "It no longer runs through other lumens: judge B's count with the bed in the pair 142 +- 56 per 3 mm field -> 0 in eight eyes (disc fields 474 and 508 -> 0 and 1); in space by a second count 305 to 996 pieces per field -> 0 to 3; vessels not drawn through drawn lumens 14.2 -> 1.7 per mm2; side by side with drawn vessels 0.436 -> 0.017 mm/mm2",
    "It is the amount rule 2.2 asks, eye by eye and side by side: in the ring 0.83 to 1.04 of the rule (before 0.53 to 1.20); temporal 1.39 where the rule has 1.59 (before 0.55)",
    "The capillaries follow the fibres: angle to the fibre axis 16.8 -> 0.5 degrees; crossings of the bed with itself at one depth 19.8 -> 0 per field; slivers under 100 um2 50.8 -> 2.8 per mm2",
    "Beyond the disc margin it has the published spacing and the rule's amount: 31.6 to 38.5 um in three eyes (Yu 2015: 30 to 42; before 46 to 57) and 0.84 to 1.02 of rule 2.2 (before 0.64 to 0.75)",
    "The other beds no longer depend on it: built with no bed 0 they are the same piece for piece; before, 122 to 637 pieces of the superficial bed per field carried blood only through round 1's bed",
    "How the bed joins the rest is a rule: links that land on nodes of bed 1 and are tried against every lumen in their way; before it met other vessels wherever it crossed them (3.5 points per mm, 0.09 per mm on drawn vessels)",
    "The pressure the solve needs at the arterial roots falls a little in every eye (67.8 -> 64.0 mmHg); no flow row of another bed gets worse",
]

FAULTS_LEFT = [
    "1. NEW. Vessels on no way where a dead part is wider than 0.5 mm: disc field of eye 6003 34 vessels, 3.17 mm (1.03 mm of the bed, 2.14 mm of the superficial bed; the delivered prototype has none there); disc field of eye 6002 an island of 0.28 mm; 6 mm field of eye 6005 44 pieces (0.43 mm), 2.7 disc radii from the head, one link in the field proper (1 of 12 fields of 6 mm; the builder claims every macular field). From nfl._on_no_way / _no_blood_small (departure 8: bound 0.5 mm, tested before the peel, islands not looked at) together with departure 12 (beds 1 to 3 closed before bed 0, so the prototype's bounded removal leaves standing what round 1's bed kept alive); item 7 of 3.6 as written would keep any part with one link",
    "2. The nerve head, new in degree: the removal takes 40.7 to 53.5 % of the bed on the head (13.1 to 21.2 mm/mm2 left where rule 2.2 asks 29.6 to 35.2 and the delivered prototype had 20.0 and 23.6); 28 to 30 tips of drawn vessels with nothing at them (before 18 and 25); 30 to 47 pieces of the bed inside drawn lumens in space at the disc margin in each of four eyes, up to 51 um deep. From item 7 of 3.6 with 5.1 item 4 and 5.2 items 6 and 9 as built in nfl._nerve_head (26 or 27 places on a lattice of 0.25 mm, 20 to 24 tied) and nfl.Walls.hit (depth of a drawn piece taken at the point nearest in the plane, departure 4)",
    "3. NEW in kind. The bed is a ladder where it is dense: 84.5 % of its length within 10 degrees of the fibre axis, 11.1 % within 10 degrees of the perpendicular; capillaries ruler-straight (length over chord 1.000; 1.07 between junctions where A7 asks 1.10); a link every 88 um (61 per mm2); 47 ends per mm2 (before 19), a quarter of them in rows 3 to 8 um from a drawn wall; links piled 1.7 to 3.7 times beside drawn vessels across the fibres; closedness 0.145 where A4 asks 0.60; loop area wall to wall 3,450 um2 where A3 asks 4,940 +- 25 %. From item 4 (a course along a smooth axis), departure 1 (56 % of capillaries cut at walls into 1.39 parts), item 6 (join to the nearest point stands square), item 7 as built (a link at each end of every part)",
    "4. No picture row at equal length of line comes nearer to the real scans and one goes farther: closed share now less before -0.010 (Triton), -0.017 (PLEX Elite), -0.020 (AngioVue), inside the noise of two acquisitions (0.015, 0.021, 0.023), all far from real (0.35 to 0.40 against 0.158; 0.25 to 0.31 against 0.088; 0.26 to 0.33 against 0.089); tracer's free ends per mm on the AngioVue -0.87 in the mean and lower in all four eyes (noise 0.28; real 10.1; now 5.8 to 8.4). From the links and joins that tie every end down (items 6, 7); the rest is the prototype's and the renderer's",
    "5. A tenth of the bed stands nearly still: share of its length below a tenth of its mean speed 0.094 +- 0.012 (F5 asks at most 0.06 of the other beds), below 0.1 mm/s 16.5 % (before 11.8 %), mean speed 0.61 mm/s. From item 7: a part is on a way as soon as two links hang it on bed 1, wherever they land; no rule of sides (stated by the builder, not built)",
    "6. The stated bound of the reach (1.01 mm) is not a bound: his own table has 0.70 mm more for blind ends, the peel has no bound in the code (0 to 3.9 mm per built box), bed 1's reach comes on top. From design.md section 4 and nfl._on_no_way. Measured, nothing of the bed moves down to a halo of 0.2 mm, so it is a fault of the statement, not of the networks",
    "7. The amount hangs on what is about to change: drawn walls take 18 % of what is traced, nearly all at thin arterioles of the layer, so a new drawn table changes the amount and the rows of ends with no number changed; the amount in the macula is set by the threshold 17.9 um against a layer of about 20 um (4.9 mm/mm2 in the ring with the prototype's layer model, 3.8 with the package's, 2.6 to 7.6 between eyes); in a sparse eye the inner ring is under-made (eye 6104: 0.63 of the rule). From rules 2.1 and 2.2, nfl.Walls, departure 14",
    "8. Two wordings proposed for the specification are not the rules built: the wall 'in space' (departure 4) stops 1,697 pieces that the built rule keeps and keeps 405 that it stops in eye 6001 (0.881 of what is asked instead of 0.909); '(whether or not that piece is itself made)' (departure 2). From design.md section 3 against nfl.lay and nfl._near_a_higher_capillary",
    "9. Small remainders of lumens in one place: a crossing at one depth with the bed in the pair in 5 of 11 larger fields (one or two each); 12 to 35 pieces of links per 3 mm field lean into another lumen beyond 20 um of a shared junction (0 to 5 with an axis inside). From the smoothing of the other beds' courses after the bed is laid on their nodes (the builder's explanation, unverified)",
    "10. The label `link` of the segment table keeps one number on a vessel of bed 1 across the junction a link makes on it; it no longer names the vessel between two junctions. From assemble.py; not stated",
    "11. Not this stage's: the delivered refined prototype itself leaves an island of the superficial bed on no way in an eye nobody had built (eye 6701, 3 mm: 10 vessels, 0.67 mm in the field proper). From the prototype's bounded removal (prune_reach 0.5 mm)",
]

CLAIMS = [
    "'Every vessel on a way: kept in every macular field' and 'no macular field has such a part': the 6 mm field of eye 6005 (not built by him) has 44 pieces of the bed (0.43 mm) left standing on no way by his own record, one link of them in the field proper by judge B's rows",
    "'A piece is decided by nothing farther than 0.5 + 0.51 = 1.01 mm': not the sum of his own table (blind ends 0.70 mm left out; the peel has no bound in the code; bed 1's reach on top). The measurement he rests on is reproduced",
    "'Intermediate bed, deep bed and drawn vessels: every piece of the delivered network is in the new one, in all eight eyes': one capillary piece of the intermediate bed of eye 6005, at (0.997, -1.708), is missing in the new network",
    "The wording he proposes for the walls (departure 4) is not the rule that gives the macular field byte for byte; his probe is. Built as written it decides 2,102 pieces of eye 6001 otherwise",
    "'(whether or not that piece is itself made)' in the wording for departure 2 is not what the code does: a piece that a drawn wall took out does not count",
    "'2 to 13 pieces of links per field lie in a superficial lumen and 0 to 10 in a vessel between beds', by a count of his that I did not use: by mine 10 to 26 and 0 to 10",
    "His 'before' numbers of courses (a capillary 225 um, median 119; 20.0 degrees to the fibre axis; 2.8 joins per mm) are not mine (295 um, median 308; 16.8 degrees; 1.83 per mm): another split of round 1's bed into capillaries and joins. His numbers for the new bed are mine but for the angle (1.6 against 0.49 degrees)",
    "Not checked, passed on as unverified: that the remaining overlaps of links come from the smoothing of the other beds' courses; his probe in which a bare tip of the head takes the nearest free point of the bed (21 of 26 tied, removal 35.3 %); the rule 2.2 column of the 6 mm field of eye 6001; the seconds of the bed inside a build",
]

FOR_THE_SPEC = [
    "2.2 and the harness's start table: write how much bed a macular field holds: ring 0.5 to 1.4 mm 4.9 +- 1.6 mm/mm2 with the prototype's layer model (3.8 +- 1.4 with the package's), nasal 6.9 (5.5), temporal 1.6 (0.8), nothing inside 0.5 mm, 20.6 at 2 mm nasal; set by the threshold 17.9 um against a layer of about 20 um (2 um move it by a quarter). Replace 'about 2'; say which layer model holds",
    "3.6 item 4: 'interrupted', not 'ends' (as written: 0.66 to 0.76 of what 2.2 asks). Word the wall as his probe has it, not as he proposes: the built test in the plane (depths of the two axes within lumen radius + widest capillary radius + 1 um, no piece nearer than 4 um to the wall), or the axis nearer in space than the lumen radius + 4 um (needed at the disc margin: 30 to 47 pieces per eye without it)",
    "3.6 items 3 and 4: the clash rule allows two capillaries on one fibre line; keep the added rule (no piece within the least gap of a piece of a capillary of the same sheet with higher priority that a drawn wall has not taken out) and say that it costs 9 % of the amount; 'half' with a longer clash distance costs a third",
    "2.2 and 3.6 item 1: say whether 2.2 is what is asked or what must stand: the build makes 0.93 +- 0.04 of it (0.81 to 0.98 in six further eyes; 0.63 in the inner ring of a sparse eye), and the factor depends on the drawn table (walls take 18 %)",
    "3.6 item 7, links: say that a link stands at each end of every part (1.39 parts per capillary: one link per 88 um), that it lands on a node of bed 1 and splits no piece, that the vessel of bed 1 is two from there on with one lumen, and what the label `link` means then; consider whether an end at a wall needs a link (it makes the rows of ends and the pile of links)",
    "3.6 item 7 removal and 3.2 step 8: replace 'a connected part with neither link nor place' by the block rule, and add: nothing of bed 0 may be left on no way (a dead part wider than the bound gets a second link or a tie by a rule that reads no farther than the bound, or is not made); the bound is tested after the peel; an island is removed; the peel has a stated bound. Adopt the order 'beds 1 to 3 closed before bed 0' and let the repair of 3.2 step 8 cover a patch of bed 1 wider than prune_reach that then stands dead",
    "6.2: count the clash rule as 1.75 mm on a padded box (2.1 mm with half a capillary), not 1.1 mm in the halo; state the bed's reach as a sum that holds (removal 0.5 + link 0.51, or 0.39 with the two competitions in one step, + the bound of the peel, on top of bed 1's reach)",
    "Nerve head (3.6 item 7, 5.1 item 4, 5.2 items 6 and 9): as specified two fifths to a half of the bed is removed and 28 to 30 tips stay bare; give every part of the bed on the head a feeding and a draining tie (more places, or a bare tip takes the nearest free point of the bed: his probe, unverified), and say which target holds there (C6 more than 5 is met with 13 to 21; rule 2.2's 30 to 35 is missed by half)",
    "Write the interface of the drawn vessels into 3.6: per straight piece its two ends (x, y, depth of the centre of the lumen), lumen radius, artery or vein, whether the vessel ends there; which nodes are drawn; whether a vessel not drawn stands at a tip. Nothing else. A new drawn table then changes the amount and the head, not the rule",
    "Targets of bed 0: A4 (0.60 closed) is met by no design (0.145 wall to wall, 0.198 between centrelines): declare the miss or change item 6; A3 says wall to wall (3,450 um2, outside) while rpc_join_every was derived between centrelines (4,464 um2): say which; A7 (1.10) cannot be met by a course that follows a smooth axis exactly (1.07; 1.000 for a capillary): exempt bed 0 or give the course a small wander",
    "Flow, open: if the bed is to carry blood along itself, the two ends of a part must land on different sides of bed 1; that needs the side of a node of bed 1 in the interface",
]

FIT = "yes, with the faults named"

VERDICT = (
    "The bed can replace round 1's in the pattern, with the faults named: in macular fields now, and not yet on a field that holds the nerve head. "
    "It is rule 3.6 with fourteen stated departures, has no generator with a state, no order that changes a result and no number set on a test part; it is the same tissue in 68 of 68 comparisons, the same bytes in 17 of 17 pairs, does not move with the halo down to 0.2 mm and costs at most 4 s and 62 MB. "
    "Against round 1's bed it lies in its layer, no longer runs through other lumens, is the amount rule 2.2 asks eye by eye, has the published spacing beyond the disc margin, and the other beds no longer depend on it. "
    "Against it: every vessel on a way is broken wherever a dead part is wider than 0.5 mm (the nerve head of two eyes of four, which the builder says, and one 6 mm field of twelve, which he does not); on the nerve head half the bed is removed and thirty drawn tips are bare; where it is dense the bed is a regular ladder that can be seen when enlarged; no picture row at equal length of line comes nearer to the real scans; a tenth of the bed stands nearly still. "
    "Before the port: make the removal leave nothing on no way, ask the wall in space as his probe does, write the specification from the code and not from two of the proposed wordings, and correct the expectation of the amount (about 5 mm/mm2 in the ring with this layer model, 3.8 with the package's, not about 2). No composite score: each number stands by itself."
)

TAKEN_OVER = (
    "A first judge began this task at 00:24 and was cut by the restart of the machine at 00:58; this judge took over at 01:01. Taken over after checking: the byte copies of judge B's code and of the builder's proto/, the grown eyes, 44 built networks (each of their 132 files has the md5 of its build record), the queue wrappers, and ten measuring scripts read whole before use. Not taken on trust: his reading of the code and his first numbers."
)


def main() -> None:
    out = dict(
        what="Second judging of the bed of the nerve fibre layer by rule 3.6 (round 3, third stage). No composite score: each quantity by itself.",
        report_path=f"{J}/report.md",
        taken_over=TAKEN_OVER,
        builds_are_the_delivered_networks_byte_for_byte="10 of 10 (eight 3 mm fields, the 6 mm field and the disc field of eye 6001)",
        rules=RULES, rows=ROWS, pictures=PICTURES, is_it_rule_3_6=IS_IT_RULE_3_6,
        faults_repaired=FAULTS_REPAIRED, faults_left_or_new=FAULTS_LEFT, claims_not_reproduced=CLAIMS,
        for_the_specification=FOR_THE_SPEC, fit_to_replace_the_bed=FIT, verdict=VERDICT,
        disk="The folder holds 191 MB after the tables of the 119 test builds were deleted (1.6 GB while measuring).",
    )
    allowed_rows = {"inside the target", "near", "outside", "no target"}
    allowed_pictures = {"nearer to real", "unchanged", "farther from real", "all miss alike"}
    assert all(r["verdict"] in allowed_rows for r in ROWS)
    assert all(p["verdict"] in allowed_pictures for p in PICTURES)
    Path(sys.argv[1]).write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    print(len(RULES), "rules,", len(ROWS), "rows,", len(PICTURES), "pictures,", len(FAULTS_REPAIRED), "repaired,", len(FAULTS_LEFT), "left,", len(CLAIMS), "claims,", len(FOR_THE_SPEC), "for the specification")


if __name__ == "__main__":
    main()
