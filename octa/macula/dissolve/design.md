# The design "dissolve": what the network holds between capillary and arteriole

Macula study, 3 December 2026. One agent (an AI model). Prototype: `proto/` (README.txt); measurements:
`table.md`; how it was arrived at: `log.md`; networks of eyes 6001 to 6004: `networks/`; sheets: `sheets/`.
Every judgement of a picture in this document is an AI vision model's. Numbers of colleagues that nobody
checked are named as theirs.

## 0. In brief

**The rule in one paragraph.** The node table of the eye is read and not changed. Its vessels are drawn as it
has them down to a cut by flow: a lumen of 23.5 um in an eye of average calibre (0.50 mm2 of tissue, the lumen
below which no fundus photograph shows a vessel) farther than 1.2 mm from the fovea, falling linearly to 15 um
(0.205 mm2, the label cut of the specification) inside 0.8 mm. Where a thinner vessel of the node table leaves
a kept one, the network draws a **stem**: it follows the course of the node table, hands 1.2 mm2 of tissue of
blood per mm to the superficial bed, has at every point the lumen that the eye's own law of lumen against flow
gives the blood it still carries, shares what is left at a fork as the node table does, and ends where it
carries half of what it began with. There its blood goes down to the two deeper beds (or, in a venous stem,
comes up from them). What the node table has beyond the end of a stem is not drawn; that tissue is supplied by
the beds. A stem is 72 um long (median; nine in ten under 150 to 180 um, none over 202 um), and there are 5 to
7 arterial and 5 to 7 venous ones per mm2 of the ring of 0.5 to 1.4 mm.

**What it changes, against the bed generator beside the whole node table** (means of eyes 6001 to 6004,
harness, AngioVue, form VL, one acquisition per eye: `final/dissolve_600x.json` and `work/out/r3_id_600x*.json`;
the full table of eye 6001 with two acquisitions, both devices and both forms is `table.md`). One acquisition
scatters by 0.03 in the closed share, 0.07 in the alignment and 1 to 3 in a count on a circle:

| | bed generator as specified | dissolve | real |
|---|---|---|---|
| closed share at the cut that leaves 15 mm/mm2 of line | 0.277 | 0.182 | 0.089 |
| share of the line in links at 14 mm/mm2 | 0.419 | 0.338 | 0.312 |
| largest piece at 15 mm/mm2 | 0.179 | 0.105 | 0.110 |
| alignment between strands | -0.184 | +0.092 (eye 6001, two acquisitions: -0.03; Triton -0.07) | 0.187 (Triton 0.094) |
| spokes on 0.6 / 0.8 / 1.0 / 1.2 mm | 2.8 / 6.0 / 8.2 / 11.8 | 1.2 / 3.0 / 5.8 / 8.2 | 0.8 / 1.7 / 2.7 / 4.0 |
| straight radial lines (the verification's counter) | 1.5 / 4.5 / 6.0 / 8.2 | 1.2 / 2.5 / 4.5 / 5.5 | 0.5 / 0.7 / 1.6 / 2.1 |
| bright lines at 0.60 of the plateau | 4.2 / 11.8 / 19.0 / 26.5 | 4.0 / 8.5 / 13.2 / 17.8 | 5.6 / 10.4 / 12.7 / 14.9 |
| vessels that stand out from the bed | 3.2 / 9.0 / 15.2 / 22.5 | 5.0 / 11.2 / 16.2 / 20.8 | 5.3 / 10.1 / 12.4 / 13.7 |
| length of line at 0.5 W (mm/mm2; a fixed share of white) | 7.85 | 5.49 | 7.6 |
| drawn vessels in the slab, ring (mm/mm2) | 7.52 | 3.41 | - |
| capillaries of the three beds in the slab (mm/mm2) | 34.2 | 33.1 | - |
| kept length in the labels (mm/mm2) | 4.10 | 2.80 | 4.4 (ROSE-O), 2.8 (OCTA-500) |
| artery-vein crossings among kept vessels | 19.8 | 6.2 | 17.2 +- 8.4 |
| speed of red cells near the fovea, mean (mm/s) | 0.87 | 1.15 | 1.0 to 1.6 |
| pressure the solve needs at the arterial roots, less what the tree has there (mmHg) | 32.0 | 21.6 | 0 or less |
| ... the highest root (mmHg) | 614 | 168 | - |
| venous roots that give blood to the beds | 0.042 | 0.002 | at most 0.01 |

**The same on the two eyes on which nothing was chosen** (6101 and 6102, measured after the design was fixed;
means of the two, as specified -> dissolve, real in brackets): closed share 0.306 -> 0.233 (0.089), links
0.472 -> 0.299 (0.312), largest piece 0.249 -> 0.104 (0.110), alignment -0.21 -> 0.00 (0.187), spokes 2 / 5 /
12.5 / 15 -> 1 / 2 / 6.5 / 9.5 (0.8 / 1.7 / 2.7 / 4.0), straight radial lines 2 / 3.5 / 7 / 10.5 -> 0.5 / 1 / 4 /
4.5, bright lines at 0.60 2 / 12 / 20 / 25.5 -> 2.5 / 6.5 / 11.5 / 16.5 (5.6 / 10.4 / 12.7 / 14.9), kept length
3.71 -> 2.55, crossings 14.5 -> 3.5, speed near the fovea 0.70 -> 0.93 mm/s, pressure needed less what the tree
has 9.9 -> 5.8 mmHg (eye 6101: the solve needs 46.2 where the tree has 53.0, the one eye of six in which the
tree has enough), highest root 273 -> 128, venous roots that give blood 0.034 -> 0.009, F6 0.63 -> 1.11. The
direction of every row is the same as on the four eyes; the closed share gains less (0.07 against 0.095), the
bright lines on the two inner circles fall short of the real counts here (2.5 and 6.5 against 5.6 and 10.4),
the bright end is shorter still (4.4 mm/mm2 at 0.5 W against 7.6), and **in eye 6101 the slab holds more
capillary than the generator laid (30.1 against 28.4 mm/mm2)**: the drive of the superficial bed was set on
four eyes and does not keep that rule in every eye.

**What it does not do.** (1) The labels: 2.8 mm/mm2 of arteriole and venule and 6 crossings where graders mark
4.4 and 17; no cut on these trees has both the pictures and the labels (section 4). (2) Spokes and bright
lines on the circles of 1.0 and 1.2 mm stay at one and a half to two times the real number: half of what is
left lies on the kept vessels of 20 um and more, which the node table draws straighter and more radial than
real ones, half on stems that run on from them (section 3.3). (3) The solve still needs more pressure than the
tree has (section 3.4); the speeds of the superficial bed are more uneven than the generator's (SD over mean
1.59 against 1.39, four eyes; at most 0.90); and the deep bed now runs faster than the two above it (F6 1.12
in eye 6001, tolerance 0.7 +- 0.15; it was 0.68). (4) The bright end is short: a real
picture has more long bright vessel than what is left.

