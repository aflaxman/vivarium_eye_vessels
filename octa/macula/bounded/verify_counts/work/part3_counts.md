## 3. The counts again (item 2)

All with `code/vmeasure.py`, which imports nothing of the colleague's code or of the earlier check's (the
anatomy card is the package's own `read_network`, `fovea_clearance` and `targets`). The eyes are WHOLE runs of
the engine's public functions in fresh processes (`code/vgrow.py`: `plexus.run(seed, params)`,
`geometry.vessel_nodes(state)`), not the colleague's copy-and-close. Sixteen eyes, chosen before anything was
run: the six that nobody has used (3001 to 3006) and ten of the judging eyes (0, 7, 2001, 2004, 2006, 2009,
2011, 103, 104, 108: six that the answer names for something, four that it does not). Every table per eye:
`tables/fresh_all.md`, `tables/judge10_all.md`, `tables/all16.md` (64 tables each); pooled counts:
`tables/totals.md`.

### 3.1 Mine against the colleague's, on the ten judging eyes

{{file|tables/mine_against_theirs.md}}

Sixty eye-variants (fifty where the unchanged eye has no counterpart). **Every quantity that has one
definition is the colleague's number, to the last digit**: the tail, the card, the held vessels, the
directions of the thin rows, the supplying vessels and their side branches, the rows across the circles, the
straight rows, the counts of the invariants, the number of rows of every table. Where my number is not the
colleague's, I know why:

- **Drawn length per area** (largest difference 0.054 mm/mm2, 0.9 %): I cut every row at the ring (pieces of
  5 um or less); the colleague's number is the check's `strange.from_table`, which gives a whole row to the
  ring its middle lies in.
- **Bare tissue** (largest difference 0.21 percentage points): my grid is 10 um and the rows are sampled every
  5 um; the check's `voids.measure` has a grid of 20 um and samples of 10 um. One count sits on the limit: eye
  2001 under B-, ring 0.8 to 1.5 mm, 3.01 % by my grid and 2.86 % by the colleague's (unchanged: 1.80 % and
  1.64 %), so "above 3 % in no eye" under B- is "in one eye of ten" by mine. The mean of B- is below the
  unchanged eye's by either grid.

That my implementation gives the same digits says that the definitions were unambiguous and that the
colleague's numbers are not an artefact of the copy-and-close or of the check's code; it does not say that
the definitions are the right ones.

### 3.2 The held vessels, channel by channel, and the territories

A held channel is a tissue site with a parent whose channel carries 0.485 mm2 or more in the UNCHANGED eye
(the state, both systems); "within 2.4 mm" is the place of the site. The territories are by my own walk
(`vmeasure.first_held`: for every site of the eye the first held site on its way to the root, in the unchanged
eye and in the variant, always with the held set of the unchanged eye).

{{file|tables/totals_all16.md}}

- **B- and B0, on the six fresh eyes as on the ten judging ones**: every held channel of the whole eye keeps
  its parent (74,634 of 74,634) and its flow (largest relative difference 5.6e-16; 95.2 % and 96.0 % equal to
  the last bit); none falls below 0.485 mm2, none is added anywhere in the eye; of 32,491 thin sites within
  2.4 mm none hangs on another held channel, and no site of the whole eye does; no site beyond 2.4 mm has
  another parent. What the stage does under the bound: 15.9 % (B-) and 10.2 % (B0) of the thin sites within
  2.4 mm take another parent inside their territory.
- **B\***: every parent kept, none below 0.485 mm2, none added; 12.6 % of the held flows within 1 % and 50.2 %
  within 10 %; the largest change 0.300 in every eye that reaches it; 28.9 % of the thin sites hang on another
  held channel.
- **S** on the fresh six: 24.4 % of the held channels fall below 0.485 mm2 and 5.8 % below 0.07 mm2, 2.1 % keep
  their flow to within 1 %, 339 channels become photograph-wide (56 an eye); on all sixteen 27.4 %, 7.1 %,
  2.7 % and 66 an eye. The colleague's numbers of the 22 judging eyes (26.9 %, 6.9 %, 3.2 %, 63) repeat on eyes
  nobody had used. Five held channels of eye 2004 have another parent under S and S0 (the engine's closing
  step after the studied stage), as the colleague says; in no other of my sixteen eyes.
- The territories themselves (`tables/territories.md`, sixteen unchanged eyes): the colleague's description
  repeats (section 2.6).

### 3.3 What the bound does not hold: the rows of the node table

