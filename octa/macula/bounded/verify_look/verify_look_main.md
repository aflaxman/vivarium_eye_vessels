# The bounded variant, checked by looking and by its cost at fundus and at OCTA scale

Written on 4 December 2026 between 02:45 and @@END@@ UTC by one agent (an AI model) that had no part in the
build. Everything is under
`/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/bounded/verify_look/`
(below: `verify_look/`); the work under test is `bounded/build/` (below: `build/`; its answer:
`build/bounded_answer.md`). Nothing outside `verify_look/` was written; no file of the colleague, of the
study or of its check was changed. My side of the check: what an eye looks like, and what the variant costs
at fundus and at OCTA scale. The rule, its code and its invariants are another checker's side and were not
checked here. **Every judgement of a picture below is mine, an AI vision model's.** No person and no panel
has looked at anything. No real picture was opened by me and none is in a sheet.

U is the unchanged engine, S the studied stage, B- and B0 the strict bound (thin template -1 and 0), B\* the
bound with a slack of 0.3. The colleague recommends none outright; the one they call "fit to go in as an
option that is off, for trials at OCTA scale" is B\*. So items 2 and 3 of my task are U against B\*.

## 0. In short

**What I did.** Grew every eye myself by whole runs of the engine's public interface (the colleague's caches
were deleted before I began); drew my own sheets of twelve eyes (six judging eyes of my choice, four of
them never drawn by anybody, and the six fresh seeds 3001 to 3006) under U, S, B-, B0 and B\* at three
scales, looked at all 180 panels and counted what I saw; ran the package's report for U and B\* and drew
the eight eyes as the labeller's masks, with the unchanged eye in another hand as the floor; built the
3 mm capillary network of five eyes (four of them fresh) on the trees of U and of B\* and measured them
with the harness, three acquisitions for four of the networks; and looked at the harness's own OCTA
pictures of two fresh eyes, which nobody had done.

**What stands** (each with its evidence in the section named).

1. *The eyes behind the colleague's tables are the eyes the code grows.* 38 of 38 eye-variants that both of
   us grew are equal in every leaf of state and node table, mine by a whole run, theirs by copy-and-close
   (section 1). With every new parameter at its default the copy grows the pinned engine's eye on two fresh
   seeds, one of them an eye that keeps a shared edge (3003), which none of their thirty eyes was.
2. *Their numbers on my side reproduce.* For my six judging eyes my own counts equal theirs in 30 of 30
   eye-variants for nine quantities; the package's reports of U and of B\* equal theirs in every number;
   the harness's table of eye 2001 equals theirs in 45 of 45 rows for U and for B\* (sections 2.4, 3, 4).
3. *B- and B0 are the unchanged eye to the eye.* On 12 of 12 eyes I cannot tell either from U without a
   panel that lays one over the other. What the counts find is small: 5 % less drawn length at 0.8 to
   1.5 mm, three rows fewer of forty-nine across the 1.2 mm circle (B-), 0.25 and 0.22 of the thin length
   round the fovea where U has 0.18, and no spoke fewer (section 2).
4. *B\* makes no eye strange.* In twelve eyes, six of them fresh: no wide vessel at the rim of the zone that
   U lacks (the widest row at the rim is more than a tenth wider than in U in 0 of 12 eyes; S: 6), no rails
   along the rim that U lacks (0 of 12; S: 6), no comb, ring, blind wide end or braid that I could point at;
   the card puts the same two eyes two tolerances too near as U does (2011 and the fresh 3004; section 2).
5. *The faults of S hold on six fresh eyes*: an emptier macula in 6 of 6, more combs than U in 6 of 6, a
   row of 40 um within 0.85 mm in 3 of 6 (U: 1), more than half of the thin length round the fovea in 5 of
   6 (section 2).
6. *The unchanged engine has the wide vessel near the zone itself*, on a fresh eye too (3004: a vein of
   46 um at 0.66 mm, two tolerances too near on the card before any stage).
7. *At fundus scale B\* costs nothing that can be told from another hand.* Beyond 2.4 mm a drawing changes
   less than the same eye drawn by another hand of the labeller model (0.013 against 0.036 by the study's
   measure; in 0 of 8 eyes more); within 2.4 mm about as much by that measure and 1.7 times as much pixel
   for pixel (section 3).

**What does not stand, or stands with a limit.**

8. *"B\* takes most of what S takes from the bright lines of an OCTA picture, by 8 to 12 lines in each of
   the four eyes."* On four fresh eyes the fall on the 1.2 mm circle is 6.7 and 4.0 lines (means of three
   acquisitions), a rise of 3 and a fall of 10: about half of what they report, and not in every eye. The
   count is one that the harness's own README says hangs on a number of the instrument that is still to be
   fitted. At 0.60 of the plateau, in the spokes and in the straight radial lines B\* does nothing (section 4).
9. *"B\* moves one image statistic by 0.63 real SDs."* It is the labeller's hand, not the variant: another
   hand on the unchanged eye moves the same statistic by +0.47, and with that other hand on both eyes the
   difference between B\* and U is -0.02 (section 3).
10. *"In no bounded panel did I see ... a bare patch that U does not have."* Under B\* I see an open area
    that U lacks in 5 of 12 eyes, and the counts agree for three of them: more than 3 % of the tissue at
    1.5 to 2 mm lies farther than 0.15 mm from every drawn vessel in 5 of 12 eyes (U: 1), and the largest
    such patch is more than twice U's in 3 of 12 and 0.05 mm2 or more in 10 of 12 (U: 3) (section 2.4).
11. *"Crossings of a drawn artery and a drawn vein whose lumens overlap in depth ... are 0 in the four
    unchanged eyes"; the bed generator leaves them "on trees that were re-selected".* Two of my four fresh
    unchanged eyes have one each, and none of my five B\* networks has any (section 4).

**The claim that matters to the owner** (section 5). Nothing shows that a bounded eye looks more like a real
macula than an unchanged one, at any scale. *Shown, by an AI model's look*: B- and B0 are U; a B\* eye is U
with a thinner sunburst at the scale of the node table, U in another hand at the scale of a fundus drawing,
and at the scale of an OCTA picture two pictures of which I cannot say which is the changed one. *Only
counted*: a fifth fewer rows across the 1.2 mm circle, two to three spokes fewer of fifteen, four bright
lines fewer of thirty-two in the weaker of the harness's rows, and a closed share that falls from 0.33 to
0.28 where real pictures have 0.09. *Counted against*: a drawn macula that is 11 to 16 % thinner, in
12 of 12 eyes at 1.5 to 2 mm; open areas; 6 to 11 % less labelled length. *Shown by nobody*: that any of
this makes a picture read as real to a person, or a network trained on it better.