## 1. The rule, step by step

Everything below is done once per eye, from the node table and the traits of the eye, in `proto/dissolve.py`
(`apply`). The result is a second table, the **drawn table**; the bed generator is given it in the place of
the node table (`plan.eye_plan`) and treats it as it treated the node table.

1. **Average lumen.** For every row with a parent: lumen (2000 x radius, um) over the calibre trait of the eye,
   for a vein also over its vein-to-artery trait. Within an eye this is a function of the flow of the row
   alone, so a cut of the average lumen is a cut by flow that means the same vessels in an eye of thin and of
   wide calibres (as section 4 of the specification wants).
2. **The cut at a place.** cut(r) = `cut_inner_um` + (`cut_um` - `cut_inner_um`) x clip((r - r0) / (r1 - r0), 0, 1),
   r the distance of the row from the fovea, (r0, r1) = `cut_radii`. Delivered: 15 um inside 0.8 mm, 23.5 um
   from 1.2 mm on.
3. **Kept rows.** A row is kept when its average lumen is at least the cut at its place and its parent is kept
   (roots are kept). Kept rows are drawn exactly as the node table has them: place, lumen, type, flow.
4. **The law of lumen against flow of the eye**, per type: the average lumen of the rows of the node table
   against their flow (one value per flow; flows come in steps of one tissue site), linear between two
   steps; below the thinnest row Murray's law, lumen ~ flow ** (1/3), down to the capillary lumen of the eye.
   (In eye 6001: 15 um at 0.205, 20 um at 0.37, 23.5 um at 0.50 mm2 of tissue; in this range the node
   table's lumens go with about the square root of the flow, which is why the eye's own law is read and
   Murray's cube is used only where the table ends.)
5. **A stem begins** at every row that is not kept and whose parent is kept, at the place of the parent, with
   the flow F0 that the row has in the node table.
6. **Along the course of the node table** the stem loses `give_per_mm` x length of blood (mm2 of tissue per
   mm); it never carries more than the node table's row at that place (so it is never wider). The lumen of a
   piece is the law of step 4 at the blood left at its far end, times the traits of the eye; no piece is wider
   than the piece it hangs on.
7. **At a fork of the node table** the blood that is left, and the amount at which the stem is to end, are
   shared among the children as the node table shares its flow; every child goes on as a branch of the stem.
8. **A stem ends** where the blood left equals `tip_share` of its share of F0, inside a segment if need be
   (a branch that would be shorter than `least` is not drawn), or at a tip of the node table if it comes
   first. Nothing of the node table beyond is drawn.
9. **Pieces.** A stem is cut into pieces of at most `step` (25 um); the bed generator sets places only on
   nodes of the drawn table, so that is how close places on a stem can stand.
10. **What the generator then does with it, unchanged** (`field.build`): depth and crossings of drawn vessels
    by section 3.4 of the specification (a stem is a thin drawn vessel at the top of the ganglion cell layer:
    nothing dives); the capillary-free zone beside arteries (a stem is a terminal twig: no sleeve under 15 um,
    whole from 20 um); the **units**: every tip of the drawn table is a feeding or draining pathway, with
    places of the superficial bed on the nodes of its stem (no nearer together than the bed's own points,
    about 48 um; 100 um from a place of the other kind), capillaries that grow into a thin stem fuse with it,
    two capillaries leave the tip forward; at the tip the descending arteriole to a hub in the intermediate
    bed and the arterioles to the landings in the deep bed (venous: the venule of the intermediate bed and the
    ascending venule of the collecting venule of the deep bed), by the generator's kinds of pathways.
11. **The design's changes to parameters of the generator** (`dissolve.BED_PARAMS`, laid under a caller's own):
    a pathway now carries the blood of three to five twigs of the node table, so it gets one landing in the
    deep bed per 80 pL/s (generator: per 600), up to six (two), three short arterioles at a landing (two), six
    at the hub of the intermediate bed (three), five short venules where a venule of the intermediate bed
    begins (two); and the drive of the superficial bed is 1.04 instead of 1.10, so that the slab holds no more
    capillary than the generator laid beside the whole node table.
