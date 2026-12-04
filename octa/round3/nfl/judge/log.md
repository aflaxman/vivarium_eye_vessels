# Round 3, third stage: independent judging of the nerve-fibre bed rebuilt by rule 3.6. Running log

Times are UTC by the clock (date -u). The judge is an AI model. Folder: octa/round3/nfl/judge/.

## 00:24 (4 December 2026) start
- Task read. Folder made (work/, nets/, sheets/). Machine: load 5.6 on 4 processors, 9.9 GB of disk free, 13 GB of memory available.
- Read NOTE_FROM_THE_COORDINATOR_2246.md (the only note in octa/round3/nfl/ at the start): memory; every process below 4 GB; no dense
  search over all pairs; a killed run is not started again unchanged. The notes of the task text itself (22:06) are read: (1) how much
  of the bed a macular field holds comes first, the expectation is to be computed from the layer model, not taken as "about 2";
  (2) items 4 and 7 against an interface of drawn vessels; (3) the harness octa/macula/harness, quick mode, 0.06 is nothing;
  (4) one computation at a time at nice 15, no torch; (5) look for notes about every hour.
- Read so far: specification 2.1, 2.2, 2.3, 3 (order), 3.1, 3.2, 3.4, 3.6, 5.1, 5.2, 6.1, 6.2, targets; the builder's design.md,
  proto/README.txt and log.md (for orientation; no number of them is taken over).

## 00:30 setup; the first queue of builds started
- Copied: the code of anatomy judge B of round 3 (octa/round3/judging/anatomy_b/code) to judge/code, byte for byte (work/md5_code_judgeB.txt
  = work/md5_code_mine_start.txt); the only change is the line of env.sh that names the judge's folder (J), and my own queue scripts
  (jq_grow.sh, jq.sh) beside it. The builder's proto/ to judge/build/nfl/proto, byte for byte (work/md5_proto_builder.txt =
  work/md5_proto_mine_start.txt; nfl.py bd4b8ca0, the sum of the builder's frozen_md5.txt). The refined combined prototype
  (octa/round3/combined/proto) to judge/build/before/proto, for cost and for probes.
- Eyes grown here with the pinned engine into judge/build/cache_shared (no cache of a builder is read): 6001 to 6008, 6101 to 6104
  and 6701, 6702. The two last are the "eyes nobody has built": no file under octa/ names them (63xx and 64xx were grown by the
  twig experiment, so I did not take those). 15 to 20 s per eye at a load of 8 to 9.
- Code read before any number: build/nfl/proto/nfl.py whole (1288 lines) and the diffs of field.py, beds.py, hashing.py, wire.py,
  assemble.py against the refined prototype. Notes for item 1 are collected in work/notes_code.md as I go.
- Queue A (work/list_A.txt, 52 builds, each a fresh process with its own PYTHONHASHSEED, through the judge's build_one.py):
  3 mm at the fovea of 6001 to 6008 (hash seed 0), 6001 and 6003 again (4242, 977), 6 mm of 6001 (625), 4 mm about (0.5, 0)
  of twelve eyes, 3 mm of 6101 to 6104 and 6701, 6702, 6 mm of eleven more eyes, 3 mm about (0.137, -0.291) of twelve eyes.

## 00:42 first results: bytes; what the rule gives by itself
- BYTES (work/bytes_vs_delivered.json): my builds of eyes 6001 to 6008 at 3 mm (PYTHONHASHSEED 0), of 6001 and 6003 again (4242, 977)
  and of 6001 at 6 mm (625), each a fresh process on eyes grown here, have the md5 sums of the builder's delivered nodes, segments and
  layer files: 11 of 11. So "delivered" and "built by me" are one thing for these fields, and what I measure on mine is measured on his.
  Builds took 18 to 29 s (3 mm) and 63 s (6 mm) at loads of 7 to 9; 398 to 486 MB and 715 MB.
- HYPOTHESIS (note 1 of the coordinator): "the specification's own rule gives about 2 mm/mm2 of nerve fibre bed in the ring 0.5 to 1.4 mm".
  RUN: code/jm_expect.py (mine): rule 2.2 for bed 0 on a grid of 10 um, (A) through the builder's nfl.Model, (B) through my own writing
  of the specification's 2.1 and 2.2 from the text, with the prototype's traits. OUT (work/expect/prototype.json): A and B agree to
  1e-14 um and mm/mm2 in fourteen eyes: the prototype's layer model is the specification's formula. Ring, eyes 6001 to 6008: 7.55, 5.35,
  4.35, 2.79, 6.15, 5.33, 5.16, 2.64 (mean 4.92); six more eyes (6101 to 6104, 6701, 6702): 5.16, 3.76, 3.99, 1.37, 2.22, 2.66. Window at
  2 mm nasal, eight eyes: 26.1, 25.7, 22.4, 15.3, 21.7, 18.5, 17.1, 18.1 (mean 20.6). Mean thickness of the layer in the ring 16 to 24 um.
  RUN: code/jm_expect_package.py (mine) with the repository's retina/layers.py (the port of section 2, the specification's own traits),
  300 eyes that are not grown (seeds 1 to 300). OUT (work/expect/package.json): ring 3.77 +- 1.42 mm/mm2 (5 % 1.7, 95 % 6.1); nasal 5.54,
  temporal 0.80, superior 4.30, inferior 4.42; field proper 5.43 +- 1.55; window at 2 mm nasal 18.69 +- 2.98; thickness in the ring
  19.9 +- 2.1 um. So the hypothesis is false: the rule gives about 3.8 in the specification's population and 4.9 in the prototype's
  eight eyes; "about 2" is the rule read at the MEAN thickness of the ring (30 x (1 - exp(-(19.9 - 17.9) / 24)) = 2.4), which is not
  the mean of the rule, because the layer is 22 um nasally and 16 um temporally and the rule is 0 below 17.9 um. Eye 6001 (7.55) lies
  above the 95th percentile of the specification's population.
- Self-test of my measuring script (code/jm_selftest.py on a hand-drawn ladder with a link in a flat layer): 16 of 16 after I mended
  two faults of the TEST itself (my ladder lay half outside its window; the rungs between the k-th points of two traced lines are
  not exactly 30 um long). My writing of the fibre axis equals the builder's Model.fibre exactly on 20,000 places of two eyes.
- First rows by my jm_bed.py, eye 6001, 3 mm: bed in the ring 7.59 before, 7.70 now (links 1.51 more); field proper 10.10 -> 9.32.

