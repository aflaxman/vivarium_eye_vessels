# Round 3, anatomy judge B: running log (times UTC, 3 December 2026)

Task: measure the refined combined prototype (v2, built 17:30 to 17:32, design.md of 18:31), anatomy and
pictures, before it goes into the judging beside the round 2 designs. Folder: octa/round3/judging/anatomy_b/.

## 18:34 start
- Machine: load 5.2 / 5.3 / 5.2 at the start from five jobs of other experiments, each at nice 15 on four cores;
  13 GB of memory free, 13 GB of disk. "Load under 4" does not come; by the coordinator's note of 16:39 I run
  every computation with nice -n 15 and at most two processes at a time (one anatomy queue, one picture queue),
  never while the load is 9 or more or less than 2.5 GB is free (code/env.sh).
- Read: the six notes of the coordinator in octa/round3/ (13:11, 13:45, 14:21, 15:04, 16:39, 16:43); the round 2
  judge's report (section 0, the table, section 3, the faults of sprouts, sections 6 and 7) and its code README;
  the prototype's README.txt and the outline of design.md.
- Code: code/ is the round 2 judge's code copied unchanged (md5 in work/md5_round2_code.txt). From judge A of
  round 3 I took the plumbing only (manifest.py with "combined" in FOLDERS, build_one.py with --flow; diff
  against the round 2 files shows nothing else) and his extensions r3*.py, which I read before I use them.
  env.sh, run1.sh, build.sh are mine (nice 15, another load rule).
- Prototype: build/combined/proto is a byte copy of octa/round3/combined/proto (md5 of all files compared);
  its cache of grown eyes is build/cache_shared, empty at the start: every eye is grown here by the pinned engine.
  md5 of the delivered networks taken before (work/md5_delivered_combined_before.txt).

## 18:38 the rule queue started (code/qb_rules.sh)
- Hypothesis: the refined prototype is the same tissue in every field (A1) and gives the same bytes (A2), as its
  first version did for judge A; v2 changed the removal (a bound of 0.5 mm), the intermediate bed and the ring.
- First results: eye 6001 at 3 mm built twice (PYTHONHASHSEED 0 and 4242): 17 to 19 s at a load of 5 to 6, 0.45 GB.
  Eyes 6101 and 6102 (unseen): concentric, shifted and odd field, field proper and what is saved: 0 pieces, 0
  lumens, 0 labels differ in all 12 comparisons (79,155 to 140,350 pieces). 6 mm fields took 34 to 45 s at a load
  of 6.5 to 9 (limit 60 s), 4 mm fields 17 to 32 s.

## 18:40 the picture queue started (pictures/render_queue.py)
- Every delivered 3 mm network of combined, sprouts, lobules, fitted through octa/round3/render_v1 (unchanged,
  md5 11dfbbeb... = the round 2 renderer as delivered at 12:20), triton_3mm and plex_3mm, form "all", noise seed 1,
  superficial and deep slab, eye by eye; 40 to 52 s per scene at this load (64 scenes).

## 18:45 the picture measures written and tried (pictures/pic_measure.py)
- One code for real and rendered scans: the measuring judge's measures.py (V, mask, zone, skeleton length), the
  continuity experiment's run_measure.measure_scan (cont_measures.measure_bed in the parafoveal ring, the tracer),
  the twig experiment's spokes.measure; all three imported and called unchanged. Mine, with a self-test on
  synthetic pictures (passes): the raggedness of the zone's border, the variation of mask density over tiles of
  300 um, bright centres of the deep slab per mm2 and the convergence of crest lines on them against control
  points. A first self-test failed on my own test pattern and on skimage's perimeter rule (neighbourhood 8 gives a
  disc 1.26; 4 gives 1.05): both corrected before any picture was measured.
- Check of my application of the continuity code: for the first OCTAGON scan my call gives the numbers of that
  experiment's own file (continuity/real/out/measured__real__triton_3mm.jsonl) to every digit, both slabs (rater's
  rule 0.01655 / 0.32297, cut for 15 mm/mm2 0.3783 / 0.5112, alignment between strands, links, closed share and
  free ends at equal length). 7.6 s per scan for everything.
