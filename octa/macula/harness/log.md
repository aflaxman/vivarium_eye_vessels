# Running log of the measuring harness of the macula study (`octa/macula/harness/`)

Every entry carries the clock (`date -u`) read when it was written. Writer: one agent (an AI model).
A colleague who takes over reads the last entry first: it says what is done, what is running, what is next.

## 16:03 Start (3 December 2026)

Task: one command that takes a network in the exchange format and writes a table, real beside the network's,
of everything a design of this study is held to (pictures, network, flow, rules); run on sprouts 6001 as
delivered, on the probe "no drawn vessel under 15 um, no bed of the nerve fibre layer" (pictures only) and on
the bed generator of this study (`octa/macula/bed_proto_snapshot`, eye 6001). Deliver README.md, the code
with tests, start_table.md.

Done so far: reading only (SNAPSHOT.md, the bed generator's README, sections 0, 1.3, 3.4, 4, 5.3, 5.4, 6, 7
of the capillary specification, the closing section of the thin-twigs log, its verification, sections 1 and
3 (1) to (19) of the continuity model answer, the running log of the continuity verification, which has no
verdict yet at 16:02).
Running: nothing.
Next: read the code that the harness has to call (chainm.py, run_models.py, cont_measures.py, tracer.py,
spokes.py, mycount.py, treestats.py, tree_count.py, labels.py, flow_solve.py, same_tissue.py), find the
records that hold the real values, then write the glue.

## 16:10 The code to call is read; the picture path runs and gives the experiment's own record

Read: `continuity/model/code` (chainm.py, run_models.py, rbc.py, tables_m.py, quick_table.py, shares.py,
final_tables.py), `continuity/real/code` (run_measure.py, run_beads.py, pictures.py, tables.py),
`twigs/code` (spokes.py, twigs.py, labels.py, treestats.py, render_rules.py), `twigs/verify/code`
(mycount.py, measure_pictures.py, tree_count.py, tree_tables.py, network_circles.py),
`round2/judging/anatomy/code` (flow_solve.py, same_tissue.py, netlib.py, wiring.py, build_one.py),
`round3/combined/work/probe.py` (the builder's places and ways).

Decisions so far:
- A colleague's module is loaded from its own file (`mh_paths.colleague`), never through the path: the
  folders hold three `tables.py`, two `eyes.py`, three `same_tissue.py`.
- The exchange format of the networks on disk is round 2's (roles by name, role 0 = "drawn vessel", no
  `tree_segment`); the harness reads drawn pieces by the NAME of their role.
- Form VL needs no vessels and no flow. Form VLB needs every piece on its vessel between junctions
  (`rbc.arcs`), which reads the flow of the table to find the open nodes: a network without flow gets
  the vessels by topology (to be written and held against `rbc.arcs` on a network that has flow).

First run (`work/explore1.py`, sprouts 6001 as delivered, triton_3mm, form VL, seed 1): scene 27 s,
acquisition 6.7 s, measures 3 s, both counters under 1 s; 37.5 s in all, peak 1.0 GB. Every row equals the
experiment's stored record of `sprouts_6001_3`, variant VL (`continuity/model/out/models__triton_3mm.jsonl`):
cut that leaves 15 mm/mm2 0.392, rater's closed share 0.251, closed share there 0.314, links 0.386, largest
piece 0.178, beading 0.157. So the delivered network through my glue is the experiment's picture.

Running: nothing. Next: the modules (pictures, network, flow, rules, real reference), tests, the command.

## 16:29 The modules are written; the quick mode runs (37 s); the network part is held against four records