## 00:53 the code, item by item of rule 3.6 (read before the measurements came in; work in the queues goes on)
- nfl.py makes no generator with a state and opens no file; every draw is hashing.hash01 / hash_u64 of the key of the eye, a stream
  (51040 to 51046, none used before) and whole numbers (sheet, lattice cell, point along a capillary). time.time() only for the seconds of
  the record. The one sequential handling whose result depends on an order (the greedy "one of two joins within 40 um", the places and
  tips of the nerve head "nearest pairs first") runs in the order of names or of rounded distances, not of a container. networkx is used
  for the blocks of the removal; only memberships are read. Round 1's factor rpc_more (0.75, set on a judge's number) is still written in
  beds.py and is read by nothing that builds (grep). No name of a data set in nfl.py.
- Items 1, 2, 3, 5: as the text (keep probability 3 x target / (0.475 mm x 942.6 per mm2); length 0.25 to 0.70; gap clip(0.48 / target);
  clash in the frame of the higher priority, three passes, per sheet; levels, blend over 10 um, both limits). Item 3 is computed on the
  built box padded by 2.1 mm, so its 1.75 mm of reach cost nothing of the halo: sound, and not a change of the rule.
- Item 4: traced by Euler steps of 20 um with a point on the middle of the chord; ends for good where the sheet is not. At a drawn wall it is
  INTERRUPTED (stated, departure 1). Stated additions: 14 um to a capillary of higher priority, the superficial bed within 0.12 mm, no part
  under 0.04 mm. NOT as design.md words it: "whether or not that piece is itself made": the code passes only pieces that are clear of drawn
  walls to that test, so a higher capillary's piece that a wall took out does not count, while one that a still higher capillary took out does.
- Item 6: as stated (nearest NODE within 0.07 mm among the 40 nearest; landings moved off reserved points; not through a drawn lumen or a
  capillary of the bed; 40 um rule in the order of names; one join per landing).
- Item 7, links: at every end of every PART and at multiples of 30 half steps; the nearest of 12 usable nodes of bed 1 that can be reached
  without passing a lumen; one link per landing; of two links that touch the later goes (decided on all at once, not one after the other).
- Item 7, removal (nfl._on_no_way): a landing on bed 1 is tied to BOTH the artery and the vein of a small graph. That is exact for "on a way
  without a repeated node" when the landings are in the part of bed 1 that is on a way (Menger: two disjoint ways from {artery, vein} to two
  landings), but it says nothing of how much blood runs: two landings on one vessel of bed 1 make a shunt beside a few um of capillary.
  The bound of 0.5 mm holds for the block rule only. Two things in the code have NO bound and are not in the builder's sum of the reach:
  (1) the loop that peels blind ends runs until none is left, also through what the bound left standing (a dead tree of any width goes;
  a dead ladder wider than the bound stays); (2) the bound is tested BEFORE the peeling and not again, so a dead part wider than 0.5 mm
  whose ends are peeled can be left as a small closed loop on nothing (this is the builder's "island" of eye 6002, I expect; to be looked
  at on the built field). His table of the reach lists "blind ends: a part of a capillary (at most 0.70 mm)" and then leaves it out of
  the worst chain (0.5 + 0.51): with it the chain by the rules is 0.70 + 0.5 + 0.51 = 1.71 mm, longer than the halo. And the bed reads bed 1
  where bed 1 is itself decided up to 0.87 mm from the edge of the box (judge B), so by statement nothing bounds bed 0 inside the halo;
  only the measurement can carry rule A3. To test: smaller halos where the bed is DENSE (a nasal field, the disc), not only at the fovea.
- Nerve head (nfl._nerve_head): places within 0.40 mm, ties within 0.30 mm, tips "nearest pairs first" over the whole head: a greedy
  matching has no bound by rule; none of these terms is in the builder's table of the reach. To test: a field whose saved edge cuts the
  head (3 mm about the disc centre less 2.4 mm in x) against the 4.5 mm disc field.
- assemble.courses writes a piece of the bed, a join and a tie as laid (warp 0, one piece), a link's last piece to the displaced node of
  bed 1; the course of bed 1 hangs on its growth (before / after), not on the number of vessels at a node, so a landing changes no place
  of bed 1 (to be confirmed against a build without bed 0, a PROBE).

## 01:03 TAKEN OVER after the machine's restart (a second judge, the same task; everything above was written by the first)
- Read NOTE_FROM_THE_COORDINATOR_2246.md (memory) and NOTE_FROM_THE_COORDINATOR_0101.md (the machine was restarted at 00:58, the colleague
  who had this task was cut; keep what is sound, do not do again what is finished, do not trust a file to be complete).
- Read the log above and the queues (work/list_*.txt, work/jq_*.log, work/jmq_*.log). What stands on disk when I start:
  builds: 44 networks with their records (nets/nfl 37, probe_no_bed0 4, probe_wall_end 3); every one of their 132 files has the md5 of its
  record (checked now), no file without a record, so nothing was cut in the middle of a write. Queue A stood at 6003_fovea6, queue B at
  6003_fovea3_halo0.4. Measures: flow of the eight eyes "now" (work/flow), three of measure_net (work/m/nfl), a few of jm_bed (work/bed),
  renders of 6001 to 6003 and the first of 6004 (pictures/renders).
- TAKEN OVER AS IT IS: the byte copies of the judge's code and of the builder's proto (their md5 lists), the grown eyes (cache_shared),
  the built networks (checked against their records), the queue wrappers (jq.sh, jmq.sh, jrun.sh, jpic.sh: read, they are the judge's
  build.sh / run1.sh with one lock). NOT taken on trust: every jm_*.py script of the first judge (I read each before I use it or write
  my own), the statements of 00:53 about the code (I read nfl.py myself), every number of 00:42 (run again or re-derived where it is used).
- 01:02 queues A and B started again (they pass over what is there). Load 1.8 after the restart.

## 01:10 read for myself; the first judge's scripts read before use; queues going again
- Read myself (not taken from the entry of 00:53): specification 2.1, 2.2, 2.3, 3 (order), 3.1 steps 1, 2, 5, 3.2 steps 6 to 10, 3.4, 3.6
  whole; the builder's design.md whole; build/nfl/proto/nfl.py whole (1288 lines) and the diffs of field.py, beds.py, hashing.py, wire.py,
  assemble.py against the refined prototype; judge B's report sections 0, 2, 3 E to H, 4 (both devices, superficial slab), 5 to 8.
  The copy of proto/ in judge/build/nfl is the builder's proto NOW, file for file (md5 again at 01:04), and its sums are those of the
  builder's work/frozen_md5.txt (nfl.py bd4b8ca0, field.py 92f209e7, assemble.py 8fa15938, beds.py 9d0d48df, wire.py 26a30798).
