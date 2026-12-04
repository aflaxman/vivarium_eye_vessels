# The design "branches": few trunks, each with many short branches

Macula study, 3 December 2026. Written by one agent (an AI model). Every judgement of a picture in this
document is that model's look at a sheet, no clinician's and no grader's. The prototype is in `proto/`
(how to build: `proto/README.txt`), what was tried and in which order in `log.md`, the harness's tables in
`table.md`, the pictures in `sheets/`, the networks of eyes 6001 to 6004 in `networks/`. All paths are under
`octa/macula/branches/`. "As specified" below is the bed generator of the study (`octa/macula/bed_proto_snapshot`)
with every row of the node table drawn, as section 4 of the capillary specification has it.

## 0. In short

**What the network holds between capillary and arteriole near the macula.** The two trees of the node table
down to the calibre a fundus photograph shows (a flow of 0.485 mm2 of tissue: 23.5 um in an eye of average
calibre), course and lumen untouched. In place of the thinner rows every kept vessel carries short side
branches fixed in the tissue: 9 to 10 arterial and 9 to 10 venous ends per mm2 of macula on a lattice whose
cells alternate between the two kinds; each end joined by the shortest line to the kept vessel of its kind or
to a branch that already stands nearer to it; the line bent by waves of the tissue; at most 18 um where it leaves
(the third order of histology) down to 10.6 um at its end, 0.2 mm long from its last fork (median), none longer than
0.8 mm. The beds hang on the last stretch of every branch as they hung on the tips of the node table. A branch
carries the blood of the tissue that is nearer to its ends than to any other end; the kept vessel carries the
sum. So the network has few trunks, each with many short branches, and no long thin vessel.

**What that mends** (the harness; six eyes, AngioVue, form VL; as specified -> the design, mean of the six eyes,
with the mean and SD of the difference eye by eye; real beside):

| | real | as specified | branches | difference eye by eye | lower in |
|---|---|---|---|---|---|
| spokes on the 1.2 mm circle | 4.0 +- 2.0 | 12.8 | 8.3 | -4.6 (SD 1.6) | 6 of 6 eyes |
| spokes on the 1.0 mm circle | 2.7 +- 1.9 | 9.8 | 5.4 | -4.4 (1.5) | 6 of 6 |
| straight radial lines on the 1.2 mm circle (the verification's counter) | 2.1 +- 1.6 | 9.1 | 5.8 | -3.3 (3.0) | 5 of 6 |
| closed share at the cut that leaves 15 mm/mm2 of line | 0.089 (0.035) | 0.291 | 0.238 | -0.054 (0.027) | 6 of 6 |
| bright lines at 0.6 of the plateau on the 1.2 mm circle | 14.9 +- 2.8 | 26.1 | 21.8 | -4.3 (2.0) | 6 of 6 |

In eye 6001 (two acquisitions, both devices): spokes on the four circles 1.0 / 2.0 / 4.5 / 7.5 on the AngioVue
(real 0.8 / 1.7 / 2.7 / 4.0; as specified 2.5 / 2.5 / 7 / 14) and 0.5 / 0.5 / 3 / 7 on Triton (0.8 / 2.2 / 3.2 / 3.6;
4.5 / 4.5 / 9 / 12). Branching: 5.7 drawn side branches per mm of a supplying arteriole where the node table has
3.2; 5.8 forks with a drawn branch and 12.0 of any kind per 1.2 mm (3.9 and 9.0; Yu 2010: about 10). Labels in six eyes: 3.2 to 3.6 mm/mm2 of arteriole and venule (3.7 to 4.2 as specified; 4.4 in ROSE-O, 2.8 in
OCTA-500); 72 to 101 bifurcations among them (31 to 45 as specified; 80.5 +- 18.5 marked in ROSE-O); but 6 to 14
artery-vein crossings where the network as specified has 11 to 28 and graders marked 17.2 +- 8.4 (10 to 28
wanted: four eyes of six inside, all six as specified). Flow:
the judge's solve needs 58.0 mmHg at the kept arteries where they have 49.4 (as specified 64.0 where 46.1), no
venous root gives blood (F8 0.000; 0.032), red cells near the fovea run at 0.97 mm/s (0.88; wanted 1.0 to 1.6).

**What the nerve fibre bed hides.** The generator's bed of the nerve fibre layer (not this design's) closes the
picture as much again. Drawn without it (a probe of the drawing: every vessel still carries its blood), eye
6001 on the AngioVue: 0.223 as specified, 0.160 with the branches; the probe that took the thin drawn vessels
out altogether had 0.159, with a bright end too short and bright lines in too many pieces, which the branches
do not have (6.9 mm/mm2 of line at 0.5 W, largest piece 0.151; real 7.6 and 0.110; that probe 5.6 and 0.065). On
Triton: 0.279, 0.236; that probe 0.176; real 0.158.

**What it does not mend.** The vessels that stand out from the local bed (21.8 on the 1.2 mm circle in six
eyes, 23.3 as specified, 13.7 real); the share of the bright line in links (0.42; 0.44; 0.31) and its largest
piece (0.24; 0.20; 0.11); the alignment of the bed's strands (-0.22; -0.19; +0.19); the spokes that the kept
vessels themselves are (8.3 on the outer circle against 4.0); and of the flow rows F4, F5 (as uneven as
before), F7 (still 9 mmHg short) and F6, which leaves its tolerance (0.92; 0.68 as specified).

**What it costs.** Artery-vein crossings among labelled vessels (above). The kept vessels of the macula carry
other blood than the node table says, with the node table's lumens: a kept arterial row of a 3 mm field 1.24 to 1.66 times its flow (medians of six eyes), of a 6 mm
field 1.09 to 1.12 times; the arterial tree then has 1.0 to 1.5 mmHg less where the branches leave it, the
venous tree 0.4 to 2.0 mmHg more. A kept vessel ends where the fundus photograph stops showing it, where a
real one thins into the fovea. And the superficial bed of the generator grows where the thin vessels were and
from the places the branches give it: with its length target taken back from 26.9 to 25.3 mm/mm2 the slab of
eye 6001 holds 39.3 mm/mm2 of capillary where it held 39.6, but in the five other eyes 0.9 to 2.1 mm/mm2 more
than as specified (30.3 to 35.0 against 28.4 to 34.1): the coordinator's note 5 is kept in the eye the design
was set on and not in the others (section 3.4).

**The rules.** The same tissue in two fields: 0 differing pieces in a field proper in ten comparisons of fields
of three eyes (concentric 3 in 6 mm, shifted, odd centre; a process and a hash seed each; two of the eyes not
tuned on). Over field and margin 0 as well, but for four pieces of the generator's nerve fibre bed at the outer
edge of one margin of eye 6101, which the generator as specified does not show there (section 3.2; cause not
found). Hashes of lattice cells only. No vessel crosses a vessel of its kind (0 of 100,000 pieces per eye,
six eyes). Nothing is taken from a solve. The reach is argued and shown in one test (a change of the tissue 2
mm away changes nothing), not proven. A 3 mm field takes 21 to 39 s on the loaded machine (16 s without the
design). The fundus picture of an eye does not change: all 25,389 to 26,261 rows of 23.5 um and more are in the
plan of the eye with the node table's place and lumen to the last bit, and in the four networks delivered every
piece of role 0 lies on such a row.

## 1. The rule, step by step

Everything below is done once per eye (`branches.branch_plan(seed)`), from the node table of the eye, the tissue
sites of its growth state with their demand (`state["pts"]`, `state["mesh"]["weight"]`: what the specification
calls `site_demand`) and the traits of the eye. No field of view enters it. The node table is read and not
changed.

**1. The cut.** A row of the node table is *kept* when its `flow` is 0.485 mm2 of tissue or more, and when it is a
root. 0.485 is the anchor `twig` of the engine's law of calibre (`geometry.GEOMETRY_PARAMS["twig"]`): "the thinnest
twig that a fundus photograph shows", 23.5 um in an eye of average calibre. The cut is on flow, as the cut of
section 4 is, so that it means the same vessels in an eye of thin and of wide calibres. Flow never grows towards
the tips, so the kept rows are the two trees from the disc down to that calibre, whole. They keep x, y, radius
and kind of the node table to the last bit. The other rows are not drawn. (Beyond 7.5 mm from the fovea the
prototype lays no ends and keeps every row there, with the rows that lead to them: item 2 and section 8.)

