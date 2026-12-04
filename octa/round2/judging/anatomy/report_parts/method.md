## 1. What was measured, on what, and how

**Networks.** One code was applied to every network; a network is a prefix in the exchange format.

| | 3 mm at the fovea, eyes 6001 to 6008 | 6 mm, eye 6001 | window at 2 mm nasal, eight eyes | eyes no designer built (6101 to 6104) | rules |
|---|---|---|---|---|---|
| lobules, sprouts, fitted | the delivered networks | the delivered network | 4 mm fields at (0.5, 0), built by the judge with an unchanged copy of the prototype | 3 mm fields of 6101 to 6104, 6 mm fields of 6101 and 6102, built by the judge | the 3 mm field of eye 6001 built twice in fresh processes (PYTHONHASHSEED 0 and 4242); built with less tissue round it; a 3 mm field about (0.137, -0.291) |
| round 1 units | built by the judge with `design/units/proto` (unchanged copy, margin 0.6 as in its own script) | built by the judge | the same | the same | the same |

The designers' folders were not written to: the judge ran copies (`build/<design>/proto`, checked against the
delivered files by md5 before and after). Every delivered 3 mm and 6 mm network of eye 6001 that the judge
built again came out byte for byte the same (node table, segment table, layer file), so what is measured is
what the prototypes make.

**Code.** Round 1's judge library (`design/judging/anatomy_code`, copied) with new measures in
`code/r2graph.py` (vessels between junctions, junctions and their angles, vessels followed straight through
junctions), `code/r2fields.py` (density in windows, rings and tiles, loops on a raster with a pad so that no
loop is lost at the edge of a window, directions, rows), `code/r2zone.py` (zone, ring, bands), `code/r2deep.py`
(collecting venules, lobules, the intermediate bed against the deep bed), `code/r2wiring.py` (ends, islands,
ways from artery to vein, crossings), `code/r2free.py` (capillary-free zone), `code/flow_solve.py`,
`code/same_tissue.py`. Self-tests on synthetic networks with known answers (`code/selftest_r2.py`,
`code/selftest_flow.py`) pass. No measuring script of a designer was used. On units the code gives what round
1's judge found on other eyes (junctions per mm2 and share of four or more: 502 and 0.50 here, 458 and 0.52
there).

**Definitions.** Capillary: a vessel that is not drawn (not of the node table) with a lumen under 10 um; "by
label" is kind 3. Junction: a node off the drawn vessels with three or more segments. Blind end: a node with
one segment farther than 25 um from the edge of what is saved. "On no way from an artery to a vein": a vessel
between junctions that lies on no simple path from a drawn artery to a drawn vein (biconnected components with
one source and one sink; ends cut by the edge count as open to both, so the count is a lower bound). Crossing
without a junction at one depth: two vessels that cross en face, share no node there, and whose centres are
nearer in depth than the sum of their radii. Collecting venule: a vein-labelled vessel of 10 um or more between
beds that touches the deep bed; feet nearer than 40 um are one. Parafoveal ring: 0.5 to 1.4 mm from the foveal
centre. Window at 2 mm nasal: 1 x 1 mm at (2, 0).

**Flow.** Solved by the judge for the 3 mm field of eye 6001 of each design with the specification's solver
(`design/growth/proto/hemo.py`: in vivo viscosity law, plasma 1.2 cP, haematocrit 0.36 in the beds) and its
boundary conditions (section 5.4): venous roots hold the pressure of the venous tree, every arterial root
receives the demand of the tissue nearest to it, drawn vessels are not in the solve. Two things in that are
this judge's reading and are tested in the table: which tissue is "nearest to a root" (the root nearest in the
plane, on a 20 um grid) and that every arterial root is a source of its own (case B lets the roots of one thin
arterial part share a pressure). Red-cell speed is flow over the lumen less a cell-free layer of 0.9 um.

**What is real and what is a target.** The second column gives a published measurement with its source, or the
target and tolerance of the specification (section 7) where the specification derived one. Nothing in this
report was measured by this judge on real pictures or tracings: the matched measurement of pictures is another
judge's task, and where a designer's tracing number is quoted it is marked as his. No ROSE file was opened.
No rater, human or model, took part in this report. There is no composite score, and no row is a verdict by
itself.
