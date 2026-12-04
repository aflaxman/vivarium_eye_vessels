# Log of the judge of the stage 'both mends together', octa/round3/both/judge

All times UTC, read from the clock (date -u) in the step in which the entry was written.

## 12:58 4 December: start
- Folder made; no log of my own existed: a first start.
- Notes from the coordinator in octa/round3/both/: none. Read the five in octa/round3/dead/ (10:35, 11:16, 12:09,
  12:34, 12:49) and the six notes of the task text (written 12:51).
- WHAT I FOUND WHERE THE COPY SHOULD BE: octa/round3/both/build/ holds one file, log.md, 546 bytes, one entry
  ('12:52 start'). No design.md, no spec_steps_amended.md, no proto/, no code/, no networks/. The task text gives
  the builder's summary as 'null'. And octa/round3/dead/judge/ has no findings.md: its log was last written at
  12:52 and its queue (code/qC1.sh) runs.
- Machine: load 2.8 on four processors, 12 GB of disk free, 13 GB of memory available.

## 13:09 what I do about the missing copy; a probe of my own; it gives the two stages' networks
- Looked at octa/round3/both/build/ again at 12:58, 13:00, 13:03 and now: still the one log entry of 12:52:31; nothing else.
  THERE IS NO COPY TO JUDGE. I cannot tell from here whether the builder is still at work or ended; I look again about
  every twenty minutes, and if a copy appears I hold it against what follows.
- HYPOTHESIS/PLAN: what the coordinator needs of this stage is both orders built WITH THE MENDED BED and measured on eyes
  that no rule was shaped on. A judge can make that measurement with a probe of its own (the judge of the removal did
  the same with a probe for 'before'). So: a merged copy in judge/proto/ (MY OWN; nobody checked it; it is no delivered
  copy and no text of steps), held against the two stages first, then both orders on judging eyes. Every decision that
  laying the bed first needs is MINE here and is named as such.
