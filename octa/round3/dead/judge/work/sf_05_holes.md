## 5. The holes (coordinator's notes of 10:35, 11:16, 12:34 and 12:49)

Measured by the first judge on the eight eyes that were built in all four states (6701, 6702, 6801 to 6804, 6921,
6922), 6 mm at the fovea; summed again by me; one number checked by a raster of my own (below). Full tables:
`judge/work/gaps_tables.md`, `judge/work/holes_tables.md`. No real picture was opened. The papers' numbers are those of
the coordinator's notes; neither judge read a paper. EVERY NUMBER OF THE MODEL HERE IS OF A GRAPH or of a mask drawn
from it (every vessel 15 um wider than its lumen, "as a picture would show it"): no instrument, no noise, no capillary
left out for slow blood. A graph measured so is more complete than any picture, and the comparison says so.

### 5.1 One definition of a gap, and what makes the largest

*Definition (first judge; `code/jd_gaps.py`):* the largest circle with its centre in a window that holds no vessel of
the view, no place inside the declared outline of the avascular zone and none on the nerve head. THE SLEEVES OF
ARTERIES ARE NOT BARRED (the builder barred them; these gaps are larger for it).

| superficial bed alone (with the drawn vessels): the largest gap, um across, median of 8 eyes (least to most) | delivered | order B | BEFORE (no bed 0, bound 0.5) | AFTER = order A |
|---|---|---|---|---|
| 6 mm at the fovea | 237 (200 to 284) | 237 (200 to 284) | 280 (256 to 332) | 301 (256 to 332) |
| 4 mm about (0.5, 0) | 206 (176 to 276) | 206 (176 to 276) | 259 (235 to 306) | 276 (235 to 311) |
| 3 mm at the fovea | 177 (158 to 233) | 179 (168 to 233) | 179 (158 to 276) | 182 (168 to 276) |
| all beds of the inner retina, 6 mm | 98 (86 to 131) | 98 (86 to 131) | 98 (86 to 131) | 101 (86 to 131) |

- **Who made the largest gap of the 6 mm field after the mend:** the bound in 2 eyes of 8 (6801 and 6803: the two wide
  parts), the absence of a bed in the graph in 3, the pattern itself in 3. In the 4 mm field: 2, 5 and 1. The builder's
  "the bound makes it in none" is not what these eyes show.
- **How many holes per 6 mm field.** The bound (BEFORE to AFTER) empties 0 or 1 place per field, and a gap wider than
  150 um stands about it in 3 eyes of 8, wider than 250 um in 2. The absence of a bed in the graph (order B to order
  A) empties 24.5 places per field in the median (21 to 38); a gap wider than 150 um stands about 10.5 of them (5 to
  14), wider than 200 um about 5.5 (2 to 8), wider than 250 um about 2 (0 to 4; in 6 eyes of 8).
- **Through all beds nothing changes:** 98 um before and 101 um after in the median; no gap wider than 150 um stands
  about any place that was emptied, in any eye.
- **Over tiles of 0.3 mm** (the rows of the second judge of round 3, 6 mm): after the mend every one of the 8 eyes has
  a tile without a single superficial capillary (the emptiest tile: 0.80 mm/mm2 delivered, 0.22 before the mend, mean
  of the eyes); the
  SD over the mean of the superficial bed over the tiles goes from 0.397 to 0.419; of the three beds together from
  0.152 to 0.157.

### 5.2 The papers' measures on the networks (the coordinator's notes of 11:16 and 12:34)

**Which vessels a view holds, by depth** (first judge, from the layer file of each network): the intermediate bed lies
ON the boundary of the inner plexiform and the inner nuclear layer (47 to 49 % of its length above it, 98 to 100 %
above a line 15 um deeper). So a device's superficial slab to that boundary holds the bed of the nerve fibre layer,
the superficial bed, the drawn vessels AND HALF OF THE INTERMEDIATE BED; the slab of Krawitz and others, 15 um
deeper, nearly all of it. "The superficial bed alone" is not what any such slab shows. Order A as built has no bed of
the nerve fibre layer at all, so each slab is also given with round 1's bed laid over the order-A network (a PROBE,
no model: an upper limit of what a bed laid afterwards could add).