- Real scans: OCTAGON healthy 3 mm, all 36; AROMA 3 mm graded Good, every third of the 109 of the index (36).

## 18:47 a mistake of mine in the queue
- The chain that was to start the measurements after the rule queue looked for that queue by its full path, did
  not find it (I had started it by a relative path) and began at once; I then started a second chain with a
  better order without noticing. Both went through the one lock, so never more than one anatomy process ran, and
  measure_net.py skips a part that is in the result file. I stopped the first chain at 18:48 (its running
  measurement of eye 6002 was left to finish). From here the rule tests and the measurements take turns on the
  lock.

## 18:50 bytes, the judges' self-tests, more rule tests queued
- Same bytes: my builds of eye 6001 at 3 mm under PYTHONHASHSEED 0 and 4242 and at 6 mm under 625 have the md5
  sums of the delivered files (node table, segment table, layer file): what is delivered is what the prototype
  makes, in fresh processes with other hash seeds.
- code/selftest_r2.py (the round 2 judge's measures on synthetic networks) passes in my copy ("ok").
  selftest_flow.py and selftest_r3.py are queued.
- Read for generators and orders: the only generators with state are units' layers.py, plan.py and tissue.py
  (md5 equal to units', each seeded by eye and stream or tile); hashing.py line 38 uses numpy's SeedSequence as a
  pure function of the seed. No hash() or id() of Python, no time or process number in a rule (time.time only
  for records of cost). wire.py read in full: the removal works on the tree of blocks and cut nodes; a vessel
  goes only if the branch that begins with its block, with all that hangs on it, is at most prune_reach (0.5 mm)
  across. My reading of why that is a bound: a cut of the box can only (a) leave a dead branch as it is, when it
  lies inside the box, or (b) turn a live vessel into a dead one whose branch then reaches the cut, so a vessel
  farther than 0.5 mm (plus one vessel) from the cut is decided as before. Islands that the cut makes are whole
  parts and are judged by their whole width. The bound is of the removal alone; growth has none stated.
- Scripts of the builders that open tracings or pictures: measure/ringdir.py names regions 1 to 30 one by one;
  work/lines_sheet.py and measure/sheet_lines.py open regions 1, 2, 4, 13 by number; work/look.py, lookr.py,
  probe_look.py open OCTAGON and AROMA (in no test); nothing in the folder but v1/proto/rose_sheet.py and
  rose_tiles.py (the kept record of v1, not the prototype) names a ROSE folder; proto/ no longer holds them.
- Queued (code/qb_more.sh): the removal by its own check with cuts 0.7 down to 0.05 mm outside the saved edge on
  eight eyes; two eyes nobody has built (6301, 6302): 3 mm against 4 mm about (0.5, 0), and their wiring.
  First result, eye 6001: 0 pieces of what is saved decided otherwise with the cut 0.7, 0.6, 0.5, 0.4 and 0.3 mm
  outside the saved edge; 24 at 0.2 mm, 263 at 0.1 mm, 1,208 at 0.05 mm.

## 18:57 the first look, and the queues trimmed
- Sheets of eye 6001 made and looked at (pictures/sheets/sheet_triton_3mm_eyes6001.png, sheet_plex_3mm_eyes6001.png:
  a real scan, combined, sprouts, lobules, fitted; superficial and deep). What I see, before any number:
  Triton, deep: all four rendered columns are a clean net of closed polygons on black with a hard-edged hollow;
  the real slab is short dashes in a haze with a soft hollow. Combined has brighter knots than lobules and
  fitted and is about as sprouts. Triton, superficial: all four have two to three times as many straight bright
  lines of middle width aimed at the fovea as the real scan (the trees); combined is thinner in a band round
  the zone than sprouts, and its zone is a clean polygon drawn by one even line. PLEX: thin crisp lines where
  the real picture is soft; in the deep slab combined and sprouts show fans (knots with lines that leave them),
  lobules and fitted cells; the hollow of all four is a hard dark shape.
- Time: nine to ten processes share four cores, so one process of mine gets about half a core. Trimmed: reach
  builds (halo 0.8 on four eyes, 1.5 on two, 0.6 on one); for the real scans the continuity measures are
  computed here on the first twelve scans of a device and held against that experiment's file, and read from
  the file for the other 24 (same code, same pictures; everything else is computed here for all 36).
- Self-tests: selftest_r2.py, selftest_flow.py and selftest_r3.py all end with "ok" in my copy.

## 19:14 one queue instead of three (my own doing), and what I cut
- At 19:13, 39 minutes in, the rule queue had finished three eyes (6101, 6102, 6001): three queues of mine took
  turns on one lock, the lock is not fair, and the comparisons of the rule queue waited longest. I stopped all
  queue scripts (pkill by the names of my scripts; a mistake of care: the patterns were not tied to my folder, so
  I checked afterwards that the processes of the other experiments were all still running: they were) and
  started one script, code/qb_all.sh, in the order of what matters: rules, measurements, third dimension, flow,
  unseen eyes, reach, C3, cost, the 6 mm field.
- Cut for time, said here so that it is not read as done: the concentric and the odd field are built for eyes
  6001, 6002, 6003, 6006, 6007, 6101, 6102 (seven of the ten eyes asked); eyes 6004, 6005, 6008 get the shifted
  field only. Reach: halo 0.8 mm on eyes 6007 and 6003 (where the refiner found his farthest changes), halo
  1.5 mm on 6101 and 6007. Cost in processor seconds: two 3 mm fields and one 6 mm field.
- The removal by its own check, eight eyes (6001, 6003, 6006, 6007, 6101 to 6104; work/prune_reach.json): with the
  cut 0.7, 0.6, 0.5 and 0.4 mm outside the saved edge no piece of what is saved is decided otherwise in any eye;
  at 0.3 mm 14, 4 and 4 pieces in three eyes (6006, 6102, 6104), at 0.2 mm 7 to 87 in all eight. So the removal
  reaches between 0.3 and 0.4 mm, inside its stated bound of 0.5 mm; v1's reached 0.5 to 0.6 mm (judge A).

## 19:25 the rule tests done (one queue from 19:14 on; load fell to 4.5 to 5.5 from about 19:35)
- Same tissue: 64 comparisons, none with a piece, a lumen or a label that differs (79,155 to 156,291 pieces):
  concentric and odd for ten eyes (6001 to 6008, 6101, 6102; the three eyes cut at 19:14 were done after all at
  19:46 to 19:48), shifted for twelve (the ten and 6301, 6302), each over the field proper and over what is saved.
- Hypothesis: with the bound the removal leaves dead vessels standing somewhere. Result: by the prototype's own
  record 0 pieces in 49 of 50 fields, 21 pieces (one vessel, 0.22 mm, superficial bed) in what is saved of the
  6 mm field of eye 6004. I built that field again and ran the judge's wiring part on it: 0 vessels on no way and
  0 blind ends (the judge's count is a lower bound: an end cut by the saved edge counts as open). Not located
  further.
- "Decided otherwise in a box 0.3 mm smaller": 0 pieces in all 50 fields. Share taken out of what is saved:
  0.46 % on the mean (0.16 to 0.78 %); the eight delivered fields 0.45 % (0.20 to 0.66 %).

## 19:32 to 19:45 the table, the third dimension, flow, reach, C3, cost
- collect.py (unchanged) with the round 2 judge's measurement files linked for units, lobules, sprouts, fitted and
  mine for combined: work/table.json. Every row of the refiner's list that I compared reproduces (B1 by eye,
  B3, B4, B5, B6, B7's bands, B8, B9, B10, crossings per eye 0, 10, 3, 5, 4, 10, 0, 4).
- Third dimension (r3third.py, r3planes.py): intermediate bed 17.1 degrees in the ring (superficial 22.1), no
  centre outside its thickness, lumen outside for 0.3 % of the length; superficial x intermediate lumens through
  each other 8.9 per field (2 to 16), all within 0.5 mm of the centre; intermediate x deep 0; each level alone
  closes 0.002 and 0.001 of the window, both projected 0.96.
- Flow: the solve takes 3 to 5 s per eye, so I solved all eight delivered eyes and the four unseen ones
  (work/flow3.json, work/flow_b.json). Eight eyes: 0.927 +- 0.24 mm/s; 1.41 / 1.10 / 1.04; 0.130 / 0.096 / 0.096;
  F6 0.642; 67.8 +- 16 mmHg needed beside 46.8; F8 0.045: the refiner's numbers. Unseen: 0.81 mm/s; 1.49 / 1.16 /
  1.05; 58.3 beside 47.2 mmHg. Eye 6001 by check_dead_against_flow.py: no vessel of the field proper below a
  millionth of the median flow, 5 below a thousandth.
- Reach (r3reach_depth.py): halo 0.6 mm: eye 6003 81 pieces of the grown beds to 0.72 mm from the built edge, 24
  lumens to 0.76 mm, 12 pieces of the nerve fibre bed to 0.77 mm; eye 6007 83 pieces to 0.73 mm, 55 lumens to
  0.87 mm. Halo 0.8 mm: eye 6003 six pieces of the nerve fibre bed at 0.85 mm, eye 6007 nothing. Halo 0.9 mm
  (6003): nothing. Halo 1.5 mm against the default (6101, 6007): nothing. Field proper unchanged in all seven.
- C3: eye 6102 with flow=True against without: 140,123 pieces, nothing differs; radius and ends identical.
- Cost at a load of 4.5 (code/qb_cost.sh): 3 mm 11.1 s (11.4 processor s) and 10.4 s (10.1), 459 and 374 MB;
  6 mm 25.1 s (23.1), 683 MB. All default builds of this run: 3 mm 9.5 to 23.3 s (9 of 21 over 20 s, all at
  loads of 7 to 9), 4 mm 16.6 to 35.1 s, 6 mm 21.6 to 59.5 s.
- Unseen eyes, superficial bed in its largest part: 0.929, 0.942, 0.933, 0.923 (6101 to 6104); 0.976, 0.962
  (6201, 6202, built at 19:50 to check the refiner's 0.944 over his six: it reproduces); 0.938, 0.902 (6301, 6302).

## 19:40 to 19:55 pictures
- 64 scenes rendered by 19:35 (40 to 65 s each under load), measured in 9 s each; 36 OCTAGON and 37 AROMA scans.
  For 24 real scans the continuity measures were computed here: largest difference from that experiment's file in
  five keys 0.0. pictures/pic_table.md has every quantity; pictures/sheets/ the two sheets of eyes 6001 and 6006,
  which I looked at (and the two of eye 6001 alone, earlier).
- Read at equal length of line, Triton superficial: closed share 0.385 (real 0.158; sprouts 0.348), links 0.467
  (0.311; 0.428), alignment between strands -0.19 (+0.07; -0.07), free ends 20.4 per mm (24.7; 24.6). Triton
  deep: closed share 0.227 (real 0.065; sprouts 0.248, lobules 0.308, fitted 0.238). PLEX deep: 0.187 (real
  0.050; sprouts 0.276); alignment 0.137 (real 0.238, 10th percentile 0.155; sprouts 0.136).
- My count of bright centres gives 16 to 24 per mm2 for every source: it decides nothing, and I say so.
- For the deep slab on the Triton the cut for 14 mm/mm2 lies above 0.5 W in every rendering; links and alignment
  are given at 0.5 W there (not equal length).

## 19:58 closing
- Looked for notes of the coordinator again: none newer than 16:43.
- md5: the delivered networks, the builder's proto, my copy of it and the 36 files of the round 2 judge's
  measuring code are unchanged (work/md5_*.txt).
- Deleted: every network built for tests (46 files; descriptions and records of cost stay) and the cache of 16
  grown eyes. The folder holds about 60 MB (renders and sheets 28 MB, work 24 MB).
- report.md and report.json assembled by code/bb_report.py from report_parts/content.py and the measurement files.
