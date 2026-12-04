# Log of the second judge of the mended bed of the nerve fibre layer (nfl2/judge)

Times are UTC, read from the clock (date -u) at each entry.

## 06:05 start
- Folder made. Machine: load 2.91 2.76 3.28, 12 GB of disk free, 13 GB of memory available.
- Read NOTE_FROM_THE_COORDINATOR_0515.md (nfl2/): a 12 GB process was killed at 05:06; changed code runs under
  ulimit -v and timeout, one case per process; any process under about 2 GB; stop anything above 4 GB.
- Plan: read the first judge's report, the builder's design, amended text and log; copy proto and judges' code;
  build small fields first and check md5 against the delivered networks; then faults 1 to 8, rules, rows, pictures,
  text against code, breaking.

## 06:20 set-up, the fourteen delivered fields built, first counts
- Read: the first judge's report.md whole; the builder's design.md whole; spec_3_6_amended.md whole; section 3.6 of
  specification version 3 (lines 1846 to 2053); proto/README.txt; the judges' wrappers.
- code/: byte copy of the first judge's code/ (work/md5_code_first_judge.txt = md5_code_mine_start.txt); judge B's 73 files
  have judge B's md5 sums but env.sh (the folder). The builder's jcode/ is the same but env.sh. Changed by me: env.sh (J),
  build.sh and jrun.sh (ulimit -v 3000000 and a timeout in the shell that starts each process, the coordinator's note of
  05:15), jq_grow.sh (the design folder). New files of mine are named jw_*.py, jb_*.py, q*.sh, qlib.sh, chain.sh.
- build/nfl2/proto: byte copy of the builder's proto/ (= his work/steps/proto_final2; nfl.py has the md5 that the amended
  text names, 51768745...). build/nfl1/proto: the first rebuild's (from the first judge's copy); build/before/proto: the
  refined prototype. Against the first rebuild only nfl.py, beds.py, hashing.py and the one call in field.py differ
  (assemble.py, wire.py, bedgrow.py, sprout.py, layers.py, plan.py, tissue.py, grow.py: the same bytes).
- Grown eyes: 14 copied from the first judge's cache (6001 to 6008 have the md5 sums of the builder's cache); 6801 to 6804
  grown here with the pinned engine (6.3 to 8.7 s each, 06:07 to 06:08).
- 06:07 to 06:11: the fourteen delivered fields built here, each in a fresh process, PYTHONHASHSEED 9101 to 9125 (the
  builder's: the seed, and 7 x seed + 13). RESULT: 14 of 14 have the md5 sums of the delivered node table, segment table
  and layer file, and of his MD5SUMS.txt (work/bytes_vs_delivered.json). 3 mm: 10.1 to 12.9 s, 432 to 516 MB; disc 20.5 s,
  690 MB; 6 mm 25.6 and 29.6 s, 710 and 776 MB (loads 3.2 to 3.9). The descriptions differ in seconds and memory only.
  My tables were then replaced by links to the delivered files (the same bytes; read only), to save 175 MB.
- A count of my own (code/jw_own.py; self-test jw_own_selftest.py passes on a network drawn by hand): pieces, not vessels;
  networkx on the raw tables; no code of judge B. First run gave 328 pieces (3.42 mm) on no way in eye 6001 at 3 mm where
  judge B's row has 0: MY MISTAKE OF DEFINITION, not a fault of the network: I had made all nodes of drawn arteries one
  node, so a way could not pass a node of a drawn vessel. The round's rule lets it (judge B ties source and sink to
  every drawn node). Mended: the count has the round's rule ("certain", and "strict" at the cut ends), and the other
  reading is kept as a third, stricter count that is named as such. With the round's rule mine gives 0 where judge B's
  gives 0 (eye 6001, 6005 at 3 mm).