12. **Roles.** Kept rows: role 0, "drawn vessel". Pieces of a stem: role 11, "dissolving stem", kind 1 or 2
    (`meta["tree_roles"]` names the role, so the harness counts stems with the trees; a flow solve that takes
    role 0 as given solves the stems with the beds).

Not in the design, in the code and off: a swing of the stems about the course of the node table (`wave_um`;
tried at 8 um, section 3.3: it moved no count) and a floor on the lumen of a stem (`floor_lumens`; tried last,
section 3.4).

## 2. Parameters

| parameter | value | source |
|---|---|---|
| `cut_um` | 23.5 um of average lumen (0.50 mm2 of tissue; 15 tissue sites) | The lumen below which no fundus photograph shows a vessel (`geometry.GEOMETRY_PARAMS["twig"]`): the highest cut that leaves the fundus picture of the eye as the four panels judged it. Experiment (section 3.1): the picture rows at equal length of line need the vessels of 15 to 20 um gone; with 23.5 um outside 1.2 mm the bright lines on the 1.0 and 1.2 mm circles come nearest the real counts. |
| `cut_inner_um` | 15 um (0.205 mm2; 6 sites) | The label cut of section 4 of the specification. Real pictures show 5.3 and 10.1 vessels that stand out on the circles of 0.6 and 0.8 mm; the node tables hold 5 and 10 rows of 15 um and more there in eye 6001 (2 to 4 and 8 to 10 in eyes 6002 to 6004), and the thin-twigs experiment found the same on eight eyes ("on 0.6 and 0.8 mm the trees hold about the real number at a cut of 15 to 18 um"). |
| `cut_radii` | 0.8 and 1.2 mm from the fovea | Between the circle on which a cut of 15 um gives the real count and the one on which it takes 22 to 23.5 um (eye 6001: 17 rows of 20 um and more and 8 of 25 um and more cross the 1.2 mm circle; a real picture shows 13.7 to 15.5 vessels). Checked on eyes 6002 to 6004, which were not used to choose it. |
| `give_per_mm` | 1.2 mm2 of tissue per mm of stem | Two capillaries at 1.3 mm/s (target F3: 1.0 to 1.6) every 27 um, in the units of eye 6001 (1.39 nL/s per mm2 of tissue). Experiment (3.2): 0.6 (stems twice as long) closes the picture again, 2.4 gains nothing on two eyes. |
| `tip_share` | 0.5 | The two deeper beds hold about half of the capillary length of the three (Chan 2012, as the generator cites it: 26.9, 23.6, 21.7 mm/mm2), and the generator sends the blood for them down at the tip of a pathway. Experiment (3.2): 0.2 (a thin tail) and 0.7 (a stub) both read more closed on eye 6001, and 0.2 needs 4 mmHg more. |
| `step` | 25 um | "Places a few tens of micrometres apart": a place can stand on every node of a stem; the generator then thins them to its own spacing of about 48 um. |
| `least` | 8 um | A branch shorter than a lumen is no vessel. Not varied. |
| `wave_um` | 0 (off) | Tried at 8 um on three eyes: no count of spokes moved (3.3). |
| `floor_lumens` | 0 (off) | A floor on the lumen of a stem (never thinner than so many capillary lumens, never wider than the node table). Tried last at 1.58 and 1.75, the lumens of the vessels that leave a tip: two flow rows better, two worse, no picture measured (3.4). With it off the delivered code builds the delivered networks bit for bit (`final/reproduced_6001.json`). |
| generator: `landings`, `flow_per_landing` | up to 6, one per 80 pL/s (generator: up to 2, one per 600) | Experiment (3.4): the pressure the solve needs falls from 74 to 61 mmHg at a cut of 20 um (eye 6001). Up to 9: 2 mmHg more gained, not taken. |
| generator: `arms` | 6 at a hub of the intermediate bed, 5 where one of its venules begins, 3 at a landing (generator: 3, 2, 2) | The same experiment. |
| generator: drive of the superficial bed | 1.04 (generator: 1.10) | With stems the bed fills the room that the thin vessels leave: 41.6 to 42.2 mm/mm2 in the slab where the generator had 39.6 (eye 6001). At 1.04: 37.8 (39.6), 33.6 (34.1), 29.9 (31.1), 31.1 (32.0) in eyes 6001 to 6004: a little below what it found in each of them. On the two eyes it was not set on: 31.9 (32.4) in eye 6102 and **30.1 (28.4) in eye 6101: above**. The number has to be set on more eyes, or made a rule of the bed (a target length that knows what is drawn), before the design is moved on. |

## 3. What the experiments say (the four questions the design had to answer)

All on 3 mm fields at the fovea, harness `--quick` (AngioVue, form VL, one acquisition) plus its network and
flow rows; `log.md` has every number, `work/out/` every result.

### 3.1 The cut, and which vessels stay