Files (all in this folder): `mh_paths.py` (where the colleagues' code and records are; loading by file),
`mh_net.py` (a network as the harness reads it; the grown eye, kept under `work/eyes`), `mh_network.py`
(slab lengths, circles, branching, labels, places, ways), `mh_pictures.py` (forms VL and VLB, probes,
the measures and both counters), `mh_flow.py` (the judge's solve in a process of its own; rows F3 to F8;
ways by the solved flow), `mh_rules.py` (two fields by a builder, the judge's `same_tissue.compare`),
`mh_real.py` -> `real_reference.json`, `mh_table.py` (the table), and the commands `measure.py`,
`rules.py`, `table.py`, `build_field.py`.

Checked so far (to be turned into tests under `tests/`):
- `real_reference.json` gives the experiments' own published numbers again from their records: ROSE-1
  0.008 / 0.089 / 0.326 / 0.312 / 0.110 / 7.6 / 0.187 / 0.197 / 0.141 / 0.042 / 10.09, OCTAGON 0.018 / 0.158 /
  0.341 / 0.311 / 0.096 / 6.5 / 0.094 / 0.181 / 0.178 / 0.055 / 10.39 (the rows of the table in their order);
  vessels that stand out 4.5 / 8.9 / 11.9 / 15.5 (Triton) and 5.3 / 10.1 / 12.4 / 13.7 (AngioVue); width
  classes on 1.2 mm 1.5 / 4.4 / 4.6 / 3.3 / 1.7; the verification's counter 12.5 and 8.2 per circle at T 0.50
  and 0.60 (Triton, mean of four circles).
- Network part on sprouts 6001 as delivered: the orientation of all 10,966 drawn pieces found without the
  node table equals the parents of the node table (5,343 arterial, 5,623 venous); the label counts equal
  the thin-twigs `labels.counts` in every shared number (11 crossings, 4.184 mm/mm2, 45 bifurcations, 15
  and 13 across 1.2 mm, 9.12 and 9.49 pathways per mm2); the circle counts equal the verification's
  `network_circles.json` (17 / 31 / 37 / 52; 5 / 10 / 19 / 26 of 15 um and more); the 25 supplying vessels
  (12 arterial), their drawn side branches and the orders they drop equal the verification's
  `tree_tables.json` vessel by vessel (which was counted on the node table of the whole eye); drawn length
  in the slab 7.85 mm/mm2, median lumen 14.45 um as the experiment's `net_calibre.json`.
- A first fault of mine, found by that comparison: with all vessels of one kind searched breadth first at
  once, two arterial trunks were pointed the wrong way (an arteriole of the design joins two drawn
  arteries and the search came up a twig from its tip); the drawn pieces are now oriented by themselves
  and the design's own arterioles afterwards.

Something the table shows that the experiments did not have: counted in the three-dimensional network
(not in the node table), a supplying arteriole of sprouts 6001 has 3.2 drawn side branches per mm but 9.1
vessels of any kind that leave it per mm (the design's arterioles and the capillaries that hang on it),
8.2 forks per 1.2 mm against Yu's "about 10 generations", and an order of 3.4 at entry when the design's
own arterioles count as the first order (Yu: 3.5 orders within 1.2 mm). Whether the abstract's generations
are forks of any kind is an assumption of mine; both counts are in the table.

Running: nothing. Next: tests, then the full runs (sprouts 6001, the probe, the bed generator's eye 6001).

## 16:34 Tests of the network part (120 of 120) and of the flow part (65 of 65) pass

- `tests/synthetic.py`: a network whose counts I worked out by hand (two trunks, seven branches, two
  capillaries, a blind arteriole, a nerve fibre capillary, one twig below the slab, one crossing);
  `tests/test_network.py` holds the network part against it and against the four records named in the
  last entry. One recount of mine before it passed: the twig that leaves the slab is a fork of the trunk
  too (the test file was wrong, not the code).
- `tests/test_flow.py`: `ways` on three small systems with known answers; `rows` on the judge's stored
  result of sprouts 6001 gives the judge's printed column; the solve run from the harness gives the stored
  result again in all 24 numbers. Ways down the solved flow of sprouts 6001: median 0.47 mm, 95th
  percentile 1.13 mm, the longest way that carries a millionth of the inflow 3.52 mm; the mean of the
  200,000 followed ways is 0.998 of the mean by the identity (sum of flow x length over inflow).

Running: nothing. Next: `tests/test_pictures.py` (the harness's pictures against the experiment's
records, form VLB with vessels from the wiring against vessels from the flow), then the three runs.

## 16:46 Tests of the picture part (40 of 40) and of the rule test (28 of 28) pass

- `tests/test_pictures.py` (Triton; 4 minutes): the probe's mask is `run_models.drawn_mask`'s (24,804
  pieces left out of sprouts 6001); form VL on the delivered network equals the experiment's record VL in
  all eleven rows to the last digit; form VLB and the probe `no_nfl+drawnlt15` under VLB on the
  experiment's network (flow in its tables) equal the records VLB and FD15_VLB to the last digit.
- Form VLB on a network WITHOUT flow: the vessels of the trains come from the wiring. Of 144,464 pieces
  every one is on a vessel by both readings; the flow cuts 52 vessels more (22,344 against 22,292), so the
  trains are another draw and the picture is another acquisition: the record lies within 3.0 SD of four
  acquisitions in every row (11 rows; the largest: closed share at 15 mm/mm2, 0.254 +- 0.014 against 0.297).
- A by-product worth keeping: the spread of a row between acquisitions of one network (form VLB, Triton,
  four seeds): rater's closed share 0.018, closed share at 15 mm/mm2 0.014, links 0.016, largest piece
  0.017, alignment 0.013, beading 0.003, tracer's free ends 0.14 per mm, cut 0.001 W, length at 0.5 W 0.1,
  floor 0.001, grain 0.003. A difference between two designs below about twice these is nothing.
- `tests/test_rules.py`: a toy builder that is a function of the tissue passes; three that are not are
  caught. The lattice that hangs on the corner of the box is NOT caught by the judge's pair of fields
  (3 mm at the fovea, 4 mm about (0.5, 0): their corners differ by 0.5 mm, a multiple of the toy's step)
  and is caught by a third field about (0.137, -0.291), which is now built by default. The prototypes of
  round 2, run from their own folders without writing there: sprouts 6001 gives 94,761 pieces of the field
  proper and none that differs, lobules 6001 gives 37 and 43 pieces without a partner (29 + 8 and 30 + 13
  by bed): both as the judge's records, count for count.
- The copy of the bed generator is `work/bed_proto/proto` (25 files, checksums as
  `../bed_proto_snapshot.md5`).

Running: nothing. Next: the queue of the start table (`work/start_queue.sh`): sprouts 6001 as delivered
(two acquisitions, flow, rule test), its probe, the bed generator's eye 6001 (built here from the copy),
its probe. About 5 minutes each. A run that is cut is taken up by starting the queue again.

## 16:46 The queue of the start table is running

Built from the copy of the bed generator: `out/nets/bed_generator_eye6001_3mm` (16 s, 0.46 GB; 155,155
pieces). It is, piece for piece, the network that its builder delivered for eye 6001
(`round3/combined/networks/eye6001_3mm_fovea`: same nodes, pieces and lumens).

Running (started 16:46, one process at a time): `work/start_queue.sh >> work/start_queue.log`:
sprouts 6001 as delivered -> `out/sprouts_6001.json`; its probe -> `out/sprouts_6001__probe.json`;
the bed generator -> `out/bed_generator_6001.json`; its probe -> `out/bed_generator_6001__probe.json`.
If it is cut: start the same line again; finished parts are skipped.
Next: README.md, then `table.py` for start_table.md, the picture test on the AngioVue, a last look at the
verification of the continuity experiment (no verdict lay there at 16:02).

## 17:02 The queue of the start table is done (four results under out/)

- `out/sprouts_6001.json` (253 s), `out/sprouts_6001__probe.json` (190 s), `out/bed_generator_6001.json`
  (279 s, with flow and rule test), `out/bed_generator_6001__probe.json` (about 185 s); each with its `.md`.
  Peak memory of a run 1.5 GB. The queue's log: `work/start_queue.log`.
- The verification of the continuity experiment finished at 16:46 (`continuity/verify/verify_answer.md`).
  Read. What it changes here is in README section 3: both changes of the instrument stand "as start values
  of a fit"; the AngioVue's CV of a look (0.60) holds on a real complex volume; Triton's 0.35 has no
  derivation (0.41 if it splits the spectrum in four, about 0.86 if it does not; to be fitted together with
  the overlap constant); a lone capillary is 22 % / 13 % dimmer against a wide vessel than E3 had fitted, so
  rows read at a fixed share of white are not to be trusted until the fit: hold designs to the rows at
  equal length of line first.
- The bed generator, eye 6001, first look (form VL; real in brackets): closed share at 15 mm/mm2 of line
  0.288 AngioVue (0.089), 0.301 Triton (0.158); the solve needs 64.0 mmHg at the arterial roots where the
  tree has 46.1 (weighted by inflow; the coordinator's 68 and 47 are its builder's over more eyes); 89 % of
  the arterial places on arteries under 15 um; rule test 95,883 pieces, none differs in three fields.

Running: nothing. Next, one process at a time: `--cv` in measure.py and the Triton rows at 0.41 and 0.86;
`start_table.py` -> start_table.md; tests (test_real, test_table, test_measure for the resume, the picture
test on the AngioVue); one plain full run for the cost; README sections 6 to 9.

## 17:18 Two sensitivities of the instrument, the start table, the tests running

- `measure.py` now takes `--cv DEVICE=VALUE` and `--overlap DEVICE=VALUE` (the two numbers that the
  verification asks to be fitted together); the default pictures are unchanged (the experiment's values).
  The quick mode's device is now the AngioVue: its CV of a look stands on a real volume, Triton's does not.
- `work/cv_queue.sh` (done 17:10): Triton at CV 0.41 and 0.86, sprouts 6001 and the bed generator, both
  forms, two acquisitions -> `out/*__triton_cv_*.json`. Form VL, sprouts: closed share at 15 mm/mm2
  0.319 -> 0.294 -> 0.187 (real 0.158), rater's share 0.231 -> 0.142 -> 0.005, beading 0.156 -> 0.167 ->
  0.251 (real 0.181), tracer's free ends 6.0 -> 7.6 -> 27.6 (real 10.4); alignment does not move (-0.16).
  At 0.41 the rows at equal length of line and the alignment stay within noise; at 0.86 they do not.
- `work/overlap_queue.sh` (done 17:18): AngioVue, form VL, overlap constant 0.24 and 0.40 beside the 0.32
  -> `out/*__angiovue_overlap_*.json`. Moved in both networks: rater's share (0.313 / 0.178 / 0.106 in
  sprouts), the cut, the length of line at 0.5 W, the floor, the tracer's free ends. Not moved: closed share
  at 15 mm/mm2, links, largest piece, alignment, beading, grain; spokes on 1.2 mm 12.5 / 12.5 / 13.0. So the
  verification's advice (hold designs to the rows at equal length of line) holds in this harness.
- `start_table.py` writes `start_table.md` from the ten results under out/ (every number read from them).
- New tests: `tests/test_table.py`, `tests/test_measure.py` (modes, resume, refusals), `tests/test_full.py`
  (the full table and its cost, against the start table's first acquisition).

Running (started 17:18, about 20 minutes, one process at a time): `tests/run_tests.sh >
tests/results/run_tests.log`. If it is cut: start it again (every test stands by itself).
Next: README sections 3 and 6 to 9 with the numbers of the tests; delete `out/nets` (the built network of
the bed generator, 9 MB, rebuilt in 16 s by build_field.py) and `work/trial`; the structured answer.

## 17:38 All tests run once (17:18 to 17:35); one check was ill-posed and is rewritten; three tests run again

- `tests/results/run_tests.log`: test_real 50 of 50, test_table 14 of 14, test_network 120 of 120, test_flow
  65 of 65, test_rules toy 10 of 10, sprouts 9 of 9, lobules 9 of 9, test_measure 19 of 19, test_full 13 of 13
  (the full table: 144 s, peak 1484 MB; its pictures, network and flow equal the start table's first
  acquisition to the last digit, after all changes to the command), test_pictures Triton 40 of 40,
  AngioVue 39 of 40.
- The one failure (AngioVue): "form VLB with the vessels from the wiring: the record lies within 4 SD of
  four acquisitions" failed for the tracer's free ends: 7.83 per mm in the experiment's record (vessels from
  the flow), 7.51 and 7.40 in the start table's two acquisitions (vessels from the wiring), where two
  pictures of one network differ by 0.5 (pooled SD of one acquisition, AngioVue, VLB). The check was mine and
  ill-posed: an SD from four values gives no 4-sigma bound (a fifth acquisition lies outside it in 3 to
  4 % of the cases; 22 rows were tested). Rewritten: t = (record - mean) / (SD sqrt(1 + 1/4)) against the
  t distribution with 3 degrees of freedom, at a level of 1 % for the eleven rows together; the four values
  and the record are now stored with the checks. Every equality with the experiment's records held on both
  devices (VL, VLB and the probe under VLB, to the last digit).
- Seen while looking at it, not followed up: on both devices the record reads a little more closed at
  equal length (0.261 against 0.249 and 0.244; 0.297 against 0.255 and 0.272) and a few tenths more free
  ends than the acquisitions with the vessels from the wiring. Each within what acquisitions differ by.
- Changed because of it: the vessels of the trains are now ALWAYS found from the wiring, whether a table
  carries a flow or not (before: from the flow when there was one), so that two designs are read alike and
  a picture does not hang on a design's own solve. `--trains-from flow` gives the experiment's reading
  (the picture test uses it to give the records again). The ten results under out/ are of networks
  without flow in their tables and are what the new default gives.

Running (started 17:38, about 12 minutes): `work/last_tests.sh > tests/results/last_tests.log`
(test_measure, test_pictures angiovue_3mm, test_pictures triton_3mm). If it is cut: start it again.
Next: the numbers of the tests and of the quick mode into README sections 6 and 7; `./py.sh start_table.py`
once more; delete out/nets, work/trial, work/trial_table.md, the exploration scripts; the structured answer.

## 17:51 Done: every test passes; start table and README final; nothing is running

- `tests/results/last_tests.log` (17:37 to 17:51): test_measure 20 of 20 (quick mode: 50 s, peak 1.1 GB),
  test_pictures AngioVue 43 of 43, Triton 43 of 43 (the experiment's records again to the last digit; a
  network with a flow in its tables is read as one without; the record beside four acquisitions with the
  wiring's vessels: no row below a probability of 0.01 / 11; smallest 0.026, the AngioVue's free ends, 7.83
  against 7.49 +- 0.07; Triton's closed share at equal length 0.297 against 0.254 +- 0.014, p 0.07).
  With `tests/results/run_tests.log`: 396 checks in eleven runs, all pass (real 50, table 14, network
  120, flow 65, rules 10 + 9 + 9, measure 20, full 13, pictures 43 + 43; the earlier log entry says "ten
  results under out/": there are twelve, four of the table, four at other CVs, four at other overlap
  constants).
- `start_table.md` written again at 17:51 by `start_table.py` (465 lines). Its sentences are now guarded:
  the script refuses to write when a sentence no longer fits the numbers (18 claims).
- Cost, measured: quick mode 50 s; the full table 144 s (2.4 minutes); --final 206 and 223 s; the rule
  test 47 to 56 s; a probe with --final 183 to 190 s; peak memory 1.5 GB.
- Deleted: `out/nets` (the built network of the bed generator; build_field.py makes it again in 16 s),
  `work/trial`, the exploration scripts, `tests/work`. Kept: the twelve results under `out/`, the judge's
  two flow results (`out/flow`), `work/eyes/eye6001.pkl` (the grown eye, for the flow solve), the copy of
  the bed generator (`work/bed_proto/proto`), the queues and their logs. The folder holds 12 MB.
- No picture was kept and none was looked at. No file outside `harness/` was written.

Left for whoever takes over: nothing of the task. Offered, not done: the fit of the overlap constant and of
Triton's CV of a look (the verification's step 2; `--overlap` and `--cv` take the result); a dozen
acquisitions of VLB with the vessels from the wiring and from the flow (does the cut of the vessels shift
the closed share on Triton?); the table on more eyes than 6001.