The answer says it (its section 5.3, and point 9 of its summary): the flow of a channel is held, the row
that the geometry draws for it is not. My numbers of the same thing, on other eyes and by other code, are the
lower half of the table of section 3.2 (rows matched by site and type, unchanged table against the variant's;
pooled, all sixteen eyes; per eye in `tables/all16.md`): under B- and B0 none of 5,743 rows of held channels
is gone; 170 and 116 (3.0 % and 2.0 %) have another lumen by more than 1 %, 57 and 39 by more than 10 %, the
largest by 37 %; 243 and 187 (4.2 % and 3.3 %) lie more than 10 um from where they lay, 8 and 6 more than
50 um, 3 and 3 more than 100 um.

The colleague's shares for the strict bound (3.0 % and 2.1 % off by more than 1 %, 0.9 % and 0.7 % by more
than 10 %, largest 37 %, 4.3 % and 3.4 % moved by more than 10 um) repeat. Three things I add:

1. **Under the strict bound a photographed vessel can be drawn a tenth of a millimetre from where it was.**
   Eye 3005 (fresh), B- and B0 alike: an artery of 40 um at 2.1 to 2.3 mm from the fovea (three rows of 39.7,
   41.2 and 39.9 um) lies 127, 104 and 80 um from its place in the unchanged table, and a vein of 29 um
   184 um; parents and flows are the same in state and table (`code/vinspect.py 3005 Bm`). The colleague's
   largest is 237 um (eye 2008). This is not a sliding foot: a foot moves at most 0.45 of its plexus edge
   (`slide_cap`; about 58 um where this artery runs), and these are rows of sites along a trunk. They lie 37,
   127 and 116 um from their own tissue sites in the unchanged table and 164, 68 and 105 um under B-: the
   geometry draws this stretch well off the plexus either way, and draws it elsewhere when the thin vessels
   round it are others. The answer names "a pair" or "a
   crossing" as the cause in one clause of its section 5.3 and shows nothing for it, and its summary names
   the sliding feet only. I did not trace which rule of `geometry.py` it is either. What I did show (`code/vbits.py 3005`, `work/bits.jsonl`): it is not the
   last bit of the held flows. B- drawn again with the held flows of the unchanged eye bit for bit (202 held
   channels of that eye differ in bits) is B- to within 3e-8 um; so it is the thin channels AROUND a held vessel
   that move its drawing. In all sixteen eyes 8 (B-) and 6 (B0) rows of 5,743 move by more than 50 um, six and
   five of them in eye 3005; in the other fifteen eyes no row of a held channel moves by 100 um.
2. **Under the strict bound the lumen of a wide row near the fovea can change by 9 %, and one crosses 40 um.**
   Of the 713 rows of 30 um and more within 1.5 mm, 13 (B-) and 5 (B0) have another lumen by more than 1 %,
   the largest 9.1 % (eye 2004, an artery at 1.38 mm: 31.3 -> 28.5 um); in the same eye a vein at 1.46 mm that
   was 38.2 um is 40.3 um under B-, and a vein 0.39 mm from the fovea is 34.8 um where it was 33.2 um
   (`code/vwide.py 2004 Bm`; in each the channel carries the same flow in both states, and one of the two
   tables draws its row at another flow). The count of the tail did not move in any of the sixteen eyes (section 5), so
   this is a threshold that was not met, not one that cannot be. The cause, traced in one case
   (`code/vwidest.py 3006 Bm`): the widest row within
   0.8 mm of eye 3006 is 28.9 um unchanged and 31.2 um under B-; its channel (artery, site 7311) carries
   1.6628 mm2 in both states and has the same three children by number; in the unchanged TABLE the row carries
   1.2471 mm2, because the foot of a bush of 0.416 mm2 lies before it, under B- that bush hangs on another
   child of the site and its foot lies behind. That is the colleague's explanation, and it is right for the
   lumens.
3. **"No photographed row is lost" is true of the rows; 26 of them (B-) are no longer photograph-wide in
   the table.** Rows of held channels whose flow in the table was 0.485 mm2 or more and is less: 26 (B-), 15
   (B0), 50 (B\*) of 5,743, against 1,168 under S. The length of rows within 2.4 mm that are photograph-wide in
   the table is 99.9 % of the unchanged eye's under B- and B0 in the mean (least eye 98.9 %), 99.5 % under B\*,
   89.8 % under S.