- **A cut of 15 um (the specification's) changes no picture row**: closed share 0.264 against 0.260, links
  0.371 against 0.376, alignment -0.17 against -0.21 (eye 6001; short stems in the place of everything under
  15 um). The picture is closed as much by the vessels of 15 to 20 um as by the thinner ones.
- **A cut of 20 um** halves the excess of the closed share (0.148), brings the links to the real value (0.294)
  and takes the alignment from across to neutral. On four eyes: 0.190, 0.323, -0.005.
- **A cut of 23.5 um everywhere** is no better in these rows (0.155 on eye 6001), keeps fewer crossings (1) and
  costs 9 mmHg.
- **The cut that falls towards the fovea** (delivered) has the same rows at equal length (0.182, 0.338, 0.105)
  and bright lines on the four circles nearer the real counts than the cut of 20 um: in the means on every
  circle (4.0 / 8.5 / 13.2 / 17.8 against 2.0 / 7.0 / 16.0 / 19.2; real 5.6 / 10.4 / 12.7 / 14.9), eye by eye
  on 13 of the 16 circles, the same on 2, farther on 1. Its alignment
  read +0.04, +0.15, +0.12, +0.06 in the four eyes against -0.05, +0.13, -0.01, -0.08; that is weaker than it
  looks: the second acquisition of eye 6001 reads -0.10, and one acquisition scatters by 0.07. It costs 5 mmHg
  and 1.5 crossings against 20 um everywhere. A cut of 20 um with 15 um inside 1.0 mm is worse than both in the
  closed share (0.212).
- So the answer to "which vessels stay": the vessels a fundus photograph shows, everywhere; near the fovea
  also their thin ends down to 15 um, because that is where real pictures still show vessels. The cut of
  20 um everywhere is one parameter away (`cut_um = cut_inner_um = 20`) and is the better choice if flow and
  crossings count for more than the counts on circles.

### 3.2 Over what length a stem gives its blood away

At 1.2 mm2 per mm and a tip share of 0.5 a stem that begins with the blood of a 20 um vessel is 150 um long
and ends at 14 um; one that begins at 12 um is 60 um long and ends at 9 um. Eye 6001, cut 20 or 23.5 um:

| | closed share | spokes 0.6 / 0.8 / 1.0 / 1.2 | kept length, crossings | pressure needed (mmHg) |
|---|---|---|---|---|
| 1.2 per mm, tip 0.5 (three builds) | 0.148, 0.150, 0.156 | 1 / 2 / 8 / 9 to 11 | 2.88, 4 | 74 (61 with the entries of 3.4) |
| 0.6 per mm (cut 23.5; beside 0.155, 83) | 0.214 | 2 / 2 / 7 / 8 | 3.15, 7 | 72 |
| tip 0.2, a thin tail (cut 23.5) | 0.189 | 1 / 2 / 5 / 9 | 2.65, 2 | 87 |
| 2.4 per mm (cut 20, with entries; beside 0.150, 61) | 0.232 | 1 / 2 / 5 / 6 | 2.65, 3 | 66 |
| tip 0.7, a stub (cut 20, with entries) | 0.223 | 2 / 3 / 5 / 7 | 2.83, 4 | 63 |

Longer stems buy a little label length and close the picture; shorter ones take two or three spokes on eye
6001, not on eye 6002 (1 / 2 / 9 / 7 against 2 / 1 / 10 / 8), and cost pressure. One eye's closed share cannot
carry a choice between 1.2 and 2.4; what is firm is that no long thin pipe is needed: the thin-twigs
experiment's cap on the lumen took a quarter to two fifths of the blood from the beds (its statement), a
stem of 70 to 150 um with its own entries to the beds takes none (3.4).

### 3.3 What the stems look like in a picture

- Under the chain a stem is a short bright stub on its trunk (sheets, section 9). The harness's probe that
  leaves every drawn piece under 20 um out of the drawing (cut 20 um, eye 6001, so: the stems) reads closed
  share 0.173 against 0.150 with them: **the stems do not close the picture**. But spokes 1 / 0 / 4 / 5 without
  them against 1 / 2 / 8 / 9 with, and bright lines at 0.60 of the plateau 2 / 5 / 9 / 16 against 3 / 8 / 15 /
  22: **about half of the spokes that are left on 1.0 and 1.2 mm lie on stems.**
- A swing of the stems (8 um, wavelengths 60 to 180 um, growing over the first 60 um) moved neither the spokes
  nor the straight radial lines on three eyes. A stem is too short for its own straightness to count (the
  counters ask for 150 to 200 um); it counts where it runs on from a radial trunk and makes the trunk's line
  longer, or leaves it towards the fovea.
- The probe without the nerve fibre bed changed nothing (spokes 1 / 2 / 7 / 9): the spokes are not that bed's.

### 3.4 How the bed carries the blood on: speeds, pressures, ways

Flow is the harness's: the judge's solve, case A (the demand of the tissue enters at the nearest arterial
root). Because the stems have a role index of their own they are **solved as part of the bed** with their
tapering lumens; the roots are where stems leave kept vessels (5.5 arterial and 9.3 venous per mm2 in eye
6001, against 40 and 39 places on the node table's twigs). This is the harder reading for this design and the
honest one.

- With the generator's own entries (cut 20 um, eye 6001): the solve needs 74 mmHg at the arterial roots where
  the tree has 49 (generator beside the whole node table: 64 against 46). `work/pressure_parts.py` and
  `work/funnel.py`: capillaries use 62 % of the pressure, the vessels between beds 20 %, the stems 15 %; 71 % is
  used in the 16 % of the length in which red cells run faster than 2 mm/s. The blood of a stem entered the
  deeper beds through as few vessels as the blood of one twig of the node table.
- With more entries (section 1, step 11): 61 mmHg (highest root 91 instead of 125), speeds near the fovea 1.12
  instead of 1.46 mm/s. Delivered design, four eyes: needed less available 21.6 mmHg (generator: 32.0), less
  than the generator's in three of the four eyes (20.3 / 16.8 / 37.8 / 11.4 against 17.9 / 28.8 / 51.7 / 29.5:
  in eye 6001 it is more), highest root 168 against 614, venous roots that give blood 0.002 against 0.042,
  mean speed near the fovea 1.15 mm/s against 0.87.
- Where the pressure of the delivered network of eye 6001 is used (`work/out/pressure_parts_final_6001.txt`):
  capillaries 53 %, the stems 22 %, the short arterioles and venules and the vessels between beds 22 %. Of the
  stems' share, 14 % of the whole is used in the 2.2 mm of stem thinner than 10 um: stems that begin thin and
  end with half of their blood at 8 to 9 um, while the solve sends the demand of the nearest tissue through
  them whatever their size.
- **Tried last and not taken** (flow only, `work/out/v1_*`): a floor on the lumen of a stem at the lumen of the
  vessel that leaves its tip (1.58 and 1.75 capillary lumens, 10.4 and 11.5 um; `floor_lumens`). Pressure
  needed 69.6 -> 64.9 mmHg (eye 6001) and 84.3 -> 77.7 (eye 6003), SD over mean of the superficial speeds 1.59 ->
  1.31 and 1.74 -> 1.41; but F6 1.12 -> 1.25 and 1.07 -> 1.16, and in eye 6003 the venous roots that give blood
  0.009 -> 0.017. Two rows better, two worse, no picture measured: it is in the code, off, for whoever moves
  the design on.
- The way of the blood from the kept artery to the kept vein is 0.89 mm in the median (generator: 0.53 mm
  from twig to twig); the shortest way through the superficial bed 0.74 mm (0.44). The beds carry the blood
  about 0.35 mm farther.
- Not mended: the pressure is still above what the tree has; SD over mean of capillary speed 1.59 / 1.18 / 1.19
  (generator 1.39 / 1.16 / 1.09; at most 0.90 / 0.90 / 0.95); a tenth of the capillary length runs below a tenth
  of the mean speed (as before); F6 above its tolerance (0.62 -> 1.08 on four eyes; places closer together on
  the stems or fewer landings did not move it, log 19:24).

## 4. Labels: which vessels are arterioles and venules, and why a grader would agree

- **Arteriole or venule of the labels**: every drawn piece (role 0 or 11) whose average lumen is 15 um or
  more: the kept rows of the node table, and the first part of a stem as long as it is that wide (0.3 to
  0.4 mm/mm2 in the ring). A grader marks what stands out as a continuous line wider than the bed, and under
  the chain that is what these pieces are; the thick beginning of a stem is the short side branch a grader
  draws on a trunk. The label cut of 15 um is the specification's; the harness counts by it.
- **Pathway vessel** (not in the labels of large vessels): the part of a stem under 15 um, down to its tip. It
  has the type of its tree (kind 1 or 2).
- **Capillary or vessel of the beds**: everything else, as the generator labels it. Beyond the tip of a stem
  the blood runs in capillaries of the superficial bed (capillary lumen, the bed's course, part of its mesh,
  kind 3) and in the generator's vessels between the beds.
- **What the labels then hold** (3 x 3 mm; four eyes): 2.80 mm/mm2 of kept vessel (2.94 / 2.63 / 2.85 / 2.76)
  and 6.2 crossings (1 / 9 / 6 / 9); graders mark 4.4 mm/mm2 and 17.2 +- 8.4 crossings on ROSE-O and 2.8 mm/mm2
  as "large vessels" on OCTA-500 (published label statistics as the specification cites them). So the length
  is OCTA-500's and short of ROSE-O's, and the crossings are below the specification's tolerance of 10 to 28
  in three of four eyes.
- **Why this is not mended by another cut.** On these trees the crossings among kept vessels are crossings
  of long, thin, radial arterial and venous vessels of 15 to 20 um, and exactly those close the picture (3.1).
  A real picture has 4.4 mm/mm2 of marked vessel with only 14 vessels on the 1.2 mm circle; these networks
  have 2.8 mm/mm2 with 15 to 20 drawn pieces of 15 um and more on that circle (20 / 15 / 19 / 15): real marked
  vessels have nearly twice the length per vessel that crosses the circle. That length lies in side branches that run across, not
  towards the fovea, and the node tables do not have them. The labels of a network are exact for its picture;
  what is short is the eye, not the labelling.

## 5. Where the beds are fed and drained now

- **Superficial bed**: at places on the nodes of stems (and of the kept twigs near the fovea), at the tips of
  stems, where a capillary grows into a stem thinner than 15 um, at the terminal ring where a twig reaches it,
  and (venous side) at the generator's spare places on veins of 15 um and more. Eye 6001: 12.3 places per mm2
  on drawn arteries (generator: 41.1), 76 % of them on pieces under 15 um and all under 20 um; 18.8 per mm2
  on drawn veins (41.2), 58 % under 15 um, 89 % under 20 um. No place stands on a kept artery of 20 um or more
  (its sleeve), as before.
- **Intermediate and deep bed**: at the tip of every stem: one descending arteriole (14.4 um) to a hub with
  six short arterioles in a plane of the intermediate bed, and one arteriole (10.4 um) to each of up to six
  landings in the deep bed; venous stems by the generator's kinds (S, SI, SID, ID, I, D, SD): the venule of
  the intermediate bed with five short venules, the ascending venule of the collecting venule of the deep bed.
- **In the flow solve**: the roots are the feet of the stems on kept vessels and the few places on kept
  vessels themselves: 5.5 arterial and 9.3 venous per mm2 of what is saved. Shown by the flow rows: every
  piece that is not drawn has a pressure (share without: 0.0000 in all four eyes), every piece of every stem
  carries blood (the saved solve of the delivered network of eye 6001: 1,103 stem pieces in the field, none
  without flow; all 121 stem tips in the field have a vessel of a bed on them; 10 of 90,461 pieces of the beds
  carry none), no venous root gives blood in three of four eyes (eye 6003: 0.009).
- Pathways per mm2 of the ring (stems where they leave a kept vessel): 6.0 arterial and 5.7 venous (four
  eyes; generator 8.3 and 8.5; An 2020 and Cabral 2022: 9 to 11.6 and 10 to 11). Fewer than real and fewer
  than before: a stem stands for a small tree of twigs of the node table.

## 6. The rules

- **A function of the tissue.** The drawn table is made from the node table and the traits of the eye alone:
  no field, no box, no order of building, no generator with state; the lumen of a stem is a function of the
  flows of the node table; nothing is read from a flow solve. Hashes: none are used by the design itself (the
  swing, which is off, would use a field of plane waves whose numbers are hashes of whole numbers).
- **Reach.** A kept row needs its ancestors (a chain of the tree, not a distance in the tissue); a stem
  depends on the rows of the node table along its own course, at most 202 um from its foot in the eyes built.
  Because the table is made for the whole eye before any field is laid (1 s for the 61,000 rows of an eye),
  no field can cut a chain.
- **Tested** (`final/`): the harness's rule test (3 mm at the fovea, 4 mm about (0.5, 0), 3 mm about
  (0.137, -0.291), each built in a process of its own with another hash seed, compared piece for piece by the
  judge's `same_tissue.compare`) on eye 6001 and on the two eyes that no parameter was chosen on, 6101 and
  6102; and eye 6001 as a 6 mm field against its 3 mm field (`work/compare_fields.py`, the same comparison).
  **No piece, lumen or label differs in any comparison, in the field proper and over field and margin**:
  93,733 pieces of the 3 mm field proper in eye 6001, 75,728 in eye 6101, 83,345 in eye 6102; 3 mm in 6 mm:
  93,733 in the field proper and 153,065 over field and margin. The generator's own check of its removal of
  vessels on no way (a box 0.3 mm smaller) decides no piece otherwise in the four delivered fields. What the
  test cannot say is in the harness's README: three fields are a demonstration, not a proof of a bounded reach.
- **Cost.** The drawn table 1 s per eye; a 3 mm field 16 to 26 s on the shared machine at a load of 5 (the
  generator: 12 to 18 s; the short vessels at hubs and landings are more), 0.37 to 0.45 GB; the 6 mm field 56 s
  and 0.64 GB.
- **The fundus picture.** Every row of 23.5 um of average lumen or more is a kept row with the same place,
  radius, type, flow and parent: 26,016 of 26,016 in eye 6001, and all of them in eyes 6002 to 6004, 6101 and
  6102 (`work/check_fundus.py`, `work/out/check_fundus.json`); the node table itself is the same before and
  after (checksum); no piece of a stem is wider than the row of the node table on whose segment it lies. An
  eye has 3,100 to 3,300 stems, 300 to 313 mm of stem where 2,070 to 2,150 mm of rows are not kept.

## 7. Files of the bed generator that were changed

The copy is `octa/macula/bed_proto_snapshot` as taken; `md5sum -c work/md5_start.txt` in `proto/` shows three
changed files.

| file | change | why |
|---|---|---|
| `plan.py`, `eye_plan` | one call, `nodes = dissolve.apply(node_table, traits)`, after the traits are read; the returned plan also carries `node_table`, `stem`, `origin`, `stem_base_um` | The drawn table takes the place of the node table for everything the generator knows of the trees. |
| `assemble.py`, `make` | `params = dissolve.bed_params(params)`; the role of stem pieces set after the build; `roles`, `tree_roles`, `dissolve` in the description | The design's parameters of the beds; a role of their own for the stems. |
| `assemble.py`, `tables` | a stem counts as a drawn vessel where loose ends of the beds are taken out | Otherwise a capillary that ends on a stem would be taken for a blind end. |
| `assemble.py`, top | `import dissolve`, `STEM = len(ROLE_NAMES)` | The role index 11. |
| `grow.py` | `CACHE` is `../eyes` | Grown eyes are kept in this folder. |
| new: `dissolve.py`, `build.py` | the design; the command | |

**Which functions of the generator the layer calls or replaces** (the coordinator's note of 18:47 asks for
it; the second version of the generator, `octa/round3/combined/`, was not opened here).
- *Replaces*: none. It changes what one function returns: `plan.eye_plan(seed)` gives the plan of the drawn
  table instead of the node table's. Everything the generator knows of the trees it reads from that plan (`x`,
  `y`, `parent`, `radius`, `vtype`, `children`, `twigs`, `terminals`, `pattern`, `unit_flow`, `vortex`,
  `vortex_weight`, `carried`, `table.attrs["anat"]`), in `field.build`, `field._crossings`,
  `field._radial_capillaries`, `assemble.solve` and `assemble.make`; of those only `assemble.make` is touched
  (the table above), the others read the drawn table without knowing it.
