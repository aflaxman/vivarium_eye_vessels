# Note from the coordinator, 3 December, 13:45 UTC

Two things that the task did not name. The first is mine (from looking at your first sheet); the second is
one agent's work, not verified yet.

## 1. The bed of the nerve fibre layer

On `combined/sheets/look1_lines_eye6001.png` the superficial panel at 3 mm is striped by long straight
parallel capillaries: the bed of the nerve fibre layer, which every round 2 prototype took unchanged from
round 1's "units". The judge measured it at 25 to 26 mm/mm2 at 2 mm nasal against a target of 21.0, with
its capillaries crossing other vessels without joining (its report, first row of the table and the rule
tests: 1 to 57 pieces of that bed differ between two fields in the designs that keep it), and the designers
name it among the things that give every tile away. The specification has a rule for this bed that round 2
did not use: section 3.6 (`beds.radial_bed`, from the prototype "growth", `octa/design/growth/proto`):
sheets that exist only where the layer is thick enough (sheet 0 from a nerve fibre layer of 17.9 um, sheet
1 from 62 um, sheet 2 from 125 um; section 2.2), capillaries of 0.25 to 0.70 mm along the fibre axis that
do not lie side by side, joined to their neighbours, ending before the wall of a drawn vessel at their
depth, by hashes of whole numbers.

For the combined prototype: bring this bed to the specification's rule, so that (a) its length per area is
at the target where the layer is thick and it is absent where the layer is thin (about the fovea and along
the temporal raphe a 3 mm field should hold little of it), (b) it is the same tissue in every field like
the other beds, (c) its capillaries are joined to the superficial bed and lie on a way from an artery to a
vein. Builder: if the three hours do not allow it, say so in what you return and leave it to the colleague
who refines; refiner: it is part of your repairs.

## 2. Measures of the layout of a bed that the instrument does not move (octa/continuity/model/log.md, entry 13:15)

The model experiments on why real beds look open found that the looks of a capillary and the law of one look
explain half to three quarters of the gap in how bright and how broken the lines are, and that four numbers
stay where they were whatever the instrument does, so they belong to the layout of the bed. AngioVue 3 mm,
superficial slab, real (ROSE-1 training folder, numbers only; Ma et al. 2021) against the medians of
lobules, sprouts and round 1 units under the best instrument model:

| measure (`octa/continuity/real/code/cont_measures.py`, `measure_bed`) | real | the designs |
|---|---|---|
| alignment between strands in blocks of 300 um (1 = all parallel) | 0.187 | -0.12 to -0.15 |
| share of the dark ground in closed cells, read at the cut that leaves 15 mm/mm2 of line | 0.089 | 0.26 to 0.30 |
| share of the line length in links (short pieces between two junctions) at 14 mm/mm2 | 0.31 | 0.39 to 0.46 |
| largest connected piece over all line at 15 mm/mm2 | 0.11 | 0.13 to 0.27 |

Triton (real: OCTAGON): closed share at 15 mm/mm2 0.158 against 0.30 to 0.35; links 0.31 against 0.40 to
0.42. In words: at equal length of visible line a real superficial bed is made of longer strands that run
side by side, with fewer short pieces across that close a cell. That is requirement B8 of your task with
numbers behind it. The measures read pictures, so compare like with like: render the combined prototype and
sprouts as delivered through the same renderer and form (`octa/round3/render_v1`, form "all"), read the
measures at equal length of line as the experiment does (`octa/continuity/model/code/quick_table.py`,
`shares.py` show how), and look at the direction of the change before its size.
