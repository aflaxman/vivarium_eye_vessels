"""Edits of parts/i_targets.md (section 7); every old text must occur exactly once."""
from pathlib import Path

path = Path(__file__).resolve().parents[1] / "parts" / "i_targets.md"
text = path.read_text()
EDITS = [
    (
        """Definitions are those of `vnv/capillary_anatomy.py` (built: 53 targets with their measuring
functions, on (nodes, segments, description, layer grid)). "Capillary": a piece of the roles 7
to 11; "vessel of bed b": a piece with that bed label; "drawn": roles 0 and 1 (1.3). "8 eyes":
eight grown eyes, 4 x 4 mm at (0.5, 0) unless said; "3 mm at the fovea" and "the temporal
field": 3 x 3 mm at (0, 0) and at (-4.24, 4.24).
""",
        """Definitions are those of `vnv/capillary_anatomy.py` (built: 53 targets with their measuring
functions, on (nodes, segments, description, layer grid)). "Capillary": a piece of the roles 7
to 11; "vessel of bed b": a piece with that bed label; "drawn": roles 0 and 1 (1.3), the kept
segments and the stems of the drawn table (4); "labelled": a drawn piece of `label_um` = 15 um
of average lumen and more, by the cut of section 4, item 5. "8 eyes": eight grown eyes, 4 x 4
mm at (0.5, 0) unless said; "3 mm at the fovea" and "the temporal field": 3 x 3 mm at (0, 0)
and at (-4.24, 4.24).

Two readings of a network stand side by side in this section, and a row says which one its
number is of. The functions of the package read **roles**. The measurers read **lumens and
labels** (a capillary is a vessel under 10 um that is not drawn; a collecting venule is a
vessel between beds labelled vein of 10 um and more that touches the deep bed: 5.1, 5.4),
because they measured several designs with one code. The two differ where a vessel of an
arteriolar or venular role is thinner than 10 um (an arm of a pathway has 7.9 or 9.2 um in
the mean eye) or a grown capillary was widened beyond it. Work package L ports the measurers'
reading for the rows that it was made for; a capillary of the rows F3 to F6 is, in the
package, a piece of a capillary role, and the report of work package I prints the number by
lumen beside it for as long as the two tables are compared.
""",
    ),
    (
        """**Measured** is the second independent measurement of the prototype (0.1; eyes 6001 to 6008,
whose traits are the prototype's and not the package's: 2.3), by a code that no builder of the
pattern wrote.""",
        """**Measured** is the second independent measurement of the prototype (0.1; eyes 6001 to 6008,
whose traits are the prototype's and not the package's: 2.3), by a code that no builder of the
pattern wrote, on networks in which every row of the node table is drawn (`stems` = 0). What
the drawn table of section 4 moves is in 7.2, measured on another six eyes and on the
snapshot of the generator, not on the pattern that this column measures.""",
    ),
    (
        """| D6 | The terminal ring is one closed chain of capillaries of the role of the ring | yes; every eye | 16 of 16 eyes | inside | reworded (role 8). It is now also an invariant: the ring is laid as one chain (test 44) |""",
        """| D6 | The laid chain of the ring is one closed chain about the fovea: the pieces of role 8 hold a closed way of such pieces that winds once about the centre; beside it, the pieces of role 8 that are not on it | yes; every eye; the pieces off the chain are reported | 16 of 16 eyes by the measurers' rule (the vessels that touch the zone); by the pieces that carry the role of the ring in the delivered networks 6 of 8: in eyes 6006 and 6007 grown capillaries carry the role too (28 and 19 pieces; 3.1, step 9h) | inside for the chain | reworded (role 8; the chain, not every piece of the role). That the chain is closed is also an invariant: the ring is laid as one chain (test 44). `terminal_ring` of the base says "not closed" for the two eyes; work package L gives it the two numbers of this row (9.2) |""",
    ),
    (
        """| E1 | Terminals of drawn vessels in the field with no vessel at them | 0; 0 | 0 in sixteen eyes (field proper); no drawn vessel beyond its last junction | inside | reworded: version 2 counted tips "with no root within 30 um" of its plan of places. By the builders' record 0 to 2 terminals stay bare in the built boxes of the 3 mm fields and 23 in that of one 6 mm field, outside what was measured (5.2); a bare terminal is listed in the description |""",
        """| E1 | Terminals of drawn vessels in the field with no vessel at them: a terminal is bare when no piece that is not drawn stands on its node | 0; 0 | 0 in sixteen eyes (field proper); no drawn vessel beyond its last junction | inside | reworded: version 2 counted tips "with no root within 30 um" of its plan of places (`bare_tips` of the base, which work package L gives a reach of 0). By the builders' record 0 to 2 terminals stay bare in the built boxes of the 3 mm fields and 23 in that of one 6 mm field, outside what was measured (5.2); a bare terminal is listed in the description. With the drawn table: 7.2 |""",
    ),
    (
        """not measured | stands. By rule 21 % of the arterial pathways are drawn to feed the intermediate bed straight (4, item 5) |""",
        """not measured | stands. By rule 21 % of the arterial pathways are drawn to feed the intermediate bed straight (4, the plan, item 4). The base's `first_beds` follows roles that are gone; work package L defines it anew, and its definition is a proposal that nobody has measured with (9.2) |""",
    ),
    (
        """| E5 | Venous pathways that carry blood of bed 3 | 35 to 39 %; 28 to 46 % | - | not measured | stands. By rule 37 % are drawn so, and more after the rule of cover (4, item 5) |""",
        """| E5 | Venous pathways that carry blood of bed 3 | 35 to 39 %; 28 to 46 % | - | not measured | stands. By rule 37 % are drawn so, and more after the rule of cover (4, the plan, item 4) |""",
    ),
    (
        """| - | not measured | stands; it is a number of the trees and waits for section 4 |
| F1 |""",
        """| - | not measured | stands. A number of the trees: with the drawn table a declared miss (7.2) |
| F1 |""",
    ),
    (
        """so a drawn artery is out of balance by rule. It is also a test (47) |""",
        """so a drawn artery is out of balance by rule. It is also a test (47), which asks 1e-7: the measured 1.5e-9 lies on the bound of the target, and `hemo.solve` documents 4e-10 to 1e-7 for its balance by the conductances it is given |""",
    ),
    (
        """| - | not measured for this pattern (about 80 in every design before it; the rule is unchanged) | stands; a number of the trees, waits for section 4 |""",
        """| - | not measured for this pattern (about 80 in every design before it; the rule is unchanged) | reworded for the drawn table: among **labelled** vessels (kept segments and the pieces of stems of 0.205 mm2 and more). A number of the trees; with the drawn table a declared miss (7.2) |""",
    ),
    (
        """| G2 | Same field: crossings between any two vessels of kinds 1 and 2 with lumens of 15 um or more | same; 10 to 28 | - | not measured | stands; with section 4 |""",
        """| G2 | Same field: crossings between any two vessels of kinds 1 and 2 with lumens of 15 um or more | same; 10 to 28 | - | not measured | stands; a declared miss with G1 (7.2) |""",
    ),
    (
        """| G3 | Drawn arterioles and venules across the 1.2 mm circle | 9 pairs; 7 on OCTA; reported | - | not measured; 23 drawn vessels of 20 um and more enter a 3 mm field (passed on by the builders, unverified) | stands; with section 4 |""",
        """| G3 | Labelled arterioles and venules across the 1.2 mm circle | 9 pairs; 7 on OCTA (neither is a count on a circle); reported | - | not measured; 23 drawn vessels of 20 um and more enter a 3 mm field (passed on by the builders, unverified) | reworded ("labelled" for "drawn"); with the drawn table: 7.2 |""",
    ),
    (
        """| G4 | Pairs of an artery and a vein of the node table whose lumens overlap in space | 0; 0 | 6 of 623 crossings in eight eyes | **near** | stands |""",
        """| G4 | Pairs of a drawn artery and a drawn vein whose lumens overlap in space | 0; 0 | 6 of 623 crossings in eight eyes | **near** | reworded ("drawn" for "of the node table"); with the drawn table: 7.2 |""",
    ),
    (
        """| J1 | Two fields of one eye: pieces of the smaller without the same piece in the larger; with another lumen | 0; 0 | 0 and 0 in 64 comparisons on twelve eyes | inside | changed: these two are requirements (6, R1) and tests (50), no longer targets. Version 2's third part (the flow of a piece within 2 %) is struck: the flow near the edge of what is saved depends on the cut (5.4), and nobody compared flows |""",
        """| J1 | Two fields of one eye: pieces of the smaller without the same piece in the larger; with another lumen | 0; 0 | 0 and 0 in 64 comparisons on twelve eyes | inside | changed: these two are requirements (6, R1) and a test (50), no longer a target: J1 leaves `TARGETS`, and `compare_fields` stays as the function of the test. Version 2's third part (the flow of a piece within 2 %) is struck: the flow near the edge of what is saved depends on the cut (5.4), and nobody compared flows |""",
    ),
    (
        """### 7.2 Targets that the third round added

Each was a row of the measurers' table; where the sources give no number, the row is
reported and has no tolerance.

| # | Quantity, and how it is measured on the graph | Target; tolerance | Measured | Reading |
|---|---|---|---|---|
| A8 | Spread between eyes of the length per area of a bed (SD over mean), beds 1 to 3; their sum | 0.10 in vivo (Pinhas 2014, 16 eyes); no tolerance | 0.11 / 0.06 / 0.09; 0.08 | inside |
| A9 | Capillary length of the intermediate bed over that of the superficial bed, in the ring 0.5 to 1.4 mm | 0.88 (Chan 2012, at 2 mm); reported | 1.03 (26.3 against 25.6 mm/mm2) | no tolerance; the intermediate bed is longer than the superficial one in the ring |
| A10 | Enclosed loops under 100 um2 between centrelines, per mm2 (bed 1 with the drawn vessels / bed 2 / bed 3) | 0 | 71 ± 21 / 7.6 ± 4.5 / 10.1 ± 2.3 | **outside** for bed 1: the sheet passes under drawn vessels, whose centrelines close slivers with it in projection |
| B4 | Direction of the superficial capillaries to the radius from the foveal centre (cos^2; 0.5 without order): 30 to 300 um outside the edge of the zone; in bands 10 to 30 / 30 to 60 / 60 to 100 / 100 to 150 um behind the ring | below 0.5; about 0.4 in the bands. Both from hand tracings as two builders measured them, each with his own code (0.30, and 0.39 to 0.46, on regions 1 to 30 of Giarratano's set; 0.40 and 0.41 within 60 um of the border); not repeated by the measurers | 0.45 ± 0.03; 0.43 / 0.42 / 0.39 / 0.42 | inside: no spokes and no second ring |
| D7 | Area of the zone of the graph over that of the declared outline | 1 (the declared outline is the label of the zone); reported | 1.008 ± 0.002 | inside |
| E7 | Draining places of the intermediate bed per collecting venule of the deep bed; share of the collecting venules with one within 60 um | 1.53 (An 2020); 0.85 to 0.97 | 1.56 ± 0.23; 0.87 ± 0.11 | inside |
| E8 | Order of the deep bed: cos^2 of its capillaries to the direction of the nearest foot of a collecting venule, 15 to 50 / 50 to 100 / 100 to 150 / 150 to 250 um from it | above 0.5 (vortices: Xu 2019; no number) | 0.67 / 0.64 / 0.63 / 0.62 | inside |
| H6 | Two vessels of one bed that cross at one depth without a junction, per 3 mm field (the three beds together) | 0; at most 10 | 4.5 (0 to 10 by eye); 8, 12, 4, 8 in four more eyes | inside in the mean; one eye over |
| H7 | Capillaries of two different beds with lumens through each other, per 3 mm field: superficial with intermediate / intermediate with deep / superficial with deep | 0 | 8.9 (2 to 16) / 0 / 0; all within 0.5 mm of the centre | **outside** for the first (10, risk 8) |
| H8 | A capillary of a bed and a vessel between beds with lumens through each other, per 3 mm field, by bed | 0 | 16.8 / 33.2 / 24.9 | **outside**, as in every design before |
| H9 | In the field proper: blind ends of vessels that are not drawn; parts without a drawn vessel; vessels on no way from a drawn artery to a drawn vein; parts joined to arteries only or to veins only | 0 each | 0 each, in sixteen 3 mm fields and one 6 mm field | inside. Also an invariant (test 43) |
| L1 | Direction of the capillaries to the way from the nearest drawn artery to the nearest drawn vein (cos^2; pieces between such a pair, both within 0.3 mm), by bed | above 0.5 in the superficial bed (capillaries run from arteriole to venule: Balaratnasingam 2018, An 2020; no number) | 0.66 / 0.55 / 0.51 | inside |
| L2 | Rows: for neighbours side by side 20 to 60 um apart, the mean of cos 2(difference of their directions), by bed | positive in the superficial bed; no number | 0.087 / -0.018 / 0.066 | inside: weakly positive |
| L3 | Length of the vessel that runs straight on through junctions (150 degrees or more) on which a random place lies, by bed | no number; reported | 193 ± 15 / 215 ± 12 / 237 ± 12 um | no target |
| M1 | The intermediate bed inside the thickness that the layer model gives it (2.2), 1.5 mm and more from the centre: share of its length with the centre outside; with the lumen reaching outside | 0; 0 | 0; 0.003 (0 to 0.008) | inside |
| M2 | Inclination of the capillaries to the plane, mean, by bed, in the ring 0.5 to 1.4 mm | the intermediate bed the most three-dimensional (Chan 2012, An 2020; no number) | 22.1 / 17.1 / 4.2 degrees (at 2 mm nasal 16.0 / 13.7 / 3.6) | **near**: twice the inclination of the design before, and not the steepest of the three |
| M3 | Loops of the intermediate bed at 2 mm nasal: share of the window in closed loops for both levels projected; for either level alone | "few closed loops within the plane" (Chan 2012, An 2020; no number); reported | 0.96; 0.002 and 0.001 | no target: closed in projection, open level by level |
| N1 | Cost of one field on an idle machine: 3 mm; 6 mm | at most 20 s and 1 GB; at most 60 s and 2 GB | 10.4 to 11.1 s, 0.37 to 0.46 GB; 25.1 s, 0.68 GB (four cores at a load of 4.5); at a load of 7 to 9: 9.5 to 23.3 s and 21.6 to 59.5 s | inside at that load, with nothing to spare on a fuller machine. A bound of a test at three times the requirement (53) |
""",
        """### 7.2 What the drawn table moves

The table of 7.1 was measured with every row of the node table drawn. The rows below are the
ones that the drawn table of section 4 moves, and four new ones. **Every number in this
table was measured on the snapshot of the bed generator, not on its second version, which is
the pattern of this specification**: six eyes (6001 to 6004, 6103, 6104), 3 mm at the fovea,
the prototype of the design with its builder's bed parameters where not said otherwise, by
one independent measurer; "every row drawn" is the same generator on the same eyes with
version 2's rule. Work package M moves the rule onto the pattern, and work package I measures
this table again there. "Declared miss" is the measurer's word for a row that the rule is
known to miss and that is written into the documentation as a difference from real eyes.

| # | Quantity | Target; tolerance | With the drawn table (six eyes, snapshot) | Every row drawn, same eyes | Reading, in the measurer's words |
|---|---|---|---|---|---|
| G1 | 3 mm at the fovea: artery-vein crossings among labelled vessels | 17.2 ± 8.4 marked (ROSE-O: Ma 2021, Hao 2022, doi:10.5281/zenodo.12775880); 10 to 28 | 6.5 ± 3.2 (1 to 9) | 20.0 ± 5.9 | **declared miss** |
| G2 | Same field: crossings between any two vessels of kinds 1 and 2 with lumens of 15 um or more | same; 10 to 28 | not counted apart: between 6.5 (labelled) and 10 ± 3 (any drawn artery with any drawn vein) | 72 ± 10 for any drawn artery with any drawn vein | declared miss with G1 |
| G3 | Labelled arterioles and venules across the 1.2 mm circle | 9 pairs; 7 on OCTA (neither is a count on a circle); reported | 9.5 ± 2.1 and 9.2 ± 1.9 | 14.8 and 13.3 | version 2's declared miss of 14 pairs is gone |
| G4 | Pairs of a drawn artery and a drawn vein whose lumens overlap in space | 0; 0 | 0 in five eyes, 1 in one | the same | the generator's, not the rule's |
| G5 (new) | Segments of the node table of 0.485 mm2 and more inside field and margin that are not in the network over their whole length with place, lumen and type; pieces of stems of 23.5 um of average lumen and more | 0; 0 | 0 of 736 to 941 per 3 mm field, 0 of 3,013 in a 6 mm field; 0 | - | inside. Also tests (67, 68) |
| G6 (new) | Pairs of drawn pieces of one kind that cross | 0; 0 | 0 | - | inside. Also a test (70) |
| G7 (new) | Labelled length in the field | 4.4 mm/mm2 (ROSE-O, for vessels drawn 3 pixels or wider; same citation); reported | 2.79 ± 0.12 | 4.04 | **declared miss** against ROSE-O. (The published statistics of the labels of OCTA-500 give 2.8; that set is a test part, was not opened, and the row does not lean on it.) |
| G8 (new) | Drawn pieces of the superficial slab across the 1.2 mm circle: of 20 um and more; under 20 um | reported: real pictures show 13.7 to 15.5 vessels that stand out in all, 9.6 of them 26 um or wider (a count on pictures of two devices, not on a graph) | 14.2 ± 1.3 and 7.6 | 16.2 and 31.3 | no target |
| E1 | Terminals of the drawn table in the field with no vessel of a bed within reach | 0; 0 | 4 to 8 per 3 mm field | 0 to 8 | the generator's reach |
| E6 | Pathways per mm2: parts thinner than 20 um that leave a vessel of 20 um or more, with something attached; feeding, draining | 9 to 11.6; 10 to 11; tolerance 7 to 13 | not measured by the definition of the row. By the count of the study (thin drawn vessels where they leave a labelled one, ring of 0.5 to 1.4 mm) 6.1 ± 0.9 and 6.0 ± 1.0; stems at their feet 4.8 to 7.6 and 6.1 to 7.1 (three eyes) | 8.3 and 8.7 | **expected miss**: a stem stands for a small tree of twigs |
| F3 | Flow per capillary within 0.75 mm of the fovea; speed of red cells there (capillaries by role) | 19.9 pL/s ± 25 %; 1.0 to 1.6 mm/s | 19.5 ± 3.7 pL/s and 1.02 ± 0.21 mm/s, two eyes of six inside in the speed; with the generator's own entries (5.1) 1.55 and 1.16 mm/s in two eyes | 15.8 and 0.86 (one eye inside) | open with the entries of a stem (4) |
| F4, F5 | Unevenness of the speed by bed; share of the length below a tenth of the mean speed | at most 0.90 / 0.90 / 0.95; at most 6 % | 1.35 / 1.20 / 1.20; 11.9 / 11.4 / 10.6 % | 1.33 / 1.16 / 1.09; 12.7 / 10.8 / 9.8 % | not moved by the rule and met by neither |
| F6 | Speed in bed 3 over that in beds 1 and 2 | 0.7 ± 0.15 | 1.14 ± 0.14; with the generator's own entries 1.04 and 1.16 in two eyes | 0.64 | **out**; why the deep bed then runs as fast as the two above is not known |
| F7 | Pressure that the solve needs at the arterial roots beside that of the tree; share of arterial roots whose tree pressure lies below the solved one | reported | 66.4 mmHg where the tree has 48.9: 17.5 ± 11.3 more; 0.79 of the roots; the highest root 163. With the generator's own entries 35.4 and 18.0 more in two eyes | 24.8 ± 15.8 more; 0.61; 476 | no target |
| F8 | Venous roots that give blood to the beds | 0; at most 1 % | 0.5 % | 4.2 % | inside |
| J1 (test 50) | Two fields of one eye: pieces and lumens that differ in field and margin | 0; 0 | 0 and 0 in eyes 6001, 6103 and 6101, three or four fields each; flow not compared. With half the halo 65 and 108 pieces of the margin differ | with half the halo 28 and 30 | inside |
| H1, H2, H3 to H5, I1 to I4 | as in 7.1 | | not measured in the study | | |

Beside the targets of the graph, the validation of an instrument model carries the picture
rows that a change of section 4 is held to, each by itself and by one code for real and
rendered pictures: the share of a slab inside closed loops, the share of the line in links
and the largest piece, all three at equal length of line; the alignment between strands;
and the straight vessels to the fovea on the circles of 1.0 and 1.2 mm. Their values with
and without the drawn table are in section 4 ("Why, in numbers"). They are rows of pictures
made through an instrument model, which is not part of this specification; they are no
targets of a network, and there is no sum of them.

### 7.3 Targets that the third round added

Each was a row of the measurers' table; where the sources give no number, the row is
reported and has no tolerance. "Kind" is the `kind` of the row as a `Target` (1.1):
*measured* in the source that it names, *unsourced* (a value or a direction for real eyes
that no source gives as a number), or *required* of any network, which is no measurement of
an eye and is not printed as one. Work package L gives each row but N1 a measuring function
and puts it into `TARGETS`, with G5 to G8 of 7.2; N1 is a requirement on the cost of a build
and a test (53), and is no entry of `TARGETS`.

| # | Quantity, and how it is measured on the graph | Target; tolerance | Kind | Measured | Reading |
|---|---|---|---|---|---|
| A8 | Spread between eyes of the length per area of a bed (SD over mean), beds 1 to 3; their sum | 0.10 in vivo (Pinhas 2014, 16 eyes); no tolerance | measured | 0.11 / 0.06 / 0.09; 0.08 | inside |
| A9 | Capillary length of the intermediate bed over that of the superficial bed, in the ring 0.5 to 1.4 mm | 0.88 (Chan 2012, at 2 mm); reported | measured | 1.03 (26.3 against 25.6 mm/mm2) | no tolerance; the intermediate bed is longer than the superficial one in the ring |
| A10 | Enclosed loops under 100 um2 between centrelines, per mm2 (bed 1 with the drawn vessels / bed 2 / bed 3) | 0 | required | 71 ± 21 / 7.6 ± 4.5 / 10.1 ± 2.3 | **outside** for bed 1: the sheet passes under drawn vessels, whose centrelines close slivers with it in projection |
| B4 | Direction of the superficial capillaries to the radius from the foveal centre (cos^2; 0.5 without order): 30 to 300 um outside the edge of the zone; in bands 10 to 30 / 30 to 60 / 60 to 100 / 100 to 150 um behind the ring | below 0.5; about 0.4 in the bands. Both from hand tracings as two builders measured them, each with his own code (0.30, and 0.39 to 0.46, on regions 1 to 30 of Giarratano's set; 0.40 and 0.41 within 60 um of the border); not repeated by the measurers | measured (on the tracings named, by the builders; unverified) | 0.45 ± 0.03; 0.43 / 0.42 / 0.39 / 0.42 | inside: no spokes and no second ring |
| D7 | Area of the zone of the graph over that of the declared outline | 1 (the declared outline is the label of the zone); reported | required | 1.008 ± 0.002 | inside |
| E7 | Draining places of the intermediate bed per collecting venule of the deep bed; share of the collecting venules with one within 60 um (both by the measurers' reading: 5.1) | 1.53 (An 2020); 0.85 to 0.97 | measured | 1.56 ± 0.23; 0.87 ± 0.11 | inside |
| E8 | Order of the deep bed: cos^2 of its capillaries to the direction of the nearest foot of a collecting venule, 15 to 50 / 50 to 100 / 100 to 150 / 150 to 250 um from it | above 0.5 (vortices: Xu 2019; no number) | unsourced | 0.67 / 0.64 / 0.63 / 0.62 | inside |
| H6 | Two vessels of one bed that cross at one depth without a junction, per 3 mm field (the three beds together) | 0; at most 10 | required | 4.5 (0 to 10 by eye); 8, 12, 4, 8 in four more eyes | inside in the mean; one eye over |
| H7 | Capillaries of two different beds with lumens through each other, per 3 mm field: superficial with intermediate / intermediate with deep / superficial with deep | 0 | required | 8.9 (2 to 16) / 0 / 0; all within 0.5 mm of the centre | **outside** for the first (10, risk 8) |
| H8 | A capillary of a bed and a vessel between beds with lumens through each other, per 3 mm field, by bed | 0 | required | 16.8 / 33.2 / 24.9 | **outside**, as in every design before |
| H9 | In the field proper: blind ends of vessels that are not drawn; parts without a drawn vessel; vessels on no way from a drawn artery to a drawn vein; parts joined to arteries only or to veins only | 0 each | required | 0 each, in sixteen 3 mm fields and one 6 mm field | inside. Also an invariant (test 43) |
| L1 | Direction of the capillaries to the way from the nearest drawn artery to the nearest drawn vein (cos^2; pieces between such a pair, both within 0.3 mm), by bed | above 0.5 in the superficial bed (capillaries run from arteriole to venule: Balaratnasingam 2018, An 2020; no number) | unsourced | 0.66 / 0.55 / 0.51 | inside |
| L2 | Rows: for neighbours side by side 20 to 60 um apart, the mean of cos 2(difference of their directions), by bed | positive in the superficial bed; no number | unsourced | 0.087 / -0.018 / 0.066 | inside: weakly positive |
| L3 | Length of the vessel that runs straight on through junctions (150 degrees or more) on which a random place lies, by bed | no number; reported | unsourced | 193 ± 15 / 215 ± 12 / 237 ± 12 um | no target |
| M1 | The intermediate bed inside the thickness that the layer model gives it (2.2), 1.5 mm and more from the centre: share of its length with the centre outside; with the lumen reaching outside | 0; 0 | required | 0; 0.003 (0 to 0.008) | inside |
| M2 | Inclination of the capillaries to the plane, mean, by bed, in the ring 0.5 to 1.4 mm | the intermediate bed the most three-dimensional (Chan 2012, An 2020; no number) | unsourced | 22.1 / 17.1 / 4.2 degrees (at 2 mm nasal 16.0 / 13.7 / 3.6) | **near**: twice the inclination of the design before, and not the steepest of the three |
| M3 | Loops of the intermediate bed at 2 mm nasal: share of the window in closed loops for both levels projected; for either level alone | "few closed loops within the plane" (Chan 2012, An 2020; no number); reported | unsourced | 0.96; 0.002 and 0.001 | no target: closed in projection, open level by level |
| N1 | Cost of one field on an idle machine: 3 mm; 6 mm | at most 20 s and 1 GB; at most 60 s and 2 GB | a requirement on the build; no `Target` | 10.4 to 11.1 s, 0.37 to 0.46 GB; 25.1 s, 0.68 GB (four cores at a load of 4.5); at a load of 7 to 9: 9.5 to 23.3 s and 21.6 to 59.5 s | inside at that load, with nothing to spare on a fuller machine. A bound of a test at three times the requirement (53) |
""",
    ),
    (
        """### 7.3 What was not measured for this pattern

A2, C1 to C7, D4, E2, E5, E6, F2, F9, G1 to G3, H2 and K1 (deep bed); every field that does
not lie at the fovea (the disc, the temporal field, a field of 12 mm); the third number of D2
(it needs many eyes). The eyes of the package have not been measured at all: what the table
holds was measured on the prototype's eyes, whose traits and whose draws for pathways,
crossings, courses, waviness and the bed of the nerve fibre layer are others (6.1). The
pattern is the same hash for hash; work package I measures the eyes of the package and puts
the two tables side by side.
""",
        """### 7.4 What was not measured for this pattern

A2, C1 to C7, D4, E2, E5, E6, F2, F9, G1 to G3, H2 and K1 (deep bed); every field that does
not lie at the fovea (the disc, the temporal field, a field of 12 mm); the third number of D2
(it needs many eyes). Nothing at all with the drawn table of section 4: the table of 7.2 is of
the snapshot of the generator, and of it H1 to H5 and I1 to I4 were not measured. The eyes of
the package have not been measured at all: what the tables hold was measured on the
prototype's eyes, whose traits and whose draws for pathways, crossings, courses, waviness
and the bed of the nerve fibre layer are others (6.1). The pattern is the same hash for hash;
work package I measures the eyes of the package, with every row drawn and with the drawn
table, and puts its tables beside these.
""",
    ),
]
for old, new in EDITS:
    count = text.count(old)
    if count != 1:
        raise SystemExit(f"{count} times: {old[:90]!r}")
    text = text.replace(old, new)
path.write_text(text)
print("edits made:", len(EDITS))