- *Calls*: `assemble.make` (from `build.py`), which lays `dissolve.bed_params` under its `params`; nothing else.
- *Does not use* `field.drawn_pieces`: that hook must return as many pieces as it is given, and this design
  takes rows away and adds the nodes of stems, so it has to act one step earlier, in the plan. The hook stays
  the identity.
- *Leans on*: the generator setting its places on the terminal unbranched stretches of the plan (`twigs`) and
  its ties at the tips of the plan (`terminals`): the stems are those stretches and tips now. The note says
  the second version grows the superficial bed "from places on the thin twigs and from the ring": in this
  design those places stand on the stems, 12 per mm2 on arteries where the node table's twigs gave 41
  (section 5), and the flow rows of section 3.4 are measured with exactly that.

`field.py`, `beds.py`, `bedgrow.py`, `sprout.py`, `wire.py` and the rest are the generator's, byte for byte.
To move the design onto the refined generator: copy `dissolve.py` and `build.py`, make the one call in
`plan.eye_plan` and the changes in `assemble.py`; check that the refined generator still takes its trees
from `eye_plan` alone and that role 0 is still the only "drawn" index its own code tests (the stems are role
0 inside `field.build` and get their own index only when the tables are written).

## 8. What section 4 of the specification, and the sections it touches, would have to say