**Verdict: fit with changes** (section 7). As an option that is off by default the bounded form with its
slack harms no existing eye and, switched on, makes no eye strange in the twelve I looked at. It is not
shown to make an eye more real, and its one counted gain at OCTA scale is half of what was reported. If it
goes in: in package form, the bound not separable from the stage (so that the studied stage, which is
faulty on fresh eyes too, cannot be switched on by itself), described as an uncalibrated dial with the
costs measured here, and used by no specification or dataset until a blind look at OCTA pictures has shown
a gain. My evidence gives no reason to want it in the engine before that.

## 1. Are the eyes the eyes?

- **The source.** `verify_look/src` is a copy of `build/src` (`diff -rq`: identical; `plexus.py` sha256
  c416561a...). `patch` of `build/variants/bounded_against_pinned.patch` on the pinned
  `wt/engine_pin/src/.../plexus.py` (worktree at c632059, clean) gives that file byte for byte (`cmp`); only
  `retina/plexus.py` differs from the pinned source. `py.sh` imports my copy (139 parameters).
- **Their cache was gone.** The colleague deleted node tables, states and trees at 02:40 (their log), five
  minutes before I began. What was left to hold mine against: `build/work/digests/` (every leaf of state
  and node table of every eye and variant they measured). So I grew everything myself, each eye and variant
  by ONE WHOLE RUN of `plexus.run(seed, parameters)` and `network.vessel_network` (`code/grow.py`), not by
  their copy-and-close of a kept state.
- **38 of 38.** `code/compare_digests.py`, `work/digests_against_build.md`: for 2002, 2004, 2008, 2009,
  2011 and 104 under U, S, B-, B0, B\* and for 101, 102, 103 and 2001 under U and B\*, every leaf of the
  growth state (530 to 715 leaves, the generator among them) and every leaf of the node table that they
  stored (48) is equal in my whole run. Their copy-and-close is a whole run, and the eyes behind their
  tables are the eyes the code grows.
- **Off is the pinned engine, on two fresh eyes.** `code/pinned_digest.py`, `work/pinned_against_copy.md`:
  the pinned engine's own run of 3001 and 3003 against my copy's unchanged run: 579 of 582 and 537 of 540
  leaves of the pinned state equal (the three others are the lists of keys of the state, of the mesh and of
  the parameters, which are longer in the copy) and 308 of 309 of the node table (the other is the list of
  parameter names in the provenance).
- **An eye of a kind they did not have.** The fresh eye 3003 keeps a shared edge (`shared_edges_left` 1: a
  venous vessel left in the plexus edge of an arterial one; about one eye in a hundred by the package's
  documents). It is 1 unchanged and 1 under S, B-, B0 and B\*. I did not look for where it lies.
- **Seconds** (process time of a whole run of the engine, mean of 12 to 16 eyes; the geometry takes 0.6 to
  1.0 s more): U 6.4, S 7.3, B- 8.3, B0 8.4, B\* 9.0.

## 2. Looking

### 2.1 The sheets, and how I looked

`sheets/eyeSEED_within_1p5mm.png` (3 x 3 mm about the fovea), `sheets/eyeSEED_within_3mm.png` (6 x 6 mm) and
`sheets/eyeSEED_posterior_pole.png` (12 x 12 mm about the point 2.3 mm nasal of the fovea), for twelve eyes:
36 sheets, each with six panels (U, S, B-, B0, B\*, and U in grey under B\* in colour), drawn by my own
`code/draw.py` from my own node tables. Every row is a stroke as wide as its lumen at the scale of the
panel; arteries red, veins blue; rows of 40 um and more lie on a yellow band; the black outline is the
planned avascular zone; the dotted circle is the reach of the stage (2.4 mm); the nerve head is to the
right. Five closer views where I had pointed at something: `sheets/zoom_*.png`.