- Read: the builder's findings and amended step 11 of the removal (dead/build), the log of its judge (to 12:52), the
  structured report of the judge of the mended bed (report.json, all), the diffs of both copies against
  combined/proto (assemble, beds, field, wire, hashing; nfl.py's head, interfaces and the place where it writes its pieces).
- THE PROBE (judge/proto): the frozen copy of the removal (dead/build/proto, every file) + nfl.py and hashing.py of the
  mended bed + diff3 of assemble.py and wire.py (no conflict) + beds.py with both blocks + field.py with the bed's
  call in two places. Switches: bed0 'none' | 'before' (round 1's) | 'mended'; bed0_order 'after' | 'first';
  bed0_in_graph 'stays' | 'may_go' (order 'first' only); nfl.revive (False by default here). Three things I had to add
  that neither copy has: (1) net.left_on_no_way is set by the MENDED removal too (nfl2 set it in the delivered function
  only); (2) a flag per link 'made by the mended bed' (net.bed0_made), because the bed's links and ties carry the label
  'between beds' (bed 4), not bed 0, and the removal's 'stays' is 'bed == 0': without the flag the bed's links and ties
  would be among what may go while its capillaries stay; (3) a record wiring.bed0_in_the_graph (what of the bed and of
  the other beds is on no way once the removal has run; nothing is decided by it).
- Seeds: 7101 to 7124 are named in no .md/.py/.sh/.txt of the scratchpad and no eye71*.pkl exists. I take 7113 to 7124
  as my fresh eyes (the judge of the removal may still take 7101 on).
- HELD AGAINST THE TWO STAGES (each build a fresh process with its own PYTHONHASHSEED):
  * {'bed0': 'none'} on eye 6001 at 3 mm: nodes, segments and layers BYTE FOR BYTE the removal stage's
    dead/build/networks/eye6001_3mm_fovea (13.9 s, 379 MB).
  * {'bed0': 'mended', 'bed0_order': 'after', 'dead_wide': 'leave', 'nfl': {'revive': true}} on eye 6001 at 3 mm and on
    the nerve-head field of eye 6003 (4.5 mm; the field with a patch left standing, 2.01 mm in what is saved): every
    column of nodes and segments equal to nfl2/build/networks (nodes byte for byte; the segments have the removal
    stage's column 'mended' more), layers equal (17.9 s, 512 MB; 25.6 s, 644 MB).

## 13:18 note of 13:12 read; first looks; the queue
- Read NOTE_FROM_THE_COORDINATOR_1312.md in octa/round3/both/ at 13:17 (the first builder ended on an error of the
  service; GO ON WITH THE PROBE; a new builder writes into both/build/ from 13:12, its copy is complete when
  both/build/design.md exists: then hold my probe against it on three fields, else say that I did not see it; eyes
  7113 to 7124 and the judging eyes of the removal's judge; 7101 to 7112 are left for the later judge; under
  'not_checked': no copy of a colleague was judged). The builder's log has a second entry (13:14): it will not read
  my proto/ before its own decisions stand.
- The judge of the removal has no findings.md yet (looked 13:09, 13:17).
- Fresh eyes 7113 to 7118 grown into judge/cache (9 to 10 s each). The other eyes are LINKS into the caches of
  nfl2/judge, dead/judge and dead/build (my copy of grow.py refuses to grow through a dangling link).
- FIRST LOOK, eye 6803 at 4 mm about (0.5, 0) (the judging eye with the patch of 0.76 mm), fresh processes:
  order AFTER (A: removal 1.0 mm without a bed, ties, mended bed, revive off): 19.6 s, 559 MB; taken out of what
    is saved 23.16 mm; nothing left on no way; tips bare when the pattern ties 107, tied 80, left to the bed 27.
  order FIRST, the bed stays (F): 24.5 s, 548 MB; taken 8.11 mm; AFTER THE REMOVAL 319 PIECES OF THE BED (2.70 mm; 149
    pieces, 1.22 mm in what is saved; widest branch 0.27 mm) LIE ON NO WAY: the bed landed on something that then went.
  order FIRST, the bed may go (G): 24.5 s; taken 9.34 mm (1.22 mm of it the bed's own); nothing on no way.
  The second judge's rows (jd_rows.py of the removal's judge, unchanged): A: 0 on no way, 0 blind, 0 bare tips, 0
  islands in the field proper. F: AN ISLAND OF BED 0 IN THE FIELD PROPER, 0.226 mm ('neither, certain': joined to no
  artery and no vein; by the solve no flow in it). G: 0, 0, 0, 0. In what is saved all three list 2 vessels (0.21 mm)
  on no way that are gone when a rim of 50 um is left off: the cut of the save box.
  Blood (the second judge's solve, 3 s): the superficial pieces that F holds and A does not: 16.7 mm at 0.71 mm/s
  where the superficial bed has 1.41; 52 % of their length below a tenth of the bed's mean (the bed: 15 %).
- Tools: code_d = a snapshot of the code of the removal's judge (13:12), code_b = the second judge's code as that
  judge holds it; mine in code/: jb_build.py (one build per process), jb_same.py (two networks column by column),
  jb_flowstat.py (jd_flowstat.py with bed 0 and its links added, and every superficial part that only one order
  holds with what joins it to the rest), jb_holes.py (the published measures with bed 0 in the views by depth, a
  view more, the largest circles, the places of large holes), qlib.sh, q1.sh.
- Queue 1 started 13:15: twelve eyes (7113, 6803, 7114, 6801, 7115, 6701, 7116, 6702, 7117, 6802, 7118, 6804), 3 mm at
  the fovea in A and F, 4 mm about (0.5, 0) in A, F and G: rows, what one order holds and the other not, blood, the
  same tissue of the 3 mm field in the 4 mm field; networks dropped when measured.

## 13:34 four queues run; first findings; a measure tried and given up
- No new note from the coordinator (looked 13:34). The judge of the removal has no findings.md yet; read its log to its
  entry of 13:22 (phase A of 22 judging eyes before/after without bed 0; its bytes, halos and the stated sum; its first
  eye in both orders with ROUND 1's bed: order A takes 1.04 / 8.34 / 16.47 mm of superficial bed in the field proper of
  the 3 / 4 / 6 mm field of eye 6701 that order B keeps, and in B that part runs at 0.66 to 0.71 of its bed's mean with
  54 to 58 % of its length below a tenth). What it changes for me: nothing in the plan; its numbers are the yardstick
  for 'round 1's bed' beside mine for the mended bed; its remark that the last peel of the tables takes nothing after
  the mend is to be held against order 'first', where the peel has work again (below).
- Queues (one process at a time through work/.lock; they alternate): q1 (13:15) small fields, q2 (13:24) the 6 mm
  field in D, A, F with the holes, q3 (13:27) nerve head, bytes, halos, pairs of fields, q4 (13:29) eye 7113 built with
  the prototype's flow solve and rendered. Phase 2 was tried on eye 7113 first (13:18 to 13:23).
- TOOLS ADDED: jb_holes.py tested on eye 7113; jb_sum.py, jb_holesum.py (tables); jb_render.py (the coordinator's
  render_one.py with the arrays kept); jb_picplaces.py (how bright a rendered scan is inside a hole of one order).
- FIRST FINDINGS (eyes 7113 and 6803; the tables at the end have every eye):
  * Order FIRST with the bed staying (F) leaves AN ISLAND OF BED 0, 0.226 mm, in the field proper of eye 6803 (the
    same island in the 3, 4 and 6 mm field; no flow by the solve). With the bed's pieces allowed to go (G): nothing.
    Order AFTER (A): nothing. After the removal 0.65 to 2.3 mm of the bed per field lie on no way under F (the bed
    landed on what then went); the last peel of the tables takes the blind ends of it, the island it cannot take.
  * What order A takes that F keeps: 3.3 and 7.2 mm of superficial bed in what a 3 mm field saves, 8.0 and 16.7 mm
    (4 mm), 11.1 mm (6 mm, eye 7113; 0.88 % of the bed). By the removal's own record A takes 0.93 / 1.05 / 0.92 % of
    the length not drawn (3 / 4 / 6 mm), F 0.45 / 0.45 / 0.47 %, the delivered pattern 0.49 % (6 mm).
  * EVERY superficial part that only F holds is joined to the rest by links of the mended bed (74 of 75 parts in
    five fields); many by nothing else (the patch of eye 6803, 5.99 mm of bed 0.78 mm across, hangs on 39 links and
    on no piece of its own bed). Blood in them: 0.42 of the bed's mean speed, half of their length below a tenth of
    it (the bed around: 14 %). The two parts at the two largest holes that only A has in eye 7113 run at 0.08 and
    0.32 of their bed's mean under F.
  * Holes, eye 7113 at 6 mm: superficial bed alone: largest circle D 233 um, A 249 um, F 233 um; A has two circles of
    249 and 245 um (outer ring, nasal) where D and F hold vessels (8 and 40 um). In a slab to the IPL/INL boundary
    (bed 0, bed 1, 46 % of the intermediate bed) the largest circles are the same in A and F (143, 136, 136 um). In
    a slab that ends 10 um above that boundary (bed 0, bed 1, 3 % of the intermediate bed) A has a circle of 215 um at
    the first of the two places and F has not. A drawing of the place looked at (pictures/holes/e7113_bed1_largest.png;
    I am an AI vision model): under A a patch between a wide artery, a vein and two arterioles with no orange
    (superficial) and no violet (bed 0) line and a few green pieces of the intermediate bed; under D and F the patch is
    filled with superficial loops and capillaries of bed 0.
  * In order FIRST the bed's own ties of bare tips come before the pattern's: in the 6 mm field of eye 7113 the bed
    ties 11 venous tips (0.6 mm) that the pattern ties to the superficial bed under order AFTER (107 -> 97 of the
    pattern's venules there). A decision of mine to be named.
- A MEASURE TRIED AND GIVEN UP: deficits on a rendered scan through Phansalkar's threshold and a skeleton
  (jb_picmeasure.py; one scan of eye 7113, order A, no flow, plex_6mm). As I built it the threshold turns the noise
  of the dark ground into vessel (54 % of the pixels; 27 mm/mm2 of skeleton) and the centre circle has 0.7 % beyond
  30 um where the paper has 38 %: it does not see the avascular zone, so it is not the paper's measurement. No deficit
  number is given from rendered pictures. In their place: the drawn mask (every vessel lumen + 15 um wide), and the
  brightness of the rendered scan inside the holes (jb_picplaces.py).

## 13:47 note of 13:18 read; the text of the steps; queues cut to what the time holds
- Read NOTE_FROM_THE_COORDINATOR_1318.md at 13:46 (the second builder ended on the same error; NO COPY WILL COME:
  stop looking; my probe is the only copy; after the measurements, as far as the time reaches: the text of the steps
  under each order as judge/spec_steps_probe.md, what a builder of the package needs under each order in the
  findings, the copy and the scripts kept with one line that builds a field under each order; say what a check should
  look at first). So nothing of a colleague is held against the probe.
- spec_steps_probe.md written from the code at 13:47 (what is the same under both orders; order after; order first
  with F and G; eight decisions with their alternatives; the reach as a sum; what a builder needs; the lines that
  build a field). A hypothesis written into it and to be tested: RAISING THE BOUND TO 1.0 mm TOOK AWAY ROOM THAT THE
  BED HAD: a part that is dead only because the built box ends could, at the bound 0.5 mm, come no nearer than
  0.5 mm to what is saved; at 1.0 mm it can end at its edge, and the bed laid afterwards reads that far. Tests: the
  halo of 1.5 mm against the default, and small fields laid over a 6 mm field (queue 5).
- The machine gives about 1.5 builds a minute with their measures. The queues were stopped at 13:36 and started again
  with shorter lists (every step resumes from its record): q1 and q2 on EIGHT eyes (7113, 6803, 7114, 6801, 7115, 6701,
  7116, 6702), q3 with four nerve heads, bytes on one field in three states, halos 0.6 and 1.5 mm, two odd fields in a
  6 mm field. q5 (13:44): eye 6928 (the eye in which the judge of the removal found the widest dead parts among
  its fresh eyes) at 4 mm in three states; the dense nasal field with a halo of 1.5 mm; six fields of 2 mm laid over
  the 6 mm field of eye 7118 in A, F and G.
- A look at one rendered scan per state (eye 7113, 6 mm, built WITH the prototype's own flow solve so that slow blood
  shows more weakly; side-branch instrument code, preset plex_6mm, no motion; pictures/render/places_e7113.png;
  I am an AI vision model): at the two places where only order A has a hole in the superficial bed (249 and 245 um
  across) I cannot tell A from F or from D by eye: the ground between the drawn vessels is dark and speckled in all
  three at 12 um a pixel. Measured (jb_picplaces.py: mean of the picture inside the circle over the median of the
  ground of the same picture; the avascular zone of the same pictures is 0.70 to 0.72): place 1: D 0.99, A 0.87,
  F 0.85; place 2: D 0.79, A 0.84, F 0.89; a hole that A and F share: 0.76 to 0.80. So at place 1 order F is as dark as
  order A (the part that F keeps there runs at 0.08 of its bed's mean speed) and the delivered network is bright;
  place 2 does not separate the three. One eye, one scan, two places, unfinished instrument code: a look.

## 14:01 SECOND AGENT of this stage: start
- I am the second agent of this stage; the first (12:57 to about 13:54) was cut when the worker of the session was restarted.
  Read first NOTE_FROM_THE_COORDINATOR_1357.md, then _1318.md and _1312.md (all three at 14:00), the builder's log (two
  entries, no copy), this log to its entry of 13:47, spec_steps_probe.md, findings_parts/1_probe.md and the list of rec/.
- The queues of the first agent run and need nobody (ps at 14:00: q1.sh, q2.sh, q3.sh, q5.sh alive, one build at a time
  under work/.lock; q4 ended). I start no second queue and stop none; my own single jobs take the same lock.
- The background job that was cut: rec/peel_e6803_m4.txt holds A (0 rounds, nothing peeled) and F (54 rounds, 265 pieces,
  2.56 mm; 125 pieces, 1.23 mm in what is saved: 67 of bed 0, 58 links of the bed). G is missing: to run when there is room.
- Machine at 14:00: load 3.3 on four processors, 11 GB of disk free, 13 GB of memory available; my folder holds 220 MB.
- I AM NOT INDEPENDENT OF THE PROBE: it is this stage's own. What I take over from the entries above without measuring
  it again will be named as taken over.

## 14:12 (second agent) the probe read against the two stages and against its text; first jobs of my own
- No new note from the coordinator (looked 14:12). The judge of the removal has no findings.md; its log has a second-judge
  entry of 14:00 (taken over like this stage; its queue qC2 runs). Nothing in it changes my plan.
- READ: diff -r of judge/proto against dead/build/proto and nfl2/build/proto: nfl.py and hashing.py are the mended bed's
  files unchanged; assemble.py is the union of both stages' changes; grow.py has two lines more (the dangling link);
  beds.py has both parameter blocks and four lines of the probe; field.py has the call of the bed in two places and the
  flag; wire.py has the flag in both removal functions, the padding of the two flags, and _bed0_record. I went through
  field.build from net.finish to return, wire.prune_dead, prune_dead_as_delivered, _decide, tree_of_blocks, tie_bare_tips,
  _bed0_record, nfl.lay (head, standing_interface, left_standing, the place where it reads 'revive', _tip_ties,
  _drawn_ends, the block that writes the pieces) and assemble.tables.
- THE TEXT AGAINST THE CODE (spec_steps_probe.md, sentence by sentence): every sentence holds but one, and five things
  that the code does are not in the text. To be written into the text as an addendum of the second agent:
  (1) "the two flags are kept in step with every change of the list of pieces" is not so for bed0_made in order after:
      when the bed is laid last the flag is not extended (nothing reads it then).
  (2) WHAT THE BED KEEPS CLEAR OF AND LANDS ON IS WHAT STANDS WHEN IT IS LAID: nfl.standing_interface takes the degree of
      every node and the lumens of the superficial bed and of the vessels between beds from the list of pieces as it is.
      In order first the pattern's ties of bare tips do not exist yet: a node that later carries such a tie can be a
      landing, and nothing keeps a tie that the pattern lays afterwards clear of a piece of the bed.
  (3) under F a node of the superficial bed on which only a link of the bed still stands counts as "a node on which a
      piece still stands" for the pattern's ties (wire.tie_bare_tips reads every piece that is not drawn).
  (4) the name of a vessel of the bed (links["strand"], the column 'link' of the segments) and the record growth.nfl
      (made, ears, links, tips, check_of_ways) are those of the bed AS LAID; under order first the removal (G) or the
      last peel (F) changes the bed afterwards and neither is written again.
  (5) the removal's record is made before the pattern's ties, so bed0_in_the_graph does not see them.
- HELD AGAINST THE EARLIER STAGES ON FIELDS THAT THE FIRST AGENT DID NOT USE (code/jc_hold.sh; fresh processes, hash
  seeds 31 to 36; rec/hold): so far D on eye 6002 at 3 mm = combined/networks (the prototype as delivered: nodes the same
  bytes, the ten columns of the segments that both have equal, layers equal); N on eye 6003 at 6 mm against
  dead/build/networks; the mended bed after the delivered removal with revive on eye 6005 at 6 mm against
  nfl2/build/networks: results below when all six are through.
- The cut job: the last peel under G on eye 6803 at 4 mm takes NOTHING (0 rounds; rec/peel_e6803_m4.txt has all three
  states now: A 0 pieces, F 265 pieces in 54 rounds, G 0 pieces).
- STARTED (one process at a time under work/.lock, after jc_hold.sh): code/jc_more.sh: the second judge's rows of the
  pattern (measure_net.py: basic, nasal, wiring) on the 4 mm field of eyes 6803 and 7115 in A, F, G and H (H = G with
  the bed's tip ties on the nerve head only, the alternative of decision 4 that needs no change of nfl.py); the last
  peel counted on a 6 mm field and a nerve head under A and G.

## 14:19 (second agent) six holds against the earlier stages: all the same; a bare tip under F; more jobs
- No new note (looked 14:19). The removal's judge: no findings.md yet.
- THE PROBE GIVES THE EARLIER STAGES' NETWORKS ON SIX FIELDS THAT THE FIRST AGENT DID NOT USE (rec/hold; each a fresh
  process, hash seeds 31 to 36; code/jb_same.py column by column):
  D {"bed0": "before", "dead_wide": "leave"}: eye 6002 at 3 mm and eye 6001 at 6 mm = combined/networks (the prototype as
    delivered): node tables the same bytes, the ten columns of the segments that both have equal (the probe has the
    column 'mended' more), layers equal. The first agent had not held this path at all.
  N {"bed0": "none"}: eye 6003 at 6 mm and eye 6004 at 3 mm = dead/build/networks: nodes, segments and layers the same bytes.
  M {"bed0": "mended", "bed0_order": "after", "dead_wide": "leave", "nfl": {"revive": true}}: eye 6005 at 6 mm (the field
    with 26 pieces left standing in what is saved) and eye 6002 at the nerve head (4.5 mm) = nfl2/build/networks: nodes the
    same bytes, the ten shared columns of the segments equal, layers equal.
  With the three of the first agent: nine fields, three paths, nothing differs.
- A BREAK OF ORDER FIRST WITH THE BED STAYING (F), found in the rows of the queue: eye 6701 at 6 mm has ONE BARE TIP OF A
  DRAWN VENULE IN THE FIELD PROPER under F (at (0.079, -1.233) mm, lumen 10.9 um; 21.6 um of drawn vessel beyond its last
  junction); under A the pattern's own tie holds it (three pieces, bed 1, role postcapillary venule). Mechanism, from the
  code: the bed is laid first and ties the tip to a point of the bed; that point hung on the island of this eye
  (0.57 mm across), which the removal then takes; under F the bed's tail stays, the pattern's ties find the tip "not
  bare", and the last peel of the tables takes the tail back to the drawn node, tie and all. Built to check (code/
  jc_g6701.sh): G on the same field: 0 bare tips, 0 on no way, 0 islands in the field proper; the removal took 8.70 mm of
  the bed there (1,024 pieces; 6.49 mm in what is saved), the most of any field so far. So F breaks two things (islands
  of the bed: eyes 6803, 6928; a bare tip: eye 6701) and G neither.
  The rows "what is saved less a rim of 50 um" list the same 7 vessels (0.488 mm, 60 to 110 um inside the saved edge) in A,
  F and G of that field: the cut of the save box, the same under every order.
- BLOOD, part by part (code/jc_blood.py over rec/flowstat; the twelve largest superficial parts of every field that only
  order first holds; 3 mm: 5 eyes, 4 mm: 6, 6 mm: 6, nerve head: 4): 37 to 46 % of their length lies in parts whose mean
  speed is below a tenth of their bed's mean, 36 to 44 % in parts at 0.1 to 0.5 of it, 11 to 28 % in parts at half of the
  bed's mean or faster. 28 to 41 % of the length lies in parts that are joined to the rest by links of the bed and by
  nothing else; none of the 248 listed parts is without a link of the bed.
- A drawing looked at (pictures/holes/e6803_bed1_largest.png, made by the first agent's queue; I am an AI vision model):
  about (1.38, 1.95) mm in eye 6803 a drawn vein forks into two twigs in a strip between two arteries; in D and F the
  strip holds orange loops of the superficial bed and violet capillaries of bed 0 about the twigs; in A the strip above
  the IPL/INL boundary holds NEITHER: the bed laid afterwards finds nothing to land on where the superficial bed went, so
  the hole is a hole of both beds (a few green fragments of the intermediate bed cross it). In pictures/holes/
  e7115_bed1_largest.png (eye 7115, (1.96, -2.82)) the orange loops are gone in A in an area of about 0.3 by 0.4 mm
  and violet capillaries of bed 0 cross the place.
- STARTED: code/jc_break.sh (after jc_more.sh): eye 6916 at 6 mm in A and G (a shaping eye of the removal: its one field
  of 96 with a dead part wider than the bound in the halo); eye 6803 in G and A: three 3 mm fields whose built box cuts
  through or ends just behind the patch that the bed carries, held against the 6 mm field of the same state.

## 14:33 (second agent) the bed's rows under four states on eye 6803; nerve heads; the writing set up
- No new note (looked 14:33); the removal's judge has no findings.md.
- The queues of the first agent still run (q1 at eye 6701 of 8, q2 at eye 7116 of 7, q3, q5 at the small fields under G);
  my jobs take the same lock and each waits for about five others: a job set of mine takes four to five minutes.
- A2 from the queue's records: eye 7114 at 3 mm with hash seeds 101, 202 and 0: the same md5 of all three files under A,
  under F and under G (G: two processes).
- A1 so far: 34 comparisons in rec/same (3 mm in 4 mm; a 3 mm field on the margin of the nerve head in the nerve-head
  field; halos 0.6 and 1.5 mm against 1.0; six fields of 2 mm in the 6 mm field of eye 7118 under A and under F), none
  with a piece that the other lacks, another lumen or another label.
- NERVE HEADS (rec/rows, four eyes): bare tips in the field proper A 11, 17, 23, 20; F and G 14, 17, 26, 20; nothing on no
  way, no island, no blind end under any.
- THE BED IN PAIRS (code/jc_bedpairs.py over rec/build; the same field after and first): capillaries and joins of the bed
  in what is saved 1.0 to 6.6 % more under order first, links 0.5 to 7.3 % more; the bed ties 31 to 48 tips of a built box
  under order first (0.5 to 9.5 under order after) and the pattern 31 to 48 (64 to 86 under order after).
- THE ROWS OF THE PATTERN, eye 6803 at 4 mm in A, F, G, H (rec/mnet; code/jc_mnetcmp.py): in the nasal window at (2, 0)
  every row of the bed is the same in all four (20.5 mm/mm2, lumen 6.79 +- 0.86 um, 49 loops of 3,635 um2, closedness
  0.140) and so is the superficial bed; in the ring 0.5 to 1.4 mm the bed has 5.99 mm/mm2 under A and 6.18 under F, G, H;
  no vessel of the bed passes through another vessel in any state; one island under F, none under A, G, H.
  H (the bed takes tips on the nerve head only): the pattern ties 74 of 86 bare tips (G: 32 of 44; A: 80 of 107), 12 are
  left bare in the built box as under G, none in the field proper; nothing on no way.
- A check of my own of the largest hole (code/jc_owncircle.py, no code of either judge) could not run on the 4 mm
  networks (they were dropped before it got the lock); a watcher runs it on the 6 mm field of eye 6803 of the break tries.
- A drawing of the rendered scans looked at (pictures/render/places_e7113.png; I am an AI vision model): at the two
  circles I cannot tell A from F or D; the capillary ground is dark and speckled in all three; in the fourth column (order
  A rendered without speeds) the ground is brighter everywhere.
- The findings are written in parts (findings_parts/) and put together by code/jc_assemble.py, which runs the table
  scripts again, so that every table is of the records as they stand when it is run.

## 14:42 (second agent) the queues near their end; F breaks in a fourth eye; H on two eyes; more jobs queued
- No new note (looked 14:42); no findings.md of the removal's judge.
- Queues: q5 ended 14:31, q3 ended 14:40 (no step failed in any queue: 0 lines FAILED in work/queue.log); q2 is at its
  last eye (6702), q1 at eye 7116 with 6702 to come. Records now: holes of eight 6 mm fields (6701, 6702, 6801, 6803,
  7113 to 7116); 50 same-tissue comparisons, none with a difference (the halo of 0.6 mm on the nasal field of eye 7117 and
  the odd and the corner field of eye 7118 in its 6 mm field are in, under A and F; the six tiles and both halos under G).
- F BREAKS IN MORE FIELDS: a second island eye at 6 mm (eye 6702, 0.315 mm), and the bare tip of eye 6701 is in its 3 mm
  and its 4 mm field too (the rows of the queue). Islands of the bed under F: eyes 6803, 6928, 6702; a bare tip: 6701.
  A and G: nothing in any field proper.
- THE HOLES WITH EIGHT EYES (code/jc_holes_eye.py): the superficial bed alone, largest circle: D 226 um (200 to 276), A 270
  (208 to 311), F 224 (208 to 257); of the 24 largest circles of A (three an eye) 19 are holes that only A has, in 8 of 8
  eyes, and in 7 of 8 eyes the largest is such; all in the outer ring or the inferior corners. The slab: 150 / 155 / 150 um;
  spaces above 0.03 mm2 in the drawn mask of the slab: D 7.4 a field (5 to 13), A 11.8 (6 to 18), F 7.8 (4 to 13); within
  1 mm of the fovea 0.25 under each. Deficits above 28,000 um2 in the slab: none under D or F, three under A in two eyes.
  Within 1 mm of the fovea the superficial bed is the same under D, A and F in every eye on the graph (the same number of
  spaces, the same mean area, the same largest).
- THE PARTS BY WIDTH (code/jc_partsum.py): what order after takes more is, per 6 mm field, 32 parts (22 to 44), 15.9 mm of
  superficial bed; 3.0 of them wider than 0.3 mm (0 to 4), 0.7 wider than 0.5 mm (in 3 of 7 eyes); per 3 mm field 13
  parts, 6.0 mm, one wider than 0.3 mm, none wider than 0.45 mm.
- H ON A SECOND EYE (7115 at 4 mm): the pattern ties 68 of 71 bare tips (A: 68 of 72; G: 39 of 42 after the bed took 29),
  the bed none, 3 left bare in the built box as under G, none in the field proper; nothing on no way. The rows of the
  pattern in the ring and in the nasal window are the same in A, F, G and H to the last digit in this eye (nothing that
  the orders differ in lies there).
- A drawing looked at (pictures/holes/e6801_bed1_largest.png; I am an AI vision model): about (0.56, -2.18) mm in eye 6801
  a cell bounded by drawn arteries on every side, with an arteriole that ends in it; under D and F it holds orange loops
  of the superficial bed and violet capillaries of bed 0; under A the whole cell above the IPL/INL boundary is empty of
  both, about 0.6 by 0.7 mm, with green fragments of the intermediate bed in it.
- QUEUED behind my other jobs: code/jc_revive.sh ('revive' on under order after, two fields: does it change a byte at the
  bound of 1.0 mm?), code/jc_ref.sh (what the reference networks of eye 6001 lose under A and under G, piece by piece
  against combined/networks), two watchers on the 6 mm field of eye 6803 of the break tries (my own largest circle; the rows).

## 14:50 (second agent) peels, break tries under G, the own circle; numbers of the text brought up to the records
- No new note (looked 14:50); no findings.md of the removal's judge (its folder has none).
- Queues: q2 ended 14:42 (holes of eight eyes; the blood of eight 6 mm fields); q1 still has eye 6702 (3 mm and 4 mm).
  jc_more.sh ended 14:45.
- THE LAST PEEL, counted (rec/peel): under A and under G it takes NOTHING on the 6 mm field of eye 7113 and on the nerve
  head of eye 7114 (0 rounds each); with eye 6803 at 4 mm: three fields, 0 pieces under A and G; F 265 pieces there.
- EYE 6916 at 6 mm (a shaping eye, used only to break something): A leaves 11 vessels, 1.91 mm standing on no way in the
  built box (the part wider than the bound, in the halo) and none in what is saved; G leaves nothing standing anywhere
  (with the bed in the graph the part is on a way or under the bound), takes 28.3 mm out of what is saved (A: 32.6 mm)
  and 6.89 mm of the bed (6.77 mm in what is saved); the rows of G: nothing in the field proper.
- THE CUTS AT THE PATCH OF EYE 6803 UNDER G (three 3 mm fields about (1.5, -0.7), (1.5, -0.4) and (-0.6, 1.5), each held
  against the 6 mm field of the same state on what it saves; hash seed 77): the same piece for piece, lumen for lumen
  and label for label, three of three (157,027, 157,632 and 142,829 pieces each way); nothing on no way, no island, no
  bare tip in a field proper. The 6 mm field under G: rows clean in the field proper. The control under A runs.
- MY OWN LARGEST CIRCLE (code/jc_owncircle.py, no code of either judge), eye 6803 at 6 mm, the superficial bed alone
  under G: 261.9 um at (-2.556, 2.816) mm; jb_holes.py has 256.5 um at (-2.558, 2.794) mm for F (the same superficial
  bed): the two counts agree to 5 um and to 22 um of place.
- The parts of the findings now carry the numbers of the records as they stand (eight eyes at 6 mm; seven or eight at
  3 and 4 mm; four nerve heads); the tables are made again when the findings are put together.

## 15:05 (second agent) everything ended; the findings written; the verdict
- No new note from the coordinator (looked 15:05: the notes of 13:12, 13:18 and 13:57 are all). The judge of the removal has
  NO findings.md (looked 15:05); its log says it is writing its sections. So nothing of its verdict is in my findings; what
  its log holds (round 1's bed in "order B": the kept parts at 0.34 to 0.71 of their bed's mean, 33 to 58 % of their
  length below a tenth) agrees in kind with what I have for the mended bed, and changes nothing.
- ALL QUEUES AND JOBS ENDED (q1 14:59, q2 14:42, q3 14:40, q5 14:31; jc_more 14:45, jc_break 14:54, jc_revive 14:55, jc_ref
  14:58); no line FAILED in work/queue.log, nothing in work/more.err or work/hold.err. No process of this stage runs.
- FINAL COUNTS: eleven eyes that no rule was shaped on (6701, 6702, 6801, 6803, 6928; 7113 to 7118); eight in the 3 mm
  and the 6 mm field under A and F, nine in the 4 mm field under A, F and G, four nerve heads under A, F and G; 154
  networks built under A, F, G, H (and two with revive on), 11 as delivered. 54 same-tissue comparisons in rec/same and six
  cuts in rec/break: none differs.
- THE CUTS UNDER A (control): the same, three of three. THE OWN CIRCLE UNDER A: 322.7 um at (1.720, 2.012) mm (jb_holes.py:
  310.7 um at (1.378, 1.946); its second circle 293.4 um at (1.71, 2.018)): the same strip; mine is wider by 12 to 30 um
  because it takes a drawn wall from the nearest centre-line point.
- A2 ON A 6 mm FIELD: eye 6803 under A built by my job with hash seed 77 has the md5 of the queue's build with seed 0
  (nodes, segments, layers). The line "order after" of the text of the steps, run as written with a hash seed left to
  chance (eye 7113, 3 mm): the queue's bytes. The line "first_G": runs; the node table is F's.
- REVIVE ON UNDER ORDER A: eye 6803 at 4 mm: the same md5 as revive off. Eye 6916 at 6 mm (1.91 mm left standing in the
  halo): the bed lands on it (119 of 196 pieces onto an ear), 122 pieces more in the built box, none in what is saved;
  node table the same bytes, segment table the same rows and lengths and another md5 (the column not looked at).
- WHAT THE REFERENCE NETWORKS LOSE (eye 6001 against combined/networks; rec/ref): 3 mm: under A 4.45 mm of superficial bed
  (0.92 %; 0.27 mm in the field proper), under G 0.72 mm (and 0.45 mm more); 6 mm: under A 14.28 mm (1.04 %; 11.57 mm in
  the field proper), under G 1.05 mm (and 3.50 mm more).
- COST over every build (code/jc_cost.py): a 3 mm field 16 s under A (21 builds, 10.8 to 25.5) and F (17 builds), 18 s
  under G (9); 7 of 47 over 20 s at a load of 4 to 5; memory 406 to 544 MB. A 6 mm field 34 s under each order, 680 to
  700 MB; as delivered 28 s, 625 MB. No order stands out in time.
- VERDICT (findings.md, "The answer, plainly"): a first data set of macular fields should take ORDER AFTER (the plan so
  far), with the faults named for its users; F (order first, the bed staying) is out (islands in three eyes, a bare tip
  in a fourth, of eleven); G (order first, the bed among what may go) keeps every rule in every field built and keeps the
  look of the delivered pattern, at the price of parts that hang on the bed alone with blood that all but stands, of the
  bed in a role nobody judged, and of decision 4. The bound of 1.0 mm stays under either.
- WRITTEN: findings.md (from findings_parts/ by code/jc_assemble.py, which runs the table scripts again);
  spec_steps_probe.md with an addendum of mine (one correction, five things not in the text, H, the peel, revive, the
  lines that build a field).
- CLEANED: every test network is dropped (nets/ holds none); four stale flow files of cut queue steps removed from
  work/. The folder holds 88 MB at the end (63 MB of it the cache of grown eyes; 16 MB records; 7 MB pictures); it held
  275 MB at most while I watched (14:33).
- I AM NOT INDEPENDENT OF THE PROBE. What a check from outside should look at first is section 7 of the findings.
