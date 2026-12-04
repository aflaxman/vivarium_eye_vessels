# The mended bed of the nerve fibre layer: independent judging (round 3, fourth stage)

Second judge of the bed that a colleague mended against the first judge's eight faults (`round3/nfl2/build`). I did not
build it. No composite score is given or implied: each number stands by itself. Where I judge a picture, the judgement
is an AI vision model's.

## 0. In short

- **Verdict: the mended bed can replace round 1's bed in macular fields, with the faults named.** On a field that holds
  the nerve head it is the best of the three beds by every row I measured, and its head rule is not yet fit to be fixed
  in the specification (section 15).
- **The builder's numbers are their networks' numbers.** My builds have the delivered bytes (14 of 14), and nearly every
  number of their summary is mine to the digit. Their summary declares its own misses. What it does not bear is said in
  section 13: nine places, three of them of weight.
- **The eight faults** (section 2): 1 closed for the bed; 2 better (the head keeps its bed, 21 to 31 mm/mm2 with nothing
  in a drawn lumen, on judging eyes too; not closed: tips, amount, and the ties); 3 better (the ruler and the square
  rungs are gone, the even pitch is not); 4, 5 and 7 declared as misses, rightly; 6 better (still no bound as a
  statement); 8 better (the two wordings are mended; the amended text as a whole is not the code).
- **Rule A4** (section 3): nothing of the bed, its links or its ties lies on no way, ends blind or stands as an island
  in the field proper of any of 103 fields of 18 eyes, by judge B's rows and by a count of my own: the nerve head of
  eight eyes, fields that cut the head, a 12 mm field in tiles, the edge of the tissue. Not kept for the whole
  prototype: the pattern's island in eye 6701, and 11 to 23 bare tips of drawn vessels on every head.
- **The most important thing this report adds** (section 5): in two judging eyes nobody had built, the pattern alone
  leaves 1.1 and 2.8 mm of the superficial bed on no way in the field proper of a 4 mm macular field; with the mended
  bed the count there is 0, because the bed links to these patches ("revive"); 4.9 and 6.0 mm of the superficial bed
  then carry blood only through the bed, at 0.02 and 0.16 mm/s where their surroundings have 0.7. The count is true
  by the rule and hollow in substance, and "the other beds no longer depend on bed 0" is taken back there.
- **The other rules** (section 4): the same tissue kept (140 comparisons, 31.6 million pieces; the one pair that differs
  is the pattern's deep bed); the same bytes kept (19 of 19 fields built twice; 14 of 14 against the delivered); the
  reach kept as measured (the bed needs a halo between 0.4 and 0.6 mm; the default is 1.0) and still not a bound as
  stated; cost kept (a 3 mm field 9 to 16 s and at most 0.55 GB). No number was set on a judging eye. One generator
  with a state is made inside the bed's work, unsaid and harmless.
- **The rows** (section 6): the amount is the rule's (ring 0.99, window at 2 mm nasal 0.96 of what rule 2.2 asks on the
  development eyes; 0.91 and 1.01 on the judging eyes; 19.9 +- 4.4 mm/mm2 at 2 mm nasal against 21.0 +- 12 %); lumens,
  depth and lumens in space as in the first rebuild or better; loop area now inside its tolerance (4,685 um2);
  closedness still far (0.16 against at least 0.60). A sixth of the bed that could stand is never made because it lies
  on no ear (16.3 %): the price of removing nothing.
- **The nerve head** (section 7): on eight heads the bed stands at 0.77 to 0.95 of the rule; it hangs on 391 to 594
  straight ties per head, tied to the nearest drawn wall, trunk or twig; by the judges' solve a fifth of a disc field's
  blood enters through them. The published spacing beyond the margin is met only in the dense development eyes.
- **Pictures** (section 9): on three devices no row at equal length of line moves beyond what two acquisitions differ
  by, but one by a thousandth, towards the real scans; the closed share stays where it was (Triton 0.379 against real 0.158). Enlarged, the bed no longer reads as a
  ladder to me; where it is dense it reads as an even combed texture. No nerve head has ever been rendered.
- **Flow** (section 10): no flow row of another bed worse; 0.106 of the bed's length nearly at rest, which is what the
  pattern's own beds have in this solve.
- **Text against code** (section 8): in substance the text is the rule; byte for byte it is not. One statement of it
  (the lumen of a tie against a join) builds another nerve head than the delivered one; seven conventions are unsaid.
  The generator cannot be called through `NerveFibreRequest` as section 3.6 has it; section 8.2 lists what is missing.
- **Tried to break it** (section 11): the smallest and the largest avascular zone, the edge of the tissue, 12 mm in
  tiles, drawn tables without their thinnest twigs: the bed's rules held everywhere; the amount moved by 3 to 7 points
  in macular fields and by 14 on the head; the pattern broke twice (an error beyond its tissue, a dead patch).

## 1. What was measured, on what, and how

- **Who.** I am the second judge of the mended bed. I did not build it. I am an AI model; where I judge a picture, that
  is an AI vision model's look and is said so. The first judge of the first rebuild (`round3/nfl/judge`) and anatomy
  judge B of round 3 (`round3/judging/anatomy_b`) are other sessions; their code is used unchanged and their numbers are
  named as theirs.
- **Code.** `code/` is a byte copy of the first judge's `code/` (which holds judge B's code byte for byte): of its 106
  files 101 have the first judge's md5 at the end of this judging; the five that differ are wrappers (`env.sh`, `build.sh`, `jrun.sh`,
  `jpic.sh`, `jq_grow.sh`), in which I set this folder and a limit of memory (3 GB of address space) and of time per
  process. Their definitions are applied unchanged: `measure_net.py`, `same_tissue.py`, `flow_solve.py`,
  `build_one.py`, `r2wiring.py` (judge B); `jm_bed.py`, `jm_ends.py`, `jm_through.py`, `jm_head.py`, `jm_other.py`,
  `jm_expect.py`, `jm_wiring3.py`, `jm_saved_wiring.py`, `jm_probe_build.py` (the first judge); `pictures/pic_measure.py`
  (judge B). Written by me, each named where its numbers stand: `jw_own.py` (my own count of ways, with a self-test),
  `jw_revived.py`, `jw_ties.py`, `jw_tips.py`, `jw_ladder.py` (with a self-test), `jw_bedbed.py`, `jw_overlap.py`,
  `jw_slivers.py`, `jw_stack.py`, `jw_faces.py`, `jw_faces2.py`, the two probe builders `jw_probe_thin.py` and
  `jw_probe_nfl.py`, the collectors `jc_*.py`, the picture scripts `pictures/jp_*.py`, the queues `q*.sh`.
- **The prototype.** `build/nfl2/proto` is a byte copy of the builder's `proto/` (md5 of `nfl.py` 51768745..., the one
  the builder's text names; equal to the builder's `work/steps/proto_final2`). `build/nfl1/proto` is the first rebuild's, `build/before/proto`
  the delivered refined prototype with round 1's bed, `build/step2a/proto` the builder's step "wall in space alone".
  Nothing of the builder's, of the judges' folders, of the specifications or of the repository was changed.
- **My builds are the delivered networks byte for byte.** The fourteen delivered fields, each built here in a fresh
  process under a hash seed of my own: 14 of 14 with the md5 of the delivered node table, segment table and layer file.
  Every "mended" number below is of a network built here; the delivered files stand in for my builds only where the md5
  is the same.
- **Eyes.** Development eyes 6001 to 6008. Judging eyes: 6101 to 6104 and 6701, 6702 (the first judge's), and 6801 to
  6804, which no file under `octa/` named before this judging and which were grown here by the pinned engine. Eighteen
  eyes.
- **Fields built with the mended prototype** (171 builds; the tables of a field are deleted when it is
  measured, its record and description stay under `nets/`): 3 mm at the fovea of all eighteen eyes; 6 mm at the fovea of
  twelve (the first judge's twelve); 4 mm about (0.5, 0), which holds the window at 2 mm nasal, of fourteen; an odd 3 mm
  field about (0.137, -0.291) of twelve; the dense nasal 3 mm field about (1.45, 0.45) of six; the disc field (4.5 mm
  about the nerve head) of eyes 6001 to 6004 and 6801 to 6804; a 3 mm field moved onto the head of seven eyes; on six
  heads two 3 mm fields whose edge cuts the head (one 0.2 mm inside its centre, one at its lower edge) and a 6 mm field
  beside the head; halos of 0.2, 0.4, 0.6, 0.8 and 1.5 mm on eight fields and of 0.2 to 1.5 mm on a ninth; five 3 mm
  fields at and beyond the edge of the finely meshed tissue (the one beyond it does not build); a 12 mm field as four
  tiles of 6 mm; second builds under other hash seeds; pairs for the cost. Besides: 12 builds with the refined
  prototype, 2 with the first rebuild's, 3 with the builder's step, 34 probes.
- **A probe is never a model.** Networks changed for a test are under `nets/probe_*` and are called PROBE wherever they
  are shown or counted: no bed at all (`probe_no_bed0`); the switch revive off (`probe_revive_off`); two statements of
  the amended text built as the text has them (`probe_text`, `probe_text3`); the drawn table without its thinnest twigs
  (`probe_thin12`, `probe_thin15`). The first rebuild (`nets/nfl1`), the refined prototype (`nets/before`) and the
  builder's step (`nets/step2a`) are other people's models built here for comparison.
- **Pictures.** Eyes 6001 to 6004 with round 1's bed, the first rebuild and the mended bed through `round3/render_v1`
  (unchanged), `triton_3mm` and `plex_3mm`, form "all", noise seeds 1 and 2; judge B's `pic_measure.py`; the real side
  is judge B's own measurement files of 36 OCTAGON and 37 AROMA scans, numbers only. The harness of the macula study
  (`octa/macula/harness`, unchanged, quick mode: AngioVue 3 mm); its real values are numbers of the ROSE-1 training
  folders. No ROSE image was opened; no tracing; OCTA-500 not at all. No sheet named for the owner holds a real scan;
  my sheets with real crops are named `with_real_...`.
- **The machine.** One process of mine at a time through one lock, nice 15, one thread, 3 GB of address space and a
  limit of time per process, every queue resumable, no torch. No process of mine hit a limit; none went above 2 GB
  (heaviest build 814 MB; the heaviest measuring script on a 6 mm field, my own count of ways, 729 MB, metered at the end). The coordinator's note of 05:15 was read at the start; I looked for others about
  every half hour and there was none.
- **Two mistakes of mine, both found and mended, both in the log.** (1) My own count of ways first drew all nodes of the
  drawn arteries into one node; it found dead pieces where judge B's rows have none; mended, and the wrong reading
  kept as a named stricter count. (2) The wrapper of my queues logged "exit 0" for every measuring step, because it read
  the clock before the status; found when two steps of one queue had failed. I then searched every queue log for a
  traceback or a kill (none but those two) and checked that every logged step left its output file; the two steps were
  run again.

## 2. The eight faults of the first judge, one by one

For each: what the first judge found on the first rebuild, what the builder says of it now, what I measured by the first
judge's own measure on fields I built, and my word for it. "Closed" is the builder's word in their summary where it is in
quotation marks.

| # | fault of the first rebuild | the builder says | measured here | my word |
|---|---|---|---|---|
| 1 | vessels on no way where a dead part is wider than 0.5 mm (disc field of eye 6003: 34 vessels, 3.17 mm; of eye 6002: an island of 0.28 mm; 6 mm field of eye 6005: 44 pieces of the bed in the margin) | "closed for the bed"; one field (eye 6701, 6 mm) holds an island of the superficial bed that is there without the bed | the three cases: 0 by judge B's rows and by my own count; nothing of the bed, its links or its ties on no way in the field proper of any of 103 fields of 18 eyes; the island of eye 6701 is the pattern's | **closed, for the bed** |
| 2 | the nerve head: 41 to 54 % of the bed removed, 13 to 21 mm/mm2 left, 28 to 30 bare tips, 30 to 47 pieces of the bed inside drawn lumens | "closed": 6.5 to 9.2 % not made, 24 to 31 mm/mm2, 12 to 17 bare tips, 0 pieces in a lumen | the builder's numbers to the digit on eyes 6001 to 6004; on the judging eyes 6801 to 6804: 6.4 to 9.2 % not made, 21.5 to 29.5 mm/mm2 (0.77 to 0.95 of the rule), 11 to 23 bare tips, 0, 0, 1, 0 pieces in a lumen | **better** (not closed: the tips are not at their target and the amount is four fifths of the rule; and the ties are a new fault) |
| 3 | the ladder: 84.5 % of the length within 10 degrees of the fibre axis and 11.1 % across; ruler-straight; an even pitch; a link every 88 um; 47 ends per mm2, a quarter of them in a row at drawn walls; closedness 0.145; loop area 3,450 um2 | "better": 49.0 % and 2.9 %; length over chord 1.013; A7 1.087; A3 4,685 um2; A4 0.159; not changed: links, ends | the builder's numbers to the digit; my own rows: the ruler and the square rungs are gone (rungs within 10 degrees of square 77 % -> 28 %), the even pitch is not (SD over mean of the distance across 0.341 -> 0.356; round 1's bed 0.490); links 61.2 -> 60.1 per mm2, ends 46.9 -> 46.1 per mm2, 26.8 % of them at a drawn wall as before | **better** |
| 4 | no picture row at equal length of line comes nearer to the real scans, and the tracer's free ends on the AngioVue go farther | "not closed": no row moves beyond the noise; free ends 7.48 per mm (first rebuild 7.36) | the builder's numbers to the digit on the Triton and the PLEX Elite: 19 of 20 differences inside what two acquisitions differ by; one (largest connected piece, PLEX Elite) nearer by a thousandth more than the noise; AngioVue: the tracer's free ends 7.48 per mm (first rebuild 7.36, round 1's bed 8.23, real 10.09; two acquisitions differ by 0.27): the builder's number | **declared as a miss, rightly** |
| 5 | a tenth of the bed stands nearly still (0.094 +- 0.012 of its length below a tenth of its mean speed) | "not closed": 0.106 +- 0.027; a rule of sides tried and not kept | 0.106 +- 0.027 by judge B's solve, the builder's eight numbers to the digit; mean speed 0.66 mm/s (0.63); no flow row of another bed worse by more than 0.003 | **declared as a miss, rightly** (it is a little worse in the mean, inside its spread) |
| 6 | the stated bound of the reach is not a bound (1.01 mm stated; a peel without a bound) | "better" (in the opening sentence of the summary: closed for the other beds): 0.84 mm for the other beds, 1.38 mm against 1.25 mm handed for a piece of a tie; 24 of 25 halo builds the same | no peel of the bed any more; but the sum still leaves out an ear that runs through standing pieces, and the pattern's own last peel; measured on other fields than the builder's: the bed or its links differ with a halo of 0.2 mm in 7 fields of 8 and with 0.4 mm in 1 of 8 (185 um inside); the same from 0.6 mm up | **better** (as the builder says; the statement is still not a bound, the networks are safe at the default halo) |
| 7 | the amount hangs on what is about to change: the walls of drawn vessels take 18 % of what is traced; a threshold of 17.9 um against a layer of about 20 um | "not closed": the walls take 13.4 to 18.8 %; probes without walls under 12 and 15 um | the walls take 15.7 % of what is traced (10.1 to 21.5 % over 101 fields); a PROBE without the drawn twigs under 12 and 15 um: made over asked +2.6 to +6.9 points in a macular field, the bed on the head 0.86 -> 0.72 of the rule; and a new dependence: 16.3 % of the bed that stands before the ears (10.3 to 29.4 %) lies on no ear and is not made | **declared as a miss, rightly** |
| 8 | two wordings proposed for the specification were not the rules built (the wall in space; "whether or not that piece is itself made") | "closed": the amended text is written from the code as it stands, every hash, number and order of handling | the two wordings are now the code's rules; the builder's step "wall in space alone" gives the first rebuild's bytes (2 of 2 eyes built here). But the amended text as a whole is not the code: two statements differ (one changes every nerve head: 0.6 to 1.3 mm of the bed), seven things that decide bytes are not said | **better** (the two wordings: closed; "written from the code, every order of handling": not borne out) |

### 2.1 Fault 1, in full

Section 3 has the counts on every field. For this fault the first judge measured three things; I measured each again on
my own builds of the same fields:

| field | first rebuild (the first judge) | mended: judge B's rows, field proper | mended: my count, field proper; what is saved less the rim |
|---|---|---|---|
| eye 6003, disc field | 34 vessels, 3.17 mm on no way (1.03 mm of the bed, 2.14 mm of the superficial bed) | 0 | 0 pieces; 0 of the bed |
| eye 6002, disc field | an island of the bed, 0.28 mm | 0 islands, 0 on no way | 0; 0 |
| eye 6005, 6 mm | 44 pieces of the bed (0.43 mm) in the margin, one link of them in the field proper | 0 | 0; 0 of the bed and its links (12 pieces of the deep bed, the same without the bed) |

How it was closed matters for what the port inherits. Nothing of the bed is removed any more; a piece is made only on an
ear. That cannot leave a dead part of the BED, whatever its width, and my counts bear it out on every field. The dead
part of the SUPERFICIAL bed that made two thirds of the first judge's 3.17 mm (2.14 mm) is still made by the pattern;
the mended bed lands links on it and counts it alive (`revive`). With revive off (a PROBE) it stands dead again: 26
vessels, 2.14 mm by judge B's rows. Section 5 shows what that mending is worth in two judging eyes.

### 2.2 Faults 2 to 8

Fault 2 is section 7; fault 3 section 6 (rows) and section 9 (the look); fault 4 section 9; fault 5 section 10; fault 6
section 4.3; fault 7 sections 6.5 and 11; fault 8 section 8. Two remarks that belong here:

- **Fault 5, the size of it.** F5's "at most 0.06" is met by none of the pattern's own beds in judge B's solve (the
  superficial bed 0.129, the intermediate 0.098, the deep 0.096 of their length below a tenth of their mean speed). The
  bed of the nerve fibre layer, with 0.106, stands among them. What is particular to it is its speed, half the superficial
  bed's (0.66 against 1.38 mm/s), which follows from hanging on that bed by links at both ends.
- **Fault 7, a new term.** The first judge's point was that the amount moves when the drawn table moves. It still does
  (section 11). The mending adds a second thing the amount hangs on: whether a part of the bed can reach two different
  feet within 0.45 mm. A sixth of what stands before the ears cannot (16.3 %; 10.3 to 29.4 % by field) and is never
  made. The record's "made over asked" therefore went from 0.928 +- 0.044 (first rebuild) to 0.918 +- 0.055 on the eight
  development eyes at 3 mm, from 0.926 to 0.890 on the twelve 6 mm fields, and is 0.79 to 0.90 on the disc fields of the
  judging eyes.

## 3. Rule A4 in every field I built: vessels on no way, blind ends, islands

**Three counts beside each other, on every field.**

- **Judge B's rows** (`jm_wiring3.py`, which calls judge B's `r2wiring.py` unchanged; the round's rule): on the graph of
  vessels between junctions, a vessel that is not drawn lies on a way when it is in the biconnected block of the tie
  between "artery" and "vein", every node of a drawn artery being tied to the one, every node of a drawn vein to the
  other, and a cut end (degree 1 within 25 um of the saved edge) to both. Counted on the field proper.