**Section 4 (the thinnest drawn twigs), in the place of its decision.** "A segment of the node table is *kept*
when its flow is at least the cut at its place and its parent is kept; the cut is the flow of a lumen of
23.5 um in an eye of average calibre (`stem_cut` = 0.50 mm2 of tissue) farther than 1.2 mm from the fovea and
falls linearly to 0.205 mm2 (15 um) at 0.8 mm. A kept segment keeps course, lumen, type and flow. A segment
below the cut whose parent is kept begins a *stem* (role 11): it follows the course of the node table, hands
`stem_give` = 1.2 mm2 of tissue of blood per mm to the superficial bed, has the lumen that the eye's own law
of lumen against flow gives the blood it still carries, shares what is left at a fork as the node table
does, and ends where it carries `stem_tip_share` = 0.5 of what it began with. Rows of the node table beyond the
end of a stem are not drawn; no row of the node table is changed. The drawn table is made once per eye. A stem
differs from a kept vessel as a pathway vessel did: no capillary-free zone below 15 um, places on its nodes,
its tip is the tip of a pathway. In the labels a piece of a kept vessel or of a stem with 15 um of average
lumen or more is an arteriole or venule; the thinner part of a stem is a pathway vessel." The table of E5 gets
a row for this cut (eight eyes are to be counted; four here): crossings 6.2, kept arterioles and venules across
the 1.2 mm circle 9.2 and 9.8, kept length 2.8 mm/mm2, stems per mm2 6.0 and 5.7. And the
sentence "at 15 um three of the four numbers are met" goes: at this cut the number of pairs is met and the
other three are not, and the reason is given: the vessels of 15 to 20 um that carry the crossings are what
closes the picture (the continuity experiment and section 3.1 here).