**2. The ends.** A square lattice of pitch 0.195 mm at absolute coordinates (fovea at the origin). The cell
(i, j) holds one end at its centre displaced by up to 0.30 pitches (radius and angle: two hashes of (eye, i, j)).
It is an arterial end when i + j is even and a venous end otherwise: arterial and venous ends alternate like the
feeding and draining cells of section 5.1 of the specification. A cell has an end when
- it lies within 7.5 mm of the fovea and inside the tissue mesh (nearer to a tissue site than 0.75 of that
  site's distance to its neighbour, plus 20 um);
- it lies at least 50 um outside the outline that the growth of the eye kept free of vessels (the planned
  avascular zone, `layers._engine_outline`; the ring of the bed generator lies inside 0.93 of it);
- it is at least 50 um from the nearest kept vessel of its kind and at least 60 um from the nearest kept vessel
  of the other kind (a kept vessel is known by points every 12 um along its rows).

**3. The branches.** For each kind by itself. The ends are sorted into bands of 0.11 mm by their distance from
the kept vessels of their kind. Band by band, from the kept vessels outward, every end of the band is joined by
a straight line to a point of *what stands before its band*: the kept vessels of its kind and the branches of
the bands before it, without the last 50 um of each branch (so the end of a branch stays an end, and what joins
a branch makes a fork).
- First choice: the nearest point of a kept vessel; or the nearest point of a standing branch, when the distance
  to it plus 0.6 times the way from there along the branch back to the kept vessel is less than the distance to
  the kept vessel.
- A line is refused when it passes within 50 um of the planned zone, when beyond its first 25 um it comes
  within 12 um of a vessel of its kind that stands, or when one of its pieces crosses a piece of such a vessel
  (an exact test). The end then takes the other of its two choices; if that is refused too, the cell has no end.
- Two lines of one band that come within 12 um of each other beyond their first 25 um, or cross: the end with
  the lower hashed priority has no branch.
The line to the nearest point of a set meets the set nowhere else, and two such lines do not cross; so the
branches leave at wide angles (a right angle where the nearest point lies inside a vessel), are as short as
they can be, and no vessel crosses a vessel of its kind before the test is even asked. Ends of one band do not
see each other, and nothing in a band depends on the order in which its ends are taken: where two compete, a
hash of their cells decides. A branch is a chain of nodes at most 10 um apart. Where it leaves a kept row
between the two nodes of the row, the row is cut there into two rows of the same lumen on the same straight
line.

**4. The course.** Every node of a branch is displaced by a smooth field of the tissue (24 hashed plane waves per
component, wavelengths 0.10 to 0.60 mm, SD 12 um per component) times a factor that rises from 0 on the kept
vessels of its kind to 1 at 80 um from them. A fork moves with the branch it is on. Where the displacement makes
two vessels of a kind cross (exact test over all pieces), it is taken back to nothing within 50 um of that
place and in full beyond 250 um, and the test is made again, until no crossing is left.

**5. The blood.** Every tissue site gives its demand to the nearest end of each kind (within 1.0 mm; else to the
nearest kept node, which only happens outside the domain of the ends). A branch carries, at each of its nodes,
what the ends beyond that node take; the kept row carries the sum of what leaves it and what its children carry.
The sum over the roots of the eye is the blood of the eye, as in the node table. Along its last unbranched
stretch (where the beds hang on it, section 3.5) the flow by which a branch is sized falls in a straight line to
0.30 of what the stretch takes in.

**6. The lumens.** A kept row has the lumen of the node table. A branch piece has the lumen that the engine's
own law of calibre gives its flow (`geometry.diameter_um`, with the two calibre traits of the eye), the flow
being held between 0.104 (a tip row of the node table: 10.6 um in an eye of average calibre) and 0.29 (18 um:
the third order of histology), and it is never wider than the piece it leaves.

**7. The units of the bed generator.** Every end of a branch is a *unit* of the bed generator, with the blood it
takes; its *twig* is its last unbranched stretch. Which beds a unit feeds or drains is drawn by a hash of its
cell with the shares of `plan.py` (an arterial unit dives straight to the intermediate bed in 21 % of the cells;
venous units by the table of An 2020 and Cabral 2022), followed by `plan.py`'s rule that a venule with no
deep-draining venule within 0.45 mm drains the deep bed too (asked in the order of the names of the cells) and
by its placing of the collecting venules. From there on the bed generator does what it did with the tips of the
node table (section 3.5).

**8. In the written network** the kept rows are pieces of role 0 ("drawn vessel"), the branches pieces of a role
of their own, "branch arteriole or venule" (kind 1 or 2, bed 1), which the description lists under `tree_roles`.
Depth and the order at crossings of an artery and a vein are the bed generator's for every drawn piece (section
3.4 of the specification): a branch is a thin drawn vessel at the top of the ganglion cell layer, an arterial one
in front of a venous one.

## 2. The parameters

`branches.PARAMS`. "Chosen" means: set by me in this study, with what it was set by; no parameter was fitted to
a picture row.

| name | value | what it is | source |
|---|---|---|---|
| `cut_flow` | 0.485 mm2 | rows of the node table with less flow are not drawn | the engine: `geometry.GEOMETRY_PARAMS["twig"]`, the thinnest twig that a fundus photograph shows (23.5 um in an eye of average calibre); given by the task |
| `pitch` | 0.195 mm | lattice of ends | chosen so that 9 to 10 ends of each kind per mm2 are left at the fovea (An 2020, Cabral 2022: 9 to 11.6 feeding and 10 to 11 draining pathways per mm2; the node table of eye 6001 has 9.7 and 9.4 tips per mm2); 0.224 mm left 7.4 and 7.1 |
| `jitter` | 0.30 pitches | displacement of an end in its cell | chosen (section 5.1 of the specification uses 0.2 for its places and names the lattice that is left as its risk 20; not measured here) |
| `least` | 0.05 mm | no end nearer to a kept vessel of its kind | chosen: a branch shorter than this is no branch |
| `other_clear` | 0.06 mm | no end nearer to a kept vessel of the other kind | chosen: about three times the capillary-free zone beside an artery (the trait `free_zone_um`, 21 um in eye 6001) |
| `zone_margin` | 0.05 mm | no end and no branch nearer to the planned avascular zone | chosen: the ring of the bed generator lies inside 0.93 of that outline |
| `domain` | 7.5 mm | ends are laid within this distance of the fovea | a limit of the prototype, no part of the rule: a 6 mm field with margin and halo reaches 6.2 mm |
| `band` | 0.11 mm | width of a band of distance | half a pitch and a little more: two ends of one kind are seldom in one band and near each other |
| `detour` | 0.6 | share of the way along a branch that counts against joining it | chosen; 0.6, 0.8 and 1.0 give 4.76, 4.92 and 4.98 mm/mm2 of branch in the ring of eye 6001 and the same classes of lumen: it matters little |
| `stub` | 0.05 mm | nothing leaves the last stretch of a branch | chosen: without it an end that lies ahead of a branch joins the end of the branch and chains of three to six ends without a fork come out (draft 1 in log.md) |
| `piece` | 0.010 mm | longest piece of a branch | under the 12 um into which the bed generator cuts drawn rows |
| `apart`, `fork_free` | 0.012, 0.025 mm | a branch is refused within 12 um of a vessel of its kind beyond its first 25 um | chosen: wider than a piece, so that two pieces that cross are always within it; it also refuses forks narrower than about 30 degrees |
| `wave_um` | 12 um | SD of the displacement, per component | chosen by look: 14 um at 0.12 to 0.35 mm snaked visibly (round 1) |
| `wave_lengths` | 0.10 to 0.60 mm | wavelengths of the displacement | chosen by look (round 2); the verification's counter calls a line straight when it stays within 3 um rms of a line over 150 um |
| `wave_rise` | 0.08 mm | the displacement sets in over this distance from the kept vessels of the kind | chosen: a kept vessel is not displaced, and a branch leaves it where the rule put it |
| `wave_flat` | 0.20 mm | scale over which the displacement is taken back around a crossing it would make | chosen |
| `site_reach` | 1.0 mm | a site farther than this from every end gives its demand to the nearest kept node | only acts outside the domain |
| `tip_share` | 0.30 | share of its flow that sizes a branch at its end | chosen: the bed generator hangs the superficial bed on places along the last 0.3 mm of a twig and the two deeper beds on its tip |
| `stem_flow` | 0.29 mm2 | the lumen of a branch is that of no more flow | 18 um: the third order of histology where it leaves the large vessels (An 2020: 17.9 +- 4.2 um arterial, 18.8 um venous) |
| `floor_flow` | 0.104 mm2 | and that of no less flow | 10.6 um: a tip row of the node table (three tissue sites of the macula); the second order of histology (10.9 and 12.1 um). The first order (8.4 and 9.8 um) is not drawn (round 3 and section 3.5) |
| `sample` | 0.012 mm | points by which a kept vessel is known | the piece length of the bed generator |
| hashes | streams 52001 to 52006 | end, priority, feed, drain, vortex, wave | `hashing.py` of the bed generator (splitmix64 of whole-number names); no generator with state |
| `beds.PARAMS["length"]["svp"]` | 25.3 mm/mm2 (26.9 in the bed generator) | length target of the superficial bed | so that the capillary length of the slab of eye 6001 is no higher than the design found it; it does not hold the other eyes (section 3.4) |