**The eyes**, fixed in `log.md` before any eye was grown or drawn by me. Six judging eyes chosen from the
colleague's own per-eye tables so that I look where their numbers say B\* is most likely to show a fault:
2004 (the largest move of the nearest row of 40 um under B\*, 1.17 -> 0.79 mm), 2009 (the second largest),
2008 (the most tissue far from a drawn vessel under B\*), 2002 (the fewest label crossings under B\* and
the thinnest macula), 104 (label crossings above the tolerance under B\*; the nearest vessel of 60 um of
the 22 eyes), 2011 (the unchanged engine's own worst tail). The colleague drew 2004 and 2011; nobody had
drawn the other four. And the six fresh seeds 3001 to 3006, which nobody had grown under any variant.

**How.** I looked at every sheet reduced to 1568 pixels (522 pixels a panel: 5.7 um a pixel at 1.5 mm,
11.5 um at 3 mm; the pole sheets at 1176 pixels, 31 um a pixel) and wrote down what I saw eye by eye while
looking (`work/look_notes.md`, given whole in 2.3). Thin rows are two pixels wide at 1.5 mm and one at
3 mm: legible, but a reduced panel can mislead, and one reading of mine was taken back after its zoom.
One slip: the counting ran in the queue while I looked, and I saw one line of counts per eye (five
numbers) for all twelve eyes before I had looked at the six fresh ones. The notes are what I saw; the
counts of 2.4 were read in full afterwards.

### 2.2 In every eye

- **U**: the sunburst in 12 of 12: thin and middle twigs of similar length aimed at the zone from all
  sides, most of them straight. And, in single eyes, things a person might point at before any stage:
  a vessel that follows the rim of the zone, a braid of an artery with a vein (2008, 3004), two prongs
  that run side by side and close to a lens (2002), a hairpin (104, 2002).
- **S**: in 12 of 12 a macula that reads emptier, with bare areas of about a millimetre; the sunburst gone;
  fewer and wider trunks; combs of short twigs at right angles in at least 9; a vessel on a yellow band
  nearer the fovea than in U in 8 by a recount of my notes (their closing lines say 10; counted in 2.4:
  9); the rim vessels of U thicker and on the outline, and new ones (2002, 2011, 3002, 3006). The check's reading and the colleague's, on six fresh eyes as well.
- **B-, B0**: U. I cannot tell either from U on any sheet; single thin twigs differ. Between B- and B0
  I see nothing.
- **B\***: the wide and middle vessels of U, in their places with their widths, with U's rim vessels,
  braids, lenses and hairpins, in 12 of 12. Fewer thin twigs in 12 of 12: a thinner sunburst, still a
  sunburst. What it adds that I could point at: an open area that U lacks in 5 of 12 (2008, 2011, 3002,
  3006, and less plainly 2009), each smaller than the bare areas of S; yellow bands that end 0.1 to 0.4 mm
  nearer the fovea in 4 (2004, 2009, 3002, 3003), none of them along the rim; one or two more crossings of
  thin twigs over a vessel of the other kind at two places (3001, 3004); a lens of two venous prongs
  (2011). No comb, no ring of thin vessels, no blind wide end, no wide vessel at the rim that U lacks.
- **Beyond the dotted circle** every panel of a sheet is one picture to my eye, and I see no seam at the
  reach on any pole sheet, under any variant.

### 2.3 Eye by eye

@@INCLUDE work/look_notes.md@@

### 2.4 What I saw, counted

`code/count.py` (my own code on my own node tables; a table drawn by hand whose answers are known: 21 of 21
checks), `code/count_tables.py`; every table per eye with the worst eye and the counts beyond each limit is
in Appendix A (`work/counts_tables.md`). Twelve eyes; mean, then the eyes beyond a limit. Nothing is added
up. The limits are the check's and the colleague's where they had one (0.6 and 0.85 mm, 40 um, a tenth
wider, 3 % of the tissue); those that are mine (0.4 of the thin length, a patch of 0.05 mm2 or twice U's,
three combs more) were set after I had looked and after I had seen the five numbers per eye named in 2.1.

| what a person would call strange | measure | U | S | B- | B0 | B\* |
|---|---|---|---|---|---|---|
| a wide vessel at the rim | nearest row of 40 um and more: mean; least eye (mm) | 1.12; 0.56 | 0.85; 0.55 | 1.12; 0.56 | 1.12; 0.56 | 1.04; 0.56 |
| | eyes with such a row within 0.6 / within 0.85 mm | 1 / 2 | 2 / 5 | 1 / 2 | 1 / 2 | 1 / 3 |
| | eyes in which it lies more than 0.05 mm nearer than in U | | 9 | 0 | 0 | 4 |
| | widest row at the rim (less than 0.15 mm outside the planned outline): mean; greatest (um) | 26.2; 44.4 | 29.1; 42.8 | 26.4; 44.4 | 26.3; 44.4 | 26.5; 45.0 |
| | eyes in which it is more than a tenth wider than in U | | 6 | 0 | 0 | 0 |
| | the package's card, vessels over 40 um: eyes two / one tolerance too near | 2 / 2 | 3 / 8 | 2 / 2 | 2 / 2 | 2 / 4 |
| rails along the rim | rows of 25 um and more along the rim (mm per eye) | 0.27 | 0.48 | 0.27 | 0.28 | 0.29 |
| | eyes with more than 0.2 mm more of it than U | | 6 | 0 | 0 | 0 |
| rings of thin vessels | rows under 15 um at 0.8 to 1.5 mm: share within 30 degrees of the radius / more than 60 degrees off | 0.51 / 0.18 | 0.12 / 0.63 | 0.43 / 0.25 | 0.48 / 0.22 | 0.29 / 0.42 |
| | eyes with more than 0.5 / more than 0.4 of that length round the fovea | 0 / 0 | 11 / 12 | 0 / 0 | 0 / 0 | 0 / 9 |
| twigs at right angles | side branches within 2.4 mm that leave at 70 to 110 degrees (share) | 0.36 | 0.45 | 0.38 | 0.37 | 0.41 |
| combs | four or more such twigs on 0.5 mm of one trunk (per eye) | 3.5 | 7.5 | 3.2 | 3.0 | 3.6 |
| | eyes with more than U / with three or more than U | | 11 / 9 | 3 / 0 | 1 / 0 | 5 / 1 |
| artery and vein side by side | arterial rows of 20 um and more beside a venous one (mm per eye) | 0.73 | 0.35 | 0.74 | 0.68 | 0.55 |
| a braid | two crossings of one arterial with one venous course within 0.4 mm (per eye); eyes with more than U | 5.2 | 2.9; 3 | 3.2; 0 | 3.8; 1 | 3.2; 1 |
| bare patches | tissue farther than 0.15 mm from every row, 0.8 to 1.5 / 1.5 to 2 mm (%) | 0.6 / 1.0 | 3.1 / 3.9 | 0.5 / 0.9 | 0.5 / 0.9 | 1.6 / 2.8 |
| | eyes above 3 % in the outer of the two rings | 1 | 8 | 0 | 0 | 5 |
| | largest patch of such tissue between 0.8 and 2.4 mm: mean; greatest (mm2) | 0.055; 0.148 | 0.116; 0.275 | 0.045; 0.090 | 0.044; 0.090 | 0.083; 0.182 |
| | eyes with a patch of 0.05 mm2 and more / more than twice U's | 3 | 12 / 8 | 4 / 1 | 4 / 0 | 10 / 3 |
| a macula that looks emptier | drawn length per area, 0.8 to 1.5 / 1.5 to 2 mm (mm/mm2) | 8.18 / 7.84 | 7.02 / 6.22 | 7.77 / 7.61 | 7.82 / 7.68 | 7.30 / 6.58 |
| | eyes more than a tenth below U in the two rings | | 10 / 12 | 0 / 0 | 0 / 0 | 7 / 12 |
| | drawn length per area at 0.8 to 2 mm over that at 2.4 to 4 mm | 1.28 | 1.06 | 1.23 | 1.24 | 1.11 |
| the sunburst | rows across the 1.2 mm circle: all; of 15 um and more | 48.7; 28.0 | 29.8; 18.7 | 45.3; 29.9 | 46.8; 29.4 | 38.8; 25.6 |
| | spokes on the 1.2 mm circle (a course of 200 um, straight and within 20 degrees of the radius) | 15.4 | 7.3 | 15.1 | 15.4 | 12.8 |
| | eyes with three or more spokes fewer than U | | 12 | 0 | 0 | 5 |

**The six fresh eyes by themselves** say the same (Appendix A gives the mean of the six judging and of the
six fresh eyes under every table): nearest row of 40 um 1.09 mm (U), 0.88 (S), 1.04 (B\*); such a row within
0.85 mm in 1, 3 and 1 of 6; more than half of the thin length round the fovea in 0, 5 and 0 of 6 (more than
0.4 of it in 0, 6 and 5); drawn length at 1.5 to 2 mm more than a tenth below U in 6 of 6 under S and under
B\*; rows across the 1.2 mm circle 49.5, 29.5 and 38.0.

**Against the colleague's numbers** (`code/against_build.py`, `work/against_build.md`): for the six judging
eyes under five variants my counts equal theirs in 30 of 30 eye-variants for the nearest row of 40 and of
60 um, the widest row within 0.8 mm, the two shares of the direction of thin rows, the drawn length per
area in two rings, and the rows across the 1.2 mm circle (all and of 15 um). The share of tissue far from a
row is 0.1 to 0.5 of a per cent of tissue lower in mine (another grid). My spokes are another definition
than their straight rows and agree in the mean (16.5 / 7.0 / 15.5 / 16.0 / 14.0 against 16.3 / 6.8 / 15.0 /
15.3 / 13.8). The package's card on my twelve eyes (`code/card.py`, Appendix B) gives their values for the
six judging eyes to the three digits of their table.

**Where the count did not bear me out, or saw what I did not.**

- *The rim vessels of U.* I wrote that in 9 of 12 unchanged eyes a vessel of 25 um or more runs along the
  rim for half a millimetre or more. Counted (rows of 25 um and more with their middle less than 0.3 mm
  outside the outline that run more than 60 degrees off the radius): 0.3 mm and more in 6 of 12 eyes, 0.5 mm
  and more in 2; with 20 um, 0.5 mm and more in 6. I read widths too wide and "along" too freely. That U
  has such vessels stands; "nine of twelve" does not. (The colleague's "five of nine" I did not count.)
- *Open areas under B\*.* I pointed at five eyes (2008, 2011, 3002, 3006, 2009). The count has more than
  3 % of the tissue at 1.5 to 2 mm far from every row in five eyes (2008, 2011, 3003, 3005, 3006), and the
  largest patch more than twice U's in three (2008, 2011, 3003). We agree on 2008, 2011 and 3006.
- *Thin rows round the fovea under B\*.* I saw no ring and wrote so. The count: 42 % of the thin length
  between 0.8 and 1.5 mm lies more than 60 degrees off the radius (U: 18 %; without direction: 33 %),
  more than 40 % in 9 of 12 eyes. B\* does not leave the thin rows without a direction, as the colleague
  writes; it leans them round the fovea, less than S (63 %) and too little for me to see.
- *Combs.* By my definition the unchanged eye has combs (3.5 an eye, 9 in eye 2011): four twigs at right
  angles on half a millimetre is not rare in U. S doubles them (more in 11 of 12 eyes); B\* has as many as
  U (3.6; three more in one eye, 2004, where I saw none).
- *Braids.* B\* does not add them: crossings of an artery with a vein within 1.8 mm fall (52.9 -> 41.1 an
  eye; a fifth fewer in 6 of 12), and so do the pairs I call braids (5.2 -> 3.2; more than U in one eye,
  3005). What I saw at two places (3001, 3004) are single places.
- *The hook of eye 2008*, which I took for a thing of B\*, is the unchanged eye's (`sheets/zoom_2008_hook.png`).

## 3. Fundus scale: U against B\*

**The reports.** `./py.sh -m vivarium_eye_vessels.vnv.report specs/NAME.yaml --seeds 101,...,108
--output-dir work/reports/NAME`, through Vivarium with my copy (2 minutes each; my specifications equal the
colleague's, `diff`). `code/report_compare.py`, Appendix C. Every number of the four tables of my U and of
my B\* equals the colleague's kept report (0 cells differ). So their numbers stand as they give them:
anatomy 32 / 13 / 4 -> 32 / 14 / 3 quantities within one / one to two / beyond two tolerances, no image
statistic with its mean outside the real range before or after, 6.1 -> 5.6 statistics outside the real
range per eye. What their prose leaves out:

- **The tail of the card.** They give the shift of the mean ("no anatomical quantity moves by more than
  0.21 tolerances"). Eye by eye, 8 of the 49 quantities have an eye that moves by more than half a
  tolerance, and one has an eye that moves by 1.74: in seed 107 the nearest vessel over 60 um comes from
  0.460 to 0.345 DFD (about 0.55 mm nearer; it lands on the target of 0.346). The others: counts on the
  circle round the disc that move by one vessel in single eyes (four quantities, 0.56 to 0.90 tolerances,
  one or two eyes each), one raphe crossing over 40 um in seed 104, the nearest vessel over 40 um in seed
  101 (-0.59) and the nearest vessel in seed 104 (+0.57). No eye more is beyond two tolerances in any
  quantity (62 cells before and after). 11 quantities are equal to U in every eye to the last digit.
- **The one image statistic that "moves by 0.63 real SDs" is the hand.** A drawing is made by the labeller
  model with a seed, and the hand changes when the list of vessels changes. I drew every eye a second time
  with another labeller seed (`code/fundus.py`; my drawings with the report's seed give the report's
  statistics to the last digit in 31 of 31). Fovea to the nearest wide vessel of the drawing: U -> B\*
  +0.63 real SDs by the report's hand; U by the other hand against U by the report's hand +0.47 (an eye
  moves by 0.48 SD in the mean); B\* against U when both are drawn by the other hand: -0.02. And the
  reverse case: fovea to the nearest vessel is -0.00 by the report's hand and +0.51 by the other. Another
  hand alone moves the mean of 2 of the 31 statistics by more than half a real SD and at least one eye in
  16; B\* against U moves 1 and 12. At fundus scale no image statistic of B\* is told from the hand.

**The drawings, pixel by pixel** (`code/fundus.py`, `code/beyond.py`, Appendix D; the eight eyes of the
report, each in the frame and by the hand the report gives it; 584 x 876 pixels of 20.8 um; `sheets/fundus_SEED.png`
and `sheets/fundus_macula_SEED.png` for 101 to 104). The floor is the unchanged eye drawn by another hand
of the labeller model (labeller seed k + 1000): this is the check's floor, and my numbers for it are the
check's (0.14 / 0.065 / 0.026 / 0.038). It is the model's hand, not two graders: the study and its check
give no measured difference between two human hands, and the HRF masks have one hand each.

| | within 1.5 mm | 1.5 to 2.4 mm | 2.4 to 4 mm | beyond 4 mm | beyond 2.4 mm |
|---|---|---|---|---|---|
| the study's measure (vessel pixels of either drawing with none of the other within 2 px, over those of U): B\* against U | 0.115 | 0.052 | 0.008 | 0.015 | 0.013 |
| the same for U drawn by another hand | 0.144 | 0.065 | 0.026 | 0.038 | 0.036 |
| eyes in which B\* changes more than the other hand of the same eye | 4 of 8 | 2 of 8 | 0 of 8 | 0 of 8 | 0 of 8 |
| the same measure for S, as the check measured it | 0.44 | 0.27 | 0.034 | 0.016 | |
| pixels that differ over pixels of either, exactly: B\* against U (another hand) | 0.48 (0.28) | 0.36 (0.21) | 0.16 (0.15) | 0.14 (0.16) | 0.14 (0.16) |
| vessel pixels of U with none of B\* within 2 px | 3.9 % | 2.7 % | 0.5 % | 0.7 % | 0.6 % |
| vessel pixels, B\* over U (eyes with more) | 1.08 (8 of 8) | 1.01 (5) | 0.99 (2) | 1.00 (5) | 1.00 (4) |

Beyond 2.4 mm and beyond 4 mm a drawing changes less than another hand changes it, in every one of the
eight eyes. Within 2.4 mm it changes about as much as another hand by the study's measure and 1.7 times as
much pixel for pixel; S changed it three to four times as much. A drawing has 8 % more vessel within
1.5 mm of the fovea under B\*, in 8 of 8 eyes (S: 16 %; of the vessel pixels there 7.1 % are new and 3.9 %
are lost), although the node table has fewer rows there. Why, I did not study; the labeller draws a
vessel by its width.

**Looking at the drawings** (four eyes; 2.3): I cannot tell the two drawings of an eye apart at the size
of the field, and in the enlarged macula the pixels that differ are single thin twigs and edges of strokes,
as many and of the same kind as between two hands on the unchanged eye. No stroke of a wide vessel nearer
the fovea, no bare patch.

**The node tables beyond the reach** (`code/beyond.py`, Appendix D; my twelve eyes; rows of tissue sites,
variant against unchanged). Under B- and B0 no row beyond 4 mm moves by a micrometre in 12 of 12 eyes and
the farthest row that moves by 1 um lies 3.12 mm from the fovea: the colleague's numbers. Under B\* rows
beyond 4 mm move by more than 10 um in 2 of 12 eyes (2004: 104 um; 2008), and a lumen is off by more than
1 % out to 5.1 mm; under S in 5 of 12. Between 2.4 and 4 mm rows move by more than 10 um in 12 of 12 eyes
under every variant, the strict bound included (3 to 19 rows of about 1,200 an eye; B\*: 15 to 65).

## 4. OCTA scale: U against B\*

`code/octa_step.sh`, `code_octa/build_field.py`: the 3 mm field at the fovea by the study's copy of the bed
generator (`octa/macula/engine/bed_proto`, only read) on the trees that `code/grow.py` kept, measured by
the harness in quick mode (`harness/measure.py PREFIX --quick --keep-pictures`: AngioVue 3 mm, form VL,
one acquisition, the network part; no flow rows, no rule test; the instrument at its start values).
`code/octa_table.py`, Appendix E; the harness's own table of every network is `work/octa/out/NAME.md`.
"Real" is the harness's (ROSE-1 training folders, 30 scans, numbers only; Ma et al. 2021), passed on as it
gives them. Eyes: 2001 (to hold my chain against theirs), and the fresh 3001, 3002, 3003, 3004. The first
two fresh eyes were fixed beforehand; 3003 and 3004 and the further acquisitions were added after I had
seen the first table, to see whether its small falls hold.

**My chain is theirs.** My table of eye 2001 equals `build/work/octa/out/U_2001.md` and `Bs_2001.md` cell
for cell in 45 of 45 rows each.

**The scatter of one acquisition**, which the colleague passed on unverified, measured: acquisitions 1, 2
and 3 of the four networks of 3001 and 3002. Bright lines at half of the plateau on the 1.2 mm circle:
34, 34, 36 (U 3001); 28, 28, 28 (B\* 3001); 32, 36, 34 (U 3002); 30, 31, 29 (B\* 3002). Spokes there: 8, 9,
8; 12, 8, 9; 10, 8, 9; 10, 9, 7. Closed share at equal length: 0.335, 0.296, 0.306; 0.270, 0.246, 0.294;
0.345, 0.343, 0.357; 0.324, 0.295, 0.298. That is the harness's statement (1 to 3 lines, 0.5 to 1.6 spokes,
0.010 to 0.023 of the closed share) to within a little. One row scatters far more than it says: the
vessels that stand out from the local bed on the 1.2 mm circle are 28, 21 and 15 in three acquisitions of
one network (U 3001). I read nothing from that row.

| row (1.2 mm circle unless said) | real | 2001: U -> B\* | 3001 | 3002 | 3003 | 3004 | the four fresh eyes: mean |
|---|---|---|---|---|---|---|---|
| bright lines at 0.50 of the plateau | 20.0 +- 4.1 | 28 -> 20 | 34 -> 28 (three acquisitions: 34.7 -> 28.0) | 32 -> 30 (34.0 -> 30.0) | 28 -> 31 | 35 -> 25 | 32.3 -> 28.5 |
| the same on the 1.0 mm circle | 18.2 +- 3.8 | 19 -> 17 | 26 -> 28 | 22 -> 21 | 30 -> 27 | 29 -> 21 | 26.8 -> 24.3 |
| bright lines at 0.60 of the plateau | 14.9 +- 2.8 | 18 -> 15 | 27 -> 23 (25.0 -> 23.0) | 23 -> 22 (21.3 -> 21.3) | 21 -> 23 | 23 -> 20 | 23.5 -> 22.0 |
| spokes | 4.0 +- 2.0 | 11 -> 12 | 8 -> 12 (8.3 -> 9.7) | 10 -> 10 (9.0 -> 8.7) | 11 -> 12 | 16 -> 10 | 11.3 -> 11.0 |
| straight radial lines | 2.1 +- 1.6 | 9 -> 11 | 8 -> 7 | 6 -> 7 | 8 -> 8 | 12 -> 8 | 8.5 -> 7.5 |
| closed share at the cut that leaves 15 mm/mm2 of line | 0.089 (0.035) | 0.334 -> 0.296 | 0.335 -> 0.270 (0.312 -> 0.270) | 0.345 -> 0.324 (0.348 -> 0.306) | 0.316 -> 0.244 | 0.305 -> 0.270 | 0.325 -> 0.277 |
| share of the line in links at 14 mm/mm2 | 0.312 (0.026) | 0.383 -> 0.405 | 0.463 -> 0.461 | 0.428 -> 0.436 | 0.469 -> 0.474 | 0.451 -> 0.432 | 0.453 -> 0.451 |
| alignment between strands | 0.187 (0.105) | -0.122 -> -0.218 | -0.142 -> -0.170 | -0.183 -> -0.161 | -0.183 -> -0.196 | -0.198 -> -0.184 | -0.177 -> -0.178 |
| network: drawn pieces across the circle; of 15 um and more | | 41 -> 34; 25 -> 21 | 53 -> 37; 26 -> 23 | 52 -> 39; 25 -> 20 | 52 -> 40; 24 -> 24 | 51 -> 40; 30 -> 28 | 52.0 -> 39.0; 26.3 -> 23.8 |
| network: supplying vessels | 14 to 18 described | 17 -> 17 | 25 -> 23 | 24 -> 22 | 19 -> 18 | 26 -> 23 | 23.5 -> 21.5 |
| labels at 15 um: kept length (mm/mm2) | 4.4 (ROSE-O, marked 3 px or wider) | 3.88 -> 3.66 | 4.37 -> 4.09 | 4.45 -> 4.10 | 4.26 -> 3.97 | 4.47 -> 3.97 | 4.39 -> 4.03 |
| labels at 15 um: artery-vein crossings | 17.2 +- 8.4; specification 10 to 28 | 22 -> 20 | 25 -> 17 | 22 -> 21 | 16 -> 17 | 24 -> 23 | 21.8 -> 19.5 |
| crossings of drawn arteries and veins whose lumens overlap in depth | 0 | 0 -> 0 | 1 -> 0 | 1 -> 0 | 0 -> 0 | 0 -> 0 | |

- **The bright lines of the outer circle fall by half of what the colleague reports, and not in every
  eye.** Their four eyes: -12, -11, -8, -8 at half of the plateau ("in each of the four eyes"; 38.5 ->
  28.8). My four fresh eyes: -6.7 and -4.0 (means of three acquisitions, so not the draw of an acquisition),
  +3, -10 (one acquisition each): 32.3 -> 28.5, against a real 20.0 +- 4.1. Their two largest falls are on
  6001 and 6002, eyes on which the study chose the numbers of the stage by counts on these circles. On the
  six eyes nobody shaped anything on (2001, 101, 3001 to 3004) the fall is 5.6 lines in the mean, and one
  eye rises. At 0.60 of the plateau the fall is 1.5 lines, which is the scatter of one acquisition.
- **This is the weaker kind of row.** The harness's README (section 3) says which rows to hold a design to
  first: those at equal length of line, the alignment and the spokes; "the counts of bright lines at a
  share of the plateau read brightness against white" and move by many SDs of an acquisition with the
  overlap constant, which is to be fitted again. The colleague's reading of B\* at OCTA scale rests on this
  row.
- **Spokes and straight radial lines: nothing**, as the colleague says (11.3 -> 11.0 and 8.5 -> 7.5 on the
  fresh eyes; real 4.0 and 2.1). One eye of four loses six spokes.
- **The closed share at equal length falls a little in my eyes**: in 4 of 4 fresh eyes and in 2001, by 0.02
  to 0.07 (with three acquisitions: 0.312 -> 0.270 and 0.348 -> 0.306, about two SDs of one acquisition),
  0.325 -> 0.277 in the mean. The colleague's four eyes had no direction (two rise, two fall: 0.295 ->
  0.292), and their reading was "no variant mends the closed look of the bed". Over the eight eyes of both
  of us: six fall, two rise, 0.310 -> 0.284 in the mean. If this is an effect it is a tenth of the way to
  the real 0.089; the harness calls less than 0.06 between two networks in quick mode nothing. Links and
  alignment do not move.
- **Labels**: 6 to 11 % less kept length in every eye (4.39 -> 4.03 mm/mm2 on the fresh eyes; ROSE-O marks
  4.4), crossings within the tolerance of 10 to 28 in every eye.
- **The crossings that overlap in depth are not a thing of re-selected trees.** The colleague found none in
  four unchanged eyes and one to three under the variants, and read: "on trees that were re-selected after
  development [the bed generator] leaves such crossings now and then". Two of my four fresh UNCHANGED eyes
  have one each (3001, 3002), and none of my five B\* networks has any.

**Looking at OCTA pictures** (`sheets/octa_3001.png`, `sheets/octa_3002.png`: the harness's own picture of
its first acquisition, U beside B\*; simulated). The first look anyone has had at an OCTA picture of a
bounded eye; mine, an AI vision model's; no real picture beside it. In both pictures of an eye: a dark zone
with twenty or more bright lines of middle width aimed at it from all sides, most of them straight, and a
fine grey mesh between. Under B\* the wide and middle bright lines are the same lines; a handful of thin
bright lines are gone and the mesh shows through; a darker gap in one place. I could not say which of the
two pictures is the changed one without the other beside it, and neither reads more like a real angiogram
to me: what gives both away is in both (the spokes to the rim, and a bed that is finer and more closed
than the open polygons of a real superficial slab).

## 5. The claim that matters to the owner: does a bounded eye look more like a real macula?

By anything I can show: no.

**Shown** (by looking; an AI vision model's look, of drawings and simulated pictures, with no real picture
beside them):

- Under the strict bound (B-, B0) an eye is the unchanged eye, at the scale of the node table in 12 of 12
  eyes. Nothing is gained and nothing is lost that can be seen.
- Under B\* the node table has a thinner sunburst that is still a sunburst: every vessel of middle and
  large width that aims at the fovea in U aims at it under B\*, at the same width. A fundus drawing of a
  B\* eye is the unchanged eye in another hand. An OCTA picture of a B\* eye and of the unchanged eye are
  two pictures of which I cannot say which is nearer a real one.
- What B\* adds that can be seen is on the side of cost: open areas in 5 of 12 eyes.

**Only counted** (and each count is a number of a model beside a number of real pictures made by other
means, as the study and the harness say row by row):

- towards the real numbers: rows across the 1.2 mm circle 48.7 -> 38.8 (a fifth; S: 29.8), spokes of the
  node table 15.4 -> 12.8, supplying vessels 23.5 -> 21.5 (described: 14 to 18); in the picture, bright
  lines at half of the plateau 32.3 -> 28.5 (real 20.0 +- 4.1), in the row that hangs on the instrument's
  open number; closed share at equal length 0.325 -> 0.277 (real 0.089), within what the harness calls
  nothing in quick mode;
- not moved: spokes and straight radial lines of the picture (11.0 and 7.5; real 4.0 and 2.1), bright lines
  at 0.60 of the plateau, links, alignment; at fundus scale every quantity of both scorecards beyond what
  another hand does;
- away from what a real macula has, or of unknown direction: 11 % and 16 % less drawn length between 0.8
  and 2 mm (more than a tenth less in 12 of 12 eyes at 1.5 to 2 mm), tissue far from every drawn vessel
  1.0 -> 2.8 %, 6 to 11 % less labelled length where graders mark 4.4 mm/mm2 and the unchanged eye has 4.4,
  thin rows that lean round the fovea (0.18 -> 0.42 of their length; whether real thin vessels lie so,
  nobody has measured here).

**Shown by nobody**: that a person or a panel takes a bounded eye for real more often than an unchanged
one, at either scale; that the counts of bright lines survive the fit of the instrument; that a network
pre-trained on B\* eyes does better on real labels than one pre-trained on unchanged eyes, which is the use
this stage of the project names. The first two need pictures and judges; the third is a training run.

## 6. Faults of the answer, with evidence and remedy

**A. Changes what the owner should read.**

1. *The gain of B\* at OCTA scale is stated at twice what fresh eyes show, as holding in each eye, and in
   a row the instrument's open number moves.* Evidence: section 4; `work/octa_table.md`,
   `work/octa/out/*.md`; `harness/README.md`, section 3. Remedy: quote it as "32 -> 28.5 of a real 20 on
   four fresh eyes, seven of eight eyes fall, in a row that reads brightness against white"; hold B\* first
   to the rows at equal length, the alignment and the spokes, where it does nothing or next to nothing;
   decide nothing about the slack from bright lines until the instrument is fitted; a dozen eyes with
   three acquisitions each (about an hour of one process) would settle the size.
2. *The recommendation rests on "B\* does a part of the work", and no look supports that the work makes an
   eye more real.* Evidence: section 5; my sheets at three scales; `sheets/octa_3001.png`,
   `sheets/octa_3002.png`. The colleague says themselves that nobody looked at an OCTA picture; now one AI
   model has, at two eyes, and saw no gain. Remedy: before the option is used for anything, a blind panel
   on OCTA pictures of unchanged and B\* eyes (and, since it is the use named, one pre-training run on
   each).

**B. A statement that does not stand.**

3. *"B\*: one image statistic moves by more than half a real SD" (their sections 0, 5.9, the summary).* It
   is the hand. Evidence: section 3; `work/report_compare.md`, `work/fundus.json`. Remedy: give every shift
   of an image statistic beside the same shift for the unchanged eye drawn with another labeller seed
   (`code/fundus.py` does it; 8 eyes, 3 minutes); say "no image statistic moves beyond the hand".
4. *"In no bounded panel did I see ... a bare patch that U does not have" (their section 6), for B\*.*
   Evidence: `sheets/eye2008_within_3mm.png`, `sheets/zoom_2008_bare.png`, `sheets/zoom_2011_bare.png`,
   `sheets/eye3006_within_3mm.png`; section 2.4. Their own table has 8 of 22 eyes above 3 % of tissue far
   from a vessel under B\* (U: 1); their look and their count disagree and the prose follows the look.
   Remedy: say that B\* opens areas in a third to a half of the eyes, smaller than those of S; carry the
   largest patch as a limit of the slack beside the two limits of the tail.
5. *The inference about crossings that overlap in depth (their section 5.10 and summary).* Evidence:
   section 4, last point. Remedy: withdraw the sentence; if the row matters, count it on twenty unchanged
   eyes first.

**C. Smaller.**

6. *The fundus scale is given by means where the task asks for the tail.* Eight quantities of the card have
   an eye that moves by more than half a tolerance, one by 1.74 (seed 107). Evidence: `work/report_compare.md`.
   Remedy: the per-eye table of section 3.
7. *"B\* comes out near no direction" for the thin rows.* 0.29 / 0.42 on my twelve eyes (theirs: 0.30 /
   0.41 on 22): more than 0.4 round the fovea in 9 of 12 eyes. It leans round the fovea. Remedy: say so; with
   template 0 under the slack their own trial had 0.39 / 0.28, which leans the other way.
8. *The row "vessels that stand out from the local bed" is shown in their OCTA table without its scatter*,
   which is 28, 21, 15 in three acquisitions of one network. Remedy: leave the row out, as the check did.
9. *The caches were deleted before the check.* The digests were kept, and they were enough here (38 of 38);
   the sheets could only be checked by drawing the eyes again. Remedy: keep the node tables of the eyes of
   the sheets until the check has run (2 MB an eye and variant).

**What I looked for and did not find**: a bounded panel with a ring, a comb that U lacks and I could point
at, a blind end at a width, a course that doubles back, a seam at the reach, a wide vessel at the rim that
U lacks, an eye that B\* makes two tolerances too near on the card. None in twelve eyes.

## 7. Verdict: fit with changes

Asked: is the bounded variant fit to go into the engine as an option that is off by default? From my side:

- *Off*: it does not exist for the eyes (two fresh seeds against the pinned engine, to the last bit, one of
  them with a shared edge; the colleague's three besides. The earlier check's eighteen were of the study's
  patch, without the bound).
- *On, as B\**: no eye of twelve is strange, the tail is the unchanged eye's but for vessels that cross
  40 um a few tenths of a millimetre nearer in a third of the eyes, a fundus drawing is the unchanged eye
  in another hand. It thins the drawn macula in every eye and opens areas in some.
- *What it is for* is not shown: no look finds a B\* eye nearer a real macula, and the counted gain at OCTA
  scale is half of what was reported, in the weaker row.

So it is fit to go in only with changes, and nothing here says it has to go in now:

1. in package form with tests (the colleague's own list: names, switches, `black`, tests of its own); not
   my side, passed on;
2. one option, not three: the bound must not be separable from the stage. With the patch as it stands,
   the numbers of the stage without `refine_bound` are S (and `refine_rounds: 40` alone is a variant that
   nobody measured, as the earlier check said), and S puts a row of 40 um within 0.85 mm in 3 of 6 fresh
   eyes and turns more than half of the thin length round the fovea in 5 of 6;
3. its description says what it is: a dial that is not calibrated, with the costs measured here (11 to 16 %
   less drawn length near the macula, open areas, 6 to 11 % less labelled length), not shown to make any
   picture more real; no specification, dataset or document of the package uses it;
4. before any use: the slack decided on OCTA pictures of thirty eyes with the fitted instrument, by a blind
   look and by the rows at equal length, with the largest bare patch and the two limits of the tail as
   guards.

If the owner prefers to keep unvalidated dials out of the engine, the experiment gives no reason against
that: the trials can run on the patched copy as they do now. S is not fit (on six fresh eyes too; S0 I
did not run: the colleague's numbers). B- and B0 are safe and do nothing: the colleague's reading, which my
sheets and counts bear out.

## 8. What was chosen after seeing, my mistakes, and what was not done

**Fixed beforehand** (in `log.md` at 02:49, before any eye was grown by me): the twelve eyes of the sheets
and why; U against B\* for items 2 and 3; seeds 101 to 104 for the masks; 3001 and 3002 (and 2001 for the
chain) for the OCTA step; whole runs.

**Chosen after seeing.** The five zooms (by what I had pointed at). The limits of the counts that are not
the check's or the colleague's (2.4). The OCTA eyes 3003 and 3004 and the acquisitions 2 and 3 (after the
first table). `code/beyond.py` and `code/card.py` (after the look). Which rows the prose names, every
reading, and the verdict.

**Mistakes** (each in `log.md`): `code/grow.py` first called two functions that the pinned commit does not
have, and the queue failed on three eyes before anything was kept; restarted within a minute. Two short
commands ran beside the queue at 02:52 (a digest comparison of a second each); from then on everything
went through a runner, one job at a time. I saw five counts per eye before I had looked at the fresh eyes
(2.1). The first test table of my counter was wrong itself (nodes exactly on a circle); mended, 21 of 21.
The runner records "exit 0" for every job whatever happened; I read each job's own log. A removal of
leftover files with a relative path was refused by the shell's safety check and was not needed (the files
were written again).

**Not done.**

- No person and no panel looked at anything. Every judgement of a picture is mine, an AI vision model's,
  of reduced sheets (522 pixels a panel) and five zooms; "like a real macula" is held against what I know
  of real pictures in general. No ROSE picture and no other real picture was opened; no test part of a
  real label set was read. The real numbers beside the counts are the harness's and the study's as they
  give them; I did not check them.
- The rule, the patch as code, the invariants, two processes, Vivarium against the engine alone, the
  colleague's choice of the slack on the development eyes, their territories: another checker's side.
- The colleague's own sheets were not opened; their per-eye tables were held against mine for six eyes of
  twenty-two and nine quantities, not all.
- At fundus scale and at OCTA scale only U against B\*; not B-, B0 or S. Four eyes of drawings looked at
  (eight measured). The fundus floor is another seed of the labeller model, not two graders.
- OCTA scale: five eyes, one device (AngioVue 3 mm), form VL, quick mode, one to three acquisitions, no
  flow rows, no rule test, the first version of the bed generator, the instrument at its start values.
  Two eyes of pictures looked at.
- The slack at any value but 0.3; a blind comparison (I always knew which panel was which).
- Where the shared edge of eye 3003 lies, and whether the stage ever touches it.
- Another processor: everything ran on one machine.

## 9. Files

All under `verify_look/`.

| what | where |
|---|---|
| this report; the running log; what I saw, as written while looking | `verify_look.md`; `log.md`; `work/look_notes.md` |
| the sheets (51 files: 36 of node tables, 5 zooms, 8 of fundus drawings, 2 of simulated OCTA pictures; no real picture) | `sheets/` |
| my copy of the colleague's source; the launcher; the variants; the specifications | `src/`; `py.sh`; `variants/`; `specs/` |
| growing (whole runs), digests against the build and against the pinned engine | `code/grow.py`, `code/compare_digests.py`, `code/pinned_digest.py`; `work/digests/`, `work/digests_against_build.md`, `work/pinned_against_copy.md` |
| drawing | `code/draw.py`, `code/zoom.py`, `code/fundus_look.py`, `code/octa_look.py` |
| counting; tables; against the colleague's numbers; the card | `code/count.py`, `code/count_tables.py`, `code/against_build.py`, `code/card.py`; `work/counts/`, `work/counts_tables.md`, `work/counts_summary.json`, `work/against_build.md`, `work/card.md`, `work/card.json` |
| fundus scale | `code/mkspec.py`, `code/fundus.py`, `code/report_compare.py`, `code/beyond.py`; `work/reports/U`, `work/reports/Bs` (the summaries and scorecards; the node tables, the drawings and the contact sheet inside were deleted), `work/fundus.json`, `work/report_compare.md`, `work/beyond.md` |
| OCTA scale | `code_octa/build_field.py`, `code/octa_step.sh`, `code/octa_table.py`; `work/octa/out/` (the harness's own tables and pictures), `work/octa_table.md` |
| the queue (one job at a time) and every job's log | `code/runner.sh`, `code/job.sh`, `code/jobnow.sh`, `code/queue1.sh`; `work/jobs_done/`, `work/logs/` |

**Disk.** The folder held about 420 MB at its largest and holds @@SIZE@@ now. Deleted after measuring: the
node tables, the eyes and networks of the OCTA step, the node tables and drawings inside the two reports,
the reduced sheets for looking. Each is made again by the script named above (`./py.sh code/grow.py SEED`
grows one eye under the five variants in about 50 s).

## Appendix A. What I saw, counted: every table per eye

@@INCLUDE work/counts_tables.md@@

## Appendix B. The package's anatomy card on my twelve eyes

@@INCLUDE work/card.md@@

## Appendix C. The package's report on the seeds 101 to 108, U against B\*

@@INCLUDE work/report_compare.md@@

## Appendix D. Beyond the reach: node tables and drawings

@@INCLUDE work/beyond.md@@

## Appendix E. OCTA scale: the harness's quick tables side by side

@@INCLUDE work/octa_table.md@@
