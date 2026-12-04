# Log of the stage "dead": the pattern is to keep its own rule A4 (builder)

Folder: /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/dead/build. Times are UTC, read from the clock (date -u) in the step in which each entry is written.

## 04 Dec 08:40 start
- Folder made. No NOTE_FROM_THE_COORDINATOR_* in /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/dead yet (looked 08:40); the notes in the task text
  (08:40) are read: copies of grown eyes allowed from nfl/build/cache and nfl2/build/cache; the judging eyes are not mine
  to build or look at (6701, 6702, 6801 to 6804, 6921 to 6936); the shaping eyes are 6001 to 6008 and 6901 to 6916
  (to grow, one at a time); the machine is at load 4.5; everything at nice 15, one process, ulimit -v 4000000, timeout 900.
- Read so far: combined/proto README.txt, wire.py (prune_dead, _no_blood, tie_bare_tips), field.py (whole), bedgrow.py,
  sprout.py, beds.py (PARAMS, Net), assemble.py; the second judge's README.md, wiring.py, r2wiring.py (both_sides),
  check_dead_against_flow.py.

## 04 Dec 08:48 set-up, the new eyes, the census started
- Copies: proto0/ = combined/proto, unchanged (md5 of every .py equal, work/proto_md5_combined.txt): "the prototype as
  it is". proto/ = the copy that will be mended. cache/: eyes 6001 to 6008 are links to combined/cache (read only); the
  new shaping eyes 6901 to 6916 were grown here, one at a time, 8 to 12 s each (work/grow.log; 08:42 to 08:45).
- One lock for every heavy process (code/env.sh, run1): nice 15, ulimit -v 4000000, timeout 900, one thread.
- code/deadlib.py: the prototype's graph of the removal once more, with the tree of blocks kept open: for every vessel
  between junctions the live block or its "top branch" (a block that hangs on the live block with all that hangs on
  it; an island), and what the top branch hangs on. code/census.py: one build per field with proto0, the removal
  watched (wire.prune_dead wrapped, not changed), counted with round 1's bed 0 in the graph and without it (the links
  of bed 0 left out of the copied graph, then the prototype's own removal, ties, courses and tables: a PROBE, the same
  as a build in which bed 0 is not laid, because bed 0 is laid last and changes nothing of the other beds before the
  removal). The second judge's rows (r2wiring.both_sides, ends_and_islands) are run unchanged on both saved networks.
- Test: eye 6001, 3 mm: 20 s in all, 550 MB. Queue code/q_census.sh started 08:49 (24 eyes x 3 fields, small first).

## 04 Dec 09:02 first census results (3 mm, 23 eyes), the first case opened
- No note from the coordinator in the folder (looked 09:02).
- A mistake of mine, corrected at 08:50: the count "over what is saved less a rim of 50 um" changed the side of the
  field without keeping the edge of what is saved, so every vessel near the edge lost its cut end (100 to 230 vessels
  "on no way" per field). Now done as the judge of the mended bed did (jm_saved_wiring.py: the rim is the margin).
  The eight records made before the correction (6001 to 6008, 3 mm) were deleted and made again.
- 3 mm at the fovea, without bed 0, 23 eyes: the prototype's record has something left in the BUILT box in 22 fields
  (0.4 to 11 mm), nearly all of it within 0.1 mm of the edge of the built box (67 of 73 branches): dead because the
  box cuts them. In WHAT IS SAVED three fields have something left: eye 6002 (a stub of 0.14 mm of a branch 0.59 mm
  across), eye 6911 (41 vessels, 3.35 mm of the superficial bed, 0.57 mm across, hangs on ONE node), eye 6912 (9
  vessels, 0.65 mm, on one place of an artery). Judge B's rows have 0 vessels on no way in the field proper of all 23.
