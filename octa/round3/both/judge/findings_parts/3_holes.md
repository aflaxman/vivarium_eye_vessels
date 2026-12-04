## 3. The holes against healthy eyes

**What was measured on what.** Everything here is of the 6 mm field at the fovea of simulated eyes, in the states D, A and F
(the superficial bed of G is F's to the piece, section 2.3). `code/jb_holes.py` (the first agent's; it imports the
rasteriser, the reader of depths and the labeller of closed spaces of the removal's judge unchanged, so that a number here
and a number there are one measurement). I did not write or re-implement it; I read it, made the tables again from its
records and looked at two of its drawings.

- **Views by depth** (the middle of a piece against the layer file of its network): `bed1` the superficial bed alone;
  `slab` everything above the boundary of the inner plexiform and inner nuclear layer (the device's superficial slab as
  the coordinator's note gives it for Jeremic and Terada): the bed of the nerve fibre layer, the superficial bed, the drawn
  vessels and 47 % of the intermediate bed, which lies ON that boundary; `slab10` to 10 um above the boundary (5 % of the
  intermediate bed); `slab15` to 15 um below it (Krawitz; all of the intermediate bed); `all` one projection
  (Schottenhamml). The first table below says what each view holds.
- **Two masks**: the GRAPH (centre lines one pixel of 4 um wide, drawn vessels their lumen) and a DRAWN MASK in which
  every vessel is as wide as a picture would show it (lumen + 15 um: a capillary 21 um). No instrument, no noise, no
  threshold, no capillary lost to slow blood: the published numbers are of pictures, and a picture loses capillaries and
  breaks lines, so the published numbers should lie ABOVE a graph's.
- **No number from a rendered picture.** The first agent put one rendered scan through Phansalkar's threshold and a
  skeleton and gave the measure up (it turned the noise of the dark ground into vessel: 54 % of the pixels; taken over from
  the log, not repeated). What a rendered scan shows at two holes is in section 4.

### 3.1 Eye by eye

@@run jc_holes_eye.py

### 3.2 The tables (mean (least to most) over the eyes; the full set, with deficits per mm2 and every view of every table, is `work/tables_holes.md`)

@@run jc_holes_extract.py

### 3.3 Which published rule would call a hole nonperfusion, how many such holes a field has, and where they lie

- **Terada 2022** is the one paper with a rule for a single hole: a closed space above 0.03 mm2 in a superficial slab "may
  correspond" to nonperfusion; in its region (the central circle of 2 mm, the avascular zone left out) at least half of its
  control eyes have none and about a quarter have 3 or 4. LIKE WITH LIKE (the slab, the drawn mask, within 1 mm of the
  fovea): the simulated eyes have the number in the column "within 1 mm" of 3.1 under EVERY order, the same number in D,
  A and F, because no order changes anything within 1 mm of the fovea. By this rule in its own region the orders do not
  differ and the eyes are inside what the paper's healthy eyes show.
  OUTSIDE the paper's region (no published number): in the whole 6 mm field the slab mask holds the spaces above
  0.03 mm2 of the column "in the field" of 3.1: order A has about four more per field than the pattern as delivered and
  than order first (94 in eight eyes against 59 and 62), and nearly all of the surplus lies in the outer ring, 1.5 to 3 mm
  from the fovea (59 against 28 and 28), superior, nasal and inferior (superior 27 against 10 and 14, nasal 12 against 2
  and 2, inferior 18 against 13 and 13; temporal 37 against 34 and 33). Within 1.5 mm of the fovea order A has what order
  first has (8 in eight eyes; the delivered pattern 6). The spaces that every state has lie temporal and in the corners,
  where the bed of the nerve fibre layer is thin or absent.
  In the superficial bed ALONE (which no device shows) every state has 45 to 84 such spaces per field: the bed alone is an
  open net beside every drawn vessel. That is the pattern's, not an order's.
- **Krawitz 2018**: a space is nonperfused when its area and its width are 2 SD or more above the control mean of its ring
  about the avascular zone. The paper prints no SD, so its limits cannot be applied; applied with the simulated eyes' own
  limits (the last table of 3.2) the rule flags the same share under D, A and F to within two points: within 1 mm of the
  margin of the zone the orders do not differ. The share itself (medians of 22 to 34 % of the area of the spaces against the paper's
  2.1 and 3.1 % of the ring) is not a like-with-like number: I do not know how the paper took its SD, a skewed
  distribution of spaces gives 14 to 21 % by this arithmetic whatever the eye, and the denominator is another. I pass it on
  as unexplained, not as a fault of the pattern.
- **Jeremic 2025 and Chen 2021** have no rule for a hole; they count tissue beyond 30 um of a centre line. On the GRAPH
  of the slab the simulated eyes have LESS of it than the papers' pictures in the whole field and in every region but one,
  under every order (the two deficit tables of 3.2): in the whole field a third of the published share (3.1, 3.4 and 3.0 %
  under D, A and F against 9.85 %) and four fifths of the published size of the ten largest. The one region that is over
  is the nasal outer ring (published 0.68 % and 2,248 um2 for the mean of the ten largest): the pattern as delivered and
  order first are 1.2 to 1.4 times the published numbers there (0.92 and 0.86 %; 2,704 and 2,931 um2), order A twice
  (1.40 %; 4,757 um2). In the superior and the inferior outer ring order A is one and a half to twice the other two and
  still at half of the published numbers (superior: 2.16 % and 6,503 um2 against 4.62 % and 9,904 um2).
  The yardstick the coordinator named (a deficit above 28,000 um2, the published mean of the ten largest of the temporal
  outer ring): in the slab NO eye has one under D or F; under A two eyes of eight have three (eye 6803: 37,600 and
  33,648 um2, outer ring superior, the strip of the drawing in 3.4; eye 6702: 29,712 um2, outer ring nasal, not looked at). In the
  superficial bed alone every state has 12 to 40 per field.
- **Schottenhamml 2016** (the ten and twenty largest spaces within 0.75 mm, all beds): the same under every order, and
  below the paper's (0.008 to 0.013 mm2 against 0.027).

**Read plainly.** In the view that a device has, and by the papers' own measures in the papers' own regions, the holes of
all three states are of the size and number of healthy eyes or smaller; none of the published rules separates the orders
within 1.5 mm of the fovea. What order A adds lies in the outer ring of a 6 mm field: in the superficial bed alone the
largest hole of 7 eyes of 8 is then one that only order A has (the largest circle is 270 um in the mean, 208 to 311, where
D has 226, 200 to 276, and F 224, 208 to 257), and in the slab about four more spaces per field are above Terada's cut
(11.8 against 7.4 and 7.8), with one eye in which a strip about the twigs of a drawn venule holds no capillary of either
inner bed and one in which a cell between arteries holds none (3.4). The coordinator's arithmetic holds in kind: the circle
of 311 um of eye 6803 goes with a deficit of 186,816 um2 in the superficial bed alone and of 37,600 um2 in the slab.

### 3.4 Three drawings looked at (I am an AI vision model; drawings of simulated networks made by `jb_holes.py`, a window of 1.2 mm about the largest circle of the superficial bed; `pictures/holes/`)

- **Eye 6803, about (1.38, 1.95) mm, outer ring superior** (`e6803_bed1_largest.png`): a strip between two arteries in
  which a drawn vein forks into two twigs. Under D and F the strip holds loops of the superficial bed and capillaries of
  the bed of the nerve fibre layer about the twigs. Under A it holds NEITHER above the IPL/INL boundary, over about 0.5 by
  0.35 mm: the two venules stand in bare tissue, with a few fragments of the intermediate bed. Below the boundary the
  three states are the same.
- **Eye 6801, about (0.56, -2.18) mm, outer ring inferior** (`e6801_bed1_largest.png`): a cell closed in by drawn arteries
  on every side, with an arteriole that ends in it. Under D and F it is filled with loops of the superficial bed and
  capillaries of the bed of the nerve fibre layer; under A the whole cell is empty of both, about 0.6 by 0.7 mm.
- **Eye 7115, about (1.96, -2.82) mm, the inferior corner** (`e7115_bed1_largest.png`): under A the loops of the
  superficial bed are gone between an artery and two venules, over about 0.3 by 0.4 mm, and capillaries of the bed of the
  nerve fibre layer cross the place: a hole of the superficial bed alone, none of the slab.

As far as I know without a paper in hand (none of the five gives the width of the capillary-free zone beside an artery),
a real macula has such a zone of some tens of micrometres beside an artery, none about a venule, and no bare cell of half
a millimetre between arteries. The first two places are what a reader of the label would take for a small area without
perfusion; a reader of a picture only if the picture resolved the capillaries there, which the one rendered 6 mm scan at
12 um a pixel hardly does (4.4). All three places lie 2.2 to 3.4 mm from the fovea: outside a 3 mm field.