By the way, and not a matter of the variant: the UNCHANGED eye 3005 drawn again with every flow replaced by
the correctly rounded sum of the same demands (3,646 flows differ in their last bit) moves six rows of sites
by more than 1 um and one by 10 um (`work/bits.jsonl`). The geometry decides something on a comparison of
flows that a last bit can turn. CLAUDE.md says that a node table is not the same on every processor; this is
the same thing on one processor.

### 3.4 The direction of thin rows, the drawn length, the bare tissue

Rows under 15 um whose middle lies 0.8 to 1.5 mm from the fovea; shares of their length. Fresh eyes:

{{fresh|Thin rows (under 15 um, 0.8 to 1.5 mm): share of their length within 30 degrees}}

{{fresh|Thin rows (under 15 um, 0.8 to 1.5 mm): share of their length more than 60 degrees}}

On all sixteen: within 30 degrees of the radius / more than 60 degrees off: U 0.50 / 0.19, S 0.11 / 0.63 (more
than 0.50 round the fovea in 15 of 16 eyes; the sixteenth, 3006, has 0.48), S0 0.25 / 0.42 (3 eyes above 0.50),
B- 0.42 / 0.25, B0 0.47 / 0.22, B\* 0.29 / 0.42 (no eye above 0.50; greatest 0.49). The colleague's means of 22
(0.50 / 0.18, 0.11 / 0.62, 0.25 / 0.42, 0.42 / 0.24, 0.47 / 0.21, 0.30 / 0.41) repeat.

{{fresh|Drawn length per area, 0.8 to 1.5 mm}}

{{fresh|Drawn length per area, 1.5 to 2 mm}}

{{fresh|Tissue farther than 150 um from the axis of any drawn vessel, 0.8 to 1.5 mm}}

{{fresh|Tissue farther than 150 um from the axis of any drawn vessel, 1.5 to 2 mm}}

Fresh six, inner / outer ring: S thins the drawn macula by 12 % and 21 %, S0 by 18 % and 25 %, B- by 4 % and
3 %, B0 by 4 % and 3 %, B\* by 10 % and 17 %; more than a tenth below the unchanged eye in the outer ring: S 6
of 6, B\* 6 of 6, B- and B0 none. Bare tissue above 3 % in the outer ring: U none, S 4 of 6, B\* 3 of 6 (3003:
5.1 %, where the unchanged eye has 1.3 %), B- and B0 none. All as the colleague found on the judging eyes.

### 3.5 Three, and a fourth, of the quantities the stage was built for

Fresh eyes; the definitions are the study's (vessels of 20 um and more whose row crosses the 1.5 mm circle
inwards; their side branches over 1.2 mm along the child of the larger flow; rows that hit a circle; straight
and aimed: within 20 degrees of the radius and at most 1.03 times the chord over 200 um), the code is mine.

{{fresh|Vessels of 20 um and more into the 3 mm field}}

{{fresh|Side branches per mm of a supplying vessel}}

{{fresh|Rows across the 1.2 mm circle}}

{{fresh|Straight rows aimed at the fovea on the 1.2 mm circle}}

- **S does what it was built for on eyes nobody had used**: fewer supplying vessels in 6 of 6 (24.2 -> 17.0),
  more side branches in 6 of 6 (3.17 -> 5.02 per mm), fewer rows across 1.2 mm in 6 of 6 (49.5 -> 29.5),
  fewer straight rows in 6 of 6 (15.5 -> 7.7).
- **The strict bound gains none of it**, as the colleague says: supplying vessels 24.2 -> 24.7 (B-) and 24.5
  (B0), side branches 3.17 -> 2.93 and 3.06 per mm (fewer under B- in 6 of 6), rows across 1.2 mm 49.5 -> 45.5
  and 46.8, straight rows 15.5 -> 15.7 and 15.5.
- **B\***: rows across 1.2 mm 49.5 -> 38.0 (S 29.5), straight rows 15.5 -> 11.7 (S 7.7): about half of S's fall,
  as on the judging eyes. One difference in size from the answer: on the fresh six B\* has fewer supplying
  vessels than the unchanged eye in 6 of 6 (24.2 -> 22.2), where the 22 judging eyes had 24.1 -> 24.2 (fewer
  in 4, more in 10). On my ten judging eyes it is 23.8 -> 23.1 (fewer in 3, more in 2). "Nothing of the
  supplying vessels" is the judging eyes; over all 28 eyes that either of us measured it is fewer in 10 and
  more in 10, by a few vessels either way (eye 2009: 34 -> 27). No count of this size carries a statement
  about B\* and the trunks in either direction.