- WHERE THE TWO COUNT DIFFERENTLY (code/dbg_tie.py, eyes 6911 and 6912): (1) eye 6912: the ties of bare tips, made
  after the removal, land on the branch that was left standing (wire.tie_bare_tips takes "the nearest node on which a
  vessel still stands", dead or not): after them it lies on a way. (2) eye 6911: the branch is dead in the built box
  after the ties too (3.35 mm in what is saved, 0.68 mm in the field proper), but its box ends 2.4 um inside the edge of
  what is saved (y -1.8976, edge -1.9): a piece is cut there, the cut end counts as joined to both sides in the
  judge's rows, and the branch counts as "may lie on a way". The same branch in a field that holds it whole will count.
  (3) the prototype counts pieces before its last peel of blind ends (assemble.tables), the judge vessels after it:
  the stub of eye 6002 is gone in the file. (4) lengths: the prototype's in the plane at the places of growth, the
  judge's in space along the wavy course.
- code/why.py written (records of growth, regression, places, barriers kept open by wrapping the prototype's functions;
  the plane of a bed cut into cells by what its tips may not enter; a drawing). First case, eye 6911 at 3 mm
  (why/e6911_3_00_0.57mm.png): a part of the superficial bed in the fork of two arteries (their sleeves close it on
  three sides); 57 of its 60 sprouts fused, 3 ended at a sleeve; no tip left the plane; regression took 110 pieces at
  it, none of which had joined it to anything that is live now; it hangs on one capillary between beds (role 8) and
  has no place of a drawn vessel. My reading of the drawing is an AI vision model's.
- A fourth field added to the census for more cases: 4.5 mm about the nerve head (code/q_census_disc.sh; starts when
  the three fields of the task are done).

## 04 Dec 09:28 the census of the three fields is complete; three kinds of join measured on eye 6911
- No note from the coordinator (looked 09:28).
- CENSUS, without bed 0, 24 eyes (work/census_tables.md, work/census_summary.json): something left standing in WHAT
  IS SAVED in 3 of 24 fields of 3 mm, 4 of 24 of 4 mm, 7 of 24 of 6 mm; by judge B's rows vessels on no way in the
  FIELD PROPER in 0, 1 and 2 fields (eye 6911: 45 vessels, 4.14 mm at 4 mm; 85 vessels, 6.78 mm at 6 mm; eye 6906: 2
  vessels, 0.46 mm at 6 mm). Eyes with a branch wider than 0.5 mm left in what is saved: 6911 (two parts of the
  superficial bed, 3.35 and 2.88 mm, 0.57 and 0.62 mm across), 6904 (3.29 mm, 0.54 mm across), 6912 (0.65 mm, 0.71
  mm across, on one place of an artery; the ties of bare tips land on it), 6906 (0.44 mm, 0.70 across), and three
  where only the stalk of the branch is left (6002, 6004, 6005: 0.14 to 0.30 mm; the last peel of blind ends takes
  it). All of the superficial bed. With round 1's bed 0 in the graph (the prototype as it is) the same fields have
  nothing left in what is saved in 70 of 72 fields: the bed carries them, as the mended bed's "revive" did.
- In the BUILT box every field has branches left standing (0.4 to 11 mm), 260 in 74 fields, 237 of them within
  0.1 mm of the edge of the built box (dead because the box cuts them); widths 0.5 to 1.25 mm.
- All dead branches by width (interior of 37 fields): 1074 of 0.1 to 0.2 mm, 243 of 0.2 to 0.3, 76 of 0.3 to 0.4,
  20 of 0.4 to 0.5, 6 of 0.5 to 0.6, 3 of 0.6 to 0.75, none wider: a tail that falls about threefold per 0.1 mm.
- The mended copy (proto/): wire.tree_of_blocks (the tree of blocks kept open), wire._joins, wire._decide, a new
  wire.prune_dead; the prototype's own function is kept as wire.prune_dead_as_delivered. With its default switches
  (bed0 "before", dead_wide "leave") the copy builds eye 6001 at 3 mm as delivered: every column of both tables
  equal to combined/networks/eye6001_3mm_fovea (code/same_bytes.py; the copy adds a column 'mended').
- CANDIDATE (b), three kinds of join, eye 6911 at 4 mm (code/cand.py; the judge's solve, flow_solve.py unchanged;
  red-cell speed by length; the superficial bed of the field has a mean of 1.98 to 2.07 mm/s and 14 to 15 % of its
  length below a tenth of it):
  1. "other": one capillary to a live node of ANOTHER BED at every end of the core. On a way by the graph (judge B:
     0 vessels); blood: mean 0.051 mm/s in what was made live, 100 % of its length below a tenth of the bed's mean,
     36 % below a hundredth. The bed stands, as with "revive": a way between two places of one bed below.
  2. "sides": a vessel from a drawn ARTERY whose wall is within 80 um. Blood: mean 18.8 mm/s in the part that the
     field holds whole (quartiles 7.6, 13.6, 26.6; 80 % of its length above 6 mm/s), 32 mm/s in the join: the solve
     gives the new arterial root the demand of all tissue nearer to it than to another root, and all of it has to
     pass one part of one bed. Set aside.
  3. "under": the prototype's own capillary under an artery (field.py, under_artery_every, switched off there),
     made at the end of the dead part: from its node beyond the sleeve to the live node of the same bed beyond the
     sleeve on the other side. Blood in the part that the field holds whole (3.69 mm): mean 1.98 mm/s, quartiles
     0.60, 1.46, 2.82, 9.9 % of its length below 0.2 mm/s, nothing at rest (look/e6911_m4_under.png). The join
     itself 5.6 mm/s.
  In all three the second part of eye 6911 (y -2.4 to -1.9) has no blood in this field: its join lies at the edge
  of what is saved and the cut takes it (the solve lets nothing through a cut). Hence the next change: more than one
  join for a wide part, so that its ways stay shorter than the margin.

## 04 Dec 09:39 what a join has to lead to: measured on the two parts of eye 6911
- No note from the coordinator (looked 09:39).
- CANDIDATE (a) from the census (code/cand_a_table.py, work/cand_a.json; the prototype's rule with another bound, on
  the graph without bed 0; 24 fields of each size and the disc fields done so far): with a reach of 0.75 mm and with
  every larger one, also with none, NOTHING is left standing in what is saved in any field. It takes 4.1, 7.4 and
  10.3 mm more of the superficial bed out of what is saved (sum of 24 fields of 3, 4, 6 mm; 0.016, 0.019, 0.014 % of
  the length not drawn there). The same rule on the graph cut 0.3 mm inside the built box (a halo of 0.7 mm) decides
  no piece of what is saved otherwise, for any reach, also for none; cut 0.5 mm inside (a halo of 0.5 mm) a reach of
  1.0 mm and more decides 143 pieces otherwise in one field of 72, up to 0.31 mm inside what is saved, and a reach of
  0.75 mm none. So the removal without any bound reaches between 0.7 and 0.81 mm from the edge of the built box in
  these fields, and a bound of 0.75 mm less than 0.5 mm.
- Hypothesis: one join per end of a dead part is enough for blood if it leads to the part's own bed under the
  artery. WRONG for the second part of eye 6911. In the 6 mm field, which holds both parts whole (policy "under"):
  the first part (it hangs by a capillary between beds on the intermediate bed; joined under the artery to its own
  bed) has 1.83 mm/s, quartiles 0.55, 1.35, 2.60, 11 % of its length below 0.2 mm/s; the second (it hangs on a
  junction of its OWN bed; joined under the artery to its own bed) has 0.035 mm/s, all of it below 0.2 mm/s, its
  join 0.13 mm/s. With joins every 0.2 mm (three joins to its own bed): 0.013 mm/s. More joins to the same bed do not
  help: every place they lead to has nearly the pressure of the place where the part hangs.
- So, with the first candidate (two capillaries to the bed below: 0.05 mm/s): a part that is joined to ONE bed at
  both ends all but stands, whichever bed; a part joined to its own bed at one end and to another bed at the other
  carries blood like its bed. New policy "lack" (wire.POLICIES): a join leads to the bed that the branch lacks: a
  branch that hangs on a node of its own bed (O) gets a capillary to another bed; one that hangs by a capillary
  between beds (X) gets the join to its own bed under the artery; one on places of arteries (A) a capillary to
  another bed; one on places of veins (V) its own bed; an island its own bed first and then, as a branch that hangs
  on that join, another bed. Running on eye 6911 at 6 mm.
- A further join every join_every = 0.3 mm of a wide part (the node farthest from where the part hangs and from
  every join made, while that is at least 0.3 mm): written; on eye 6911 it adds none at 0.3 mm and three at 0.2 mm.
- Task 2: eight fields built with the records open (why/); nine distinct branches in eight eyes so far (6002, 6003
  in the disc field, 6004, 6005, 6904, 6906, 6911 twice, 6912), all of the superficial bed; each is being built again
  in a 2 mm field about its own middle with three steps changed one at a time (code/q_why2.sh, why2/).

## 04 Dec 09:57 the nine cases: why, and what the joins do for their blood
- No note from the coordinator (looked 09:57). The census of the disc fields is done: 24 fields of 4.5 mm about the
  nerve head, something left in what is saved in 3 (eye 6003: 26 vessels, 2.01 mm, judge B 26 vessels 2.14 mm in the
  field proper; eye 6904: 32 vessels, 3.29 mm, judge B 3.54 mm; eye 6005: a stalk). All 96 fields of 24 eyes: nine
  distinct branches wider than 0.5 mm in what is saved, in eight eyes (work/cases.json), all of the superficial bed,
  0.54 to 0.71 mm across, eight on one node and one on one place of an artery. With a reach of 0.75 mm or more, or
  none, the old rule leaves none of them (work/cand_a.json).
- WHY (why2/, each case in a 2 mm field about its own middle; seven of nine read so far): built again WITHOUT SLEEVES
  (sleeve_scale 0) every case is gone: the superficial bed in the box of the case is longer (2.2 -> 4.1, 3.3 -> 4.6,
  3.3 -> 3.9, 1.9 -> 6.3, 3.3 -> 5.0, 3.0 -> 5.9, 4.7 -> 10.0 mm) and none of it lies on no way. Built with a halo of
  1.5 mm every case is the same branch to the last number: not the cut of the box. Regression took 19 to 110 pieces
  at each case, and none of what it took had joined the case to anything that is live now (one part in eye 6906).
  No tip left the plane at a node of any case but one (eye 6904: one, with its capillary). So: THE SEAM. A part of
  the bed in a place that sleeves of arteries close on all sides or all but one narrow side.
- CANDIDATE (c), the prototype's own switch (under_artery_every 0.8 mm, a capillary under an artery at hashed
  nodes): in 5 of 7 cases no branch wider than 0.5 mm is left (0.08, 1.19, 0, 0.58, 0.56 mm of the case's box stay on
  no way and go as small branches); the two parts of eye 6911 stay as they are, 3.31 and 2.89 mm. A hashed rule
  lowers the number of cases and cannot keep the rule.