**Share of the tissue farther than 30 um from the nearest centre line** (Chen and others 2021; Jeremic and others
2025), mean of 8 eyes (least to most), on the graph:

| | the papers (pictures of a superficial slab) | delivered | order B | order A, no bed 0 | order A + round 1's bed laid over (probe) |
|---|---|---|---|---|---|
| superficial bed ALONE, the 6 x 6 mm field | 8.1 +- 1.9 % (Chen); 9.85 % (Jeremic) | 11.97 (7.04 to 15.50) | 12.00 | 13.04 (7.69 to 16.51) | - |
| superficial bed alone, ring 0.5 to 1.5 mm (`jd_gaps.py`) | 3.8 +- 1.1 % (Chen) | 7.71 +- 2.25 | 7.76 | 8.06 +- 2.28 | - |
| SLAB to the boundary of IPL and INL, 6 x 6 mm | the same papers | 3.06 (2.01 to 3.91) | 3.07 | 4.85 (2.69 to 6.04) | 3.15 (2.05 to 4.01) |
| slab, outer ring inferior / superior / nasal / temporal | 3.83 / 4.62 / 0.68 / 18.58 % (Jeremic) | 1.74 / 1.55 / 0.90 / 3.84 | 1.77 / 1.55 / 0.90 / 3.84 | 4.36 / 4.37 / 3.62 / 3.95 | 1.94 / 1.70 / 0.99 / 3.85 |
| slab, mean of the ten largest deficits, outer ring inferior / superior / nasal / temporal, um2 | 8,524 / 9,904 / 2,248 / 28,235 | 4,169 / 3,757 / 2,615 / 7,327 | 4,275 / 3,757 / 2,615 / 7,327 | 9,137 / 9,501 / 7,784 / 7,412 | 4,605 / 4,054 / 2,927 / 7,327 |
| superficial bed alone, mean of the ten largest deficits, the same four rings, um2 | the same | 25,426 / 24,957 / 24,193 / 27,037 | 26,030 / 24,957 / 24,193 / 27,037 | 36,143 / 35,795 / 31,128 / 27,884 | - |
| all beds in one projection, 6 mm field | 2.7 +- 0.7 % (Chen, full retina, parafoveal ring) | 0.13 +- 0.06 | 0.13 | 0.14 +- 0.06 | - |

*A check of mine on the first judge's number* (`code/sj_far30.py`: my own raster of 4 um and distance transform, none
of the first judge's code; eye 6801, 6 mm, after the mend): superficial bed alone 11.445 % (first judge 11.426 %), the
slab 4.402 % (4.382 %).

**Closed spaces** (first judge; mask "as a picture would show it"):

| | the papers | delivered | order B | order A | order A + bed 0 (probe) |
|---|---|---|---|---|---|
| within 1 mm of the fovea, the slab: spaces above 0.03 mm2 per eye (Terada and others 2022: "none in at least half of the control eyes, 3 or 4 in about a quarter") | see left | 0.5 (0 to 2); 3 eyes of 8 with one | the same | the same | the same |
| the same, the superficial bed alone | - | 2.8 (0 to 5); 6 eyes of 8 | the same | the same | - |
| within 0.75 mm, all beds projected: mean of the ten largest, mm2 (Schottenhamml and others 2016: 0.027, SD 0.007) | see left | 0.0065 (0.0042 to 0.0098) | the same | the same | the same |
| slab + 15 um, 600 to 1000 um from the margin of the zone: mean area um2 / width um (Krawitz and others 2018: about 1,830 to 1,950 / 35) | see left | 491 / 15 | 491 / 15 | 521 / 15 | 492 / 15 |
| the 6 mm field, the slab: spaces above 0.03 mm2 per field (no paper gives this) | - | 8.5 (5 to 13) | 8.6 | 24.2 (11 to 37) | 9.5 (5 to 14) |
| the 6 mm field, the slab: the largest space, mm2 | - | 0.068 (0.048 to 0.090) | 0.068 | 0.117 (0.078 to 0.178) | 0.068 (0.048 to 0.090) |
| the 6 mm field, the superficial bed alone: spaces above 0.03 mm2; the largest, mm2 | - | 69.9; 0.148 | 69.9; 0.152 | 71.6; 0.192 (0.128 to 0.263) | - |

