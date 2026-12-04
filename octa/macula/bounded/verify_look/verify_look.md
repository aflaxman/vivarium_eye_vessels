# The bounded variant, checked by looking and by its cost at fundus and at OCTA scale

Written on 4 December 2026 between 02:45 and 03:39 UTC by one agent (an AI model) that had no part in the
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

*What I saw, eye by eye (written while looking; an AI vision model's reading of my own sheets)*

Each eye: the sheet within 1.5 mm, within 3 mm and the posterior pole (six panels each: U, S, B-, B0, B*, and
U in grey under B*), looked at reduced (work/looking/), closer where a note says "zoom". Left of the fovea is
temporal, right is nasal (the nerve head is at positive x), up is superior.

#### 2004 (judging; planned zone 0.39 mm)
- U: sunburst: thin and middle twigs aimed at the zone from all sides, densest from above (a row of parallel
  venous twigs coming down from the arcade vein). A VEIN OF 30-39 um RUNS ALONG THE UPPER RIM of the zone for
  about 0.8 mm, touching the planned outline, then turns up on the temporal side. An artery passes down the
  temporal side 0.2 mm outside the outline. An artery arches under the zone 0.3 mm below it.
- S: emptier within 2 mm (plain at 3 mm scale and on the pole sheet). Wide vein (yellow) across the top
  1.1 mm above the fovea with a yellow branch down to the upper nasal rim (0.6 mm); the rim vein is thicker.
  A yellow artery comes straight up from 6 o'clock to about 0.6 mm. Combs: a vein lower temporal with six or
  more short even side twigs on both sides; twigs at right angles on the lower artery.
- B-, B0: U to my eye; single thin twigs differ (a twig leaves one site along). The rim vein as in U.
- B*: the same wide vessels in the same places; the rim vein is the same vessel, and its yellow band now
  runs down to about 0.75 mm (U: ends near 1.15 mm): I see no difference in its width, only the band.
  Fewer thin radial twigs (grey in the last panel: nasal-superior, nasal and inferior), some short side
  twigs instead. Still a sunburst, thinner. The top artery's band also reaches a little further in.
  No ring, no blind wide end, no braid that U lacks, no bare patch that U lacks.
- Pole: beyond the dotted circle all five panels are one picture to my eye; no seam.

#### 2002 (judging; zone 0.36 mm; the sparsest macula of the 22 by the colleague's table)
- U: a sparse macula already; sunburst of middle vessels from temporal, nasal and above; no yellow band within
  1.5 mm. Two things a person might point at, both in U: an artery nasal of the zone that forks into two
  prongs which run side by side and close to a lens 0.5 mm long; an artery below the zone that comes up,
  turns at 0.5 mm from the fovea and runs back down (an inverted U, 0.4 mm across).
- S: an ARTERY RUNS DOWN THE TEMPORAL RIM of the zone (on the outline for 0.7 mm) and a VEIN, yellow down to
  0.75 mm, comes from nasal-superior and RUNS DOWN THE NASAL RIM (on the outline): thick vessels on both sides
  of the zone. A comb nasal-inferior (an artery with three or four even twigs at right angles). Bare areas
  inferior-nasal of the zone and above it, plain at 3 mm scale; the macula reads empty on the pole sheet.
- B-, B0: U (lens and inverted U included); single thin twigs differ.
- B*: the middle and wide vessels of U in their places with their widths (lens and inverted U included, the
  latter a little reshaped). Fewer thin twigs: above the zone (the two or three thin arterial twigs that come
  straight down from 12 o'clock in U are gone), nasal and inferior-temporal; the macula reads a little
  emptier than U at 3 mm scale, not on the pole sheet. No wide vessel nearer, no rim vessel, no comb I could
  point at, no braid, no ring.
- Pole: one picture beyond the reach in all five; no seam.

#### 2008 (judging; zone 0.37 mm; the eye with the most tissue far from a drawn vessel under B* by the colleague's table)
- U: dense sunburst. A vein of about 30 um comes straight down from 12 o'clock to the upper temporal rim.
  An artery forks at the temporal rim. BELOW THE ZONE AN ARTERY ARCHES OVER A VEIN AND CROSSES IT TWICE within
  0.3 mm (a braid), 0.5 mm from the fovea: in U, and kept in every variant.
- S: the vein from 12 o'clock is yellow down to about 0.85 mm; an artery of 40 um with a comb of short twigs
  at right angles runs from the nasal rim to the inferior-nasal corner; the vein from below reaches into
  the planned outline at its inferior-nasal corner. Large bare areas superior-nasal and inferior-temporal
  (each about a millimetre across); the macula reads empty on the pole sheet.
- B-, B0: U (braid included).
- B*: wide and middle vessels of U in their places. THREE THINGS I CAN POINT AT that U lacks: (1) the
  macula is plainly thinner at 3 mm scale, with a BARE AREA inferior-temporal of the zone, about 0.7 x
  0.9 mm at 1 to 2 mm from the fovea, where U has four or five thin arterial twigs (see the zooms below);
  (2) above the zone the tip of an artery ends in a small hook towards a vein (zoom queued); (3) an artery
  runs up the temporal side of the zone, about 0.35 mm outside the outline, more along the rim than in U.
  A yellow band appears on the inferior-temporal artery at 1.5 mm (not near the zone).
- Pole: one picture beyond the reach; no seam; under B* a paler patch inferior-temporal of the zone, under
  S the whole macula paler.

#### 2009 (judging; zone 0.39 mm)
- U: dense sunburst. AN ARTERY OF 25-30 um RUNS DOWN THE NASAL RIM of the zone for about a millimetre, 0.1 mm
  outside the outline. A vein comes up from 6 o'clock to the inferior-temporal rim.
- S: that artery is yellow down to about 0.8 mm and thick along the nasal rim, on the outline, and hooks
  round the lower rim; yellow veins come to 1.0 mm from below and 1.3 mm from nasal; bare areas
  inferior-nasal and superior-temporal of the zone; combs on a nasal vein.
- B-, B0: U (rim artery included).
- B*: wide and middle vessels of U in their places; the rim artery as in U, not wider to my eye. Yellow bands
  are longer on the superior-temporal artery (to about 1.3 mm) and on the vein from below (to about 1.15 mm).
  Fewer thin twigs; a somewhat open area inferior-nasal of the zone at 0.6 to 1.2 mm. No comb, ring, braid
  or blind wide end.
- Pole: one picture beyond the reach; no seam.

#### 2011 (judging; zone 0.49 mm, large; the unchanged engine's own worst tail by the colleague's table)
- U: A VEIN ON A YELLOW BAND (40 um and more) COMES FROM INFERIOR-NASAL AND ARCHES ALONG THE LOWER RIM of the
  zone, about 0.1 mm below the outline, for about 0.7 mm, and runs on temporally. An artery of about 30 um
  runs down the temporal rim, 0.1 to 0.2 mm outside the outline, for about 0.8 mm. Both in U: the colleague's
  reading ("a fault of the unchanged engine, the same in all five panels") stands for the wide vein.
- S: the same vein and band; the temporal artery thicker and on the outline; a vein now comes down the
  nasal side of the zone as well (vessels on three sides); a bare patch about a millimetre across
  superior-nasal of the zone (white on the pole sheet).
- B-, B0: U.
- B*: the wide vein and its band as in U (no nearer, no wider to my eye); the temporal artery as in U.
  Two things U lacks: (1) a BARE AREA superior-nasal of the zone, about 0.9 x 0.7 mm between 0.5 and 1.5 mm
  from the fovea, crossed by one artery, where U has several thin twigs (smaller than the patch of S; a
  paler patch on the pole sheet too; zoom queued); (2) nasal of the zone a vein forks into two prongs that
  run side by side and nearly close to a lens 0.5 mm long, where U has one prong.
- Pole: one picture beyond the reach; no seam.

#### 104 (judging; zone 0.39 mm; the nearest vessel of 60 um of the 22 eyes; label crossings 30 under B*)
- U: a wide vein (yellow, 60 um and more) passes 1.1 mm superior-temporal of the fovea, and a yellow vein
  comes to 0.95 mm from below. A vein of 25-30 um runs along the inferior rim (0.3 mm below the outline for
  0.5 mm) and up to the inferior-nasal corner of the outline. Nasal of the zone a vein runs out 0.7 mm,
  turns and runs back beside itself (a hairpin 0.25 mm wide): in U, B-, B0 and B*.
- S: yellow arteries reach 1.2 mm inferior-nasal and 1.4 mm inferior-temporal; a vein runs along the whole
  lower rim 0.25 mm below the outline for about a millimetre; a comb on the inferior-nasal artery; emptier
  superior-nasal.
- B-, B0: U.
- B*: wide and middle vessels of U in place (hairpin included); the yellow band on the inferior-temporal
  artery is longer (to about 1.4 mm); fewer thin twigs superior-nasal and inferior; a small fan of short
  twigs on the inferior-temporal artery that U lacks. No wide vessel nearer the zone, no rim vessel that U
  lacks, no braid, no bare patch I could point at.
- Pole: one picture beyond the reach; no seam.

#### Zooms of 2008 and 2011 (work/looking/zoom_*.png), and one reading taken back
- 2008, the "hook" above the zone under B* (0.9 mm window, U | B*): NOT a thing of B*. In U the same artery
  of about 20 um comes down from 12 o'clock, turns 0.25 mm above the outline and runs temporally along the
  rim; B* has the same turn with one short twig more. My reading of the reduced sheet was wrong; point (2)
  of the 2008 note is withdrawn. What it shows instead is once more a vessel of U that follows the rim.
- 2008, inferior-temporal (1.8 mm window, U | B*): under B* an artery that runs 1 mm through the area in U
  ends 0.3 mm earlier, and two thin twigs are gone: a gap without any row about 0.5 x 0.7 mm where U has
  gaps of 0.3 to 0.4 mm. A wider mesh, not a hole; real, and smaller than it looked at 3 mm scale.
- 2011, superior-nasal (1.6 mm window, U | S | B*): U has six or seven vessels through the area; S two (a
  hole of about 0.7 x 1.2 mm); B* four: the same artery through the middle, and above it a gap of about
  0.5 x 0.7 mm that U fills with two twigs. B* lies between U and S, nearer U.

#### 3001 (fresh; zone about 0.45 mm, drawn out)
(Before I looked at the fresh eyes I had by mistake seen one line of counts per eye in a job log: nearest
row of 40 um, thin share round the fovea, combs, rows and spokes on the 1.2 mm circle. The notes below are
what I see on the sheets.)
- U: sunburst, densest from above. A yellow artery comes to 1.15 mm inferior-temporal and sends an artery of
  25-30 um up the temporal side to the rim. A VEIN ARCHES ALONG THE LOWER RIM, 0.15 mm below the outline, for
  about 0.5 mm, and runs down to 6 o'clock. A vein comes straight down from 12 o'clock to the upper rim.
- S: the rim vein is thicker and longer (0.7 mm); the temporal artery runs on along the rim to the top;
  yellow vein from below to about 1.2 mm; COMBS inferior-nasal (an artery with six to eight twigs at right
  angles on both sides, and a vein beside it with the same); the area superior-temporal of the zone empty.
- B-, B0: U.
- B*: wide and middle vessels of U in place, the rim vein as in U. Superior-temporal, 1 mm from the fovea,
  an artery and a vein run side by side 0.15 mm apart and three or four twigs of the artery cross the vein
  within half a millimetre (a ladder); zoom (1 mm window, U | B*): U has the same pair with two or three
  such crossings: one crossing more, not a new figure. Fewer thin twigs, mostly superior-nasal and
  inferior. No comb, no ring, no bare patch I could point at.
- Pole: one picture beyond the reach; no seam.

#### 3002 (fresh; zone about 0.42 mm, oval)
- U: dense sunburst. The zone is bracketed by middle vessels of U itself: A VEIN OF 30 um AND MORE (yellow
  up to 1.0 mm) comes from inferior-temporal and RUNS UP THE TEMPORAL RIM 0.15 to 0.2 mm outside the outline;
  an artery of about 25 um runs along the superior-temporal rim for about 0.8 mm; a vein along the
  superior-nasal rim.
- S: the temporal vein is yellow up to about 0.83 mm and runs on the outline, doubled by a second venous prong
  beside it (rails of two veins along the temporal rim); the yellow artery from superior-temporal reaches
  about 1.2 mm; a yellow artery reaches about 0.8 mm inferior-nasal; bare area below the zone about a
  millimetre across; combs nasal.
- B-, B0: U.
- B*: the vessels of U in place, the rim vein as in U; its yellow band ends about 0.1 mm nearer (0.9 mm);
  the band on the inferior-nasal artery about 0.3 mm nearer. Fewer thin twigs; the area below the zone
  (0.6 to 1.8 mm) holds two or three vessels where U has five or six: emptier, no hole. No comb, ring,
  braid, blind wide end.
- Pole: one picture beyond the reach; no seam.

#### 3003 (fresh; zone about 0.55 mm, large; the eye that keeps a shared edge, under every variant alike)
- U: A VEIN OF 30 um AND MORE comes up from 6 o'clock (yellow to about 1.25 mm) and RUNS UP THE
  INFERIOR-TEMPORAL RIM, touching the outline, for about 0.8 mm. A vein arches over the zone 0.8 to 1.2 mm
  above the fovea.
- S: THAT VEIN IS YELLOW (40 um and more) ALONG THE RIM, to about 0.7 mm from the fovea, on the outline: the
  check's fault of S once more, on a fresh eye. Bare areas nasal of the zone and above it.
- B-, B0: U.
- B*: the rim vein as in U; its yellow band ends about 0.2 mm nearer (about 1.05 mm), away from the rim;
  no wider to my eye where it follows the rim. Fewer thin twigs. Nothing else that U lacks.
- Pole: one picture beyond the reach in all five; no seam; I cannot find the shared edge by eye.

#### 3005 (fresh; zone about 0.33 mm, small)
- U: the plainest sunburst of the twelve: three straight veins of about 30 um run to the rim itself from
  temporal, from superior-nasal and from inferior-nasal (yellow to 1.2 mm on the last), with straight
  arteries between them; few thin twigs.
- S: the inferior-nasal vein is yellow to about 0.75 mm; the superior-nasal one to about 0.9 mm; an artery
  arches under the zone 0.45 mm below the fovea; combs on the temporal vein; bare areas inferior and nasal.
- B-, B0: U.
- B*: the three straight veins as in U, with their widths; yellow bands as in U near the zone (new short
  bands only at the edge of the 1.5 mm window). Fewer thin twigs below and nasal of the zone. Nothing I
  could point at that U lacks: the straight veins to the rim, which are what gives this eye away, are U's
  and stay.
- Pole: one picture beyond the reach; no seam.

#### 3004 (fresh; zone about 0.37 mm)
- U: A VEIN ON A YELLOW BAND (40 um and more) COMES UP FROM 6 O'CLOCK TO ABOUT 0.65 mm FROM THE FOVEA
  (inferior-temporal of the zone) and runs on temporally 0.2 mm outside the rim: the unchanged engine's own
  wide vessel near the zone, on a fresh eye. Above the zone an artery of about 30 um crosses a vein of about
  30 um, curls back, and its side branch crosses the same vein again 0.2 mm on (a braid), 0.8 mm from the fovea.
- S: the yellow band reaches about 0.55 mm; a yellow artery comes down from 12 o'clock and runs thick along
  the upper rim; combs superior-nasal; bare area nasal of the zone.
- B-, B0: U.
- B*: the wide vein and its band as in U (no nearer). The braid above the zone is U's and stays; zoom
  (0.8 mm window, U | B*): under B* two thin venous twigs lie across the artery besides (five crossings of
  artery and vein in the window where U has three). Fewer thin twigs elsewhere.
- Pole: one picture beyond the reach; no seam.

#### 3006 (fresh; zone about 0.53 mm, the largest of the twelve)
- U: AN ARTERY OF ABOUT 25 um RUNS ALONG THE SUPERIOR-TEMPORAL RIM, 0.05 to 0.1 mm outside the outline, for
  about a millimetre, and a vein runs beside it above the zone for about 0.5 mm (rails). A vein comes up to
  the temporal rim from a yellow vein (band to about 1.25 mm).
- S: the rim artery thicker and on the outline; a vein runs down the whole temporal rim on the outline;
  bare areas superior-temporal and nasal.
- B-, B0: U.
- B*: the rim artery and the vein beside it as in U. At 3 mm scale an open area above the zone, about 0.8 mm
  across at 1 to 1.8 mm from the fovea, where U has four or five vessels (grey in the last panel). No comb,
  ring or wide vessel nearer.
- Pole: one picture beyond the reach; no seam.

#### What I saw, over the twelve eyes (before the counts were read)
- U has the sunburst in 12 of 12. In 9 of 12 eyes (2004, 2009, 2011, 104, 3001, 3002, 3003, 3004, 3006) a
  vessel of U of 25 um or more RUNS ALONG THE RIM of the planned zone for half a millimetre or more; in two
  (2011, 3004) it is 40 um and more within 0.7 mm of the fovea. U also has, in single eyes, a braid of an
  artery with a vein (2008, 3004), lenses of two prongs side by side (2002), a hairpin (104, 2002).
- S: in 12 of 12 an emptier macula with bare areas of about a millimetre; combs in at least 9; a vessel on a
  yellow band nearer than in U in 10; the rim vessels of U thicker and on the outline; new rim vessels
  (2002, 2011, 3002, 3006). The check's reading stands on six fresh eyes.
- B- and B0: I cannot tell either from U on any sheet without the grey panel.
- B*: the wide and middle vessels of U, with U's rim vessels, braids, lenses and hairpins, in 12 of 12. What
  B* adds that I could point at: fewer thin twigs in 12 of 12 (a thinner sunburst, still a sunburst); an
  open area that U lacks in 5 of 12 (2008, 2011, 3002, 3006, and less plainly 2009), each smaller than the
  bare areas of S; yellow bands that end 0.1 to 0.4 mm nearer in 4 (2004, 2009, 3002, 3003), none along the
  rim; more crossings of thin twigs over a vessel of the other kind at two places (3001, 3004); a lens of two
  venous prongs (2011). No comb, no ring of thin vessels, no blind wide end, no wide vessel at the rim that
  U lacks, in any of the twelve.
- One reading withdrawn after a zoom (the hook of 2008, which is U's).

#### Fundus drawings (sheets/fundus_SEED.png, sheets/fundus_macula_SEED.png; seeds 101 to 104, U | B*)
The labeller's masks by vnv.observation.render, each eye in the frame and by the hand the report gives it.
- 101, whole field: I cannot tell the two drawings apart at the size of the field. The fan of dashed twigs
  between nerve head and macula is in both; a few twigs temporal and above the macula differ.
- 101, macula (6.2 mm, three times enlarged; with the difference U against B* and, beside it, the difference
  of U against U drawn by another hand): every wide and middle stroke is in both drawings. The pixels that
  only one of the two has are single thin twigs and edges of strokes, spread over the macula; the
  "another hand" panel shows as many of them, of the same kind. I see nothing in the B* drawing that a
  second hand on the unchanged eye does not also do, except that the twigs that differ lie within about
  2 mm of the fovea in the first and anywhere in the second.
- 102, 103, 104, macula: the same. 102: a few thin twigs above and nasal of the zone gone or moved, one
  short vein stub added. 103 (a sparse hand): hardly a difference. 104: thin twigs nasal of the zone moved.
  No stroke of a wide vessel nearer the fovea in any of the four; no bare patch I could point at; the zone
  reads the same size.
- So at the scale of a fundus drawing a B* eye is the unchanged eye in another hand, to my eye. It is not
  more like a real mask by anything I can see: the straight strokes aimed at the fovea are the same strokes.

#### Simulated OCTA pictures (sheets/octa_3001.png, sheets/octa_3002.png; U | B*)
The harness's own picture of its first acquisition (AngioVue 3 mm, form VL, superficial slab, 304 pixels,
shown at 776), of the network that the bed generator's copy builds on the trees of U and of B*. Simulated
pictures; no real picture was opened, so "like a real one" below is held against what I know of real 3 mm
angiograms in general, not against a picture beside it. The first look anyone has had at an OCTA picture of
a bounded eye.
- 3001: in both pictures a dark zone with twenty or more bright lines of middle width aimed at it from all
  sides, most of them straight, and a fine grey mesh between them. Under B* the wide and middle bright
  lines are the same lines in the same places; a handful of thin bright lines are gone (above and
  nasal-inferior of the zone) and the mesh shows through instead; one darker gap superior-nasal. I could
  not say which of the two is "the changed one" without the other beside it.
- 3002: the same. Under B* a darker oval nasal of the zone between two bright vessels, and fewer thin
  bright lines below the zone.
- Neither picture reads more like a real angiogram than the other to me. What gives both away is in both:
  many straight bright lines that run to the rim of the zone like spokes, and a mesh of the bed that is
  finer and more closed than the open polygons of a real superficial slab. B* takes some of the thinnest
  spokes and none of the others.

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

**Disk.** The folder held about 420 MB at its largest and holds 45 MB now. Deleted after measuring: the
node tables, the eyes and networks of the OCTA step, the node tables and drawings inside the two reports,
the reduced sheets for looking. Each is made again by the script named above (`./py.sh code/grow.py SEED`
grows one eye under the five variants in about 50 s).

## Appendix A. What I saw, counted: every table per eye

**a. Nearest row of 40 um and more (mm from the fovea)**

| eye | U | S | B- | B0 | B* |
|---|---|---|---|---|---|
| 2002 | 1.72 | 1.02 | 1.72 | 1.72 | 1.72 |
| 2004 | 1.17 | 0.61 | 1.17 | 1.17 | 0.79 |
| 2008 | 1.10 | 0.96 | 1.10 | 1.10 | 1.07 |
| 2009 | 1.42 | 0.86 | 1.42 | 1.42 | 1.15 |
| 2011 | 0.56 | 0.56 | 0.56 | 0.56 | 0.56 |
| 104 | 0.95 | 0.89 | 0.95 | 0.95 | 0.95 |
| 3001 (fresh) | 1.16 | 1.14 | 1.16 | 1.16 | 1.16 |
| 3002 (fresh) | 1.00 | 0.88 | 1.00 | 1.00 | 0.90 |
| 3003 (fresh) | 1.24 | 0.71 | 1.24 | 1.24 | 1.07 |
| 3004 (fresh) | 0.66 | 0.55 | 0.67 | 0.67 | 0.67 |
| 3005 (fresh) | 1.20 | 0.74 | 1.20 | 1.20 | 1.20 |
| 3006 (fresh) | 1.25 | 1.24 | 1.25 | 1.25 | 1.25 |
| **mean of the 12** | 1.12 | 0.85 | 1.12 | 1.12 | 1.04 |
| mean of the six judging / the six fresh | 1.15 / 1.09 | 0.82 / 0.88 | 1.15 / 1.09 | 1.15 / 1.09 | 1.04 / 1.04 |
| **worst eye** (least) | 0.56 (eye 2011) | 0.55 (eye 3004) | 0.56 (eye 2011) | 0.56 (eye 2011) | 0.56 (eye 2011) |
| **eyes: within 0.6 mm** | 1 of 12 | 2 of 12 | 1 of 12 | 1 of 12 | 1 of 12 |
| **eyes: within 0.85 mm** | 2 of 12 | 5 of 12 | 2 of 12 | 2 of 12 | 3 of 12 |
| **eyes: more than 0.05 mm nearer than in U** | 0 of 12 | 9 of 12 | 0 of 12 | 0 of 12 | 4 of 12 |

**a. Widest row within 0.8 mm of the fovea (um)**

| eye | U | S | B- | B0 | B* |
|---|---|---|---|---|---|
| 2002 | 22.4 | 33.8 | 22.4 | 22.8 | 22.4 |
| 2004 | 38.8 | 43.5 | 38.8 | 38.8 | 40.8 |
| 2008 | 32.6 | 37.5 | 32.6 | 32.6 | 34.2 |
| 2009 | 30.7 | 38.6 | 30.7 | 30.7 | 32.8 |
| 2011 | 45.1 | 43.7 | 45.1 | 45.1 | 45.7 |
| 104 | 34.0 | 37.8 | 34.0 | 34.0 | 34.3 |
| 3001 (fresh) | 25.7 | 35.4 | 25.7 | 25.7 | 27.4 |
| 3002 (fresh) | 31.1 | 36.6 | 31.1 | 31.1 | 32.2 |
| 3003 (fresh) | 37.1 | 45.3 | 37.1 | 37.1 | 38.2 |
| 3004 (fresh) | 45.7 | 51.1 | 45.7 | 45.7 | 46.7 |
| 3005 (fresh) | 34.5 | 41.6 | 34.5 | 34.5 | 35.9 |
| 3006 (fresh) | 28.9 | 29.9 | 31.2 | 28.9 | 30.9 |
| **mean of the 12** | 33.9 | 39.6 | 34.1 | 33.9 | 35.1 |
| mean of the six judging / the six fresh | 33.9 / 33.8 | 39.2 / 40.0 | 33.9 / 34.2 | 34.0 / 33.8 | 35.0 / 35.2 |
| **worst eye** (greatest) | 45.7 (eye 3004) | 51.1 (eye 3004) | 45.7 (eye 3004) | 45.7 (eye 3004) | 46.7 (eye 3004) |
| **eyes: 40 um and more** | 2 of 12 | 5 of 12 | 2 of 12 | 2 of 12 | 3 of 12 |
| **eyes: more than a tenth wider than in U** | 0 of 12 | 10 of 12 | 0 of 12 | 0 of 12 | 0 of 12 |

**a. Widest row at the rim (its middle less than 0.15 mm outside the planned outline; um)**

| eye | U | S | B- | B0 | B* |
|---|---|---|---|---|---|
| 2002 | 11.7 | 28.5 | 11.5 | 11.7 | 11.7 |
| 2004 | 36.2 | 36.6 | 36.2 | 36.2 | 37.3 |
| 2008 | 23.8 | 31.1 | 23.8 | 23.8 | 23.8 |
| 2009 | 24.8 | 29.1 | 24.8 | 24.8 | 24.8 |
| 2011 | 44.4 | 42.8 | 44.4 | 44.4 | 45.0 |
| 104 | 24.3 | 24.9 | 24.3 | 24.3 | 24.3 |
| 3001 (fresh) | 23.1 | 31.8 | 24.0 | 24.0 | 23.6 |
| 3002 (fresh) | 27.4 | 32.5 | 27.4 | 27.4 | 28.9 |
| 3003 (fresh) | 28.8 | 24.7 | 28.8 | 28.8 | 28.8 |
| 3004 (fresh) | 20.8 | 24.4 | 20.8 | 21.7 | 20.8 |
| 3005 (fresh) | 20.6 | 17.8 | 20.6 | 20.6 | 20.6 |
| 3006 (fresh) | 28.2 | 25.3 | 30.7 | 28.2 | 29.1 |
| **mean of the 12** | 26.2 | 29.1 | 26.4 | 26.3 | 26.5 |
| mean of the six judging / the six fresh | 27.5 / 24.8 | 32.2 / 26.1 | 27.5 / 25.4 | 27.5 / 25.1 | 27.8 / 25.3 |
| **worst eye** (greatest) | 44.4 (eye 2011) | 42.8 (eye 2011) | 44.4 (eye 2011) | 44.4 (eye 2011) | 45.0 (eye 2011) |
| **eyes: 30 um and more** | 2 of 12 | 5 of 12 | 3 of 12 | 2 of 12 | 2 of 12 |
| **eyes: 40 um and more** | 1 of 12 | 1 of 12 | 1 of 12 | 1 of 12 | 1 of 12 |
| **eyes: more than a tenth wider than in U** | 0 of 12 | 6 of 12 | 0 of 12 | 0 of 12 | 0 of 12 |

**b. Rows of 25 um and more along the rim (within 0.3 mm outside the outline, more than 60 degrees off the radius; mm)**

| eye | U | S | B- | B0 | B* |
|---|---|---|---|---|---|
| 2002 | 0.00 | 0.36 | 0.00 | 0.00 | 0.00 |
| 2004 | 0.80 | 0.55 | 0.72 | 0.80 | 0.71 |
| 2008 | 0.09 | 0.47 | 0.09 | 0.09 | 0.15 |
| 2009 | 0.40 | 0.62 | 0.41 | 0.40 | 0.46 |
| 2011 | 0.34 | 0.84 | 0.36 | 0.36 | 0.34 |
| 104 | 0.11 | 0.22 | 0.10 | 0.10 | 0.11 |
| 3001 (fresh) | 0.00 | 0.16 | 0.00 | 0.00 | 0.00 |
| 3002 (fresh) | 0.18 | 0.58 | 0.22 | 0.21 | 0.24 |
| 3003 (fresh) | 0.42 | 0.45 | 0.42 | 0.42 | 0.42 |
| 3004 (fresh) | 0.42 | 1.03 | 0.42 | 0.39 | 0.47 |
| 3005 (fresh) | 0.00 | 0.16 | 0.00 | 0.00 | 0.00 |
| 3006 (fresh) | 0.53 | 0.31 | 0.49 | 0.53 | 0.63 |
| **mean of the 12** | 0.27 | 0.48 | 0.27 | 0.28 | 0.29 |
| mean of the six judging / the six fresh | 0.29 / 0.26 | 0.51 / 0.45 | 0.28 / 0.26 | 0.29 / 0.26 | 0.29 / 0.29 |
| **worst eye** (greatest) | 0.80 (eye 2004) | 1.03 (eye 3004) | 0.72 (eye 2004) | 0.80 (eye 2004) | 0.71 (eye 2004) |
| **eyes: 0.5 mm and more** | 2 of 12 | 5 of 12 | 1 of 12 | 2 of 12 | 2 of 12 |
| **eyes: more than 0.2 mm more than in U** | 0 of 12 | 6 of 12 | 0 of 12 | 0 of 12 | 0 of 12 |

**b. The same for rows of 20 um and more (mm)**

| eye | U | S | B- | B0 | B* |
|---|---|---|---|---|---|
| 2002 | 0.00 | 0.89 | 0.00 | 0.00 | 0.00 |
| 2004 | 0.86 | 0.85 | 0.92 | 0.86 | 0.81 |
| 2008 | 0.37 | 0.64 | 0.37 | 0.36 | 0.35 |
| 2009 | 0.54 | 0.85 | 0.47 | 0.54 | 0.55 |
| 2011 | 1.06 | 1.63 | 1.03 | 1.00 | 0.70 |
| 104 | 0.49 | 0.44 | 0.36 | 0.36 | 0.34 |
| 3001 (fresh) | 0.53 | 0.30 | 0.14 | 0.18 | 0.14 |
| 3002 (fresh) | 0.21 | 0.91 | 0.44 | 0.25 | 0.24 |
| 3003 (fresh) | 0.75 | 1.00 | 0.79 | 0.79 | 0.79 |
| 3004 (fresh) | 0.42 | 1.25 | 0.43 | 0.39 | 0.47 |
| 3005 (fresh) | 0.00 | 0.38 | 0.00 | 0.00 | 0.00 |
| 3006 (fresh) | 0.91 | 0.96 | 0.78 | 0.94 | 0.88 |
| **mean of the 12** | 0.51 | 0.84 | 0.48 | 0.47 | 0.44 |
| mean of the six judging / the six fresh | 0.55 / 0.47 | 0.88 / 0.80 | 0.52 / 0.43 | 0.52 / 0.42 | 0.46 / 0.42 |
| **worst eye** (greatest) | 1.06 (eye 2011) | 1.63 (eye 2011) | 1.03 (eye 2011) | 1.00 (eye 2011) | 0.88 (eye 3006) |
| **eyes: 0.5 mm and more** | 6 of 12 | 9 of 12 | 4 of 12 | 5 of 12 | 5 of 12 |
| **eyes: more than 0.2 mm more than in U** | 0 of 12 | 8 of 12 | 1 of 12 | 0 of 12 | 0 of 12 |

**c. Rows under 15 um at 0.8 to 1.5 mm: share of their length more than 60 degrees off the radius (no direction: 0.33)**

| eye | U | S | B- | B0 | B* |
|---|---|---|---|---|---|
| 2002 | 0.20 | 0.61 | 0.31 | 0.26 | 0.47 |
| 2004 | 0.17 | 0.62 | 0.15 | 0.19 | 0.43 |
| 2008 | 0.17 | 0.61 | 0.23 | 0.21 | 0.38 |
| 2009 | 0.20 | 0.65 | 0.26 | 0.21 | 0.40 |
| 2011 | 0.20 | 0.61 | 0.26 | 0.21 | 0.45 |
| 104 | 0.16 | 0.62 | 0.25 | 0.20 | 0.37 |
| 3001 (fresh) | 0.17 | 0.67 | 0.30 | 0.20 | 0.45 |
| 3002 (fresh) | 0.21 | 0.64 | 0.24 | 0.24 | 0.45 |
| 3003 (fresh) | 0.16 | 0.61 | 0.23 | 0.20 | 0.35 |
| 3004 (fresh) | 0.18 | 0.63 | 0.24 | 0.22 | 0.42 |
| 3005 (fresh) | 0.21 | 0.75 | 0.35 | 0.30 | 0.48 |
| 3006 (fresh) | 0.17 | 0.48 | 0.23 | 0.20 | 0.40 |
| **mean of the 12** | 0.18 | 0.63 | 0.25 | 0.22 | 0.42 |
| mean of the six judging / the six fresh | 0.19 / 0.18 | 0.62 / 0.63 | 0.24 / 0.26 | 0.21 / 0.23 | 0.42 / 0.43 |
| **worst eye** (greatest) | 0.21 (eye 3002) | 0.75 (eye 3005) | 0.35 (eye 3005) | 0.30 (eye 3005) | 0.48 (eye 3005) |
| **eyes: above 0.5** | 0 of 12 | 11 of 12 | 0 of 12 | 0 of 12 | 0 of 12 |
| **eyes: above 0.4** | 0 of 12 | 12 of 12 | 0 of 12 | 0 of 12 | 9 of 12 |

**c. The same rows: share within 30 degrees of the radius (no direction: 0.33)**

| eye | U | S | B- | B0 | B* |
|---|---|---|---|---|---|
| 2002 | 0.48 | 0.13 | 0.35 | 0.40 | 0.24 |
| 2004 | 0.58 | 0.12 | 0.56 | 0.61 | 0.36 |
| 2008 | 0.42 | 0.15 | 0.44 | 0.44 | 0.29 |
| 2009 | 0.50 | 0.12 | 0.38 | 0.48 | 0.35 |
| 2011 | 0.44 | 0.13 | 0.39 | 0.41 | 0.30 |
| 104 | 0.60 | 0.10 | 0.49 | 0.54 | 0.34 |
| 3001 (fresh) | 0.51 | 0.08 | 0.38 | 0.46 | 0.27 |
| 3002 (fresh) | 0.46 | 0.12 | 0.41 | 0.45 | 0.25 |
| 3003 (fresh) | 0.58 | 0.13 | 0.47 | 0.52 | 0.33 |
| 3004 (fresh) | 0.56 | 0.10 | 0.49 | 0.54 | 0.26 |
| 3005 (fresh) | 0.45 | 0.07 | 0.41 | 0.43 | 0.25 |
| 3006 (fresh) | 0.49 | 0.17 | 0.44 | 0.49 | 0.28 |
| **mean of the 12** | 0.51 | 0.12 | 0.43 | 0.48 | 0.29 |
| mean of the six judging / the six fresh | 0.50 / 0.51 | 0.12 / 0.11 | 0.43 / 0.43 | 0.48 / 0.48 | 0.31 / 0.27 |
| **worst eye** (greatest) | 0.60 (eye 104) | 0.17 (eye 3006) | 0.56 (eye 2004) | 0.61 (eye 2004) | 0.36 (eye 2004) |
| **eyes: above 0.4** | 12 of 12 | 0 of 12 | 8 of 12 | 11 of 12 | 0 of 12 |

**c. Length of rows under 15 um at 0.8 to 1.5 mm (mm)**

| eye | U | S | B- | B0 | B* |
|---|---|---|---|---|---|
| 2002 | 19.2 | 15.0 | 14.7 | 15.5 | 14.9 |
| 2004 | 13.8 | 14.0 | 11.7 | 11.9 | 12.5 |
| 2008 | 16.3 | 15.0 | 14.8 | 14.4 | 13.0 |
| 2009 | 17.9 | 16.7 | 14.7 | 15.2 | 16.1 |
| 2011 | 16.5 | 14.1 | 14.4 | 14.1 | 13.3 |
| 104 | 19.3 | 18.2 | 15.2 | 15.6 | 16.0 |
| 3001 (fresh) | 19.4 | 16.6 | 17.8 | 17.7 | 14.3 |
| 3002 (fresh) | 20.8 | 22.3 | 18.4 | 19.1 | 20.8 |
| 3003 (fresh) | 22.5 | 17.7 | 18.7 | 20.1 | 18.5 |
| 3004 (fresh) | 17.8 | 16.9 | 15.3 | 15.5 | 15.5 |
| 3005 (fresh) | 14.4 | 16.1 | 12.5 | 13.4 | 12.7 |
| 3006 (fresh) | 19.9 | 15.5 | 16.7 | 17.1 | 15.1 |
| **mean of the 12** | 18.1 | 16.5 | 15.4 | 15.8 | 15.2 |
| mean of the six judging / the six fresh | 17.2 / 19.1 | 15.5 / 17.5 | 14.2 / 16.6 | 14.4 / 17.2 | 14.3 / 16.1 |
| **worst eye** (least) | 13.8 (eye 2004) | 14.0 (eye 2004) | 11.7 (eye 2004) | 11.9 (eye 2004) | 12.5 (eye 2004) |
| **eyes: more than a fifth less than in U** | 0 of 12 | 3 of 12 | 2 of 12 | 0 of 12 | 4 of 12 |

**d. Side branches within 2.4 mm that leave at 70 to 110 degrees (share)**

| eye | U | S | B- | B0 | B* |
|---|---|---|---|---|---|
| 2002 | 0.37 | 0.44 | 0.37 | 0.36 | 0.43 |
| 2004 | 0.38 | 0.45 | 0.39 | 0.39 | 0.41 |
| 2008 | 0.39 | 0.48 | 0.39 | 0.37 | 0.43 |
| 2009 | 0.39 | 0.45 | 0.41 | 0.42 | 0.43 |
| 2011 | 0.43 | 0.44 | 0.44 | 0.41 | 0.40 |
| 104 | 0.34 | 0.47 | 0.39 | 0.37 | 0.42 |
| 3001 (fresh) | 0.37 | 0.44 | 0.39 | 0.39 | 0.38 |
| 3002 (fresh) | 0.35 | 0.44 | 0.35 | 0.34 | 0.39 |
| 3003 (fresh) | 0.29 | 0.39 | 0.33 | 0.33 | 0.39 |
| 3004 (fresh) | 0.38 | 0.50 | 0.40 | 0.39 | 0.43 |
| 3005 (fresh) | 0.29 | 0.43 | 0.32 | 0.32 | 0.35 |
| 3006 (fresh) | 0.38 | 0.44 | 0.39 | 0.38 | 0.42 |
| **mean of the 12** | 0.36 | 0.45 | 0.38 | 0.37 | 0.41 |
| mean of the six judging / the six fresh | 0.38 / 0.35 | 0.45 / 0.44 | 0.40 / 0.36 | 0.39 / 0.36 | 0.42 / 0.39 |
| **worst eye** (greatest) | 0.43 (eye 2011) | 0.50 (eye 3004) | 0.44 (eye 2011) | 0.42 (eye 2009) | 0.43 (eye 2008) |
| **eyes: above 0.5** | 0 of 12 | 1 of 12 | 0 of 12 | 0 of 12 | 0 of 12 |

**d. Median angle at which a side branch leaves its trunk, within 2.4 mm (degrees)**

| eye | U | S | B- | B0 | B* |
|---|---|---|---|---|---|
| 2002 | 60 | 67 | 61 | 61 | 66 |
| 2004 | 64 | 69 | 65 | 64 | 66 |
| 2008 | 65 | 70 | 65 | 64 | 67 |
| 2009 | 65 | 67 | 68 | 67 | 67 |
| 2011 | 66 | 67 | 67 | 65 | 66 |
| 104 | 65 | 69 | 65 | 65 | 67 |
| 3001 (fresh) | 65 | 67 | 65 | 65 | 65 |
| 3002 (fresh) | 62 | 67 | 62 | 62 | 64 |
| 3003 (fresh) | 62 | 67 | 64 | 64 | 64 |
| 3004 (fresh) | 64 | 71 | 64 | 65 | 66 |
| 3005 (fresh) | 60 | 68 | 61 | 61 | 64 |
| 3006 (fresh) | 66 | 69 | 66 | 65 | 68 |
| **mean of the 12** | 63.7 | 68.0 | 64.3 | 64.1 | 65.8 |
| mean of the six judging / the six fresh | 64.1 / 63.2 | 67.9 / 68.0 | 65.1 / 63.6 | 64.4 / 63.7 | 66.6 / 65.0 |
| **worst eye** (greatest) | 66 (eye 2011) | 71 (eye 3004) | 68 (eye 2009) | 67 (eye 2009) | 68 (eye 3006) |
| **eyes: above 70** | 0 of 12 | 1 of 12 | 0 of 12 | 0 of 12 | 0 of 12 |

**d. Combs (four or more twigs at right angles on 0.5 mm of one trunk), within 2.4 mm**

| eye | U | S | B- | B0 | B* |
|---|---|---|---|---|---|
| 2002 | 1 | 6 | 1 | 1 | 1 |
| 2004 | 0 | 6 | 0 | 0 | 3 |
| 2008 | 4 | 9 | 3 | 3 | 0 |
| 2009 | 2 | 9 | 2 | 2 | 4 |
| 2011 | 9 | 6 | 7 | 6 | 5 |
| 104 | 4 | 11 | 6 | 6 | 4 |
| 3001 (fresh) | 5 | 7 | 6 | 5 | 7 |
| 3002 (fresh) | 5 | 9 | 2 | 3 | 5 |
| 3003 (fresh) | 5 | 6 | 4 | 4 | 6 |
| 3004 (fresh) | 4 | 8 | 4 | 4 | 4 |
| 3005 (fresh) | 1 | 6 | 2 | 1 | 2 |
| 3006 (fresh) | 2 | 7 | 1 | 1 | 2 |
| **mean of the 12** | 3.5 | 7.5 | 3.2 | 3.0 | 3.6 |
| mean of the six judging / the six fresh | 3.3 / 3.7 | 7.8 / 7.2 | 3.2 / 3.2 | 3.0 / 3.0 | 2.8 / 4.3 |
| **worst eye** (greatest) | 9 (eye 2011) | 11 (eye 104) | 7 (eye 2011) | 6 (eye 2011) | 7 (eye 3001) |
| **eyes: more than in U** | 0 of 12 | 11 of 12 | 3 of 12 | 1 of 12 | 5 of 12 |
| **eyes: three or more than in U** | 0 of 12 | 9 of 12 | 0 of 12 | 0 of 12 | 1 of 12 |

**e. Arterial rows of 20 um and more within 2 mm that run beside a venous row of 20 um and more (within 0.1 mm and 30 degrees; mm)**

| eye | U | S | B- | B0 | B* |
|---|---|---|---|---|---|
| 2002 | 0.29 | 0.03 | 0.21 | 0.28 | 0.00 |
| 2004 | 2.25 | 0.78 | 2.20 | 2.17 | 1.89 |
| 2008 | 0.61 | 0.26 | 0.44 | 0.44 | 0.28 |
| 2009 | 0.81 | 0.33 | 1.15 | 1.09 | 0.55 |
| 2011 | 0.86 | 0.44 | 0.63 | 0.72 | 0.51 |
| 104 | 0.78 | 0.46 | 0.96 | 0.50 | 0.49 |
| 3001 (fresh) | 0.40 | 0.11 | 0.50 | 0.40 | 0.23 |
| 3002 (fresh) | 0.03 | 0.07 | 0.15 | 0.13 | 0.00 |
| 3003 (fresh) | 0.19 | 0.03 | 0.34 | 0.21 | 0.32 |
| 3004 (fresh) | 0.35 | 1.05 | 0.44 | 0.44 | 0.29 |
| 3005 (fresh) | 1.45 | 0.42 | 0.96 | 0.94 | 1.51 |
| 3006 (fresh) | 0.72 | 0.24 | 0.93 | 0.88 | 0.50 |
| **mean of the 12** | 0.73 | 0.35 | 0.74 | 0.68 | 0.55 |
| mean of the six judging / the six fresh | 0.93 / 0.52 | 0.38 / 0.32 | 0.93 / 0.55 | 0.87 / 0.50 | 0.62 / 0.48 |
| **worst eye** (greatest) | 2.25 (eye 2004) | 1.05 (eye 3004) | 2.20 (eye 2004) | 2.17 (eye 2004) | 1.89 (eye 2004) |
| **eyes: more than 0.3 mm more than in U** | 0 of 12 | 1 of 12 | 1 of 12 | 0 of 12 | 0 of 12 |

**e. Crossings of an arterial with a venous row of 12 um and more within 1.8 mm**

| eye | U | S | B- | B0 | B* |
|---|---|---|---|---|---|
| 2002 | 33 | 22 | 24 | 26 | 20 |
| 2004 | 76 | 53 | 68 | 68 | 57 |
| 2008 | 68 | 37 | 65 | 62 | 52 |
| 2009 | 64 | 38 | 60 | 59 | 47 |
| 2011 | 54 | 31 | 44 | 50 | 31 |
| 104 | 57 | 32 | 57 | 52 | 48 |
| 3001 (fresh) | 33 | 28 | 28 | 31 | 26 |
| 3002 (fresh) | 39 | 25 | 34 | 37 | 36 |
| 3003 (fresh) | 33 | 22 | 38 | 32 | 31 |
| 3004 (fresh) | 63 | 54 | 56 | 62 | 51 |
| 3005 (fresh) | 88 | 57 | 71 | 77 | 71 |
| 3006 (fresh) | 27 | 19 | 24 | 25 | 23 |
| **mean of the 12** | 52.9 | 34.8 | 47.4 | 48.4 | 41.1 |
| mean of the six judging / the six fresh | 58.7 / 47.2 | 35.5 / 34.2 | 53.0 / 41.8 | 52.8 / 44.0 | 42.5 / 39.7 |
| **worst eye** (greatest) | 88 (eye 3005) | 57 (eye 3005) | 71 (eye 3005) | 77 (eye 3005) | 71 (eye 3005) |
| **eyes: more than a fifth more than in U** | 0 of 12 | 0 of 12 | 0 of 12 | 0 of 12 | 0 of 12 |
| **eyes: more than a fifth fewer than in U** | 0 of 12 | 10 of 12 | 1 of 12 | 1 of 12 | 6 of 12 |

**e. Braids (two such crossings of one arterial with one venous course less than 0.4 mm apart)**

| eye | U | S | B- | B0 | B* |
|---|---|---|---|---|---|
| 2002 | 3 | 0 | 0 | 1 | 0 |
| 2004 | 18 | 6 | 13 | 13 | 10 |
| 2008 | 2 | 3 | 2 | 1 | 0 |
| 2009 | 6 | 4 | 5 | 5 | 2 |
| 2011 | 4 | 2 | 2 | 1 | 1 |
| 104 | 10 | 1 | 6 | 6 | 4 |
| 3001 (fresh) | 0 | 4 | 0 | 0 | 0 |
| 3002 (fresh) | 1 | 3 | 0 | 0 | 0 |
| 3003 (fresh) | 4 | 0 | 3 | 2 | 3 |
| 3004 (fresh) | 7 | 6 | 4 | 6 | 5 |
| 3005 (fresh) | 6 | 6 | 2 | 9 | 12 |
| 3006 (fresh) | 1 | 0 | 1 | 1 | 1 |
| **mean of the 12** | 5.2 | 2.9 | 3.2 | 3.8 | 3.2 |
| mean of the six judging / the six fresh | 7.2 / 3.2 | 2.7 / 3.2 | 4.7 / 1.7 | 4.5 / 3.0 | 2.8 / 3.5 |
| **worst eye** (greatest) | 18 (eye 2004) | 6 (eye 2004) | 13 (eye 2004) | 13 (eye 2004) | 12 (eye 3005) |
| **eyes: more than in U** | 0 of 12 | 3 of 12 | 0 of 12 | 1 of 12 | 1 of 12 |
| **eyes: one or more** | 11 of 12 | 9 of 12 | 9 of 12 | 10 of 12 | 8 of 12 |

**f. Tissue farther than 0.15 mm from every row, 0.8 to 1.5 mm (share)**

| eye | U | S | B- | B0 | B* |
|---|---|---|---|---|---|
| 2002 | 0.009 | 0.049 | 0.010 | 0.007 | 0.026 |
| 2004 | 0.012 | 0.028 | 0.011 | 0.012 | 0.023 |
| 2008 | 0.005 | 0.037 | 0.006 | 0.005 | 0.027 |
| 2009 | 0.001 | 0.024 | 0.001 | 0.001 | 0.002 |
| 2011 | 0.014 | 0.062 | 0.005 | 0.011 | 0.030 |
| 104 | 0.007 | 0.024 | 0.004 | 0.004 | 0.007 |
| 3001 (fresh) | 0.010 | 0.032 | 0.005 | 0.006 | 0.013 |
| 3002 (fresh) | 0.003 | 0.006 | 0.001 | 0.001 | 0.006 |
| 3003 (fresh) | 0.001 | 0.029 | 0.001 | 0.002 | 0.002 |
| 3004 (fresh) | 0.002 | 0.027 | 0.001 | 0.001 | 0.016 |
| 3005 (fresh) | 0.005 | 0.020 | 0.008 | 0.005 | 0.014 |
| 3006 (fresh) | 0.006 | 0.034 | 0.006 | 0.007 | 0.025 |
| **mean of the 12** | 0.006 | 0.031 | 0.005 | 0.005 | 0.016 |
| mean of the six judging / the six fresh | 0.008 / 0.004 | 0.037 / 0.025 | 0.006 / 0.004 | 0.007 / 0.004 | 0.019 / 0.013 |
| **worst eye** (greatest) | 0.014 (eye 2011) | 0.062 (eye 2011) | 0.011 (eye 2004) | 0.012 (eye 2004) | 0.030 (eye 2011) |
| **eyes: above 0.03** | 0 of 12 | 5 of 12 | 0 of 12 | 0 of 12 | 1 of 12 |

**f. Tissue farther than 0.15 mm from every row, 1.5 to 2 mm (share)**

| eye | U | S | B- | B0 | B* |
|---|---|---|---|---|---|
| 2002 | 0.032 | 0.055 | 0.013 | 0.023 | 0.030 |
| 2004 | 0.004 | 0.017 | 0.004 | 0.004 | 0.021 |
| 2008 | 0.011 | 0.046 | 0.016 | 0.015 | 0.041 |
| 2009 | 0.002 | 0.024 | 0.001 | 0.002 | 0.017 |
| 2011 | 0.010 | 0.052 | 0.011 | 0.009 | 0.040 |
| 104 | 0.013 | 0.035 | 0.006 | 0.006 | 0.025 |
| 3001 (fresh) | 0.002 | 0.025 | 0.002 | 0.002 | 0.015 |
| 3002 (fresh) | 0.006 | 0.037 | 0.005 | 0.004 | 0.014 |
| 3003 (fresh) | 0.012 | 0.049 | 0.012 | 0.013 | 0.046 |
| 3004 (fresh) | 0.001 | 0.022 | 0.003 | 0.003 | 0.018 |
| 3005 (fresh) | 0.015 | 0.048 | 0.019 | 0.015 | 0.038 |
| 3006 (fresh) | 0.012 | 0.059 | 0.012 | 0.014 | 0.035 |
| **mean of the 12** | 0.010 | 0.039 | 0.009 | 0.009 | 0.028 |
| mean of the six judging / the six fresh | 0.012 / 0.008 | 0.038 / 0.040 | 0.009 / 0.009 | 0.010 / 0.009 | 0.029 / 0.028 |
| **worst eye** (greatest) | 0.032 (eye 2002) | 0.059 (eye 3006) | 0.019 (eye 3005) | 0.023 (eye 2002) | 0.046 (eye 3003) |
| **eyes: above 0.03** | 1 of 12 | 8 of 12 | 0 of 12 | 0 of 12 | 5 of 12 |

**f. Largest patch of tissue farther than 0.15 mm from every row, between 0.8 and 2.4 mm (mm2)**

| eye | U | S | B- | B0 | B* |
|---|---|---|---|---|---|
| 2002 | 0.118 | 0.166 | 0.043 | 0.054 | 0.062 |
| 2004 | 0.036 | 0.104 | 0.037 | 0.037 | 0.059 |
| 2008 | 0.025 | 0.098 | 0.052 | 0.032 | 0.101 |
| 2009 | 0.046 | 0.076 | 0.047 | 0.046 | 0.084 |
| 2011 | 0.035 | 0.275 | 0.035 | 0.035 | 0.113 |
| 104 | 0.148 | 0.076 | 0.090 | 0.090 | 0.182 |
| 3001 (fresh) | 0.038 | 0.078 | 0.026 | 0.026 | 0.041 |
| 3002 (fresh) | 0.020 | 0.091 | 0.020 | 0.019 | 0.026 |
| 3003 (fresh) | 0.045 | 0.130 | 0.044 | 0.043 | 0.126 |
| 3004 (fresh) | 0.049 | 0.060 | 0.050 | 0.050 | 0.053 |
| 3005 (fresh) | 0.059 | 0.126 | 0.089 | 0.061 | 0.083 |
| 3006 (fresh) | 0.039 | 0.113 | 0.014 | 0.038 | 0.061 |
| **mean of the 12** | 0.055 | 0.116 | 0.045 | 0.044 | 0.083 |
| mean of the six judging / the six fresh | 0.068 / 0.042 | 0.133 / 0.100 | 0.050 / 0.040 | 0.049 / 0.040 | 0.100 / 0.065 |
| **worst eye** (greatest) | 0.148 (eye 104) | 0.275 (eye 2011) | 0.090 (eye 104) | 0.090 (eye 104) | 0.182 (eye 104) |
| **eyes: 0.05 mm2 and more** | 3 of 12 | 12 of 12 | 4 of 12 | 4 of 12 | 10 of 12 |
| **eyes: more than twice that of U** | 0 of 12 | 8 of 12 | 1 of 12 | 0 of 12 | 3 of 12 |

**f. Greatest distance of tissue from every row, between 0.8 and 2.4 mm (mm)**

| eye | U | S | B- | B0 | B* |
|---|---|---|---|---|---|
| 2002 | 0.284 | 0.282 | 0.220 | 0.221 | 0.241 |
| 2004 | 0.216 | 0.262 | 0.216 | 0.216 | 0.246 |
| 2008 | 0.200 | 0.248 | 0.242 | 0.214 | 0.222 |
| 2009 | 0.225 | 0.256 | 0.225 | 0.224 | 0.253 |
| 2011 | 0.210 | 0.282 | 0.205 | 0.205 | 0.261 |
| 104 | 0.278 | 0.255 | 0.242 | 0.242 | 0.290 |
| 3001 (fresh) | 0.215 | 0.240 | 0.215 | 0.215 | 0.216 |
| 3002 (fresh) | 0.196 | 0.240 | 0.196 | 0.196 | 0.211 |
| 3003 (fresh) | 0.225 | 0.255 | 0.225 | 0.220 | 0.280 |
| 3004 (fresh) | 0.269 | 0.232 | 0.267 | 0.267 | 0.272 |
| 3005 (fresh) | 0.231 | 0.255 | 0.233 | 0.233 | 0.233 |
| 3006 (fresh) | 0.228 | 0.262 | 0.202 | 0.224 | 0.247 |
| **mean of the 12** | 0.232 | 0.256 | 0.224 | 0.223 | 0.248 |
| mean of the six judging / the six fresh | 0.236 / 0.227 | 0.264 / 0.247 | 0.225 / 0.223 | 0.220 / 0.226 | 0.252 / 0.243 |
| **worst eye** (greatest) | 0.284 (eye 2002) | 0.282 (eye 2002) | 0.267 (eye 3004) | 0.267 (eye 3004) | 0.290 (eye 104) |
| **eyes: 0.25 mm and more** | 3 of 12 | 8 of 12 | 1 of 12 | 1 of 12 | 5 of 12 |
| **eyes: more than 0.05 mm more than in U** | 0 of 12 | 1 of 12 | 0 of 12 | 0 of 12 | 2 of 12 |

**g. Drawn length per area, 0.8 to 1.5 mm (mm/mm2)**

| eye | U | S | B- | B0 | B* |
|---|---|---|---|---|---|
| 2002 | 7.42 | 5.63 | 6.77 | 6.96 | 6.49 |
| 2004 | 8.01 | 7.14 | 7.60 | 7.68 | 7.18 |
| 2008 | 7.77 | 6.65 | 7.68 | 7.56 | 6.89 |
| 2009 | 9.26 | 7.53 | 8.74 | 8.79 | 8.35 |
| 2011 | 7.69 | 6.32 | 7.32 | 7.26 | 6.76 |
| 104 | 8.57 | 7.72 | 8.00 | 8.09 | 7.73 |
| 3001 (fresh) | 8.27 | 6.92 | 7.98 | 7.95 | 7.25 |
| 3002 (fresh) | 8.08 | 8.00 | 7.78 | 7.81 | 7.79 |
| 3003 (fresh) | 8.63 | 7.28 | 8.16 | 8.31 | 7.78 |
| 3004 (fresh) | 8.50 | 7.40 | 8.11 | 8.15 | 7.47 |
| 3005 (fresh) | 7.88 | 7.06 | 7.54 | 7.65 | 7.13 |
| 3006 (fresh) | 8.02 | 6.63 | 7.59 | 7.68 | 6.79 |
| **mean of the 12** | 8.18 | 7.02 | 7.77 | 7.82 | 7.30 |
| mean of the six judging / the six fresh | 8.12 / 8.23 | 6.83 / 7.21 | 7.69 / 7.86 | 7.72 / 7.92 | 7.24 / 7.37 |
| **worst eye** (least) | 7.42 (eye 2002) | 5.63 (eye 2002) | 6.77 (eye 2002) | 6.96 (eye 2002) | 6.49 (eye 2002) |
| **eyes: more than a tenth below U** | 0 of 12 | 10 of 12 | 0 of 12 | 0 of 12 | 7 of 12 |

**g. Drawn length per area, 1.5 to 2 mm (mm/mm2)**

| eye | U | S | B- | B0 | B* |
|---|---|---|---|---|---|
| 2002 | 7.06 | 5.62 | 6.84 | 6.89 | 6.30 |
| 2004 | 7.95 | 6.81 | 7.63 | 7.82 | 6.67 |
| 2008 | 7.65 | 6.25 | 7.36 | 7.52 | 6.33 |
| 2009 | 7.96 | 6.33 | 7.89 | 7.95 | 6.99 |
| 2011 | 7.90 | 6.03 | 7.54 | 7.68 | 6.42 |
| 104 | 8.35 | 6.17 | 8.22 | 8.42 | 7.13 |
| 3001 (fresh) | 7.97 | 5.98 | 7.81 | 7.96 | 6.51 |
| 3002 (fresh) | 8.09 | 6.56 | 8.11 | 7.99 | 6.71 |
| 3003 (fresh) | 7.84 | 5.62 | 7.42 | 7.38 | 6.17 |
| 3004 (fresh) | 7.92 | 6.21 | 7.69 | 7.79 | 6.75 |
| 3005 (fresh) | 8.25 | 7.00 | 7.92 | 7.88 | 6.96 |
| 3006 (fresh) | 7.16 | 5.99 | 6.84 | 6.88 | 6.06 |
| **mean of the 12** | 7.84 | 6.22 | 7.61 | 7.68 | 6.58 |
| mean of the six judging / the six fresh | 7.81 / 7.87 | 6.20 / 6.23 | 7.58 / 7.63 | 7.71 / 7.65 | 6.64 / 6.53 |
| **worst eye** (least) | 7.06 (eye 2002) | 5.62 (eye 2002) | 6.84 (eye 3006) | 6.88 (eye 3006) | 6.06 (eye 3006) |
| **eyes: more than a tenth below U** | 0 of 12 | 12 of 12 | 0 of 12 | 0 of 12 | 12 of 12 |

**g. Drawn length per area at 0.8 to 2 mm over that at 2.4 to 4 mm**

| eye | U | S | B- | B0 | B* |
|---|---|---|---|---|---|
| 2002 | 1.18 | 0.93 | 1.11 | 1.13 | 1.06 |
| 2004 | 1.34 | 1.18 | 1.28 | 1.30 | 1.16 |
| 2008 | 1.23 | 1.04 | 1.20 | 1.21 | 1.07 |
| 2009 | 1.37 | 1.10 | 1.33 | 1.34 | 1.22 |
| 2011 | 1.25 | 0.99 | 1.19 | 1.20 | 1.05 |
| 104 | 1.38 | 1.14 | 1.32 | 1.34 | 1.21 |
| 3001 (fresh) | 1.33 | 1.05 | 1.30 | 1.31 | 1.12 |
| 3002 (fresh) | 1.25 | 1.13 | 1.23 | 1.22 | 1.12 |
| 3003 (fresh) | 1.31 | 1.03 | 1.24 | 1.25 | 1.11 |
| 3004 (fresh) | 1.27 | 1.05 | 1.22 | 1.23 | 1.09 |
| 3005 (fresh) | 1.26 | 1.11 | 1.21 | 1.21 | 1.11 |
| 3006 (fresh) | 1.17 | 0.98 | 1.11 | 1.12 | 1.00 |
| **mean of the 12** | 1.28 | 1.06 | 1.23 | 1.24 | 1.11 |
| mean of the six judging / the six fresh | 1.29 / 1.27 | 1.06 / 1.06 | 1.24 / 1.22 | 1.25 / 1.22 | 1.13 / 1.09 |
| **worst eye** (least) | 1.17 (eye 3006) | 0.93 (eye 2002) | 1.11 (eye 2002) | 1.12 (eye 3006) | 1.00 (eye 3006) |
| **eyes: below 1** | 0 of 12 | 3 of 12 | 0 of 12 | 0 of 12 | 1 of 12 |

**h. Rows across the 1.2 mm circle**

| eye | U | S | B- | B0 | B* |
|---|---|---|---|---|---|
| 2002 | 45 | 25 | 39 | 42 | 32 |
| 2004 | 51 | 40 | 48 | 49 | 46 |
| 2008 | 45 | 23 | 45 | 45 | 34 |
| 2009 | 55 | 32 | 50 | 53 | 47 |
| 2011 | 38 | 27 | 41 | 40 | 40 |
| 104 | 53 | 33 | 48 | 52 | 39 |
| 3001 (fresh) | 53 | 30 | 42 | 46 | 37 |
| 3002 (fresh) | 52 | 29 | 47 | 48 | 39 |
| 3003 (fresh) | 52 | 30 | 47 | 50 | 40 |
| 3004 (fresh) | 51 | 32 | 53 | 51 | 40 |
| 3005 (fresh) | 39 | 27 | 39 | 38 | 36 |
| 3006 (fresh) | 50 | 29 | 45 | 48 | 36 |
| **mean of the 12** | 48.7 | 29.8 | 45.3 | 46.8 | 38.8 |
| mean of the six judging / the six fresh | 47.8 / 49.5 | 30.0 / 29.5 | 45.2 / 45.5 | 46.8 / 46.8 | 39.7 / 38.0 |
| **worst eye** (greatest) | 55 (eye 2009) | 40 (eye 2004) | 53 (eye 3004) | 53 (eye 2009) | 47 (eye 2009) |
| **eyes: more than a fifth fewer than in U** | 0 of 12 | 12 of 12 | 1 of 12 | 0 of 12 | 8 of 12 |

**h. Rows of 15 um and more across the 1.2 mm circle**

| eye | U | S | B- | B0 | B* |
|---|---|---|---|---|---|
| 2002 | 25 | 18 | 26 | 27 | 24 |
| 2004 | 38 | 28 | 38 | 38 | 30 |
| 2008 | 25 | 15 | 27 | 27 | 25 |
| 2009 | 34 | 21 | 40 | 38 | 34 |
| 2011 | 27 | 17 | 29 | 27 | 26 |
| 104 | 33 | 19 | 34 | 36 | 26 |
| 3001 (fresh) | 26 | 16 | 27 | 27 | 23 |
| 3002 (fresh) | 25 | 15 | 30 | 26 | 20 |
| 3003 (fresh) | 24 | 19 | 24 | 24 | 24 |
| 3004 (fresh) | 30 | 23 | 33 | 32 | 28 |
| 3005 (fresh) | 26 | 19 | 28 | 27 | 28 |
| 3006 (fresh) | 23 | 14 | 23 | 24 | 19 |
| **mean of the 12** | 28.0 | 18.7 | 29.9 | 29.4 | 25.6 |
| mean of the six judging / the six fresh | 30.3 / 25.7 | 19.7 / 17.7 | 32.3 / 27.5 | 32.2 / 26.7 | 27.5 / 23.7 |
| **worst eye** (greatest) | 38 (eye 2004) | 28 (eye 2004) | 40 (eye 2009) | 38 (eye 2004) | 34 (eye 2009) |
| **eyes: more than a fifth fewer than in U** | 0 of 12 | 12 of 12 | 0 of 12 | 0 of 12 | 2 of 12 |

**h. Spokes on the 1.2 mm circle (a course of 200 um that is straight and within 20 degrees of the radius)**

| eye | U | S | B- | B0 | B* |
|---|---|---|---|---|---|
| 2002 | 14 | 7 | 14 | 14 | 14 |
| 2004 | 15 | 7 | 14 | 13 | 15 |
| 2008 | 16 | 5 | 15 | 15 | 11 |
| 2009 | 23 | 12 | 22 | 25 | 21 |
| 2011 | 15 | 7 | 14 | 15 | 12 |
| 104 | 16 | 4 | 14 | 14 | 11 |
| 3001 (fresh) | 10 | 7 | 13 | 12 | 9 |
| 3002 (fresh) | 11 | 6 | 11 | 12 | 10 |
| 3003 (fresh) | 13 | 6 | 12 | 13 | 12 |
| 3004 (fresh) | 20 | 8 | 20 | 19 | 12 |
| 3005 (fresh) | 18 | 11 | 17 | 18 | 17 |
| 3006 (fresh) | 14 | 8 | 15 | 15 | 9 |
| **mean of the 12** | 15.4 | 7.3 | 15.1 | 15.4 | 12.8 |
| mean of the six judging / the six fresh | 16.5 / 14.3 | 7.0 / 7.7 | 15.5 / 14.7 | 16.0 / 14.8 | 14.0 / 11.5 |
| **worst eye** (greatest) | 23 (eye 2009) | 12 (eye 2009) | 22 (eye 2009) | 25 (eye 2009) | 21 (eye 2009) |
| **eyes: fewer than in U** | 0 of 12 | 12 of 12 | 7 of 12 | 4 of 12 | 10 of 12 |
| **eyes: three or more fewer than in U** | 0 of 12 | 12 of 12 | 0 of 12 | 0 of 12 | 5 of 12 |

**h. Spokes on the 1.0 mm circle**

| eye | U | S | B- | B0 | B* |
|---|---|---|---|---|---|
| 2002 | 14 | 4 | 14 | 14 | 14 |
| 2004 | 12 | 4 | 12 | 14 | 8 |
| 2008 | 17 | 2 | 15 | 15 | 10 |
| 2009 | 10 | 5 | 9 | 9 | 11 |
| 2011 | 14 | 7 | 13 | 13 | 14 |
| 104 | 12 | 3 | 7 | 10 | 5 |
| 3001 (fresh) | 13 | 7 | 12 | 13 | 11 |
| 3002 (fresh) | 12 | 5 | 12 | 13 | 10 |
| 3003 (fresh) | 8 | 4 | 8 | 10 | 8 |
| 3004 (fresh) | 14 | 9 | 17 | 16 | 14 |
| 3005 (fresh) | 11 | 7 | 10 | 10 | 11 |
| 3006 (fresh) | 7 | 3 | 8 | 7 | 6 |
| **mean of the 12** | 12.0 | 5.0 | 11.4 | 12.0 | 10.2 |
| mean of the six judging / the six fresh | 13.2 / 10.8 | 4.2 / 5.8 | 11.7 / 11.2 | 12.5 / 11.5 | 10.3 / 10.0 |
| **worst eye** (greatest) | 17 (eye 2008) | 9 (eye 3004) | 17 (eye 3004) | 16 (eye 3004) | 14 (eye 2002) |
| **eyes: fewer than in U** | 0 of 12 | 12 of 12 | 6 of 12 | 5 of 12 | 6 of 12 |

## Appendix B. The package's anatomy card on my twelve eyes

**fovea_to_vessel_dfd** (target 0.1045, tolerance 0.0199; two tolerances too near is below 0.0648)

| eye | U | S | B- | B0 | B* |
|---|---|---|---|---|---|
| 2002 | 0.170 | 0.083 | 0.170 | 0.167 | 0.167 |
| 2004 | 0.072 | 0.076 | 0.072 | 0.072 | 0.072 |
| 2008 | 0.100 | 0.082 | 0.100 | 0.100 | 0.100 |
| 2009 | 0.100 | 0.095 | 0.106 | 0.100 | 0.100 |
| 2011 | 0.105 | 0.098 | 0.105 | 0.105 | 0.121 |
| 104 | 0.083 | 0.078 | 0.083 | 0.083 | 0.094 |
| 3001 (fresh) | 0.100 | 0.096 | 0.096 | 0.096 | 0.093 |
| 3002 (fresh) | 0.095 | 0.099 | 0.098 | 0.096 | 0.096 |
| 3003 (fresh) | 0.117 | 0.131 | 0.117 | 0.117 | 0.118 |
| 3004 (fresh) | 0.113 | 0.086 | 0.116 | 0.116 | 0.103 |
| 3005 (fresh) | 0.131 | 0.111 | 0.131 | 0.131 | 0.113 |
| 3006 (fresh) | 0.125 | 0.110 | 0.124 | 0.125 | 0.128 |
| **mean** | 0.109 | 0.096 | 0.110 | 0.109 | 0.109 |
| **least eye** | 0.072 (2004) | 0.076 (2004) | 0.072 (2004) | 0.072 (2004) | 0.072 (2004) |
| **eyes more than two tolerances too near** | 0 of 12 | 0 of 12 | 0 of 12 | 0 of 12 | 0 of 12 |
| **eyes more than one tolerance too near** | 2 of 12 | 4 of 12 | 2 of 12 | 2 of 12 | 1 of 12 |
| **eyes that move by more than half a tolerance against U** | 0 of 12 | 6 of 12 | 0 of 12 | 0 of 12 | 4 of 12 |

**fovea_to_vessel_gt40um_dfd** (target 0.2295, tolerance 0.0425; two tolerances too near is below 0.1445)

| eye | U | S | B- | B0 | B* |
|---|---|---|---|---|---|
| 2002 | 0.358 | 0.210 | 0.358 | 0.358 | 0.358 |
| 2004 | 0.238 | 0.122 | 0.238 | 0.238 | 0.160 |
| 2008 | 0.233 | 0.203 | 0.233 | 0.233 | 0.227 |
| 2009 | 0.279 | 0.167 | 0.279 | 0.279 | 0.226 |
| 2011 | 0.122 | 0.121 | 0.122 | 0.122 | 0.121 |
| 104 | 0.189 | 0.178 | 0.189 | 0.189 | 0.190 |
| 3001 (fresh) | 0.235 | 0.231 | 0.235 | 0.235 | 0.234 |
| 3002 (fresh) | 0.206 | 0.180 | 0.206 | 0.206 | 0.184 |
| 3003 (fresh) | 0.272 | 0.154 | 0.271 | 0.272 | 0.234 |
| 3004 (fresh) | 0.142 | 0.116 | 0.142 | 0.142 | 0.143 |
| 3005 (fresh) | 0.273 | 0.167 | 0.273 | 0.273 | 0.273 |
| 3006 (fresh) | 0.249 | 0.246 | 0.249 | 0.249 | 0.248 |
| **mean** | 0.233 | 0.175 | 0.233 | 0.233 | 0.216 |
| **least eye** | 0.122 (2011) | 0.116 (3004) | 0.122 (2011) | 0.122 (2011) | 0.121 (2011) |
| **eyes more than two tolerances too near** | 2 of 12 | 3 of 12 | 2 of 12 | 2 of 12 | 2 of 12 |
| **eyes more than one tolerance too near** | 2 of 12 | 8 of 12 | 2 of 12 | 2 of 12 | 4 of 12 |
| **eyes that move by more than half a tolerance against U** | 0 of 12 | 8 of 12 | 0 of 12 | 0 of 12 | 4 of 12 |

**fovea_to_vessel_gt60um_dfd** (target 0.3461, tolerance 0.0658; two tolerances too near is below 0.2146)

| eye | U | S | B- | B0 | B* |
|---|---|---|---|---|---|
| 2002 | 0.666 | 0.630 | 0.666 | 0.666 | 0.666 |
| 2004 | 0.470 | 0.262 | 0.470 | 0.470 | 0.455 |
| 2008 | 0.547 | 0.463 | 0.547 | 0.547 | 0.547 |
| 2009 | 0.405 | 0.405 | 0.405 | 0.405 | 0.404 |
| 2011 | 0.561 | 0.562 | 0.561 | 0.561 | 0.561 |
| 104 | 0.221 | 0.222 | 0.221 | 0.221 | 0.221 |
| 3001 (fresh) | 0.467 | 0.467 | 0.467 | 0.467 | 0.466 |
| 3002 (fresh) | 0.492 | 0.461 | 0.492 | 0.492 | 0.461 |
| 3003 (fresh) | 0.591 | 0.556 | 0.591 | 0.591 | 0.591 |
| 3004 (fresh) | 0.420 | 0.367 | 0.420 | 0.420 | 0.409 |
| 3005 (fresh) | 0.454 | 0.450 | 0.455 | 0.455 | 0.455 |
| 3006 (fresh) | 0.472 | 0.473 | 0.472 | 0.472 | 0.472 |
| **mean** | 0.480 | 0.443 | 0.480 | 0.480 | 0.476 |
| **least eye** | 0.221 (104) | 0.222 (104) | 0.221 (104) | 0.221 (104) | 0.221 (104) |
| **eyes more than two tolerances too near** | 0 of 12 | 0 of 12 | 0 of 12 | 0 of 12 | 0 of 12 |
| **eyes more than one tolerance too near** | 1 of 12 | 2 of 12 | 1 of 12 | 1 of 12 | 1 of 12 |
| **eyes that move by more than half a tolerance against U** | 0 of 12 | 5 of 12 | 0 of 12 | 0 of 12 | 0 of 12 |

## Appendix C. The package's report on the seeds 101 to 108, U against B\*

### 1. My reports against the colleague's kept reports

| report | file | cells | numbers that differ | largest absolute difference |
|---|---|---|---|---|
| U | anatomy_per_network.csv | 8 x 54 | 0 | 0 |
| U | anatomy_summary.csv | 49 x 11 | 0 | 0 |
| U | structure_per_network.csv | 8 x 32 | 0 | 0 |
| U | structure_summary.csv | 31 x 13 | 0 | 0 |
| Bs | anatomy_per_network.csv | 8 x 54 | 0 | 0 |
| Bs | anatomy_summary.csv | 49 x 11 | 0 | 0 |
| Bs | structure_per_network.csv | 8 x 32 | 0 | 0 |
| Bs | structure_summary.csv | 31 x 13 | 0 | 0 |

### 2. Anatomy scorecard (49 quantities)

- mean within one tolerance / one to two / beyond two: U 32 / 13 / 4, B* 32 / 14 / 3
- quantities whose MEAN of the eight eyes moves by more than half a tolerance: 0 (largest: fovea_to_vessel_gt60um_dfd, -0.21 tolerances)
- quantities in which AT LEAST ONE EYE moves by more than half a tolerance: 8; by more than one tolerance: 1
- quantities equal to U in every eye to the last digit: 11
- single eyes beyond two tolerances, counted over all quantities (a count of cells, no score): U 62, B* 62

Every quantity in which an eye moves by more than half a tolerance, or the mean by more than a quarter:

| quantity | target +- tolerance | U: mean (tolerances from target) | B*: mean (tolerances from target) | shift of the mean (tolerances) | eyes that move by more than 0.5 / 1 tolerance | largest move of one eye | eyes beyond two tolerances: U -> B* |
|---|---|---|---|---|---|---|---|
| fovea_to_vessel_gt60um_dfd | 0.3461 +- 0.0658 | 0.4814 (+2.06) | 0.4674 (+1.84) | -0.21 | 1 / 1 of 8 | seed107 -1.74 | 4 -> 4 |
| disc_circle_arteries_all | 11.23 +- 1.55 | 12.5 (+0.82) | 12.25 (+0.66) | -0.16 | 2 / 0 of 8 | seed104 -0.65 | 0 -> 0 |
| raphe_crossings_gt40um | 0 +- 1 | 0 (+0.00) | 0.125 (+0.12) | +0.12 | 1 / 0 of 8 | seed104 +1.00 | 0 -> 0 |
| disc_circle_veins_gt31um | 8.367 +- 1.11 | 10.38 (+1.81) | 10.25 (+1.70) | -0.11 | 1 / 0 of 8 | seed106 -0.90 | 4 -> 4 |
| disc_circle_arteries_gt31um | 9.233 +- 1.18 | 10.12 (+0.76) | 10 (+0.65) | -0.11 | 1 / 0 of 8 | seed108 -0.85 | 1 -> 1 |
| fovea_to_vessel_gt40um_dfd | 0.2295 +- 0.0425 | 0.2507 (+0.50) | 0.2472 (+0.42) | -0.08 | 1 / 0 of 8 | seed101 -0.59 | 1 -> 1 |
| disc_circle_veins_all | 10.23 +- 1.8 | 12.5 (+1.26) | 12.38 (+1.19) | -0.07 | 1 / 0 of 8 | seed103 -0.56 | 3 -> 3 |
| fovea_to_vessel_dfd | 0.1045 +- 0.0199 | 0.1073 (+0.14) | 0.1073 (+0.14) | -0.00 | 1 / 0 of 8 | seed104 +0.57 | 0 -> 0 |

### 3. Image statistics (31); a shift is in SDs between the real eyes

- statistics with the mean outside the real range: U 0, B* 0
- statistics outside the real range per eye: U 6.12, B* 5.62
- statistics whose MEAN moves by more than half a real SD: 1 (largest: fovea_to_wide_vessel_dfd, +0.63)
- statistics in which at least one eye moves by more than half a real SD: 12; by more than one: 6
- the same counts for the UNCHANGED eye drawn by another hand (labeller seed k + 1000): the mean moves by more than half a real SD in 2 statistics (largest: caliber_p99_um, +0.51); at least one eye moves by more than half a real SD in 16
- B* against U when BOTH are drawn by the other hand: the mean moves by more than half a real SD in 1 statistics
- my drawings with the report's hand give the report's statistics to the last digit in 31 of 31 statistics

Every statistic whose mean moves by more than a quarter of a real SD from U to B* (by either hand), or in which half the eyes move by more than half an SD:

| statistic | real mean (SD), range | U: mean | B*: mean | shift of the mean | mean absolute move of an eye | eyes that move by more than 0.5 / 1 SD | another hand on U: shift of the mean; mean absolute move of an eye | B* against U, both by the other hand: shift of the mean | eyes outside the real range: U -> B* |
|---|---|---|---|---|---|---|---|---|---|
| fovea_to_wide_vessel_dfd | 0.3619 (0.0722), 0.2767 to 0.5355 | 0.4729 | 0.5181 | +0.63 | 0.66 | 4 / 2 of 8 | +0.47; 0.48 | -0.02 | 6 -> 4 |
| terminal_branch_share | 0.4429 (0.0207), 0.4103 to 0.478 | 0.4468 | 0.442 | -0.23 | 0.46 | 4 / 1 of 8 | -0.18; 0.49 | -0.29 | 1 -> 0 |
| loops_per_dfd2 | 4.754 (0.988), 3.225 to 6.939 | 5.763 | 5.794 | +0.03 | 0.42 | 4 / 0 of 8 | +0.16; 0.29 | +0.02 | 3 -> 3 |
| hairpin_share | 0.002626 (0.00274), 0 to 0.009009 | 0.0008499 | 0.0009293 | +0.03 | 0.65 | 6 / 1 of 8 | +0.12; 0.53 | -0.10 | 0 -> 0 |
| fovea_to_vessel_dfd | 0.1098 (0.0188), 0.08753 to 0.1672 | 0.1139 | 0.1138 | -0.00 | 0.34 | 2 / 1 of 8 | -0.50; 0.76 | +0.51 | 2 -> 2 |

## Appendix D. Beyond the reach: node tables and drawings

### 1. Rows of tissue sites, variant against unchanged

**2.4 to 4 mm: rows that moved by more than 10 um / more than 1 um / rows whose lumen is off by more than 1 % (of the rows of that ring in both tables)**

| eye | rows | S | B- | B0 | B* |
|---|---|---|---|---|---|
| 2002 | 1207 | 121 / 423 / 333 | 6 / 31 / 14 | 6 / 27 / 11 | 65 / 305 / 276 |
| 2004 | 1149 | 114 / 522 / 270 | 7 / 29 / 15 | 7 / 27 / 15 | 42 / 253 / 174 |
| 2008 | 1227 | 119 / 492 / 316 | 3 / 17 / 3 | 3 / 16 / 3 | 35 / 257 / 202 |
| 2009 | 1239 | 96 / 434 / 269 | 4 / 8 / 6 | 4 / 8 / 6 | 28 / 187 / 155 |
| 2011 | 1247 | 93 / 421 / 200 | 9 / 17 / 11 | 6 / 12 / 8 | 34 / 212 / 129 |
| 104 | 1207 | 115 / 491 / 334 | 8 / 31 / 13 | 7 / 28 / 13 | 48 / 276 / 222 |
| 3001 | 1152 | 91 / 489 / 266 | 4 / 6 / 2 | 4 / 6 / 2 | 15 / 210 / 199 |
| 3002 | 1327 | 65 / 408 / 261 | 6 / 28 / 10 | 8 / 26 / 10 | 17 / 226 / 190 |
| 3003 | 1242 | 78 / 401 / 255 | 3 / 6 / 4 | 3 / 7 / 4 | 42 / 208 / 152 |
| 3004 | 1303 | 126 / 502 / 302 | 9 / 23 / 11 | 9 / 21 / 11 | 42 / 232 / 205 |
| 3005 | 1285 | 174 / 608 / 354 | 18 / 29 / 15 | 19 / 28 / 15 | 60 / 229 / 220 |
| 3006 | 1271 | 84 / 432 / 311 | 4 / 16 / 12 | 7 / 19 / 14 | 27 / 172 / 152 |
| **eyes with a row that moved by more than 10 um** | | 12 of 12 | 12 of 12 | 12 of 12 | 12 of 12 |
| **largest move (um), eye** | | 236 (3001) | 104 (3005) | 104 (3005) | 109 (3005) |
| **eyes with a lumen off by more than 10 %** | | 12 of 12 | 12 of 12 | 12 of 12 | 12 of 12 |

**beyond 4 mm: rows that moved by more than 10 um / more than 1 um / rows whose lumen is off by more than 1 % (of the rows of that ring in both tables)**

| eye | rows | S | B- | B0 | B* |
|---|---|---|---|---|---|
| 2002 | 10163 | 3 / 98 / 55 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 9 / 32 |
| 2004 | 9905 | 8 / 281 / 56 | 0 / 0 / 0 | 0 / 0 / 0 | 1 / 1 / 0 |
| 2008 | 10110 | 1 / 110 / 17 | 0 / 0 / 0 | 0 / 0 / 0 | 1 / 18 / 13 |
| 2009 | 10027 | 0 / 72 / 19 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 4 / 1 |
| 2011 | 9741 | 0 / 8 / 5 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| 104 | 9963 | 0 / 140 / 45 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 12 / 24 |
| 3001 | 9847 | 1 / 58 / 24 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 2 / 2 |
| 3002 | 10008 | 0 / 38 / 27 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 9 / 9 |
| 3003 | 9875 | 0 / 20 / 24 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 2 / 4 |
| 3004 | 9828 | 0 / 120 / 47 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| 3005 | 9752 | 1 / 81 / 14 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 1 |
| 3006 | 9942 | 0 / 52 / 38 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 1 / 1 |
| **eyes with a row that moved by more than 10 um** | | 5 of 12 | 0 of 12 | 0 of 12 | 2 of 12 |
| **largest move (um), eye** | | 104 (2004) | 0 (2004) | 0 (2004) | 104 (2004) |
| **eyes with a lumen off by more than 10 %** | | 3 of 12 | 0 of 12 | 0 of 12 | 0 of 12 |

**Farthest row (mm from the fovea) that moved by more than 10 um / by more than 1 um / whose lumen is off by more than 1 %**

| eye | S | B- | B0 | B* |
|---|---|---|---|---|
| 2002 | 4.30 / 5.40 / 5.22 | 2.50 / 2.85 / 2.76 | 2.50 / 2.85 / 2.76 | 3.65 / 4.75 / 5.08 |
| 2004 | 5.04 / 7.39 / 6.15 | 2.68 / 2.92 / 2.72 | 2.68 / 2.92 / 2.72 | 4.21 / 4.21 / 3.99 |
| 2008 | 4.17 / 5.72 / 4.70 | 2.67 / 2.84 / 2.65 | 2.67 / 2.84 / 2.65 | 4.17 / 4.48 / 4.70 |
| 2009 | 3.52 / 4.99 / 4.71 | 2.64 / 2.70 / 2.52 | 2.64 / 2.70 / 2.52 | 2.81 / 4.62 / 4.09 |
| 2011 | 3.92 / 4.20 / 4.37 | 2.68 / 2.68 / 2.68 | 2.68 / 2.68 / 2.68 | 3.92 / 3.92 / 3.71 |
| 104 | 3.35 / 5.27 / 5.27 | 2.78 / 3.12 / 2.95 | 2.78 / 3.12 / 2.95 | 3.33 / 4.68 / 5.10 |
| 3001 | 4.11 / 5.05 / 5.05 | 2.53 / 2.56 / 2.53 | 2.53 / 2.56 / 2.53 | 2.81 / 4.19 / 4.19 |
| 3002 | 3.82 / 5.57 / 4.77 | 2.87 / 3.01 / 2.72 | 2.72 / 3.01 / 2.72 | 3.12 / 5.29 / 4.48 |
| 3003 | 3.67 / 4.56 / 4.63 | 2.61 / 2.61 / 2.61 | 2.61 / 2.61 / 2.61 | 3.67 / 4.27 / 4.24 |
| 3004 | 3.60 / 6.62 / 5.55 | 2.74 / 2.92 / 2.69 | 2.74 / 2.92 / 2.69 | 3.27 / 3.89 / 3.89 |
| 3005 | 4.08 / 4.75 / 4.76 | 2.79 / 2.93 / 2.79 | 2.79 / 2.93 / 2.79 | 3.40 / 3.78 / 4.04 |
| 3006 | 3.25 / 5.56 / 5.44 | 2.58 / 2.73 / 2.85 | 2.60 / 2.75 / 2.85 | 3.01 / 4.06 / 4.06 |
| **farthest of the 12** | 5.04 / 7.39 / 6.15 | 2.87 / 3.12 / 2.95 | 2.79 / 3.12 / 2.95 | 4.21 / 5.29 / 5.10 |

### 2. The drawings of the seeds 101 to 108 (vnv.observation.render, the report's frame and hand): B* against U, and U against U by another hand

study = (vessel pixels of U with none of the other within 2 px + the reverse) / vessel pixels of U; exact = pixels that differ / pixels of either.

| ring | study: B* against U | study: another hand | eyes in which B* is above the other hand of the same eye | exact: B* against U | exact: another hand | vessel pixels of U without one of B* within 2 px | the reverse | vessel pixels, B* over U (eyes with more / fewer) |
|---|---|---|---|---|---|---|---|---|
| within 1.5 mm | 0.115 | 0.144 | 4 of 8 | 0.481 | 0.277 | 3.9 % | 7.1 % | 1.078 (8 / 0) |
| 1.5 to 2.4 mm | 0.052 | 0.065 | 2 of 8 | 0.359 | 0.212 | 2.7 % | 2.4 % | 1.006 (5 / 3) |
| 2.4 to 4 mm | 0.008 | 0.026 | 0 of 8 | 0.160 | 0.154 | 0.5 % | 0.3 % | 0.995 (2 / 6) |
| beyond 4 mm | 0.015 | 0.038 | 0 of 8 | 0.136 | 0.159 | 0.7 % | 0.8 % | 1.003 (5 / 3) |
| beyond 2.4 mm | 0.013 | 0.036 | 0 of 8 | 0.141 | 0.158 | 0.6 % | 0.7 % | 1.001 (4 / 4) |

**The study's measure per eye, B* against U (the same eye by another hand)**

| ring | 101 | 102 | 103 | 104 | 105 | 106 | 107 | 108 | greatest |
|---|---|---|---|---|---|---|---|---|---|
| within 1.5 mm | 0.106 (0.123) | 0.139 (0.118) | 0.241 (0.460) | 0.038 (0.146) | 0.130 (0.276) | 0.120 (0.103) | 0.101 (0.040) | 0.137 (0.118) | 0.241 (0.460) |
| 1.5 to 2.4 mm | 0.036 (0.052) | 0.052 (0.033) | 0.087 (0.141) | 0.039 (0.039) | 0.075 (0.131) | 0.083 (0.058) | 0.029 (0.049) | 0.037 (0.052) | 0.087 (0.141) |
| 2.4 to 4 mm | 0.007 (0.021) | 0.008 (0.016) | 0.022 (0.041) | 0.009 (0.016) | 0.004 (0.056) | 0.007 (0.025) | 0.005 (0.018) | 0.006 (0.026) | 0.022 (0.056) |
| beyond 4 mm | 0.016 (0.034) | 0.012 (0.030) | 0.009 (0.041) | 0.015 (0.038) | 0.021 (0.053) | 0.014 (0.030) | 0.010 (0.042) | 0.020 (0.035) | 0.021 (0.053) |

## Appendix E. OCTA scale: the harness's quick tables side by side

### 1. My chain against the colleague's (eye 2001)

- `U_2001`: 45 rows in their table, 45 equal in mine cell for cell
- `Bs_2001`: 45 rows in their table, 45 equal in mine cell for cell

### 2. U beside B*, eye by eye

| row | real, or what is published | 2001: U | 2001: B* | 3001: U | 3001: B* | 3002: U | 3002: B* | 3003: U | 3003: B* | 3004: U | 3004: B* |
|---|---|---|---|---|---|---|---|---|---|---|---|
| bright lines at 0.50 of the plateau, circles of 0.6 / 0.8 / 1.0 / 1.2 mm | 9.5 +- 2.7 / 15.2 +- 3.5 / 18.2 +- 3.8 / 20.0 +- 4.1 | 13.0 / 18.0 / 19.0 / 28.0 | 8.0 / 15.0 / 17.0 / 20.0 | 6.0 / 17.0 / 26.0 / 34.0 | 8.0 / 15.0 / 28.0 / 28.0 | 10.0 / 15.0 / 22.0 / 32.0 | 9.0 / 15.0 / 21.0 / 30.0 | 4.0 / 14.0 / 30.0 / 28.0 | 6.0 / 13.0 / 27.0 / 31.0 | 12.0 / 14.0 / 29.0 / 35.0 | 9.0 / 13.0 / 21.0 / 25.0 |
| bright lines at 0.60 of the plateau | 5.6 +- 1.9 / 10.4 +- 2.7 / 12.7 +- 2.5 / 14.9 +- 2.8 | 8.0 / 12.0 / 12.0 / 18.0 | 8.0 / 11.0 / 14.0 / 15.0 | 2.0 / 11.0 / 20.0 / 27.0 | 2.0 / 10.0 / 19.0 / 23.0 | 6.0 / 12.0 / 17.0 / 23.0 | 4.0 / 9.0 / 14.0 / 22.0 | 4.0 / 5.0 / 18.0 / 21.0 | 4.0 / 8.0 / 17.0 / 23.0 | 7.0 / 11.0 / 19.0 / 23.0 | 5.0 / 10.0 / 12.0 / 20.0 |
| spokes (straight over 200 um, within 20 degrees of the radius) | 0.8 +- 0.8 / 1.7 +- 1.3 / 2.7 +- 1.9 / 4.0 +- 2.0 | 3.0 / 3.0 / 5.0 / 11.0 | 2.0 / 3.0 / 7.0 / 12.0 | 1.0 / 9.0 / 12.0 / 8.0 | 1.0 / 5.0 / 9.0 / 12.0 | 2.0 / 5.0 / 11.0 / 10.0 | 0.0 / 6.0 / 10.0 / 10.0 | 0.0 / 4.0 / 5.0 / 11.0 | 0.0 / 4.0 / 4.0 / 12.0 | 3.0 / 10.0 / 10.0 / 16.0 | 3.0 / 3.0 / 10.0 / 10.0 |
| straight radial lines (3 um rms from a line over 150 um) | 0.5 +- 0.9 / 0.7 +- 1.0 / 1.6 +- 1.2 / 2.1 +- 1.6 | 0.0 / 2.0 / 7.0 / 9.0 | 1.0 / 2.0 / 5.0 / 11.0 | 0.0 / 6.0 / 6.0 / 8.0 | 0.0 / 5.0 / 6.0 / 7.0 | 0.0 / 3.0 / 5.0 / 6.0 | 0.0 / 3.0 / 4.0 / 7.0 | 2.0 / 3.0 / 2.0 / 8.0 | 1.0 / 1.0 / 4.0 / 8.0 | 2.0 / 5.0 / 7.0 / 12.0 | 1.0 / 4.0 / 8.0 / 8.0 |
| vessels that stand out from the local bed | 5.3 +- 2.3 / 10.1 +- 2.8 / 12.4 +- 3.1 / 13.7 +- 2.9 | 15.0 / 19.0 / 25.0 / 30.0 | 11.0 / 19.0 / 24.0 / 27.0 | 2.0 / 9.0 / 22.0 / 28.0 | 7.0 / 15.0 / 25.0 / 27.0 | 9.0 / 15.0 / 19.0 / 27.0 | 9.0 / 12.0 / 21.0 / 23.0 | 1.0 / 4.0 / 6.0 / 10.0 | 1.0 / 6.0 / 5.0 / 8.0 | 13.0 / 15.0 / 25.0 / 34.0 | 9.0 / 15.0 / 22.0 / 26.0 |
| closed share at the cut that leaves 15 mm/mm2 of line | 0.089 (0.035) | 0.334 | 0.296 | 0.335 | 0.270 | 0.345 | 0.324 | 0.316 | 0.244 | 0.305 | 0.270 |
| share of the line in links at 14 mm/mm2 | 0.312 (0.026) | 0.383 | 0.405 | 0.463 | 0.461 | 0.428 | 0.436 | 0.469 | 0.474 | 0.451 | 0.432 |
| largest piece at 15 mm/mm2 | 0.110 (0.042) | 0.150 | 0.079 | 0.196 | 0.183 | 0.121 | 0.169 | 0.224 | 0.151 | 0.150 | 0.114 |
| alignment between strands | 0.187 (0.105) | -0.122 | -0.218 | -0.142 | -0.170 | -0.183 | -0.161 | -0.183 | -0.196 | -0.198 | -0.184 |
| rater's closed share (hangs on the open numbers of the instrument) | 0.008 (0.006) | 0.110 | 0.082 | 0.072 | 0.071 | 0.093 | 0.089 | 0.083 | 0.067 | 0.103 | 0.084 |
| length of line at 0.5 W (mm/mm2) | 7.6 (1.3) | 5.7 | 5.3 | 6.9 | 6.1 | 7.0 | 6.6 | 6.9 | 7.0 | 6.9 | 5.8 |
| network: drawn pieces across the four circles, all | vessels that stand out in real pictures: 4.5 to 5.3 / 8.9 to 10.1 / 11.9 to 12.6 / 13.7 to 15.5 (Triton, PLEX Elite, Ang | 16 / 29 / 31 / 41 | 15 / 23 / 30 / 34 | 13 / 30 / 38 / 53 | 14 / 26 / 34 / 37 | 14 / 26 / 38 / 52 | 15 / 21 / 35 / 39 | 10 / 28 / 41 / 52 | 8 / 25 / 34 / 40 | 22 / 27 / 47 / 51 | 18 / 24 / 36 / 40 |
| network: of 15 um and more | - | 12 / 22 / 19 / 25 | 11 / 16 / 22 / 21 | 4 / 12 / 20 / 26 | 5 / 10 / 23 / 23 | 6 / 13 / 17 / 25 | 6 / 13 / 17 / 20 | 4 / 4 / 20 / 24 | 4 / 8 / 22 / 24 | 9 / 12 / 28 / 30 | 8 / 12 / 24 / 28 |
| network: supplying vessels; arterial | about 9 pairs of arterioles and venules supply the parafovea (Yu 2010, abstract); 7 pairs obvious on a 3 x 3 mm scan (Bo | 17; 9 | 17; 9 | 25; 10 | 23; 9 | 24; 13 | 22; 12 | 19; 10 | 18; 10 | 26; 13 | 23; 13 |
| network: side branches per mm of a supplying arteriole: drawn; everything | no count published; 10 generations in 1.2 mm are about 8 forks per mm if each is a side branch of the main course | 3.4 / 9.7 | 3.0 / 7.4 | 4.8 / 10.0 | 3.9 / 6.9 | 2.5 / 7.2 | 3.7 / 10.0 | 3.9 / 13.2 | 4.2 / 12.0 | 3.6 / 10.3 | 3.1 / 11.3 |
| network: drawn length in the ring of 0.5 to 1.4 mm: all; under 15 um; under 20 um (mm/mm2) | - | 7.52 / 2.72 / 4.27 | 7.09 / 2.39 / 3.90 | 7.87 / 3.96 / 5.36 | 7.08 / 3.21 / 4.49 | 7.76 / 4.08 / 5.36 | 7.37 / 3.78 / 4.93 | 7.50 / 4.07 / 5.22 | 7.06 / 3.56 / 4.59 | 8.10 / 3.49 / 5.39 | 7.35 / 3.15 / 4.52 |
| labels at 15 um: kept length (mm/mm2) | 4.4 mm/mm2 of labelled vessel drawn 3 pixels or wider (ROSE-O); 2.8 mm/mm2 labelled 'large vessel' (OCTA-500, 3 mm; publ | 3.88 | 3.66 | 4.37 | 4.09 | 4.45 | 4.10 | 4.26 | 3.97 | 4.47 | 3.97 |
| labels at 15 um: artery-vein crossings | 17.2 +- 8.4 artery-vein crossings marked on 39 images (ROSE-O); tolerance of the specification 10 to 28 (G1) | 22 | 20 | 25 | 17 | 22 | 21 | 16 | 17 | 24 | 23 |
| crossings of drawn arteries and veins whose lumens overlap in depth | 0 (G4) | 0 | 0 | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |

### 3. More acquisitions of the same network (picture rows only)

**Bs_3001**: acquisitions 1, 2, 3

| row | acquisition 1 | acquisition 2 | acquisition 3 |
|---|---|---|---|
| bright lines at 0.50 of the plateau, circles of 0.6 / 0.8 / 1.0 / 1.2 mm | 8.0 / 15.0 / 28.0 / 28.0 | 8.0 / 16.0 / 27.0 / 28.0 | 9.0 / 16.0 / 24.0 / 28.0 |
| bright lines at 0.60 of the plateau | 2.0 / 10.0 / 19.0 / 23.0 | 4.0 / 8.0 / 18.0 / 22.0 | 2.0 / 9.0 / 20.0 / 24.0 |
| spokes (straight over 200 um, within 20 degrees of the radius) | 1.0 / 5.0 / 9.0 / 12.0 | 1.0 / 6.0 / 9.0 / 8.0 | 1.0 / 8.0 / 10.0 / 9.0 |
| straight radial lines (3 um rms from a line over 150 um) | 0.0 / 5.0 / 6.0 / 7.0 | 0.0 / 4.0 / 5.0 / 9.0 | 0.0 / 5.0 / 6.0 / 6.0 |
| vessels that stand out from the local bed | 7.0 / 15.0 / 25.0 / 27.0 | 8.0 / 15.0 / 24.0 / 28.0 | 8.0 / 13.0 / 24.0 / 26.0 |
| closed share at the cut that leaves 15 mm/mm2 of line | 0.270 | 0.246 | 0.294 |
| share of the line in links at 14 mm/mm2 | 0.461 | 0.433 | 0.432 |
| largest piece at 15 mm/mm2 | 0.183 | 0.157 | 0.155 |
| alignment between strands | -0.170 | -0.166 | -0.163 |
| rater's closed share (hangs on the open numbers of the instrument) | 0.071 | 0.075 | 0.086 |
| length of line at 0.5 W (mm/mm2) | 6.1 | 6.2 | 6.2 |

**Bs_3002**: acquisitions 1, 2, 3

| row | acquisition 1 | acquisition 2 | acquisition 3 |
|---|---|---|---|
| bright lines at 0.50 of the plateau, circles of 0.6 / 0.8 / 1.0 / 1.2 mm | 9.0 / 15.0 / 21.0 / 30.0 | 8.0 / 14.0 / 20.0 / 31.0 | 8.0 / 15.0 / 22.0 / 29.0 |
| bright lines at 0.60 of the plateau | 4.0 / 9.0 / 14.0 / 22.0 | 6.0 / 8.0 / 15.0 / 21.0 | 4.0 / 7.0 / 15.0 / 21.0 |
| spokes (straight over 200 um, within 20 degrees of the radius) | 0.0 / 6.0 / 10.0 / 10.0 | 0.0 / 6.0 / 7.0 / 9.0 | 0.0 / 5.0 / 9.0 / 7.0 |
| straight radial lines (3 um rms from a line over 150 um) | 0.0 / 3.0 / 4.0 / 7.0 | 0.0 / 3.0 / 5.0 / 7.0 | 0.0 / 3.0 / 4.0 / 6.0 |
| vessels that stand out from the local bed | 9.0 / 12.0 / 21.0 / 23.0 | 6.0 / 10.0 / 15.0 / 20.0 | 8.0 / 13.0 / 17.0 / 20.0 |
| closed share at the cut that leaves 15 mm/mm2 of line | 0.324 | 0.295 | 0.298 |
| share of the line in links at 14 mm/mm2 | 0.436 | 0.427 | 0.426 |
| largest piece at 15 mm/mm2 | 0.169 | 0.199 | 0.378 |
| alignment between strands | -0.161 | -0.165 | -0.180 |
| rater's closed share (hangs on the open numbers of the instrument) | 0.089 | 0.087 | 0.086 |
| length of line at 0.5 W (mm/mm2) | 6.6 | 6.9 | 6.7 |

**U_3001**: acquisitions 1, 2, 3

| row | acquisition 1 | acquisition 2 | acquisition 3 |
|---|---|---|---|
| bright lines at 0.50 of the plateau, circles of 0.6 / 0.8 / 1.0 / 1.2 mm | 6.0 / 17.0 / 26.0 / 34.0 | 8.0 / 19.0 / 28.0 / 34.0 | 7.0 / 17.0 / 26.0 / 36.0 |
| bright lines at 0.60 of the plateau | 2.0 / 11.0 / 20.0 / 27.0 | 3.0 / 9.0 / 19.0 / 23.0 | 2.0 / 9.0 / 19.0 / 25.0 |
| spokes (straight over 200 um, within 20 degrees of the radius) | 1.0 / 9.0 / 12.0 / 8.0 | 1.0 / 7.0 / 12.0 / 9.0 | 2.0 / 9.0 / 12.0 / 8.0 |
| straight radial lines (3 um rms from a line over 150 um) | 0.0 / 6.0 / 6.0 / 8.0 | 0.0 / 6.0 / 7.0 / 5.0 | 0.0 / 6.0 / 10.0 / 7.0 |
| vessels that stand out from the local bed | 2.0 / 9.0 / 22.0 / 28.0 | 6.0 / 9.0 / 13.0 / 21.0 | 3.0 / 6.0 / 8.0 / 15.0 |
| closed share at the cut that leaves 15 mm/mm2 of line | 0.335 | 0.296 | 0.306 |
| share of the line in links at 14 mm/mm2 | 0.463 | 0.423 | 0.469 |
| largest piece at 15 mm/mm2 | 0.196 | 0.174 | 0.147 |
| alignment between strands | -0.142 | -0.165 | -0.205 |
| rater's closed share (hangs on the open numbers of the instrument) | 0.072 | 0.087 | 0.082 |
| length of line at 0.5 W (mm/mm2) | 6.9 | 6.5 | 6.8 |

**U_3002**: acquisitions 1, 2, 3

| row | acquisition 1 | acquisition 2 | acquisition 3 |
|---|---|---|---|
| bright lines at 0.50 of the plateau, circles of 0.6 / 0.8 / 1.0 / 1.2 mm | 10.0 / 15.0 / 22.0 / 32.0 | 11.0 / 14.0 / 23.0 / 36.0 | 10.0 / 14.0 / 25.0 / 34.0 |
| bright lines at 0.60 of the plateau | 6.0 / 12.0 / 17.0 / 23.0 | 6.0 / 13.0 / 15.0 / 20.0 | 7.0 / 11.0 / 16.0 / 21.0 |
| spokes (straight over 200 um, within 20 degrees of the radius) | 2.0 / 5.0 / 11.0 / 10.0 | 2.0 / 5.0 / 10.0 / 8.0 | 1.0 / 4.0 / 12.0 / 9.0 |
| straight radial lines (3 um rms from a line over 150 um) | 0.0 / 3.0 / 5.0 / 6.0 | 0.0 / 2.0 / 6.0 / 8.0 | 1.0 / 3.0 / 5.0 / 7.0 |
| vessels that stand out from the local bed | 9.0 / 15.0 / 19.0 / 27.0 | 8.0 / 16.0 / 19.0 / 29.0 | 6.0 / 15.0 / 19.0 / 20.0 |
| closed share at the cut that leaves 15 mm/mm2 of line | 0.345 | 0.343 | 0.357 |
| share of the line in links at 14 mm/mm2 | 0.428 | 0.434 | 0.420 |
| largest piece at 15 mm/mm2 | 0.121 | 0.290 | 0.155 |
| alignment between strands | -0.183 | -0.141 | -0.208 |
| rater's closed share (hangs on the open numbers of the instrument) | 0.093 | 0.101 | 0.109 |
| length of line at 0.5 W (mm/mm2) | 7.0 | 7.3 | 7.1 |