- A mistake of mine in why.py: the erosion that asks how wide the ways out of a cell are took the edge of the window
  for a barred place, so every cell read as closed. Corrected (border_value=1); all cases will be run again.
- A second mistake: a branch that hangs by a capillary between beds was read as hanging on its own bed when the
  capillary ends with a short piece of the other bed (eye 6904: 0.03 mm of the intermediate bed). Now the own bed of
  a core is the bed that holds most of its length.
- BLOOD in the nine cases, each in a 3 mm field about its middle (code/q_caseflow.sh, caseflow/; the judge's solve):
  policy "lack" (the bed the branch lacks) and "both" (a join to its own bed AND a capillary to another bed at every
  end). Mean red-cell speed of what was made live in the case, mm/s (its bed in what is saved): 6002 0.12 / 0.45
  (0.93); 6003 0.073 / 0.004 (2.29); 6004 0.98 / 1.14 (0.90); 6005 4.8 / 4.5 (1.08); 6904 0.096 / 0.20 (1.76);
  6906 0.14 / 0.25 (1.08); 6911 first part 1.84 / 1.16 (1.56), second part 0.061 / 0.061; 6912 3.7 / 3.8 (0.96).
  Three of the four large parts (6003, 6904, the second of 6911: 2.1, 3.5, 3.1 mm) all but stand under both
  policies. In the box of the second part of eye 6911 and of eye 6003 the intermediate and the deep bed are slow
  too (0.16 and 0.11 mm/s; 0.22 and 0.20): a cell that arteries close and that no feeding pathway enters is quiet
  in all three beds, in the delivered prototype as well. In eye 6904 the beds below run at 0.68 and 0.77 mm/s and
  the made-live part still stands.
- So a join of capillaries puts a wide dead part on a way by the graph, and in most of them the blood stands all
  the same: the fault of "revive" again. Trying one more: vessels from the drawn artery beside the part at several
  places with capillaries to another bed (policy "feed", join_every 0.15 mm).

## 04 Dec 10:08 the choice: the removal with a larger bound; joins set aside
- No note from the coordinator (looked 10:08).
- The nine cases run again with the corrected tool (why2/, work/why_cases.json; the first run is kept in why2_first/).
  With the edge of the window no longer read as barred, NO cell of a case is closed: each opens to the rest of the
  plane, also where a way has to be 64 um wide. The parts are cut off all the same: 2 to 7 of their tips ended
  within a step of a sleeve, no tip left the plane (one in eye 6904), 0 or 1 capillary between beds stands at each,
  and what regression took had not joined them to anything live. The proof that the sleeves make them is the build
  without sleeves: in all nine the bed in the box of the case is then longer and wholly on a way. With
  under_artery_every 0.8 mm three of nine stay wider than 0.5 mm (6002 and both of 6911).
- Policy "feed" (vessels from the drawn artery beside the part, a further join every 0.15 mm, and capillaries to
  another bed; caseflow/feed015_*): blood runs in all nine, nothing stands (0 to 4 % of the length below a tenth of
  the bed's mean), and it runs 3 to 12 times too fast: mean 5.5 to 11.8 mm/s in what was made live where the bed has
  0.9 to 2.3 (eye 6911: 7.1 mm/s in both parts with ten and eleven feeds), and the beds below are carried along
  (intermediate under the second part of eye 6911 0.16 -> 1.42 mm/s, deep 0.11 -> 1.24; under eye 6904 0.68 -> 2.2
  and 0.77 -> 2.6). The judge's solve gives every arterial root the demand of the tissue nearer to it than to any
  other root; a root where the pattern has none takes a wide cell. Whether that is right is a question of the plan
  of the solve (specification 5.4, owed), not of step 11.
- DECISION. Candidate (a) with a bound of 1.0 mm: what lies on no way goes when its dead branch is at most 1.0 mm
  across. Reasons: (1) it keeps rule A4 by the graph in all 96 fields of the shaping eyes, and leaves nothing that
  stands; (2) joins of capillaries keep A4 by the graph and leave three of the four large parts with blood that all
  but stands (0.004 to 0.2 mm/s; 8.8 of 14.4 mm made live), which is the fault of "revive"; (3) joins from arteries
  make blood run 3 to 12 times too fast and change what the solve is given; (4) the prototype's hashed capillaries
  under arteries leave three of nine and were set aside by its builders for other rows; (5) it is one number in
  one function that the port carries anyway. What it costs: the wide dead parts go, 2.0 to 3.3 mm of the superficial
  bed each in the five larger cases, holes of up to about 0.2 mm2 in that bed between arteries, in a cell where the
  delivered network has vessels without blood.
- The copy is frozen with bed0 "none", dead_wide "remove", dead_wide_reach 1.0 (proto/beds.py, last block); the
  code of the joins stays in proto/wire.py behind dead_wide "join" with every policy that was measured.
- Started: code/q_full.sh (24 eyes: 3 mm, 4 mm, 6 mm and an odd 3 mm field with the frozen copy; judge B's wiring
  rows and solve on each; same_tissue.py on four pairs; eyes 6001 to 6004 keep their 3 and 6 mm networks),
  code/q_rules.sh (copy against delivered with the two switches back; bytes from two processes; cost in turn with
  proto0; halos 0.6, 0.8, 1.5 against 1.0; 24 disc fields), code/q_rows.sh (the judge's measure_net.py, parts basic
  and nasal, on the 4 mm field of ten eyes: delivered, without bed 0, mended).

## 04 Dec 10:34 the frozen copy: first rules measured
- No note from the coordinator (looked 10:34).
- The copy with its two switches back (bed0 "before", dead_wide "leave") against the delivered networks: eye 6001 at
  3 mm and at 6 mm, eye 6002 at 3 mm: every column of both tables equal (rules/delivered_*.txt).
- The copy's removal (wire._decide, "remove", bound 1.0) against the prototype's own function with prune_reach 1.0
  (wire._no_blood, through dead_wide "leave"): the same network, every column (eye 6911 at 4 mm, eye 6002 at 3 mm;
  rules/equal_*.txt; a third field is running). So the mend is the prototype's function with one number changed.
- A2: the same bytes (nodes, segments, layer file, description but its clock and memory) from two fresh processes
  with PYTHONHASHSEED 1 and 4242: eye 6001 at 3 mm, eye 6003 at 3 mm, eye 6911 at 4 mm (rules/bytes_*.txt).
- A5, each build in a process of its own, delivered and mended in turn, load 5: 3 mm (eyes 6001, 6002, 6911, two
  each): delivered 11.0 to 13.2 s and 435 to 449 MB, mended 8.9 to 12.0 s and 357 to 379 MB (it lays no bed 0); the
  removal itself with its check on the smaller box 0.8 to 1.2 s in both. 6 mm (eyes 6001, 6911): delivered 25.7 to
  34.5 s and 626 to 683 MB, mended 20.5 to 36.2 s and 567 to 592 MB; the removal 2.3 to 4.9 s in both.
- Eyes 6001 and 6002 through the whole run (full/): nothing left standing in any of 8 fields, also not in the built
  box; judge B: 0 vessels on no way, 0 blind ends, 0 islands, 0 one-sided parts, 0 bare tips in the field proper;
  same_tissue.py on four pairs of fields, what is saved and the field proper: 0 pieces without the same piece of 2.2
  million held against each other. The queue is slow (three queues on one lock): trimmed to one comparison per pair
  (what the smaller field saves, which holds its field proper), the odd field for ten eyes, the disc field for twelve.
- From the census, for the port: without round 1's bed 0 in its graph the DELIVERED rule takes 8.2 mm out of what a
  3 mm field saves where it took 5.2 mm with the bed (0.79 % for 0.49 % of the length not drawn): 3.0 mm of the
  superficial bed per field that lay on a way only through that bed. The larger bound adds 0.17 mm per field on
  average (4.1 mm in 3 fields of 24). work/what_goes.json.

## 04 Dec 10:47 note from the coordinator of 10:35 read
- Read NOTE_FROM_THE_COORDINATOR_1035.md at 10:46 UTC. (1) The choice stands as made. (2) New measure asked of the
  builder: per field the largest area free of superficial capillaries outside the avascular zone and the sleeves,
  before and after the mend, with its place; the distribution over eyes; in how many eyes the largest gap is one
  that the mend made; the same through all beds of the inner retina; a drawing of the three worst gaps with the
  beds in colours. (3) For the port and the solve: say what a cell that sleeves close would need to carry blood at
  the speed of its bed; nothing of that is built here.
- Plan: code/gaps.py on the 6 mm field of all 24 shaping eyes (it holds the 3 mm and the 4 mm field), the delivered
  network (the copy with its two switches back) beside the mended one; folded into the full run for the eyes that
  are still to come, and a short queue for the eyes that are through.

## 04 Dec 10:56 the gaps: tool written and tried, queue started
- code/gaps.py: one definition, stated in its docstring and written into every record: the gap at a place is the
  radius of the largest circle about it that holds no vessel (pieces of the view that are not drawn, lumens of drawn
  vessels) and no place that the prototype's own barrier bars (avascular zone, nerve head, and for the superficial
  bed the sleeves of arteries: the barrier functions are read from the build, not rebuilt). Grid of 4 um over what
  the field saves; centres in the field proper. Two views: bed 1 alone, and beds 1 to 3 with the capillaries between
  beds (bed 0 left out of both; for the delivered network once more with it). Before = the copy with its two switches
  back (the delivered network), after = the frozen copy. Also: the loop about the largest gap (free pixels joined to
  its centre), how far tissue is from the nearest vessel (median, 90th, 99th, 99.9th centile), and the largest gap
  about a place that the mend emptied. One build of the 6 mm field gives the 3 mm and the 4 mm field as windows of it.
- Tried on eye 6001 at 3 mm (14 s with the mended network read from the files, 407 MB): largest gap of the
  superficial bed 152 um across at 1.0 mm from the fovea, the same before and after; all beds 79 um, the same. The
  drawing was looked at by me (an AI vision model): the four panels show what they say.
- Folded into code/full_eye.sh for the eyes that are still to come; code/q_gaps.sh does the eyes that are through.

## 04 Dec 11:00 first numbers of the full run read; two questions queued
- Ten eyes through (6001 to 6006, 6904, 6906, 6911, 6912): nothing left standing in any field, built box included;
  judge B's rows on the field proper: 0 on no way, 0 blind ends, 0 islands, 0 bare tips in all 37 fields; A1: 0 pieces
  without the same piece in every pair.
- Seen and to be said plainly: (1) the count over what is saved LESS A RIM OF 50 um (the way of the judge of the
  mended bed) has vessels "on no way" in the margins: 27 in 7 of ten 3 mm fields (2.3 mm), 11 in 5 of ten 4 mm
  fields, 9 in 6 of ten 6 mm fields. The delivered networks have 22, 14 and 11 in the same fields. Hypothesis: the
  cut of the save box (a junction near the edge loses an arm whose middle lies outside, and no end is left to count
  as cut); the copy's own record has nothing left on no way in the built box. Queued: a 7 mm field of eye 6001,
  which holds what the 6 mm field saves in its field proper (code/q_extra.sh).
  (2) Tips of drawn vessels left bare in the built box: mended 12 / 118 / 262 in ten fields of 3 / 4 / 6 mm,
  delivered 10 / 88 / 187, without bed 0 at the old bound 11 / 114 / 258: most of the increase is bed 0 not being
  there to touch a tip. None in a field proper by the judge's row.
  (3) One part joined to one side only in two fields (6005 at 4 mm, 6906 at 3 mm), of no length in the field proper:
  the same part in the delivered networks.
  (4) A3, halo 0.6 mm against 1.0: 25 pieces (eye 6001) and 76/83 pieces (eye 6007) of the deep bed without the same
  piece, 0.12 to 0.13 mm inside what is saved, none in the field proper; 0.8 and 1.5 mm: none in five fields.
  Hypothesis: growth (its reach was measured at 0.73 to 0.87 mm), not the removal. Queued: the same two builds with
  the removal as delivered.

## 04 Dec 11:12 queues cut to end in time; the gaps get a middle state; what the engine's tree says about the cells
- The full run (three fields, judge's rows and solve, same tissue) is through for eyes 6001 to 6006, 6904, 6906,
  6911, 6912 and runs for 6007; with four queues on one lock it took 5 minutes an eye. Cut: code/q_full.sh stopped
  after 6007; code/q_last.sh does 6008 in full and, for the twelve eyes 6901 to 6916 that are left, the 6 mm field
  only (judge's wiring rows, no solve) and the gaps. Disc fields with the frozen copy: four eyes (6003, 6904, 6005,
  6001), the others skipped. SAID PLAINLY: the 3 mm and 4 mm fields of those twelve eyes are not built with the
  frozen copy; what is left in them at every bound is known from the census (the same decision, held equal on three
  fields).
- Gaps, first three eyes (first version of the tool): the largest gap of the superficial bed after the mend is one
  that the mend emptied in eyes 6003 and 6911 (213 to 267 um across where the field had 157 to 208 um before) and
  not in 6904 (265 um before and after). In eye 6003 at 3 mm the emptied place is NOT a dead part of 0.5 to 1.0 mm:
  it is a part that lay on a way only through round 1's bed 0. So the tool now builds a third network, "order"
  (bed 0 out of the graph, bound as delivered), and says for every gap whether the order or the bound emptied it.
  The three first records were deleted and are made again. Seen through all beds the largest gap of a field was
  unchanged in all three (85 to 112 um); the largest circle about an emptied place there is 54 to 82 um.
- code/cell_feed.py (reads the cached eyes; builds nothing), for point 3 of the coordinator's note: in the growth
  engine's own tree the tissue sites in the box of each of the nine cases (5 to 14 sites, 226 to 480 pL/s of demand
  for all beds, by the eye's blood flow trait) hang on DRAWN ARTERIES OF 18 um AND MORE for 62 to 100 % of their
  demand (the arteries that bound the cell, 19 to 120 um), by 0 to 2 steps below vessel level (at most 0.39 mm);
  they drain into drawn veins of 9 to 26 um (and wider) at most 0.40 mm away, in the box or just outside. The
  pattern gives a pathway only at the end of a drawn twig and forbids a place in a sleeve, so the feed that the
  engine has for these cells is not in the pattern. work/cell_feed.json, design_parts/cell_feed.md.
- A3 follow-up (code/q_extra.sh): the two 3 mm fields whose halo of 0.6 mm moved pieces of the deep bed, built
  with the removal as delivered (bound 0.5 mm): result below when read.

## 04 Dec 11:16 the gaps of nine eyes read: THE ORDER MAKES THEM, NOT THE BOUND
- No new note from the coordinator (looked 11:16; the one of 10:35 is the last).
- Gaps with the three networks (before = delivered; order = bed 0 out of the graph, bound 0.5; after = mended), eyes
  6001 to 6007, 6904, 6911, 6 mm field and its 4 mm and 3 mm windows, superficial bed:
  - 6 mm: largest gap before 165 to 265 um across, after 217 to 267 um. In 7 of 9 eyes the largest gap after the
    mend holds a place that was emptied, and in all 7 THE ORDER emptied it (the network "order" has the same gap);
    in 2 eyes (6007, 6904) the largest gap is the delivered pattern's own (261, 265 um).
  - The BOUND makes the largest gap of a field only in eye 6911 at 4 mm and 3 mm (243 and 233 um; in its 6 mm field
    the order's gap is larger, 267 against 251 um). In the other eight eyes the bound empties nothing in the field
    proper (the stalks of eyes 6002, 6004, 6005 end blind and go with the last peel in any case).
  - What the order takes of the superficial bed in the field proper: 5.8 to 15.4 mm per 6 mm field, 2.2 to 8.1 mm
    per 4 mm, 0.3 to 3.9 mm per 3 mm. What the bound takes: 7.0 / 4.2 / 0.8 mm in eye 6911, nothing elsewhere.
  - Through all beds: the largest gap of a field is 80 to 122 um before and after; it is one that the mend emptied
    in eye 6001 at 6 and 4 mm (82 to 89 um) and in eye 6004 at 4 mm (90 to 91 um), by the order.
- So the cost in pictures is mostly the cost of laying the bed of the nerve fibre layer AFTER the removal: what
  round 1's bed carried (parts of the superficial bed of at most 0.5 mm that sleeves cut off, joined to the rest
  only through that bed) is dead without it and goes under the DELIVERED bound. This was in the numbers since the
  census (3.0 mm per 3 mm field) but its place in a picture was not.
- New question, queued (code/q_order.sh, order/): did blood run in those parts in the delivered network? cand.py
  got a switch (--mark-missing-in) that marks the pieces of one network which another lacks; the judge's solve on
  the delivered 4 mm field of six eyes, the pieces that the order takes by themselves.
- The 7 mm field of eye 6001 (code/q_extra.sh): 0 on no way in its field proper, which holds all that the 6 mm
  field saves; what the 6 mm field saves is piece for piece in it (404,912 pieces, 0 without the same piece). So the
  3 vessels that the count less a rim has in the margin of the 6 mm field are the cut of the save box.
- Halo 0.6 mm with the removal AS DELIVERED (bound 0.5): the same 25 pieces (eye 6001) and 76 pieces with 55 other
  lumens (eye 6007) differ as with the mended rule. They are growth's, not the removal's.

## 04 Dec 11:20 the order against the bound, from the census; blood in what bed 0 carried (first eye)
- From the census scan (work/order_options.json), superficial bed taken out of what is saved, sum of 24 fields:
  3 mm: 73.9 mm with round 1's bed 0 in the graph and the bound 0.5 (the delivered pattern); 146.5 mm without bed 0,
  bound 0.5; 150.6 mm without bed 0, bound 1.0 (the mend). 4 mm: 97.4 / 247.9 / 255.3. 6 mm: 210.3 / 450.2 / 460.5.
  Disc: 23.0 / 142.4 / 148.0. So the ORDER takes 3.0 / 6.3 / 10.0 / 5.0 mm of the superficial bed per field, in every
  field, and the BOUND 0.17 / 0.31 / 0.43 / 0.23 mm per field on average (in 3 / 4 / 7 / 3 fields of 24).
- The other order, from the same scan: with round 1's bed 0 IN the graph and the bound 1.0 mm nothing is left in any
  of the 96 fields, and 1.1 mm more goes than in the delivered pattern, in all 96 fields together (0.44 mm in one
  4 mm field, 0.67 mm in two 6 mm fields). The copy builds that with one switch ({"bed0": "before"}).
- Blood in what bed 0 carried, eye 6003, the DELIVERED 4 mm field, the judge's solve (order/e6003_m4.json): the 70
  vessels (5.49 mm) of the superficial bed in the field proper that are gone when bed 0 is out of the graph run at
  0.59 mm/s in the mean (median 0.36) where the superficial bed has 1.64; 27.7 % of their length below a tenth of
  the bed's mean (the bed around them: 13.3 %), none below a hundredth. So blood ran in them, at about a third of the
  bed's speed. Five more eyes are queued.
- Queued (code/q_order2.sh): the same for all that the mended copy lacks in eye 6911 (with its two wide parts);
  and the frozen copy with bed0 "before" (round 1's bed in the graph, bound 1.0) on eye 6911 at 4 mm (with the
  solve), eye 6904 at 6 mm and eye 6003 at the disc: what is left, the judge's rows.

## 04 Dec 11:33 blood in what the order takes; the other order built; halos attributed; the documents begun
- No new note from the coordinator (looked 11:33).
- Blood in what the order takes, delivered 4 mm field, six eyes (order/, design_parts/order_blood.md): mean speed
  0.24 to 0.76 mm/s where the superficial bed has 0.73 to 1.77 (0.2 to 0.8 of the bed's mean); 14 to 65 % of their
  length below a tenth of the bed's mean, 45 % of the 35.7 mm in all (the bed around them: 12 to 17 %).
- Eye 6911, ALL that the mended copy lacks (order + the two wide parts): 147 vessels, 10.3 mm, 0.94 mm/s, 39 % below
  a tenth. By difference the two wide parts (3.9 mm in that field proper) ran at about 1.2 mm/s, about 5 % below a
  tenth, in the DELIVERED network: round 1's bed carried blood into them like their bed's (1.77). A capillary join
  to the neighbourhood did not (section 3 (b)); a bed that is fed elsewhere did.
- The other order built with the frozen copy and {"bed0": "before"} (round 1's bed in the graph, bound 1.0 mm):
  eye 6911 at 4 mm: nothing left; 7.31 mm taken out of what is saved, the delivered amount; superficial bed 619.6 mm
  saved against 605.8 mended; judge B 0 on no way; speeds and still shares of the delivered network. Eye 6904 at
  6 mm: nothing left by the record; judge B: 1 vessel on no way in the field proper, a capillary of round 1's bed 0
  itself (277 um, a loop on one node), the same in the delivered network. Eye 6003 at the nerve head: nothing left;
  judge B 0 on no way; 25 bare tips of drawn vessels in the field proper as delivered (40 without the bed).
- Halos, all seven fields now: 1.5 mm against 1.0: the same network in all seven. 0.8 mm: every piece there; 10 and
  13 lumens of the deep bed differ in the two fields near the nerve head (cases of 6003 and 6904), 0.06 and 0.13 mm
  inside what is saved. Built again with the removal AS DELIVERED: the same 10 and 13 lumens differ. Growth's, not
  the removal's. NOTE for the specification, not the mend's doing: 0.8 + 0.13 = 0.93 mm from the edge of the built
  box is farther than the 0.87 mm that the specification has as the largest reach, and above the 0.9 mm that it
  names as the reason to raise the halo.
- Nerve-head fields with the frozen copy (6003, 6904, 6005, 6001): nothing left; judge B 0 on no way, 0 blind ends;
  bare tips of drawn vessels in the field proper 40 and 44 in two of them (delivered, eye 6003: 25).
- Documents: design_parts/ (00, 40, 50, 60, 61, 65, 70, 80, 90 written; 10, 20, 30 corrected), code/finish.py fills
  every number from the records and writes design.md, findings.md and spec_step11_amended.md from templates.

## 04 Dec 11:34 second note of the coordinator (11:16) read (the clock said 11:33:54; the queue script says 11:36 in its comment, wrongly)
- Read NOTE_FROM_THE_COORDINATOR_1116.md at 11:33: published yardsticks for the holes (Chen, Moult and others 2021:
  share of the parafoveal ring more than 30 um from the nearest vessel skeleton, on pictures of an instrument;
  Krawitz and others 2018: spaces between capillaries far above the control eyes). They are the coordinator's
  reading, not mine: I read neither paper. The two measures are asked of the judge above all, of the builder "if it
  still measures"; nothing changes the choice.
- Done as far as time allows: measure (a) ON THE GRAPH (code/gaps.py --far30; code/q_far30.sh; far30/): the share
  of the tissue farther than 30 um (and 50, 75 um) from the nearest centre line (pieces of bed 1 that are not drawn
  and every drawn vessel), in the ring 0.5 to 1.5 mm from the fovea, in the ring 1.5 to 3.0 mm and in the 6 mm
  field; tissue = the region less the places barred to all three beds and less the lumens of drawn vessels of 25 um
  and more; before / order alone / after; nine eyes (6001 to 6008, 6911). A graph is not a picture: no blur, no
  threshold, no skeleton of a picture; the numbers are given as what they are.
- Measure (b) (the closed spaces by distance from the zone, and the share of area in spaces far above the rest of
  the eye) is NOT done by me: left to the judge. My loop areas (section 6.3) are of the one largest gap only.

## 04 Dec 11:53 all queues through; the documents assembled
- No new note from the coordinator (looked 11:53; the notes of 10:35 and 11:16 are the two).
- Queues: last queue done 11:49:55, gaps queue done 11:50:00, far30 queue done 11:48:34, extra2 done 11:31:47.
- Final counts (code/summ.py, code/gaps_table.py, code/far30_table.py, code/finish.py; work/summ.json,
  work/gaps_summary.json, work/tokens.json):
  - 62 fields of 24 eyes built with the frozen copy (12 of 3 mm, 12 of 4 mm, 24 of 6 mm, 10 odd, 4 at the nerve
    head): nothing left standing on no way in what is saved in any; judge B: 0 on no way, 0 blind ends, 0 islands
    in every field proper. CORRECTION of what I wrote at 10:34 and 11:00 ("built box included"): in the built box,
    outside what is saved, ONE field holds a dead part wider than the bound (eye 6916 at 6 mm: 11 vessels, 1.9 mm,
    1.11 mm across by the census, in the corner of the halo, hanging on places of veins only, its box reaching 0.74
    mm past the edge of the built box). The census scan has the same: 1 of 96 built boxes at the bound 1.0 mm, 94 of
    96 at 0.5 mm. Dead because the box ends; none of it saved.
  - A1: 15.6 million pieces held against each other, 0 without the same piece, 0 other lumens, 0 other labels.
  - Gaps, 24 eyes, superficial bed, 6 mm: largest gap 201 um across (165 to 273) before, 231 (186 to 283) after; the
    largest gap after is the pattern's own in 5 eyes, the order's in 19, the bound's in 0 (4 mm: 5 / 18 / 1; 3 mm:
    18 / 5 / 1). All beds: 96 um (80 to 136) before and after; mend-made in 1 / 2 / 0 eyes. The three worst that the
    mend made: eyes 6908 (283 um), 6910 (274 um), 6903 (273 um), all by the order; their drawings were looked at by
    me (an AI vision model): a small net or strand between drawn vessels with round 1's bed 0 over it, gone after.
  - Tissue farther than 30 um from every centre line, on the graph, nine eyes: superficial, ring 0.5 to 1.5 mm:
    7.1 +- 1.7 % before, 7.5 +- 2.0 % after; 6 mm field 10.9 +- 1.9 % and 11.8 +- 1.8 %; all beds 0.04 % and 0.15 %.
  - Bare tips of drawn vessels at the nerve head, field proper, four eyes: 39 to 44 mended, 18 to 25 delivered.
- Halo of 0.8 mm with the delivered removal, the two fields near the nerve head: the same 10 and 13 lumens of the
  deep bed differ: growth's. 0.8 + 0.13 = 0.93 mm from the edge of the built box (eye 6904).
- The folder holds 396 MB. tmpnet/ still holds 31 MB of test networks of the join candidates: my removal command
  ("rm -rf tmpnet/*" after a cd) was refused by the harness's safety check; I did not go round it.
- Written: design.md (948 lines), findings.md, spec_step11_amended.md, py.sh, proto/README.txt (head).

## 04 Dec 11:54 end of the stage (builder)
- No new note from the coordinator (looked 11:54:19).
- Read the assembled texts once through and corrected them where a later measurement had overtaken an earlier
  sentence: "vessels without blood" of the delivered wide parts (with round 1's bed the two of eye 6911 carried
  blood), "nothing left in the built box" (one field of 96 has a part in its halo), "0.2 to 0.27 mm" (up to 0.28),
  the bare tips at the nerve head (four fields: 39 to 44 against 18 to 25), the reading of the worst drawings (one
  of the three lies between an artery and a vein, not between arteries).
- Delivered: design.md (955 lines), findings.md, spec_step11_amended.md (151 lines), py.sh, proto/ (frozen 10:05:45,
  code unchanged since; README headed), networks/ (eyes 6001 to 6004 at 3 and 6 mm, 113 MB). The folder holds 396 MB.
- Not managed: see design.md, section 9 (thirteen points).