## 3. What the experiments say

Eye 6001 unless said; "as specified" is the bed generator with every row of the node table drawn. A picture
cell of eye 6001 is the mean of two acquisitions; by the harness less than twice the SD of one acquisition
between two columns is nothing (three times for one acquisition). The full tables are in `table.md`.

### 3.1 Where the node table is cut, and what the kept part carries

**The cut.** At a flow of 0.485 mm2 of tissue: 23.5 um in an eye of average calibre, 22.5 um in eye 6001 (calibre
trait 0.956). In six eyes 25,389 to 26,261 rows of the node table are of 23.5 um and more; every one of them is
in the plan with the x, y, radius and kind of the node table to the last bit; the 1,420 to 1,477 points at which
branches cut kept rows lie on the rows (largest distance 9e-16 mm) with the rows' lumen
(`work/code/check_plan.py`). In the written networks of eyes 6001 to 6004 every piece of role 0 lies on such a
row (largest distance 3e-16 mm) with its radius, and every such row inside what is saved is covered over its
whole length (`work/code/check_network.py`). So what a fundus photograph shows of an eye keeps course and lumen. In the 3 mm
field of eye 6001 the cut leaves 0.97 arterial and 0.71 venous mm/mm2 of kept vessel in the ring of 0.5 to 1.4
mm, 10 arteries and 5 veins across the 1.2 mm circle, 4 and 3 across the 1.0 mm circle, 3 and 1 at 0.8 mm,
1 and 1 at 0.6 mm; the tissue of the ring is up to 0.65 mm from a kept artery. A lower cut was not built: the
rows between 15 and 23.5 um are the long straight ones (three quarters of the excess of straight radial lines
lay on drawn vessels under 20 um, by the verification of the thin-twigs experiment).

**The blood of the kept part is not what the node table says.** The eye as a whole carries the same blood (the
roots of the plan carry 570.163 units in both kinds, the node table 570.163). But a branch takes the tissue
that is nearest to its ends, and the thin rows of the node table took tissue up to a millimetre from the kept
vessel they hung on. Six eyes, kept rows inside a field at the fovea (`work/out/six_eyes.md`):

| | 3 mm field | 6 mm field |
|---|---|---|
| flow of a kept arterial row now over its flow in the node table: median of the rows (six eyes) | 1.24 to 1.66 | 1.09 to 1.12 |
| the same, 1 row in 20 above | 2.05 to 2.98 | 1.80 to 2.00 |
| kept arterial rows within 25 % of the node table's flow | 15 to 38 % | 54 to 66 % |
| flow x length of the kept arterial rows, now over node table | 1.25 to 1.47 | 1.01 to 1.12 |
| kept venous rows: median; flow x length | 1.19 to 1.55; 1.25 to 1.49 | 1.05 to 1.12; 1.01 to 1.08 |

The macula's tissue now hangs on the kept vessels of the macula; in the node table a part of it hung on thin
rows that came in from kept vessels farther out. Over the 6 mm field the sum is the node table's within 1 to
12 %. The kept rows keep the lumens of the node table, so within an eye the lumen is no longer a function of
flow and kind alone on the kept rows of the macula.

**The pressure.** By Poiseuille along the kept rows with the judge's law (62 mmHg at the arterial roots of the
eye, 18 mmHg at the venous, haematocrit 0.42), weighted by the blood of the branches, in the 3 mm field:

| eye | arterial tree where the branches leave it: flows of the node table / flows now (mmHg) | largest fall at one branch | venous tree where the branches enter it: node table / now | largest rise |
|---|---|---|---|---|
| 6001 | 49.3 / 47.8 | 3.0 | 25.4 / 26.5 | 3.7 |
| 6002 | 50.5 / 49.5 | 3.1 | 27.0 / 28.2 | 2.4 |
| 6003 | 47.2 / 45.9 | 3.2 | 30.6 / 32.6 | 5.0 |
| 6004 | 50.5 / 49.1 | 4.5 | 25.5 / 26.3 | 2.9 |
| 6101 | 53.1 / 52.0 | 1.9 | 21.6 / 22.0 | 1.2 |
| 6102 | 49.5 / 48.2 | 3.1 | 22.5 / 23.3 | 2.6 |

So the kept trees leave 1.5 to 3.3 mmHg less between artery and vein where the branches hang (eye 6001: 23.9
with the flows of the node table, 21.3 now). The harness's row "pressure the arterial tree has there" (49.4
mmHg in eye 6001) is computed by the judge with the flows of the node table; with the flows the kept rows
carry now it is 47.8.

### 3.2 How the branches are placed so that two fields agree and none crosses a vessel of its kind