By a rule made after Krawitz and others as the note gives it (a space whose area AND width are 2 SD or more above
the mean of its ring of 100 um; yardstick: the delivered networks of all the eyes pooled), 27 % of the area of the
spaces within 300 um of the zone lies in spaces over the rule (10 per eye) in every state, and 28.7 % within 1000 um
as delivered against 29.6 % in order A; the paper's own controls have 2.09 % and 3.10 % by their own yardstick.

### 5.3 The plain answers

1. **Within 1 mm of the fovea the removal changes nothing** in these eight eyes: every number of the centre and of
   the inner region is the same to the last digit in all states. Where the published rules for nonperfusion were made
   (Terada: the central 2 mm; Krawitz: within 1 mm of the margin of the zone), the mend adds no hole.
2. **Seen as a device's superficial slab, with a bed of the nerve fibre layer over it, the holes that the removal
   makes are not of the kind that these papers' numbers single out.** The share beyond 30 um goes from 3.06 to 3.15 %
   of the 6 mm field where the pictures of healthy eyes have 8 to 10 %; the ten largest deficits of the inferior and
   the superior outer ring stay at about half of the pictures' (4,605 and 4,054 um2 against 8,524 and 9,904), of the
   temporal ring at a quarter; one space above 0.03 mm2 more per 6 mm field (8.5 to 9.5); the largest space is
   unchanged. The one region where the model has MORE than the pictures is the outer nasal ring (0.90 to 0.99 %
   against 0.68 %; ten largest 2,615 to 2,927 um2 against 2,248), as delivered already.
3. **Seen in the superficial bed alone, which no device shows but a label map of that bed would, they are holes**:
   about two per 6 mm field wider than 250 um (0 to 4), five or six wider than 200 um, each in a place between drawn
   vessels, most of them beyond 1.5 mm from the fovea (the share beyond 30 um rises by 0.35 points in the ring of
   0.5 to 1.5 mm and by 1.5 points in the ring of 1.5 to 3.0 mm). A circle of 301 um without a vessel is a region beyond 30 um of about 46,000 um2, a circle of 332 um
   one of 58,000 um2; the paper's outer temporal ring has 28,235 um2 as the mean of its ten largest. The pattern AS
   DELIVERED already has, in that view, ten largest deficits of 24,000 to 27,000 um2 in all four outer rings, which is
   what the pictures show in the temporal ring only; the removal raises three of the four by 29 to 43 %.
4. **So the answer hangs on what is rendered.** A picture and a label of a slab from the inner limiting membrane to
   the boundary of the inner plexiform and the inner nuclear layer, with the mended bed in it, will not show holes
   that a published rule for healthy eyes excludes, by these measures; a label of "the superficial plexus" drawn from
   bed 1 alone will, in the outer macula, and did before this mend.
5. **What these measures say of the pattern itself, apart from the mend** (as delivered and after alike): the graph is
   several times more complete than the pictures in every slab (3 % beyond 30 um against 8 to 10 %; all beds 0.13 %
   against 2.7 %; the ten largest spaces of the projection a quarter of the pictures'), which is what a graph is and an
   instrument has to take away again; the sizes of its spaces near the zone are far more unequal than the paper's
   controls by the rule above (27 % against 2 %); and its deficits do not differ between the nasal and the temporal
   side as the pictures' do (outer rings 0.90 against 3.84 % in the slab; the pictures 0.68 against 18.58 %).

The look through the instrument model that the coordinator's note of 12:49 offers: «RENDER».