**Section 1.3 (exchange format).** A role "dissolving stem"; `tree_node` / `tree_segment` of a stem piece name
the row of the node table on whose segment it lies (`origin` in the prototype's plan); the description carries
the parameters of the rule.

**Sections 3.2, step 3, and 3.3 (capillary-free zone).** A stem is a terminal twig for the sleeve: none under
15 um, whole from 20 um. Unchanged in words; the vessels it applies to are now stems.

**Section 3.4 (depth of drawn vessels).** Unchanged: stems are drawn vessels at the depth the section gives a
thin vessel; nothing dives. Step 1 cuts the drawn table, not the node table, into pieces.

**Section 5.1 (places) and 5.2 (pathways, ties).** "A pathway is a stem with its branches; its tips are the
tips of its branches." The kinds of venous pathways are drawn as before, by a hash of the name of the pathway
(the prototype keys it by the tissue site of the tip row, or by its row number in the drawn table). The number
of landings of a feeding pathway and of short vessels at a hub goes with the blood the pathway carries
(`flow_per_landing` 80 pL/s, up to 6; 6 / 5 / 3 short vessels): a pathway now carries 0.2 to 0.5 mm2 of tissue
where a twig carried 0.1. `tip_reach`, `tie_reach` and the rule "a piece of a pathway vessel is preferred" apply
to stems. The rig's sentence that "the twigs below the cut are what makes the wiring work: 58 to 66 % of the
feeding cells end on the tip of one" has to be measured again on stems: there are 6 per mm2, not 8.4.

**Section 5.4 (flow).** The stems are part of the solve; the roots (rule 5) are the feet of the stems; the
demand of a feeding cell enters at the foot of its stem. The pressures the tree has are read at the feet.

**Section 6 (independence of the field).** The drawn table is one more thing that is made per eye.

**Section 7 (targets).** G1 (crossings 10 to 28) and the kept length of 4.2 mm/mm2 are not met by this rule
and cannot be on these trees together with the picture rows; either the targets are stated for the node
table's trees as a known difference from real eyes (as `docs/model.md`, section 10, does for the fundus), or
they wait for the growth engine (section 10 here). F6 needs a decision: it is out of tolerance here.

## 9. What still gives it away, and whose it is

By the numbers (four eyes unless said), and by my reading of `sheets/round3_final_triton.png` and
`sheets/round3_final_angiovue.png` (an AI vision model's):

1. **Spokes and bright lines on the outer circles** (spokes 5.8 and 8.2 on 1.0 and 1.2 mm against 2.7 and 4.0;
   straight radial lines 4.5 and 5.5 against 1.6 and 2.1; vessels that stand out 16 and 21 against 12 and 14,
   11 of them under 26 um of apparent width on the 1.2 mm circle against 4). Half is the node table's kept
   vessels of 20 um and more (straighter and more radial than real ones: the thin-twigs verification's 3.0 to
   3.4 um rms from a line against 5.3, 76 to 84 % straight against 52 %); half lies on stems (3.3): **mine**.
   How bright a thin vessel is drawn is the instrument's and is moving; the spokes do not hang on it.
2. **The closed share is still twice the real one on the AngioVue** (0.18 against 0.09; on Triton, eye 6001,
   0.23 and 0.16 in the two forms against 0.16). Without the stems it is no lower, so what is left is the
   bed's (30 to 38 mm/mm2 of capillary in the slab where tracings of real regions hold 24 to 25, the
   coordinator's note) and the kept vessels'. **Not mine.**
3. **The bright end is short** (line at 0.5 W 5.5 against 7.6 mm/mm2 on the AngioVue; a fixed share of white,
   so weak evidence) and the labels are short (section 4): the eye has too little long wide vessel that runs
   across. **The node table's.**
4. **A stem ends bluntly** at 9 to 16 um where its blood goes down; a real side branch fades into the bed.
   Seen on the sheets, not measured. **Mine**; a thin tail (tip share 0.2) made the rows worse.
5. **The bed**: long parallel strands, a radial order round the zone, a sharp ring, where the real bed is a
   patchy mesh; the zone is larger than in the real picture beside it (the eye's trait). **The generator's
   and the eye's.**
6. **Trunks**: smooth, with few thick side branches. **The node table's.**
7. **Rings of short arterioles in the deeper beds.** With six landings a pathway's short arterioles meet each
   other: the harness's search finds 1,157 arterial pieces that close a loop in eye 6001 where the generator
   has 172. Not seen in a superficial slab; nobody looked at a deep one. **Mine** (the entries of 3.4).

## 10. What this design leaves for a change of the growth engine (reasoned from the above, not measured)

The network can take vessels away and replace them by stems; it cannot add what the trees do not have. Three
things are left that only other trees would mend: (a) 17 to 22 vessels of 20 um and more run into a 3 mm field
(18 to 25 in the node tables of the four eyes) where one reading of two abstracts gives 14 to 18, and they run
straight at the fovea; (b) the length that
graders mark lies in wide side branches that run across (twice the marked length per vessel on the 1.2 mm
circle), and with it the crossings; (c) vessels of 15 to 20 um that are long are radial. An engine whose
macular trunks are fewer, wider and tortuous and carry side branches of 15 to 25 um that leave across and end
after 0.2 to 0.4 mm would give pictures and labels at once, and the stems of this design would then be the
ends of those branches. Its cost is that every eye changes: the fundus drawings that four panels judged, the
kept eye of `tests/test_retina_engine.py`, the calibrations of calibre and its spread, and a fifth panel.
Nothing here measures what such an engine would gain.

## 11. Not done

- The capillary length of the slab is above what the generator laid in one eye of six (6101, by 6 %): the
  drive of the superficial bed was not set again after that was seen (20 minutes before the end).
- Eyes 6005 to 6008 and the count of section 4's table on eight eyes; more than one acquisition on eyes 6002
  to 6004; any other field than 3 mm at the fovea and the 6 mm field of eye 6001 (built for the rule test and
  the network rows only; no picture, no flow).
- No panel and no rater other than my own look at four sheets.
- The choice between the delivered cut and 20 um everywhere rests on four eyes and one acquisition each.
- The stems' share of the spokes was measured by a probe on one eye.
- The kind of a stem's tip is not known when its lumen is set: a venous stem that drains the superficial bed
  alone (a third of them) still ends with half of its blood at its tip.
- Four or five tips of drawn vessels per 3 mm field are left without a vessel of a bed within the generator's
  reach (its `tips_left_bare`); in the solve of eye 6001 every piece of every stem carries blood and every stem
  tip in the field has a vessel on it, the other eyes were not checked piece by piece.
- The deep slab was not rendered or looked at.
- F6, F4, F5 and the pressure: reported, not mended.
- The design was not moved onto the refined generator.