**Two fields.** The plan is made for the eye, not for a field; a field reads it. Tested with the harness's rule
test (each field built in a process of its own with another hash seed; the judge's `same_tissue.compare`):

| eye | fields | pieces of the smaller field proper | differing pieces in a field proper (all comparisons) | over field and margin |
|---|---|---|---|---|
| 6001 | 3 mm at the fovea, 4 mm about (0.5, 0), 3 mm about (0.137, -0.291); hash seeds 0, 4242, 11 | 96,050 | 0 | 0 |
| 6001 | 3 mm at the fovea in 6 mm at the fovea (hash seed 77) | 96,050 | 0 | 0 of 155,912 |
| 6101 (not tuned on) | the three fields | 77,655 | 0 | 4, all of the bed of the nerve fibre layer (below) |
| 6102 (not tuned on) | the three fields | 88,873 | 0 | 0 |

The four pieces of eye 6101: capillaries of the generator's bed of the nerve fibre layer that the 3 mm field at
the fovea holds within 28 um of the outer edge of its margin and the two other fields do not hold; no kept
vessel, no branch and no piece of the three beds differs. The bed generator as specified, put to the same
test here, has none in eyes 6101 and 6102 (`work/out/specrules_*.json`). Its README names the fault ("the bed of
the nerve fibre layer is round 1's and is not the same tissue in every saved margin": its capillaries are
thinned among the candidates of the built box and exist only if both ends find something to hang on). Whether
the design sets that fault off in this eye or adds to it I did not find out: the plan itself is the same in
every field, and the generator's own test with a smaller box reports 0 in every network built here. The likely
way, not verified: a capillary of that bed is up to 0.7 mm long and is only made when both its ends find a
vessel of the superficial bed to hang on; one that lies at the outer edge of the margin has an end in the halo,
where the superficial bed is built and not held to be the same in every field.

**Hashes only.** Every random number of the design is `hashing.hash01(key of the eye, stream, i, j, ...)` of the
whole numbers (i, j) of a lattice cell, or a wave of `hashing.Noise` (hashed plane waves); the tip of a kept
vessel that got no branch is named by its row of the node table. No `numpy.random` generator, no set or
dictionary is iterated for a result; where a spatial search returns pairs in no fixed order they are sorted
before sums are made, or only used as a set. Three processes with three hash seeds gave the same pieces.

**No rule that depends on an order or on a box.** Bands are an order that the tissue gives (distance from the
kept vessels); within a band the ends do not see each other and a clash is settled by hashed priority. The one
exception is inherited: the rule of `plan.py` that makes a venule drain the deep bed when no deep-draining
venule is within 0.45 mm asks the venules one after the other (there in the order of the node table, here in
the order of the names of their cells). The box of a field never enters: the plan covers the eye.

**Reach.** Not bounded by a proof. The argument: an end joins something that is nearer than its own distance
to the kept vessels (at most 0.7 mm in the macula), and that something was laid by ends nearer still, so what
a branch hangs on lies within a few of those distances towards the kept vessel; the refusals act within 12
um, the taking back of the waves within 0.25 mm; the lumen of a branch hangs on the tissue sites that are
nearer to its ends than to any other (within 1.0 mm). The flow label of a kept row hangs on everything below
it, as in section 5.4 of the specification; no place and no lumen hangs on it. The test (`work/code/reach_test.py`):
the plan of eye 6001 made with ends within 7.5 mm of the fovea and with ends within 5.0 mm only (beyond it the
node table stands as it is): the 13,189 rows within 3.0 mm of the fovea (11,119 of branches) are the same to 1
nm and 1e-9 mm of lumen; within 4.0 mm 170 of 25,082 rows have no partner. So what stands 2 mm away changed
nothing, what stands 1 mm away did. Eye 6101: the 14,169 rows within 3.0 mm are the same; within 4.0 mm 112 of 25,573
have no partner.

**Nothing from a solve of one field.** The lumens come from the demand of the tissue sites of the eye, the
places from the lattice; `assemble.make(flow=False)` wrote every network here.

**No crossing within a kind.** By construction (the line to the nearest point), by the refusals, and counted:
0 crossings among about 50,000 arterial and as many venous pieces per eye (49,706 to 50,754) (all branch pieces and kept rows
within 8.5 mm of the fovea, exact test of every pair of pieces that come near each other), in six eyes. The
waves alone would make 3 to 5 crossings per kind and eye; they are taken back at 0 to 8 places per kind and
eye. Of 1,710 to 1,763 cells that ask for an end of a kind, 66 to 90 get none because their line lies beside a
vessel of their kind (4 to 5 %); 108 to 157 are joined by their second choice.

**Cost.** The plan of an eye 3.0 to 6.0 s (once per process); a 3 mm field 21 to 39 s on the loaded machine (the
bed generator alone 16 s), 0.5 GB; a 6 mm field 59 s, 0.7 GB.

### 3.3 The labels

A branch piece of 15 um of average lumen or more (a flow of 0.205 mm2: the cut of section 4, unchanged) is an
arteriole or venule in the labels, like a kept row; the rest of a branch and the beds are not. That is the
first third or so of a branch, from where it leaves the kept vessel: a vessel of 15 to 18 um that hangs on a
wider one. Why a grader would agree is an assumption, not a measurement: the graders of ROSE-O marked what they
saw as a vessel 3 pixels (about 30 um) wide or more, the judging renderer drew a lumen of 12 um 19.5 um wide (the
thin-twigs experiment's statement), and the harness says of this row itself that it is "not one code for both
sides": labels implied by a cut of calibre beside what graders marked.

| eyes 6001 / 6002 / 6003 / 6004 / 6101 / 6102 | published | as specified | branches |
|---|---|---|---|
| length labelled arteriole or venule (mm/mm2) | 4.4 drawn 3 px or wider (ROSE-O); 2.8 "large vessel" (OCTA-500) | 4.18 / 3.95 / 4.09 / 4.19 / 3.69 / 3.74 | 3.64 / 3.37 / 3.36 / 3.34 / 3.18 / 3.18 |
| artery-vein crossings among them | 17.2 +- 8.4 (ROSE-O); tolerance 10 to 28 | 11 / 21 / 19 / 28 / 16 / 13 | 14 / 13 / 6 / 12 / 14 / 8 |
| bifurcations with every branch labelled | 80.5 +- 18.5 marked (ROSE-O) | 45 / 40 / 34 / 40 / 31 / 35 | 101 / 72 / 81 / 84 / 73 / 78 |
| bifurcations with the parent labelled | the same | 108 / 97 / 93 / 95 / 92 / 92 | 131 / 124 / 138 / 127 / 127 / 142 |
| at a cut of 20 um: length; crossings | - | 2.45; 1 / 2.28; 8 / 2.48; 3 / 2.39; 6 / 2.27; 2 / 2.20; 0 | 1.94; 0 / 1.75; 0 / 1.66; 1 / 1.81; 1 / 1.67; 2 / 1.65; 0 |
| twigs below the cut where they leave a labelled vessel, per mm2 of ring: arterial; venous | 9 to 11.6; 10 to 11 (An 2020, Cabral 2022) | 9.1; 9.5 / 7.8; 7.8 / 7.8; 8.7 / 8.4; 7.8 / 7.8; 8.9 / 7.4; 8.6 | 9.5; 10.6 / 8.4; 11.0 / 10.4; 10.8 / 11.0; 9.3 / 10.1; 10.1 / 10.8; 11.4 |

- **Length**: 3.2 to 3.6 mm/mm2, between the two published sets and 0.5 to 0.9 below the network as specified.
  The rows of 15 to 23.5 um of the node table were 2.2 mm/mm2 of the 4.18 of eye 6001; the first stretches of
  the branches (15 to 18 um) give 1.7 in their place.
- **Crossings**: fewer than as specified in five eyes of six (mean 11.2 against 18.0; graders 17.2 +- 8.4), under
  the tolerance in two eyes (6 and 8). The long thin rows crossed each other and the kept vessels of the other
  kind on their way to the fovea; the end of a branch lies no nearer than 60 um to a kept vessel of the other kind, and a branch is
  thick only for its first stretch. This is a loss against the specification's table, and the design does nothing for it.
- **Bifurcations**: with every branch labelled 72 to 101, at the marked number, where the node table has 31 to
  45; with only the parent labelled 124 to 142, above it (92 to 108). The two counts bracket what a grader
  would mark as one.
- **Twigs that leave labelled vessels**: 8.4 to 11.0 arterial and 9.3 to 11.4 venous per mm2, in the measured
  range in most eyes (as specified 7.4 to 9.1 and 7.8 to 9.5).

### 3.4 What the picture shows

**On circles** (0.6 / 0.8 / 1.0 / 1.2 mm; eye 6001, form VL, two acquisitions):

| | AngioVue: real | as specified | branches | Triton: real | as specified | branches |
|---|---|---|---|---|---|---|
| spokes (`spokes.py`) | 0.8 / 1.7 / 2.7 / 4.0 | 2.5 / 2.5 / 7.0 / 14.0 | 1.0 / 2.0 / 4.5 / 7.5 | 0.8 / 2.2 / 3.2 / 3.6 | 4.5 / 4.5 / 9.0 / 12.0 | 0.5 / 0.5 / 3.0 / 7.0 |
| straight radial lines (`mycount.py`) | 0.5 / 0.7 / 1.6 / 2.1 | 2.0 / 2.5 / 4.5 / 7.5 | 0.5 / 1.0 / 4.0 / 5.0 | 0.6 / 1.1 / 2.0 / 2.1 | 1.5 / 3.0 / 6.0 / 8.5 | 0.5 / 0.0 / 3.0 / 6.0 |
| vessels that stand out from the local bed | 5.3 / 10.1 / 12.4 / 13.7 | 4.0 / 7.0 / 11.0 / 19.0 | 4.5 / 13.0 / 13.5 / 24.0 | 4.5 / 8.9 / 11.9 / 15.5 | 7.5 / 11.0 / 15.0 / 24.5 | 3.5 / 13.5 / 13.5 / 22.0 |
| bright lines at 0.5 of the plateau | 9.5 / 15.2 / 18.2 / 20.0 | 9.0 / 22.5 / 29.5 / 44.5 | 7.0 / 18.5 / 24.0 / 35.5 | 5.0 / 10.3 / 15.1 / 19.8 | 11.5 / 24.0 / 28.5 / 48.5 | 8.5 / 19.0 / 26.0 / 40.0 |
| at 0.6 of the plateau | 5.6 / 10.4 / 12.7 / 14.9 | 5.5 / 12.5 / 16.0 / 26.5 | 4.0 / 10.0 / 13.5 / 21.5 | 2.3 / 6.2 / 10.3 / 13.9 | 7.0 / 13.0 / 19.5 / 30.0 | 5.0 / 11.0 / 15.5 / 21.5 |
| on the 1.2 mm circle by apparent width: under 26 um / 26 to 30 / 30 um and more | 4.0 / 5.0 / 4.7 | 11.0 / 6.0 / 2.0 | 13.0 / 7.0 / 4.0 | 5.9 / 4.6 / 5.0 | 16.5 / 5.0 / 3.0 | 14.0 / 5.0 / 3.0 |

The spokes fall on every circle and both devices, on the 1.2 mm circle to about half (14 to 7.5, 12 to 7). On
the three inner circles they are within 1.5 SDs between pictures of the real counts; on the 1.2 mm circle 7 to
7.5 stand where real pictures have 3.6 to 4.0 (SD between pictures 1.6 to 2.0). What is left there is, by the count of the network, mostly the kept vessels themselves: 15 of them
cross that circle in eye 6001, straight and aimed at the fovea as the engine laid them (which crossing the
counter calls a spoke was not checked one by one). The bright lines by the
absolute counter fall by a tenth to a quarter on the two outer circles and stay at 1.8 to 2 times the real
number at half the plateau. The vessels that stand out from the local bed do not fall: 22 to 24 on the 1.2 mm circle
against 13.7 and 15.5, and on the AngioVue more than as specified (24 against 19; SD of one acquisition 2.0).
The classes of apparent width are not the real ones: 13 to 14 thin ones where real pictures have 4 to 6, 3 to
4 of 30 um and more where they have about 5.

**Six eyes, paired** (AngioVue, form VL; the bed generator as specified and the design built for each eye;
two acquisitions for eye 6001, one for the others; `work/out/six_eyes.md` has every eye):

| | real | as specified, mean of six eyes | branches | mean difference eye by eye (SD between eyes) | eyes in which the design is lower |
|---|---|---|---|---|---|
| spokes on the 1.2 mm circle | 4.0 +- 2.0 | 12.8 | 8.3 | -4.6 (1.6) | 6 of 6 |
| spokes on the 1.0 mm circle | 2.7 +- 1.9 | 9.8 | 5.4 | -4.4 (1.5) | 6 of 6 |
| straight radial lines on the 1.2 mm circle | 2.1 +- 1.6 | 9.1 | 5.8 | -3.3 (3.0) | 5 of 6 |
| bright lines at 0.5 of the plateau on the 1.2 mm circle | 20.0 +- 4.1 | 36.1 | 32.6 | -3.5 (3.9) | 5 of 6 |
| at 0.6 of the plateau | 14.9 +- 2.8 | 26.1 | 21.8 | -4.3 (2.0) | 6 of 6 |
| vessels that stand out on the 1.2 mm circle | 13.7 +- 2.9 | 23.3 | 21.8 | -1.5 (4.0) | 4 of 6 |
| on the 0.8 mm circle | 10.1 +- 2.8 | 9.3 | 10.8 | +1.5 (2.5) | 1 of 6 |
| closed share at 15 mm/mm2 | 0.089 (0.035) | 0.291 | 0.238 | -0.054 (0.027) | 6 of 6 |
| links at 14 mm/mm2 | 0.312 (0.026) | 0.438 | 0.420 | -0.018 (0.029) | 4 of 6 |
| largest piece at 15 mm/mm2 | 0.110 (0.042) | 0.201 | 0.237 | +0.036 (0.098) | 2 of 6 |
| alignment between strands | 0.187 (0.105) | -0.191 | -0.220 | -0.029 (0.039) | 5 of 6 |

In every eye the spokes on the two outer circles and the closed share are lower with the design, also in the
two eyes it was not tuned on (6101: 15 -> 10 and 15 -> 11 spokes, 0.326 -> 0.254; 6102: 15 -> 9 and 10 -> 5,
0.285 -> 0.279). The spokes stay at twice the real mean on both circles. The vessels that stand out, the links
and the largest piece do not move by more than they differ between eyes; the alignment is, if anything, a
little further from real.

**In the layout measures** (rows at equal length of line first, as the harness asks; eye 6001, form VL):

| | AngioVue: real | as specified | branches | as specified without the nerve fibre bed | branches without it | as specified without it and without drawn vessels under 15 um | Triton: real | as specified | branches | as specified without the nerve fibre bed | branches without it |
|---|---|---|---|---|---|---|---|---|---|---|---|
| closed share at 15 mm/mm2 | 0.089 (0.035) | 0.288 | 0.228 | 0.223 | 0.160 | 0.159 | 0.158 (0.045) | 0.301 | 0.276 | 0.279 | 0.236 |
| links at 14 mm/mm2 | 0.312 (0.026) | 0.384 | 0.384 | 0.422 | 0.408 | 0.288 | 0.311 (0.029) | 0.390 | 0.368 | 0.426 | 0.396 |
| largest piece at 15 mm/mm2 | 0.110 (0.042) | 0.116 | 0.197 | 0.173 | 0.151 | 0.065 | 0.096 (0.045) | 0.147 | 0.144 | 0.163 | 0.151 |
| alignment between strands | 0.187 (0.105) | -0.201 | -0.176 | -0.165 | -0.203 | -0.177 | 0.094 (0.128) | -0.175 | -0.187 | -0.176 | -0.188 |
| length of line at 0.5 W (mm/mm2) | 7.6 (1.3) | 8.5 | 7.8 | 7.7 | 6.9 | 5.6 | 6.5 (1.3) | 8.7 | 8.1 | 8.0 | 7.1 |
| the cut that leaves 15 mm/mm2 (W) | 0.326 (0.042) | 0.384 | 0.374 | 0.362 | 0.346 | 0.327 | 0.341 (0.025) | 0.396 | 0.385 | 0.374 | 0.360 |
| beading | 0.197 (0.011) | 0.168 | 0.174 | 0.175 | 0.184 | 0.195 | 0.181 (0.008) | 0.150 | 0.156 | 0.155 | 0.164 |
| floor level (W) | 0.141 (0.016) | 0.206 | 0.197 | 0.183 | 0.168 | 0.161 | 0.178 (0.014) | 0.229 | 0.222 | 0.209 | 0.198 |
| rater's closed share | 0.008 (0.006) | 0.211 | 0.080 | 0.120 | 0.032 | 0.011 | 0.018 (0.018) | 0.278 | 0.149 | 0.152 | 0.057 |

- **Closed share at equal length.** The design takes 0.06 off on the AngioVue (2.9 SDs of one acquisition, between
  two means of two) and 0.025 on Triton (1.7 to 2.5 SDs of one acquisition: at the edge of nothing by the
  harness's rule); with trains (form VLB) 0.279 -> 0.199 and
  0.275 -> 0.214. It stays 4 SDs between eyes above the real median on the AngioVue. The bed of the nerve fibre
  layer of the generator (9.0 mm/mm2 in the ring where the specification's own rule gives about 2; not this
  design's) closes as much again: the columns without it are probes of the instrument's drawing, in which every
  vessel of the network still carries its blood. Without that bed the branches stand at 0.160 on the AngioVue,
  where the network as specified stands at 0.223 and the probe that also took the drawn vessels under 15 um out
  stood at 0.159. So on the AngioVue the design gives what leaving the thin vessels out gave, and they carry
  blood; on Triton it gives 0.236 between 0.279 and 0.176. That is 2 SDs between eyes above the real median on
  the AngioVue and 1.7 on Triton.
- **Bright end and largest piece.** The probe without thin vessels lost them (5.6 mm/mm2 at 0.5 W against 7.6
  real; largest piece 0.065 against 0.110): "the bright lines hang together less than real ones and the bright
  end is short" was what the continuity experiment left open. With the branches and without the nerve fibre
  bed: 6.9 mm/mm2 and 0.151 (AngioVue), 7.1 and 0.151 (Triton; real 6.5 and 0.096).
- **Links.** 0.37 to 0.41 with the branches, 0.38 to 0.43 as specified, 0.31 real: not moved. The bright lines of
  both networks lie between two forks more often than real ones. In the other five eyes the branches have 0.40
  to 0.44.
- **Alignment.** -0.17 to -0.20 in every column, +0.19 and +0.09 real: the strands of the bed lie across each
  other (the bed's, named by the coordinator's note of 18:47); the branches do not change it.
- **What the slab holds** (ring of 0.5 to 1.4 mm, mm/mm2), eye 6001: drawn vessels 6.36 (7.85 as specified), of
  them under 15 um 2.99 (4.40), 15 to 20 um 1.76 (1.47), 20 um and more 1.61 (1.97); bed of the nerve fibre layer
  9.0 (8.8). In six eyes the drawn length is 6.36 to 7.21 mm/mm2 where it is 7.05 to 7.85 as specified.
- **The capillary length of the slab, and the coordinator's note 5.** The superficial bed of the generator
  grows from places on the twigs and fills what it finds: with the generator's own length target (26.9 mm/mm2)
  the capillaries of the three beds in the slab of eye 6001 rose from 39.6 to 41.0 mm/mm2. The target was
  therefore taken back to 25.3, which gives 39.3 in eye 6001. In the five other eyes, measured only at the end,
  that is not enough:

  | eye | 6001 | 6002 | 6003 | 6004 | 6101 | 6102 | mean |
  |---|---|---|---|---|---|---|---|
  | as specified | 39.6 | 34.1 | 31.1 | 32.0 | 28.4 | 32.4 | 32.9 |
  | branches, target 25.3 (what was built and measured) | 39.3 | 35.0 | 32.8 | 34.1 | 30.3 | 33.7 | 34.2 |
  | branches, target 24.4 (network part only, `work/out/svp244_*.json`) | 38.6 | 34.7 | 32.2 | 33.4 | 30.0 | 32.9 | 33.6 |
  | places on drawn arteries per mm2: as specified / branches | 41.1 / 36.9 | 32.4 / 40.7 | 39.6 / 41.8 | 33.6 / 42.8 | 28.3 / 33.9 | 36.6 / 41.0 | 35.3 / 39.5 |

  So the slab holds 0.9 to 2.1 mm/mm2 (3 to 7 %) more capillary than as specified in five eyes of six. The
  reason is in the last row: the design gives every eye 9 to 10 ends of a kind per mm2, the node tables of
  these eyes have 7.4 to 8.4 arterial twigs per mm2 (9.1 in eye 6001, on which the pitch was set), and the bed
  grows with its places. The target moves the length slowly (0.3 to 0.8 mm/mm2 for 0.9 mm/mm2 of target), so
  one number that holds the mean of six eyes lies near 23.4 (a straight line through the two rows) and was not
  built. Note 5 is kept in eye 6001 and
  not in the others. For the comparison of pictures this errs against the design: its closed share is lower
  in every eye although its bed is denser in five.

**By an AI model's look** (`sheets/final_eye6001.png`: a real OCTAGON picture, the network as specified and the
design under the chain's Triton preset; `sheets/round1_eye6001.png`, `sheets/round2_eye6001.png`): the fans of
straight thin lines that run at the fovea in the picture as specified are gone; the kept vessels carry crooked
side branches of middling brightness. Against the real picture: real wide vessels thin smoothly all the way to
the rim of the zone and their side branches are faint from where they leave; here a wide vessel ends at 22 um
and branches of 17 um go on, bright for their first third. No clinician and no grader has looked.

### 3.5 Flow: where the beds are fed and drained, how far the blood runs, at what pressure

**Where a bed is fed and drained now.** The bed generator hangs its beds on the tips of the plan. A tip is now
the end of a branch (8.8 to 10.3 arterial and 9.1 to 10.4 venous per mm2 at the fovea in six eyes; the node table
of eye 6001 had 9.7 and 9.4), its twig the last unbranched stretch of the branch (median 0.17 to 0.22 mm, 9 in 10
under 0.39 mm, the longest 0.49 to 0.72 mm).
- The superficial bed leaves and enters at places along the last 0.30 mm of a twig, on both sides, kept 0.10 mm
  from a place of the other kind and out of the sleeve of an artery (the generator's rules, unchanged). Eye
  6001, field proper: 36.9 places on drawn arteries per mm2 (41.1 as specified), 87 % of them on pieces under
  15 um and all of them under 20 um, that is: every one on a branch, none on a kept artery; 45.1 places on
  drawn veins per mm2 (41.2), 77 % under 15 um, 97 % under 20 um: 3 % on kept veins (the generator's spare
  places along larger veins), the rest on branches. In the five other eyes 33.9 to 42.8 arterial places per
  mm2 (28.3 to 39.6 as specified) and 37.9 to 42.6 venous (25.9 to 34.2): the beds are fed and drained at more
  places than before, not fewer, and 87 to 94 % of the arterial ones lie on pieces under 15 um.
- The intermediate bed is fed by the arteriole that goes down beside the tip of every arterial unit, and
  drained beside the tips of the venous units whose kind holds it; the deep bed is drained by collecting
  venules that begin off the tips of the venous units whose kind holds it (kinds by hash of the cell of the
  end, shares of `plan.py`).
- In the judge's solve the branches are solved with the beds; its roots are the points where branches leave
  kept vessels: 7.1 arterial and 8.0 venous per mm2 of what is saved (as specified: 40.2 and 38.7, the places
  themselves).

**Flow rows** (the judge's solve, case A; `table.md` has every row):

| | wanted | as specified | branches |
|---|---|---|---|
| F3 flow per capillary within 0.75 mm of the fovea (pL/s) | 19.9 +- 25 % | 15.3 | 16.8 |
| F3 speed of red cells there (mm/s): mean; median | 1.0 to 1.6 | 0.88; 0.53 | 0.97; 0.55 |
| F4 SD over mean of capillary speed: superficial / intermediate / deep | at most 0.90 / 0.90 / 0.95 | 1.35 / 1.14 / 0.97 | 1.19 / 1.12 / 1.14 |
| F5 share of capillary length below a tenth of the mean speed | at most 0.06 | 0.107 / 0.113 / 0.077 | 0.107 / 0.105 / 0.098 |
| F6 deep bed over the two above | 0.7 +- 0.15 | 0.68 | 0.92 |
| F7 pressure the solve needs at the arterial roots (mmHg): mean; highest | not above what the tree has | 64.0; 235 | 58.0; 117 |
| pressure the arterial tree has there, by the judge (flows of the node table); share of roots below the solved one | - | 46.1; 0.64 | 49.4; 0.54 |
| the same with the flows the kept rows carry now (section 3.1) | - | - | 47.8 |
| F7 from an arterial root to the nearest venous root: solved; what the trees leave, by the judge | - | 35.8; 17.9 | 32.8; 24.2 |
| what the kept trees leave between the feet of the branches of the 3 mm field (my sum, section 3.1): flows of the node table; flows of now | - | - | 23.9; 21.3 |
| F8 share of venous roots that give blood | at most 0.01 | 0.032 | 0.000 |
| share of the length that could not be solved | 0 | 0.0000 | 0.0000 |
| way of the blood outside role 0, from the vessel it leaves to the vessel it enters (mm): median / 95 % / longest | 0.45 mm to a capillary at the zone (Neriyanuri 2023b), for scale | 0.49 / 1.16 / 4.31 | 0.93 / 1.66 / 5.50 |
| shortest way through a piece of the superficial bed from drawn artery to drawn vein, in vessels that are not drawn (mm): median / 95 % / longest | - | 0.44 / 0.89 / 1.53 | 0.45 / 0.88 / 1.50 |

- **How far the blood runs.** From the kept artery to the kept vein 0.93 mm (median by share of the blood): the
  way now holds the arterial branch, the bed and the venous branch, where the row as specified counts the bed
  alone (0.49 mm; the thin rows of the node table were role 0 and stood outside the solve). Through the beds
  themselves the geometric way is what it was (0.45 against 0.44 mm).
- **At what pressure.** The solve needs 58.0 mmHg at the kept arteries (weighted by inflow) where the kept tree
  has 49.4 by the judge and 47.8 with its flows of now: 8.6 to 10.2 mmHg short, at 54 % of the roots. As
  specified it needed 64.0 where the tree had 46.1, the pressure lost along the thin rows not counted. So the
  requirement "not above what the tree has" is not met, by less than before; from a root to the nearest venous
  root the solve needs 32.8 mmHg where the trees leave 24.2 by the judge (21.3 by my sum with the flows of now). A cap of the branch lumen at 18 um cost 0.3
  mmHg (round 1 without it: 57.7): the branches are not where the pressure goes. The coordinator's note of
  18:47 names the flow of the bed generator as not mended in its second version either (67.8 against 46.8).
- **No bed starved?** F5 is 0.10 to 0.11 in every bed where 0.06 is allowed, as in the network as specified
  (0.08 to 0.11): not met, not changed. F8 is met (0.000). Every vessel is on a way from an artery to a vein in
  the sense of the solve: no length without a pressure, the generator's removal of what no blood can pass
  unchanged.
- **F6 leaves its tolerance** (0.92; 0.68 as specified): the deep bed runs faster against the two beds above.
  The judge gives every arterial root the demand of the tissue nearest to it. As specified the roots were the
  places themselves, most of them places of the superficial bed; now a root is the foot of a branch, and how
  the branch shares its blood between the places along it and the dive at its tip is settled by the solve. Not
  followed further; it is a statement about the lumens of the twig and of the generator's descending arteriole.
- **F3 to F5 and the first order.** With branch ends drawn down to 8.6 um (round 3) the judge counted their last
  strands as capillaries (every strand under 10 um that is not role 0): F3 18.6 pL/s instead of 16.8. In the
  final design no branch piece is under 10.6 um in an eye of average calibre (10.1 um in eye 6001); in an eye
  whose calibre trait is under 0.95 the ends of branches fall under 10 um and are counted so (the thinnest
  branch piece of the networks of eyes 6002 and 6003 is 9.2 and 9.1 um; their flow was not solved).

## 4. What the specification would have to say

Section 4 ("The thinnest drawn twigs") is replaced, and eight other places follow from it. Nothing of this has
been run in the rig of the specification; it is what this prototype does, said in the specification's terms.

**Section 4, new: "The vessels between arteriole and capillary".**
- *Decision.* A segment of the node table whose `flow` is below `branch_cut` = 0.485 mm2 is not part of the
  network. The others are kept vessels (role 0) with course, lumen and type of the node table. Every kept vessel
  carries branches (role 1, now "branch of a kept vessel"), made once per eye by the rule of section 1 above:
  ends on a lattice, joined band by band to the nearest point of what stands, displaced by waves of the tissue,
  sized by the engine's law of calibre for the tissue they reach between 10.6 and 18 um.
- *What a branch is in the labels.* The cut of the labels stays where it is, at 15 um of average lumen (0.205
  mm2): a kept vessel and the stretch of a branch that carries 0.205 mm2 or more are arterioles and venules in
  the labels of large vessels, crossings and bifurcations; the rest of a branch is not, as a pathway vessel is
  not today. The table of E5 is replaced by the counts of section 3.3 above.
- *Why not the node table's own rows.* The two experiments of 3 December (thin twigs, continuity) and their
  verifications: the rows below 20 um are long, straight and aimed at the fovea, and pictures show three times
  the real number of such lines. With the branches they show twice the real number on the two outer circles
  (six eyes; section 3.4 above), and what is left are mostly the kept vessels.
- *Why not "replaced by the model's own pathways: no prototype has a generator of arterioles"*: this is one.
- *What it costs.* The kept rows carry other flows than the node table says, with the lumens of the node table
  (section 3.1 above); fewer artery-vein crossings among labelled vessels than the table of E5 has at 15 um (6
  to 14 in six eyes against 11 to 28; section 3.3); the trees end where the fundus photograph stops showing
  them and do not taper into the fovea as real ones do (section 5).

**1.3, exchange format.** `meta["roles"]`: 1 "branch of a kept vessel" in place of "pathway vessel of the node
table". `tree_segment` of a branch piece is -1; it needs a name of its own that is the same in every field:
(kind, lattice cell of its end, number of the piece along the branch from where it leaves). `kind` and `bed` as
for role 1 today (1 or 2; bed 1). The prototype writes the role as index 11 after the bed generator's eleven.

**2.3, "why no existing eye changes".** The node table is not changed, so every fundus drawing of an eye is what
it was. What changes is that the network no longer holds every row of the node table: a statement like "the
network is the node table plus beds" has to become "the network holds the rows of the node table that a fundus
photograph shows". A row between 23.5 um and the visibility threshold of a photograph's labeller (which
`observation.py` sets per frame) may be drawn in a fundus picture and absent from the network; the prototype did
not count how many such rows a fundus drawing shows.

**3.2 (step 3) and 3.3, the capillary-free zone.** Unchanged in words: a kept artery has its sleeve, a twig has
none under 15 um and the whole from 20 um. A "twig" is now the last unbranched stretch of a branch; with branch
lumens of 18 um at most no branch has a whole sleeve.

**3.4, depth of drawn vessels.** Item 1: "every kept segment and every branch is cut into pieces of at most 12
um"; a kept row is also cut where a branch leaves it. Items 2 to 5 apply to branches as to any thin drawn
vessel. In the prototype no lumen of a drawn artery overlaps one of a drawn vein in depth (0 in eye 6001, 39
crossings of drawn arteries and veins in the 3 mm field).

**5.1, places.** The lattice of ends of this design and the lattice of places of 5.1 do the same work twice:
feeding and draining cells that alternate. The specification should have one lattice: the end of a branch is
the place of the superficial bed of its cell, and the cell's places of the deeper beds lie at it. The prototype
keeps the bed generator's own way instead (places along the twig, dives at the tip) and has not tried this.

**5.2, pathways and ties.** "A pathway is (a) a maximal subtree of pathway vessels of the node table" becomes
"(a) a branch from the fork at which its last unbranched stretch begins"; its kind is drawn by a hash of the
cell of its end; "the tip of a pathway" is the end. Ties that hang on kept vessels (b) are no longer needed for
the tissue far from a pathway: 100 % of the places on drawn arteries lie on branches (section 3.5).

**5.4, flow.** Rule 2: the demand is handed out by the ends: every tissue site (or the kernel of rule 1) to the
nearest end of each kind. Rule 5 already says that the flows of the plan replace the `flow` of the node table
in the network; it has to add that the branches are part of the solve (their flow is not the node table's),
that the roots of the solve are the points at which branches leave kept vessels, and that the pressure of the
kept trees is computed with the flows of the plan: with them the arterial tree has 45.9 to 52.0 mmHg where the
branches leave it in a 3 mm field (six eyes; 1.0 to 1.5 mmHg less than with the flows of the node table,
section 3.1). The discharge haematocrit of a branch (0.42 as a vessel of the trees,
or 0.36) is to be decided; the judge's solve takes 0.36 for everything that is not role 0.

**6.1 and 6.2, randomness and the field.** Six new streams; names are lattice cells and nothing else. The plan
is made per eye in every process (3 to 6 s on the loaded machine). Its reach is not bounded by a proof (section
3.2 above gives the argument and a test on two eyes).

**7 and 8, targets and tests.** New targets: spokes and straight radial lines per circle (real counts in the
harness); vessels of 20 um and more that run into a 3 mm field. New tests: every row of 23.5 um and more is in
the network with the node table's x, y and radius; no crossing within a kind (exact count); the rule test.
The judge's rows F3 to F5 take every strand under 10 um that is not role 0 for a capillary: a branch thinner
than 10 um (any branch of 10.6 um in an eye whose calibre trait is under 0.95) is then counted with the
capillaries. The specification should define a capillary by role, as its section 1.3 already does.

## 5. What still gives it away

Numbers: eye 6001, form VL, two acquisitions, unless said. "Mine" is what this design makes or leaves; "not mine"
is what the bed generator or the engine makes and this layer does not touch.

**Mine**

1. *Too many middling vessels.* 22 to 24 vessels stand out from the local bed on the 1.2 mm circle where real
   pictures have 13.7 and 15.5 (in eye 6001 on the AngioVue more than as specified, 24 against 19; in the mean of
   six eyes no fewer, 21.8 against 23.3); 13 to 14 of them look
   under 26 um wide where real pictures have 4 to 6. The lines at half the plateau are 35.5 and 40 there
   against 20 (44.5 and 48.5 as specified). 24 drawn pieces of 15 um and more cross that circle (26 as
   specified): the 15 kept ones and 9 first stretches of branches. A branch is 15 to 18 um for its first third
   because it carries the blood of 0.1 mm2 of macula from where it leaves, which is what histology says of the
   third order; in real pictures the lines of 20 to 26 um of apparent width are "as dim and as crooked as the
   bed" (the coordinator's summary of the verification of the continuity experiment). Whether that is the instrument (how bright the chain draws 12 to 18 um, which is being fitted again)
   or the network (a real branch may split into thinner ones sooner than mine tapers) this study cannot say; the
   design was not tuned on it.
2. *The trunks end.* A kept vessel stops where its flow in the node table falls under 0.485 mm2 and branches of
   18 um at most go on from it, several from its end. Real wide vessels thin smoothly to the rim of the zone
   (an AI model's look at one OCTAGON picture; not measured). On the 0.6 mm circle 1 kept artery and 1 kept
   vein are left.
3. *Labels at the low end*: 3.2 to 3.6 mm/mm2 labelled where ROSE-O's graders drew 4.4 (OCTA-500: 2.8); 6 and 8
   artery-vein crossings in two eyes of six (tolerance 10 to 28).
4. *A lattice.* The ends lie on a square lattice with a jitter of 0.3 pitches. No measure of this study looks
   for its period, and I did not see it in a sheet; the specification names the same risk for its lattice of
   places (risk 20).
5. *The kept rows carry other blood than their lumens say* (section 3.1): no picture shows it; a flow solve
   that takes the trees in would.
6. *F6* (0.92 against 0.7 +- 0.15): the deep bed runs too fast against the two above since the branches are
   part of the solve (section 3.5).
7. *More capillary in the slab* than as specified in five eyes of six (0.9 to 2.1 mm/mm2; section 3.4), and
   *fewer artery-vein crossings among labelled vessels* (11.2 against 18.0 in the mean of six eyes; section 3.3).

**Not mine**

8. *The spokes that are left* (7 to 7.5 on the 1.2 mm circle against 3.6 to 4.0; six eyes on the AngioVue: 8.3 against 12.8 as specified): the kept vessels
   of the node table run straight at the fovea. Only the engine can bend them (section 6).
9. *The bed of the nerve fibre layer* of the generator, round 1's (9.0 mm/mm2 in the ring where the
   specification's own rule gives about 2): with it the closed share is 0.228 and 0.276, without it 0.160 and
   0.236 (real 0.089 and 0.158).
10. *The bed itself*: alignment -0.18 where real pictures have +0.19 and +0.09; links 0.37 to 0.41 against 0.31;
   beading 0.174 and 0.156 against 0.197 and 0.181; floor 0.197 and 0.222 against 0.141 and 0.178; its strands
   weave round the zone where real ones run at it (the AI model's look). 39.3 mm/mm2 of capillary in the slab
   where hand tracings hold 24 to 25 (open, by the coordinator's note).
11. *Flow*: F4 (1.1 to 1.2 where 0.9 is allowed), F5 (0.10 where 0.06 is allowed), F7 (58 mmHg needed, 48 to 49
    there).
12. *Trunks*: 21 vessels of 20 um and more run into the 3 mm field (25 as specified; published 14 to 18); a
    supplying arteriole drops 1.3 Strahler orders along its course (3.5 by one reading of Yu 2010).

## 6. What a change of the growth engine itself would gain and cost

Considered, not built and not measured: an estimate from what this study showed.

**What only the engine can mend.** (1) The trunks. The design keeps the node table's vessels of 23.5 um and
more, so their number, their courses and their own branching are the engine's: 21 vessels of 20 um and more run
into the 3 mm field of eye 6001 (published: 14 to 18, read from abstracts), and a supplying arteriole drops 1.3
Strahler orders along its course (Yu 2010: 3.5 within 1.2 mm, by one reading); the harness's rows for them did
not move. (2) The taper into the fovea. A real wide vessel thins smoothly down to the ring; here a kept vessel
ends at 23.5 um and branches of 18 um at most go on. (3) Flow and lumen from one rule: an engine that grows
few trunks with many short branches would give every row the lumen of the blood it carries; here the kept rows
of a 3 mm field carry 1.24 to 1.66 times the flow of the node table (medians of six eyes) with the node
table's lumens.
(4) One tree for the fundus picture and the OCTA network down to 10 um.

**What it would cost.** (1) Every eye changes: a seed is another eye, at least below 23.5 um and, if the trunks
are to change, above it. The four blind panels judged fundus drawings of this engine; a change above the calibre
a photograph shows voids that judgement for the changed vessels and asks for a fifth panel, the scorecard (49
quantities) and the image statistics again. A change confined to rows below 0.485 mm2 leaves every fundus
drawing as it is only if the rows above come out to the last bit, which the engine's remodelling by flow does
not promise: the thin rows carry the flow that shapes the wide ones. (2) The eye held by the tests
(`THE_EYE_OF_THE_SEED`), the dataset format and its data dictionary, and `docs/model.md` change with it.
(3) The engine has 124 parameters calibrated on fundus photographs, which do not show these vessels; the new
rules would be calibrated on OCTA and histology, by the harness of this study. (4) Time: growth rules for comb
branching on the fine mesh of the macula (tissue sites 0.1 mm apart: one site is one capillary's blood, so a
branch of the third order is three sites long) are a study of their own.

**A middle way.** Keep the engine and its node table, and make this rule the stage of the package that follows
the growth engine (it needs the growth state for the demand of the tissue, as `geometry` needs it). That gains
nothing of (1) and (2) above and costs none of the four costs. The gain of (3) can be had in part without the
engine: by handing each end to the kept vessel that the node table's own thin rows led from, at the price of
longer branches (not tried).

## 7. What was changed in the bed generator, and what the layer calls

The layer replaces one thing of the generator: the plan of the eye that `field.build` reads. It calls
`plan.eye_plan(seed)` (unchanged) for the node table, the growth state and the traits, and returns a dictionary
with the same keys (`x`, `y`, `parent`, `radius`, `vtype`, `children`, `terminals`, `pattern`, `unit_flow`,
`twigs`, `vortex`, `vortex_weight`, `carried`, `traits`, `table`, `state`, `seed`), in which the rows are the kept
rows, the points that cut them and the nodes of the branches, and the terminals are the ends. It also uses
`hashing.py` (hash01, seed_key, Noise), `layers._engine_outline` and `layers.layers`, and the constants of
`plan.py` for the kinds of units. `field.drawn_pieces` (the identity, with a rule that must return as many
pieces as it is given) is not used: the design takes rows away and adds others, which that function refuses.

| file | function | change | why |
|---|---|---|---|
| `branches.py` | (new) | the design | - |
| `field.py` | import | `from branches import branch_plan` | the plan with branches |
| `field.py` | `build` | `plan = branch_plan(seed)` where it had `plan = eye_plan(seed)` | the one place where the generator reads the trees of the eye |
| `assemble.py` | module | `BRANCH_ROLE = "branch arteriole or venule"` | the name of the role |
| `assemble.py` | `tables` | marks the tree pieces whose row of the plan is a branch node (`out["tree_child"]`, `plan["is_branch"]`) and gives them role 11 after all its own steps | inside the generator a branch is a drawn vessel like any row; only the written table tells them apart, so that the flow solve takes the branches in and the harness counts them with the trees |
| `assemble.py` | `make` | `roles` with the twelfth name, `tree_roles`, `branches` (parameters and what the plan holds) in the description | the harness reads `tree_roles`; a reader of the network can see what was laid |
| `beds.py` | `PARAMS["length"]["svp"]` | 25.3 where it had 26.9 | the capillary length of the slab of eye 6001 stays where the design found it (coordinator's note 5); the other eyes: section 3.4 |

Moving it onto the second version of the generator (coordinator's note of 18:47: entry points unchanged):
copy `branches.py`, make the two changes of `field.py` and the three of `assemble.py`, and set the length
target of the superficial bed again by one build. Two things of the second version bear on it and were not
tried: its superficial bed is "grown by tips from places on the thin twigs and from the ring", which here are
the last unbranched stretches of the branches (section 3.5 gives how many places they carry); and it is thin in
a margin of 40 um beside every artery's sleeve, where this design ends its arterial branches no nearer than 60
um to a kept vein and 50 um to a kept artery.

## 8. Not done, and limits

- **One instrument, two forms, few acquisitions.** Every picture row is the chain of the continuity experiment
  in its forms VL and VLB, whose two open numbers are being fitted again; eye 6001 has two acquisitions per
  device and form, the other five eyes one on the AngioVue in form VL. No row was read at PLEX Elite. The real
  values are the harness's records (ROSE-1 training, 30 scans, numbers only; OCTAGON, 36 eyes).
- **Not tuned on the rows, but chosen with them in sight.** The parameters were set by anatomy and by look
  (section 2) in three rounds on eye 6001; eyes 6002 to 6004 were only measured at the end, eyes 6101 and 6102
  only for the rule test and a quick table. Rounds 1 to 3 do not differ in any picture row by more than the
  noise of one acquisition.
- **The domain.** Ends are laid within 7.5 mm of the fovea. Beyond it the node table stands as it is (every
  row), with the thin rows inside the domain that lead there (508 to 790 rows per eye, none nearer than 6.39 mm
  to the fovea in eye 6001). A field that reaches beyond 6.2 mm from the fovea has not been built. Out there
  the flow labels of the plan are wrong (a tissue site beyond the reach of an end gives its demand to the
  nearest kept node, not to the row the node table gave it to); no place and no lumen inside a 6 mm field hangs
  on that.
- **On the nerve head** ends are laid like anywhere (the generator makes a unit there a unit of the
  superficial plane); the 6 mm field of eye 6001 was built and compared with the 3 mm field, not measured and
  not looked at.
- **Flow** was solved by the judge's reading only (case A), on eye 6001. The generator's own solve
  (`assemble.make(flow=True)`) was not run on this plan.
- **The reach** of the rule is argued and shown in one test of two eyes, not proven (section 3.2). The plan is
  made for the whole domain in every process; nothing was built that makes it for a part.
- **The first order of histology** (8.4 and 9.8 um) is not drawn, and a branch tapers where a real one may
  split: its last unbranched stretch (0.2 mm) goes from 17 to 10.6 um in a straight line of flow.
- **The length target of the superficial bed** was set on eye 6001 alone; the five other eyes hold more
  capillary than as specified (section 3.4).
- **The four pieces of the nerve fibre bed** that differ in the margin of one field of eye 6101 were not
  explained (section 3.2).
- **Not tried**: a cut below 23.5 um; fewer or more ends; ends by the lattice of places of the specification's
  section 5.1; handing an end to the kept vessel that the node table's own thin rows came from (it would keep
  the flows of the kept rows and lengthen the branches); the second version of the bed generator.
- **Nobody but an AI model looked at a picture.** No blind panel judged these pictures.
- The harness's search for the root side of a drawn vessel left 211 arterial and 143 venous drawn pieces of
  10,495 out of its trees in eye 6001 (172 and 240 as specified): its branching rows rest on the others.

## 9. Files

```
design.md            this document
log.md               what was done, in order, with the clock
table.md             the harness's tables: eye 6001 in full (two acquisitions, rule test), the five other eyes quick
proto/               the prototype: README.txt; branches.py (the design); field.py, assemble.py, beds.py (changed, section 7);
                     the rest is the bed generator's, byte for byte
networks/            eye6001..6004_3mm_fovea in the exchange format (nodes, segments, description, layers; build record)
sheets/              final_eye6001.png (real OCTAGON | as specified | the design; 3 mm and the middle 1.2 mm; chain, Triton, VL)
                     round1_eye6001.png, round2_eye6001.png; plan_eye<seed>.png (node table | the design, 3 mm at the fovea)
work/code/           look_eye.py (the eye before the design), try_plan.py, check_plan.py (fundus rows, crossings, flows and
                     pressures of the kept rows), check_network.py (a written network against the node table), reach_test.py,
                     compare_fields.py, plan_hash.py, collect.py, sheet.py, short.py
work/out/            every result: final_6001.{json,md}, quick_<seed>, specquick_<seed>, rules_<seed>.json, specrules_<seed>.json,
                     rules_6001_6mm.json, check_plan_<seed>.json, check_networks.json.txt, reach_<seed>.json, svp244_<seed>.json, the
                     probes, r1 to r3 of the rounds, six_eyes.md, pictures/ (the rendered pictures of the sheets)
work/queue_*.sh      the queues that made them (each step is skipped when its result exists), with their logs
py.sh                the interpreter with paths, one thread, nice 15; BRANCHES_EYES names the harness's cache of grown eyes
                     (harness/work/eyes), which the scripts of work/code read
```