- **The same rows over what is saved less a rim of 50 um** (`jm_saved_wiring.py`, the first judge's), because the first
  rebuild's fault in the 6 mm field of eye 6005 lay in the margin.
- **A count of my own** (`code/jw_own.py`, with a self-test on a network drawn by hand whose answer is known: a way, a
  dead branch, a loop that hangs on one node, a branch between two arteries, two islands, a cut end;
  `code/jw_own_selftest.py`): the same rule worked on single pieces with another library (networkx), with its own
  search for blind ends, bare tips and islands, and in two further readings that are stricter: a cut end counts as
  nothing ("strict"), and a way may not pass a node of a drawn vessel. It separates the bed, its links and its ties
  from the other beds, and the field proper from what is saved.

My first writing of that count was wrong (I drew every node of the drawn arteries together into one node, so that no way
could pass a drawn node; it found 328 pieces on no way in eye 6001 where judge B's row has none). I found it by holding the
two counts against each other, mended it, and kept the wrong reading as the named third, stricter one. Where judge B's
rows and my count differ below, the difference is one of counting pieces against vessels and of the rim, never of the
answer.

| kind of field | fields; eyes | judge B, field proper: blind ends; islands; vessels on no way (mm; of the bed mm); one-sided | fields not clean | mine, field proper: blind ends; islands; pieces on no way (mm); of the bed + its links | mine, saved less 50 um: of the bed + links; all beds mm | crossings at one depth with the bed (B) |
|---|---|---|---|---|---|---|
| 4.5 mm about the nerve head | 8 ; 8 | 0; 0; 0 (0.000; 0.000); 0 | none | 0; 0; 0 (0.000); 0 + 0 | 0 + 0; 0.783 | 0 |
| 3 mm at the fovea | 18 ; 18 | 0; 1; 9 (0.672; 0.000); 1 | 6701_fovea3 | 0; 1; 60 (0.606); 0 + 0 | 0 + 0; 2.745 | 0 |
| 6 mm at the fovea | 12 ; 12 | 0; 1; 15 (1.535; 0.000); 2 | 6101_fovea6, 6701_fovea6 | 0; 1; 147 (1.535); 0 + 0 | 13 + 7; 3.426 | 0 |
| 4 mm about (0.5, 0) | 14 ; 14 | 0; 0; 0 (0.000; 0.000); 0 | none | 0; 0; 0 (0.000); 0 + 0 | 0 + 0; 0.793 | 0 |
| 3 mm about (1.45, 0.45), where the bed is dense | 6 ; 6 | 0; 0; 0 (0.000; 0.000); 0 | none | 0; 0; 0 (0.000); 0 + 0 | 0 + 0; 0.834 | 0 |
| 6 mm beside the nerve head | 6 ; 6 | 0; 0; 0 (0.000; 0.000); 0 | none | 0; 0; 0 (0.000); 0 + 0 | 0 + 0; 0.375 | 0 |
| 3 mm whose edge cuts the head (edge 0.2 mm inside the centre) | 6 ; 6 | 0; 0; 0 (0.000; 0.000); 0 | none | 0; 0; 0 (0.000); 0 + 0 | 0 + 0; 0.378 | 0 |
| 3 mm whose lower edge cuts the head | 6 ; 6 | 0; 0; 0 (0.000; 0.000); 0 | none | 0; 0; 0 (0.000); 0 + 0 | 0 + 0; 0.214 | 0 |
| 3 mm moved on the nerve head | 7 ; 7 | 0; 0; 0 (0.000; 0.000); 0 | none | 0; 0; 0 (0.000); 0 + 0 | 0 + 0; 0.665 | 0 |
| 3 mm about (0.137, -0.291) | 12 ; 12 | 0; 0; 0 (0.000; 0.000); 0 | none | 0; 0; 0 (0.000); 0 + 0 | 5 + 0; 1.172 | 0 |
| control field | 1 ; 1 | 0; 0; 0 (0.000; 0.000); 0 | none | 0; 0; 0 (0.000); 0 + 0 | 0 + 0; 0.138 | 0 |
| tiles of 6 mm of a 12 mm field | 4 ; 1 | 0; 0; 0 (0.000; 0.000); 0 | none | 0; 0; 0 (0.000); 0 + 0 | 6 + 4; 0.716 | 0 |
| 3 mm at the superior edge | 1 ; 1 | 0; 0; 0 (0.000; 0.000); 0 | none | 0; 0; 0 (0.000); 0 + 0 | 0 + 0; 0.000 | 0 |
| 3 mm at and beyond the temporal edge | 2 ; 1 | 0; 0; 0 (0.000; 0.000); 0 | none | 0; 0; 0 (0.000); 0 + 0 | 0 + 0; 0.000 | 0 |
| first rebuild: the delivered 3 mm fields of eyes 6001 to 6008 and the disc fields of eyes 6802, 6803 built here | 10 ; 10 | 0; 0; 14 (1.573; 1.221); 1 | first_6802_disc45 | 0; 0; 0 (0.000); 0 + 0 | 0 + 0; 0.942 | 1 |
| PROBES (no model), all 18 together: without the bed, revive off, without the thinnest twigs | 18 ; 8 | 0; 1; 124 (9.971; 0.000); 2 | probe_no_bed0_6701_fovea6, probe_no_bed0_6801_m4, probe_no_bed0_6803_m4, probe_revive_off_6003_disc45, probe_thin15_6001_fovea3, probe_thin15_6001_m4 | 0; 1; 974 (10.279); 0 + 0 | 0 + 0; 24.203 | 0 |
| round 1's bed, 3 mm (delivered refined prototype) | 8 ; 8 | 0; 0; 0 (0.000; 0.000); 0 | none | 0; 0; 0 (0.000); 0 + 0 | 0 + 0; 0.954 | 0 |

**Read.**

1. **Nothing of the bed, of its links or of its ties lies on no way in the field proper of any field, by either count**,
   and nothing of it ends blind or stands as an island: the eight 3 mm fields of the development eyes and their 4 mm and 6
   mm fields; the twelve 6 mm fields of the first judge (eyes 6001 to 6008, 6101, 6102, 6701, 6702); the disc fields of
   eyes 6001 to 6004 and of the four eyes nobody had built there (6801 to 6804); fields moved on the head, fields whose
   edge cuts the head through its centre or at its lower edge, 6 mm fields beside the head; the dense nasal field; odd
   fields; fields at and beyond the temporal edge; the four tiles of a 12 mm field.
2. **The three cases of the first judge are gone**: the disc field of eye 6003 (first rebuild: 34 vessels, 3.17 mm on no
   way): 0 by both counts; the disc field of eye 6002 (an island of 0.28 mm): 0; the 6 mm field of eye 6005 (44 pieces of
   the bed in the margin, one link in the field proper): 0 in the field proper and 0 in what is saved.
3. **Over what is saved less the rim, three fields have pieces of the bed on no way by the count, all within 80 um of
   the saved edge, and I withdraw all three as artefacts of counting on a cut graph.** The 6 mm field of eye 6701 (13
   pieces of the bed and 7 of links by mine; 0.273 mm by judge B's row over all that is saved): a loop of 37 pieces that
   hangs on one node 1.3 um from the saved edge; the vessel that feeds that node is cut at its junction and leaves no cut
   end for the rule to tie; a control field of 3 mm about (2.45, 3.35), which holds the same 535 pieces well inside, has
   0 dead pieces of the bed. The odd 3 mm field of eye 6804 (5 pieces, 50 to 77 um inside the edge): the 4 mm field of
   that eye holds the place in its field proper and has none. The south-west tile of eye 6801's 12 mm field (6 pieces
   and 4 of links, 57 to 65 um inside): the north-west tile holds the place 0.74 mm inside and has none.
4. **What is on no way in a field proper is the pattern's**: the island of the superficial bed of eye 6701 (3 mm: 9
   vessels, 0.672 mm by judge B's rows, 60 pieces, 0.606 mm by mine; 6 mm: 15 vessels, 1.535 mm, 147 pieces), which the
   PROBE without the bed holds too. The builder states it. One part of the superficial bed of eye 6101's 6 mm field that
   touches "veins only" lies 16 um inside the saved edge and has no length in the field proper; I do not count it.
5. **Over what is saved less the rim**, pieces of the deep, the intermediate and the superficial bed lie on no way in
   many fields (0.02 to 0.5 mm per field; the same without the bed): the pattern's bounded removal again, at the cut edge
   of the built box.
6. **Crossings at one depth with the bed in the pair** (judge B's row): 0 in every field.
7. **In two judging eyes the field proper is clean only because the bed carries a dead patch of the superficial bed**
   (eyes 6801 and 6803, 4 mm fields: 1.13 and 2.77 mm on no way without the bed). Section 5 has it; it is the most
   important thing this report adds to the builder's account of this rule.

**The build's own check** (`nfl._check_ways`) has 0 pieces of the bed and 0 of links and ties on no way in the BUILT box
of every one of my builds with the mended prototype (the first judge found such parts outside what is saved in 11 fields
of the first rebuild, up to 237 pieces). That check is the builder's and is weaker than its name (section 8): it ties
every node at which a vessel on a way stands to both sides. I did not count the built box with the judges' rows: the
tables hold only what is saved.

## 4. The rules of the round for the whole prototype with the mended bed

Eyes 6001 to 6008, 6101 to 6104, 6701, 6702 and 6801 to 6804. Rule A4 is section 3, "the other beds piece for piece" is
section 5.

### 4.1 A1: the same tissue in two fields

Judge B's `same_tissue.py`, unchanged, both ways (every piece of the smaller field in the larger and the reverse; place,
lumen, kind, bed, role), over what both save and over the field proper.

| the smaller field in the larger | comparisons (both ways, what is saved and the field proper) | pieces held against each other | not the same | eyes |
|---|---|---|---|---|
| 3 mm at the fovea in the 6 mm field (concentric) | 24 | 5,526,408 | 0 | 6001, 6002, 6003, 6004, 6005, 6006, 6007, 6008, 6101, 6102, 6701, 6702 |
| 3 mm at the fovea in the 4 mm field about (0.5, 0) (shifted) | 28 | 6,435,264 | 0 | 6001, 6002, 6003, 6004, 6005, 6006, 6007, 6008, 6103, 6104, 6801, 6802, 6803, 6804 |
| the dense nasal 3 mm field about (1.45, 0.45) in the 6 mm field | 12 | 3,007,270 | 0 | 6001, 6003, 6005, 6007, 6101, 6701 |
| a 3 mm field whose edge cuts the head (edge 0.2 mm inside the centre) in the 6 mm field beside the head | 12 | 2,965,608 | 0 | 6002, 6004, 6801, 6802, 6803, 6804 |
| a 3 mm field whose lower edge cuts the head in the 6 mm field beside the head | 12 | 2,462,272 | 0 | 6002, 6004, 6801, 6802, 6803, 6804 |
| the same in a 6 mm field beside the head | 12 | 2,506,528 | 0 | 6002, 6004, 6801, 6802, 6803, 6804 |
| a 3 mm field moved on the nerve head in the disc field | 14 | 2,971,578 | 1 | 6002, 6003, 6004, 6801, 6802, 6803, 6804 |
| a 3 mm field about (0.137, -0.291) in a larger field (odd) | 24 | 5,460,686 | 0 | 6002, 6004, 6006, 6008, 6102, 6103, 6104, 6702, 6801, 6802, 6803, 6804 |
| two 3 mm fields at the temporal edge | 2 | 233,852 | 0 | 6802 |
| all | 140 | 31,569,466 | 1 pair | 18 eyes |

**Kept.** One pair is not the same: the 3 mm field on the head of eye 6003 in its disc field, over what is saved: 2
pieces of the DEEP bed carry another lumen (by 0.028 um); no piece is missing; the builder found it and says so. A PROBE
of both fields without the bed has the same 2 pieces with the same difference (`work/same/probe_no_bed0_6003_hs3_in_
disc45_saved.json`), so it is the pattern's deep bed and not this bed. Nothing of the bed, its links or its ties differs
in any comparison.

### 4.2 A2: the same bytes from fresh processes under different PYTHONHASHSEED

- **My builds against the delivered networks**: the fourteen delivered fields (eyes 6001 to 6008 at 3 mm, 6001 and 6005
  at 6 mm, the disc fields of 6001 to 6004), each built here in a fresh process under a hash seed of my own (9101 to 9125;
  the builder used the seed and 7 x seed + 13): the md5 of the node table, the segment table and the layer file are the
  delivered ones in 14 of 14 (`work/bytes_vs_delivered.json`). The descriptions differ in seconds and memory only.
- **A field built twice or more here under different hash seeds**: 19 fields of fourteen eyes (3 mm at the fovea of eyes 6001, 6004, 6007 and of all ten judging eyes; 6 mm of eye 6001; the disc fields of eyes 6001, 6003 and 6802; the field of eye 6803 that cuts the head; its 4 mm field): the same node table, segment table and layer file in 19 of 19.

**Kept.**

### 4.3 A3: a bounded reach, stated as a sum that holds and measured with smaller halos

**Measured.** The same field built with another halo, what is saved held piece by piece against the build with the
default halo of 1.0 mm (`jm_other.py`, `same_tissue.py`); 35 builds on eight fields: the fovea of eyes 6002, 6003,
6005, 6801; the dense nasal field of eyes 6005 and 6804; the disc fields of eyes 6003 and 6802. Seven of them are fields
the builder did not use for this; the fovea of eye 6003 is the one on which the builder reports a difference:

| halo (mm) | builds | the bed the same | its links the same | every piece of every bed the same | where the bed or its links differ: eye, field: pieces of the bed; of links; farthest inside what is saved |
|---|---|---|---|---|---|
| 0.2 | 8 | 1 | 3 | 0 | 6003, disc45: 63; 102; 121 um; 6003, fovea3: 6; 20; 121 um; 6005, fovea3: 12; 0; 50 um; 6005, nasal3: 97; 21; 99 um; 6801, fovea3: 106; 65; 178 um; 6802, disc45: 182; 229; 247 um; 6804, nasal3: 25; 0; 77 um |
| 0.4 | 8 | 7 | 7 | 0 | 6802, disc45: 18; 13; 185 um |
| 0.6 | 7 | 7 | 7 | 4 | none |
| 0.8 | 7 | 7 | 7 | 7 | none |
| 1.5 | 5 | 5 | 5 | 5 | none |

- With 0.2 mm the bed or its links differ in seven fields of eight (the builder: in one of five, "only with 0.2 mm in
  eye 6003"; the builder's numbers for that eye are mine: 6 lumens, 20 pieces of links, 121 um inside).
- **With 0.4 mm they still differ in one: the disc field of the judging eye 6802: 18 pieces of the bed and 13 of links
  are not made, up to 185 um inside the saved edge**, while the superficial bed there is the same piece for piece.
- With 0.6 mm and more the bed and its links are the same in 19 builds of 19, and with 0.8 and 1.5 mm every piece of every
  bed (12 of 12).
- A ninth field, made to try the statement at its weakest place (the saved edge 0.04 mm from the dead patch of eye 6003
  that the bed revives; halos of 0.2 to 1.0 against 1.5 mm): with 0.2 mm 77 pieces of the bed and 29 of links differ;
  with 0.4 mm and more nothing of the bed or its links.

So the measured reach of the bed lies between 0.4 and 0.6 mm, well inside the default halo. **Kept as measured.**

**Stated.** The amended text (section 3) states 0.84 mm for what the bed reads of the other beds, 1.20 mm of drawn
vessels for a piece of a capillary on the head and 1.38 mm for a piece of a tie, against 1.25 mm of drawn pieces that
the pattern hands; the builder marks the rule not kept for the last. Read against the code, the sum is better than the
first rebuild's (no peel of the bed, one step for the links' competition, a landing that reads 15 um of its vessel and
not the whole vessel), and it still does not hold as a sum:

1. **An ear may run through pieces that the other beds left standing, at a ten-thousandth of their length**
   (`nfl._ears`: `weight = np.where((what == TIE) | (what == STANDING), LIGHT * (flat + 1e-3), flat)`). Neither the
   witness length nor the debt counts such a piece more, so an ear of 0.45 mm "along the bed" spans, in the plane, 0.45
   mm plus whatever dead patch it crosses; such a patch is wider than 0.5 mm by definition, and the widest I measured
   brought onto ears is 0.76 mm across (eye 6803). The term "the ear: 0.45" of the sum is therefore not a bound where
   revive acts. The text says the flag "left standing" has no bound and is read as given; it does not say that the EAR
   has none either. The one build made to show it did not show it (above).
2. **The pattern has an unbounded step after the bed**: when the tables are written, every vessel that is not drawn and
   ends blind is peeled back to its junction over the whole built box (`assemble.tables`). It is the pattern's, it takes
   out the twig that the bed's revive had kept (the 15 pieces of eye 6005), and no sum counts it.
3. **Pieces of ties: 1.38 mm against 1.25 mm handed** (the builder's own statement; not met in a build of the builder's or of mine).

**Not kept as a statement**, as the builder marks it, and for one reason more than the builder gives.

### 4.4 A5: cost and peak memory

Pairs built one after the other at one load (3.9 to 4.4), the delivered refined prototype with round 1's bed against the
mended prototype, each twice:

| field | refined prototype (round 1's bed): seconds; peak MB | mended prototype: seconds; peak MB | more seconds; more MB |
|---|---|---|---|
| 6001_disc45 | 15.0, 15.2; 545, 545 | 21.2, 22.8; 687, 685 | +6.9 s (+45 %); +142 MB (+26 %) |
| 6001_fovea3 | 10.8, 11.0; 444, 448 | 13.3, 14.0; 516, 517 | +2.8 s (+26 %); +71 MB (+16 %) |
| 6001_fovea6 | 31.0, 24.6; 658, 679 | 30.3, 34.7; 778, 778 | +4.7 s (+17 %); +109 MB (+16 %) |
| 6003_disc45 | 14.9, 14.7; 514, 496 | 18.5, 19.2; 636, 638 | +4.0 s (+27 %); +132 MB (+26 %) |
| 6004_fovea3 | 8.7, 10.7; 388, 388 | 13.0, 10.7; 418, 421 | +2.1 s (+22 %); +31 MB (+8 %) |
| 6007_fovea3 | 10.4, 11.9; 386, 385 | 12.6, 11.4; 467, 467 | +0.8 s (+7 %); +81 MB (+21 %) |

Over all my builds with the mended prototype at the default halo: 3 mm (75 builds) 9.0 to 16.1 s and 405 to 552 MB; 4 mm (15) 13.9 to 17.7 s and 538 to 612 MB; 4.5 mm (13) 14.6 to 22.8 s and 565 to 690 MB; 6 mm (24) 18.7 to 34.7 s and 551 to 814 MB, at loads of 2.4 to 6.3. No build went above 1 GB; no process of this
judging went above 2 GB; none hit its limit of time or memory. **Kept**: a 3 mm field costs 0.8 to 2.8 s and 31 to 81 MB
more than with round 1's bed and stays under 20 s and 1 GB; the bed itself takes 1.6 to 3.0 s of a 3 mm build, 4.3 to
7.5 s of a 6 mm one and 4.3 to 7.2 s of a disc field (its own record).

### 4.5 What the code may not do (read: `nfl.py` whole, `hashing.py`, the call in `field.py`, `assemble.tables`)

- **No generator with a state.** Every choice of the bed is a hash of the eye's key, a stream (51040 to 51045, 51047,
  51050; 51048 and 51049 only in switches that are off) and whole numbers that name a sheet, a lattice cell, the number
  of a point or the cell of a place. No `set`, no `hash()` of Python decides an order. **One thing the builder does not
  say:** `nfl.standing_interface` calls `tissue.Noise(seed, STREAMS["warp"], ...)`, and that class makes
  `np.random.default_rng([seed, stream])` to draw the waves of the pattern's waviness field. The builder's statement "the syntax
  tree of `nfl.py` holds no name of a generator" is true and beside the point: the generator is made in a module that
  `nfl.py` calls. It is seeded by the eye and the stream alone, is the same in every box, and no choice of the bed is
  drawn from it, so no result can depend on an order; but it is a generator with a state inside the bed's work, and the
  package's `tissue.py` forbids itself exactly that. In the port the field has to come from `tissue.noise` (a hash) or
  be handed to the bed. **Kept in effect, with that remark.**
- **No order of handling that can change a result.** Every list is put in the order of names (lexsorts by sheet, cell
  and number), rules that could depend on an order are worked in one step from the state before the step, and equal
  ways are parted by hashed lengths under a picometre. I found no place where the order of a container decides. **Kept.**
- **No pressure, flow or solve read by geometry.** `nfl.py` reads of the field only pieces (ends, bed, kind, lumen, role),
  places, the waviness, the count of nodes, the flag "left standing" and the strand labels; of the eye its density
  traits, the disc and the lumen; of the layers their functions. A lumen is a hash of the least name of the pieces of
  its vessel (a tie: 1.22 or v1 times a capillary lumen). **Kept.**

### 4.6 Numbers set: on which eye, and when

The builder lists fifteen numbers and switches with the eye each was set on (eyes 6001 to 6005 and the heads of 6002
and 6003). Held against the times of the builder's build records: of 301 records under `build/work/nets`, 296 are of eyes 6001 to
6008 and 5 of other eyes (the 6 mm fields of eyes 6101, 6102, 6701, 6702 at 05:38 to 05:39 and a probe of eye 6701 at
05:41), all after the second freeze of the code at 04:57; `proto/` has not changed since (md5 of `nfl.py` 51768745...,
the one the amended text names). Neither `proto/` nor the builder's scripts name ROSE, OCTA-500 or a tracing. **Kept**: no number
was set on a judging eye or on a test part. Two things I note beside it: the wander and the shift of the joins were
chosen by rows of the judges' own code on three development eyes, which is what development eyes are for; and `tie_reach`
was chosen "by an AI vision look at a drawing of that head (ties a hairball at 0.30)", which is a judgement of a picture
by the builder's own eye, said as such.

## 5. The other beds: what they are without bed 0, and what the bed now carries of them

**The probe.** `code/jm_probe_build.py --probe no_bed0` builds a field with the mended prototype in which `nfl.lay` lays
nothing: a PROBE, no model. `code/jm_other.py` then holds the network with the bed against it piece for piece (place,
lumen, kind, bed, role). Thirteen fields of ten eyes (the development eyes 6002, 6004, 6005, 6006 and the judging eyes 6102, 6104, 6701, 6801,
6802, 6803):

| eye, field | pieces of the drawn vessels and the beds 1 to 3 held against each other | of these not the same | superficial bed: only with the bed | intermediate; deep; drawn | between beds, the bed's links apart: only with the bed |
|---|---|---|---|---|---|
| 6002, 4.5 mm about the nerve head | 174,050 | 0 | 0 (0.000 mm) | 0 | 7861 (32.145 mm) : the ties |
| 6002, 6 mm at the fovea | 365,728 | 6 | 6 (0.059 mm) | 0 | 0 (0.000 mm) |
| 6004, 3 mm at the fovea | 118,669 | 0 | 0 (0.000 mm) | 0 | 0 (0.000 mm) |
| 6005, 6 mm at the fovea | 347,683 | 15 | 15 (0.157 mm) | 0 | 0 (0.000 mm) |
| 6006, 3 mm at the fovea | 111,375 | 0 | 0 (0.000 mm) | 0 | 0 (0.000 mm) |
| 6102, 6 mm at the fovea | 359,930 | 0 | 0 (0.000 mm) | 0 | 0 (0.000 mm) |
| 6104, 3 mm at the fovea | 116,470 | 0 | 0 (0.000 mm) | 0 | 0 (0.000 mm) |
| 6701, 6 mm at the fovea | 355,779 | 0 | 0 (0.000 mm) | 0 | 0 (0.000 mm) |
| 6801, 3 mm at the fovea | 123,057 | 1 | 1 (0.009 mm) | 0 | 3 (0.000 mm) |
| 6801, 4 mm about (0.5, 0) | 194,216 | 1 | 1 (0.009 mm) | 0 | 3 (0.000 mm) |
| 6802, 4.5 mm about the nerve head | 155,435 | 0 | 0 (0.000 mm) | 0 | 5134 (26.325 mm) : the ties |
| 6803, 3 mm at the fovea | 118,823 | 0 | 0 (0.000 mm) | 0 | 0 (0.000 mm) |
| 6803, 4 mm about (0.5, 0) | 185,378 | 0 | 0 (0.000 mm) | 0 | 0 (0.000 mm) |
| all 13 fields | 2,726,593 | | | | |

**Read, for the pieces:** the drawn vessels and the beds 1 to 3 are the same piece for piece in nine fields of thirteen
(2.73 million pieces held against each other). In four fields of three eyes they are not: the 6 mm field of eye 6005 (15
pieces, 0.157 mm, of the superficial bed are there only with the bed: the builder's number), the 6 mm field of eye 6002
(6 pieces, 0.059 mm: new) and both fields of eye 6801 (1 piece of the superficial bed and 3 upright pieces between beds:
new). Each is a twig of a dead patch that the bed keeps on a way and that the pattern's own last step peels off when
nothing holds it. On the two disc fields the only difference is the bed's ties (7,861 and 5,134 pieces, 32.1 and 26.3
mm), as it should be.

**What the count of pieces does not show: "revive".** The pattern's removal of what lies on no way has a bound of 0.5 mm
(`wire.prune_dead`, not this stage's): a dead part that is wider stays in the network. The first rebuild left such parts
dead (fault 1). The mended bed lands links on them and lets them lie on its ears (the switch `revive`), each such piece
counting a ten-thousandth of its length in the way. By the rule of the round they then lie on a way. I measured what
that means in the two eyes where the bed's own record has the most of it, both judging eyes that nobody had built:

| eye, field | with the bed: vessels on no way, field proper (judge B's rows) | PROBE without the bed, the same field: judge B's rows; my count | pieces of the superficial bed that lie on a way ONLY through the bed (`code/jw_revived.py`) | the widest group | blood in them, by judge B's solve |
|---|---|---|---|---|---|
| 6803, 4 mm about (0.5, 0) | 0 | 34 vessels, 2.77 mm, all superficial; 264 pieces, 2.82 mm (558 pieces, 5.88 mm in what is saved less the rim) | 601 pieces, 5.95 mm; 2.71 mm in the field proper | 558 pieces, 5.55 mm, 0.76 mm across, at x 1.18 to 1.86, y 1.83 to 2.16 | mean speed 0.157 mm/s where the superficial bed of the field has 0.667; 47 % of their length below a tenth of that mean (the superficial bed itself 14.8 %) |
| 6801, 4 mm about (0.5, 0) | 0 | 17 vessels, 1.13 mm, all superficial; 109 pieces, 1.18 mm (442 pieces, 4.65 mm less the rim) | 487 pieces, 4.91 mm; 1.15 mm in the field proper | 442 pieces, 4.46 mm, 0.69 mm across, at x 0.22 to 0.68, y -2.33 to -1.82 | mean speed 0.024 mm/s against 0.690; 91 % below a tenth, 75 % below a hundredth: at rest |

And by the bed's own record over all 18 eyes (`work/records_all.json`; what is saved): pieces of other beds brought onto
an ear in eye 6003 (2.01 mm, the disc field: the builder's number), 6005 (0.15 mm), 6002 (0.06 mm), 6801 (4.31 mm; 3.37
mm in the odd 3 mm field; 0.35 mm in the 3 mm field at the fovea) and 6803 (5.27 mm in three fields; 2.15 mm in the disc
field; 0.38 mm at 3 mm); pieces still on no way in what is saved in eye 6701 (1.42 mm, the island), 6801 (0.26), 6004
(0.22, 6 mm), 6005 (0.12) and 6002 (0.08 mm).

**What follows.**

1. **The pattern without the bed breaks rule A4 in the field proper of a macular field in three of the ten judging
   eyes, in the fields I built** (6701: an island of 0.67 to 1.54 mm, known; 6801 and 6803: 1.13 and 2.77 mm, new). That is the pattern's fault
   (the bound of its removal), not this bed's, and it was there in the delivered refined prototype. It has to be mended
   where it is made.
2. **With the bed, "0 vessels on no way" in such a field is true by the rule and hollow in substance**: a patch of the
   superficial bed half to three quarters of a millimetre across hangs on capillaries of another layer and its blood
   nearly stands. Judge B's row cannot see that, and neither can mine: both count ways, not blood.
3. **The first judge's repair number 6 ("the other beds no longer depend on it") is taken back where such a patch
   stands**: up to 5.95 mm of the superficial bed per field carries blood only through the bed. In round 1's bed it was
   122 to 637 pieces in every 3 mm field (the first judge's number); now the bed's record has none in fifteen of
   eighteen 3 mm fields at the fovea, under 0.4 mm in the three others, and more than 2 mm in a larger field of three eyes
   of eighteen (6003, 6801, 6803).
4. The builder says what revive does and gives the largest case of the development eyes (eye 6003, 2.01 mm). What the
   summary does not bear is the size of it outside those eyes: its rule line reads "the same but for 15 pieces in one field of seven".

**With revive off** (a PROBE, no model; `code/jw_probe_nfl.py`): in the 6 mm fields of eyes 6005 and 6002 the drawn vessels and the
beds 1 to 3 are piece for piece what they are without the bed (0 of 347,668 and 0 of 365,722 pieces differ) and the bed
makes the same share of what is asked (0.879, 0.875); in the disc field of eye 6003 the patch stands dead again (26
vessels, 2.14 mm of the superficial bed by judge B's rows) and the bed makes 0.906 instead of 0.911. Both are what the
builder says revive off would give. So revive buys the count of rule A4 in fields where the pattern has left a dead
patch within reach of the bed, at the price of the rule of this section; it does not buy it where the bed is too
thin to reach the patch (eye 6701).

## 6. The rows of the bed: round 1's bed, the first rebuild, the mended bed

Eight development eyes (6001 to 6008); mean +- SD over the eyes; each number stands by itself. "Round 1's bed" is the
delivered refined prototype (judge B's and the first judge's own files of it), "first rebuild" the first judge's files of
the builds of that judging, "mended" my files of my builds (which have the delivered bytes). The scripts are judge B's (`measure_net.py`)
and the first judge's (`jm_bed.py`, `jm_ends.py`, `jm_through.py`), unchanged; `code/jc_rows.py` and `code/jc_bed.py` only
put the three columns side by side, and they give the first judge's two columns to the digit.

### 6.1 Amount, lumens, course, joins and links, ends, lumens in space (the first judge's rows)

`round 1's bed | first rebuild | mended`


**3 mm**

| row | round 1's bed | first rebuild | mended |
|---|---|---|---|
| ring 0.5 to 1.4 mm (mm/mm2) | 4.708 +- 2.18 (n 8) | 4.721 +- 1.6 (n 8) | 4.837 +- 1.63 (n 8) |
| ring, nasal | 7.419 +- 2.85 (n 8) | 6.734 +- 1.83 (n 8) | 6.849 +- 1.8 (n 8) |
| ring, temporal | 0.5525 +- 0.598 (n 8) | 1.386 +- 1.07 (n 8) | 1.613 +- 1.21 (n 8) |
| ring, superior | 5.687 +- 2.8 (n 8) | 5.333 +- 1.32 (n 8) | 5.326 +- 1.28 (n 8) |
| ring, inferior | 5.173 +- 3.31 (n 8) | 5.429 +- 2.64 (n 8) | 5.56 +- 2.75 (n 8) |
| ring 0.50 to 0.75 mm | 0.06412 +- 0.106 (n 8) | 0.08688 +- 0.127 (n 8) | 0.06313 +- 0.108 (n 8) |
| ring 0.75 to 1.00 mm | 1.752 +- 1.35 (n 8) | 1.997 +- 1.25 (n 8) | 2.228 +- 1.41 (n 8) |
| ring 1.00 to 1.25 mm | 6.176 +- 3.1 (n 8) | 6.102 +- 2.28 (n 8) | 6.281 +- 2.14 (n 8) |
| ring 1.25 to 1.50 mm | 10.54 +- 3.81 (n 8) | 9.745 +- 2.64 (n 8) | 9.589 +- 2.62 (n 8) |
| field proper | 6.654 +- 2.33 (n 8) | 6.362 +- 1.67 (n 8) | 6.363 +- 1.64 (n 8) |
| links in the ring (label 4, beside the bed) | 0 +- 0 (n 8) | 1.116 +- 0.314 (n 8) | 1.167 +- 0.335 (n 8) |
| a capillary between its ends: mean (um) | 294.8 +- 14.8 (n 8) | 190.1 +- 11.9 (n 8) | 182.9 +- 14.7 (n 8) |
| the same: median | 308.3 +- 22.1 (n 8) | 163.1 +- 11.6 (n 8) | 151 +- 18 (n 8) |
| the same: 95 % | 659 +- 16 (n 8) | 443.1 +- 28.8 (n 8) | 438.9 +- 39.7 (n 8) |
| length over chord of a capillary (weighted by length) | 1.026 +- 0.00358 (n 8) | 1 +- 0.000188 (n 8) | 1.018 +- 0.00351 (n 8) |
| angle of the capillaries to the fibre axis (degrees) | 16.77 +- 0.53 (n 8) | 0.4944 +- 0.0926 (n 8) | 10.52 +- 0.736 (n 8) |
| share of the bed's length within 10 degrees of the fibre axis | 0.3041 +- 0.0263 (n 8) | 0.8452 +- 0.0112 (n 8) | 0.4899 +- 0.0284 (n 8) |
| share within 10 degrees of the perpendicular | 0.02405 +- 0.00471 (n 8) | 0.1113 +- 0.00912 (n 8) | 0.02946 +- 0.00528 (n 8) |
| joins per mm of capillary | 1.832 +- 0.212 (n 8) | 4.182 +- 0.545 (n 8) | 3.136 +- 0.304 (n 8) |
| joins: length, mean (um) | 59.28 +- 4.33 (n 8) | 40.78 +- 2.22 (n 8) | 45.19 +- 1.7 (n 8) |
| joins: angle to the fibre axis (degrees) | 64.51 +- 0.601 (n 8) | 82 +- 0.66 (n 8) | 68.89 +- 0.928 (n 8) |
| share of the bed's length in joins | 0.09785 +- 0.0125 (n 8) | 0.145 +- 0.0126 (n 8) | 0.1238 +- 0.00837 (n 8) |
| vessel between junctions of the bed's own graph: mean (um) | 209.9 +- 9.71 (n 8) | 70.17 +- 5.53 (n 8) | 77.49 +- 5.65 (n 8) |
| junctions of the bed's own graph per mm2 | 0.5278 +- 0.301 (n 8) | 40.61 +- 15 (n 8) | 35 +- 12.1 (n 8) |
| free ends of the bed's own graph per mm2 | 18.85 +- 6.12 (n 8) | 46.85 +- 12.5 (n 8) | 46.08 +- 11.5 (n 8) |
| links per mm of capillary | 0 +- 0 (n 8) | 11.34 +- 0.762 (n 8) | 10.9 +- 0.69 (n 8) |
| links per mm2 | 0 +- 0 (n 8) | 61.17 +- 16 (n 8) | 60.14 +- 15 (n 8) |
| link: length in space (um) | - | 60.3 +- 3.36 (n 8) | 60.41 +- 3.32 (n 8) |
| link: inclination to the plane (degrees) | - | 65.11 +- 1.49 (n 8) | 64.6 +- 1.22 (n 8) |
| capillaries without a link: share by number | - | 0.03406 +- 0.0117 (n 8) | 0.09772 +- 0.0181 (n 8) |
| capillaries without a link: share by length | - | 0.009375 +- 0.00305 (n 8) | 0.03014 +- 0.00471 (n 8) |
| share of length below the border to the ganglion cell layer | 0.1675 +- 0.0212 (n 8) | 0 +- 0 (n 8) | 0 +- 0 (n 8) |
| share of length nearer than 10 um under the inner limiting membrane | 0 +- 0 (n 8) | 0 +- 0 (n 8) | 0 +- 0 (n 8) |
| largest step of depth over two pieces (um) | 24.49 +- 0.328 (n 8) | 0.347 +- 0.0487 (n 8) | 0.3661 +- 0.0483 (n 8) |
| lumen of the bed: mean by length (um) | 6.811 +- 0.368 | 6.76 +- 0.348 | 6.773 +- 0.347 |
| lumen of the bed: SD (um) | 0.7294 +- 0.0746 | 0.8768 +- 0.0495 | 0.8735 +- 0.0502 |
| ends of parts per mm2 | 18.85 +- 6.12 (n 8) | 46.85 +- 12.5 (n 8) | 46.08 +- 11.5 (n 8) |
| share of the ends 3 to 6 um from the wall of a drawn vessel of the layer | 0.0008503 +- 0.00241 (n 8) | 0.1348 +- 0.0163 (n 8) | 0.1385 +- 0.012 (n 8) |
| share of the ends nearer than 8 um to such a wall | 0.02994 +- 0.0123 (n 8) | 0.2677 +- 0.0342 (n 8) | 0.2684 +- 0.015 (n 8) |
| share of ALL points of the bed nearer than 8 um to such a wall | 0.1278 +- 0.00812 (n 8) | 0.02584 +- 0.00479 (n 8) | 0.02423 +- 0.00297 (n 8) |
| nearest piece of the bed to the foveal centre (mm) | 0.7789 +- 0.102 (n 8) | 0.7583 +- 0.0832 (n 8) | 0.7573 +- 0.073 (n 8) |

**window at 2 mm nasal (4 mm field): first rebuild (the first judge's files) | mended (mine); the first judge has no file of round 1's bed there**

| row | round 1's bed | first rebuild | mended |
|---|---|---|---|
| bed in the window 1 x 1 mm at (2, 0) (mm/mm2) | - | 20.57 +- 4.63 (n 8) | 19.86 +- 4.38 (n 8) |
| links in the window (mm/mm2) | - | 3.007 +- 0.38 (n 8) | 2.847 +- 0.29 (n 8) |
| a capillary between its ends: mean (um) | - | 266.8 +- 29.8 (n 8) | 219.8 +- 21.6 (n 8) |
| the same: median | - | 246.3 +- 36.5 (n 8) | 180.2 +- 24.7 (n 8) |
| the same: 95 % | - | 559.5 +- 77.7 (n 8) | 543.5 +- 80.5 (n 8) |
| length over chord of a capillary (weighted by length) | - | 1.001 +- 0.000387 (n 8) | 1.021 +- 0.00528 (n 8) |
| angle of the capillaries to the fibre axis (degrees) | - | 0.4365 +- 0.126 (n 8) | 11.14 +- 1.16 (n 8) |
| share of the bed's length within 10 degrees of the fibre axis | - | 0.8308 +- 0.00792 (n 8) | 0.4774 +- 0.0592 (n 8) |
| share within 10 degrees of the perpendicular | - | 0.1222 +- 0.0116 (n 8) | 0.03075 +- 0.011 (n 8) |
| joins per mm of capillary | - | 5.631 +- 0.66 (n 8) | 3.813 +- 0.408 (n 8) |
| joins: length, mean (um) | - | 34.03 +- 5.44 (n 8) | 37.8 +- 5.54 (n 8) |
| joins: angle to the fibre axis (degrees) | - | 81.5 +- 0.983 (n 8) | 67.92 +- 2.31 (n 8) |
| share of the bed's length in joins | - | 0.1589 +- 0.0121 (n 8) | 0.1253 +- 0.0171 (n 8) |
| vessel between junctions of the bed's own graph: mean (um) | - | 60.37 +- 4.96 (n 8) | 68.98 +- 4.78 (n 8) |
| junctions of the bed's own graph per mm2 | - | 181.9 +- 56.9 (n 8) | 144.9 +- 42.5 (n 8) |
| free ends of the bed's own graph per mm2 | - | 95.5 +- 16.3 (n 8) | 85.62 +- 10.9 (n 8) |
| links per mm of capillary | - | 8.569 +- 1.31 (n 8) | 7.783 +- 1.37 (n 8) |
| links per mm2 | - | 145.9 +- 27.9 (n 8) | 132.5 +- 19.8 (n 8) |
| link: length in space (um) | - | 58.94 +- 3.45 (n 8) | 59.01 +- 3.45 (n 8) |
| link: inclination to the plane (degrees) | - | 64.85 +- 1.37 (n 8) | 64.38 +- 1.14 (n 8) |
| capillaries without a link: share by number | - | 0.04541 +- 0.029 (n 8) | 0.196 +- 0.06 (n 8) |
| capillaries without a link: share by length | - | 0.009996 +- 0.00749 (n 8) | 0.04065 +- 0.0128 (n 8) |
| lumen of the bed in the 4 mm field: mean by length (um) | - | 6.787 +- 0.376 (n 8) | 6.784 +- 0.37 (n 8) |

**lumens in space (3 mm), pieces per field**

| row | round 1's bed | first rebuild | mended |
|---|---|---|---|
| the bed: pieces whose lumen overlaps another, beyond 20 um of a shared junction | 676 (305 to 996; n 8) | 1.25 (0 to 3; n 8) | 2.375 (0 to 5; n 8) |
| the bed: of these with an axis inside the other lumen | 358.5 (186 to 531; n 8) | 0 (0 to 0; n 8) | 0 (0 to 0; n 8) |
| the bed against a drawn artery or vein: pieces (any distance) | 457.2 (247 to 655; n 8) | 0 (0 to 0; n 8) | 0 (0 to 0; n 8) |
| the bed against the superficial bed: pieces (any distance) | 86 (44 to 152; n 8) | 0 (0 to 0; n 8) | 0 (0 to 0; n 8) |
| links: pieces whose lumen overlaps another, beyond 20 um | 0 (0 to 0; n 8) | 20.38 (12 to 35; n 8) | 14.25 (6 to 25; n 8) |
| links: of these with an axis inside | 0 (0 to 0; n 8) | 2.125 (0 to 5; n 8) | 0.75 (0 to 3; n 8) |
| links against the superficial bed: pieces (any distance) | 0 (0 to 0; n 8) | 45.62 (28 to 75; n 8) | 36.12 (17 to 52; n 8) |
| links against the intermediate or the deep bed | 0 (0 to 0; n 8) | 0 (0 to 0; n 8) | 0 (0 to 0; n 8) |

### 6.2 The ladder, measured (rows of my own: `code/jw_ladder.py`, with a self-test on a ladder, a bent ladder and a tangle)


**field proper**
| row | round 1's bed | first rebuild | mended |
|---|---|---|---|
| share of the bed's length within 10 degrees of the fibre axis | 0.304 +- 0.026 | 0.845 +- 0.011 | 0.490 +- 0.028 |
| the same, within 10 degrees of the perpendicular | 0.024 +- 0.005 | 0.111 +- 0.009 | 0.029 +- 0.005 |
| share of the along length with a neighbour to its side within 80 um | 0.787 +- 0.067 | 0.755 +- 0.069 | 0.756 +- 0.071 |
| angle between a piece and its neighbour to the side, median (degrees) | 11.27 +- 0.62 | 0.34 +- 0.05 | 5.81 +- 0.71 |
| share of the along length whose neighbour runs within 3 degrees of it | 0.160 +- 0.013 | 0.973 +- 0.006 | 0.284 +- 0.035 |
| the same within 5 degrees | 0.255 +- 0.017 | 0.974 +- 0.007 | 0.449 +- 0.046 |
| the same within 10 degrees | 0.457 +- 0.018 | 0.976 +- 0.006 | 0.715 +- 0.046 |
| distance across to the neighbour, median (um) | 35.4 +- 3.7 | 43.0 +- 2.3 | 41.6 +- 2.4 |
| the same, SD over mean (an even pitch is small) | 0.490 +- 0.021 | 0.341 +- 0.019 | 0.356 +- 0.011 |
| turn of the course over 50 um, median (degrees) | 9.03 +- 0.49 | 0.38 +- 0.03 | 10.46 +- 1.60 |
| the same, 90th percentile | 30.18 +- 2.67 | 0.82 +- 0.11 | 26.45 +- 3.96 |
| pieces across the fibres (rungs): share of the bed's length | 0.112 +- 0.013 | 0.144 +- 0.011 | 0.125 +- 0.009 |
| rungs: angle to the capillary beside, median (degrees) | 55.6 +- 1.7 | 85.8 +- 0.4 | 68.8 +- 2.0 |
| rungs: share within 10 degrees of square | 0.160 +- 0.016 | 0.770 +- 0.039 | 0.276 +- 0.030 |

**where the bed is dense**
| row | round 1's bed | first rebuild | mended |
|---|---|---|---|
| share of the bed's length within 10 degrees of the fibre axis | 0.321 +- 0.039 | 0.811 +- 0.003 | 0.470 +- 0.029 |
| the same, within 10 degrees of the perpendicular | 0.024 +- 0.006 | 0.142 +- 0.007 | 0.035 +- 0.005 |
| share of the along length with a neighbour to its side within 80 um | 0.947 +- 0.015 | 0.972 +- 0.009 | 0.975 +- 0.009 |
| angle between a piece and its neighbour to the side, median (degrees) | 10.77 +- 0.83 | 0.34 +- 0.05 | 5.40 +- 0.67 |
| share of the along length whose neighbour runs within 3 degrees of it | 0.166 +- 0.014 | 0.972 +- 0.006 | 0.305 +- 0.039 |
| the same within 5 degrees | 0.267 +- 0.019 | 0.973 +- 0.006 | 0.473 +- 0.047 |
| the same within 10 degrees | 0.475 +- 0.024 | 0.977 +- 0.006 | 0.743 +- 0.043 |
| distance across to the neighbour, median (um) | 33.9 +- 3.5 | 40.7 +- 2.1 | 38.9 +- 1.8 |
| the same, SD over mean (an even pitch is small) | 0.490 +- 0.020 | 0.327 +- 0.024 | 0.345 +- 0.013 |
| turn of the course over 50 um, median (degrees) | 8.97 +- 0.59 | 0.41 +- 0.05 | 10.64 +- 1.62 |
| the same, 90th percentile | 30.16 +- 2.81 | 3.17 +- 4.53 | 27.58 +- 4.85 |
| pieces across the fibres (rungs): share of the bed's length | 0.108 +- 0.011 | 0.178 +- 0.004 | 0.153 +- 0.008 |
| rungs: angle to the capillary beside, median (degrees) | 57.3 +- 1.5 | 85.9 +- 0.4 | 68.6 +- 2.1 |
| rungs: share within 10 degrees of square | 0.167 +- 0.022 | 0.794 +- 0.042 | 0.262 +- 0.037 |

### 6.3 Judge B's rows (3 mm fields; the window of 1 x 1 mm at 2 mm nasal in the 4 mm fields)

`round 1's bed | first rebuild | mended`


**3 mm fields at the fovea {"round 1's bed": 8, 'first rebuild': 8, 'mended': 8}**

| row | round 1's bed | first rebuild | mended |
|---|---|---|---|
| nerve fibre bed, length in the ring 0.5 to 1.4 mm by calibre (mm/mm2) | 4.704 +- 2.18 (n 8) | 4.705 +- 1.6 (n 8) | 4.821 +- 1.63 (n 8) |
| superficial bed, the same | 25.55 +- 2.69 (n 8) | 25.44 +- 2.77 (n 8) | 25.44 +- 2.77 (n 8) |
| intermediate bed, the same | 26.26 +- 1.55 (n 8) | 26.26 +- 1.55 (n 8) | 26.26 +- 1.55 (n 8) |
| deep bed, the same | 23.47 +- 2.09 (n 8) | 23.47 +- 2.09 (n 8) | 23.47 +- 2.09 (n 8) |
| vessels between beds (label 4), not drawn, in the ring (mm/mm2) | 2.969 +- 0.186 (n 8) | 4.084 +- 0.427 (n 8) | 4.136 +- 0.455 (n 8) |
| blind ends of vessels not drawn, field proper | 0 +- 0 (n 8) | 0 +- 0 (n 8) | 0 +- 0 (n 8) |
| islands, certain | 0 +- 0 (n 8) | 0 +- 0 (n 8) | 0 +- 0 (n 8) |
| tips of drawn vessels with nothing at the tip, field proper | 0 +- 0 (n 8) | 0 +- 0 (n 8) | 0 +- 0 (n 8) |
| vessels on no way from an artery to a vein | 0 +- 0 (n 8) | 0 +- 0 (n 8) | 0 +- 0 (n 8) |
| their length (mm) | 0 +- 0 (n 8) | 0 +- 0 (n 8) | 0 +- 0 (n 8) |
| of it in the nerve fibre bed (mm) | 0 +- 0 (n 8) | 0 +- 0 (n 8) | 0 +- 0 (n 8) |
| parts that touch only arteries or only veins or neither, certain | 0 +- 0 (n 8) | 0 +- 0 (n 8) | 0 +- 0 (n 8) |
| superficial bed in its largest connected part | 0.9475 +- 0.0221 (n 8) | 0.9512 +- 0.0217 (n 8) | 0.9512 +- 0.0217 (n 8) |
| lumens through each other with the nerve fibre bed in the pair, per 3 mm field (crossings at one depth) | 142.4 +- 56 (n 8) | 0 +- 0 (n 8) | 0 +- 0 (n 8) |
| of these with a drawn artery or vein | 112.1 +- 44.1 (n 8) | 0 +- 0 (n 8) | 0 +- 0 (n 8) |
| with itself | 19.75 +- 9.98 (n 8) | 0 +- 0 (n 8) | 0 +- 0 (n 8) |
| with the superficial bed | 9.25 +- 4.4 (n 8) | 0 +- 0 (n 8) | 0 +- 0 (n 8) |
| with the intermediate or the deep bed | 0 +- 0 (n 8) | 0 +- 0 (n 8) | 0 +- 0 (n 8) |
| with a vessel between beds (label 4; now the links are among them) | 1.25 +- 1.39 (n 8) | 0 +- 0 (n 8) | 0 +- 0 (n 8) |
| nerve fibre bed against superficial bed: crossings en face per mm2 | 99.03 +- 44.3 (n 8) | 118.8 +- 41.5 (n 8) | 118.4 +- 40.2 (n 8) |
| of these at one depth, per mm2 | 1.028 +- 0.489 (n 8) | 0 +- 0 (n 8) | 0 +- 0 (n 8) |
| vessels between beds (label 4) against anything, lumens through each other per field | 90.62 +- 17.5 (n 8) | 89.62 +- 16.3 (n 8) | 89.38 +- 16.5 (n 8) |
| against the superficial bed | 16.75 +- 7.55 (n 8) | 16.88 +- 7.38 (n 8) | 16.75 +- 7.55 (n 8) |
| against the intermediate or the deep bed | 58.12 +- 11.4 (n 8) | 58.12 +- 11.4 (n 8) | 58.12 +- 11.4 (n 8) |
| against a drawn artery or vein | 5.25 +- 1.98 (n 8) | 5.25 +- 1.98 (n 8) | 5.25 +- 1.98 (n 8) |
| vessels not drawn through the lumen of a drawn vessel, crossings at one depth per mm2 (row 72) | 14.15 +- 4.8 (n 8) | 1.694 +- 0.593 (n 8) | 1.694 +- 0.593 (n 8) |
| same-bed crossings at one depth per field, beds 1 to 3 (row 68) | 24.25 +- 10.5 (n 8) | 4.5 +- 3.85 (n 8) | 4.5 +- 3.85 (n 8) |
| lumens side by side: the nerve fibre bed with itself (mm/mm2) | 0.1741 +- 0.0716 (n 8) | 0 +- 0 (n 8) | 0.0007 +- 0.0009 (n 8) |
| lumens side by side: any vessel not drawn with a drawn vessel (mm/mm2) | 0.4357 +- 0.145 (n 8) | 0.0167 +- 0.0076 (n 8) | 0.0167 +- 0.0076 (n 8) |
| lumens side by side: with a vessel of another label (mm/mm2) | 1.043 +- 0.158 (n 8) | 0.9632 +- 0.133 (n 8) | 0.9597 +- 0.13 (n 8) |
| lumens side by side: the superficial bed with itself (mm/mm2) | 0.1955 +- 0.0569 (n 8) | 0.1967 +- 0.0555 (n 8) | 0.1934 +- 0.0554 (n 8) |
| superficial bed, vessel between junctions in the ring: mean length (um) | 69.14 +- 4.49 (n 8) | 63.91 +- 4.43 (n 8) | 63.88 +- 4.34 (n 8) |
| superficial bed, vessels between junctions in the ring (number) | 2352 +- 421 (n 8) | 2533 +- 473 (n 8) | 2532 +- 470 (n 8) |
| nerve fibre bed, vessel between junctions in the ring: mean length (um) | 618.3 +- 20.5 (n 8) | 105.5 +- 11.8 (n 8) | 117.3 +- 12.4 (n 8) |
| nerve fibre bed, the same: length over chord en face | 1.343 +- 0.0635 (n 8) | 1.142 +- 0.0201 (n 8) | 1.17 +- 0.0335 (n 8) |
| junctions off the drawn vessels per mm2 of the ring (all) | 805.3 +- 83.8 (n 8) | 876.2 +- 102 (n 8) | 873.5 +- 101 (n 8) |
| share of junctions with four or more vessels (all, ring) | 0.0435 +- 0.0048 (n 8) | 0.0367 +- 0.0041 (n 8) | 0.0369 +- 0.0042 (n 8) |

**4 mm fields about (0.5, 0): the window at 2 mm nasal {"round 1's bed": 8, 'first rebuild': 8, 'mended': 8}**

| row | round 1's bed | first rebuild | mended |
|---|---|---|---|
| nerve fibre bed at 2 mm nasal, window 1 x 1 mm: length by calibre (mm/mm2) | 21.14 +- 6.13 (n 8) | 20.51 +- 4.6 (n 8) | 19.83 +- 4.37 (n 8) |
| the same by label | 20.87 +- 6.33 (n 8) | 20.57 +- 4.63 (n 8) | 19.86 +- 4.38 (n 8) |
| superficial bed in that window (mm/mm2) | 27.49 +- 4.11 (n 8) | 27.07 +- 4.6 (n 8) | 27.07 +- 4.6 (n 8) |
| vessels between beds (label 4), not drawn, in that window (mm/mm2) | 2.277 +- 0.258 (n 8) | 5.282 +- 0.54 (n 8) | 5.122 +- 0.324 (n 8) |
| nerve fibre bed: share of the window in closed loops, between centrelines, padded raster | 0.1493 +- 0.151 (n 8) | 0.2374 +- 0.126 (n 8) | 0.2313 +- 0.119 (n 8) |
| nerve fibre bed: loop area between centrelines, mean (um2) | 5311 +- 2.58e+03 (n 8) | 4464 +- 989 (n 8) | 6010 +- 1.2e+03 (n 8) |
| nerve fibre bed: loop area wall to wall, mean (um2) | 6961 +- 2.13e+03 (n 8) | 3450 +- 762 (n 8) | 4685 +- 995 (n 8) |
| nerve fibre bed: loop area wall to wall, median (um2) | 3208 +- 1.59e+03 (n 8) | 2077 +- 602 (n 8) | 3003 +- 649 (n 8) |
| nerve fibre bed: slivers under 100 um2 between centrelines (per mm2) | 50.75 +- 26 (n 8) | 2.75 +- 2.25 (n 8) | 19.62 +- 29.7 (n 8) |
| nerve fibre bed: loops, length over width, median | 4.848 +- 1.35 (n 8) | 3.194 +- 0.569 (n 8) | 3.887 +- 0.731 (n 8) |
| nerve fibre bed: closedness by round 1's rule, wall to wall (spec A4) | 0.099 +- 0.078 (n 8) | 0.1448 +- 0.0721 (n 8) | 0.1585 +- 0.0923 (n 8) |
| nerve fibre bed: closedness by round 1's rule, between centrelines | 0.0936 +- 0.0986 (n 8) | 0.1976 +- 0.0966 (n 8) | 0.2027 +- 0.111 (n 8) |
| nerve fibre bed: loop area by round 1's rule, wall to wall, mean (um2) | 4830 +- 1.4e+03 (n 8) | 2816 +- 556 (n 8) | 4237 +- 850 (n 8) |
| nerve fibre bed, vessel between junctions in the window: mean length (um) | 608.2 +- 33.2 (n 8) | 68.45 +- 7.85 (n 8) | 82.38 +- 8.59 (n 8) |
| nerve fibre bed, the same: length over chord en face, mean | 1.366 +- 0.0884 (n 8) | 1.071 +- 0.0501 (n 8) | 1.087 +- 0.0245 (n 8) |
| nerve fibre bed, the same: turn per 100 um (degrees) | 91.66 +- 4.23 (n 8) | 26.66 +- 6.13 (n 8) | 46.82 +- 6.82 (n 8) |
| superficial bed, vessel between junctions in the window: mean length (um) | 59.07 +- 2.33 (n 8) | 49.43 +- 1.61 (n 8) | 50.46 +- 1.5 (n 8) |
| junctions off the drawn vessels per mm2 of the window (all) | 845.1 +- 108 (n 8) | 1168 +- 184 (n 8) | 1113 +- 161 (n 8) |
| share of junctions with four or more vessels (all, window) | 0.0448 +- 0.0089 (n 8) | 0.0202 +- 0.0047 (n 8) | 0.0211 +- 0.0047 (n 8) |

### 6.4 Read

- **Amount.** In the ring 0.5 to 1.4 mm 4.84 +- 1.63 mm/mm2 (first rebuild 4.72 +- 1.60, round 1's bed 4.71 +- 2.18); by
  side: nasal 6.85, temporal 1.61, superior 5.33, inferior 5.56. In the window at 2 mm nasal 19.86 +- 4.38 mm/mm2
  (20.57 +- 4.63; 20.87 +- 6.33) against the target 21.0 +- 12 % for the mean of eight eyes (18.5 to 23.5): inside. By
  eye it runs from 14.6 to 25.8 (23.2, 25.8, 23.8, 14.6, 21.9, 15.0, 15.9, 18.8), which is the rule's spread between eyes
  and not the bed's doing: against what rule 2.2 asks eye by eye (section 6.5) the ring stands at 0.99 and the window at
  0.96 in the mean (0.80 to 1.08 and 0.81 to 1.06).
- **Lumens.** 6.77 +- 0.35 um, SD within an eye 0.87 um: the first rebuild's, unchanged.
- **Course.** A capillary's length over its chord 1.018 (first rebuild 1.000, round 1's bed 1.026); its mean angle to the
  fibre axis 10.5 degrees (0.5; 16.8); 49.0 % of the bed's length within 10 degrees of the fibre axis (84.5 %; 30.4 %) and
  2.9 % within 10 degrees of the perpendicular (11.1 %; 2.4 %). The capillaries now turn as much as round 1's did (over 50
  um 10.5 degrees at the median; 0.4; 9.0), but in step: 72 % of the length has its neighbour to the side within 10
  degrees of its own direction (98 %; 46 %). Real radial peripapillary capillaries are described as long and straight;
  nobody in this round has a measured target for how much they bend, so I can say that the ruler is gone and cannot say
  that 10 degrees is right.
- **Joins and links.** 3.14 joins per mm of capillary (4.18; 1.83), at 68.9 degrees to the fibre axis (82.0; 64.5); 28 %
  of the rungs within 10 degrees of square to the capillary beside them (77 %; 16 %). Links 60.1 per mm2 and 10.9 per mm
  of capillary (61.2 and 11.3; none): not moved, as the builder says. Capillaries without any link 9.8 % by number
  (3.4 %), because an end at a capillary of higher priority now takes a join.
- **The pitch.** Distance across to the neighbour 41.6 um at the median, SD over mean 0.356 (first rebuild 43.0 and 0.341;
  round 1's bed 35.4 and 0.490). **The even pitch of the first rebuild is the mended bed's too.** This is the part of
  fault 3 that the picture still shows (section 9).
- **Ends.** 46.1 ends of parts per mm2 (46.9; 18.9); 26.8 % of them nearer than 8 um to the wall of a drawn vessel of the
  layer (26.8 %; 3.0 %), 13.9 % in the band 3 to 6 um from it (13.5 %; 0.1 %): not moved, as the builder says.
- **How closed, how large the loops.** Closedness wall to wall 0.159 +- 0.092 (0.145 +- 0.072; 0.099 +- 0.078) where A4
  of the specification asks at least 0.60: far, as before. Loop area wall to wall 4,685 +- 995 um2 (3,450 +- 762; 6,961 +-
  2,130) against 4,940 +- 25 % (3,705 to 6,175): inside now; between centrelines 6,010 +- 1,200 um2 (4,464; 5,311).
  Length over chord between junctions 1.087 +- 0.025 (1.071; 1.366) where A7 asks at least 1.10: three eyes of eight reach
  it.
- **A row that looks worse and is not.** Judge B's slivers under 100 um2 between centrelines: 19.6 +- 29.7 per mm2 (2.8;
  50.8), in eye 6001 92. I found judge B's 92 again with judge B's raster (0.5 um) and every one is a single enclosed pixel of 0.25
  um2 at a sharp corner that a shifted landing of a join makes (`code/jw_faces2.py`). The bed does not cross itself en
  face more than before (6 pairs per mm2 in that window against 12 in the first rebuild and 122 in round 1's bed, all 13
  um or more apart in depth; `code/jw_slivers.py`), and 2.1 % of its length lies within 6 um en face of a capillary of
  another sheet (2.5 %; `code/jw_stack.py`). No loop of the network is that small.
- **Lumens in space** (`jm_through.py`): the bed against a drawn artery or vein 0 pieces, against the superficial bed 0
  pieces in all eight fields (round 1's bed 457 and 86); pieces of the bed whose lumen overlaps any other lumen beyond 20
  um of a junction they share 2.4 per field (0 to 5; first rebuild 1.25; round 1's bed 676), none with an axis inside
  another lumen. Links that lean
  into another lumen beyond 20 um: 14.3 per field (6 to 25; first rebuild 20.4), 0.75 with an axis inside (2.1). In the 6
  mm field of eye 6005 the bed against itself: 53 pieces with overlap, 4 with an axis inside; 32 pairs by a second count
  (`code/jw_bedbed.py`), mostly a join that leaves or reaches a capillary at 34 to 43 degrees: joins are tested against
  capillaries and against joins they cross, not against joins beside them.

### 6.5 The amount eye by eye, the judging eyes among them (what stands over what rule 2.2 asks)

`code/jc_judging.py`: `jm_bed.py` on my builds over `jm_expect.py` (the first judge's writing of rules 2.1 and 2.2 with the
prototype's layer model; nothing built).

| eye | density; layer scale | zone area mm2 | ring 0.5 to 1.4: stands / asked = ratio | nasal | temporal | inner ring 0.75 to 1.00 | window at 2 mm nasal | made over asked (record) | nearest piece mm |
|---|---|---|---|---|---|---|---|---|---|
| 6001 | 1.159 ; 1.105 | 0.291 | 7.73 / 7.55 = 1.02 | 8.94 / 9.32 = 0.96 | 3.41 / 3.21 = 1.06 | 4.63 / 4.30 = 1.08 | 23.17 / 26.13 = 0.89 | 0.883 | 0.733 |
| 6002 | 1.075 ; 1.221 | 0.421 | 5.30 / 5.35 = 0.99 | 6.93 / 7.36 = 0.94 | 3.17 / 2.86 = 1.11 | 1.27 / 1.13 = 1.12 | 25.83 / 25.68 = 1.01 | 0.905 | 0.842 |
| 6003 | 1.046 ; 0.998 | 0.371 | 4.72 / 4.35 = 1.08 | 7.04 / 6.36 = 1.11 | 1.62 / 1.41 = 1.14 | 1.44 / 1.07 = 1.35 | 23.77 / 22.41 = 1.06 | 1.005 | 0.779 |
| 6004 | 0.967 ; 0.975 | 0.230 | 2.88 / 2.79 = 1.03 | 4.99 / 5.33 = 0.93 | 0.00 / 0.02 = 0.00 | 1.17 / 0.75 = 1.56 | 14.57 / 15.32 = 0.95 | 0.969 | 0.813 |
| 6005 | 0.968 ; 1.059 | 0.248 | 4.93 / 6.15 = 0.80 | 8.13 / 8.29 = 0.98 | 1.89 / 2.23 = 0.85 | 3.13 / 3.48 = 0.90 | 21.87 / 21.65 = 1.01 | 0.833 | 0.676 |
| 6006 | 0.852 ; 1.051 | 0.190 | 5.23 / 5.33 = 0.98 | 7.35 / 7.12 = 1.03 | 1.16 / 1.54 = 0.76 | 3.23 / 3.01 = 1.07 | 15.01 / 18.53 = 0.81 | 0.940 | 0.731 |
| 6007 | 0.895 ; 1.095 | 0.176 | 5.45 / 5.16 = 1.05 | 7.98 / 7.29 = 1.09 | 1.33 / 1.35 = 0.98 | 2.61 / 3.15 = 0.83 | 15.89 / 17.06 = 0.93 | 0.877 | 0.646 |
| 6008 | 1.054 ; 0.944 | 0.312 | 2.46 / 2.64 = 0.93 | 3.44 / 3.89 = 0.88 | 0.33 / 0.12 = 2.65 | 0.35 / 0.30 = 1.15 | 18.76 / 18.05 = 1.04 | 0.935 | 0.837 |
| 6101 | 0.923 ; 1.221 | 0.236 | 3.98 / 5.16 = 0.77 | 4.63 / 7.17 = 0.65 | 1.51 / 1.54 = 0.99 | 2.24 / 2.74 = 0.82 | - | 0.813 | - |
| 6102 | 0.973 ; 0.925 | 0.070 | 3.61 / 3.76 = 0.96 | 5.33 / 5.62 = 0.95 | 0.14 / 0.18 = 0.75 | 2.77 / 1.91 = 1.45 | - | 0.951 | - |
| 6103 | 0.935 ; 1.021 | 0.354 | 3.53 / 3.99 = 0.88 | 5.70 / 5.10 = 1.12 | 1.17 / 0.97 = 1.21 | 1.07 / 1.42 = 0.75 | 18.63 / 18.19 = 1.02 | 0.904 | - |
| 6104 | 0.992 ; 0.819 | 0.440 | 1.14 / 1.37 = 0.83 | 1.41 / 1.90 = 0.74 | 0.00 / 0.00 = 0.00 | 0.02 / 0.02 = 1.39 | 12.98 / 14.11 = 0.92 | 0.942 | - |
| 6701 | 0.994 ; 0.912 | 0.228 | 2.47 / 2.22 = 1.11 | 4.37 / 3.70 = 1.18 | 0.00 / 0.00 = 0.00 | 0.34 / 0.12 = 2.93 | - | 0.977 | - |
| 6702 | 0.956 ; 0.895 | 0.103 | 2.15 / 2.66 = 0.81 | 3.30 / 4.00 = 0.83 | 0.41 / 0.25 = 1.68 | 0.64 / 0.62 = 1.03 | - | 0.859 | - |
| 6801 | 0.985 ; 1.001 | 0.309 | 5.39 / 5.08 = 1.06 | 7.42 / 6.96 = 1.07 | 0.71 / 1.33 = 0.53 | 1.62 / 1.77 = 0.91 | 21.72 / 21.78 = 1.00 | 0.958 | - |
| 6802 | 0.982 ; 0.953 | 0.221 | 2.44 / 2.65 = 0.92 | 3.69 / 3.41 = 1.08 | 0.00 / 0.08 = 0.00 | 0.96 / 0.71 = 1.34 | 14.88 / 14.93 = 1.00 | 0.994 | - |
| 6803 | 0.949 ; 1.054 | 0.167 | 5.99 / 6.71 = 0.89 | 9.23 / 8.92 = 1.04 | 2.05 / 2.71 = 0.76 | 3.78 / 4.27 = 0.88 | 20.47 / 21.26 = 0.96 | 0.935 | - |
| 6804 | 0.969 ; 0.998 | 0.234 | 3.13 / 3.66 = 0.86 | 5.20 / 5.15 = 1.01 | 0.87 / 1.04 = 0.83 | 1.48 / 1.07 = 1.38 | 21.80 / 18.46 = 1.18 | 0.901 | - |

**development eyes**, what stands over what is asked, mean (least to most; eyes): ring 0.5 to 1.4 mm 0.99 (0.80 to 1.08; 8), standing 4.84 +- 1.63 mm/mm2; nasal 0.99 (0.88 to 1.11; 8), standing 6.85 +- 1.80 mm/mm2; temporal 1.07 (0.00 to 2.65; 8), standing 1.61 +- 1.21 mm/mm2; ring 0.75 to 1.00 mm 1.13 (0.83 to 1.56; 8), standing 2.23 +- 1.41 mm/mm2; window at 2 mm nasal 0.96 (0.81 to 1.06; 8), standing 19.86 +- 4.38 mm/mm2.

**judging eyes**, what stands over what is asked, mean (least to most; eyes): ring 0.5 to 1.4 mm 0.91 (0.77 to 1.11; 10), standing 3.38 +- 1.47 mm/mm2; nasal 0.97 (0.65 to 1.18; 10), standing 5.03 +- 2.17 mm/mm2; temporal 0.67 (0.00 to 1.68; 10), standing 0.69 +- 0.71 mm/mm2; ring 0.75 to 1.00 mm 1.29 (0.75 to 2.93; 10), standing 1.49 +- 1.16 mm/mm2; window at 2 mm nasal 1.01 (0.92 to 1.18; 6), standing 18.41 +- 3.71 mm/mm2.

## 7. The nerve head

Disc fields (4.5 mm about the centre of the nerve head) of the development eyes 6001 to 6004, whose delivered bytes my
builds have, and of the four judging eyes 6801 to 6804, which nobody had built there. The first judge's `jm_head.py`
(the bed against rule 2.2 in bands about the head, the spacing of the capillaries on four circles beyond the margin, the
tips), judge B's rows, my count, `jm_through.py` for lumens in space, and two scripts of mine for what is new on the
head: `code/jw_ties.py` (what the ties hang on) and `code/jw_tips.py` (where the bare tips lie).

| eye | bed on the head (rule) | over the rule: head; 0-0.25; 0.25-0.75; 0.75-1.25 mm beyond | not made on the head | spacing um (4 circles) | bare tips B (in the cup / on the ring) | on no way B / mine | pieces of the bed in a drawn lumen | ties: number; mm; over the bed on the head | ties on a drawn vessel wider than 30 / 60 / 100 um | largest star; roots with 3+ |
|---|---|---|---|---|---|---|---|---|---|---|
| 6001 | 31.2 (35.2) | 0.89; 0.79; 0.87; 0.93 | 7.0 % | 43.3, 39.3, 36.0, 38.3 | 12 (10 / 2) | 0 / 0 | 0 + 0 | 491 ; 28.3 ; 0.47 | 0.40 / 0.27 / 0.09 | 7 ; 15 |
| 6002 | 30.1 (35.1) | 0.86; 0.98; 0.89; 0.90 | 7.7 % | 32.9, 38.4, 39.2, 37.7 | 15 (10 / 5) | 0 / 0 | 0 + 0 | 584 ; 32.1 ; 0.41 | 0.36 / 0.16 / 0.08 | 5 ; 22 |
| 6003 | 27.9 (33.8) | 0.82; 0.93; 0.92; 0.96 | 6.5 % | 36.4, 39.0, 35.3, 37.6 | 17 (14 / 3) | 0 / 0 | 0 + 0 | 551 ; 32.5 ; 0.54 | 0.32 / 0.20 / 0.10 | 10 ; 22 |
| 6004 | 24.1 (29.6) | 0.81; 0.89; 0.95; 0.89 | 9.2 % | 40.2, 42.4, 44.0, 49.2 | 15 (11 / 4) | 0 / 0 | 0 + 0 | 468 ; 27.0 ; 0.49 | 0.28 / 0.18 / 0.07 | 7 ; 21 |
| 6801 | 29.5 (31.2) | 0.95; 0.91; 0.87; 0.87 | 7.2 % | 40.7, 44.0, 44.9, 46.9 | 11 (8 / 3) | 0 / 0 | 0 + 0 | 594 ; 37.1 ; 0.50 | 0.28 / 0.19 / 0.06 | 7 ; 30 |
| 6802 | 21.5 (28.0) | 0.77; 0.76; 0.73; 0.77 | 7.7 % | 48.6, 54.1, 58.5, 62.0 | 23 (19 / 4) | 0 / 0 | 0 + 0 | 500 ; 26.3 ; 0.49 | 0.33 / 0.23 / 0.07 | 5 ; 21 |
| 6803 | 23.3 (27.8) | 0.84; 0.85; 0.80; 0.87 | 6.4 % | 52.2, 57.9, 51.4, 48.1 | 17 (11 / 6) | 0 / 0 | 1 + 0 | 391 ; 23.0 ; 0.43 | 0.44 / 0.27 / 0.09 | 5 ; 9 |
| 6804 | 22.4 (28.7) | 0.78; 0.80; 0.86; 0.86 | 9.2 % | 49.8, 47.1, 48.2, 48.0 | 19 (13 / 6) | 0 / 0 | 0 + 0 | 502 ; 30.1 ; 0.48 | 0.36 / 0.24 / 0.07 | 4 ; 19 |

Columns: the bed on the head in mm/mm2 with what rule 2.2 asks in brackets; what stands over the rule on the head (0.55
to 1.0 disc radii) and in three bands beyond the margin; the share of the bed on the head that lies on no ear and is not
made (the bed's own record); the spacing on four circles; tips of drawn vessels with nothing at them in the field proper,
with how many of them lie inside 0.55 disc radii (about the cup, whose radius is 0.46 to 0.66 of the disc's) and how many
on the ring out to the margin; vessels on no way by judge B's rows and by my count; pieces of the bed and of links inside
a drawn lumen in space; the ties.

**The three things the first judge named, on the development eyes** (the builder's numbers are mine to the digit):

| | first rebuild (the first judge) | mended, eyes 6001 to 6004 | mended, judging eyes 6801 to 6804 |
|---|---|---|---|
| share of the bed on the head lost (removed then; on no ear and not made now) | 40.7, 48.1, 48.8, 53.5 % | 7.00, 7.70, 6.45, 9.17 % | 7.22, 7.74, 6.45, 9.17 % |
| bed on the head (mm/mm2); over rule 2.2 | 21.2, 17.8, 15.9, 13.1; 0.60, 0.51, 0.47, 0.44 | 31.2, 30.1, 27.9, 24.1; 0.89, 0.86, 0.82, 0.81 | 29.5, 21.5, 23.3, 22.4; 0.95, 0.77, 0.84, 0.78 |
| tips of drawn vessels with nothing at them | 28, 30, 30, 30 | 12, 15, 17, 15 | 11, 23, 17, 19 |
| pieces of the bed inside a drawn lumen in space | 44, 47, 47, 30 | 0, 0, 0, 0 | 0, 0, 1, 0 |
| vessels on no way (judge B's rows) | 0, an island, 34 vessels, 0 | 0, 0, 0, 0 | 0, 0, 0, 0 |

(The shares of the two groups of eyes in the first row are different lengths that round alike; I looked, because it
looked like a copying mistake: eye 6002 loses 4.70 of 61.03 mm, eye 6802 3.67 of 47.44 mm.)

**The first rebuild on two of the judging eyes, built here for this comparison** (the first judge's copy of the first
rebuild's prototype, `build/nfl1`; disc fields of eyes 6802 and 6803):

| eye | | bed on the head (mm/mm2); over the rule | share lost on the head | over the rule in the three bands beyond the margin | spacing on the four circles (um) | bare tips | on no way, field proper (judge B's rows) |
|---|---|---|---|---|---|---|---|
| 6802 | first rebuild | 9.0; 0.32 | 63.6 % removed | 0.72, 0.79, 0.86 | 48.9, 52.6, 56.4, 58.5 | 43 | 14 vessels, 1.57 mm (1.22 mm of the bed) |
| 6802 | mended | 21.5; 0.77 | 7.7 % not made | 0.76, 0.73, 0.77 | 48.6, 54.1, 58.5, 62.0 | 23 | 0 |
| 6803 | first rebuild | 14.3; 0.52 | 46.1 % removed | 0.83, 0.87, 0.95 | 50.6, 50.9, 48.7, 47.2 | 29 | 0 |
| 6803 | mended | 23.3; 0.84 | 6.4 % not made | 0.85, 0.80, 0.87 | 52.2, 57.9, 51.4, 48.1 | 17 | 0 |

So the mending holds on eyes it was not shaped on: on the head the bed more than doubles in one eye and gains two thirds
in the other, the tips nearly halve, and the 1.57 mm on no way of eye 6802 are gone. Beyond the margin the mended bed
stands a little LOWER than the first rebuild did (the outer two bands 0.73 to 0.87 of the rule against 0.79 to 0.95):
that is what the ears cost where the first rebuild's removal took little.

**Read.**

1. **The removal is gone and the bed stands on the head**: 24 to 31 mm/mm2 where the first rebuild left 13 to 21, in
   the judging eyes 21.5 to 29.5. No piece of the bed lies in a drawn lumen (one piece of eye 6803 overlaps a drawn artery
   by 0.13 um: the rule keeps the AXIS of a capillary 4 um from a drawn wall, and the widest capillary there has a radius
   of 4.99 um). Nothing on the head lies on no way. These hold on eyes the builder did not build.
2. **The amount is 0.77 to 0.95 of the rule on the head and 0.73 to 0.98 beyond it, and lower in the judging eyes**:
   their disc fields make 0.901, 0.794, 0.852 and 0.845 of what is asked in what they save (development eyes 0.885,
   0.889, 0.911, 0.887); eye 6802 has 25.4 % of the bed that stands before the ears on no ear.
3. **The spacing of the capillaries beyond the margin is outside the published range in all four judging eyes**: 40.7
   to 46.9, 48.6 to 62.0, 48.1 to 57.9 and 47.1 to 49.8 um on the four circles, where Yu and others (2015) have 30 to 42
   um (in eye 6802 from 33 to 91 um by sector). In the development eyes it is 32.9 to 43.3 um in three (one circle of eye 6001 at 43.3) and 40.2 to
   49.2 in the fourth; the builder gives these numbers as they are. The three eyes that hold have density
   traits of 1.05 to 1.16 and are asked 34 to 35 mm/mm2 on the head; the judging eyes have 0.95 to 0.99 and are asked 28
   to 31. So the published spacing is met where the eye is denser than the mean eye, and the four eyes of mean density
   lie up to 20 um above its upper end. That is rule 2.2 and its density trait more than this bed: the first rebuild has 47 to 59 um
   on the same circles of eyes 6802 and 6803 (table above). But "beyond the margin it has the published spacing", which
   the first judge counted as repaired on three development eyes, is not a finding that holds for an eye of mean density,
   with either bed.
4. **Tips: 11 to 23 are left bare, three quarters of them inside the cup.** Of 129 bare tips in the eight fields 96 lie
   inside 0.55 disc radii, where rule 2.2 puts no bed and where this bed can tie nothing; 33 lie on the ring out to the
   margin (2 to 6 per eye), where the rule "a tip takes the nearest free point that stands" found no point in reach or a
   lumen in the way. None is wider than 40 um; in the two eyes where I listed them (6002, 6003) they are twigs of 7.8 to 10.2 um. The target "no tip of a drawn vessel ends with nothing" cannot
   be met by the bed of the nerve fibre layer on a field that holds a cup; it needs a rule for the cup that is not this
   stage's. The 2 to 6 on the ring are this bed's.
5. **The ties are what is new on the head, and they are its tell.** The builder says so ("461 to 572 straight
   ties per head, 22 to 27 mm of them, some in stars about the end of one drawn twig", from a drawing); what the summary
   does not have is what they hang on, how wide they are and what the solve makes of them. By my count, which takes a
   tie from the node of the drawn vessel and so includes the part inside that vessel's lumen: 391 to 594 ties per disc
   field, 23 to 37 mm: for
   every millimetre of bed on the head 0.41 to 0.54 mm of tie. Every one is ruler-straight (length over chord 1.000 in
   all 4,081), 44 to 52 um long at the median and up to 180 um; its lumen is 8.2 to 9.1 um where the capillaries of the
   bed have 6.3 to 7.0. Arterial and venous ties are equal in number, as the rule of the two ends of a stretch makes
   them. What they hang on: the nearest end of ANY drawn piece of the kind within 0.18 mm. The drawn vessel at the root
   is 12 to 17 um wide at the median, but 28 to 44 % of the ties hang on a drawn vessel wider than 30 um, 16 to 27 % on
   one wider than 60 um, and 6 to 10 % on one wider than 100 um: the central trunks. 1.2 to 16.7 % of the ties are WIDER
   than the drawn vessel they leave (in the development eyes 9 to 17 %). 9 to 30 roots per head carry three ties or more
   (8 to 20 % of the ties), the largest star has 4 to 10. In a drawing of the graph (section 9) they read as fans of
   straight spokes. A capillary bed whose every stretch on the head is fed by a straight vessel from the nearest drawn
   wall, trunk or twig, is not what the specification's 5.2 describes (feeding and draining twigs of the pathways,
   `feeding` and `draining` of the request, which this generator does not read), and nothing in the round has rendered
   it.

**The head leans on the thinnest drawn twigs** (a PROBE, no model: eye 6002's disc field on a drawn table without its
terminal twigs under 12 um): nothing on no way and no blind end, but the bed on the head falls from 30.1 to 25.3 mm/mm2
(0.86 to 0.72 of the rule), 500 ties instead of 584, 60 % of them on a drawn vessel wider than 30 um (36 %) and 11 %
on one wider than 100 um (8 %), none wider than its root (16 %); beyond the margin the bed is what it was (0.99, 0.92,
0.90 of the rule) with the same spacing (32.5 to 38.4 um). A drawn table with other twigs gives another head.

## 8. The amended text against the code, item by item

Read whole: `build/spec_3_6_amended.md` (544 lines) and `proto/nfl.py` (1,760 lines; md5 51768745..., the one the text
names), `PARAMS["nfl"]` in `proto/beds.py`, `proto/hashing.py`, the call in `proto/field.py`, and the two functions of the
pattern that decide what the bed's rule can promise (`wire.prune_dead`, `assemble.tables`). Every number of the text is the
number in `beds.py`: of the 56 entries of `PARAMS["nfl"]`, 54 are named in the text with the value in force (held one by
one by a script; none differs), and two (`ear_first`, `wall_end_back`) belong to switches that are off.

**Would a builder with the text alone arrive at these networks? In substance yes, byte for byte no.** The rule that the
text describes is the rule the code works: I found no step of the code that the text leaves out and no step of the text
that the code does not do. But two statements of the text are not what the code does, and seven things that decide bytes
are not said. Each is small; together they mean that a port made from the text will not pass a reference test against
these networks until the text is completed from the code.

| # | item of the text | the text says | the code does | which one the networks follow | what it changes |
|---|---|---|---|---|---|
| T1 | 1.2, 1.3, 1.5c: priority | "its priority is the 64-bit number hash_u64(...)"; "the one of higher priority" | the LARGER number is the higher priority (`no_two_side_by_side`: `priority[a] > priority[b]`; `_near_a_higher_capillary`: the piece of the smaller number goes) | the code | not said in the text. The other reading gives another bed altogether |
| T2 | 1.8, item 5: a join that a tie would pass | "as in 1.7, item 4, with the lumen of the tie taken as 1.35 w": axes nearer than 2.35 w + g | axes nearer than 2 w + g (`lay`, the two lines after "a join that a tie would pass is not made": `2 * widest + gap`); the tie is taken 1.35 w wide only against links and against vessels of other beds | the code | TEXT AND CODE DIFFER. Built as the text has it (a PROBE, section 8.1): the head changes |
| T3 | 1.10, item 3: a node on several new ears of one saying | "an ear that hangs on no other bed first, then the least debt, then the least witness length" | one number orders the ears: 8 for "hangs on another bed" + the debt + a thousandth of the witness length (`_ears`: `rank = np.where(on_bed, 8.0, 0.0) + owe + 1e-3 * wit`). An ear with a debt larger by less than a thousandth of the difference of the witness lengths comes first | the code | TEXT AND CODE DIFFER in a corner. Built as the text has it (a PROBE, section 8.1) |
| T4 | 1.8, last paragraph; 1.11: how a tie is laid | "in pieces of at most 10 um, the depth changing last" | `straight(..., depth_last=True)`: the number of pieces is ceil(straight length in space / 10 um - 1e-9), the inner points lie evenly along the line in the plane, and the depth stays at the root's depth and goes to the place's depth over the last min(length in the plane, max(20 um, 2 x the difference of depth)) of the way, by a smoothstep | the code | not said. The inner points of every tie, and so the tests of every tie against lumens, cannot be built from the text |
| T5 | 1.12: the name of a piece, "n its number along the join, link or tie" | no start, no direction | n counts from 0; a join and a link from the bed's own point (origin, link point), a tie and the tie of a tip from the node of the DRAWN vessel, although the tie is named by the point it ends on | the code | not said. Another count gives another lumen to every join, link and tie |
| T6 | 1.12: "the normal quantile of the mixed least name" | "mixed" | `H.normal(H.mix(least name))`: the finaliser of splitmix64 applied once more to the least of the 64-bit names, then the quantile of the upper 53 bits clipped to (2^-53, 1 - 2^-53) | the code | to be said with 6.1; "mixed" alone is not a function |
| T7 | 1.5b: a vessel of another bed "as those are written ... a piece of the pattern that is written with a swing counts 0.16 of its length wider" | which pieces | a piece of the superficial bed or between beds LONGER THAN 12.5 um (the pattern's `piece`), which `assemble.courses` cuts: its radius is taken 0.16 x its length in the plane wider and it is cut into parts of at most 12.5 um for the test (`standing_interface`) | the code | not said which pieces |
| T8 | 1.9, 1.10: places of nodes of other beds | "each with its place as written (with the waviness)" for the landing; "the cell of 1 um of the foot" for the hashed number of a foot | the landing is sought and the link laid at the WRITTEN place (with the waviness); the hashed number of a foot (1.10) and the distance of a node from the junctions of its vessel (1.9, `link_keep`) are taken at the place of the node in the graph, WITHOUT the waviness | the code | not said. It decides ties between feet only where two ways are equal to a picometre, and landings within nanometres of 15 um from a junction: rare, but bytes |
| T9 | 1.11: what a free point is, and what is in the way of the tie of a tip | "neither a link point, nor the origin or landing of a join, nor the place of a tie that was made"; "no capillary of the bed ... no link that was made, no tie of a place"; "a tie that would pass a join is not laid" | a point is in use when it is a link point or the origin of a join WHETHER OR NOT a link or a join was found or made there, or the landing of a join LAID BEFORE THE EARS; in the way are all capillary pieces laid before the ears (made or not), all ties of places laid (made or not), the links that were made, and all joins laid before the ears (`lay`: `in_use`, `own_cap`, `tie_lumens`, `own`) | the code | the text says "made" for links only and leaves the rest open; the natural reading (what stands) gives other ties of tips |
| T10 | 1.5: "every other end is where the capillary or its sheet ends" | - | an end beside a part that was too short (1.5d) is such an end too: it is neither a wall end nor a gap end and takes a link | the code | wording; the behaviour follows from the definitions |
| T11 | 1.8, item 2: the place without a pair | "inner when ... the next point of the part is no nearer to the centre" | for the first place of a stretch "no nearer" (>=), for the last place "farther" (>) | the code | equal distances only: no network I built can tell |
| T12 | 1.8, item 3: "1.5 r_root + 20 um" | the radius of the root | the radius of the first drawn piece (the a ends before the b ends, in the order of the pieces) that has the node; at a branching of the drawn vessel that is not the widest | the code | not said |
| T13 | section 4, need 1 against 1.10 | section 4: "per piece of `pieces` one truth value (`on_a_way`)", `pieces` being the superficial bed | 1.10 and the code: EVERY piece that is not drawn and was left standing on no way, of any bed and between beds, is a piece of the graph of the ears (`left_standing`), and a node is a foot where any vessel on a way stands at it | the code, and section 1.10 of the text | the interface as section 4 words it cannot feed 1.10 |

Said in the text and the same in the code, checked line by line (no difference found): 1.1 (sheets, the amount asked, the
depth with its blend and limits, the fibre axis: `Model`); 1.2 (lattice, jitter, the keeping draw, length, gap, priority;
streams 51040 to 51043: `starting_places`); 1.3 (the clash rule, three passes, the padded box of 2.1 mm: `no_two_side_by_side`,
`lay`); 1.4 (tracing, the wander: `H.Noise` with 24 waves, components (0, k, 0..2), moved to the left of the axis before
every test); 1.5a to d (`Walls.hit` with both tests, `Lumens.hit`, `_near_a_higher_capillary` among the pieces that clear a
and b, `_without_short_runs`); 1.6 (link points every 30 half steps, join steps every 7 steps from a hashed first, origins,
reserved points); 1.7, items 1 to 7 (the 40 nearest points of the sheet, the hashed shift of 0 to 4 points to a hashed
side, the reserved landing, the three tests, the rule of 40 um in the order of the names, one join per landing, crossing
joins in one step); 1.8, items 1 to 4 (places, pairs, the search among 48 ends, which root is taken); 1.9, items 1 to 3
(12 landings tried, touching links in one step, a link through a join); 1.10 (the graph, the feet with their kinds and
hashed numbers, the weights, items 1 and 2 with witness length and debt); 1.11 (the order of the tips, 16 points tried,
the debt of a point, one tip per point); 1.12 (roles, beds, kinds, lumens of capillaries, joins, links and ties, no
waviness); 1.13 (the record and the check).

**The order of 1.0** is the order of `lay`. **"No later step changes an earlier one except where the text says 'is not
made'"** holds in the code.

**What the text does not say about the pattern, and has to** (found reading `assemble.py`, which is the pattern's and was not
changed in this stage): when the tables are written, every vessel that is not drawn and ends blind is peeled back to its
junction, over the whole built box and without a bound (`assemble.tables`, "no vessel of a bed ends blind"). So (a) "0
blind ends" is true of every network of this prototype whatever the bed does, and is no merit of the ears by itself (the
ears' merit is that nothing of the bed is ON NO WAY, which the peel would not mend: a dead loop has no blind end); (b) the
"later step of the pattern" that takes out the 15 pieces of eye 6005 is this peel; (c) the pattern has an unbounded step
after the bed, which the reach of section 3 of the text does not count (it removes only what hangs on one node, and no
build showed it reach what is saved; but it is there).

**The check of 1.13 is weaker than its name.** `_check_ways` ties every node of the field at which a vessel on a way stands
to BOTH the arterial and the venous side. A part of the bed that hangs on the superficial bed by two links is therefore
"on a way" by the check wherever the two links land, also on one vessel; it can only find a part that hangs by ONE foot.
That is the rule of the round (an ear between two different nodes of what lies on a way lies on a way), so the check is
not wrong; but "0 pieces off a way in every build" is a statement about the bed's own graph, and the statement about the
whole network is the judges' row and mine (section 3), which read the tables.

### 8.1 The two differences, built as the text has them (a PROBE, no model)

`build/probe_text/proto`: the builder's prototype with three lines of `nfl.py` changed (the diff is in the log at 06:40):
the lumen of a tie against a join 1.35 w as in 1.8, item 5, and the ears through a node ordered strictly as 1.10, item 3
says.

| field | both statements as the text has them (`build/probe_text`) | only the order of the ears as the text has it (`build/probe_text3`) |
|---|---|---|
| eye 6001, 3 mm at the fovea | the delivered bytes | - |
| eye 6002, 3 mm at the fovea | the delivered bytes | - |
| eye 6005, 6 mm at the fovea | - | the delivered bytes |
| eye 6001, disc field | NOT the delivered bytes: 67 pieces of the bed (0.62 mm) are only in the delivered network; 120 pieces of the bed and 41 of ties carry another lumen; 38 pieces of venous ties are only in the delivered one | the delivered bytes |
| eye 6002, disc field | NOT the delivered bytes: 139 pieces of the bed (1.30 mm) only delivered, 15 (0.16 mm) only as the text; 147 pieces of the bed and 60 of ties with another lumen; 29 pieces of ties and 6 of links only delivered | the delivered bytes |

So: **T2 acts and T3 does not, in what I built.** With the tie taken 1.35 w wide against a join, as 1.8 item 5 words
it, more joins on the head are "passed by a tie" and not made, the ears that ran over them fall away, and the lumens of
the vessels they belonged to change with their least name. It touches the nerve head only: a macular field has no tie.
The order of the ears through a node (T3) changed no byte in three fields, a disc field among them; the text and the
code differ there in a corner that these eyes do not reach. Both lines of the text have to be made the code's all the
same: a reference test of the port on a disc field fails with T2 as written, and T3 is a difference waiting for its
eye.

### 8.2 The interface against section 3.6 of specification version 3

**Can the generator be called through `NerveFibreRequest` as that text has it? No.** The builder says so ("the
mapping onto the two classes was not built"), and the builder's list of what is missing is right as far as it goes. Read against
the code, this is the whole list; the entries marked NEW are not in section 4 of the amended text.

*When it is called.* 3.6 calls a generator "at step 8 of 3.0: after the three beds and the vessels between them stand,
before the removal of dead branches". This generator has to run AFTER the removal of dead branches of the other beds and
AFTER the ties of their bare terminals (`field.py`: after `wire.prune_dead` and `wire.tie_bare_tips`), for three readings:
which vessels lie on a way (a foot is a landing on such a vessel), which pieces were left standing on no way (the graph
of the ears), and at which tips of drawn vessels something stands already (1.11). Items 5 and 6 of "what every generator
has to keep" then fall away or change: the bed takes none of the waviness and is written where it stands (item 5 gives a
generator's nodes the share 0.35 and a smooth curve; with either the 4 um to a drawn wall and the 1 um between lumens that
the generator tested are no longer true), and no piece of it can be a blind end or go at step 14 (item 6).

*What the request lacks* (each is read from the graph of the field in the prototype: `net.links`, `net.x/y/z`, `net.warp`,
`net.left_on_no_way`, the argument `tip_node`; I listed every reading of `net` in `nfl.py`: these and no other):

1. For every piece that is not drawn: whether its removal left it standing on no way. NEW in its extent: of ALL beds and
   of the vessels between beds, with the two nodes of each such piece and their places, not of the superficial `pieces`
   alone (T13). And for every node of the graph: whether a vessel that is not drawn and lies on a way stands at it.
2. The pieces of the vessels between beds (their two nodes, lumen radius), and the lumen radius of every piece of the
   superficial bed; `pieces` has a, b and a name of the superficial bed only. Without the pieces between beds a link can
   land on a node from which a vessel dives (the code lets a link land only where two plain capillaries of the superficial
   bed meet AND NOTHING ELSE: `degree == 2` over every piece of the field).
3. Where the nodes of the other beds are written: their places with the waviness, or the waviness field and each node's
   share of it. NEW: in the prototype the bed makes that field itself with `tissue.Noise(seed, stream "warp")`, which
   seeds a generator of numpy with (seed, stream): the one place where the module makes a generator with a state. It is
   the pattern's field, the same in every box, and no choice of the bed is drawn from it; in the package it is
   `tissue.noise`, a hash. The port must hand the places, not let the bed make them again.
4. For the drawn vessels: NEW: the node of the graph at each end of every drawn piece (`Drawn` has "place, depth, radius,
   type, row"; a tie is returned as "own node, node of the graph", so the generator must be given that node); whether the
   vessel ends at that end; whether something that is not drawn stands there.
5. Drawn pieces farther out than the pattern hands them where a field holds the nerve head (section 4.3: 1.38 mm
   against 1.25 mm).
6. NEW: the saved square, for the record only (`save_box`); and the key of the eye AND its seed (the seed only for the
   field of item 3).

*What it does not read:* `plan` (no pathway, no kind or unit of a pathway, no flow, no pressure), `feeding`, `draining`,
and `lean` of `nodes` (read only by the switch `link_sides`, which is off). So the two tables of pathway twigs that 3.6
gives a generator for the nerve head are not used: the root of a tie is the nearest end of ANY drawn piece of the kind
within 0.18 mm, a trunk included (section 7 has what that does on the head: 28 to 44 % of the ties hang on a drawn
vessel wider than 30 um and 6 to 10 % on one wider than 100 um).

*What the return lacks.* `NerveFibreBed` gives every piece of `a`, `b` one role (the radial capillary of bed 0) and lets
`joins` name single ties that the field then lays and cuts. This generator returns three kinds of pieces that it has
tested where they stand: capillaries and joins (bed 0), the pieces of links (bed 4, the role of a capillary between the
nerve fibre bed and the superficial bed, 60 um long in space, in pieces of 10 um) and the pieces of ties (bed 4, kind
artery or vein). The return needs a role, a bed and a kind PER PIECE, and a way to say "written where it stands, not
cut again" (`before` = the piece's own first node and `after` = -1 in the prototype's graph is how the prototype says
it to `assemble.courses`; the text of section 4 says "-1 everywhere", which is not what the code hands: T14 below).
`reach` is one number in 3.6; this generator has two (0.84 mm for what it reads of other beds, 1.38 mm for drawn
vessels on the head).

| # | item | the text says | the code does |
|---|---|---|---|
| T14 | section 4, "what it returns": `before`, `after` | "-1 everywhere" | `before` = the piece's own first node for every piece, `after` = -1 (`lay`: `add = dict(..., before=fa, after=-1)`), so that `assemble.courses` writes the last piece of a link on its straight line. Whoever maps the return has to know that the last piece of a link ends on a node that DOES take the waviness |

*What would have to change in 3.6, in one list:* the call behind the removal and the ties of bare terminals; the request
with items 1 to 6; the return with a role, bed and kind per piece and "no waviness, no cut"; `reach` as two numbers or as
the larger; items 4, 5 and 6 of "what every generator has to keep" reworded; and a decision on whether a tie on the nerve
head may hang on any drawn vessel or only on the pathway twigs of `feeding` and `draining`.

## 9. Pictures

**What was rendered.** Eyes 6001 to 6004, 3 mm at the fovea, three networks each: round 1's bed (the delivered refined
prototype, `round3/combined/networks`), the first rebuild (`round3/nfl/build/networks`) and the mended bed (the delivered
networks of this stage, whose bytes my own builds have). The fixed renderer of the round (`round3/render_v1`, unchanged),
devices `triton_3mm` and `plex_3mm`, form "all", two acquisitions (noise seeds 1 and 2): 24 scenes, 48 pictures of the
superficial slab (`pictures/renders`, with the deep slab beside). My renders of round 1's bed and of the first rebuild
have the md5 of the first judge's pictures (5 of 5 looked at). Measured with judge B's `pic_measure.py` (a byte copy);
the real side is judge B's own files of 36 healthy OCTAGON scans on the Triton and 37 AROMA scans graded Good on the PLEX
Elite (numbers only). A row "at equal length of line" is taken at the cut that leaves 15 (or 14) mm/mm2 of crest line in
every picture, never at a fixed share of white. "Two acquisitions differ by" is the mean over all networks of the
difference between the two noise seeds of one network: a difference between two beds that is smaller says nothing.

**triton_3mm, superficial slab (real: OCTAGON, healthy, 36 scans; rendered: render_v1, form all, mean of noise seeds 1 and 2; eyes 6001 to 6004)**

| quantity | real: median (10th to 90th percentile) | round 1's bed, by eye | first rebuild, by eye | mended, by eye | mended less first rebuild: by eye; mean | mended less round 1's: mean | two acquisitions of one network differ by | is the mean nearer to real than the first rebuild's? |
|---|---|---|---|---|---|---|---|---|
| closed share of the dark ground at the cut that leaves 15 mm/mm2 of line | 0.158 (0.092 to 0.206) | 0.353, 0.433, 0.395, 0.401 | 0.346, 0.391, 0.401, 0.402 | 0.340, 0.389, 0.391, 0.396 | -0.006, -0.002, -0.010, -0.006; -0.006 | -0.016 | 0.013 | inside the noise |
| share of the line in links (pieces between two forks) at 14 mm/mm2 | 0.311 (0.272 to 0.348) | 0.443, 0.449, 0.487, 0.447 | 0.440, 0.447, 0.453, 0.444 | 0.443, 0.453, 0.487, 0.440 | +0.003, +0.006, +0.034, -0.004; +0.010 | -0.001 | 0.025 | inside the noise |
| alignment between strands in blocks of 300 um at 14 mm/mm2 (1 = all parallel) | 0.069 (-0.150 to 0.219) | -0.160, -0.171, -0.200, -0.104 | -0.163, -0.146, -0.173, -0.129 | -0.182, -0.125, -0.172, -0.101 | -0.019, +0.021, +0.001, +0.028; +0.008 | +0.014 | 0.040 | inside the noise |
| free ends per mm of line at the cut that leaves 15 mm/mm2 | 24.7 (21.6 to 26.3) | 22.4, 21.3, 21.1, 20.3 | 22.7, 20.7, 19.9, 20.1 | 22.4, 20.9, 20.0, 20.2 | -0.2, +0.2, +0.1, +0.1; +0.0 | -0.4 | 0.3 | inside the noise |
| largest connected piece over all line at 15 mm/mm2 | 0.096 (0.066 to 0.188) | 0.124, 0.215, 0.196, 0.239 | 0.188, 0.208, 0.182, 0.209 | 0.153, 0.243, 0.182, 0.210 | -0.035, +0.035, +0.000, +0.001; +0.000 | +0.004 | 0.035 | inside the noise |
| cut that leaves 15 mm/mm2 of line (W) | 0.341 (0.306 to 0.370) | 0.404, 0.381, 0.366, 0.374 | 0.416, 0.391, 0.377, 0.380 | 0.415, 0.391, 0.377, 0.379 | -0.001, -0.000, -0.001, -0.000; -0.001 | +0.009 | 0.002 | inside the noise |
| straight lines aimed at the fovea per circle, all crossings | 2.50 (1.25 to 3.50) | 6.38, 6.75, 9.12, 6.62 | 6.75, 6.75, 9.25, 6.50 | 6.50, 6.88, 9.12, 6.38 | -0.25, +0.12, -0.12, -0.12; -0.09 | +0.00 | 0.67 | inside the noise |
| straight vessels aimed at the fovea per circle, among those that stand out | 2.00 (1.00 to 3.12) | 4.50, 5.25, 6.12, 4.88 | 4.12, 4.88, 6.00, 4.50 | 3.75, 4.62, 6.50, 4.62 | -0.38, -0.25, +0.50, +0.12; +0.00 | -0.31 | 0.79 | inside the noise |
| length of crest line at 0.4 W in the ring (mm/mm2) (NOT at equal length) | 11.4 (9.2 to 13.0) | 15.3, 13.8, 12.8, 13.4 | 16.0, 14.4, 13.6, 13.8 | 15.9, 14.4, 13.5, 13.7 | -0.1, -0.0, -0.0, -0.1; -0.1 | +0.6 | 0.2 | inside the noise |
| closed share at the cut 0.4 W (NOT at equal length) | 0.030 (0.009 to 0.053) | 0.370, 0.355, 0.240, 0.259 | 0.416, 0.359, 0.309, 0.294 | 0.400, 0.354, 0.280, 0.283 | -0.016, -0.005, -0.030, -0.011; -0.015 | +0.023 | 0.024 | inside the noise |

**plex_3mm, superficial slab (real: AROMA, graded Good, 37 scans; rendered: render_v1, form all, mean of noise seeds 1 and 2; eyes 6001 to 6004)**

| quantity | real: median (10th to 90th percentile) | round 1's bed, by eye | first rebuild, by eye | mended, by eye | mended less first rebuild: by eye; mean | mended less round 1's: mean | two acquisitions of one network differ by | is the mean nearer to real than the first rebuild's? |
|---|---|---|---|---|---|---|---|---|
| closed share of the dark ground at the cut that leaves 15 mm/mm2 of line | 0.088 (0.062 to 0.124) | 0.301, 0.280, 0.326, 0.302 | 0.279, 0.246, 0.304, 0.310 | 0.282, 0.241, 0.298, 0.308 | +0.003, -0.006, -0.006, -0.002; -0.003 | -0.020 | 0.024 | inside the noise |
| share of the line in links (pieces between two forks) at 14 mm/mm2 | 0.303 (0.260 to 0.344) | 0.424, 0.395, 0.437, 0.402 | 0.416, 0.375, 0.423, 0.406 | 0.409, 0.396, 0.430, 0.395 | -0.007, +0.021, +0.007, -0.011; +0.003 | -0.007 | 0.015 | inside the noise |
| alignment between strands in blocks of 300 um at 14 mm/mm2 (1 = all parallel) | -0.095 (-0.166 to 0.150) | -0.184, -0.120, -0.145, -0.154 | -0.172, -0.059, -0.060, -0.156 | -0.191, -0.083, -0.132, -0.157 | -0.019, -0.024, -0.071, -0.001; -0.029 | +0.010 | 0.051 | inside the noise |
| free ends per mm of line at the cut that leaves 15 mm/mm2 | 19.6 (18.1 to 21.2) | 20.2, 20.3, 19.9, 19.3 | 20.0, 20.8, 19.8, 19.2 | 20.6, 20.6, 19.8, 19.1 | +0.6, -0.1, +0.0, -0.1; +0.1 | +0.1 | 0.5 | inside the noise |
| largest connected piece over all line at 15 mm/mm2 | 0.128 (0.083 to 0.176) | 0.189, 0.180, 0.138, 0.217 | 0.186, 0.173, 0.150, 0.189 | 0.123, 0.180, 0.129, 0.172 | -0.064, +0.007, -0.021, -0.017; -0.024 | -0.030 | 0.023 | nearer |
| cut that leaves 15 mm/mm2 of line (W) | 0.290 (0.259 to 0.324) | 0.297, 0.295, 0.284, 0.290 | 0.303, 0.298, 0.289, 0.294 | 0.303, 0.299, 0.288, 0.294 | -0.000, +0.001, -0.001, +0.001; +0.000 | +0.005 | 0.002 | inside the noise |
| straight lines aimed at the fovea per circle, all crossings | 2.25 (1.40 to 3.50) | 5.75, 5.25, 7.75, 5.25 | 5.88, 5.62, 8.38, 5.50 | 6.12, 5.38, 8.12, 5.25 | +0.25, -0.25, -0.25, -0.25; -0.12 | +0.22 | 0.62 | inside the noise |
| straight vessels aimed at the fovea per circle, among those that stand out | 1.75 (0.75 to 3.25) | 3.25, 3.25, 2.12, 2.50 | 2.62, 3.62, 3.12, 2.75 | 2.38, 3.62, 2.38, 2.62 | -0.25, +0.00, -0.75, -0.12; -0.28 | -0.03 | 0.96 | inside the noise |
| length of crest line at 0.4 W in the ring (mm/mm2) (NOT at equal length) | 10.0 (8.7 to 11.4) | 10.0, 9.6, 9.4, 9.4 | 10.1, 9.8, 9.5, 9.7 | 10.1, 9.8, 9.6, 9.7 | +0.0, -0.0, +0.1, +0.0; +0.0 | +0.2 | 0.1 | inside the noise |
| closed share at the cut 0.4 W (NOT at equal length) | 0.002 (0.000 to 0.011) | 0.031, 0.035, 0.030, 0.022 | 0.033, 0.038, 0.029, 0.018 | 0.032, 0.036, 0.028, 0.019 | -0.002, -0.003, -0.001, +0.001; -0.001 | -0.001 | 0.009 | inside the noise |

**Read:** on the Triton all ten differences between the mended bed and the first rebuild are inside what two acquisitions
of one network differ by. On the PLEX Elite nine of ten are; the tenth, the largest connected piece at 15 mm/mm2, goes
from 0.175 to 0.151 where two acquisitions differ by 0.023 and the real scans have 0.128: nearer, by a thousandth more
than the noise, in three eyes of four. The closed share of the dark ground, the row the round is about, stays where it
was (Triton 0.385 -> 0.379, real 0.158; PLEX Elite 0.285 -> 0.282, real 0.088). So the first judge's fault 4 stands as
the builder declares it: **no picture row is moved by the mended bed, in either direction.** The builder's own picture
numbers are mine to the last digit given.

**The AngioVue harness of the macula study** (its `measure.py --quick`, the same four networks, two acquisitions; the real
values are numbers of the ROSE-1 training folders, which the harness holds; no ROSE image was opened or drawn here):

| quantity (the harness's words) | real | round 1's bed, by eye | first rebuild, by eye | mended, by eye | mended less first rebuild (mean) | two acquisitions differ by |
|---|---|---|---|---|---|---|
| closed share at the cut that leaves 15 mm/mm2 of line | 0.089 (0.035) | 0.319, 0.331, 0.302, 0.320 | 0.257, 0.325, 0.307, 0.303 | 0.257, 0.317, 0.280, 0.309 | -0.007 | 0.022 |
| share of the line in links at 14 mm/mm2 | 0.312 (0.026) | 0.426, 0.431, 0.458, 0.416 | 0.385, 0.431, 0.456, 0.419 | 0.390, 0.427, 0.451, 0.427 | +0.001 | 0.014 |
| alignment between strands | 0.187 (0.105) | -0.200, -0.199, -0.154, -0.188 | -0.114, -0.188, -0.142, -0.166 | -0.170, -0.196, -0.143, -0.165 | -0.016 | 0.023 |
| tracer (0.25 W): free ends per mm | 10.09 (4.35) | 6.67, 7.92, 9.62, 8.70 | 5.80, 7.17, 8.10, 8.36 | 5.91, 7.37, 8.34, 8.30 | +0.12 | 0.27 |
| largest piece, share of the line, at 15 mm/mm2 | 0.110 (0.042) | 0.129, 0.194, 0.157, 0.168 | 0.171, 0.202, 0.182, 0.157 | 0.165, 0.186, 0.134, 0.165 | -0.016 | 0.018 |
| length of line at 0.5 W | 7.6 (1.3) | 8.1, 7.4, 7.2, 7.2 | 8.4, 7.7, 7.7, 7.3 | 8.3, 7.6, 7.7, 7.3 | -0.0 | 0.2 |
| spokes among all crossings on circles | 0.8 +- 0.8 / 1.7 +- 1.3 / 2.7 +- 1.9 / 4.0 +- 2.0 | 27.0, 26.5, 36.5, 25.0 | 26.0, 27.0, 38.0, 24.0 | 26.0, 26.5, 35.0, 24.5 | -0.8 | 2.2 |
| straight radial lines among all crossings on circles | 0.5 +- 0.9 / 0.7 +- 1.0 / 1.6 +- 1.2 / 2.1 +- 1.6 | 15.5, 17.5, 25.5, 20.0 | 16.0, 18.0, 25.0, 20.0 | 16.0, 16.5, 25.0, 22.0 | +0.1 | 3.3 |

### The look (an AI vision model's: mine; weak evidence)

I looked at enlarged crops where the bed is dense (the nasal edge and the two nasal corners of the 3 mm field), the three
beds side by side and beside real crops of the same place of the picture, and at drawings of the graph itself.

- **Rendered, Triton** (`sheets/with_real_triton_3mm_nasal_edge_enlarged.png`, `..._nasal_superior_corner_enlarged.png`,
  `sheets/simulated_triton_3mm_eye6001_nasal_edge_three_beds.png`, `sheets/simulated_triton_3mm_eye6002_nasal_superior_
  corner_three_beds.png`): the first rebuild's ladder is plain to me in eye 6001 right of the fork of the wide vessels
  and in eye 6002 inside their loop: straight horizontal bars with short square rungs, a grid. In the mended bed the same
  places show no bars and no square rungs. Eye 6001 shows a fine mesh there. Eye 6002's corner shows a dense, even brush
  of near-parallel fine lines that run with the fibres and that the Triton's resolution melts into a grey grain. None of
  the eight real crops of these places shows such an even dense brush; their mesh is coarser and irregular.
- **Rendered, PLEX Elite** (`sheets/with_real_plex_3mm_nasal_superior_corner_enlarged.png`): the bed is faint in all three
  designs; I cannot tell the first rebuild from the mended bed with confidence.
- **The graph, drawn from the tables at the width of the lumens, no renderer** (`sheets/graph_eye6001_3mm_nasal_edge_
  three_beds.png`, `sheets/graph_eye6002_3mm_nasal_superior_corner_three_beds.png`, `sheets/graph_eye6001_6mm_window_2mm_
  nasal_three_beds.png`): round 1's bed is a tangle of wavy lines that cross each other and run through drawn vessels;
  the first rebuild is brickwork; the mended bed is a net of gently waving lines along the fibres, neighbours waving
  together in S-bends, rungs at mixed angles, some still square.
- **Does it still read as a ladder? No.** What it reads as where it is dense is an even, combed texture. That is the
  half of fault 3 that the mending did not touch (the pitch: section 6.2), and at 2 mm nasal the S-bends that
  neighbours make together are a pattern of their own that I have not seen in a real scan; I have no measured target for
  it.
- **The nerve head** (`sheets/graph_eye6001_nerve_head_superior_margin_two_beds.png`, `sheets/graph_eye6002_nerve_head_
  temporal_margin_mended.png`; drawings of the graph, because nothing in the round renders a nerve head): the mended bed
  has waving capillaries in bundles, and between them and the drawn vessels MANY straight ties, several in a fan from
  one point, others hanging on the wide trunks, drawn wider than the capillaries. Section 7 has their numbers. This is
  what I would expect to give a rendered head away.

**What I would want a person to look at.** (1) The three drawings of the graph named above, for a minute each: is the
mended bed's waving-together what the radial peripapillary capillaries of a real eye do, or should they be straighter
and less in step? (2) `sheets/simulated_triton_3mm_eye6002_nasal_superior_corner_three_beds.png` beside a real 6 mm
Triton or PLEX Elite scan at its nasal edge, where a real eye has this bed dense (a real 3 mm scan has little of it, so
my real crops cannot settle whether the brush is right). (3) The two drawings of the head: are fans of straight ties
from single points of thin vessels, and ties from the central trunks, acceptable in a data set that is to train
methods? (4) A rendered nerve head does not exist; before any field that holds one is released, someone has to render
one and look.

Sheets that hold a real scan are named `with_real_...` and are for judges only; none is named for the owner. No ROSE
image is in any sheet.

## 10. Flow, by the specification's solve

Judge B's `flow_solve.py`, unchanged (case A: the specification's boundary conditions), on the delivered 3 mm fields of
all eight development eyes (the task asks for two; the solve takes seconds). Round 1's bed and the first rebuild are the
first judge's files of the same solve; `code/jc_flow.py` and `code/jc_flow_summary.py` put the three side by side. Mean
+- SD over the eight eyes.

| row (judge B's solve; eyes 6001, 6002, 6003, 6004, 6005, 6006, 6007, 6008) | round 1's bed | first rebuild | mended | mended by eye |
|---|---|---|---|---|
| nerve fibre bed, ring: red-cell speed, mean by length (mm/s) | 0.8287 +- 0.46 | 0.6258 +- 0.24 | 0.6589 +- 0.24 | 0.637, 0.525, 1.17, 0.552, 0.361, 0.735, 0.56, 0.73 |
| nerve fibre bed, ring: median by length (mm/s) | 0.5365 +- 0.26 | 0.4243 +- 0.15 | 0.4072 +- 0.16 | 0.406, 0.342, 0.743, 0.29, 0.202, 0.391, 0.407, 0.476 |
| nerve fibre bed, ring: SD over mean of the speed by length | 1.131 +- 0.39 | 1.131 +- 0.17 | 1.228 +- 0.18 | 1.19, 1.18, 1.26, 1.23, 1.41, 1.53, 0.982, 1.05 |
| nerve fibre bed, ring: SD over mean of the speed per vessel | 1.139 +- 0.38 | 1.146 +- 0.14 | 1.24 +- 0.13 | 1.11, 1.26, 1.31, 1.25, 1.37, 1.38, 0.984, 1.26 |
| nerve fibre bed, ring: share of length below a tenth of its mean speed | 0.08481 +- 0.079 | 0.09381 +- 0.011 | 0.1056 +- 0.027 | 0.0805, 0.0641, 0.0919, 0.134, 0.122, 0.0999, 0.143, 0.109 |
| nerve fibre bed, ring: share of length with red cells below 0.1 mm/s | 0.1178 +- 0.091 | 0.1573 +- 0.06 | 0.1641 +- 0.07 | 0.113, 0.154, 0.0905, 0.166, 0.316, 0.145, 0.198, 0.13 |
| nerve fibre bed, ring: vessels between junctions | 44.12 +- 20 | 255.5 +- 1.1e+02 | 241.8 +- 1e+02 | 436, 269, 230, 120, 235, 269, 264, 111 |
| nerve fibre bed, ring: flow per vessel, mean (pL/s) | 17.25 +- 9.6 | 11.1 +- 3 | 12.03 +- 2.8 | 10.9, 9.95, 17.5, 9.99, 8.7, 14.4, 12.2, 12.6 |
| F3 three beds within 0.75 mm: red-cell speed, mean per vessel (mm/s) | 0.9273 +- 0.24 | 0.9288 +- 0.24 | 0.9302 +- 0.24 | 0.944, 0.747, 1.36, 0.706, 0.592, 0.99, 1.04, 1.07 |
| F3 flow per capillary within 0.75 mm (pL/s) | 17.34 +- 4.1 | 17.37 +- 4 | 17.4 +- 4.1 | 17.1, 12.9, 22.4, 12.2, 13.4, 20, 20.3, 20.9 |
| F4 SD over mean of the speed per vessel, ring, superficial | 1.414 +- 0.12 | 1.47 +- 0.2 | 1.483 +- 0.2 | 1.36, 1.96, 1.39, 1.56, 1.41, 1.4, 1.38, 1.4 |
| F5 share of length below a tenth of the mean speed, ring, superficial | 0.1303 +- 0.011 | 0.1264 +- 0.015 | 0.1293 +- 0.014 | 0.112, 0.147, 0.131, 0.147, 0.113, 0.12, 0.127, 0.137 |
| red-cell speed, mean by length, ring, superficial (mm/s) | 1.364 +- 0.41 | 1.364 +- 0.41 | 1.376 +- 0.41 | 1.28, 1.05, 2.19, 1.17, 0.863, 1.41, 1.33, 1.71 |
| F4 SD over mean of the speed per vessel, ring, intermediate | 1.102 +- 0.047 | 1.107 +- 0.062 | 1.105 +- 0.059 | 1.11, 1.14, 1.08, 1.22, 1.08, 1.12, 1.08, 1.02 |
| F5 share of length below a tenth of the mean speed, ring, intermediate | 0.09608 +- 0.0088 | 0.09717 +- 0.0077 | 0.09759 +- 0.008 | 0.103, 0.0972, 0.0985, 0.109, 0.102, 0.0822, 0.0922, 0.0967 |
| red-cell speed, mean by length, ring, intermediate (mm/s) | 0.6262 +- 0.13 | 0.633 +- 0.13 | 0.6348 +- 0.13 | 0.697, 0.609, 0.792, 0.59, 0.366, 0.637, 0.654, 0.735 |
| F4 SD over mean of the speed per vessel, ring, deep | 1.044 +- 0.06 | 1.051 +- 0.075 | 1.05 +- 0.074 | 1.01, 1.04, 1.11, 1.2, 1.05, 0.991, 1.04, 0.966 |
| F5 share of length below a tenth of the mean speed, ring, deep | 0.09577 +- 0.013 | 0.09734 +- 0.013 | 0.09597 +- 0.012 | 0.0862, 0.11, 0.107, 0.1, 0.105, 0.0835, 0.0973, 0.0786 |
| red-cell speed, mean by length, ring, deep (mm/s) | 0.6359 +- 0.15 | 0.6447 +- 0.15 | 0.6456 +- 0.15 | 0.714, 0.585, 0.759, 0.566, 0.356, 0.637, 0.689, 0.859 |
| F6 speed in the deep bed over that in the two beds above, ring | 0.6418 +- 0.067 | 0.6494 +- 0.067 | 0.6461 +- 0.069 | 0.703, 0.701, 0.516, 0.641, 0.586, 0.623, 0.684, 0.715 |
| F7 pressure the solve needs at the arterial roots, weighted by inflow (mmHg) | 67.83 +- 16 | 63.97 +- 13 | 64.3 +- 13 | 61.9, 70.4, 86.3, 65.9, 38.7, 64, 59, 68.2 |
| F7 highest single root (mmHg) | 392.4 +- 2.4e+02 | 316.5 +- 1.3e+02 | 326.5 +- 1.2e+02 | 212, 393, 459, 268, 222, 524, 201, 334 |
| pressure of the tree there (mmHg) | 46.8 +- 2.9 | 46.8 +- 2.9 | 46.8 +- 2.9 | 46, 47.5, 41.9, 47.7, 52.1, 46, 44.9, 48.2 |
| share of roots whose tree pressure lies below the solved one | 0.5837 +- 0.24 | 0.5761 +- 0.25 | 0.5791 +- 0.24 | 0.634, 0.635, 0.953, 0.514, 0.0704, 0.58, 0.644, 0.603 |
| F8 share of the venous roots that give blood to the beds | 0.04463 +- 0.017 | 0.04036 +- 0.013 | 0.04187 +- 0.015 | 0.0479, 0.0472, 0.0257, 0.0617, 0.0152, 0.0521, 0.0418, 0.0435 |
| not solved: share of the length not drawn in the field proper | 2.094e-06 +- 5.9e-06 | 0 +- 0 | 0 +- 0 | 0, 0, 0, 0, 0, 0, 0, 0 |
| arterial roots | 481.2 +- 50 | 477.8 +- 51 | 477.8 +- 51 | 567, 444, 518, 458, 488, 445, 497, 405 |
| venous roots | 455.6 +- 46 | 448.8 +- 46 | 448.8 +- 46 | 543, 445, 428, 454, 396, 480, 407, 437 |

**Read.**

- **Speed in the bed**: 0.66 +- 0.24 mm/s by length (first rebuild 0.63, round 1's bed 0.83), median 0.41 mm/s; the
  superficial bed has 1.38 mm/s in the same ring. The bed runs at half the speed of the bed it hangs on, as in the
  first rebuild.
- **The share nearly at rest**: 0.106 +- 0.027 of the bed's length below a tenth of its mean speed (0.094 +- 0.011;
  0.085 +- 0.079), by eye 0.081, 0.064, 0.092, 0.134, 0.122, 0.100, 0.143, 0.109; below 0.1 mm/s 16.4 % of its length
  (15.7 %; 11.8 %). Not better than the first rebuild, as the builder says; a little worse in the mean and inside the
  spread between eyes. F5 asks at most 0.06 "of the other beds"; in this solve the superficial bed has 0.129, the
  intermediate 0.098 and the deep 0.096, so the bed is no worse than the pattern's own beds and none of them meets F5.
- **The other beds: no flow row got worse.** Against the first rebuild's: F5 superficial 0.129 (0.126), intermediate
  0.098 (0.097), deep 0.096 (0.097): moved by at most 0.003, where the eyes differ by 0.008 to 0.014; F4 superficial 1.48
  (1.47), intermediate 1.10 (1.11), deep 1.05 (1.05); F6 0.646 (0.649); F8 0.042 (0.040); the speed and the flow per
  capillary within 0.75 mm (F3) the same to the third digit. The pressure the solve needs at the arterial roots is 64.3 mmHg (64.0; round 1's bed 67.8), the highest single
  root 327 mmHg (317; 392). Nothing is left unsolved.
- **Where the solve does show a fault of the mended bed, it is outside these eight fields**: the patches of the
  superficial bed that live only through the bed in the 4 mm fields of the judging eyes 6801 and 6803 run at 0.024 and
  0.157 mm/s against 0.69 and 0.67 mm/s for the superficial bed around them, with 91 % and 47 % of their length below a
  tenth of that mean (section 5). The rows of this section are means over a ring about the fovea and cannot see a patch
  2 mm away.

### 10.1 Blood on the nerve head (nobody had solved a disc field)

The same solve runs on a disc field (its rows about the fovea are empty there; its solve and the flow it saves per piece
are not). I ran it on the delivered disc fields of eyes 6001 to 6004 and, for comparison, on the first rebuild's
delivered disc field of eye 6001, and read the saved flow by where a piece lies (`code/jw_head_flow.py`,
`code/jw_head_inflow.py`; `work/headflow/`). Speeds are of red cells, weighted by length. No target exists for any of
these rows; they are given as measured.

| | first rebuild, eye 6001 | mended, eyes 6001, 6002, 6003, 6004 |
|---|---|---|
| the bed on the head (0.55 to 1.0 disc radii): mean speed (mm/s); median | 3.12; 0.31 | 1.84, 1.50, 1.74, 1.39; 1.21, 0.90, 1.06, 0.91 |
| share of its length below 0.1 mm/s; above 3 mm/s | 30 %; 21 % | 3 to 6 %; 16, 10, 14, 9 % |
| the same bed in the band of 0.75 mm beyond the margin: mean speed; share below 0.1 mm/s | 0.72; 20 % | 0.33, 0.35, 0.42, 0.36; 28, 29, 22, 29 % |
| the superficial bed in that band: mean speed; share below 0.1 mm/s | 1.13; 14 % | 0.58, 0.64, 0.82, 0.69; 24, 18, 15, 18 % |
| the ties: mean speed (mm/s); fastest piece | 5.20; 17.9 (2.4 mm of ties) | 1.31, 0.95, 1.09, 0.87; 26.8, 10.0, 13.5, 8.3 |
| share of the field's whole inflow that enters through the arterial ties | not taken | 20.2, 21.3, 18.5, 20.2 % (242, 288, 267, 238 ties) |
| flow in one arterial tie (pL/s): median; 95th percentile; the most | not taken | 23, 16, 21, 19; 129, 93, 121, 96; 651, 229, 349, 215 |
| pressure the solve needs at the arterial roots, weighted by inflow (mmHg); the tree has 52 to 56 | 97.6 | 55.4, 57.8, 69.5, 74.7 |

**Read.** By this solve the mended head is the better one: the bed on the head is no longer half at rest, and the
pressures the solve needs are much nearer to the tree's own (55 to 75 mmHg where the first rebuild needed 98), because the head's tissue is now fed where it lies and not through the
superficial bed beyond the margin (which is why that bed's speed halves: it carried the head's demand before). Two things
stay. First, a step of four to five times in speed at the disc margin within one bed, and a quarter of the peripapillary
bed just beyond the margin below 0.1 mm/s: the bed has ties on the head and only links off it. Second, a fifth of a disc
field's blood runs through the ties, a single tie carries up to 215 to 651 pL/s where a capillary carries about 17, and
9 to 16 % of the bed's length on the head runs faster than 3 mm/s. The solve hands every arterial root the demand of the
tissue nearest to it, a reading that judge B added for delivered networks and that was not written for ties; the
specification gives blood to the roots of its plan, and a tie is in no plan. Whether a tie may be a root at all is the
decision of section 14, item 2.

## 11. Tried to break it

| what | how | what happened |
|---|---|---|
| a very small avascular zone | eye 6102 (0.070 mm2, the smallest of the eighteen eyes): 3 mm, 6 mm, an odd 3 mm field | 0 blind ends, 0 islands, 0 vessels on no way in all three by both counts; the 3 mm and the odd field the same tissue as the 6 mm field; without the bed the other beds the same piece for piece (6 mm). The ring 0.5 to 1.4 mm stands at 0.96 of what rule 2.2 asks (3.61 of 3.76 mm/mm2); in the inner ring 0.75 to 1.00 mm MORE stands than is asked (2.77 against 1.91) |
| a very large one | eye 6104 (0.440 mm2, the largest; a thin layer, scale 0.82): 3 mm, 4 mm about (0.5, 0), an odd field | 0, 0, 0 in all three; the same tissue; without the bed the same piece for piece (3 mm). The ring stands at 0.83 of the rule (1.14 of 1.37 mm/mm2), the window at 2 mm nasal at 0.92 (13.0 of 14.1), nothing temporal (nothing is asked there). The first judge had 0.63 of the rule in this eye's inner ring; the rings are now 1.05 (1.00 to 1.25 mm) and 0.77 (1.25 to 1.50 mm) |
| the temporal edge of what the prototype can build | judging eye 6802; the finely meshed tissue is an ellipse of 11.2 x 8.8 mm about (0.8, 0); 3 mm fields about (-4.24, 4.24), (-8.5, 0), (0, 7.3), and (-11.5, 0) beyond it | the first three build in 4.8 to 7.7 s; 0 blind ends, 0 islands, 0 on no way by both counts; the bed has 0.02 mm, nothing, and 17.1 mm (0.83 of what is asked) in what they save; a field about (-4.0, 4.0) holds the same 72,913 pieces as the one about (-4.24, 4.24) where both save. The field beyond the meshed tissue does not build: the PATTERN's `bedgrow.grow_bed` stops with an error at once (a maximum over nothing) and writes nothing. That is the prototype's own edge; it fails loudly, which is right, and the port should say where the edge is |
| a field of 12 mm | judging eye 6801 as four tiles of 6 mm about (+-3, +-3), each a process of its own (not tried as one process: a 6 mm field alone takes 0.55 to 0.81 GB, so four times its area would not stay under 2 GB) | 24.1, 26.9, 18.7 and 31.2 s, 583, 694, 551 and 648 MB: 101 s of building in sum, never above 0.7 GB; 1,509,949 pieces. Every tile: 0 blind ends, 0 islands, 0 on no way by both counts (11 bare tips in the tile that holds the head). The strips of 0.8 mm that two tiles both save hold the same pieces in all five pairs (52,553; 52,033; 39,811; 46,506; 1,751), the strip through the lower edge of the nerve head among them (9,868 pieces of the bed there). A 12 mm field can be had in pieces; nothing in the prototype puts the pieces together, and the seams were checked only by this count |
| the thinnest drawn vessels taken away | a PROBE (no model): the eye's drawn table without its terminal twigs thinner than 12 um (eye 6001: 11,082 of 61,108 nodes, 494 of 3,408 mm) and thinner than 15 um (25,308 nodes, 1,619 mm: nearly half); everything else built by the unchanged code; eyes 6001 and 6005 at 3 mm and 4 mm, eye 6002's disc field at 12 um | **the rule holds for the bed in all nine fields**: nothing of the bed, its links or its ties on no way, no blind end, no island, no crossing with the bed; the 3 mm field in the 4 mm field the same piece for piece (four pairs, 135,410 to 157,424 pieces). **The amount moves**: made over asked at 3 mm 0.883 -> 0.921 and 0.833 -> 0.859 (12 um), -> 0.927 and 0.902 (15 um); the ring 7.73 -> 8.03 -> 8.30 and 4.93 -> 5.25 -> 5.54 mm/mm2 (+4 to +12 %); the walls then take 14.2 to 16.4 % of what is traced where they took 16.6 and 17.5 %. On the head the bed FALLS, 30.1 -> 25.3 mm/mm2 (0.86 -> 0.72 of the rule): the ties lose the twigs they hung on, 60 % of them then hang on a drawn vessel wider than 30 um (36 %) and none is wider than its root (16 %). And the PATTERN breaks: with 15 um eye 6001 has 16 vessels, 1.20 mm of the superficial bed on no way in its field proper (its removal's bound again), which the bed does not reach |
| revive off | a PROBE (no model): the switch `revive` off; 6 mm fields of eyes 6005 and 6002, the disc field of eye 6003 | the other beds are piece for piece what they are without the bed in both 6 mm fields (0 of 347,668 and 0 of 365,722 pieces differ); made over asked the same (0.879, 0.875); the dead patch of eye 6003's disc field stands dead again (26 vessels, 2.14 mm of the superficial bed), as the builder says it would |
| another hash seed, another process | every field above was built in a process of its own under a hash seed of its own; the fields built twice have the same bytes (section 4.2) | nothing moved |

Fault 7 of the first judge, read with these probes: the amount still hangs on the drawn table. Between a table with all
its twigs and one without its thinnest, the same eye's bed differs by 3 to 7 points of what is asked in a macular field
(more is made) and by 14 points of the rule on the head (less stands). Whoever changes the drawn vessels (the trees near the macula
are being settled in another experiment) changes this bed without touching a number of it.

One more row of the first judge's, measured again because it is named under fault 3 (`jm_lane.py`, 6 mm fields of eyes
6001 and 6005): beside drawn vessels that cross the fibres the links still pile up, 2.7 and 3.4 times their far density
10 to 20 um from the wall (first rebuild 2.6 and 3.4), up to 4.4 times beside an artery. Not moved.

## 12. Faults that are new, or that the builder's account does not carry, the most serious first

Each with its number and where it comes from. "New" means: not in the first rebuild.

1. **The bed keeps dead patches of the superficial bed "on a way" (new; `revive`).** In the 4 mm fields of the judging
   eyes 6803 and 6801, 5.95 and 4.91 mm of the superficial bed (2.71 and 1.15 mm in the field proper) lie on a way only
   through the bed, in patches 0.76 and 0.69 mm across; the blood in them runs at 0.16 and 0.02 mm/s where the
   superficial bed around them has 0.67 and 0.69, with 47 % and 91 % of their length below a tenth of that mean. Without
   the bed the same fields have 34 and 17 vessels of the superficial bed on no way in the field proper. By the bed's own
   record 5 eyes of 18 hold such pieces in what is saved, 3 of them more than 2 mm. So "0 vessels on no way" is true by
   the rule and hollow there, and the other beds depend on bed 0 again where the first judge had counted them free of
   it. *From:* the pattern's `wire.prune_dead` (bound 0.5 mm; not this stage's), and `nfl._ears` with `revive`, which
   lets a link land on what that removal left and counts it a ten-thousandth of its length.
2. **The ties on the nerve head (new in kind; the builder names them as a tell, without these numbers).** 391 to 594
   per disc field, 0.41 to 0.54 mm of tie per mm of bed on
   the head, every one ruler-straight, 8.2 to 9.1 um wide beside capillaries of 6.3 to 7.0 um; 28 to 44 % of them on a
   drawn vessel wider than 30 um and 6 to 10 % on one wider than 100 um; 1 to 17 % wider than the vessel they leave; 9
   to 30 roots per head with three ties or more. By judge B's solve a fifth of a disc field's whole inflow (18.5 to
   21.3 %) enters through them, a single tie carries up to 215 to 651 pL/s, the bed on the head runs at 1.4 to 1.8 mm/s
   and the same bed just beyond the margin at 0.33 to 0.42 mm/s with 22 to 29 % of its length below 0.1 mm/s. Nothing
   in the round renders a head, so nobody has seen them in a picture. *From:* `nfl._head_ties` (the nearest end of any
   drawn piece of the kind within 0.18 mm; the request's `feeding` and `draining` are not read), the tie's lumen (a1 or
   v1 times a capillary's), and the solve's own rule for a root's inflow, which was not written for ties.
3. **A sixth of the bed is never made (new; the price of the ears).** 16.3 % of the bed that stands before the ears
   lies on no ear (10.3 to 29.4 % by field); made over asked is 0.921 at 3 mm, 0.890 at 6 mm, 0.871 on disc fields and
   0.794 on the disc field of the judging eye 6802; beyond the disc margin the bed stands lower than the first rebuild's
   did (0.73 to 0.87 of the rule against 0.79 to 0.95 in two judging eyes). *From:* 1.10 of the amended text, bound
   0.45 mm.
4. **The amended text is not the code on the nerve head.** 1.8 item 5 (a tie 1.35 w wide against a join; the code takes
   1.0 w) changes 0.6 to 1.3 mm of the bed and the lumens of 160 to 210 pieces on each of two heads when built as
   written; 1.10 item 3 differs from the code in a corner no eye reached; seven conventions that decide bytes are not
   said; section 4 of the text contradicts its own 1.10 and the code in two places. *From:* `spec_3_6_amended.md`
   against `nfl.lay`, `nfl._ears` (section 8).
5. **The stated reach is still not a bound** where an ear runs through standing pieces, and the pattern peels after
   the bed without a bound; measured on fields the builder did not use, the bed needs a halo between 0.4 and 0.6 mm (a
   disc field differs 185 um inside what is saved with 0.4 mm), where the builder measured "the same in 24 of 25". *From:*
   `nfl._ears` (`LIGHT`), `assemble.tables`.
6. **The published spacing beyond the margin is not met in an eye of mean density**: 40.7 to 62.0 um in the four judging
   eyes where 30 to 42 um is published, with the first rebuild's rule as well. *From:* rule 2.2 and the density trait,
   with the bed's 0.8.
7. **A generator with a state inside the bed's work, unsaid**: `tissue.Noise` in `nfl.standing_interface`. Harmless to
   the results; against the rule as written.
8. **The even pitch and the bending in step.** SD over mean of the distance across 0.356 (first rebuild 0.341, round
   1's bed 0.490); 72 % of the length has its neighbour within 10 degrees of its own direction; at 2 mm nasal the
   capillaries make S-bends together. Seen as an even combed texture in the enlarged pictures (an AI vision model's
   look). No target exists for it. *From:* a lattice of starting places with one clash rule, and a wander that is one
   smooth field of the place for all capillaries.
9. **On the head the bed leans on the thinnest drawn twigs**: without the twigs under 12 um (a PROBE) it falls from 0.86
   to 0.72 of the rule. *From:* the ties' roots.
10. **Small remainders.** Joins are not tested against joins beside them: 53 pieces of the bed overlap another piece of
    it beyond 20 um of a junction in the 6 mm field of eye 6005, 4 with an axis inside (2.4 per 3 mm field). One piece
    of the bed reaches 0.13 um into a drawn lumen (eye 6803). 2 to 6 bare tips per head lie on the ring where the bed
    could have tied them. The build's own check of ways can only find a part that hangs by one foot.

Not faults of this bed, found on the way and passed on: the pattern leaves dead patches of the superficial bed in the
field proper of macular fields of three judging eyes of ten (6701, 6801, 6803) and, with another drawn table, of eye
6001 (a probe); the pattern does not build beyond its meshed tissue and says so with an error; judge B's row of slivers
counts single pixels on this bed.

## 13. The builder's claims

The builder's summary is careful where it counts: it declares three faults not closed, marks three rules not kept, says what
revive does, and says that the mapping onto the interface was not built. Most of its numbers are mine to the digit.

**Reproduced** (measured here on my own builds, by the judges' code): the fourteen delivered fields byte for byte; the
head of eyes 6001 to 6004 (not made 7.0, 7.7, 6.5, 9.2 %; 31.2, 30.1, 27.9, 24.1 mm/mm2; bare tips 12, 15, 17, 15; 0
pieces in a drawn lumen); the rows A1 19.86 +- 4.38, A3 4,685 +- 995, A4 0.159 +- 0.092, A7 1.087 +- 0.024; 49.0 % and
2.9 % along and across the fibres; a capillary's length over chord 1.013 (the mean over capillaries; 1.018 by length);
links 60.1 and ends 46.1 per mm2, 26.8 % of the ends at a drawn wall; made over asked 0.918 and its eight values; the ring
and its four sides; the picture rows on both devices; the share of the bed nearly at rest 0.106 +- 0.027 and its eight
values; the other beds' flow rows within 0.003 of the first rebuild's; the island of eye 6701 with and without the bed;
"with revive off the rule would hold" (two 6 mm fields) and "the patch of eye 6003 would stand dead again" (2.14 mm);
the longest witness length and largest debt 0.44999 mm; the builder's step "wall in space alone" gives the first rebuild's bytes
(eyes 6001 and 6005 built here); no number set on a judging eye (the times of the builder's 301 build records).

**Not reproduced, or said with more than the numbers bear:**

1. **"The other beds without the bed: the same but for 15 pieces of the superficial bed in one field of seven."** In
   four of my thirteen fields pieces differ (eye 6005: the builder's 15; eye 6002 at 6 mm: 6; eye 6801, two fields: 1 + 3), and the
   count of pieces hides the substance: up to 5.95 mm of the superficial bed per field lies on a way only through the bed
   in eyes the builder did not build (section 5).
2. **Fault 2 "closed".** Better, by a great deal, and on judging eyes too; not closed: 11 to 23 tips are bare, the bed
   stands at 0.77 to 0.95 of the rule, and the ties are a fault of their own (sections 7 and 12).
3. **"Spacing beyond the margin 32.9 to 43.3 um in three eyes, 40.2 to 49.2 in eye 6004 (Yu 2015: 30 to 42)."** The
   numbers are right for the development eyes and do not carry: 40.7 to 62.0 um in the four judging eyes, outside the published range
   in every one. It held where the eye is dense.
4. **"The bed and its links are the same in 24 of 25 halo builds (they differ only with 0.2 mm in eye 6003)."** On
   eight other fields they differ with 0.2 mm in seven and with 0.4 mm in one (section 4.3).
5. **"For what the bed reads of the other beds the sum holds: 0.84 mm."** Not where an ear runs through pieces left
   standing (section 4.3); no build showed a difference from it.
6. **Fault 8 "closed": "written from the code as it stands: every hash with its stream and names, every number, every
   order of handling."** Every number, yes (54 of 54 held one by one). Not every order (the ears through a node; which
   priority is the higher), not the count along a join, link or tie, not how a tie is laid in depth; and one statement
   is another rule than the code's and changes every head (section 8).
7. **"No generator with a state: the syntax tree of nfl.py holds no name of a generator."** True of that file; the bed's
   work makes one through `tissue.Noise` (section 4.5).
8. **"No row moves by more than two acquisitions differ."** One does, by a thousandth (largest connected piece, PLEX
   Elite: -0.024 against 0.023), towards the real scans. It changes nothing in the builder's conclusion.
9. **Cost "3 mm: 10.1 to 12.4 s and 421 to 518 MB".** Here 9.0 to 14.0 s and 405 to 552 MB over 74 builds at loads of 2.4
   to 6; the rule is kept all the same.

**Not checked, passed on as unverified:** the variants the builder tried and left off (the wall-end variants, the hashed spacing
of joins, the rule of sides with its 30 % more links, `need_bed1`), each with the numbers given for it; the choices of
`tie_reach`, `tie_tries`, `tie_pair` and `tie_root_beyond` by the share on no ear on the heads of eyes 6002 and 6003;
that the builder's step "wall in space alone" has 0 pieces of the bed in a drawn lumen on the four disc fields (the final networks
have 0 in seven heads of eight); that the first freeze let two joins cross and the second does not (judge B's row has 0
crossings in every field I built); the builder's remark on how Chan and others (2012) outlined a loop, given from an
abstract.

## 14. What the specification and the port should take from this

In the order in which they would bite a port.

1. **Mend the pattern's removal, then turn revive off.** A dead part of a bed wider than 0.5 mm is left standing by
   `wire.prune_dead` in three judging eyes of ten and, with another drawn table, in a development eye. Rule A4 is the
   pattern's to keep: take out what lies on no way by the block rule over the built box, and pay for it in the halo
   (the halo builds of section 4.3 show what a rule costs there). With that, `revive` has nothing to do and the other
   beds are again piece for piece and blood for blood what they are without bed 0; a PROBE with revive off already has
   the pieces so. Until then every count of "vessels on no way" should be given twice, with and without the bed.
2. **Decide what a tie on the nerve head may hang on, before the head rule is written into 3.6.** As built: the nearest
   end of any drawn piece of the kind within 0.18 mm. 3.6 gives a generator the feeding and draining twigs of the
   pathways for this (`feeding`, `draining`), and 5.2 has a reach of 0.30 mm. The decision has four parts: only twigs
   below some lumen, or trunks too; whether a tie may be wider than the vessel it leaves (now 1 to 17 % are); how many
   ties one point may carry (now up to 10); and whether a tie is a root that the plan gives blood to (by judge B's solve
   a fifth of a disc field's inflow now enters through ties). A probe without twigs under 12 um shows how much hangs on
   it: the bed on the head falls from 0.86 to 0.72 of the rule.
3. **The interface (3.6).** The generator has to be called AFTER the removal of dead branches and after the ties of bare
   terminals, not at step 8 before them. The request needs: for every piece that is not drawn, of every bed and between
   beds, whether the removal left it standing, with its nodes; for every node, whether a vessel on a way stands at it;
   the pieces between beds and the lumens of the superficial pieces; the WRITTEN places of the other beds' nodes (or
   the waviness field and each node's share of it), handed and not made again by the bed; the node of the graph at each
   end of every drawn piece and whether the vessel ends there; drawn pieces 0.40 mm beyond the built box where a field
   holds the head. The return needs a role, a bed and a kind per piece and a way to say "written where it stands, not
   cut, no waviness", and two reach numbers or the larger. Items 4 to 6 of "what every generator has to keep" have to be
   worded again for a generator that removes nothing. Section 8.2 has the list item by item.
4. **Complete the amended text from the code before anyone ports from it.** Make 1.8 item 5 the code's (a tie against a
   join: 2 w + g) or change the code and build again; word 1.10 item 3 as one number (8 for an ear on another bed, plus
   the debt, plus a thousandth of the witness length) or make the code strictly lexicographic; say that the larger hash
   is the higher priority; give the depth profile and the count of pieces of a tie; say from which end a piece of a join,
   link or tie is numbered; define "mixed"; say which pieces are widened by 0.16 of their length; say where a place is
   taken with the waviness and where without; say "laid" or "made" in 1.11. Correct section 4 (which pieces carry the
   flag; `before` and `after`). Then add a reference test on a disc field: the text's probe shows that a macular field
   cannot tell.
5. **6.2, reach.** State the ear's term as "0.45 mm along the bed, a piece left standing counting nothing" and either
   bound the standing patch (item 1 does) or say that the term has no bound; count the pattern's last peel; hand drawn
   pieces 0.40 mm beyond the built box for the pieces of ties. Measured, a halo of 0.6 mm holds the bed and its links
   in 19 builds of 19 and 0.4 mm does not in one of eight.
6. **2.2 and the targets on the head.** "Spacing 30 to 42 um beyond the margin" is met by this rule only in eyes whose
   density trait is above about 1.04; an eye of mean density has 41 to 62 um, with the first rebuild's rule as well.
   Either the amount asked on and about the head is too low for the mean eye or the target is one of dense eyes; say
   which. And say what the target of "no tip of a drawn vessel bare" means inside the cup, where no bed is asked: three
   quarters of the bare tips lie there.
7. **Asked or made.** 2.2 is what is ASKED. With the walls (16 % of what is traced) and the ears (16 % of what stands
   before them) the bed makes 0.92 of it in a 3 mm field, 0.89 at 6 mm and 0.79 to 0.91 on disc fields. If 2.2 is to be
   what stands, the keeping probability has to be raised by what the build loses, eye by eye; if it is what is asked,
   the harness's expectation has to say "times about 0.9".
8. **A measured target for how straight these capillaries run and how even their pitch is.** The mending moved the bed
   from a ruler (0.4 degrees of turn over 50 um) to 10 degrees, round 1's value, with the neighbours in step, and left
   the pitch as even as it was; nobody can say from a number which of these is right. A tracing of radial peripapillary
   capillaries in a 6 mm scan at the disc (not a test part) would settle it: the turn over 50 um, the angle between
   neighbours, the SD over the mean of the distance across. My rows (`code/jw_ladder.py`) are written so that they can
   be taken on a traced graph.
9. **The generator made in `standing_interface`** has to go when the bed moves into the package: `tissue.py` makes no
   generator, and a test reads its syntax tree.
10. **Judge B's row of slivers** needs a least area of more than one pixel before it is read on a bed with sharp
    corners.

## 15. Verdict, in plain words

**Can the mended bed replace round 1's bed in the pattern? Yes, in macular fields, with the faults named. On a field
that holds the nerve head it is the best of the three beds by every row I measured, and its head rule is not yet fit to
be fixed in the specification.**

**What the mending achieved, on eyes it was not shaped on as well.** Nothing of the bed lies on no way, ends blind or
stands as an island in any field I built: eighteen eyes, the nerve head of eight, fields that cut the head, a 12 mm
field in tiles, the edge of the tissue, drawn tables without their thinnest twigs. The head, which lost half of its bed
and broke the rule of ways in the first rebuild, keeps its bed (21 to 31 mm/mm2) with nothing in a drawn lumen. The
ladder is gone from the graph and from the enlarged pictures. The same tissue in two fields, the same bytes from any
process, a reach inside the halo, a cost of one to three seconds in a 3 mm field: all hold. The builder's numbers are the networks'
numbers, nearly without exception, and the builder's summary names its own misses.

**Why macular fields.** There the judgement rests on everything the round has: the judges' rows in three columns,
rendered pictures on two devices with their noise, the solve, and a text whose two differing statements leave the
macular bytes untouched (what it leaves unsaid still has to be written down before a port can start from it). The faults that stay are named and none is new in kind: an even pitch that the eye can find where the bed is
dense, links and ends as they were, a tenth of the bed nearly at rest like the pattern's own beds, an amount that moves
with the drawn table, picture rows that this bed does not move in either direction.

**Why not yet the head.** Three things. (1) The head now hangs on 400 to 600 straight ties, a kind of vessel that the
specification's interface does not describe, tied to whatever drawn wall is nearest, trunk or twig, some wider than
what they leave; a fifth of a disc field's blood goes through them by the judges' solve. That may be acceptable; it
has to be decided, not inherited. (2) Nobody has seen a head of any of the three beds in a rendered picture, mine
included: I looked at drawings of the graph. (3) The amended text does not give the delivered heads (one statement
differs and changes them), and its stated reach is short for the pieces of ties by the builder's own sum. Until these
are settled, the mended bed should stand on the head in the prototype in the place of the other two, because it is
better than both there, and the head should not be counted as done.

**One thing that is not this bed's and matters more than any of the above.** In three of the ten judging eyes the
pattern itself leaves a patch of the superficial bed on no way in the field proper of a macular field. The mended bed
hides two of them: it links to them, the rule of ways counts them alive, and their blood stands. I would not let the
count "0 vessels on no way" of any field larger than 3 mm stand as evidence until it has been taken without the bed too.

**What I am least sure of.** Whether a person would find the mended bed's bending-in-step and its even pitch as telling
as the ladder was: my look is an AI vision model's, and no measured target exists. And whether the ties are a tell in a
picture at all: nothing renders them.

## 16. Files

Everything is under `octa/round3/nfl2/judge/` (the folder of this judging; nothing was written elsewhere).

- `report.md` (this report, put together from `report_parts/` by `report_parts/assemble.py`), `report.json` (the same
  findings as data), `log.md` (every hypothesis, run and result with its time by the clock, my two mistakes among them).
- `code/`: the first judge's copy of judge B's code (101 of 106 files byte for byte; five wrappers changed), and mine:
  `jw_*.py` (counts and probes), `jc_*.py` (collectors), `q*.sh`, `qlib.sh`, `master.sh` (the queues).
- `build/`: byte copies of the prototypes built with: `nfl2` (the mended bed), `nfl1` (first rebuild), `before` (refined
  prototype), `step2a` (the builder's step), `probe_text` and `probe_text3` (the text's probes: three and one changed
  lines of `nfl.py`); `cache_shared` (the eighteen grown eyes, 188 MB).
- `nets/`: the build record and the description of every network built here (222 builds); no table of a network is left
  but the links to the fourteen delivered fields, whose bytes my builds have.
- `work/`: every measurement, one file per field and script (`w`, `saved_wiring`, `own`: the three counts of ways; `same`,
  `reach`, `other`, `revived`, `overlap`: the rules; `bed`, `ends`, `through`, `m`, `ladder`, `lane`, `slivers`: the rows;
  `head`, `ties`, `tips`, `headflow`: the nerve head; `flow`: the solve; `harness`; `expect`), the collectors' tables
  (`*_all.json`, `*.md`), the queue logs.
- `pictures/`: the scripts, 96 rendered pictures with their records (`renders/`), `measured_rendered.jsonl`,
  `jp_table.md`.
- `sheets/`: 19 sheets. Six hold real crops and are named `with_real_...` (for judges; not for the owner's folder); eight
  are rendered crops of the three beds (`simulated_...`); five are drawings of the graph (`graph_...`).

The folder holds 286 MB at the end (it never held more than 310 MB): 188 MB of grown eyes, 57 MB of records, 43 MB of
measurements, 18 MB of pictures and sheets.
