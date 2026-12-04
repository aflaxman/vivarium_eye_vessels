# Log of the judge of the mended removal (step 11)

All times UTC, read from the clock (date -u) in the step in which they are written.

## 2026-12-04 11:56 start
- Folder made. Read NOTE_FROM_THE_COORDINATOR_1035.md and _1116.md (both). Machine: load 2.0, 14 GB available, 12 GB disk free.
- Plan: read the amended text, design, code; copy proto and proto0 into judge/; set up eyes (6701, 6702, 6801-6804 copied from the judges caches; 6921+ to grow one at a time).

## 2026-12-04 12:14 read, set up, first results
- Read: the amended text (spec_step11_amended.md), design.md (all), the builder's findings and the tail of its log, the copy's
  wire.py against the prototype's (diff of all four changed files), the second judge's README, r2wiring.py, same_tissue.py,
  check_dead_against_flow.py, flow_solve.py; the report of the judge of the mended bed (sections 3 and 5: rule A4, "revive").
- Copies (nothing of the colleague's is changed): judge/proto_0 = octa/round3/combined/proto (diff: identical; this is
  "the prototype as it is"); judge/proto_m = dead/build/proto (diff: identical; the mended copy); judge/code_b = the
  second judge's code (anatomy_b/code) and jm_saved_wiring.py, jw_own.py of the judge of the mended bed.
  The builder's proto0 equals combined/proto file for file (checked with diff).
- Eyes: 6701, 6702, 6801 to 6804 linked from nfl2/judge/build/cache_shared (read only); 6921 to 6936 are grown by my
  queue, one at a time, into judge/cache.
- HOW "BEFORE" AND "AFTER" ARE BUILT. BEFORE: the unchanged prototype with ONE probe in the process: the function that
  lays round 1's bed of the nerve fibre layer lays nothing (field._radial_capillaries replaced). So: the pattern as it
  is, bound 0.5 mm, WITHOUT bed 0. AFTER: the builder's frozen copy as it is (no bed 0, bound 1.0 mm). BOTH WITHOUT BED 0.