- Found while reading assemble.py (the pattern's, unchanged since the refined prototype): assemble.tables peels every blind
  end of a vessel that is not drawn, over the whole built box, without a bound, when the tables are written. So "0 blind
  ends" is true of any network of this prototype whatever the bed does, and the 15 pieces of eye 6005 are that peel.
- Queues started (one process at a time through work/.lock, nice 15, one thread): q1.sh (twelve eyes at 6 mm: wiring three
  ways, same tissue, lumens in space, PROBE without the bed for four), then q2.sh (nerve head), q3.sh (halos).
- 06:17 eye 6005 at 6 mm: judge B's rows 0, 0, 0, 0 in the field proper (the first rebuild had 44 pieces of the bed on no
  way there). PROBE without the bed against it: 15 pieces (0.16 mm) of the superficial bed only with the bed: the
  builder's number reproduces. 06:19 eye 6701 at 6 mm: an island of the superficial bed, 15 vessels, 1.535 mm, in the
  field proper (judge B's row; mine 147 pieces, 1.5353 mm): his number reproduces. TO LOOK AT: over what is saved judge
  B's row lists 0.273 mm of the nerve fibre bed on no way at (2.42, 3.36), 40 um inside the saved edge, and mine 0.13 mm
  of it inside the rim of 50 um.

## 06:38 Q1 through; a mistake of mine with the queues; the first findings
- MISTAKE OF MINE: two waiting shells each waited for the other (a pgrep pattern that matched the other's command line), so
  nothing ran from 06:35:45 to 06:38:39. Both stopped; one runner now (code/master.sh reads work/master.list line by line).
- Q1 (06:16 to 06:35), the twelve 6 mm fields (eyes 6001 to 6008, 6101, 6102, 6701, 6702), their 3 mm fields and an odd or a
  dense nasal 3 mm field each: judge B's rows on the field proper: 0 blind ends, 0 islands, 0 on no way, 0 one-sided parts in
  every field but eye 6701 (3 mm: island of the superficial bed, 9 vessels 0.672 mm; 6 mm: 15 vessels 1.535 mm). My own count
  (pieces; the round's rule): the same: 0 everywhere but eye 6701 (60 pieces 0.606 mm; 147 pieces 1.535 mm, all superficial).
  Nothing of the bed or of its links on no way in the field proper of any of the 36 fields, by either count.
- The 0.273 mm of the bed that judge B's row over ALL that is saved lists in eye 6701 at 6 mm (and my 13 + 7 pieces inside the
  rim of 50 um): looked at (code/jw_look.py): a loop of 37 pieces that hangs on one node and comes within 1.3 um of the saved
  edge, with no node of one piece: a branch cut exactly at its junction leaves no cut end. A control field of 3 mm about
  (2.45, 3.35) holds the same 535 pieces of that place and has 0 pieces of the bed on no way. WITHDRAWN: an artefact of
  counting on a cropped graph, as the first judge found for one vessel of his.
- Same tissue so far (judge B's same_tissue.py; 3 mm, odd and dense nasal fields in the 6 mm field; field proper and what is
  saved; both ways): 48 comparisons, 11,277,614 pieces, none without the same piece, none with another lumen or label.
- PROBE without the bed (nfl.lay replaced by nothing) against the 6 mm field: eye 6005: 15 pieces (0.157 mm) of the superficial
  bed only with the bed (the builder's number); eye 6002: 6 pieces (0.059 mm) only with the bed (NEW: he did not build it);
  eyes 6102 and 6701: none. The island of eye 6701 is there without the bed (15 vessels, 1.535 mm): reproduced.
- Rows of my own for the ladder (code/jw_ladder.py; self-test passes on a ladder, a bent ladder and a tangle drawn by hand):
  the script gives the first judge's and the builder's shares to the digit (within 10 degrees of the fibre axis 0.304, 0.845,
  0.490 for round 1's bed, the first rebuild, the mended bed). New: angle between a piece and its neighbour to the side
  11.3, 0.34, 5.8 degrees (median); turn of a course over 50 um 9.0, 0.38, 10.5 degrees; SD over mean of the distance across
  to the neighbour 0.49, 0.34, 0.36; rungs within 10 degrees of square 0.16, 0.77, 0.28. So the ruler and the square rungs
  are gone, the even pitch is the first rebuild's.
- The builder's list of numbers against his log and his files: of 301 build records under his work/nets, 5 are on an eye
  outside 6001 to 6008 (6 mm of 6101, 6102, 6701, 6702 at 05:38 to 05:39 and the probe of 6701 at 05:41), all after the
  second freeze of 04:57. No number of a rule can have been set on them. No ROSE, OCTA-500 or tracing is named in proto/
  or in his scripts.
- PROBE of mine (code/jw_probe_thin.py): the whole field on a drawn table without terminal twigs thinner than 12 um (11,082
  of 61,108 nodes of eye 6001): builds in 12 s; made over asked 0.883 -> 0.921.

## 06:49 while Q2 (the nerve head) runs: the code read whole; three things found by reading
- No new note of the coordinator in nfl2/ (looked at 06:47; the one of 05:15 is read).
- Read nfl.py whole (1,760 lines), PARAMS["nfl"] (56 entries: 54 named in the amended text with the value in force, held one by
  one by a script; ear_first and wall_end_back belong to switches that are off), hashing.py, the call in field.py, and
  assemble.tables. The text-against-code table is in report_parts/text_code.md (T1 to T14). Two statements of the text are not
  the code (T2: the lumen of a tie against a join is 2 w + g in the code, 2.35 w + g in the text; T3: the order of the ears
  through a node is one number, debt + witness / 1000, not strictly "least debt, then least witness length"); seven things
  that decide bytes are not said (which number is the higher priority; the depth profile and the number of pieces of a tie;
  from where and from what number a piece of a join, link or tie is counted for its name; ...). A PROBE built as the text
  has T2 and T3 is queued (build/probe_text/proto: three lines of nfl.py changed).
- HYPOTHESIS from the code, to be tested: THE REACH HAS NO BOUND THROUGH PIECES LEFT STANDING. In the graph of the ears a
  piece that another bed left standing on no way counts a ten-thousandth of its length (nfl.py: weight = LIGHT * (flat +
  1e-3) for TIE and STANDING), and neither the witness length nor the debt counts it more. So an ear may run through any
  length of a dead patch of another bed, and such patches are by definition wider than the 0.5 mm of the pattern's removal.
  The amended text says "neither passes B" (1.10) and gives 0.84 mm as a sum that holds. Test queued: the disc field of
  eye 6003 (2.01 mm of such a patch in what is saved) with halos of 0.2 to 1.5 mm (Q3), and a PROBE with revive off (Q11).
- The generator with a state: nfl.py makes none for its own choices (every draw is hashing.hash01 / hash_u64 on streams
  51040 to 51045, 51047, 51050; 51048 and 51049 only in switches that are off). ONE THING THE BUILDER DOES NOT SAY:
  standing_interface calls tissue.Noise(seed, STREAMS["warp"], ...), which makes numpy's default_rng([seed, stream]): the
  pattern's waviness field, made again inside the bed's module to know where the other beds' nodes are written. Not a choice
  of the bed and the same in every box; in the package that field is a hash. His sentence "the syntax tree of nfl.py holds no
  name of a generator" is true and does not see it.
- Bare tips on the head (code/jw_tips.py), eyes 6002 and 6003: of 15 and 17 tips of drawn vessels with nothing at them, 10 and
  14 lie INSIDE 0.55 disc radii, where rule 2.2 puts no bed (the cup), all of them twigs of 7.8 to 10.2 um; 5 and 3 lie on the
  ring 0.55 to 1.0 disc radii; none beyond the head. Target E1 (0) cannot be met on a disc field while the drawn table ends
  twigs inside the cup; what the bed could tie and does not is 3 to 5 tips per head.
- Q2 so far (eyes 6003, 6801, 6802, 6002): judge B's rows and my count on the disc fields, the 3 mm fields on and across the head
  and the 6 mm field beside it: 0 blind ends, 0 islands, 0 on no way in the field proper of every one. Eye 6003's disc field had
  34 vessels (3.17 mm) on no way in the first rebuild: now 0 by both counts. The 3 mm field on the head of eye 6003 against its
  disc field: 2 pieces with another lumen over what is saved (the builder's number reproduces); a PROBE of both fields
  without the bed is queued to say whose they are.

## 07:00 Q2 through (06:37 to 06:59): the nerve head on eight eyes
- Built: the disc fields of eyes 6001 to 6004 (delivered bytes) and of 6801 to 6804 (nobody had built there); for eyes 6002,
  6004 and 6801 to 6804 a 3 mm field moved on the head (disc centre + (0.5, -0.4)), two 3 mm fields whose edge cuts the head
  (+ (-1.7, 0.3) and + (0.4, 1.2)) and a 6 mm field beside the head (- (1.0, 0)); for eye 6003 the field on the head.
- RULE A4 ON THE HEAD (34 fields): judge B's rows: 0 blind ends, 0 islands, 0 vessels on no way, 0 one-sided parts in the field
  proper of every field. My count: 0 pieces on no way, 0 blind ends, 0 islands in the field proper of every field. Over what
  is saved less a rim of 50 um: nothing of the bed or of its links in any field; in 15 fields 4 to 33 pieces of the deep, the
  intermediate or the superficial bed (0.04 to 0.35 mm).
- THE HEAD ROWS (work/head_all.json). Development eyes: the builder's numbers reproduce to the digit (bed on the head 31.2,
  30.1, 27.9, 24.1 mm/mm2; not made 7.0, 7.7, 6.5, 9.2 %; bare tips 12, 15, 17, 15; 0 pieces of the bed in a drawn lumen).
  JUDGING EYES 6801 to 6804 (NEW): bed on the head 29.5, 21.5, 23.3, 22.4 mm/mm2 where rule 2.2 asks 31.2, 28.0, 27.8, 28.7
  (0.95, 0.77, 0.84, 0.78); not made on the head 7.2, 7.7, 6.4, 9.2 %; bare tips 11, 23, 17, 19; beyond the margin 0.73 to
  0.91 of the rule. SPACING on the four circles beyond the margin: 40.7 to 46.9, 48.6 to 62.0, 48.1 to 57.9, 47.1 to 49.8 um
  (Yu 2015: 30 to 42): outside in every one of the four judging eyes (one circle of sixteen inside), where the builder
  has "holds in three eyes of four". The three development eyes that hold have the density trait 1.05 to 1.16; the
  judging eyes have 0.95 to 0.99.
- In eye 6803 one piece of the bed overlaps the lumen of a drawn artery in space by 0.13 um (no axis inside): the rule keeps the
  AXIS of a piece 4 um from the wall, and the widest capillary of that eye has a radius of 4.99 um (lumen 6.89 um x 1.45 / 2).
- Same tissue, all so far: 98 comparisons, 22,183,600 pieces; one pair not the same (eye 6003, the field on the head against the
  disc field, what is saved: 2 pieces of the deep bed with another lumen; the builder's finding). Fields on and across the head
  of six more eyes: the same.
- Bytes: the disc field of eye 6802 and a head-cutting field of eye 6803 built twice under other hash seeds: the same.
- PROBE without the bed on the disc fields of eyes 6002 and 6802: the drawn vessels and the three beds are the same piece
  for piece (174,050 and 155,435 pieces, 0 differ); 7,861 and 5,134 pieces between beds are only there with the bed: its ties
  (32.1 and 26.3 mm in what is saved).
- The widest group of pieces of other beds that lie on a way only through the bed (code/jw_revived.py): eye 6003's disc field:
  202 pieces, 2.07 mm of the superficial bed, 0.55 mm across, at x 3.64 to 4.07, y -1.11 to -0.77.
- Q3 (halos) is running; then the pictures.

## 07:10 Q3 through (06:59 to 07:09): the reach with halos, on fields the builder did not use
- 35 builds with halos of 0.2 to 1.5 mm against the default 1.0 mm, what is saved held piece by piece (jm_other.py for the bed
  and its links apart; same_tissue.py): 3 mm at the fovea of eyes 6002, 6005, 6801 (0.2, 0.4, 0.6, 0.8, 1.5) and of eye 6003
  (0.2, 0.4); the disc fields of eyes 6003 and 6802 (0.2 to 1.5); the dense nasal field of eyes 6005 and 6804 (0.2 to 0.8).
- RESULT by halo (builds; the bed and its links the same; every piece of every bed the same):
  0.2 mm: 8; 1; 0.   0.4 mm: 8; 7; 0.   0.6 mm: 7; 7; 4.   0.8 mm: 7; 7; 7.   1.5 mm: 5; 5; 5.
- With 0.2 mm the bed or its links differ in 7 fields of 8 (the builder: in one of five). Eye 6003 at the fovea gives his numbers
  (6 pieces of the bed with another lumen, 10 + 10 pieces of links, 121 um inside the saved edge). The others: eye 6003 disc
  3 + 16 pieces of the bed and 44 lumens, 51 + 45 of links; eye 6005 fovea 12 lumens; eye 6005 dense 60 + 15 pieces and 22
  lumens, 7 + 14 of links; eye 6801 fovea 98 pieces and 8 lumens, 54 of links (178 um inside); eye 6802 disc 8 + 83 pieces and
  91 lumens, 109 + 120 of links (247 um inside); eye 6804 dense 25 lumens.
- With 0.4 mm the bed differs in ONE field of eight (the builder: in none of his): the disc field of the judging eye 6802: 18
  pieces of the bed and 13 of links are not made, up to 185 um inside the saved edge, while the superficial bed there is
  the same piece for piece (the deep bed differs in 843 pieces, the vessels between beds in 45).
- With 0.6 mm and more the bed and its links are the same in 19 builds of 19; with 0.8 and 1.5 mm every piece of every bed
  (12 of 12). So the measured reach of the bed lies between 0.4 and 0.6 mm, and the default halo of 1.0 mm is not touched.
- 07:09 the pictures start (code/qpic.sh: 24 scenes, two acquisitions each).

## 07:24 pictures: rendered, measured, looked at (this session continues after a summary of its own context; the log was read)

- Coordinator's notes: looked at 07:24; only the note of 05:15 is there (read at the start).
- 07:21 code/qpic.sh done: 24 scenes (eyes 6001 to 6004 x round 1's bed, first rebuild, mended bed x triton_3mm, plex_3mm),
  form "all", noise seeds 1 and 2: 48 records, 96 PNG under pictures/renders; judge B's pic_measure.py on all 48
  (pictures/measured_rendered.jsonl). My renders of round 1's bed and of the first rebuild have the md5 of the first
  judge's PNGs (5 of 5 looked at, 06:5x).
- pictures/jp_table.md (.json): ten rows per device, mean of two acquisitions, mended less first rebuild beside what two
  acquisitions of one network differ by. RESULT: on the Triton all ten differences are inside that noise (closed share at
  15 mm/mm2 of line 0.384 -> 0.379, noise 0.013, real 0.158; share in links +0.010, noise 0.025; alignment +0.008, noise
  0.040; free ends per mm +0.0, noise 0.3; spokes -0.09 and +0.00, noise 0.67 and 0.79). On the PLEX Elite nine of ten
  are inside the noise; one is not: the largest connected piece over all line at 15 mm/mm2 0.175 -> 0.151 (-0.024; noise
  0.023; real 0.128): nearer, by a margin of a thousandth over the noise. So the builder's "fault 4 not closed" stands:
  no picture row moves; and the mended bed does not make any row worse either.
- Sheets written (pictures/jp_sheets.py): sheets/with_real_<device>_<part>_enlarged.png (real scans beside the three beds:
  FOR JUDGES ONLY, not named for the owner) and sheets/simulated_<device>_eye<eye>_<part>_three_beds.png (no real scan).
- LOOKED AT (an AI vision model's look, mine): with_real_triton_3mm_nasal_edge_enlarged, with_real_triton_3mm_nasal_
  superior_corner_enlarged, with_real_plex_3mm_nasal_superior_corner_enlarged, simulated_triton_3mm_eye6001_nasal_edge_
  three_beds, simulated_triton_3mm_eye6002_nasal_superior_corner_three_beds. What I see: (a) the first rebuild's ladder
  (straight horizontal bars with short square rungs, a grid) is plain in eye 6001 right of the fork and in eye 6002 inside
  the loop of the wide vessels; (b) in the mended bed the same places show no bars and no square rungs: a fine mesh in eye
  6001, and in eye 6002's corner a dense even brush of near-parallel fine lines running with the fibres, which at the
  Triton's resolution melts into a grey grain; (c) none of the eight real crops of the Triton (OCTAGON) shows such an even
  dense brush at these places; their mesh there is coarser and irregular; (d) on the PLEX Elite the bed is faint in all
  three designs and I cannot tell first rebuild and mended apart with confidence. So: it no longer reads as a LADDER to
  me; where it is dense it reads as an even COMBED texture, which is the other half of the first judge's fault 3 (the
  even pitch: my row has SD over mean of the distance across 0.341 -> 0.356 against round 1's 0.490).
- Loaded the dataviz skill before drawing a figure of my own; the three colours of pictures/jp_graph.py pass its
  validator on a light surface (contrast warning: labels in a legend).
- STARTED: pictures/jp_graph.py: the graph of a patch as it stands in the tables (no renderer): eye 6001 nasal edge and
  eye 6002 nasal superior corner, three beds side by side -> sheets/graph_*.png.

## 07:27 the graph of four patches, drawn (no renderer) and looked at

- sheets/graph_eye6001_3mm_nasal_edge_three_beds.png, sheets/graph_eye6002_3mm_nasal_superior_corner_three_beds.png
  (round 1's bed | first rebuild | mended bed, 0.6 x 0.6 mm, lumens at their width), sheets/graph_eye6001_nerve_head_
  superior_margin_two_beds.png (first rebuild | mended, 0.8 mm), sheets/graph_eye6002_nerve_head_temporal_margin_mended.png.
  No real scan in any of them. pictures/jp_graph.py; run through the lock.
- LOOK (an AI vision model's, at a drawing of the tables, which is no picture of a device): macular patches: round 1's bed
  is a tangle of wavy lines that cross each other; the first rebuild is brickwork (ruler-straight rails, square rungs);
  the mended bed is a net of gently waving lines that run with the fibres, neighbours waving together, rungs at mixed
  angles (some still square). It does not read as a ladder. Nerve head: the first rebuild has straight bars with square
  corners and hardly a tie (135 pieces of ties in the window of eye 6001); the mended bed has waving capillaries in bundles
  (an even comb of about twelve at the right of the window) and MANY ties (1,271 pieces in the same window): ruler-straight
  spokes of 50 to 250 um, several in a fan from one point of a thin drawn twig (a star of five or six in eye 6002), others
  hanging on the wide trunks; drawn at their lumen they are as wide as the capillaries or wider. That is the tell of the
  mended head, and nothing renders a nerve head, so no device picture of it exists. Numbers of the ties: code/jw_ties.py
  (queued in q8, q10).

## 07:29 the ties on four heads (jw_ties.py, extended); the builder's summary read claim by claim; q16 added

- code/jw_ties.py now also gives the ties' own lumen, their length and whether a tie is wider than the drawn vessel at its
  root. Run on the delivered disc fields of eyes 6001 to 6004 (work/ties/600x_disc45.json):
  ties 491, 584, 551, 468 (28.3, 32.1, 32.5, 27.0 mm), on the head 408, 469, 471, 392; arterial and venous in equal
  numbers; length of ties over length of bed on the head 0.47, 0.41, 0.54, 0.50; a tie is 47, 46, 50, 45 um long at the
  median, 176 to 180 um at most, and ruler-straight (length over chord 1.000 in all 2,094); its lumen 8.4 to 8.7 um where
  the bed's capillaries have 6.4 to 6.6 um; 9.2, 16.1, 13.8, 16.7 % of the ties are WIDER than the drawn vessel at their
  root (NEW); the drawn vessel at the root: median 12 to 17 um, but 40, 36, 32, 28 % of the ties hang on a drawn vessel
  wider than 30 um, 27, 16, 20, 18 % wider than 60 um, 9.2, 7.5, 9.6, 7.3 % wider than 100 um (the trunks); roots with
  three ties or more 15, 22, 22, 21 (12 to 17 % of the ties), largest star 7, 5, 10, 7.
- The task's text is saved as work/task_text.txt and the builder's own summary as work/builder_summary.json, to hold each
  claim against a number of mine. His picture numbers (closed share 0.379 and 0.282, links 0.456 and 0.407, alignment
  -0.145 and -0.141, free ends 20.9 and 20.1, largest piece 0.197 and 0.151) are mine to the digit (20.0 where he has 20.1).
- q16.sh appended to the master list: what rule 2.2 asks of the ten judging eyes (jm_expect.py); and a check of his claim
  that his step "wall in space alone" (build/work/steps/proto_2a_wall_in_space, copied to judge/build/step2a) gives the
  bytes of the first rebuild's delivered 3 mm fields (two eyes) and 0 pieces of the bed in a drawn lumen (one disc field).

## 07:35 q5 done; judge B's rows in three columns; one row that looks worse and is not (slivers)

- 07:29 q5.sh done (no exit other than 0). code/jc_rows.py -> work/rows_three.json, work/rows_three.md: judge B's rows on the
  eight development eyes: round 1's bed (judge B's own files) | first rebuild (the first judge's files) | mended (mine).
  The builder's numbers are mine to the digit: window at 2 mm nasal 19.86 +- 4.38 mm/mm2 (first rebuild 20.57 +- 4.63,
  round 1's 20.87 +- 6.33; target 21.0 +- 12 %: inside); loop area wall to wall 4,685 +- 995 um2 (3,450 +- 762; 6,961 +-
  2,130; target 4,940 +- 25 %: inside; between centrelines 6,010 +- 1,200); closedness wall to wall 0.159 +- 0.092
  (0.145 +- 0.072; 0.099 +- 0.078; target at least 0.60: far); length over chord between junctions in the window 1.087
  +- 0.025 (1.071 +- 0.050; 1.366; target at least 1.10: eyes 6001, 6004, 6007 reach it, five do not); turn per 100 um
  46.8 +- 6.8 degrees (26.7; 91.7); a vessel between junctions 82 um (68; 608). Ring 0.5 to 1.4 mm 4.82 +- 1.63 by
  calibre. Blind ends, islands, vessels on no way, one-sided parts: 0 in all eight in all three columns. Crossings at one
  depth with the bed in the pair 142 +- 56 | 0 | 0.
- A ROW THAT LOOKS WORSE: slivers under 100 um2 between centrelines per mm2 of the window: 50.8 +- 26 | 2.75 +- 2.25 | 19.6
  +- 29.7, by eye now 92, 20, 13, 4, 11, 4, 5, 8. HYPOTHESES tried on the delivered 6 mm fields of eye 6001 (first rebuild
  and mended): (1) the bed crosses itself en face (code/jw_slivers.py): 12 and 6 pairs per mm2, all with the lumens 13 um
  or more apart in depth (round 1's bed: 122, of them 14 touching): NOT the source. (2) capillaries of two sheets one
  above the other (code/jw_stack.py): 2.5 % and 2.1 % of the length within 6 um en face of a capillary of another sheet:
  the same in both, NOT the source. (3) small loops of the graph (code/jw_faces.py, a raster of my own of 1 um): 15 and 28
  patches, those of one sheet all of ONE pixel. (4) judge B's own raster (code/jw_faces2.py: 0.5 um, lines 0.75 pixels
  half wide): I find his 92 again, and EVERY ONE is a single pixel of 0.25 um2. RESULT: the row counts single enclosed
  pixels at the sharp corners that the shifted landings of joins make; no loop of the network is that small. Not a
  fault of the bed; a note for whoever reads judge B's row.
- sheets/graph_eye6001_6mm_window_2mm_nasal_three_beds.png drawn and looked at (an AI vision model's look): round 1's bed
  a tangle; the first rebuild brickwork; the mended bed waving lines, neighbours waving together in S-bends.

## 07:38 the bed's own records of 132 builds (code/jc_records.py -> work/records_all.json); what "revive" carries; q17 inserted

- From the descriptions of every network I built with the mended prototype (132 so far): the build's own check has 0 pieces
  of the bed and 0 of links and ties on no way in all 132; longest witness length and largest debt 0.44633 to 0.44999 mm
  (bound 0.45: the builder's 0.44999 is right); made over asked 0.918 (0.813 to 1.005; sixteen 3 mm fields), 0.890
  (0.838 to 0.952; twelve 6 mm), 0.871 (0.794 to 0.911; eight disc fields), least 0.732 in a field at the edge; the
  walls of drawn vessels take 15.4 % of what is traced (10.1 to 21.5 %); and the NEW price of the ears: 16.8 % of the
  bed that stands before the ears lies on no ear and is not made (11.5 to 29.4 %; 3 mm 14.9 %, 6 mm 17.1 %, disc fields
  18.5 %). The first rebuild made these pieces and removed part of them; the mended bed never makes them.
- REVIVE, by the bed's own record: pieces that the other beds' removal left standing on no way and that the bed brings
  onto an ear, IN WHAT IS SAVED: eye 6003 2.01 mm (disc field; the builder's number), eye 6005 0.15 mm (6 mm; his 15
  pieces), eye 6002 0.06 mm, and in two JUDGING eyes he did not build: eye 6803 5.27 mm (4 mm field about (0.5, 0), the
  field that cuts the head, the 6 mm field beside the head; 2.15 mm in the disc field; 0.38 mm in the 3 mm field) and eye
  6801 4.31 mm (4 mm field), 3.37 mm (the odd 3 mm field), 0.35 mm (3 mm at the fovea). 36 of 132 fields, 5 of 18 eyes.
  Still on no way in what is saved by the same record: eye 6701 1.42 mm (the island), 6801 0.26, 6004 0.22 (6 mm), 6005
  0.12, 6002 0.08 mm.
- HYPOTHESIS: these patches are dead in the pattern without the bed (rule A4 broken by the pattern itself in the field
  proper of a judging eye) and with the bed they carry blood only through bed 0, nearly at rest. The first judge counted
  "the other beds no longer depend on the bed" among the repairs of the first rebuild; revive would take that back where
  such a patch stands. TEST: code/q17.sh, inserted in the master list behind q4: the 4 mm fields of eyes 6803 and 6801
  again, code/jw_revived.py (now with the length in the field proper and, from judge B's solve, the speed in the revived
  pieces), a PROBE without the bed on the same fields with the three wiring counts, and jm_other.py.

## 07:45 q4 and q17 done: what revive hides, measured (the hypothesis of 07:38 holds)

- 07:42 q4.sh done, 07:44 q17.sh done, no exit other than 0. No new note of the coordinator (07:45).
- Eye 6803 (judging), 4 mm field about (0.5, 0). WITH the bed: judge B's rows, field proper: 0 vessels on no way. PROBE
  WITHOUT the bed (no model), same field: judge B's rows: 34 vessels, 2.774 mm of the SUPERFICIAL bed on no way in the field
  proper (mine: 264 pieces, 2.82 mm; 558 pieces, 5.88 mm in what is saved less the rim). code/jw_revived.py on the network
  with the bed: 601 pieces, 5.95 mm of the superficial bed lie on a way ONLY through the bed (2.71 mm in the field proper);
  the widest group 558 pieces, 5.55 mm, 0.76 mm across, at x 1.18 to 1.86, y 1.83 to 2.16. Blood in them by judge B's solve
  on that field: mean speed 0.157 mm/s where the superficial bed of the field proper has 0.667; 47 % of their length below
  a tenth of the superficial bed's mean speed (the superficial bed itself 14.8 %), 9.5 % below a hundredth.
- Eye 6801 (judging), the same field: with the bed 0 on no way; PROBE without the bed: 17 vessels, 1.126 mm of the
  superficial bed on no way in the field proper (mine 109 pieces, 1.18 mm; 442 pieces, 4.65 mm less the rim). Revived:
  487 pieces, 4.91 mm (1.145 mm in the field proper); widest group 442 pieces, 4.46 mm, 0.69 mm across at x 0.22 to 0.68,
  y -2.33 to -1.82. Blood: mean speed 0.024 mm/s against 0.690; 91 % of their length below a tenth of the superficial
  bed's mean speed, 75 % below a hundredth: at rest.
- So: (1) the pattern WITHOUT the bed breaks rule A4 in the field proper of a macular 4 mm field in two of the four eyes
  that nobody had built (as in eye 6701): its removal leaves a dead patch wider than its bound of 0.5 mm standing.
  (2) The mended bed lands links on such a patch and the rule of ways then counts it alive; the count of "0 on no way"
  in these fields is true by the rule and says nothing about blood: the patch hangs on the bed of another layer and
  stands nearly still. (3) "The other beds piece for piece what they are without bed 0" holds for the PIECES (13 fields
  of 10 eyes: the same in 10 fields; 6 pieces in eye 6002 at 6 mm, 15 in eye 6005 at 6 mm, 1 + 3 in eye 6801) but not
  for what the first judge counted as repaired ("the other beds no longer depend on it"): up to 5.95 mm of the superficial
  bed per field depends on the bed again. The builder said what revive does on his eyes (2.01 mm in eye 6003's disc
  field); he built no field of eyes 6801 to 6804. The 3 mm fields at the fovea of these two eyes are not touched (the
  patches lie 1.8 mm and more from the fovea).

## 07:50 writing while the queue runs

- The queue's lines that had not started were put in another order (flow, the text's probe and the heads of the judging
  eyes first; the long ones last): q8 q10 q16 q12 q11 q13 q9 q15 q14. q7 (cost pairs) is running.
- Parts of the report written so far (report_parts/): 03_ways.md, 05_other_beds.md, 06_rows.md, 09_pictures.md, and
  text_code.md (section 8, two places still to fill). Tables come from the collectors' files (work/*.md) when the parts are
  put together, so that no number is typed twice. code/jc_tables.py writes work/other_beds.md, same_tissue.md, reach.md;
  code/jc_judging.py the amounts eye by eye (work/judging_rows.md); code/jc_cost.py now also the pairs (work/cost_pairs.md).
- Same tissue so far: 138 comparisons, 31.3 million pieces, 18 eyes; one pair not the same (eye 6003, the field on the
  head in the disc field, what is saved: 2 pieces of the deep bed with another lumen).
- Reach by halo, the table as it will stand (work/reach.md): 0.2 mm: 8 builds, the bed the same in 1, its links in 3;
  0.4 mm: 8, 7, 7 (eye 6802's disc field: 18 pieces of the bed, 13 of links, 185 um inside); 0.6 mm: 7, 7, 7 (every piece
  of every bed in 4); 0.8 mm: 7 of 7 every piece; 1.5 mm: 5 of 5.

## 07:53 q7 (cost at one load) and q8 (flow) done

- 07:51 q7.sh and q8.sh done, no exit other than 0.
- Cost, pairs built one after the other at loads of 3.9 to 4.4 (work/cost_pairs.md): 3 mm: refined prototype 8.7 to
  11.9 s and 385 to 448 MB, mended 10.7 to 14.0 s and 418 to 517 MB (+0.8 to +2.8 s, +31 to +81 MB); 6 mm of eye 6001:
  24.6 and 31.0 s, 658 and 679 MB against 30.3 and 34.7 s, 778 MB; disc fields of eyes 6001 and 6003: 14.7 to 15.2 s,
  496 to 545 MB against 18.5 to 22.8 s, 636 to 687 MB. Over all my builds with the mended prototype: 3 mm (n 74) 9.0 to
  14.0 s, 405 to 552 MB; 4 mm (n 15) 13.9 to 17.7 s, 538 to 612 MB; 4.5 mm (n 9) 14.6 to 22.8 s, 570 to 690 MB; 6 mm
  13... see work/cost_all.json; heaviest process of a build 814 MB (6 mm beside the head of eye 6002). A5 (3 mm under 20 s
  and 1 GB) is kept.
- Flow by judge B's solve (flow_solve.py unchanged, case A), all eight development eyes, three columns (work/flow_
  summary.md): share of the bed's length below a tenth of its mean speed 0.106 +- 0.027 (first rebuild 0.094 +- 0.011;
  round 1's bed 0.085 +- 0.079), by eye 0.081, 0.064, 0.092, 0.134, 0.122, 0.100, 0.143, 0.109: the builder's numbers
  to the digit. Mean speed in the bed 0.66 mm/s (0.63; 0.83) where the superficial bed has 1.38; below 0.1 mm/s 16.4 %
  of its length (15.7 %; 11.8 %). The other beds by the same solve: F5 superficial 0.129 (0.126; 0.130), intermediate
  0.098 (0.097; 0.096), deep 0.096 (0.097; 0.096); F4, F6, F8 within 0.01 of the first rebuild's; F7 64.3 mmHg (64.0;
  67.8). No flow row of another bed is worse than the first rebuild's by more than 0.003. Note for the reading of fault
  5: F5's 0.06 is met by none of the pattern's own beds in this solve; the bed (0.106) stands between the deep and the
  superficial bed.

## 07:56 q10 (the text's probe; ties and tips of the judging heads) and q16 (the rule's asking on judging eyes; the step check) done

- 07:54 q10.sh, 07:55 q16.sh done, no exit other than 0. (Correction of a line of the 07:53 entry that was cut: 6 mm
  fields with the mended prototype, n 21: 21.0 to 34.7 s, 655 to 814 MB.)
- PROBE OF THE TEXT (build/probe_text: 1.8 item 5 and 1.10 item 3 as the text words them; no model). The 3 mm fields of
  eyes 6001 and 6002: the delivered bytes (nodes, segments, layers): the two statements do not act where no tie is. The
  disc fields: NOT the delivered bytes. Eye 6001: 67 pieces of the bed (0.62 mm) are only in the delivered network, 120
  pieces of the bed and 41 of ties carry another lumen, 38 pieces of venous ties are only in the delivered one. Eye 6002:
  139 pieces of the bed (1.30 mm) only delivered, 15 (0.16 mm) only as the text, 147 with another lumen, 29 pieces of
  ties and 6 of links only delivered. So a builder with the text alone does not arrive at the delivered nerve heads.
  Which of the two statements does it: q18.sh (build/probe_text3: only the order of the ears changed) is queued.
- The builder's claim about his step "wall in space alone": my builds with his step's code (build/step2a, a byte copy of
  build/work/steps/proto_2a_wall_in_space) of eyes 6001 and 6005 at 3 mm have the md5 of the FIRST rebuild's delivered
  node table, segment table and layer file: reproduced (2 of 2; he says 8 of 8). The half about the disc fields (0
  pieces in a drawn lumen with that step) was not checked: the head script has no such row.
- Bare tips by where they lie (code/jw_tips.py), eyes 6001 to 6004 and 6801 to 6804: 12, 15, 17, 15, 11, 23, 17, 19 in
  the field proper; inside 0.55 disc radii (about the cup, whose radius is 0.46 to 0.66 of the disc's) 10, 10, 14, 11,
  8, 19, 11, 13; on the ring out to the margin 2, 5, 3, 4, 3, 4, 6, 6; beyond the head 0; none wider than 40 um.
- Ties of the judging heads (code/jw_ties.py), eyes 6801 to 6804: 594, 500, 391, 502 ties (37.1, 26.3, 23.0, 30.1 mm),
  0.50, 0.49, 0.43, 0.48 mm of tie per mm of bed on the head; on a drawn vessel wider than 30 um 28, 33, 44, 36 %,
  wider than 100 um 6, 7, 9, 7 %; largest star 7, 5, 5, 4; roots with three ties or more 30, 21, 9, 19.
- What rule 2.2 asks of the ten judging eyes: work/expect/expect_judging.json; the table eye by eye: work/judging_rows.md.

## 07:58 q12 done: the reach beside a revived patch; parts 07 written

- 07:57 q12.sh done. A 3 mm field of eye 6003 about (1.7, -0.94), whose saved edge (x = 3.6) lies 0.04 mm from the dead
  patch that the bed revives (x 3.64 to 4.07), built with halos of 0.2 to 1.0 mm against 1.5 mm: with 0.2 mm 77 pieces of
  the bed and 29 of links differ (169 um inside); with 0.4 mm and more NOTHING of the bed or its links differs; with 0.8
  and 1.0 mm every piece of every bed is the same. So my objection to the sum (an ear may run through a standing patch
  of any size at a ten-thousandth of its length, and the sum has 0.45 mm for the ear) is an objection to the STATEMENT:
  the one build made to show it does not show it.
- report_parts/07_head.md written (the table from work/head_all.md).

## 07:59 q18 done: the text's probe taken apart

- 07:58 q18.sh done. build/probe_text3 (the builder's prototype with ONLY the order of the ears through a node as 1.10
  item 3 words it; lines 1705 to 1707 of nfl.py; a PROBE): the disc fields of eyes 6001 and 6002 and the 6 mm field of
  eye 6005 have the delivered bytes (nodes, segments, layers). So the differences of the first probe on the two heads
  are all of T2 (1.8 item 5: the tie 1.35 w wide against a join, where the code takes 1.0 w), and T3 changes no byte in
  what I built. report_parts/text_code.md: section 8.1 filled.

## 08:02 MY MISTAKE: the queue wrapper wrote "exit 0" for every step; checked what it hid; q11 partly failed

- code/qlib.sh, function run: the line that logs a step wrote "exit $?" after a command substitution (the clock), so it
  logged the clock's status, always 0, for every measuring step since Q1 (the builds were logged rightly: build.sh keeps
  its status first). My notes "no exit other than 0" in this log are therefore worth nothing for those steps. CHECKED
  instead: (1) every queue log searched for "Traceback", "Killed", "MemoryError": none in q1, q2, q3, q4, q5, q7, q8,
  q10, q12, q13, q16, q17, q18, qlad; two in q11. (2) Of 731 logged steps, every one but those two left an output file
  of its name. So nothing else was hidden. Mended: the status is kept before the clock is read.
- The two that failed (q11): jm_other.py of the 6 mm fields of eyes 6005 and 6002 with revive off against the PROBE
  without the bed: the probe's record was there from Q1 and its tables had been dropped, so it was not built again
  (probe0 now builds again in that case). q19.sh does the two again; inserted in the master list.
- What q11 did give (a PROBE with revive off, no model): disc field of eye 6003: judge B's rows, field proper: 26
  vessels, 2.136 mm of the SUPERFICIAL bed on no way (the first judge had 2.14 mm of the superficial bed there in the
  first rebuild): the builder's statement "with revive off the patch of eye 6003's disc field would stand dead again"
  holds. 6 mm field of eye 6005 with revive off: judge B's rows 0 on no way in the field proper; mine 0.

## 08:03 q13 done: the first rebuild on two judging heads; no new note of the coordinator

- Coordinator's notes: looked at 08:03; only the note of 05:15 is there.
- 08:02 q13.sh done (no traceback in its log). The first rebuild's prototype (build/nfl1, the first judge's copy) on the
  disc fields of eyes 6802 and 6803, beside the mended bed on the same fields: bed on the head 9.0 -> 21.5 and 14.3 ->
  23.3 mm/mm2 (0.32 -> 0.77 and 0.52 -> 0.84 of the rule); lost on the head 63.6 % and 46.1 % removed -> 7.7 % and 6.4 %
  not made; bare tips 43 -> 23 and 29 -> 17; on no way in the field proper (judge B) 14 vessels, 1.57 mm (1.22 mm of the
  bed) -> 0, and 0 -> 0. Beyond the margin the mended bed stands a little lower than the first rebuild: outer two bands
  0.73 to 0.87 of the rule against 0.79 to 0.95. Spacing on the four circles: first rebuild 48.9 to 58.5 and 47.2 to
  50.9 um, mended 48.6 to 62.0 and 48.1 to 57.9 um: outside Yu 2015's 30 to 42 um with either bed, so the published
  spacing was a property of the three dense development eyes, not of the rule.
- report_parts/04_rules.md and 07_head.md written; text_code.md filled.

## 08:12 blood on the nerve head by judge B's solve (new: nobody had solved a disc field)

- HYPOTHESIS: the ties make short ways from a drawn artery over a stretch of the bed to a drawn vein; does blood then
  race on the head or stand beside it? flow_solve.py (unchanged) runs on a disc field (its ring rows are empty, its
  solve and its saved flow are not). Run on the delivered disc fields of eyes 6001 to 6004 and, for comparison, on the
  FIRST rebuild's delivered disc field of eye 6001. code/jw_head_flow.py (speeds by where a piece lies) and code/
  jw_head_inflow.py (flow through the ties). Files: work/headflow/.
- RESULT, mended, eyes 6001 to 6004: the bed ON the head (0.55 to 1.0 disc radii) runs at 1.84, 1.50, 1.74, 1.39 mm/s in
  the mean (median 1.21, 0.90, 1.06, 0.91); 3 to 6 % of its length below 0.1 mm/s; 16, 10, 14, 9 % above 3 mm/s; fastest
  piece 50, 20, 24, 15 mm/s. The SAME bed in the band of 0.75 mm beyond the margin: 0.33, 0.35, 0.42, 0.36 mm/s (median
  0.22, 0.22, 0.27, 0.21); 28, 29, 22, 29 % of its length below 0.1 mm/s. The superficial bed in that band: 0.58, 0.64,
  0.82, 0.69 mm/s; 24, 18, 15, 18 % below 0.1 mm/s. The ties: 1.31, 0.95, 1.09, 0.87 mm/s.
- Through the arterial ties enters 20.2, 21.3, 18.5, 20.2 % of the field's whole inflow (the solve hands every arterial
  root the demand of the tissue nearest to it; the ties add 238 to 288 arterial roots on and about the head); through
  the venous ties leaves 22 to 27 %. Flow per arterial tie: median 23, 16, 21, 19 pL/s, 95th percentile 129, 93, 121,
  96, the most 651, 229, 349, 215 pL/s; 54, 34, 48, 31 ties carry more than 50 pL/s.
- The first rebuild's head of eye 6001 by the same solve: bed on the head mean 3.12 mm/s, median 0.31, 30 % below 0.1
  mm/s and 21 % above 3 mm/s; bed in the band 0.72 mm/s (20 % below 0.1); superficial bed in the band 1.13 mm/s (14 %
  below 0.1); pressure the solve needs at the arterial roots 97.6 mmHg in the mean, highest root 482 mmHg, where the
  mended field needs 55.4 and 283 (the tree has 54). So the head's demand was pressed through the superficial bed
  beyond the margin before and goes through the ties now.
- READING: by this solve the mended head is the better one (pressures at the tree's level; the bed on the head no
  longer half at rest). Two things stay: (1) a step of four to five times in speed at the disc margin within one bed,
  and a quarter of the peripapillary bed beyond the margin below 0.1 mm/s; (2) a fifth of a disc field's blood through
  ties that are in no plan: the specification gives blood to the roots of its plan, and whether a tie on a trunk may be
  a root is not decided anywhere. No target exists for either; given as measured.

## 08:14 q9 done: tried to break it (thin twigs, the edge, 12 mm in tiles)

- 08:11 q9.sh done. One traceback in its log: the first judge's jm_bed.py on the field at (-4.24, 4.24), which holds no
  piece of the bed in its field proper (a mean over nothing): the script's, not the network's. One build failed, as
  expected of it (below). Checked: every other step left its file.
- PROBES on a drawn table without its terminal twigs (no model). Thinner than 12 um (eye 6001: 11,082 of 61,108 nodes,
  494 of 3,408 mm of drawn vessel taken): eyes 6001 and 6005, 3 mm and 4 mm: 0 blind ends, 0 islands, 0 vessels on no way
  (judge B and mine), 0 crossings with the bed; the 3 mm field in the 4 mm field the same piece for piece (157,424 and
  138,257 pieces); made over asked 0.883 -> 0.921 and 0.833 -> 0.859 (3 mm), 0.907 -> 0.933 and 0.885 -> 0.886 (4 mm);
  the ring 7.73 -> 8.03 and 4.93 -> 5.25 mm/mm2; the walls take 16.6 -> 14.9 % and 17.5 -> 16.4 %. Thinner than 15 um
  (eye 6001: 25,308 nodes, 1,619 mm taken: nearly half the drawn length): made over asked 0.883 -> 0.927 and 0.833 ->
  0.902; the ring 7.73 -> 8.30 and 4.93 -> 5.54; nothing of the BED on no way; the same tissue holds (153,686 and
  135,410 pieces); but in eye 6001 the PATTERN leaves 16 vessels, 1.20 mm of the superficial bed on no way in the field
  proper (mine 126 pieces, 1.31 mm; the record: 374 pieces, 4.26 mm still dead in what is saved): the pattern's bounded
  removal again, set off by another drawn table; the bed revives 0.09 mm of it.
- The same on a head (eye 6002, 12 um): 0 on no way, 0 blind ends; bed on the head 30.1 -> 25.3 mm/mm2 (0.86 -> 0.72 of
  the rule): the ties lose the twigs they hang on; ties 584 -> 500; on a drawn vessel wider than 30 um 36 % -> 60 %,
  wider than 100 um 8 % -> 11 %; ties wider than their root 16.1 % -> 0; bare tips 15 -> 2 (there are fewer tips).
- The edge (judging eye 6802; the finely meshed tissue is an ellipse of 11.2 x 8.8 mm about (0.8, 0)): 3 mm fields about
  (-4.24, 4.24) and (-8.5, 0) and (0, 7.3): built in 4.8 to 7.7 s, 0 blind ends, 0 islands, 0 on no way by both counts;
  the bed has 0.02 mm, nothing, and 17.1 mm (0.83 of what is asked) in what they save; a field about (-4.0, 4.0) holds
  the same pieces as the one about (-4.24, 4.24) where both save (72,913 pieces, both ways). A field about (-11.5, 0),
  beyond the meshed tissue: the build fails at once in the PATTERN's bedgrow.grow_bed (a maximum over nothing), with an
  error and no network: the prototype's own edge, not the bed's.
- 12 mm of the judging eye 6801 as four tiles of 6 mm about (+-3, +-3), each a process of its own: 24.1, 26.9, 18.7,
  31.2 s and 583, 694, 551, 648 MB (101 s in sum, never above 700 MB); 1,509,949 pieces; every tile 0 blind ends, 0
  islands, 0 on no way by both counts; the pieces that two tiles both save (strips of 0.8 mm; five pairs; 52,553, 52,033,
  39,811, 46,506 and 1,751 pieces) are the same piece for piece, the strip through the lower edge of the nerve head
  among them (9,868 pieces of the bed). By the bed's record the tiles hold 2.19 and 4.30 mm of revived superficial bed.
- Zones: eye 6102 (the smallest zone of the eighteen eyes, 0.070 mm2) and eye 6104 (the largest, 0.440 mm2, a thin
  layer): 0 blind ends, 0 islands, 0 on no way in three fields each; the ring 0.5 to 1.4 mm stands at 0.96 and 0.83 of
  what the rule asks (3.61 of 3.76 and 1.14 of 1.37 mm/mm2).

## 08:22 every queue done (q19, q15, q14); the collectors run a last time

- 08:13 q19.sh and q15.sh, 08:20 q14.sh done; no traceback in their logs. The master runner has nothing left.
- q19 (PROBE, revive off, against the PROBE without the bed; 6 mm fields of eyes 6005 and 6002): the drawn vessels and the
  beds 1 to 3 are the same piece for piece (0 of 347,668 and 0 of 365,722 differ); made over asked 0.879 and 0.875, as
  with revive. So the builder's "with revive off the rule would hold" holds in both fields.
- q15 (the first judge's jm_lane.py; 6 mm fields of eyes 6001 and 6005): beside drawn vessels across the fibres the links
  stand at 3.42 and 2.67 times their far density 10 to 20 um from the wall (first rebuild 3.42 and 2.64), up to 4.41
  beside an artery: not moved.
- q14 (the macula study's harness, AngioVue 3 mm, quick; the four delivered networks, noise seeds 1 and 2; code/
  jc_harness.py -> work/harness_rows.md): the tracer's free ends per mm 5.91, 7.37, 8.34, 8.30 = 7.48 in the mean (first
  rebuild 7.36; round 1's bed 8.23; real 10.09; two acquisitions differ by 0.27): the builder's 7.48. Closed share at 15
  mm/mm2 0.291 (0.298; 0.318; real 0.089; noise 0.022). All eight rows: mended less first rebuild inside the noise. My
  run of the first rebuild's network of eye 6001 gives the first judge's file to the digit, so the columns can stand
  beside each other.
- Final counts (work/*.json): 103 fields of 18 eyes with the wiring counts; nothing of the bed, its links or ties on no
  way in the field proper of any; two fields not clean by judge B's rows, both eye 6701's island of the superficial bed.
  Over what is saved less the rim three fields list pieces of the bed, all within 80 um of the edge: eye 6701 at 6 mm
  (withdrawn at 06:5x with a control field), and two new ones, both artefacts of the cut as well: the odd field of eye
  6804 (5 pieces 50 to 77 um inside; the 4 mm field of that eye holds the place in its field proper and has none) and
  the south-west tile of eye 6801 (6 + 4 pieces 57 to 65 um inside; the north-west tile holds the place 0.74 mm inside
  and has none).
- Same tissue: 140 comparisons, 31,569,466 pieces, 18 eyes, one pair not the same (the pattern's deep bed, 2 pieces,
  the same in a PROBE without the bed). Bytes: 19 fields of 14 eyes built twice or more here: the same in 19; against
  the delivered 14 of 14. Builds: 171 with the mended prototype, 12 with the refined prototype, 2 with the first
  rebuild's, 3 with the builder's step, and the probes. Records of 101 fields at the default halo (each field once): made
  over asked 0.900 (0.732 to 1.005); on no ear 16.3 % (10.3 to 29.4 %); the walls take 15.7 % (10.1 to 21.5 %). Cost,
  default halo: 3 mm (n 75) 9.0 to 16.1 s, 405 to 552 MB; 4 mm 13.9 to 17.7 s, 538 to 612 MB; 4.5 mm 14.6 to 22.8 s, 565
  to 690 MB; 6 mm (n 24) 18.7 to 34.7 s, 551 to 814 MB.

## 08:29 the report put together; memory of the measuring scripts metered; test tables dropped

- Coordinator's notes: looked at 08:29; only the note of 05:15 is there.
- The measuring scripts had not been metered. Metered now on the delivered 6 mm field of eye 6001 (work/mem/): my own
  count of ways 729 MB, judge B's rows 583 MB, the same over what is saved 452 MB, same_tissue.py 386 MB. So no process of
  this judging came near 2 GB (heaviest build 814 MB), and none hit its limit of time or of address space (3 GB).
- The last tables of test networks are deleted (the revive-off disc field of eye 6003, the 3 mm field of eye 6801 that
  the halo builds stood on); nets/ holds records, descriptions and the links to the fourteen delivered fields.
- The master runner was ended (END at 08:23). 222 builds in all: 171 with the mended prototype, 12 with the refined
  prototype, 2 with the first rebuild's, 3 with the builder's step, 34 probes.
- code/ at the end: 101 of the first judge's 106 files have his md5; the five that differ are wrappers. The builder's
  proto/ still has the md5 of my copy.
- report_parts/*.md + the collectors' tables -> report.md (report_parts/assemble.py); report_parts/make_json.py ->
  report.json. Verdict as it stands there: fit to replace round 1's bed in macular fields, with the faults named; on
  the head the best of the three beds and not yet a rule for the specification.

## 08:31 closing entry

- report.md (1,433 lines; sections 0 to 16) and report.json are written; the builder and the judges are named, not
  called by a pronoun. Section 10.1 (blood on the nerve head) was added from the measurements of 08:12.
- The folder holds 287 MB at the end; the most it held at any time that I measured was 310 MB.
- Coordinator's notes: looked at 08:31; only the note of 05:15.
- Returned to the workflow: fit to replace the bed "yes, in macular fields only"; faults 1 closed (for the bed), 2, 3, 6,
  8 better, 4, 5, 7 declared as misses, rightly; rules A1, A2, A5 and the four rules of the code kept; A3 (as stated),
  A4 (for the whole prototype) and "the other beds piece for piece" not kept.