- The first judge's scripts, read whole before any use: jm_bed.py (the bed's own rows: profile by ring and side, courses, links, depth
  against the layer file; reads no prototype), jm_expect.py and jm_expect_package.py (rule 2.2 by itself), jm_wiring3.py (judge B's
  r2wiring called unchanged on a field of any centre), jm_probe_build.py (PROBES no_bed0 and wall_end), jm_head.py, jm_lane.py,
  jm_flow_compare.py, jm_rows.py (before: judge B's own measurement files; now: the same parts of measure_net.py on my builds),
  jm_same_summary.py, pictures/jrender_queue.py; pictures/pic_measure.py, pic_table.py, make_sheets.py are judge B's files byte for
  byte (md5). I found nothing wrong in them and use them; where a definition is the first judge's and not judge B's the report says "mine".
- Where "about 2 mm/mm2 by the specification's own rule" comes from (note 1): octa/continuity/model/model_answer.md, N2: "about a tenth
  of its ceiling (2 mm/mm2), none temporally", from "4 to 12 % of the device density elsewhere (the reading's derivation)"; the harness
  table (mh_table.py line 40) cites that sentence. It was never computed from the layer model. UNVERIFIED there; computed here (00:42).
- 01:02 to 01:10 started again, all on the one lock (one process at a time, nice 15): build queues A and B; measuring queues M1
  (jm_bed, before and now), M2 (measure_net basic, strands, wiring on the eight 3 mm fields), S1 (same tissue: 76 comparisons);
  the renders of eye 6004 and judge B's pic_measure.py on all renders.
- Flow (jm_flow_compare.py run again on what stands: the eight eyes "now" were solved before the restart with flow_solve.py unchanged,
  "before" are judge B's own files of the delivered prototype): F3 0.927 -> 0.929 mm/s; F4 1.41 / 1.10 / 1.04 -> 1.47 / 1.11 / 1.05;
  F5 0.130 / 0.096 / 0.096 -> 0.126 / 0.097 / 0.097; F6 0.642 -> 0.649; F7 67.8 -> 64.0 mmHg (highest root 392 -> 317); F8 0.045 -> 0.040;
  nothing unsolved. The bed itself in the ring (7 eyes with a number in both): speed by length 0.83 +- 0.46 -> 0.61 +- 0.25 mm/s,
  SD over mean per vessel 1.14 -> 1.18, share of length below a tenth of its mean 0.085 +- 0.079 -> 0.094 +- 0.012, below 0.1 mm/s
  0.118 -> 0.165. To look at: which eye has no number, and why F4 of the superficial bed moves by 0.06 in the mean.

## 01:18 first rows: the judge's table, the bed's own rows, the other beds
- judge B's measure_net.py (parts basic, strands, wiring; unchanged) on my eight 3 mm builds, beside judge B's own files of the delivered
  prototype (jm_rows.py -> work/rows.json): bed in the ring by calibre 4.70 +- 2.18 -> 4.71 +- 1.60 mm/mm2; blind ends, islands, bare tips,
  vessels on no way, one-sided parts 0 -> 0 in all eight; lumens through each other with the bed in the pair 142.4 +- 56 -> 0 +- 0 per
  field (with drawn vessels 112.1 -> 0, with itself 19.8 -> 0, with the superficial bed 9.3 -> 0, with a vessel between beds 1.3 -> 0);
  vessels not drawn through a drawn lumen (row 72) 14.2 -> 1.69 per mm2; crossings en face of the bed with the superficial bed 99 -> 119
  per mm2, of them at one depth 1.03 -> 0; lumens side by side, the bed with itself 0.174 -> 0, any vessel with a drawn one 0.436 ->
  0.017 mm/mm2; vessels between beds (label 4, the links now among them) through any lumen 90.6 -> 89.6 per field (16.75 -> 16.88 with the
  superficial bed). The superficial bed's vessel between junctions in the ring 69.1 -> 63.9 um, 2,352 -> 2,533 vessels: every landing of a
  link is a new junction of three on bed 1 (row 17 of judge B's table moves; the pieces do not). Superficial bed in its largest part
  0.9475 -> 0.9512.
- jm_bed.py (mine; the first judge's script, read; self-test 16 of 16 by his log, not run again yet), eight eyes, 3 mm:
  field proper 6.65 +- 2.33 -> 6.36 +- 1.67; ring 4.71 +- 2.18 -> 4.72 +- 1.60 (links 1.12 more; rule 2.2 by itself 4.92 +- 1.64);
  nasal 7.42 -> 6.73 (rule 6.87), temporal 0.55 -> 1.39 (1.59), superior 5.69 -> 5.33 (5.75), inferior 5.17 -> 5.43 (5.43);
  rings of 0.25 mm from 0.5 mm: 0.06 / 1.75 / 6.18 / 10.54 -> 0.09 / 2.00 / 6.10 / 9.74 (rule 0.07 / 2.15 / 6.55 / 10.04); nothing inside 0.5 mm.
  Now over rule by eye, ring: 1.02, 0.92, 1.04, 1.03, 0.83, 0.98, 0.96, 0.92; before over rule: 1.01, 1.04, 0.69, 0.85, 0.96, 1.20, 1.06, 0.53.
  A capillary between its ends 190 um mean, 163 median, 443 at 95 %; length over chord 1.000; 85 % of the bed's length within 10 degrees
  of the fibre axis, 11 % within 10 degrees of the perpendicular (before 30 % and 2 %); joins 4.18 per mm of capillary, 41 um long, at 82
  degrees; links 11.3 per mm of capillary, 61 per mm2, 60 um long in space, 65 degrees steep; 3 % of the capillaries (1 % of the length)
  without a link; 47 ends of capillary parts per mm2 (each with a link). Depth: 17 % of the length below the border before, 0 now;
  largest step over two pieces 24.5 -> 0.35 um; lumen 6.81 (SD 0.73) -> 6.76 (SD 0.88) um.
  These are the builder's numbers of his sections 9.1 and 9.4 to the second digit, by a script that reads nothing of his.
- The other beds against the delivered networks (jm_other.py, mine: exact match of the six coordinates in nm; first four eyes): drawn
  vessels, intermediate and deep bed, the ring: every piece both ways, no other lumen, kind, bed, role or unit. Superficial bed: 428, 637,
  473, 311 pieces (4.3, 6.2, 4.4, 3.2 mm) of the delivered network are not in the new one; 0 to 7 new pieces (ties of bare tips);
  vessels between beds 0 to 6 pieces either way. The column `link` of the table ("the vessel between two junctions") has other numbers
  on all drawn pieces and all vessels between beds (a running number that shifts) and on 27 to 51 pieces of bed 1.
- Written and self-tested (12 of 12 on a hand-drawn network): jm_through.py, lumens of the bed and of the links through other lumens
  IN SPACE (axes nearer than the sum of the radii; not at a shared node nor one piece from it). Queued for eight eyes before and now.

## 01:27 pictures; lumens in space; the build's own records; probes queued
- PICTURES (pictures/jm_pic_rows.py -> jm_pic_rows.md; judge B's pic_measure.py unchanged on 40 scenes: eyes 6001 to 6004, before /
  now / PROBE without the bed, Triton and PLEX Elite, forms all and loss, noise seed 1; real: judge B's own files of OCTAGON and
  AROMA). At equal length of line (15 or 14 mm/mm2), before -> now by eye:
  Triton closed share 0.349, 0.432, 0.389, 0.400 -> 0.341, 0.412, 0.395, 0.404 (real 0.158, 0.092 to 0.206; probe 0.297, 0.373, 0.387, 0.378);
  links 0.469, 0.457, 0.490, 0.435 -> 0.433, 0.459, 0.468, 0.419 (real 0.311); alignment -0.187, -0.201, -0.193, -0.128 -> -0.181,
  -0.156, -0.186, -0.147 (real 0.069); free ends 22.3, 21.0, 20.9, 20.5 -> 22.7, 20.8, 20.1, 20.5 (real 24.7).
  PLEX closed share 0.313, 0.287, 0.333, 0.303 -> 0.283, 0.245, 0.278, 0.318 (real 0.088; probe 0.330, 0.272, 0.311, 0.313);
  links 0.421, 0.387, 0.436, 0.423 -> 0.411, 0.370, 0.423, 0.420 (real 0.303); alignment -0.185, -0.156, -0.157, -0.186 -> -0.177,
  -0.011, -0.109, -0.172 (real -0.095); free ends unchanged (20.4, 20.5, 19.8, 19.3 -> 20.4, 20.3, 19.6, 19.2; real 19.6).
  Straight lines aimed at the fovea per circle, all crossings: Triton 6.25, 6.00, 9.25, 6.50 -> 6.25, 6.00, 9.50, 6.50 (probe the
  same as now; real 2.50); PLEX 4.75, 4.75, 8.00, 5.25 -> 5.50, 5.75, 8.25, 5.75 (probe 5.25, 5.25, 8.25, 5.50; real 2.25): on the PLEX
  the new bed has 0.25 to 1.0 more than the old one and 0 to 0.5 more than no bed at all. One acquisition: a second noise seed is needed
  before this is called a difference. Length of line (not at equal length): skeleton +0.8 to +1.0 mm/mm2 on the Triton, +0.1 to +0.5 on
  the PLEX; closed share at the fixed cut 0.4 W +0.02 to +0.05 on the Triton (farther from real, and it hangs on brightness).
  The builder's Triton numbers for eyes 6001, 6002, 6004 are mine to the third digit. On the PLEX form loss = form all (render_v1).
- LUMENS IN SPACE (jm_through.py, mine, beside the judge's count at crossings; 4 eyes so far, pieces per 3 mm field): before, 1,066 / 937
  / 530 / 440 pieces of the bed overlap another lumen and 543 / 550 / 271 / 242 run through one (drawn arteries 246 / 338 / 176 / 112);
  now 51 / 37 / 29 / 21 pieces of the bed overlap one (deepest 1.6 um with itself; the rest with links) and 6 / 10 / 4 / 0 have a link run
  through them; of the LINKS 113 / 72 / 70 / 44 pieces overlap another lumen and 18 / 15 / 16 / 6 run through one (superficial bed 12 / 5
  / 8 / 5; a vessel between beds 0 / 0 / 4 / 1). So "0" holds by the judge's count, on which the build was mended; a second definition
  leaves 6 to 28 pieces per field, nearly all of links.
- THE BUILD'S OWN RECORDS of all my builds (jm_records.py -> work/records_nfl.json; the builder's numbers, not mine). Pieces of the
  bed LEFT STANDING ON NO WAY IN WHAT IS SAVED: disc fields of 6002 (29 pieces, 0.28 mm) and 6003 (104, 1.02 mm), as the builder says;
  AND the 6 mm field of eye 6005: 44 pieces, 0.43 mm at (3.0 to 3.1, 2.8 to 2.9), 2.4 mm from the disc centre, not on the head;
  and 1 piece in the 6 mm field of eye 6102. The builder built a 6 mm field of eye 6001 only. To be confirmed by the judge's rule.
  The PROTOTYPE's own removal now leaves pieces of bed 1 standing on no way in what is saved where the delivered prototype left none:
  eye 6002 at 3 mm 13 pieces (0.14 mm; delivered 0); eye 6701 (never built) 125 pieces, 1.42 mm; 6003 disc 186 pieces, 2.01 mm; 6005 at
  6 mm 26 pieces. That is departure 12 (beds 1 to 3 decided without bed 0): what stood only through round 1's bed is taken out when it
  is at most 0.5 mm across and LEFT when it is wider. The judge's rows count the field proper; a count over what is saved is written
  (jm_saved_wiring.py: judge B's two functions unchanged, the region set to field and margin) and queued for 55 networks.
  The peel of blind ends after the bound ("blind_ends_beyond_the_bound_taken_out") takes 0 to 3.9 mm per built box; it has no bound.
  The removal on the head: 0.407, 0.481, 0.488 of the bed (6001 to 6003, the builder's numbers) and 0.535 in eye 6004 (mine).
- WHERE CAPILLARIES END (jm_ends.py, mine; eye 6001 so far): 70.8 ends per mm2; 13.5 % of the ends lie 3 to 6 um from the wall of a drawn
  vessel in the layer (1.2 % of all points of the bed), 25.3 % nearer than 8 um (2.4 %). Nearest piece to the foveal centre 0.725 mm.
- COST so far at loads of 2.6 to 3.9 (fresh processes, the judge's build_one.py): 3 mm eye 6001 before 9.58 s / 447 MB, now 11.55 s /
  485 MB; 6 mm eye 6001 before 24.34 s, now 24.2 s.
- PROBES queued (list_P2; each a network changed for a test, never a model): departure 3 switched off (a changed copy of the
  prototype, build/probe_dep3); the walls asked in space as the builder's probe does, and as the wording he proposes reads
  (jm_probe2.py, in process); item 3 with "half the sum of the lengths" and a clash distance of 0.70 mm, departure 2 off (build/probe_half).
- Searched: proto/ names no ROSE, OCTA-500 or tracing of regions 31 to 55 (compare.py opens OCTAGON and AROMA, in no test); the
  builder's work/pic.py names ROSE only to say that none is opened; nfl.py makes no generator and reads the clock for its record only;
  29 hash streams, none twice; rpc_more (round 1's factor on a judge's number) is read by nothing that builds.

## 01:36 probes built; the harness; the sheets looked at; the reach so far
- PROBES (each a network changed for a test, never a model; records under nets/probe_*):
  * departure 3 off (build/probe_dep3: the one line of nfl.py that asks for a node of bed 1 within the reach of a link set to True), eye
    6001, 3 mm: 54 pieces (0.51 mm) of the bed left standing on no way in what is saved, at (1.58 to 1.70, -1.71 to -1.82): the builder's
    "dead ladder of 54 pieces" to the piece. Made over asked 0.914 (default 0.909): the departure costs half a per cent of the bed.
  * the text of item 4 (at_a_wall = "end"; the first judge's builds): made over asked 0.659 (eye 6001, 3 mm), 0.740 (eye 6004, 3 mm),
    0.762 (eye 6001, 4 mm about (0.5, 0)); 398 of 1,958 capillaries of eye 6001 without any length. The builder's 0.659 and 398 reproduce.
  * walls in space as the builder's probe asks them (the delivered test OR nearer in space than the lumen radius + 4 um): eye 6001 at
    3 mm has the BYTES of the default build (md5 of all three files); on the disc field it stops 91 pieces more; made over asked
    0.927 (0.929). The builder's claim reproduces.
  * the WORDING he proposes for the specification, read as written and alone (nearer in space than lumen radius + widest capillary
    radius + 4 um): another rule. Eye 6001 at 3 mm: it stops 1,697 pieces that the delivered test lets stand and lets 405 stand that
    the delivered test stops; made over asked 0.881 (0.909); disc field 0.915 (0.929). The wording is not what was built or probed.
  * item 3 with "nearer along than HALF the sum of the lengths", clash distance 0.70 mm, departure 2 off (build/probe_half): made over
    asked 0.668 (3 mm) and 0.708 (4 mm) in eye 6001: 1,288 capillaries where the default has 1,958. A clean item 3 without departure 2
    would need the gap constant set again; departure 2 keeps the amount.
- HARNESS of the macula study (quick: AngioVue 3 mm, form VL, noise seed 1; work/harness, jm_harness_rows.py), eyes 6001 to 6004,
  before -> now (PROBE without the bed): closed share at 15 mm/mm2 of line 0.302, 0.336, 0.326, 0.337 -> 0.249, 0.319, 0.310, 0.292
  (0.221, 0.298, 0.280, 0.307; real 0.089 +- 0.035); links at 14 mm/mm2 0.423, 0.437, 0.458, 0.402 -> 0.372, 0.436, 0.450, 0.416
  (0.417, 0.429, 0.455, 0.414; real 0.312); alignment -0.197, -0.190, -0.165, -0.173 -> -0.087, -0.187, -0.159, -0.136 (real 0.187);
  free ends per mm 6.48, 7.64, 9.66, 8.30 -> 5.82, 7.05, 8.12, 8.20 (8.00, 8.82, 10.49, 9.32; real 10.1). No difference of the closed
  share reaches 0.06. The builder's three eyes reproduce to the digit. Straight radial lines among all crossings (mycount, sum of four
  circles): 18, 17, 27, 22 -> 19, 19, 28, 22 (probe 12, 16, 23, 24; real 4.9); spokes (spokes.py) 28, 27, 34, 23 -> 26, 27, 38, 23
  (26, 27, 33, 24; real 9.2). Bed in the slab of the ring 7.6, 5.5, 3.0, 2.4 -> 7.7, 4.9, 4.5, 2.9 mm/mm2 (the harness's own count).
  A second acquisition (noise seed 2) of harness and renderer is queued to say whether +1 to +7 lines against no bed is a difference.
- SHEETS (sheets/look_<device>_whole.png, look_<device>_nasal_zoom.png; pictures/jm_sheets.py; no ROSE picture, real scans OCTAGON and
  AROMA). Looked at by me, an AI vision model, which is weak evidence. Triton, enlarged at the nasal edge: in eye 6001 the new bed
  is a patch of fine straight parallel streaks along the fibres at an even pitch, with faint rungs, where the old bed was a tangle
  of wavy lines and the probe has the superficial mesh alone; it is more regular than anything in the eight real crops beside it.
  In eyes 6002 to 6004 I cannot tell now from before with any confidence. At the size of the whole field the streaks can be made out at
  the nasal edge of eyes 6001 and 6002 once one knows where to look. PLEX Elite, enlarged: before, now and probe cannot be told apart.
- REACH so far (judge B's same_tissue.py; jm_reach_summary.py): eye 6001 at the fovea, halo 0.2 / 0.4 / 0.6 / 0.8 / 1.5 against 1.0:
  the nerve fibre bed has NO piece or lumen that differs in what is saved in any of them; what differs is the prototype's (deep bed
  1,212 pieces at halo 0.2, 232 at 0.4, 25 at 0.6; nothing at 0.8 and 1.5). Eye 6003, halo 0.2 and 0.4: the same (at 0.2 the deep bed
  differs 0.52 mm inside the saved edge, in the field proper). By role (links apart) and on the dense fields: queued (list_R).
- Stalled for two minutes: the render queue takes the lock for a whole eye (six scenes); nothing wrong.

## 01:44 what each step leaves; bytes on the disc; cost pairs; a correction of the in-space count; ends; notes looked for
- No new note of the coordinator (looked at 01:40: the two of 22:46 and 01:01 are all).
- report_parts/2_rule.md written: rule 3.6 item by item (text, code, stated or not, sound or not, the wording).
- WHAT EACH STEP LEAVES of what rule 2.2 asks, from the build's own records (the builder's numbers, collected; eight 3 mm fields):
  traced 1.178 +- 0.028; clear of drawn walls 1.000; of a higher capillary 0.913; bed 1 in reach 0.891; no short parts 0.879; after the
  removal 0.774; joins 0.154; made over asked 0.928 +- 0.044 (0.854 to 0.994). 56 % of the capillaries have a piece at a drawn wall,
  1.39 parts per capillary, a link at 70 % of the link points, the removal takes 10.6 % of the bed. Six eyes the builder never
  built (6101 to 6104, 6701, 6702): 0.909 +- 0.069 (0.807 to 0.984). Four disc fields: 0.929 +- 0.015. So "at the rule" is a balance of
  +18 % (the keeping rule), -18 % (walls), -9 % (departure 2), -2 %, -1 %, -10.5 % (removal), +15 % (joins), and the walls' share hangs
  on the drawn table.
- BYTES, more: the disc field of eye 6001 built here has the md5 sums of the delivered one; the disc field of eye 6002 under PYTHONHASHSEED
  402 and 777: the same three files. With the eleven of 00:42: 13 of 13.
- COST in pairs at one load (2.6 to 3.9), fresh processes, build_one.py: 3 mm before / now 9.58 / 11.55 s (eye 6001), 9.47 / 10.48
  (6004), 9.34 / 9.61 (6007); 447 / 485, 384 / 400, 383 / 445 MB. 6 mm, eye 6001: 24.34 / 24.20 s, 656 / 714 MB. All 40 default 3 mm
  builds of mine 6.2 to 29.2 s (median 11.3); the ten over 17 s ran at loads of 7 to 9 before the restart; 13 fields of 6 mm 20.7 to
  25.7 s and one of 63.2 s at a load of 8.5 (over the 60 s); memory at most 510 MB (3 mm) and 715 MB (6 mm).
- CORRECTION of the entry on lumens in space: my first count excused a pair only within one piece (10 um) of a junction the two share;
  judge B's rule for lumens side by side excuses 20 um. jm_through.py now gives both (self-test again 12 of 12; the first results are
  kept under work/through_v1). Eye 6001 now, beyond 20 um of a shared junction: no piece of the bed and no piece of a link runs
  through another lumen; 1 piece of the bed overlaps a link, 26 link pieces overlap a superficial lumen and 10 a vessel between beds
  (lumens touch, neither axis inside the other). What my first count called "run through" (6 pieces of the bed, 18 of links) lies 10 to
  20 um from the junction where a link leaves its capillary or lands. The other eyes: running again.
- REACH by role (jm_other.py on the builds with another halo; links apart): eye 6001 at the fovea with a halo of 0.2 and of 0.4 mm:
  all 17,216 pieces of the bed and all 9,835 pieces of links are in both builds, no other lumen. What differs with 0.2 mm is the
  prototype's: deep bed 558 and 654 pieces (260 um inside the saved edge), vessels between beds 42 and 50, intermediate 17 and 13,
  7 lumens of the superficial bed.
- WHERE CAPILLARIES END (jm_ends.py, seven eyes so far, before -> now): ends per mm2 11 to 27 -> 44 to 71; share of the ends 3 to 6 um
  from the wall of a drawn vessel in the layer 0 to 0.7 % -> 11.5 to 15.2 % (of all points of the bed 1.0 to 1.2 %); nearer than 8 um
  1 to 5 % -> 24 to 28 %. (Before, 12 to 14 % of ALL points of the bed lay nearer than 8 um to such a wall: it ran through them.)
  Nearest piece of the bed to the foveal centre 0.66 to 0.85 mm before, 0.63 to 0.84 mm now.
- The eye nobody had built, 6701, at 3 mm: the prototype's own removal leaves 125 pieces (1.42 mm) of the superficial bed standing on
  no way in what is saved, in the delivered prototype (built here: nets/before/6701_fovea3) as now. Not this stage's; judge B found
  one such field in 50.
- The judge's rule over what is saved less a rim of 50 um (jm_saved_wiring.py; two fields so far): eye 6001 none; eye 6002 four
  vessels of the DEEP bed, 0.34 mm, 130 to 200 um inside the saved edge. Whether the delivered network has them too: in the queue.

## 01:53 second acquisitions rendered; the nerve head in four eyes; lanes; an eye nobody had built
- PICTURES, mean of two acquisitions (noise seeds 1 and 2; pictures/jm_pic_two.py -> jm_pic_two.md; 64 scenes measured by judge B's
  pic_measure.py). Straight lines aimed at the fovea per circle, all crossings: Triton now less before +0.38, 0.00, +0.12, -0.12
  (mean +0.09), now less the probe without the bed +0.25, +0.38, +0.12, -0.12 (+0.16); two acquisitions of one network differ by 0.62.
  PLEX: now less before +0.12, +0.38, +0.62, +0.25 (+0.34), now less probe 0.00, +0.25, +0.12, +0.12 (+0.12); noise 0.58. So what one
  acquisition showed on the PLEX (+0.62) is inside the noise: the bed adds no straight line aimed at the fovea that this count can
  tell from an acquisition. Closed share at 15 mm/mm2 of line: Triton now less before -0.010 (noise 0.015), now less probe +0.029 in
  the mean and +0.023 to +0.036 in every eye (the old bed against the probe: +0.038); PLEX now less before -0.017, now less probe
  -0.019 (noise 0.021). Links -0.010 on both devices; alignment +0.006 (Triton) and +0.039 (PLEX; noise 0.035 and 0.051); free ends
  -0.4 and 0.0 per mm (noise 0.3 and 0.4). Not at equal length: crest line at 0.4 W +0.6 mm/mm2 on the Triton (noise 0.1) and +0.2
  on the PLEX; closed share at the fixed cut 0.4 W +0.039 on the Triton (noise 0.019).
- THE NERVE HEAD (jm_head.py, mine; four disc fields built here, eye 6004 among them, which the builder did not build):
  bed on the head (0.55 to 1.0 disc radii) 21.2, 17.8, 15.9, 13.1 mm/mm2 where rule 2.2 asks 35.2, 35.1, 33.8, 29.6; beyond the margin
  0 to 0.25 mm 29.4, 35.6, 31.9, 26.7 (35.2, 35.1, 33.7, 29.6); 0.25 to 0.75 mm 32.7, 34.4, 33.1, 29.6 (34.8, 34.7, 33.1, 28.9);
  0.75 to 1.25 mm 33.2, 33.2, 31.3, 25.4 (33.3, 33.4, 31.0, 27.0). Spacing on circles 0.25 / 0.5 / 0.75 / 1.0 mm beyond the margin:
  36.6 / 37.0 / 35.1 / 35.1; 31.6 / 33.6 / 35.2 / 37.0; 34.0 / 37.8 / 33.2 / 36.9; 37.9 / 38.5 / 42.7 / 47.7 um (Yu 2015: 30 to 42);
  single sectors 26 to 58 um in the first three eyes, 31 to 83 in eye 6004. Places 26, 27, 26, 27, tied 20, 24, 23, 24; drawn tips on
  the head with nothing at them 28, 30, 30, 30; the removal takes 40.7, 48.1, 48.8, 53.5 % of the bed on the head (the build's record).
  The first three columns are the builder's numbers to the digit, by a script that reads nothing of his.
- LANES (jm_lane.py, mine; eye 6001 at 6 mm; drawn vessels of 20 um and more; density of the bed in bands of 10 um from the wall over
  its density 80 to 150 um away). Now, beside an ARTERY that runs along the fibres: 0.33 in the first 10 um, 0.68 and 0.73 to 30 um,
  1.0 from 30 um: a lane of about 30 um, no pile; beside a VEIN along the fibres 0.81, 1.21, 1.00: none. Beside an artery ACROSS the
  fibres 0.17, 0.66, 0.80, 0.79, 0.84 and 1.0 only from 70 um; beside a vein across 0.57, 0.80, 0.87. The LINKS pile beside vessels
  across the fibres: 8.4 mm/mm2 at 10 to 20 um from the wall where 2.5 lie far from it. Before: 0.24 of the far density INSIDE the lumen
  of an artery along the fibres (now 0.09 in the 10 um inside the wall, which the widened lumen of the rule explains).
- THE EYE NOBODY HAD BUILT, 6701, by the judge's rows in the field proper: 1 island, 9 vessels on no way (0.67 mm, superficial bed),
  1 one-sided part; with the DELIVERED prototype built here on that eye: 1 island, 10 vessels, 0.67 mm, 1 one-sided part. So the
  refined prototype itself does not keep "every vessel on a way" in this eye; the new bed neither makes nor mends it. Judge B had this
  rule kept on sixteen 3 mm fields. The other five unseen eyes (6101 to 6104, 6702): none.
- Eye 6005 of the delivered networks lacks one capillary piece of the intermediate bed (at (0.997, -1.708)) in the new network, by my
  matching and by judge B's same_tissue.py alike; the builder's "every piece of the intermediate bed in every eye" is one piece off.
- A sleep of 150 s in a foreground command ran into the tool's limit of 120 s and went on in the background; nothing lost.

## 02:03 Wiring rows over every field (judge B's code); the 2 mm nasal window; queued: the disc fields of the delivered prototype

- **Window at 2 mm nasal (M3 finished, eight eyes, jm_rows)**: bed by label 20.87 +- 6.33 before, 20.57 +- 4.63 now (target 21.0 +- 12 %: inside, before and now; the builder's two numbers are reproduced to the last digit). Share of the window in closed loops 0.149 -> 0.237; loop area wall to wall 6,961 -> 3,450 um2 (target 4,940 +- 25 %: before above, now below); closedness by round 1's rule wall to wall 0.099 -> 0.145, between centrelines 0.094 -> 0.198 (target at least 0.60: outside both); slivers under 100 um2 50.8 -> 2.8 per mm2; vessel between junctions 608 -> 68 um, length over chord 1.37 -> 1.07 (target at least 1.10: was inside, now just under); turn per 100 um 92 -> 27 degrees; vessels between beds in the window 2.28 -> 5.28 mm/mm2; junctions 845 -> 1,168 per mm2; share with four or more 0.045 -> 0.020.
- **Wiring rows, field proper, all 25 networks measured (jm_wiring3 = judge B's ends_and_islands, both_sides, crossings)**: nothing in 20 of them. **6003_disc45: 34 vessels on no way from an artery to a vein, 3.17 mm (1.03 mm of the nerve fibre bed, 2.14 mm of the superficial bed)**. 6002_disc45: one island, 0.283 mm (the 29 pieces of the bed that the build's own record names). 6005_fovea6: one vessel between beds on no way, 0.109 mm. 6101_fovea6: one part that touches one side only, with no length in the field proper. 6701 (3 and 6 mm): the island of the superficial bed that the delivered prototype has too. Crossings at one depth with the bed in the pair: 0 in every 3 mm field, 1 in 6001_fovea6, 6002_disc45, 6003_disc45, 6101_fovea6, 2 in 6004_disc45. Tips of drawn vessels with nothing at them: 28, 30, 30, 30 in the four disc fields (4.6 to 7.1 mm of drawn vessel beyond its last junction, the longest 385 to 663 um), none elsewhere.
- Hypothesis to test: the dead vessels of 6003_disc45 and the bare tips on the head are also in the delivered prototype (which had round 1's bed there). Queued: builds of the delivered prototype for the disc fields of eyes 6001 and 6003 (list_D), then judge B's wiring rows, my head rows and the saved-region rows on them (list_D2).

## 02:09 All queues finished (02:04); the disc fields of the delivered prototype; reach, same tissue, lumens in space, lanes, cost

- Looked for a note of the coordinator at 02:01 and 02:08: none newer than 0101.
- **Hypothesis of 02:03 refuted for the dead vessels, half true for the tips.** The delivered prototype built here on the disc fields of eyes 6001 and 6003 (nets/before; 14.7 and 13.0 s, 542 and 537 MB; now 16.6 and 16.9 s, 604 and 578 MB): judge B's rows give 0 vessels on no way in both, field proper and what is saved (eye 6001: one vessel of the intermediate bed, 0.03 mm, in the margin, before and now). So **the 34 vessels (3.17 mm) on no way in the disc field of eye 6003 are new with this stage**: 1.03 mm of the bed on the head (0.6 to 1.0 disc radii, the side towards the fovea) and 2.14 mm of the superficial bed 0.35 to 0.5 mm beyond the margin, which the prototype's own bounded removal now leaves standing (its record: 186 pieces, 2.01 mm) because bed 0 is laid after it (departure 12); in the delivered prototype that patch stood through round 1's bed and carried blood. Tips of drawn vessels with nothing at them, field proper: 18 and 25 before, 28 and 30 now (so my draft sentence "the delivered prototype tied its tips" was wrong: it left 18 to 25 bare). Lumens through each other with the bed in the pair on the disc field, judge B's count: 474 and 508 before, 0 and 1 now.
- Nerve head before (jm_head.py on the delivered prototype; PROTO=nfl for the eye's layer model, the network is the delivered one): bed on the head 23.6 and 20.0 mm/mm2 (rule 35.2, 33.8), 0 to 1.25 mm beyond the margin 22.7 to 22.9 and 21.2 to 23.4 (rule 33 to 35), spacing on the four circles 46.8 / 48.6 / 45.8 / 48.3 and 53.5 / 56.7 / 48.4 / 46.2 um (Yu 2015: 30 to 42). Now: on the head 21.2 and 15.9; beyond the margin at the rule; spacing 33 to 38 um.
- The other beds of the disc field against the delivered one (jm_other.py): drawn, intermediate, deep identical; superficial bed 574 and 339 pieces (5.64 and 2.84 mm) of the delivered are not in the new, 48 and 20 the other way; 402 and 379 new pieces under label 4 (the ties of the head).
- **Same tissue, all comparisons (judge B's same_tissue.py)**: 58 at the fovea (12 eyes: 6001 to 6008, 6101, 6102, 6701, 6702; 3 mm in 6 mm, 3 mm in the 4 mm field about (0.5, 0), 3 mm about (0.137, -0.291) in 6 mm; field proper and what is saved): 14,828,490 pieces both ways, 0 without the same piece, 0 with another lumen, 0 with another label; of them 1,209,200 pieces of the bed and 1,302,410 under label 4. Ten hard ones (a 3 mm field shifted on the head and two whose edge cuts the head in the 4.5 mm disc field and in the 6 mm field; the dense nasal field of four eyes in the 6 mm field; a second temporal field in the first): 2,711,444 pieces, 0, 0, 0.
- **Reach, all halos (jm_reach_summary.py, jm_other.py by role)**: fovea, eyes 6001, 6003, 6007, halos 0.2, 0.4, 0.6, 0.8, 1.5 mm against 1.0; nasal field (1.45, 0.45) of eyes 6001 and 6002, halos 0.4 to 1.5; disc field of eye 6001, halos 0.6 and 1.5. In none of the 25 does a piece or a lumen of the bed differ in what is saved; links: 3 and 3 pieces in one (eye 6003, halo 0.2, 28 um inside the saved edge), where the superficial bed they land on differs. With 0.8 and 1.5 mm nothing differs in any bed (8 of 8). What differs below is the prototype's: the deep bed up to 0.87 mm from the edge of the built box (eye 6007, halo 0.6), the superficial bed only with 0.2 mm.
- The build's own record of what the removal left (95 builds read): in what is saved, bed 0: 6002_disc45 29 pieces, 6003_disc45 104, **6005_fovea6 44 pieces (0.43 mm) at (2.99 to 3.12, 2.78 to 2.87), 2.7 disc radii from the nerve head**, 6102_fovea6 1 piece at the saved edge. In the built box (halo included) the bed leaves dead parts standing in 11 more fields (up to 237 pieces). The peel of blind ends after the bound takes 0 to 3.89 mm per built box. My saved-region row for 6001_nasal3 (one vessel of the bed, 0.29 mm, at x = 3.285) is NOT in that record and not in the 6 mm field of the same eye, which holds the same pieces: an artefact of my rim at a vessel that runs to the saved edge; withdrawn.
- Lumens in space, second count (jm_through.py, beyond 20 um of a junction the two share), all fields: 3 mm, eight eyes, pieces of the bed that overlap any other lumen 305 to 996 before, 0 to 3 now (all with a link, none with its axis inside the other); pieces of links 12 to 35 per field, of which 0 to 5 with one axis inside the other lumen. 6 mm field of eye 6001: 26 of 57,591 pieces of the bed (links), 97 of 26,690 pieces of links (7 run through). **Disc fields: 44 pieces of the bed (0.43 mm) in the lumen of a drawn vessel in eye 6001 (34 with the axis inside, up to 25 um deep) and 47 (0.46 mm; 28; up to 41 um deep) in eye 6002**, at 0.9 to 1.5 disc radii where drawn vessels are steep; the builder's own number (44 pairs) and his own probe of the wall in space removes them (0 left; built here as a PROBE).
- Lanes in further fields (jm_lane.py): 6 mm of eyes 6002 and 6005, beside an artery along the fibres 0.38 and 0.38 of the far density in the first 10 um, 0.68 and 0.58 at 10 to 20 um, about 1 from 30 um (eye 6005 from 40 um); no band above 1.17 beside any drawn vessel along the fibres (eye 6001: one band of 1.33 beside veins, 50 to 60 um). No pile. Beside vessels ACROSS the fibres the bed is thinner out to 60 um (0.6 to 0.9) and the links pile: 1.9 to 3.7 times their far density 10 to 30 um from the wall. Disc fields: beside arteries across the fibres the bed stays at 0.43 to 0.65 of the far density out to 70 um.
- Break tests, rest: temporal field of eye 6001 (-4.24, 4.24): 4 capillaries, 0.13 mm/mm2, 12 links, no join, nothing wrong in the wiring rows. Smallest zone (eye 6102, 0.07 mm2) and largest (eye 6104, 0.44 mm2): bed in the ring 3.56 and 0.86 mm/mm2 (rule 3.76 and 1.37), nearest piece to the fovea 0.74 and 0.98 mm, wiring rows all 0.
- Cost at one load (pairs): 3 mm 9.3 to 9.6 s before, 9.6 to 11.6 s now, 383 to 447 and 400 to 485 MB; 6 mm 20.1 to 24.3 and 22.9 to 24.2 s, 602 to 656 and 662 to 715 MB; disc 13.0 to 14.7 and 16.6 to 16.9 s, 537 to 542 and 578 to 604 MB.
- Looked at the fourth sheet (sheets/look_plex_3mm_whole.png) myself, as an AI vision model: before, now and probe of an eye cannot be told apart at that size.

## 02:22 The last measurement; the report

- Lumens in space on the two disc fields not yet looked at (jm_through.py, 02:21 to 02:22): pieces of the bed inside a drawn lumen beyond 20 um of a shared junction: eye 6003 47 (0.46 mm; 34 with the axis inside; up to 51 um deep), eye 6004 30 (0.29 mm; 20; up to 12 um). With eyes 6001 (44) and 6002 (47): every disc field has them; none in a macular field.
- What each number of rule 2.2 does to the ring (jm_expect.py, my own writing of the rule, eight eyes; as the rule has it 4.92): threshold 16 um 6.27, 20 um 3.59, 22 um 2.55; rise 18 um 6.17, 30 um 4.08; plateau 21: 3.44; nfl_scale 1: 4.02 (SD 1.09); density 1: 4.77; both 1: 3.93 (SD 1.14). Thickness of the layer in the ring, prototype's model: 21.3 +- 2.3 um (nasal 23.7, temporal 17.3; rings 13.0 / 18.8 / 23.8 / 27.9 um); the bed is present on 68 % of the ring. Package's model, 300 eyes: 19.9 +- 2.1 um.
- The builder's flow table for eyes 6001 and 6005 is my flow_compare.json to the digit.
- Report written from the parts under report_parts/ (0 to 15); report.json holds its tables as data.
- 02:23 Deleted the node tables, segment tables and layer files of all 119 builds under nets/ (357 files; measured, and each builds again to the same bytes); descriptions and build records stay. The folder holds 191 MB (before: 1.6 GB).
- 02:26 Looked for a note of the coordinator: none newer than 0101. report.md (16 sections, tables checked for even rows, plain characters only) and report.json (code/jm_report_json.py: 6 rules, 37 rows, 16 picture rows, 8 faults repaired, 11 left or new, 8 claims, 11 points for the specification) are written. Verdict: the bed can replace round 1's in the pattern, with the faults named; in macular fields now, not yet on a field that holds the nerve head. No composite score was made.