- Tools of mine (judge/code): own.py (my count: blocks by my own search without a graph library, on the graph of the
  built box as the build leaves it, the last peel done as assemble.tables does it; self-test on a hand-made graph
  passed), text_rule.py (the amended step 11 written from the TEXT, signature of specification 9.2; self-test with the
  two new graphs of test 31 passed), jd_build.py (one build per process; my count; the text held against the copy's
  decision piece by piece on the same graph), jd_rows.py (the second judge's rows, unchanged, in three regions),
  jd_diff.py (what the mend takes and adds, piece by piece), jd_flowstat.py (the second judge's solve read per vessel:
  vessels with no flow).
- A CORRECTION OF MY OWN on the way: my first hand-made graph expected a strand between two places of arteries to be
  dead when one of the places also carries a live vessel. By the rule it is alive (a way may pass a drawn node), and
  the block search says so; the test was wrong, not the search. Corrected before any count was made.
- A FINDING ABOUT THE TEXT while writing text_rule.py: the amendment added "or a strand with a free end is a branch by
  itself, with the box of its own nodes". In the code (sprout.chains) a node with one piece IS a junction, so a strand
  with a free end is an edge of the graph, a block of one edge, and its box widens the branch it hangs on. Both
  readings are built ("edge" = the code as I read it, "alone" = the sentence as written) and counted on every build.
- First field, eye 6801 at 4 mm about (0.5, 0): BEFORE: second judge's rows 17 vessels, 1.126 mm on no way in the field
  proper, all superficial (the earlier judge: 17 and 1.13); my count 109 pieces, 1.178 mm in the field proper and 442
  pieces, 4.651 mm in what is saved (the earlier judge's own count: 109, 1.18; 442, 4.65): one part, 0.683 mm across,
  on one node of a live vessel. By the solve: 17 vessels with less than 1e-9 of the median flow. AFTER: 0 by all three.
  What went: 442 pieces, 4.651 mm, superficial, one part; added: nothing; no lumen and no label changed. The text
  reading "edge": 0 pieces decided otherwise; reading "alone": 7 pieces (0.079 mm) decided otherwise at the bound 0.5 mm,
  0 at 1.0 mm. A 4 mm build: 17 s, 455 to 458 MB; the rows 3 s; the solve 4 s.
- Queue A started 12:13 (small fields first): all 22 judging eyes, 3 mm at the fovea and 4 mm about (0.5, 0).

## 2026-12-04 12:30 note of 12:09 read; queues; findings so far
- Read NOTE_FROM_THE_COORDINATOR_1209.md at 12:29 (the order of the two steps is to be judged too: A as frozen, B round
  1's bed first and in the graph with the bound 1.0 mm, the delivered pattern as yardstick; five things asked). No
  other new note. The plan is changed for it: every eye of the large-field queue is also built in order B (3, 4 and
  6 mm), with the rows, what A takes that B keeps, the blood in it, the holes in four states, and the same tissue
  under B.
- Queue A (3 mm and 4 mm, before and after, all 22 judging eyes) runs since 12:13, about 1.9 min an eye; eyes 6921
  to 6936 are grown by it one at a time (11 s each).
- Eye 6701 (the island): BEFORE 9 vessels, 0.672 mm in the field proper of the 3 mm field by the second judge's rows,
  an island of 1.535 mm in what is saved (0.566 mm across), not solved by the solve; AFTER 0; what went: 147 pieces,
  1.535 mm, nothing added.
- Eye 6803 at 4 mm: BEFORE 34 vessels, 2.774 mm on no way in the field proper (the earlier judge: 34 and 2.77). The
  part is 0.758 mm across, 5.878 mm of superficial bed in what is saved, and it hangs on PLACES OF DRAWN VEINS ONLY
  (18 of them; my count splits it at the drawn nodes into three). That is another kind than the builder's nine cases
  ("no case holds a node of a drawn vein"). By the solve it is NOT without flow: blood runs between the venous places
  at 0.084 mm/s in the mean where its bed has 1.69, 90 % of its length below a tenth of the bed's mean; so the count
  "vessels without flow" does not see it, the graph rule does. AFTER: gone; and ONE THING ADDED: 6 pieces, 0.066 mm, an
  ascending venule (role 7, lumen 9.8 um) between beds: a tie of a venous tip that the removal left bare.
- The second judge's rows over what is saved (and less the rim) count 1 to 2 vessels on no way within 50 um of the
  saved edge in 4 of 12 small fields, before and after alike, and an "island" of 0.113 mm in the margin of eye 6803's
  3 mm field, before and after alike; my count on the graph of the built box has none of them (0 pieces in what is
  saved after the mend). So far this bears the builder's "a count that misleads".
- Test 31 as amended, by hand-made graphs (rec/test31.json): the copy's decision, the prototype's own function with
  the bound 1.0 and my function from the text agree on "a net of 0.8 mm on one node goes whole; a net of 1.2 mm
  stays, less what hangs on it". A graph more tells the two readings of the text apart: a net of 0.95 mm on one node
  with a strand with a free end that reaches beyond 1.0 mm: BY THE CODE THE NET IS LEFT STANDING (the strand widens
  its branch) and the strand itself goes; by the amended sentence ("a strand with a free end is a branch by itself")
  both go. The text is not the code there.
- Records of the copy against the text: the description has reach_mm 0.5 and wide_reach_mm 1.0 (the text: "reach_mm
  is 1.0"); it has no entry for the widest branch taken out (the text and the prototype's record have one).

## 2026-12-04 12:52 note of 12:34 read; the tools for the holes; the order of the queues
- Read NOTE_FROM_THE_COORDINATOR_1234.md at 12:48 (numbers of healthy eyes from five papers, read by the coordinator
  and a second reader; I read none of them; four things asked: the papers' own measures, the views by depth, a mask as
  wide as a picture shows a vessel beside the plain graph, and the plain question).
- jd_gaps.py (my own definition, written into its docstring): the largest circle with its centre in a window that
  holds no vessel of the view, no place inside the declared outline of the zone and none on the nerve head; THE SLEEVES
  ARE NOT BARRED (the builder barred them; my gaps are larger for it); views: superficial bed alone, all beds; four
  states by name (delivered, order B, before, order A); who made a gap; the three largest; far from a centre line;
  the closed spaces. Tried on eye 6701 at 6 mm: largest gap of the superficial bed 234 um delivered, 234 order B, 306
  before, 306 order A, at (1.63, 0.14); order B holds a net there. About the place that the bound emptied (the island):
  186 um, where 8 um stood before. Through all beds 100 um in all four states.
- A drawing of that gap looked at (pictures/gaps/e6701_orderAB.png; I am an AI vision model): a cell between a forked
  artery and veins that holds a net of about a dozen loops of the superficial bed in the delivered network and in order
  B, with three grey capillaries of round 1's bed over it, and nothing of the superficial bed in order A; the
  intermediate and the deep bed cross the place in all three.
- jd_holes.py (the papers' measures): views BY DEPTH from the layer file of the network. Measured on eye 6701 first:
  the intermediate bed lies ON the boundary of the inner plexiform and the inner nuclear layer: 47 to 49 % of its
  length is above it, 98 to 100 % above a line 15 um below it. So a device's superficial slab to that boundary holds
  the superficial bed, bed 0, the drawn vessels AND HALF OF THE INTERMEDIATE BED; the slab of Krawitz (15 um deeper)
  nearly all of it. "The superficial bed alone" is not what such a slab shows. Four views: bed1, slab, slab15, all;
  two masks: the graph, and every vessel as wide as a picture would show it (lumen + 15 um). 28 s for an eye.
- Phase B is rewritten for both orders (qB.sh): per eye the 6 mm field in four states (delivered, before, A, B), the
  nerve-head field before and after, the 3 and 4 mm fields in order B, the same tissue under A and under B, gaps,
  holes, the second judge's rows of the pattern. About 10 minutes an eye: SIX judged eyes and TWO fresh ones go
  through all of it; six more fresh eyes (6923 to 6928) get the 6 mm and the nerve-head field before and after only;
  the last eight fresh eyes (6929 to 6936) have the 3 mm and 4 mm fields of phase A only. Said here so that nobody
  reads more into the counts.
- same_tissue.py is run on what the smaller field saves; on its field proper only where that shows a difference (the
  field proper is a part of what is saved, so 0 there follows from 0 here).

## 2026-12-04 12:59 phase A is through: 22 judging eyes, 3 mm at the fovea and 4 mm about (0.5, 0), before and after
- Queue A ended 12:57 (44 minutes, 88 builds, no failure). Records: rec/build, rec/rows, rec/diff, rec/flowstat,
  rec/same; tables by code/jd_sum.py in work/tables.md, numbers in work/summary.json.
- BEFORE (the prototype as it is, without bed 0, bound 0.5 mm):
  3 mm: second judge's rows, field proper: 12 vessels, 1.010 mm on no way in 2 of 22 fields (eye 6701: 9 vessels,
  0.672 mm; eye 6927: 3 vessels, 0.338 mm); my count on the built graph: 92 pieces, 0.944 mm in the field proper of 2
  fields; 722 pieces, 7.494 mm in what is saved of 5 fields (eyes 6701, 6801, 6803, 6927, 6928). Blind ends 0.
  4 mm: second judge's rows: 132 vessels, 11.009 mm in the field proper of 5 of 22 fields (6701: 15, 1.535; 6801: 17,
  1.126; 6803: 34, 2.774; 6927: 3, 0.338; 6928: 63, 5.236); my count: 1062 pieces, 11.104 mm in the field proper of
  5 fields; 1800 pieces, 18.834 mm in what is saved of 6 fields (those five and 6935). Blind ends 0. One island
  (6701, 1.535 mm).
  So 6 of 22 judging eyes hold something on no way in what the 3 or 4 mm field saves: the three known (6701, 6801,
  6803) and THREE OF THE SIXTEEN FRESH EYES (6927, 6928, 6935). Eye 6928 is new and the largest: two parts, one on one
  node of a live vessel (0.543 mm across, 2.73 mm) and one on 4 places of drawn veins only (0.477 mm, 2.50 mm),
  5.236 mm in the field proper of the 4 mm field.
- WHY SMALL PARTS STAND UNDER 0.5 mm (eye 6927: a part 0.14 mm across on three places of drawn veins; an island of
  0.39 mm): the box of a branch counts its strands with a free end; such a branch is wider than the bound and is left
  with its strands; the last peel of the tables then takes the strands with a free end and what stays is narrower
  than the bound. The same can leave a part of under 1.0 mm standing after the mend (not seen in 44 fields).
- AFTER (the builder's frozen copy): 0 vessels on no way, 0 blind ends, 0 certain islands with length in a field
  proper, 0 one-sided parts with length in a field proper, in all 44 fields by the second judge's rows; 0 pieces on
  no way in the field proper, in what is saved and in the built box of all 44 fields by my count.
  By the solve: 5 vessels with no flow (1 in a 3 mm field, 4 in three 4 mm fields; eyes 6924, 6931, 6933; 0.12 to
  0.38 mm of superficial bed per field). THEY ARE THE SAME BEFORE THE MEND, and the mend took and added nothing in
  those fields: the pattern's own, on a way by the graph and without blood by the judges' solve. To be looked at.
- The second judge's rows over what is saved less a rim of 50 um: 25 vessels (2.0 mm) in 10 of 22 fields of 3 mm and
  40 (3.8 mm) in 14 of 22 of 4 mm AFTER the mend (before: 43 and 257); my count on the built graph has 0 pieces on no
  way in what is saved in all 44. One "island" of 0.113 mm in the margin of eye 6803's 3 mm field stands in the rows
  before and after; my count has nothing there. The builder's "a count that misleads" holds on these eyes.
- WHAT THE MEND TOOK (after against before, piece by piece): 3 mm: 722 pieces, 7.494 mm in what is saved of 5 fields
  (0.944 mm of it in a field proper), all superficial bed; 4 mm: 1800 pieces, 18.834 mm in 6 fields (11.104 mm in a
  field proper), all superficial. Parts wider than 0.5 mm among them: 0.539 and 0.566 mm (3 mm); 0.543, 0.566, 0.691,
  0.758 mm (4 mm). No lumen and no label of any other piece changed; no drawn piece changed.
- WHAT IT ADDED: ties of tips that the removal left bare: eye 6803 at 4 mm, 6 pieces, 0.066 mm, an ascending venule
  between beds, blood 1.56 mm/s by the solve (intermediate bed there 0.80); eye 6927 at 3 and 4 mm, 12 pieces, 0.134
  mm of superficial bed, 0.45 to 0.46 mm/s (superficial bed 1.62 to 1.68). Nothing else. The column 'mended' is 0 in
  every row of every network.
- THE TEXT AGAINST THE CODE on these 88 builds: my function from the text in the reading "a strand with a free end is
  an edge" decides every piece as the copy does (0 pieces otherwise, bound 0.5 and bound 1.0). In the reading of the
  amended sentence ("a branch by itself") it decides 933 pieces otherwise in 12 of 22 fields of 3 mm and 1274 in 18 of
  22 of 4 mm at the bound 0.5, and NONE in the 44 fields at the bound 1.0.
- A1 (3 mm at the fovea in 4 mm about (0.5, 0), what is saved and the field proper, after the mend): 44 comparisons,
  9,209,410 pieces held against each other, 0 without the same piece, 0 other lumen, 0 other label.
- Cost (one process a build, load about 4): 3 mm: 12.9 s in the median (16.1 at most), 372 MB (461 at most); before
  the mend 12.5 s, 383 MB. 4 mm: 16.3 s (20.7), 467 MB (519); before 16.5 s, 465 MB.
- Taken out of what is saved by the removal's own record: 3 mm 0.836 % of the length not drawn (0.356 to 1.300),
  before the mend 0.806 %; 4 mm 0.910 % (0.533 to 1.461), before 0.863 %.
- The removal's check on a box 0.3 mm smaller: 0 pieces in all 88 builds.

## 2026-12-04 13:19 phase C1 (the rules, short tests) is through; phase B runs
- No new note from the coordinator (looked 13:19; the notes are those of 10:35, 11:16, 12:09 and 12:34).
- THE TEXT AGAINST THE CODE, BYTES (rec/cols, work/c_tables.md). Three fields that the builder delivered (eye 6001 at
  3 mm and at 6 mm, eye 6002 at 3 mm):
  (a) built here by the copy as it is, fresh processes, hash seed 7: the delivered bytes (md5 of the node table, the
      segment table and the layer file equal), three of three;
  (b) built with the pieces that go decided by MY function written from the amended text: the delivered bytes, three
      of three, in both readings of a strand with a free end;
  (c) the UNCHANGED prototype with its own function at the bound 1.0 mm and my probe "no bed 0": the node table and the
      layer file are the copy's bytes, the segment table is the copy's in every column that both have (the copy has one
      column more, 'mended'), three of three;
  (d) the copy with {"dead_wide": "leave"} against the unchanged prototype with my probe: the same in every shared
      column, three of three: the builder's "order alone" is my "before";
  (e) the copy with both switches back against the prototype as delivered (eye 6002, 3 mm): see work/c_tables.md.
- A2, THE SAME BYTES: eye 6701 at 3 mm, 6803 at 4 mm, 6921 at 3 mm with hash seeds 0, 1 and 4242; 6801 at 4 mm with 1,
  4242 and one not set (random); 6702 at 6 mm and 6802 at the nerve head with 1 and 4242: node table, segment table
  and layer file the same bytes in all six fields.
- A3, THE REACH. The whole pattern built with another halo and held against the default build (what is saved), four
  fields (6701 at 3 mm, 6801 and 6803 at 4 mm, the two with the widest dead parts, 6921 at 3 mm):
  halo 1.5 mm: the same piece for piece and lumen for lumen, four of four; halo 0.8 mm: the same, four of four;
  halo 0.6 mm: the two fields with the wide dead parts the same; eye 6701: 5 lumens of the deep bed differ (0.03 um),
  up to 47 um inside what is saved; eye 6921: 11 and 15 pieces of the deep bed without the same piece and 15 lumens
  (1.4 um), up to 74 um inside what is saved; nothing in a field proper. Whose reach that is, is asked in phase C3 (the
  same halo with the delivered bound).
  The removal alone, on graphs cut inside a box built with a halo of 1.5 mm (the copy's own check, more cuts): 0 pieces
  of what is saved decided otherwise with halos of 1.2, 1.0, 0.8, 0.6 and 0.4 mm left, in all four fields.
- THE STATED SUM AGAINST THE CODE. "With prune_reach <= halo the removal cannot take out of what is saved a part that a
  larger field would keep" holds for a graph that is cut cleanly, and by the code with this room: growth is built to
  0.08 mm beyond the built box (field.py, pad_box), so a part that the cut makes dead holds a node within one link of
  that edge, and what is saved begins 1.08 mm inside it; a link is a growth step, a capillary between beds (up to
  0.06 mm) or a tie (up to 0.08 mm). So the sum is bound + one link <= halo + 0.08: it holds with 0 to 0.07 mm to
  spare, and only because of that pad. Two cases that the sentence does not cover, both the other way round (a small
  field KEEPS what a large one takes): a dead branch wider than the bound that the cut shortens to under the bound
  goes in the small field and stays in the large one; a dead part that the cut turns into an island wider than the
  bound keeps its small twigs. Neither was seen.
- Phase B began 13:11. Eye 6701 through (5 minutes; its 6 mm networks were there). First reading of the two orders on
  that eye (work/order_tables.md): both orders leave nothing on no way; order A takes 1.04 / 8.34 / 16.47 mm of
  superficial bed in the field proper of the 3 / 4 / 6 mm field that order B keeps (0.39 / 1.79 / 1.74 % of the
  superficial bed there); in network B that part runs at 0.66 to 0.71 of its bed's mean speed with 54 to 58 % of its
  length below a tenth of it (the bed around: 17 to 18 %) and 4 % without any flow.

## 2026-12-04 13:22 note of 12:49 read
- Read NOTE_FROM_THE_COORDINATOR_1249.md at 13:21 (a tool, no finding: the instrument model of the package's side
  branch can take a saved network; unfinished, presets not fitted, no residual motion: a look, not a measurement).
  Taken up as a look only: eye 6701 at 6 mm in order A and in order B, built with the prototype's own solve
  (flow=True) so that slow blood shows more weakly, one scan each with the preset plex_6mm; queued at the end of
  phase C3 (code/jd_render.py is the coordinator's render_one.py with the pictures saved as arrays; nothing is
  written into the worktree). Any reading of such a picture will be an AI vision model's and is said to be.
- The last peel after the removal (assemble.tables): BEFORE the mend it takes links in 37 of 47 builds (42 in the
  median, 283 at most); AFTER the mend it takes none in 48 of 48 builds so far.

## 2026-12-04 13:36 phase B: eyes 6701, 6801, 6803 through; drawings looked at
- No new note (looked 13:36). Phase B takes 8.5 to 10 minutes an eye.
- The two orders, three eyes (work/order_tables.md): both orders leave 0 on no way, 0 blind ends in every field (3,
  4, 6 mm) by the second judge's rows and by my count. Order A takes and order B keeps, superficial bed in the field
  proper: 3 mm 0.38 / 1.04 / 4.03 mm; 4 mm 6.8 / 8.3 / 8.4 mm; 6 mm 16.5 / 16.8 / 18.9 mm (1.6 to 2.0 % of the
  superficial bed of the 6 mm field). In network B that part runs at 0.34 to 0.71 of its bed's mean speed with 33 to
  58 % of its length below a tenth of it (the bed around: 15 to 18 %). In the 4 mm field of eye 6803 18 % of it has no
  flow at all, in the 6 mm field 2 %: a capillary of round 1's bed that leaves the field is cut there, and what hangs
  on it stands. Order B keeps the wide parts of eyes 6801 and 6803 (0.69 and 0.76 mm); it takes the island of 6701.
- A1 under B so far: 9 comparisons (3 in 4, 3 in 6, 4 in 6; three eyes), 3,008,902 pieces, 0 without the same piece,
  0 other lumen, bed 0 among them.
- The second judge's rows of the pattern, 6 mm, three eyes (work/mnet_tables.md): the intermediate and the deep bed are
  the same to the last digit in all four states. Superficial bed, ring 0.5 to 1.4 mm: 26.71 (delivered), 26.70 (B),
  26.58 (before), 26.56 mm/mm2 (A). Over tiles of 0.3 mm of the 6 mm field: mean 24.31 / 24.30 / 23.94 / 23.83
  mm/mm2, SD over mean 0.400 / 0.401 / 0.423 / 0.431; the emptiest tile 0.93 / 0.93 / 0.58 / 0 mm/mm2. Loops at 2 mm
  nasal: before and after the same (nothing of the mend lies in that window in these eyes).
- The holes in the papers' terms, three eyes (work/holes_tables.md). Deficits beyond 30 um, whole 6 x 6 mm:
  superficial bed alone 13 to 15 %; a device's slab to the IPL/INL boundary: delivered 3.05 %, order B 3.06 %, order
  A (no bed 0 at all) 4.99 %, order A with round 1's bed 0 laid over it (a probe) 3.16 %; the paper (pictures) 9.85 %.
- Drawings looked at (I am an AI vision model; pictures/gaps): eye 6801, about (0.56, -2.18): a cell bounded by
  arteries on three sides; delivered and order B hold a net of about fifteen loops of the superficial bed in it, with
  capillaries of round 1's bed 0 across; order A holds nothing of the superficial bed in the whole cell (a circle of
  297 um fits, the empty cell is about 0.6 by 0.7 mm); the intermediate and the deep bed cross it in all three.
  Eye 6803, about (1.38, 1.95): a strip between two arteries in which a drawn vein forks into two twigs; delivered and
  order B hold a net of the superficial bed about the twigs (the part on veins only); in order A the net is gone and
  THE TWO DRAWN VENULES STAND IN A STRIP WITHOUT SUPERFICIAL CAPILLARIES, about 0.9 by 0.3 mm (a circle of 311 um).
- Added to phase C3: the blood in those two wide parts under order B, by themselves (jd_flowstat.py --box), to set
  beside what the judge of the mended bed measured in the same parts under "revive" (0.024 and 0.157 mm/s; read from
  that judge's report, not checked by me).

## 2026-12-04 14:00 THE SECOND JUDGE OF THIS STAGE TAKES OVER (the first was cut with the session at about 13:54)
- Read NOTE_FROM_THE_COORDINATOR_1357.md (I am the second judge of the stage; the queue of the first runs on and is
  not to be stopped or doubled), and again the notes of 10:35, 11:16, 12:09, 12:34 and 12:49. Read this log from its
  first line to 13:36.
- Looked with ps at 13:59: code/chain3.sh (pid 3346) is alive and is in qC2.sh (pid 21247; phase C2, the tries to
  break the mend, at the cuts through the patch of eye 6803). qB.sh for the six judged eyes has ended: rec/done holds
  A_e* for all 22 judging eyes and B_e6701, B_e6702, B_e6801 to B_e6804. Still in the chain after C2: qB.sh 6921 6922,
  qBlite.sh 6923 to 6928, qC3.sh. I start no queue beside it; what I compute myself runs under the same lock
  (work/.lock), one process at a time, nice 15.
- Another stage (octa/round3/both/judge) runs its own queues on the machine since about 13:37; load 3.2 at 13:59,
  13 GB available, 11 GB of disk free; this folder holds 267 MB.
- What I take over from the first judge without measuring it again will be named as taken over.

## 2026-12-04 14:16 second judge: what was read and checked, two queues of my own, first results
- No new note (looked 2026-12-04 14:16; the newest is that of 13:57).
- READ AND CHECKED BY MYSELF (not taken over): own.py and jd_build.py of the first judge line by line; the copy's
  wire._no_blood, tree_of_blocks, _decide and prune_dead; sprout.chains ("a node is a junction when it has other than
  two pieces or is held": so a node with ONE piece ends its strand, a strand with a free end is an edge of the graph, a
  block of one edge, and its box widens the branch it hangs on: the first judge's reading of 12:14 and 12:30 is right,
  the amended sentence and the builder's design 4, item 3 are not the code); the specification's step 11, test 31 and
  the signature of 9.2 (it returns strands, widest_branch_mm, left, left_length_mm: no width per strand); the record of
  the copy (reach_mm 0.5, wide_reach_mm 1.0, no entry for the widest branch). The first judge's block search is held
  against networkx by its own text checks: its function from the text, with that search, decides every piece as the
  copy does (which uses networkx) in every build where it was asked.
- THE FIRST JUDGE'S FIELDS "THE EDGE OF THE TISSUE" (C2 c: 3 mm about (-4.3, 0), (0.8, 4.0), (0.8, -4.0), (-3.6, 3.2)
  of eye 6802) ARE NOT AT THE EDGE: the finely meshed tissue of the engine is an ellipse with SEMI-axes of 11.2 and
  8.8 mm about the fovea (plexus.PARAMS fine_axes). They are fields of the mid-periphery, which is worth having, and
  they are named so from here on. My queue sj2 builds the edge: 3 mm fields at the limit of what the specification's
  check_field accepts (0, 6.5), (0, -6.5), (-8.8, 0), (8.8, 0) and its "temporal field" (-4.24, 4.24), eyes 6802 and
  6922, the mended copy with the second judge's rows, the prototype as it is for what the mend takes there.
- C2 of the first judge's queue ended 14:10 (records under rec/; tables in work/c_tables.md, run again by me at 14:14):
  edges through the two wide parts (16 fields of 3 mm held against a 5 mm field): 0 on no way in every field proper and
  in what is saved by the count on the built graph; the same tissue in all eight pairs (808,550 pieces, 0 without the
  same piece, 0 other lumen; first written here as 798,550, a slip of my addition, corrected 14:17). The fovea at the edge and in the corner of the field, eye 6927 (largest zone of the 22)
  and eye 6702 (smallest): 0 on no way, the same tissue in six pairs. Four fields of the mid-periphery (the "edge"
  fields): 0 on no way; the mend takes nothing there that the old bound left (the same number of rows before and
  after). A 12 mm field of eye 6803 in four tiles of 6 mm: 0 on no way, 0 blind ends, 0 islands in every tile's field
  proper; the strips that two tiles both save are the same piece for piece (five pairs, 152,438 pieces).
- MY QUEUE sj1 (code/sj1.sh; under the same lock): the ties that the mend adds, drawn (code/sj_look.py: every piece a
  line as wide as its lumen); and the candidate that was set aside (the copy's switch "join") on judging eyes, with the
  second judge's solve. A FAULT OF MINE: the titles of the marked drawings held "=" and my reader parted title and
  prefix at the first one; the marked drawing of eye 6927 failed; the reader now parts at "=/" and that drawing is made
  again in a later queue.
- JOINS ON JUDGING EYES (rec/flowstat/sj*.json; 6 mm fields, so that no part is cut by what is saved):
  eye 6801, the part on one node of a live vessel (428 pieces, 4.50 mm): policy "lack" makes 7 joins in the built box;
  the part runs at 0.180 mm/s in the mean (median by length 0.117) where the superficial bed of the field has 1.776;
  62 % of its length below a tenth of the bed's mean, 12 % below a hundredth, none without flow. Policy "both" (11
  joins): 0.037 mm/s, 99.6 % below a tenth, 40 % below a hundredth.
  eye 6803, the part on places of drawn veins only (558 pieces, 5.88 mm): policy "lack" (5 joins): 1.136 mm/s in the
  mean, median by length 0.135, where the bed has 1.601; 53 % of its length below a tenth, 14 % below a hundredth.
  So the builder's reason for setting the joins aside (on a way by the graph, blood that all but stands in more than
  half of the length) IS REPRODUCED on two judging eyes.
- Drawings looked at (I am an AI vision model; pictures/sj): eye 6927 about (-0.50, 1.30), before and after: two drawn
  venules cross a drawn artery into a place between two arteries; before, a small net of the superficial bed hangs
  between their two tips (on places of veins only); after, the net is gone and each tip carries one short straight
  piece into what stands. Eye 6801 about (0.45, -2.07): a cell between arteries about 0.5 by 0.6 mm; with the frozen
  rule it holds no superficial capillary at all, only a thin drawn arterial twig whose vessels go down to the deeper
  beds; with the joins a net of about twenty loops in two lobes hangs in it on two short stubs. Eye 6803 about
  (1.52, 2.0): the strip between two arteries with the forked vein; with the frozen rule the two drawn venules stand
  alone in a strip of about 0.9 by 0.3 mm without superficial capillaries; with the joins a net of about thirty loops
  about the venules and ONE join at its east end, a ruler-straight piece of 0.1 mm that crosses under the artery: that
  join reads as a mend, the two stubs of eye 6801 do not stand out from the pattern's own short vessels between beds.
- ORDER B WITH THE MENDED BED, read in its code (octa/round3/nfl2/build/proto/nfl.py; nothing built): the mended bed
  is laid "after net.finish, wire.prune_dead and wire.tie_bare_tips" and READS what the removal left standing
  (nfl.left_standing; usable = standing if revive else standing and not dead). A piece of it is made only on an ear
  between two feet on vessels that lie on a way. So with "revive" off no piece of it can put a dead part on a way,
  and a removal that ran after it would decide beds 1 to 3 as without it: order B with the mended bed is order A
  unless "revive" is on, and "revive" on is what its judge measured (blood at 0.024 and 0.157 mm/s in the two wide
  parts where the bed around has 0.69 and 0.67; that judge's numbers, not checked by me).

## 2026-12-04 14:28 second judge: my hand-made graph; the edge of the tissue; counts from all records
- No new note (looked 2026-12-04 14:28).
- MY OWN HAND-MADE GRAPH (code/sj_fixed_point.py, rec/sj/fixed_point.json), through the copy's wire._decide ("remove",
  1.0) and the prototype's wire._no_blood (reach 1.0): a way artery - n1 - n2 - vein; on n1 a long thin loop 0.906 mm
  across (under the bound); on the far end of the loop a strand with a free end of 0.3 mm. FIRST APPLICATION: the loop
  is LEFT STANDING (its branch with the strand is 1.204 mm across), the strand goes. SECOND APPLICATION on what the
  first left: the loop goes (12 pieces). Both functions the same. So (1) the amended sentence "a strand with a free
  end is a branch by itself" is not the code, as the first judge found with another graph; (2) THE RULE AS CODED IS NOT
  A FIXED POINT: what it leaves standing can be something that it would take if asked again. On real builds of the
  frozen copy this was not seen: my count finds nothing on no way in the built box of 130 of 131 builds (the one
  is the edge field below), so a second application would have had nothing to take in them.
- FROM ALL RECORDS of builds of the frozen copy as it is (default parameters, no probe; 127 at 14:21, more since):
  pieces of the ring about the avascular zone taken out: 0 in 122 builds, 19 to 34 in five, and those five are the
  fields in which the built box cuts the zone (the fovea on the edge of the built box: the first judge's cut and
  zone fields); every one of those pieces is at least a halo outside what is saved, and the fields hold the same
  tissue as their reference. The removal's own check on a box 0.3 mm smaller: 0 pieces in every build with the default
  halo; 1, 9 and 1 pieces in three builds with a halo of 0.6 mm (which is what that check is for).
  The last peel of blind ends (after the removal; it has no bound) takes NO link in 130 of 130 builds of the frozen
  copy; before the mend (no bed 0, bound 0.5) it takes links in 58 of 72 builds (median 60, most 283), under order B
  in 20 of 20 (median 80, most 149), in the delivered pattern in 8 of 8 (median 184). Row 24 of work/text_table.md
  is corrected for it.
  Cost (seconds of the build alone; peak memory; load 3 to 5 on four processors): 3 mm 11.0 s in the median (16.7 at
  most), 367 MB (461); 4 mm 16.4 s (25.5), 467 MB (519); 4.5 mm at the nerve head 15.0 s (18.3), 461 MB (470); 6 mm
  23.6 s (32.2), 571 MB (607); the removal itself with its check 1.3 / 2.7 / 3.0 s in the median, 5.4 s at most.
- THE EDGE OF THE FINELY MESHED TISSUE (queue sj2, eyes 6802 and 6922, 3 mm fields at the limit of what the
  specification's check_field accepts; rec/build/sjedge*.json, rec/rows/sjedge*.json): after the mend 0 vessels on no
  way, 0 blind ends, 0 islands in the field proper of all ten fields by the rows, 0 pieces on no way in what is saved
  by my count. Before the mend (no bed 0, bound 0.5) the nasal field of eye 6802 (about (8.8, 0)) holds 266 pieces,
  2.73 mm of the superficial bed on no way in what is saved (105 pieces, 1.08 mm in the field proper), one part on 7
  places of drawn veins only; the mend takes it.
  ONE FIELD LEAVES A DEAD PART STANDING IN ITS HALO AFTER THE MEND: eye 6922, about (-8.8, 0): 17 vessels, 2.64 mm by
  the removal's record (307 pieces, 3.09 mm by my count), superficial bed, on places of drawn veins only, at x -11.24
  to -10.82, y -1.38 to -0.86: at the rim of the ellipse (semi-axis 11.2 mm), 0.12 mm outside what the field saves.
  Queue sj4: two fields of 1.5 mm that check_field accepts and whose saved corner comes nearest to that place (about
  (-9.70, -0.25) and (-9.745, 0)) hold nothing on no way, in what is saved or in the built box: there the same
  tissue is decided otherwise (a matter of the halo; nothing of it is saved in any of the three fields). A PROBE, a
  1.5 mm field about the part itself ((-10.9, -1.1); no field that check_field accepts), does not build at all: the
  prototype stops with "ValueError: zero-size array" where it grows the intermediate bed. That is the prototype's,
  not the mend's; the port has check_field for it.
- Copies checked by me with diff -rq at 14:26: judge/proto_0 = octa/round3/combined/proto (but for a __pycache__
  there), judge/proto_m = dead/build/proto, the builder's proto0 = combined/proto; judge/code_b = the second judge of
  round 3's code file for file, with three scripts of the judge of the mended bed beside them.

## 2026-12-04 14:34 second judge: queues sj1 to sj4 are through
- No new note (looked 2026-12-04 14:34; the list of the folder is unchanged since 13:57).
- A correction: the entry of 14:28 says "130 of 131 builds". Counted by script (code/sj_digest.py, work/sj_digest.txt)
  at 14:33: 138 builds of the frozen copy as it is; my count finds a piece on no way in the built box of ONE (the edge
  field of eye 6922), in what is saved of NONE; the last peel takes a link in none of the 138.
- THE CANDIDATE "FEED" on two judging eyes (6 mm, the second judge of round 3's solve): eye 6801, 17 joins (8 from
  the artery): the part runs at 7.54 mm/s in the mean (median by length 5.15) where its bed has 1.80: 4.2 times the
  bed; eye 6803, 13 joins (7 from the artery): 3.64 mm/s (median 2.40) where the bed has 1.60: 2.3 times. The
  builder's "3 to 12 times too fast" is reproduced in kind, at the lower end.
- THE JOINS, all three policies, two wide parts and the island (rec/flowstat/sj*.json): eye 6701 (island, 1.67 mm,
  2 joins under arteries): 0.310 mm/s where the bed has 1.580; 17.5 % of its length below a tenth of the bed's mean
  (the bed itself 19.3 % below a tenth of its own mean). So one of three joined parts runs, slowly; the two wide
  parts all but stand in more than half of their length (14:16).
- WHAT IS A VESSEL ON A WAY BY THE GRAPH THAT CARRIES NOTHING IN THE SOLVE (first judge: 5 such vessels in 44 fields
  after the mend, the same before)? Eye 6931 at 4 mm (code/sj_roots.py, rec/sj/roots_e6931_m4.json): of its 588
  arterial roots exactly two have no point of the solve's grid of 20 um nearer to them than to another root, so they
  receive no inflow; they are the artery ends of the two vessels without flow, and each has another root 9.3 to
  10.3 um away (the median root has its nearest neighbour at 23 um). So it is the solve's reading (two roots nearer
  than its grid), not a vessel on no way, and not the mend's. The three such vessels of two other eyes were not
  looked at.
- A CHECK ON THE FIRST JUDGE'S DEFICITS by a raster of my own (code/sj_far30.py; eye 6801, 6 mm, after): share of
  the field beyond 30 um of a centre line: superficial bed alone 11.445 % (first judge 11.426 %), the slab to the
  boundary of IPL and INL 4.402 % (first judge 4.382 %). Reproduced to 0.02 points.
- Drawings looked at (AI vision model; pictures/sj): the ties of eye 6927 with marks: two ties, one from each bare
  venule tip, each about 0.06 mm, nearly straight, of venule calibre (9.7 um); one crosses the edge of the drawn artery
  to the bed beyond, the other runs back beside its own venule to a capillary 0.03 mm away, a hairpin. The tie of eye
  6803: a stub of 0.066 mm from the venule tip to the intermediate bed, like the pattern's other vessels between beds
  beside it. The first judge's gap drawing of eye 6804 (pictures/gaps/e6804_orderAB.png): the circle of 306 um that
  order A leaves held a sparse twig of the superficial bed in the delivered network and in order B, on capillaries
  of round 1's bed; the two deeper beds cross the place alike in all three.

## 2026-12-04 14:56 second judge: all 22 eyes at 6 mm; both orders on eight eyes; the first judge's queue is in its last third
- No new note (looked 2026-12-04 14:56: the newest is still that of 13:57).
- THE FIRST JUDGE'S QUEUE: phase B ended 14:40 (eyes 6921 and 6922 through all of it: now EIGHT eyes in all four
  states); the short form of phase B runs for 6923 to 6928 since 14:40 (6923 and 6924 through); phase C3 follows.
  The summaries were run again by me at 14:44 (work/order_tables.md, gaps_tables.md, holes_tables.md, mnet_tables.md).
- MY QUEUE sj5 (14:36 to 14:47): the 6 mm field of the eight fresh eyes that had none (6929 to 6936): the mended copy
  with the rows and the count on the built graph; the prototype as it is (no bed 0, bound 0.5) for its record. AFTER:
  0 vessels on no way, 0 blind ends, 0 islands in the field proper of all eight; 0 pieces on no way in what is saved
  and in the built box. BEFORE: two of the eight hold a part on no way that their 3 and 4 mm fields did not show or
  showed only in the margin: eye 6931 (0.72 mm across by my count, 3.22 mm in what is saved, 2.68 mm in the field
  proper, on one node of a live vessel) and eye 6935 (0.73 mm across, 4.73 mm, all in the field proper). In both the
  removal's record has a little of the INTERMEDIATE bed on the dead branch (0.06 and 0.21 mm) and in eye 6931 a
  vessel between beds (0.002 mm): the first pieces on no way that are not of the superficial bed.
  So with the 6 mm fields SEVEN of the 22 judging eyes hold something on no way before the mend (6701, 6801, 6803,
  6927, 6928, 6931, 6935), and none after it.
- THE TWO ORDERS ON EIGHT EYES (first judge's builds; work/order_tables.md): both leave nothing on no way in 24 fields
  each. Order A takes and order B keeps, superficial bed in the field proper: 0.71 mm in the median at 3 mm (0 to
  4.03), 5.46 at 4 mm (3.32 to 8.43), 10.92 at 6 mm (6.19 to 18.88): 0.26 / 1.12 / 1.28 % of the superficial bed of
  the field. In network B that part runs at 0.51 of its bed's mean speed (0.23 to 0.84; 6 mm), half of its length
  below a tenth of the bed's mean (0.50; 0.33 to 0.59) where the bed around has 0.16; 2 % without any flow (to 14 %;
  at 4 mm 8 %, to 24 %). The same tissue under B: 24 comparisons, 0 differences, round 1's bed among the pieces.
- FROM THE RECORDS (work/sj_digest.txt, 14:52): 151 builds of the frozen copy as it is: the last peel takes a link in
  none; a piece on no way in the built box of one (the edge field), in what is saved of none. Order B, 24 builds: the
  last peel takes links in 23 (median 78, most 149); a piece on no way in the built box of 3 (two 6 mm fields and one
  3 mm field: 24, 55 and 75 pieces), in what is saved of none.
- THE COUNT OVER WHAT IS SAVED again: the rows find 18 vessels (2.12 mm) "on no way" over what the 6 mm field of eye
  6936 saves and 8 (0.94 mm) less the rim of 50 um; every one lies within 0.1 mm of the saved edge (intermediate and
  deep bed); the count on the built graph has none. The deepest case seen (eye 6921, 4 mm field, four vessels of the
  deep bed up to 0.25 mm inside the saved edge) lies in the field proper of that eye's 6 mm field, where the rows
  find nothing on no way, and the 4 mm field's pieces are the 6 mm field's (200,350 pieces, 0 without the same piece).
- Sections of the findings are being written under work/sf_*.md and will be put together when the queue has ended.

## 2026-12-04 15:18 second judge: the short form of phase B is through; C3 parts 0 to 2
- No new note (looked 2026-12-04 15:18).
- The short form of phase B ended 15:07 (eyes 6923 to 6928: 6 mm and the nerve head before and after). Summaries run
  again 15:09 (work/sj_fault.md, fault_tables.md, tables.md, sj_digest.txt). THE FAULT, ALL 22 EYES:
  3 mm: before 12 vessels, 1.01 mm on no way in the field proper of 2 of 22 fields (rows); 722 pieces, 7.49 mm in what
  5 fields save (count on the built graph). 4 mm: 132 vessels, 11.01 mm in 5 of 22; 1800 pieces, 18.83 mm in 6.
  6 mm: 256 vessels, 21.48 mm in 5 of the 14 fields with a file before the mend; 2800 pieces, 29.43 mm in what 7 of
  22 save (eyes 6701, 6801, 6803, 6927, 6928, 6931, 6935; eye 6928 holds three parts, 7.88 mm, one of them an island
  of 0.53 mm that its smaller fields do not reach). Nerve head, 14 eyes: nothing in a field proper; 220 pieces, 2.29 mm
  in the margin of one (6803). AFTER: 0 vessels on no way, 0 blind ends, 0 islands with length in a field proper in
  all 86 fields (22 + 22 + 22 + 14 + 6 odd); 0 pieces on no way in what is saved of every build.
  By the solve 8 vessels of 7 eyes carry nothing after the mend (0.08 to 0.37 mm each); every one is there before it.
  Bare tips of drawn vessels in the field proper: 0 in every macular field; 34 to 57 per nerve-head field, the same
  before and after.
- The same tissue, the frozen copy, all pairs of the judging eyes: 86 comparisons (each both ways), 9,548,692 pieces
  of the smaller fields, 0 without the same piece, 0 other lumen, 0 other label; with the 19 pairs of the tries to
  break it 105 comparisons, 11,191,791 pieces. Order B: 24 comparisons, 3,977,572 pieces, 0 differences.
- C3 PART 0 (whose reach with a halo of 0.6 mm): the prototype with the DELIVERED bound (no bed 0, 0.5 mm) built with a
  halo of 0.6 mm against 1.0 differs in the same pieces and lumens as the mended copy did (eye 6701: 5 lumens, 0.03 um,
  up to 47 um inside what is saved; eye 6921: 11 and 15 pieces and 15 lumens, up to 74 um inside): growth's reach, not
  the removal's.
- C3 PART 1 (the builder's "the seam"): the prototype without sleeves (sleeve_scale 0, no bed 0, bound 0.5), 4 mm
  fields of eyes 6801, 6803, 6701, records only: nothing on no way in what is saved or in the built box of any of the
  three (with sleeves 442, 558 and 147 pieces), the part on drawn veins only and the island among them; the length
  not drawn in what is saved grows by 10 to 14 %. The builder's reading holds on parts of kinds that its cases lack.
- C3 PART 2 (spot checks on shaping eyes): eye 6911 at 4 mm before the mend: two parts, 0.572 and 0.622 mm across,
  3.69 and 3.09 mm, each on one node of a live vessel (the builder: 0.57 and 0.62 mm); after: nothing. Eye 6916 at
  6 mm after the mend: a dead part in the halo, 11 vessels and 1.913 mm by the removal's record (the builder: 11
  vessels, 1.9 mm), on 3 places of drawn veins only, about (4.9, 4.3), none of it saved. Both as the builder says.
- The machine is slower since about 15:10 (3 mm builds of 15 to 33 s where the median of the day is 10.8 s; load
  about 6): the times of these builds are not the mend's.

### 15:58 UTC (second judge): the end of the first judge's queue; a reading of the findings; a correction of my own

- Coordinator's notes looked for at 15:33 and at 15:57: none newer than 13:57.
- The first judge's chain ended at 15:27:47 (C3 parts 3, 5 and 4). PART 3, fields away from the macula (3 mm about
  (-3.0, 2.0) and (2.6, 3.0), six eyes): 0 / 0 / 0 in all twelve, nothing in what is saved or in the built box. PART 5,
  the two wide parts under order B by the solve (6 mm): eye 6801 1.395 mm/s against 1.633 of its bed, 11 % of its
  length below a tenth of the bed's mean; eye 6803 0.417 against 1.440, 40 % below a tenth, 8 % below a hundredth.
  PART 4, the instrument model for eye 6701 in both orders: looked at by me in two crops (an AI vision model's look):
  capillaries near the noise at 12 um a pixel, the place of the largest gap a little darker in order A; nothing
  concluded.
- findings.md assembled at 15:29 and read through. Slips found and mended in the sections: three islands at 6 mm,
  not one; eleven parts, not ten; 176 builds, not 138; the load was 3 to 8.
- A CORRECTION OF MY OWN, found in that reading (15:36). I had written that the edge field of eye 6922 keeps "a dead
  part wider than the bound" in its halo and that the rule's failure to be a fixed point "was not seen on a real
  build". The judge's count gives that part as 0.67 mm across, under the bound. So I held the copy's own decision in
  the process (code/sj_left.py: wire._decide kept, the widths as the rule measures them, and the same function called
  again on the graph without the links that went). Result: the branch is 1.51 mm across with all that hangs on it;
  the rule takes a smaller branch on it (0.71 mm across, 1.60 mm) and leaves 2.64 mm standing that are 0.81 mm
  across; ASKED AGAIN, THE SAME RULE TAKES ALL OF IT. The same in the builder's own case (shaping eye 6916, 6 mm:
  whole branch 1.03 mm, 1.91 mm left that are 0.77 mm across, all of it goes when asked again). So the rule is not a
  fixed point on real graphs at the bound of 1.0 mm either, in both builds where it left anything.
- Queue sj6 (15:38 to about 16:00, records only, rec/left): the rule's own measure in the 6 mm fields of the judging
  eyes and in the ten edge fields. The widest dead branch with a piece in what a macular field saves: 0.760 mm (eye
  6803); in an edge field 0.879 mm (eye 6802, nasal), 0.12 mm under the bound. Every built box holds 1 to 8 dead
  branches wider than 0.5 mm, most of them in the halo, where the cut of the box makes them.
- Queue sj7 (15:48 to 15:52): the tile of 6 mm about (3, 3) of eye 6916, which has the place of the builder's own
  case (about (4.9, 4.3)) in its field proper: 0 / 0 / 0, nothing on no way in what is saved or in the built box, no
  dead branch wider than 0.5 mm at that place, before the mend neither. In the 6 mm field the part lies at x 4.63 to
  5.08, outside the box to which that build grows its beds (4.48 with the pad). The builder's case is the edge of a
  box. So my fear that a tile would save a part left standing was tested and is not borne out.

### 16:02 UTC (second judge): the last measurements, the findings, the folder

- Coordinator's notes looked for at 16:02: none newer than 13:57.
- Queue sj6 ended at about 15:59: 34 builds with the copy's own decision held (rec/left; table work/sj_left.md).
  6 mm fields of all 22 judging eyes: 90 dead branches wider than 0.5 mm in the built boxes, 12 of them with a piece
  in what the field saves (in the 7 eyes with the fault, 0.51 to 0.76 mm across), none wider than 1.0 mm; of the 78
  in the halos alone 76 reach to within 0.1 mm of the edge of the built box or beyond it (the cut of the box). Ten
  edge fields: 25 branches wider than 0.5 mm, 2 with a piece in what is saved (0.879 mm, eye 6802 nasal; 0.502 mm,
  eye 6922 nasal), one wider than 1.0 mm (1.51 mm, eye 6922 temporal, in the halo, 0.29 mm inside the built box).
  The rule asked again: it takes something in 2 of 34 builds (all that it had left), nothing in the other 32.
- The frozen copy now has 177 builds by the judges (the tile of eye 6916 is the last): nothing on no way in what is
  saved of any; something in the built box of two.
- findings.md written again from the sections (code/sj_fill.py, code/sj_assemble.py): 108,562 characters. What
  changed against the assembly of 15:29: the fixed point on real graphs (7.2, 8, 10, 11), the widths by the rule's
  own measure (2.1, 2.3, 8), the builder's own case as the cut of a box (8, 9), and the slips named above.
- The test networks that were left (the first judge's five builds with the default halo for the halo tests, my tile)
  are dropped; their records stay. The folder holds 235 MB, 190 MB of them the cache of grown eyes; no network.
- Nothing of the builder's, of the other stages, of the specifications or of the repository was changed. No real
  picture was opened, no ROSE data, no web request.
