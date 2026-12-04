# Log of the mend of the bed of the nerve fibre layer (round 3, fourth stage: nfl2/build)

Every time is read from the clock (date -u), UTC. One builder, an AI model. Folder: `octa/round3/nfl2/build/`.

## 2026-12-04 02:32 start
- Folder `nfl2/` did not exist: a fresh start, nothing to take over. No NOTE_FROM_THE_COORDINATOR in `nfl2/` (looked at 02:30 and now).
- Read whole: the judge's `report.md` (347 lines; the eight faults, section 13 'for the specification', section 12 'claims not
  reproduced'), the predecessor's `design.md` (fourteen departures), specification v3 sections 3.6, 2.1, 2.2, 5.1, 5.2, 5.3, 6.1,
  6.2, 6.3, and the predecessor's `proto/nfl.py` (1,288 lines), `wire.py`, the diff of the five changed files against
  `combined/proto`, the end of `field.py` (where the bed is called).
- Copied `nfl/build/proto` to `build/proto` (md5 of every file equal: `work/md5_proto_predecessor.txt`); copied the grown
  eyes 6001 to 6008 into `build/cache` (same bytes as the judge's grown eyes: `work/md5_cache.txt`). `py.sh` runs a script
  at nice 15, one thread, 2.5 GB of address space at most.
- Machine at start: load 1.2 to 2.7, 10 GB free memory, 13 GB free disk.

## 02:54 step 2a: the wall asked in space, on the predecessor's code with nothing else changed
- Hypothesis (the predecessor's, reproduced by the judge for eye 6001): asking the wall in space too leaves the macular fields
  byte for byte. Change: `nfl.Walls.hit` also stops a piece of a capillary or a join whose axis comes nearer IN SPACE to the axis of
  a drawn piece than its lumen radius + 4 um (the planar test of the first rebuild stays beside it). The copy is
  `work/steps/proto_2a_wall_in_space` (the predecessor's proto with this one change). Queue `work/q_2a.sh`.
- Out (`work/cmp_bytes.py` against the predecessor's delivered networks): eyes 6001 to 6008 at 3 mm: **8 of 8 with the bytes of
  the delivered networks** (node table, segment table, layer file), each built in a fresh process with its own PYTHONHASHSEED;
  11.3 to 16.3 s, 402 to 482 MB at loads of 1.8 to 4.2. The disc fields of eyes 6001, 6002, 6003 differ from the predecessor's
  (as they must). Disc fields 16.0 to 27.9 s, 548 to 664 MB. The 6 mm field of eye 6001 and the count of pieces inside drawn
  lumens (`work/q_2a_measure.sh`: the judge's `jm_through.py` and wiring rows on the four disc fields) are running.
- Planned design of the mend (decided while reading; each part is measured below before it is kept):
  1. No removal and no peel: a piece of the bed is MADE only if it lies on an *ear*: a way without a repeated node, of at most
     E mm of capillary and join, between two different places where the bed hangs on what stands (a landing on bed 1, a root of a
     tie; not two arteries, not two veins). So nothing can stand on no way, and the reach is E plus the reach of a link.
  2. The wall in space (done above).
  3. Nerve head: the places are the ends of the parts of capillaries on the head (inner end feeding, outer end draining), and a
     bare drawn tip takes the nearest point of the bed that stands.
  4, 5. Switches for the wander, the links at wall-made ends, oblique joins with hashed spacing, and the sides of the links.

## 03:14 step 2a measured; steps 1 and 3 written and tried on three fields
- No note of the coordinator in `nfl2/` (looked at 03:13).
- STEP 2a, disc fields with the wall asked in space and nothing else changed (`work/m/s2a`; the second judge's `jm_through.py`,
  unchanged: pieces of the bed whose lumen overlaps another in space, beyond 20 um of a junction they share): against a drawn
  artery or a drawn vein **0 pieces in each of the four eyes** (the judge had 44, 47, 47, 30 without the test in space). The
  6 mm field of eye 6001 built too (25.5 s, 729 MB). By the judge's wiring rows these four fields, which still have the
  predecessor's removal, hold: eye 6001 nothing; eye 6002 the island; eye 6003 34 vessels, 3.17 mm on no way; eye 6004 two
  vessels of the bed, 0.27 mm, on no way (new with the wall in space: the removal's fault, not the wall's).
- STEPS 1 AND 3 written (`proto/nfl.py`, 1,5xx lines; the parts that changed are `standing_interface`, `left_standing`,
  `lay`, `_links`, `_head_ties`, `_tip_ties`, `_ears`, `_check_ways`; `_on_no_way` and `_nerve_head` are gone):
  * NO REMOVAL, NO PEEL: `_ears`. Every node within E = 0.43 mm (of capillary and join) of a place where the bed hangs on what
    stands belongs to the nearest such place ("foot": a landing on a vessel of bed 1 that is on a way; the root of a tie).
    A piece between two feet is the middle of an ear when the way from the first node that stands on one side to the first
    that stands on the other, plus the larger of their witness lengths, is at most E, and the two are not two arteries or two
    veins. Said again until nothing is added. What is on no ear is not made. Nothing is taken out afterwards.
  * links in ONE step: every link point takes its nearest landing that it can reach; of two such links that touch (two on one
    landing touch) the later by name is not made. The first rebuild's departure 3 (a piece only where bed 1 is in reach) is off.
  * what the other beds left standing on no way (wider than their bound) may take a landing and an ear may run through it.
  * nerve head: the places are the two ends of the stretch of every part on the head (inner: feeding, outer: draining); a
    bare drawn tip takes the nearest free point of the bed that stands.
  * a check in every build record (`check_of_ways`): the prototype's block rule with no bound over the bed as made.
- First try (one-round ears with special cases for links and ties at points that stand): eye 6001 at 3 mm: made over asked
  0.898 (first rebuild 0.909), check 0 pieces on no way. Disc field of eye 6003: check 0; all 2.01 mm that the other beds
  left standing in what is saved are on a way now; but 31.3 % of the bed on the head on no ear. Why: with one round a stretch
  between an arterial tie and a join that leads to another arterial tie is on no ear. Places at the ends of parts only:
  a part that leaves the head had its next anchor too far. So: (a) the last point on the head of a part that leaves it is
  a place too (23.4 % on no ear); (b) the ear rule with witness lengths, said again: **8.0 % of the bed on the head on no ear**,
  bed on the head 49.7 mm where rule 2.2 asks 58.7 (0.85), 534 ties, 11 of 22 bare tips of the built box given a tie.
  The macular field of eye 6001 has the same bytes under both forms of the ear rule (a check of the second writing).
- Running: `work/q_dev.sh v1`: the fourteen development fields with this version.

## 03:20 the fourteen development fields with the first version (v1), and two things tried on the links and the bound
- `work/nets/v1` (ears of 0.43 mm in which links and ties count next to nothing; `work/steps/proto_v1` is that code):
  the check of ways finds **0 pieces of the bed and 0 pieces of links or ties on no way in all fourteen fields**. Made over
  asked in the eight 3 mm fields 0.898, 0.913, 0.987, 0.953, 0.846, 0.946, 0.884, 0.926 (mean 0.919; first rebuild 0.928).
  Nerve head, eyes 6001 to 6004: on no ear 6.6, 10.5, 8.0 % and (6004: see the table of v2); bare tips left in the built box
  5, 9, 11. 14 to 18 s per 3 mm field at loads of 5 to 6, 419 to 509 MB; disc fields 18 to 26 s, 588 to 664 MB.
- THE REACH, thought through before more is built: a piece of a link or of a tie lies up to 0.12 or 0.30 mm from its point, so
  with ears in which they do not count the pieces of a tie would read 0.30 mm farther than the bed. So an ear is now measured
  IN THE PLANE FROM FOOT TO FOOT, links and ties included, and a tie of a bare tip is laid only when its length and the
  witness length of its point are together at most E. Then every piece reads the same distance: E and what a link reads.
- TRIED, NOT KEPT (a probe, eye 6001 at 3 mm): "a link point lands only on its own ground" (nodes to which no other link
  point is nearer but for two widest lumens and the gap; then no two links can touch and no link reads another): 2,277 of 7,135
  link points find no node on their ground, because every interruption of a capillary makes two ends that face each other 10
  to 40 um apart; made over asked 0.798. The one step stays: of two links that touch the later by name is not made.
- PROBE, the bound of an ear (eye 6001 at 3 mm, links counted in the length): E = 0.45 mm: 137.62 mm of capillary and 27.62 mm
  of joins on ears, made over asked 0.894; E = 0.55: 138.05 and 27.75, 0.897; E = 0.70 and E = 5 mm (no bound): the same
  138.05 and 27.75, 0.897. **The bound costs 0.3 % of the bed.** E = 0.45 mm is taken: with what a link reads of the other
  beds (0.39 mm, counted below) the reach is 0.84 mm, under the 0.85 mm that the interface of 3.6 allows.
- Running: `work/q_dev.sh v2` (E = 0.45, links and ties counted).

## 03:29 v2 (ties counted in the length of an ear) fails on the head; the ear rule gets a witness length and a debt (v3)
- `work/nets/v2` (E = 0.45 with links and ties counted at their length in the plane): macular fields as v1 (made over asked
  0.894, 0.906, 0.982, 0.951, 0.844, 0.936, 0.880, 0.920), check 0 everywhere; but **on the head 28.6, 32.4, 28.5 % of the bed on
  no ear** (v1: 6.6, 10.5, 8.0): a tie is 50 um long on average and up to 0.30 mm, and an ear that carries the lengths of the
  ties of what it hangs on cannot take another ear. Tables of v1 and v2 are in the build records under `work/nets/v1`, `v2`
  (the tables and layer files are deleted; the code is `work/steps/proto_v1`, `proto_v2`).
- What the reach is for, written down: a field is wrong near the edge of its box in what GROWTH made (bed 1), not in what the
  eye holds (layers, hashes, drawn pieces, which are given 0.25 mm beyond the box). So two numbers are kept for every node
  that stands: its WITNESS LENGTH (the length of bed, ties not counted, within which everything lies that makes it stand) and
  its DEBT (the length in the plane, ties counted, within which every LINK lies that makes it stand; none for a part that
  stands by ties alone). An ear is made when both stay within E. Then: the other beds are read within E + what a link
  reads (0.84 mm); the drawn vessels within two ties and an ear (1.18 mm; they are given 1.25 mm from what is saved).
- Three more changes for a sum that holds: (1) the search of a link point for its landing reads no join of the bed (a link
  that would pass a join is not made, after the one step between links), so that what a point finds does not hang on the
  joins about another point; the same for ties; (2) a landing keeps 15 um along its vessel from both junctions (the first
  rebuild: a fifth of the vessel's length, which reads the whole vessel of bed 1); (3) a tie of a bare tip to a point that
  hangs on another bed only if its length and the debt of the point are within E.
- Tried on two fields: disc field of eye 6003: 8.1 % of the bed on the head on no ear, bed on the head 49.7 mm of 58.7 asked,
  check 0, the 2.01 mm of bed 1 left standing in what is saved all on a way; eye 6001 at 3 mm: made over asked 0.886 (links
  not made because they would pass a join: 141 of 4,953; v1 let such a point try its next landing).
- Running: `work/q_dev.sh v3`.

## 03:40 the nerve head looked at; the ties made shorter (v4)
- v3 on the fourteen development fields (`work/nets/v3`, records only): check 0 pieces on no way everywhere; made over asked at
  3 mm 0.886, 0.901, 0.974, 0.946, 0.840, 0.925, 0.874, 0.914; head on no ear 7.2, 13.6, 8.1 % (eyes 6001 to 6003).
  (The queue script was edited while it ran and broke after the last field; nothing lost.)
- Eye 6002, the worst head. Probes: 12 roots tried per place are too few (they are ends of pieces 12 um apart on one
  vessel): with 48, 581 of 593 places find an artery (551) and 13.6 -> 11.8 % on no ear. 34 ties were not laid because they
  would pass a join: now THE JOIN GIVES WAY TO THE TIE (95 joins in that field): 8.4 % on no ear, 592 of 593 places tied.
- LOOKED at the head of eye 6002 (`work/look.py`, a drawing of the network; I am an AI vision model, weak evidence): the bed
  radiates from the cup as it should, but the ties are a hairball: stars of straight twigs of up to 0.3 mm that fan from the
  tip of a thin drawn twig, and a ring of ties along the disc margin. 32.8 mm of ties on a head with 55 mm of bed.
  Mended as far as a rule does it: (1) no "free tips first" for a place (a bare tip gets its one tie by the tip rule);
  (2) PROBE of the reach of a tie, eye 6002: 0.08 mm: 27.5 % of the bed on the head on no ear, ties 15.1 mm; 0.12: 14.9 %,
  23.6 mm; 0.18: 9.4 %, 29.3 mm; 0.30: 8.4 %, 32.8 mm. Taken: 0.18 mm (set on eye 6002); (3) the two places of a stretch take
  one feeding and one draining tie the way round that makes the two ties shorter together (before: as wanted first):
  at 0.18 mm 7.6 % on no ear and 24.2 mm of ties, 18.5 mm of them outside the lumen they hang on; (4) an arterial tie has the
  lumen a1 of specification 5.3 (the first rebuild took a2). The ties stay a tell of the head: 592 of them, 31 um
  outside the lumen on average.
- Running: `work/q_v4.sh`: the fourteen fields, judge B's wiring rows on the field proper and over what is saved, lumens in
  space and the head rows on the disc fields, two pairs of bytes, the same tissue for 3 mm in 6 mm of eyes 6001 and 6005.

## 03:45 v4 on the development fields: judge B's wiring rows
- No note of the coordinator in `nfl2/` (looked at 03:45).
- `work/nets/v4` (`work/steps/proto_v4`): made over asked at 3 mm as v3. Nerve head, eyes 6001 to 6004: on no ear 5.9, 7.6, 4.4,
  6.6 % of the bed on the head; bed on the head over what rule 2.2 asks 0.90, 0.84, 0.84, 0.82; ties 479, 592, 546, 480.
- JUDGE B'S WIRING ROWS, unchanged code (`jm_wiring3.py`, field proper; `work/m/v4/wiring_*.json`): the eight 3 mm fields, the 6 mm
  field of eye 6005 and the four disc fields: **blind ends 0, islands 0, vessels on no way from an artery to a vein 0,
  one-sided parts 0 in all thirteen** (first rebuild: an island in the disc field of eye 6002, 34 vessels and 3.17 mm in that
  of eye 6003, 44 pieces in the 6 mm field of eye 6005). Tips of drawn vessels with nothing at them in the disc fields: 9, 10,
  12, 13 (first rebuild 28, 30, 30, 30; the delivered refined prototype 18 and 25 in eyes 6001 and 6003).
  Over what is saved less a rim of 50 um (`jm_saved_wiring.py`): nothing of the bed and nothing of the superficial bed; 1 to
  4 vessels of the deep or the intermediate bed at the saved edge in seven fields (0.02 to 0.50 mm), the artefact that the
  second judge names in section 3 of its report for this row (the same in the delivered prototype by that account, which I did not check; not this bed's).
- A MISTAKE OF MINE: I added a switch to `proto/nfl.py` while the queue was building; the 6 mm field of eye 6001 met the file
  half changed (KeyError) and is missing from v4. From now on a queue runs on a frozen copy (`PROTO=work/steps/...`).

## 03:54 v4: lumens in space on the disc fields; ties moved onto the head (v6)
- No note of the coordinator in `nfl2/` (looked at 03:52).
- Bytes, v4: the 3 mm field of eye 6001 and the disc field of eye 6003 from two fresh processes with PYTHONHASHSEED 6001/777
  and 6003/4242: the same bytes in nodes, segments and layers (`work/m/v4/bytes.txt`). To be said again for the last code.
- The second judge's `jm_through.py` on v4 (`work/m/v4/through_*.json`), disc fields of eyes 6001 to 6004: the bed against a
  drawn artery or vein 0 pieces in all four (first rebuild 44, 47, 47, 30). But NEW with my ties: links against "a vessel
  between beds that is no link" (my ties) 25, 49, 26, 21 pieces overlap, 14, 28, 17, 13 run through (step 2a: 2, 0, 4, 4);
  the bed against the superficial bed 20, 18, 14, 15 pieces (step 2a: 14, 9, 4, 9).
- Cause: a tie may take a root up to 0.18 mm beyond the head, where links and the superficial bed stand, and neither the search
  of a link nor that of a tip tie read the other. CHANGED (v6, `work/steps/proto_v6`): (1) the root of a tie of a place lies
  ON the head (drawn ends within disc_edge x the disc radius; before: within that + tie_reach), so a tie of a place stays
  where no other bed is; (2) a link is not laid through a tie (the search for its landing reads the lumens of the ties,
  taken 1.35 x the widest capillary lumen wide); (3) the tie of a bare tip is not laid through a vessel of the superficial
  bed, a vessel between beds, a link that is made or a tie of a place.
- Running: `work/q_v6.sh` (disc fields of 6001 to 6004 with the frozen copy; wiring, lumens in space, head, saved), behind
  `work/q_item4.sh` (the probes of the ladder on the frozen v5) on the one lock.

## 04:06 v6 on the disc fields; what is still in the way on the head
- v6 (roots of ties on the head only; links clear of ties; tip ties clear of other vessels), disc fields of eyes 6001 to 6004,
  judges' code (`work/m/v6`): blind ends, islands, vessels on no way, one-sided parts 0 in all four. Links against a vessel
  between beds (my ties): 5, 2, 11, 5 pieces overlap and 3, 0, 2, 0 run through (v4: 31, 52, 38, 26 and 17, 28, 19, 13);
  beyond 20 um of a junction they share 1, 0, 0, 0. The bed against the superficial bed: 20, 18, 14, 14 pieces, unchanged:
  capillaries of the bed that pass a vessel of the superficial bed in space near the disc margin; rule 3.6 has no test for it
  (the first rebuild had 14, 9, 4, 9; in a macular field there is none).
- THE PRICE: on no ear on the head 6.3, 10.3, 5.4, 8.1 % (v4: 5.9, 7.6, 4.4, 6.6): eye 6002 is over the tenth. Bare tips of
  drawn vessels in the field proper (judge B) 14, 16, 21, 14 (v4: 9, 10, 12, 13; the delivered prototype 18 and 25 in eyes
  6001 and 6003).
- v7 (a tie is also not laid through a vessel of the superficial bed or between beds), eye 6002 with roots on the head: 13.3 %
  on no ear: the capillaries that pass a vessel of the superficial bed cannot be tied, because their tie starts inside
  that lumen. So the fault is the capillary's, not the tie's.
- v8 (`work/steps/proto_v8`): A CAPILLARY AND A JOIN ARE NOT LAID THROUGH A VESSEL OF THE SUPERFICIAL BED OR BETWEEN BEDS: the
  test of a link, in space (axes nearer than the two radii and the clearance), an end like one that a drawn wall makes
  (`clear_of_beds`). And a number for how far outside the head the root of a tie may lie (`tie_root_beyond`).
  PROBE running (`work/q_root.sh`): 0, 0.06 and 0.18 mm on the disc fields of eyes 6002 and 6003.
- A MISTAKE OF MINE: I stopped a queue script and not its child; the child (old code) went on building into the folder of the
  new run. Seen in the log within a minute; everything of that probe deleted and started again. A queue is stopped with its
  children from now on.
- The same tissue, v4 code: the 3 mm field in the 6 mm field of eyes 6001 and 6005, field proper (100,747 and 86,615 pieces) and
  what is saved (164,350 and 143,287): no piece without the same piece, no other lumen, either way (judge B's code).
- The 6 mm field of eye 6001 (v5 code = v4): blind ends 0, islands 0, on no way 0 (field proper).
- Ladder probes so far (eyes 6001, 6002, 6005; `work/rows.py`): wander 6 um: within 10 degrees of the fibre axis 0.839 -> 0.754,
  A7 1.060 -> 1.074, loop area wall to wall 4,622 -> 4,297 um2, closedness wall to wall 0.199 -> 0.164. Wander 12 um: within
  10 degrees 0.479, capillary length over chord 1.013. The first rebuild on the same three eyes: A3 3,998, A4 0.204, A7 1.048.

## 04:17 v8: capillaries clear of the other beds; where the root of a tie may lie; probes of the wall end
- No note of the coordinator in `nfl2/` (looked at 04:14).
- v8 on the disc fields of eyes 6002 and 6003 (PROBE of `tie_root_beyond`, judges' code; `work/m/p_root_*`): the bed against the
  superficial bed 0 pieces in both at every value (v6: 18 and 14). Roots on the head only (0): on no ear 12.1 and 8.7 % of the
  bed on the head, ties 31.4 and 33.9 mm; up to 0.06 mm outside: 9.7 and 6.5 %, 25.8 and 28.5 mm; up to 0.18 mm outside (the
  reach of a tie itself): 9.2 and 6.6 %, 25.0 and 27.4 mm. Links against a vessel between beds at 0.18: 2 and 11 pieces
  overlap, 0 and 2 run through, none beyond 20 um of a junction they share. Wiring rows 0 in all six builds; bare tips in the
  field proper 15/15/16 and 20/20/20. TAKEN: 0.18 (the least loss and the shortest ties; set on eyes 6002 and 6003).
  Still there by the second judge's count in space, beyond 20 um of a shared junction: links against the superficial bed 14 and
  5 pieces (4 and 0 run through), links against the intermediate or deep bed 1 and 5 (the bed reads no lumen of those beds),
  the bed against a tie 6 and 5 (0 run through), the bed against a link 10 and 6 (0 run through).
- PROBES OF THE WALL END (item 4b), eyes 6001, 6002, 6005 at 3 mm (`work/rows.py x_base x_bnone x_bshift`):
  no link at an end that a wall made: made over asked 0.886/0.901/0.840 -> 0.662/0.708/0.608; bed in the ring 5.75 -> 3.83
  mm/mm2; links per mm2 74 -> 40; ends of parts 57 -> 30 per mm2; share of ends 3 to 6 um from a wall 0.128 -> 0.012.
  It removes the row of ends by removing a third of the bed: not kept.
  A hashed stop 0 to 60 um before the wall: made over asked 0.762/0.803/0.712: not kept.
- Built and tried on a dense field of 1.5 mm at (1.6, 0.4) of eye 6001 (PROBES): "a link there only where the part would
  otherwise be on no ear" (`wall_end: spare`: the ears said twice, first without the links of wall ends; 454 of 749 such
  links not needed): made over asked 0.974 -> 0.906, links 18.6 -> 15.0 mm: the stretch between the last join and the wall
  becomes a blind end and is not made. With a join asked at every wall end as well (`wall_join`): 0.952, links 14.3 mm,
  joins 17.5 -> 19.4 mm. Both cost reach: two sayings read E + E.

## 04:35 the ladder (item 4) and the still tenth (item 5): probes on eyes 6001, 6002, 6005
- No note of the coordinator in `nfl2/` (looked at 04:35).
- All on frozen copies (v5 for x_*, v9 for L_*, F_* and x_c1 to x_c3); rows by the judges' code, unchanged (`work/rows.py`,
  mean of the three eyes; "first" = the second judge's own files of the first rebuild on the same three eyes).
  | row | first | mended, no switch | wander 6 um | wander 12 um | gap end joins | join shift 20-60 um + hashed spacing | shift alone |
  | A3 loop area wall to wall, um2 (4,940 +- 25 %) | 3,998 | 4,623 | 4,297 | 4,661 | 4,305 | 3,142 | 4,145 |
  | A4 closedness wall to wall (0.60) | 0.204 | 0.199 | 0.164 | 0.188 | 0.250 | 0.050 | 0.096 |
  | A7 length over chord between junctions (1.10) | 1.048 | 1.060 | 1.074 | 1.060 | 1.048 | 1.138 | 1.091 |
  | within 10 degrees of the fibre axis / of the perpendicular | 0.835/0.120 | 0.839/0.118 | 0.754/0.100 | 0.479/0.069 | 0.837/0.116 | 0.849/0.008 | 0.834/0.009 |
  | links per mm2; ends of parts per mm2 | 74.7; 57.7 | 73.9; 57.3 | 73.7; 57.5 | 75.3; 58.3 | 71.9; 54.8 | 73.2; 58.0 | 76.1; 60.7 |
  | made over asked, eyes 6001/6002/6005 | 0.898/-/- | 0.886/0.901/0.840 | 0.883/0.892/0.828 | 0.888/0.900/0.837 | 0.901/0.908/0.848 | 0.854/0.866/0.786 | 0.880/0.892/0.807 |
- (a) THE WANDER (`wander_um`, a tissue noise of unit variance with wavelengths 0.15 and 0.5 mm that moves every traced point
  across the fibre axis before any test): costs nothing of the amount; A7 does not move with it (the vessels between
  junctions are 68 um long, the waves 150 um and more); A3 stays in its tolerance. LOOKED at the densest corner of eye 6001
  on the Triton, enlarged, beside two parts of a real scan (`work/tmp/with_real_look_wander_triton_zoom.png`; I am an AI
  vision model, weak evidence): without the wander faint straight parallel streaks at an even pitch, with 6 um they are
  still there in places, with 12 um I do not find them; the real parts show none. Picture rows of that one eye, two
  acquisitions: nothing beyond the noise but the largest connected piece (Triton 0.198 -> 0.169 -> 0.149, real 0.096; PLEX
  0.170 -> 0.175 -> 0.129, real 0.128). TAKEN: 12 um (set on eyes 6001, 6002, 6005 by the rows and on eye 6001 by the look).
- (b) THE WALL END: see 04:17: every variant pays with the amount; not kept.
- An end that the least gap to a capillary of higher priority made reaches out with a join instead of a link (`gap_end: join`):
  A4 0.199 -> 0.250, the amount + 1.5 %, links - 3 %. TAKEN (set on eyes 6001, 6002, 6005).
- (c) joins that do not stand square: the join angle 82 -> 61 degrees and the share of the length across the fibres 0.118 ->
  0.009, A7 1.060 -> 1.091 (shift alone) and 1.138 (with hashed spacing); but a quarter of the shifted joins fail the test
  against the capillary they land on (1,118 of 4,400 in eye 6001: a join that comes in flat runs beside it), A4 falls to
  0.096 / 0.050 and the amount 1 to 6 %. Running: a shorter shift (0 to 40 um) and the hashed spacing alone.
- THE STILL TENTH (item 5), judge B's solve with the specification's boundary conditions (`work/ftab.py`): share of the bed's
  length below a tenth of its mean speed, ring 0.5 to 1.4 mm: first rebuild 0.094 +- 0.011 (8 eyes; 0.091/0.119/0.087 in eyes
  6001/6002/6005); mended 0.091/0.101/0.087; with the rule of sides (`link_sides`: the link points of a part want in turn the
  node of the superficial bed with the largest and the least lean among the clear ones) 0.086/0.093/0.082. The gain is
  0.006; it costs 30 % more length of links (41.0 -> 53.3 mm in eye 6001) and 2 % of the amount. NOT KEPT. The superficial
  bed itself has 0.113/0.149/0.107 by the same solve: the bed stands no stiller than what it hangs on.
- THE REACH ON THE HEAD: the pairing of the two places of a stretch read the whole stretch (up to 0.70 mm). Now a pair only
  within `tie_pair` (PROBE on the head of eye 6002: 0: 17.6 % on no ear; 0.2: 15.2; 0.35: 10.7; 0.5 and unbounded: 9.2;
  TAKEN 0.5), and a place without a pair reads the direction of its own part.

## 04:45 the code is frozen (`work/steps/proto_final` = `proto/`); the last queue runs
- (c) decided: the hashed spacing alone gives loops of 2,566 um2 (below the tolerance of A3) and closedness 0.093: NOT KEPT.
  A shift of the landing by 0 to 40 um (to a hashed side): the share of the bed's length across the fibres 0.118 -> 0.039,
  join angle 82 -> 69 degrees, A3 4,826 um2, A4 0.180, the amount the same (0.893/0.904/0.842): TAKEN.
- THE CANDIDATE (wander 12 um, a join at a gap end, landings moved 0 to 40 um), PROBE on eyes 6001, 6002, 6005 with the frozen
  v10, beside the mended bed without these (and the first rebuild on the same eyes): A3 wall to wall 5,390 um2 (4,623;
  3,998), between centrelines 6,860 (5,900; 5,235); A4 0.216 (0.199; 0.204); A7 1.084 (1.060; 1.048); within 10 degrees of
  the fibre axis 0.477 (0.839; 0.835), of the perpendicular 0.034 (0.118; 0.120); links per mm2 73.5 (73.9; 74.7); ends of
  parts per mm2 56.9 (57.3; 57.7), 13.4 % of them 3 to 6 um from a wall (12.8; 12.6); made over asked 0.883/0.905/0.833
  (0.886/0.901/0.840). Still share by judge B's solve 0.081/0.066/0.122 (0.091/0.101/0.087).
  What it does not touch: the ends in rows at drawn walls and the link at every end (b).
- Defaults set in `proto/beds.py`: wander_um 12, gap_end "join", join_shift (0, 0.04), tie_pair 0.5, tie_root_beyond 0.18,
  clear_of_beds on. `work/q_final.sh` (frozen copy): the fourteen networks into `networks/` with the judges' rows; the 4 mm
  fields at 2 mm nasal; the twelve 6 mm fields; bytes twice; the same tissue (3 mm in 6 mm, an odd field, on and across the
  nerve head); halos 0.2 to 1.5 mm; PROBE without the bed.

## 04:57 a regression found on the delivered networks and mended; the code frozen again (`work/steps/proto_final2` = `proto/`)
- Judge B's wiring rows on the fourteen networks of the first freeze (`work/m/final`): blind ends 0, islands 0, vessels on no way
  0, one-sided parts 0 in all fourteen; bare tips in the disc fields 12, 15, 17, 15; on no ear on the head 7.3, 7.7, 6.5, 9.2 %.
  BUT crossings of the bed with itself at one depth: 1 in the 3 mm field of eye 6008, 3 and 2 in the 6 mm fields, 3, 7, 1, 2 in
  the disc fields (the first rebuild had 0 in all eight 3 mm fields; v4 of this stage 0 to 1). `work/diag_cross.py`: both
  pieces of every pair are pieces of joins: since the landing of a join is moved along, two joins between the same two
  capillaries can stand as an X (the rule of 40 um lets them when their ends are 40 um apart on both capillaries).
- MENDED: of two joins of one sheet that cross en face the one whose origin comes later by name is not made (one step).
  The first freeze is not delivered; its records are in `work/m/final`.
- A removal that I asked for (`rm -rf` of the networks of the first freeze, with a wildcard) was refused by a safety check of
  the tool and was not run. Nothing was removed: the fourteen networks are built again over their names (a marker file
  `<name>.of_this_freeze` says that a network is of the second freeze), and every test of the second freeze writes into new
  folders (`work/m/fin*`, `work/nets/fin*`). The folders of the first freeze stay (`work/m/final`, records only).
- Running: `work/q_final.sh` on the second freeze (log `work/q_final2.log`).

## 05:02 while the last queue runs
- No note of the coordinator in `nfl2/` (looked at 05:01).
- Second freeze, first rows: the 3 mm field and the disc field of eye 6001: blind ends, islands, vessels on no way, one-sided
  parts, crossings of the bed with itself at one depth: 0 (judge B's code). `work/diag_cross.py` on the 3 mm field of eye
  6008: 0 (was 1). The rule takes 2 to 5 joins of about 3,300 per 3 mm field.
- PROBES for item 7 (the second freeze; eyes 6001, 6002, 6005; a network changed for a test, no model): drawn vessels with a
  lumen below 12 um are no walls for the bed: made over asked 0.883/0.905/0.833 -> 0.901/0.927/0.842; below 15 um:
  0.918/0.941/0.873.
- What rule 2.2 asks, the second judge's code run here: the prototype's layer model for eyes 6001 to 6008
  (`work/m/expect/prototype.json`) and the package's for seeds 1 to 300 (`work/m/expect/package.json`: ring 3.77 +- 1.42
  mm/mm2, window at 2 mm nasal 18.69 +- 2.98): the judge's numbers again.
- Cost so far (loads 3.7 to 5.4): 3 mm 10.1 to 12.4 s (the bed 1.8 to 2.9 s), 421 to 518 MB; disc 16.1 to 22.8 s (5.7 to
  10.0 s), 597 to 686 MB; 6 mm 30.5 to 33.4 s (7.2 to 8.4 s), 705 to 779 MB.
- A3, which definition: according to PubMed, Chan et al. 2012 (doi:10.1167/iovs.12-10265) labelled the vessels by perfusion
  with phalloidin and measured "capillary loop area" on confocal images; the abstract does not say how a loop was outlined.
  The full text was not read here.
- Texts written so far: `spec_parts/part1.md` (the rule), `part3_rule.md` (the reach), `part4.md` (the interface),
  `part7.md` (the fourteen departures).

## 05:25 pictures of the second freeze; sheets; looks
- No note of the coordinator in `nfl2/` (looked at 05:25).
- Rendered (render_v1 unchanged; Triton and PLEX Elite; two acquisitions): the delivered mended networks of eyes 6001 to 6008
  (`pictures/renders/mended*`), and the delivered networks of round 1's bed and of the first rebuild for eyes 6005 to 6008
  (read through links; eyes 6001 to 6004 of those two are the second judge's renders). Measured with judge B's
  `pic_measure.py` (unchanged). ROWS AT EQUAL LENGTH OF LINE, eyes 6001 to 6004, mean of two acquisitions
  (`pictures/pic_rows.py mended`; `work/m/pictures_mended.json`), real | round 1 | first rebuild | mended:
  Triton: closed share of the dark ground 0.158 | 0.395 | 0.385 | 0.379; share of the line in links 0.311 | 0.457 | 0.446 |
  0.456; alignment between strands 0.069 | -0.159 | -0.153 | -0.145; free ends per mm 24.7 | 21.3 | 20.9 | 20.9; largest
  connected piece 0.096 | 0.193 | 0.197 | 0.197.
  PLEX Elite: 0.088 | 0.302 | 0.285 | 0.282; 0.303 | 0.415 | 0.405 | 0.407; -0.095 | -0.151 | -0.112 | -0.141; 19.6 | 19.9 |
  19.9 | 20.1; 0.128 | 0.181 | 0.175 | 0.151.
  No row moves by more than two acquisitions of one network differ (0.018 to 0.053 for the shares; 0.3 to 0.5 ends per mm);
  every row that missed the real scans still misses them. The mend is not seen by these counts.
- LOOKED (I am an AI vision model; weak evidence) at `sheets/with_real_triton_3mm_densest_corner_enlarged.png`: eye 6001: the
  straight parallel streaks of the first rebuild are not there now; eye 6002: where the bed is densest a bundle of parallel
  curved lines can still be told; the real parts show nothing of the kind. And at the drawings of the nerve head of eye 6001
  (`sheets/for_the_owner_nerve_head_eye6001_*.png`): after the first rebuild straight ladders with square rungs and bare
  sectors on the head; now wandering capillaries, joins that lean, the head covered between cup and margin, and many
  straight ties, some in stars about the end of one drawn twig: the ties are what gives the head away.
- Running: the macula study's harness (AngioVue 3 mm, quick) on the mended networks of eyes 6001 to 6004, two acquisitions
  (`work/q_harness.sh`), for the row that the second judge found to go farther from real (the tracer's free ends).
- The queue of the second freeze is at the lumens in space of the fourteen networks (loads 4 to 7).

## 05:26 the coordinator's note of 05:15 read
- READ `nfl2/NOTE_FROM_THE_COORDINATOR_0515.md` at 05:25 (a process of 12 GB of another run was killed by the kernel at 05:06;
  runs of changed code get a memory and a time limit; any process under about 2 GB).
- None of my jobs died: no line of my queue logs has an exit other than 0 between 05:00 and 05:25.
- My runs go through `work/run.sh`: one at a time, `ulimit -v` 2.5 GB of address space for a build (3.5 GB for a measurement,
  6 GB for a rendering, whose resident memory was 0.3 to 0.46 GB by `ps`); the largest build of the stage held 0.78 GB
  (the record of every build has its peak). NEW from now: every run has a time limit too (`timeout`, 900 s), and the
  harness runs, which use the harness's own starter, are started under `ulimit -v 4000000` and `timeout 600`.
  The probes of this stage that ran before 05:26 had the memory limit and no time limit; none ran away.

## 05:41 the second freeze measured: the fourteen networks, the window at 2 mm nasal, the twelve 6 mm fields
- No new note of the coordinator in `nfl2/` (looked at 05:33; the one of 05:15 is read).
- THE FOURTEEN DELIVERED NETWORKS (judges' code, unchanged; `work/m/fin`): blind ends, islands, vessels on no way, one-sided
  parts, crossings of the bed with itself at one depth: 0 in all fourteen (field proper). Pieces of the bed in a drawn
  lumen in space 0; against the superficial bed 0. Bare tips in the disc fields 12, 15, 17, 15. Bed on the head 31.2, 30.1,
  27.9, 24.1 mm/mm2 (rule 2.2: 35.2, 35.1, 33.8, 29.6).
- ROWS OF THE BED, eight eyes (`measured.json`): ring 4.84 +- 1.63 mm/mm2 (0.80 to 1.08 of the rule by eye); A1 19.86 +- 4.38;
  A3 wall to wall 4,685 +- 995 um2 (between centrelines 6,010 +- 1,203); A4 0.159 +- 0.092 (0.203 +- 0.111); A6 0.021;
  A7 1.087 +- 0.024; within 10 degrees of the fibre axis 49.0 %, of the perpendicular 2.9 %; links 60.1 per mm2; ends 46.1
  per mm2, 26.8 % nearer than 8 um to a drawn wall; made over asked 0.883, 0.905, 1.005, 0.969, 0.833, 0.940, 0.877, 0.935.
- FLOW (judge B's solve; ring): share of the bed below a tenth of its mean speed 0.106 +- 0.027 (the first rebuild by the
  same reading of the judge's files 0.094 +- 0.012; by eye now 0.081, 0.064, 0.092, 0.134, 0.122, 0.100, 0.143, 0.109);
  the other beds' rows are the first rebuild's to 0.003.
- THE MACULA STUDY'S HARNESS on the AngioVue (eyes 6001 to 6004, two acquisitions; `work/htab.py`): the tracer's free ends
  per mm: real 10.09; round 1's bed 8.23; first rebuild 7.36; mended 7.48 (two acquisitions differ by 0.20). The row that
  the first rebuild moved away from real stays there.
- THE TWELVE 6 mm FIELDS (`work/m/fin_six`, and eyes 6001, 6005 of the delivered): eleven have 0 blind ends, 0 islands, 0
  vessels on no way in the field proper. EYE 6701 (a judging eye; built once, after the freeze): an island of the
  SUPERFICIAL bed, 15 vessels, 1.535 mm; nothing of the bed of the nerve fibre layer. The second judge found that island
  in the 3 mm field of that eye in the first rebuild and in the delivered prototype (9 and 10 vessels, 0.67 mm).
  Running: a PROBE of that field without the bed (`work/q_6701.sh`), to see whether the island is there without it.
  Eye 6101: one vessel of the superficial bed (0.12 mm) 16 um inside the saved edge, outside the field proper.
- The four extra grown eyes (copies of the second judge's cache) are deleted from `cache/` now that their fields are
  measured (eye 6701 copied again for the probe).

## 06:01 the last queue is through: the rules of the pattern on the second freeze
- No new note of the coordinator in `nfl2/` (looked at 05:48).
- A2 BYTES: the fourteen delivered fields built a second time from fresh processes with another PYTHONHASHSEED: 14 of 14 the
  same bytes in nodes, segments and layers (`work/m/fin/bytes.txt`).
- A1 THE SAME TISSUE (judge B's `same_tissue.py`, field proper and what is saved, both ways; 40 comparisons, 4,847,717
  pieces): 3 mm in 6 mm (eyes 6001, 6005), 3 mm in the 4 mm field about (0.5, 0) (eyes 6001 to 6008), an odd 3 mm field in
  6 mm (eyes 6001, 6005): 24 of 24 the same. On and across the nerve head (eyes 6001, 6003: a field moved on the head, two
  fields whose edge cuts the head, against the disc field and a 6 mm field beside the head): 14 of 16 the same; in the two
  others (the field on the head of eye 6003, what is saved) 2 pieces of the DEEP bed carry another lumen; nothing of the bed
  of the nerve fibre layer differs in any of the 40.
- A3 HALOS (25 builds against the default 1.0 mm): with 0.8 and 1.5 mm nothing differs in any bed (12 of 12). Below that the
  pattern's deep bed differs (and below 0.6 mm its other beds). The bed and its links (the second judge's `jm_other.py`, exact
  pieces) are the same in 24 of 25 builds; with 0.2 mm in eye 6003, 6 pieces of the bed carry another lumen and 20 pieces of
  links differ, at most 121 um inside the saved edge, where the superficial bed differs (146 pieces).
- THE OTHER BEDS WITHOUT THE BED (PROBE: length asked 0; `jm_other.py`; seven fields, 1,203,250 pieces of the drawn vessels
  and the three beds): the same piece with the same lumen and labels but for 15 PIECES OF THE SUPERFICIAL BED in the 6 mm
  field of eye 6005 that are there only WITH the bed (0.15 mm, 153 um inside the saved edge): a twig that the pattern's
  removal left standing on no way, which the bed brings onto a way (`revive`; the record: 0.152 mm) and which a later step
  of the pattern takes out when nothing hangs on it. The rule "the other beds piece for piece" holds in six fields of
  seven. With `revive` off it would hold in all and the dead patch of eye 6003's disc field (2.01 mm) would stand again.
- EYE 6701, the PROBE without the bed: the same island of the superficial bed (15 vessels, 1.535 mm): the pattern's.
- A4 on 32 fields (fourteen delivered, ten more 6 mm, six on and across the head, two dense): 31 have 0 blind ends, 0
  islands, 0 vessels on no way, 0 one-sided parts in the field proper; eye 6701's 6 mm field has that island. Nothing of
  the bed lies on no way in any. The longest witness length and the largest debt of an ear in the fourteen: 0.44999 mm.
- COST with and without the bed (same session, not one load): 3 mm 10.5 to 12.4 s and 466 to 518 MB with it, 7.7 to 9.1 s
  and 345 to 379 MB without; disc 16.1 to 22.8 s, 636 to 686 MB (10.0 to 11.1 s, 453 to 471 MB); 6 mm 30.5 s, 705 MB
  (16.6 s, 555 MB).
- Written: `design.md`, `spec_3_6_amended.md` (from `design_parts/`, `spec_parts/` by `work/fill.py`, which puts the numbers
  in from the result files), `measured.json` (`work/collect.py`), `work/m/extra.json`, `networks/MD5SUMS.txt`.

## 06:02 the stage ends
- No new note of the coordinator in `nfl2/` (looked at 06:02).
- No process of this stage is running. The folder `nfl2/` holds 360 MB (networks 176 MB, the eight grown development eyes
  84 MB, records, renders and sheets the rest); the tables of every test build are deleted, their records kept.
- Delivered: `proto/` (= `work/steps/proto_final2`, no file differs), `networks/` (fourteen, each with its build record;
  `MD5SUMS.txt`; every file is of the second freeze and has the md5 of its record), `measured.json`, `design.md`,
  `spec_3_6_amended.md`, `sheets/` (17 for the owner, 4 with real scans), this log.
- Not done, said in `design.md`, section 6: the ends at drawn walls and the link at every end; the pictures; the still
  tenth; the ties as a tell of the head; the sum of the reach for the pieces of ties (0.13 mm short of the drawn pieces
  handed); 15 pieces of the superficial bed kept by `revive` in one field of seven; the island of the superficial bed of
  eye 6701; the mapping onto the two classes of the interface, which was not built.
