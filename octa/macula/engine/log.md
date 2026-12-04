# Log of the engine study (octa/macula/engine)

Clock is UTC (date -u), 3 December.

## 19:47 start
- Folder made. Notes of the coordinator read (1643, 1847). Nothing running.
- Next: read docs/model.md, docs/validation.md, plexus.py, geometry.py, the harness README, the tree counters;
  copy the package source to engine/src; measure the eyes 6001 to 6008 as they are (step 1).

## 19:55 step 1 done: the eyes as they are, by my copy
- Read: docs/model.md (all), docs/validation.md (3.1 to 3.5), plexus.py (parameters, template, tissue, trees,
  remodelling, plasticity, competence, step, finish), geometry.py (parameters), the verification's tree_count.py
  and tree_tables.py, the harness README, the bed generator's README and grow.py.
- engine/src is a copy of wt/engine_pin/src (no change yet). py.sh puts it first on the path.
- code/macstats.py (the numbers near the macula; circles by the verification's own crossings(), supplying vessels
  as its block E), code/scan.py (grow the eyes of a variant, measure, work/scan/NAME.json; resumable; several
  variants in one process), code/mkvar.py (writes variants/NAME.json).
- base (unchanged copy), eyes 6001 to 6008: supplying vessels 23.4, side branches 2.86 per mm, orders dropped
  1.12, rows on 0.6/0.8/1.0/1.2 mm 15.4/31.5/37.5/48.0: the verified numbers. 10 to 15 s per eye now.
- Reading of the engine (why the macula is a sunburst), to be tested: flows of macular twigs (0.1 to 2 mm2) lie far
  below q0 = 6.93, so the adaptation to flow gives no advantage to joining a trunk there: the tree is a tree of
  shortest ways; the foveal template (foveal_gain 0.45: radial edge x 0.64, edge round the fovea x 1.57) makes
  the radial way cheaper still; the core consolidates early (plastic_age_macula 1.3 mm).
- RUNNING (started 19:55, one process, about 1.5 min per variant): code/scan.py on fg0, fgneg, pam4, fg0_pam4, q0_3
  -> work/scan_queue1.log, work/scan/NAME.json.
- Next: a table of the variants (code/tab.py); code variants in the copy with new parameters whose defaults leave
  the engine as it is.

## 20:05 first parameter scan done; code changes made; second scan running
- work/scan/{fg0,fgneg,pam4,fg0_pam4,q0_3}.json (eight eyes each). In short (base -> variant): straight rows aimed
  at the fovea on the 1.2 mm circle 14.9 -> fg0 8.5, fgneg 2.8, fg0_pam4 6.6, pam4 13.6, q0_3 14.1; rows across
  1.2 mm 48.0 -> 42.9, 38.4, 39.1, 47.4, 46.6; supplying vessels 23.4 -> 22.0, 18.5, 19.2, 22.4, 24.4; side
  branches per mm 2.86 -> 3.06, 3.28, 3.47, 3.00, 3.05; orders dropped stay 1.0 to 1.1. So: the foveal template
  makes the straight spokes; no parameter of the package makes branching.
- CODE in the copy (code/patch_engine.py applied once to engine/src/.../plexus.py; new parameters at the end of
  PARAMS, all off by default): fine_gain, fine_q, fine_power, fine_reach, fine_during (capillary-level channels
  round the fovea conduct worse, so flow gathers into trunks at the scale of fine_q); refine_rounds, refine_below,
  refine_template, refine_carry (a closing stage in which only channels below refine_below round the fovea select
  again: the middle way); template_thin, template_q (channels below template_q feel a share of the foveal
  template, wider ones all of it).
- CHECK: with the defaults the patched copy grows eyes 6001 and 6003 equal to the pinned engine to the last bit
  (state and node table; code/same_as_pinned.py).
- RUNNING (started 20:05): code/scan.py on tthin0, tthinneg, fine3, fine3_tthinneg, ref40_fine3, ref40_fine3_tneg
  -> work/scan_queue2.log.

## 20:19 second scan done; a fault of a first form of the closing stage found by looking; third scan running
- work/scan/{tthin0,tthinneg,fine3,fine3_tthinneg,ref40_fine3}.json and old_ref40_fine3_allturned.json.
- Numbers (base -> variant; eight eyes): rows across 1.2 mm 48.0 -> tthinneg 34.0, fine3 44.9, fine3_tthinneg 32.6,
  ref40_fine3 40.0, the first closing stage with the template turned for ALL channels 27.2; supplying vessels 23.4
  -> 19.2, 23.5, 18.0, 19.0, 13.9; side branches per mm 2.86 -> 4.14, 3.31, 4.74, 4.05, 5.25; straight rows aimed at
  the fovea on 1.2 mm 14.9 -> 5.4, 15.4, 4.9, 11.9, 4.2.
- FAULT of that first closing stage (old_ref40_fine3_allturned), seen on a drawing of the node table of eye 6001
  (sheets/eye6001_base_tthinneg_ref.png; my reading as an AI vision model, nobody else saw it): wide vessels run
  ROUND the fovea at 0.5 to 0.6 mm (a ring artery of about 30 um, a vein of 35 um along the zone). The counts on
  circles reward exactly that (a ring crosses no circle). So: (1) the stage now turns the template only for thin
  channels, by flow (refine_template acts as template_thin does; the code was changed, defaults still give the
  pinned eye: checked again on 6001); (2) new rows in code/macstats.py: length of rows of 20 / 25 um and more
  that run round the fovea (more than 60 degrees off the radius) within 0.8 mm and at 0.8 to 1.5 mm, and rows
  across the 0.45 mm circle. Counts on circles are not read without these.
- code/scan.py now keeps the node tables (work/nodes/NAME/eye<seed>.pkl), so a new row is measured without growing.
- RUNNING (started 20:19, about 2.5 min per variant): code/scan.py --force on base, ref40_f3_tm1, tthinneg,
  fine3_tthinneg, ref40_f3_t0, fgneg, fine3_tthin0 -> work/scan_queue3.log.
- Next: choose two or three variants; reports (seeds 101 to 108) of base and of them; then the OCTA step.

## 20:32 third scan done; report of the unchanged engine running
- work/scan/{base,ref40_f3_tm1,tthinneg,fine3_tthinneg,ref40_f3_t0,fgneg,fine3_tthin0}.json, all with the new
  rows (vessels round the fovea, the 0.45 mm circle).
- fgneg (the package's own parameter, whole template turned) is OUT: a third of its length of 20 um and more at
  0.8 to 1.5 mm runs round the fovea (4.65 of 14.2 mm per eye; base 1.36 of 12.9): rings of wide vessel.
- tthinneg (thin channels alone turned, while the eye develops): rows across 1.2 mm 34.0, supplying 19.2, side
  branches 4.14 per mm, straight rows aimed at the fovea 5.4, crossings at the 15 um cut 21.0 (kept), rows of
  25 um and more on 0.45 mm 0.4 (base 0.8).
- fine3_tthinneg: 32.6, 18.0, 4.74, 4.9, crossings 14.2, kept length 3.38 (base 4.13).
- ref40_f3_tm1 (closing stage only, thin template turned by flow, fine law gain 3): 27.2, 17.2, 5.58, 7.0; but
  crossings 4.9 (real 17.2 +- 8.4) and wide vessel nearer the fovea (rows of 25 um and more on 0.45 mm 1.1; 2.6 mm
  of 20 um and more within 0.8 mm, base 1.4). The stage converges: 730 to 870 channels move in the first round,
  none in the fortieth.
- Why the crossings go: the thin channels select again when the other system's vessels exist, so the touch
  penalty keeps them away; while the eye developed they had settled before those were vessels. New parameter
  refine_touch (share of beta_touch in the stage; default 1, so the defaults are still the package: to be
  checked again before the next scan).
- Written, not yet run: variants ref40_f3_tm1_nt, ref40_f15_tm1_nt, tthinneg_f15, h_mac14, geo_slack, wave0;
  code/pins.py (the two pinned eyes under a variant), code/report_diff.py (two reports side by side),
  code/kept_courses.py (do vessels of 0.485 mm2 and more keep course and lumen), code/keep_eye.py,
  code/build_field.py, code/octa_step.sh (the OCTA step with the harness).
- RUNNING (started 20:31): ./py.sh -m vivarium_eye_vessels.vnv.report variants/specs/base.yaml --output-dir
  work/reports/base -> work/report_base.log.
- Next, one after the other: same_as_pinned 6001; scan of the six variants above; choose two or three; their
  reports; pins; kept_courses; the OCTA step.

## 20:43 report of the unchanged engine done; fourth scan running; a chain is queued behind it
- work/reports/base (seeds 101 to 108, 6.5 minutes): 17 of 49 anatomical quantities beyond one tolerance, 4 beyond
  two; 0 of 31 image statistics with a mean outside the real range: the numbers of docs/validation.md 3.5.
- defaults checked again after the last code change (refine_touch): eye 6001 equal to the pinned engine's.
- ref40_f3_tm1_nt (closing stage, no touch penalty in the stage): crossings at the 15 um cut 12.1 (with the
  penalty 4.9; base 20.8; real 17.2 +- 8.4), rows of 25 um and more on 0.45 mm 0.8 as base (with the penalty
  1.1); the rest as ref40_f3_tm1 (rows across 1.2 mm 27.2, supplying 17.9, side branches 5.28 per mm).
- RUNNING: work/scan_queue4.log (ref40_f15_tm1_nt, tthinneg_f15, geo_slack, h_mac14, wave0), then by itself
  (work/chain1.sh, one process at a time): scan of tthinneg_ref40 (work/scan_queue5.log), report of
  ref40_f3_tm1_nt, report of tthinneg (work/reports/NAME, work/report_NAME.log; work/chain1.log says when).
- Next: a third report if a variant earns it; code/pins.py; code/kept_courses.py; code/render_diff.py;
  code/report_diff.py; code/octa_step.sh "6001 6002" base and the best one or two.

## 20:47 the chain was changed before it had started anything (work/chain1.sh stopped, work/chain2.sh runs)
- Reason: ref40_f15_tm1_nt (closing stage with half the gain of the fine law) does what gain 3 does (rows across
  1.2 mm 28.1, supplying 17.8, side branches 5.25 per mm) and keeps the labels better (crossings 14.9, kept length
  3.47 mm/mm2); tthinneg_f15 (while the eye develops) has supplying 17.6, branches 4.64, crossings 16.0, no row of
  25 um and more on the 0.45 mm circle.
- work/chain2.sh, one process at a time, after work/scan_queue4.log has ended (geo_slack, h_mac14, wave0 left):
  report ref40_f15_tm1_nt; report tthinneg_f15; scan ref40_f0_tm1_nt and tthinneg_ref40 (work/scan_queue5.log);
  report tthinneg. work/chain2.log says when each has ended.

## 20:59 fourth scan done; first variant report done; chain2 goes on
- work/scan/{ref40_f3_tm1_nt,ref40_f15_tm1_nt,tthinneg_f15,geo_slack,h_mac14,wave0}.json. Probes: h_mac14 (less
  demand) 7.1 mm2 across 1.2 mm instead of 9.9, supplying 17.6, branches 2.5 per mm: fewer and thinner, not
  gathered; wave0: 201 days of development, counts as base; geo_slack (geometry only): thin rows 0.5 to 1.0 um
  rms more crooked, trees the same.
- work/reports/ref40_f15_tm1_nt (4.5 minutes): 15 of 49 beyond one tolerance (base 17), 3 beyond two (base 4);
  the mean of junctions per DFD moves from 4.21 to 4.30, 0.003 beyond the real range (3.00 to 4.295), so 1 of
  31 statistics has its mean outside (base 0). Largest shift: vessels over 40 um come 0.038 DFD nearer the
  fovea (0.90 tolerances; from +0.50 to -0.40 of the target). work/report_diff__ref40_f15_tm1_nt.md
  (code/report_diff.py work/reports/base work/reports/ref40_f15_tm1_nt).
- parts/01_what_sets.md: section 1 of the answer, written (the answer is put together from parts/ at the end).
- variants/engine_study.patch: diff -u of the pinned plexus.py against the copy (to be written again if the
  copy changes; code/patch_engine.py is the first form of the changes and is superseded by it).
- code/macstats.py has two more rows (rows of 20 um and more on circles: share within 20 degrees of the radius,
  share straight); the kept scans do not have them yet: measure again with code/scan.py --force (node tables
  are kept, nothing is grown).
- RUNNING: work/chain2.sh (report tthinneg_f15, then scan ref40_f0_tm1_nt and tthinneg_ref40, then report
  tthinneg).
- Next: report_diff of the two other reports; render_diff; kept_courses; pins; time_stage; drawings; OCTA step.

## 21:06 second variant report done; chain3 queued behind chain2
- work/reports/tthinneg_f15 (the change while the eye develops): 19 of 49 beyond one tolerance (base 17), 4
  beyond two; the mean distance from the fovea to the nearest wide vessel of a drawing goes from 0.473 to 0.581
  DFD, outside the real range (0.277 to 0.536); vessels over 60 um 0.481 -> 0.538 DFD (target 0.346 +- 0.066).
  work/report_diff__tthinneg_f15.md.
- code/render_diff.py (drawings of the two reports, with a tolerance of 2 px because the labeller's hand is drawn
  again when the list of vessels changes): closing stage ref40_f15_tm1_nt: 49 % of the vessel pixels within
  1.5 mm of the fovea and 29 % at 1.5 to 2.4 mm have no partner, 3.9 % at 2.4 to 4 mm, 1.5 % beyond 4 mm (the
  floor of the measure); tthinneg_f15: 126 %, 85 %, 35 %, 32 %: another eye everywhere.
  work/render_diff__NAME.json.
- The labellers of the 15 frames show a vessel half the time at 19.4 to 26.8 um (d50 of hrf_frames.json), so a
  stage that moves channels below 0.485 mm2 (23.5 um) moves vessels that six of them draw. New variant
  ref40_f15_tm1_nt_b03: refine_below 0.3 mm2 (18 um).
- RUNNING: work/chain2.sh (scan 5, then report tthinneg); then by itself work/chain3.sh: scan of
  ref40_f15_tm1_nt_b03; all finalists measured again with the new rows (work/scan_remeasure.log); kept_courses
  (work/kept_courses__NAME.md); pins (work/pins.log, work/pins.json); time_stage (work/time_stage.log); drawings
  (sheets/eye600[12]_finalists.png); the OCTA step for base, ref40_f15_tm1_nt, tthinneg_f15 on eyes 6001 and
  6002 (work/octa_step.log, work/harness_out/). work/chain3.log says when each has ended.
- Next: read the results, write parts/02 to 06, put engine_answer.md together.

## 21:16 the closing stage does NOT hold every vessel a photograph shows; a stricter form is added (chain4 queued)
- third report done (work/reports/tthinneg; work/report_diff__tthinneg.md): 18 of 49 beyond one tolerance, 5
  beyond two (unbranched runs pass the second tolerance: -1.84 -> -2.02); junctions per DFD 4.21 -> 4.37, mean
  outside the real range; drawings differ in 35 to 37 % of their vessel pixels beyond 2.4 mm (another eye).
- scan 5: ref40_f0_tm1_nt (stage without the fine law): supplying 12.9 but 3.3 of 13.3 mm of rows of 20 um and
  more at 0.8 to 1.5 mm run round the fovea (base 1.4 of 12.9): out. tthinneg_ref40 (both rules): rows across
  1.2 mm 30.0, supplying 16.6, branches 5.66 per mm.
- code/kept_courses.py (work/kept_courses__NAME.md), channels of 0.485 mm2 and more of the unchanged eye, eight
  eyes: under ref40_f15_tm1_nt 86 % keep their channel within 1.5 mm of the fovea and 87 % at 1.5 to 2.4 mm, 73
  and 72 % are still 0.485 mm2 and more; at 2.4 to 4 mm 99.6 % and 95 %; beyond 4 mm all, with 95 % of the
  lumens identical. So the stage as built moves one in seven of the vessels a photograph shows near the fovea:
  a channel is held only while it carries 0.485 mm2, and one that loses its blood to a neighbour moves.
  refine_below 0.3 does not change that (87 and 88 %).
- CODE: new parameter refine_hold (default 0: as before; 1: what carries refine_below when the stage begins is
  held throughout). plexus.py was replaced in one step (os.replace) while chain3 ran; chain4 checks the defaults
  again first (work/same_as_pinned_last.log). variants/engine_study.patch has to be written again at the end.
- RUNNING: work/chain3.sh (pins, timing, drawings, OCTA step); then by itself work/chain4.sh: scan of
  ref40_f15_tm1_nt_hold and ..._hold_b03, kept_courses, report of ..._hold, OCTA step of ..._hold, pins of
  ..._hold. work/chain4.log.

## 21:45 chain3 done (pins, timing, drawings, the OCTA step); chain4 running; parts 1 to 6 of the answer drafted
- work/pins.json: the unchanged copy gives both pinned eyes of the tests to the last digit; under
  ref40_f15_tm1_nt and under tthinneg_f15 both change (steps and the flow at the root stay).
- work/time_stage.log: the closing stage adds 1.2 processor seconds per eye (7.75 against 6.53).
- sheets/eye6001_finalists.png, sheets/eye6002_finalists.png (base, ref40_f15_tm1_nt, tthinneg_f15,
  tthinneg_ref40). My reading (an AI vision model): the sunburst is gone in all three; trunks carry short
  branches; in eye 6001 a vein of about 25 um runs along the upper rim of the zone under the closing stage; the
  rules while developing lay arcs round the fovea at 0.7 to 1 mm.
- OCTA step (work/harness_out/NAME_SEED.{json,md}; tables/octa_two_eyes.md by code/octa_table.py): bright lines
  at 0.50 of the plateau on the 1.2 mm circle 45 (unchanged) -> 24 (closing stage) and 26 (rules while
  developing), real 20.0; spokes 12.5 -> 4.5 and 5.5, real 4.0; closed share at equal length 0.285 -> 0.268 and
  0.236, real 0.089: not mended; alignment unchanged. One crossing with lumens that overlap in depth in eye
  6002 under the closing stage. The networks (work/nets, 9 MB each) are kept until the answer is written.
- code/kept_courses_state.py (exact, from the trees of the two kept eyes): under ref40_f15_tm1_nt 89 % of the
  channels of 0.485 mm2 within 2.4 mm keep their parent, all beyond; under tthinneg_f15 55 %, and 71 % beyond
  4 mm. The node-table reading of eight eyes (code/kept_courses.py) is a lower bound (the geometry moves the
  feet of side branches): it also reads 91 to 95 % for the hold variant, which holds every such channel by
  construction; to be checked on states when chain4 has kept its eyes.
- work/scan/ref40_f15_tm1_nt_hold.json, ..._hold_b03.json: the strict stage loses nothing at the macula (rows
  across 1.2 mm 28.5 and 30.4, supplying 17.8 and 18.9, branches 5.02 and 4.75 per mm).
- parts/01 to 06 of the answer are written with places for the hold variant; tables/ are generated by
  code/answer_tables.py and code/octa_table.py.
- RUNNING: work/chain4.sh (report of ref40_f15_tm1_nt_hold, then its OCTA step on eyes 6001 and 6002, then its
  pins), then work/chain5.sh (scan of ..._hold_tq25).
- Next: fill the places, write parts/00_short.md, assemble engine_answer.md (code/assemble.py), write the patch
  again, delete work/nets and the kept eyes of rejected variants, last log entry, the structured answer.

## 21:56 all computations done; the answer is written (engine_answer.md)
- chain4 and chain5 ended: work/reports/ref40_f15_tm1_nt_hold (16 of 49 beyond one tolerance, 3 beyond two, no
  statistic with its mean outside the real range; work/report_diff__ref40_f15_tm1_nt_hold.md); its OCTA step on
  eyes 6001 and 6002 (work/harness_out/ref40_f15_tm1_nt_hold_600[12].*); its pins (work/pins.json); scans of
  ref40_f15_tm1_nt_hold, ..._hold_b03, ..._hold_tq25; defaults checked once more after the last code change
  (work/same_as_pinned_last.log: equal).
- code/kept_courses_state.py on eyes 6001 and 6002: with refine_hold 1 every channel of 0.485 mm2 keeps its parent
  (9,307 of 9,307); a quarter of them within 2.4 mm fall below 0.485 mm2 all the same (flows change), which is
  why the drawings of the macula still differ (46 % and 27 % of the vessel pixels within 1.5 and 2.4 mm).
- OCTA step with the hold: bright lines at 0.50 on 1.2 mm 45 -> 28 (real 20.0), spokes 12.5 -> 5.5 (real 4.0),
  closed share at equal length 0.285 -> 0.314 (real 0.089): not mended; no crossing with overlapping lumens.
- variants/engine_study.patch written again from the final copy (230 lines added, 22 removed; applied to the
  pinned plexus.py it gives the copy's: checked with patch and cmp).
- The answer: engine_answer.md, put together by code/assemble.py work/fill.json from parts/ and tables/; read
  once from top to bottom and corrected in parts/. tables/all_rows_*.md hold every row of every variant.
- Deleted after measuring (inside engine/work only): work/nets (the eight networks of the OCTA step), the node
  tables of the variants that are not base, ref40_f15_tm1_nt, ref40_f15_tm1_nt_hold, tthinneg, tthinneg_f15, and
  the growth states of ref40_f15_tm1_nt and tthinneg_f15. work/ is 343 MB.
- Nothing is running. No new note of the coordinator (1643 and 1847 are the only ones).
- Not done, for whoever takes over: a drawing and an OCTA picture of the hold variant looked at; the thirty
  seeds; more than two eyes and more than one acquisition in the OCTA step; a fit of fine_gain, fine_q, the
  reach and template_q to picture rows; black and isort on the copy.

## 21:57 a caution about the queues of this study (nothing was harmed)
- My chains waited for one another by NAME (pgrep -f "work/chainN.sh") and the first one was stopped by name
  (pkill -f work/chain1.sh, about 20:47). Another agent has scripts of the same names
  (review_instrument_core/specification/work/chain1.sh and chain2.sh). Checked, reading only: theirs were
  written at 21:33 and 21:39, after my stop and after my waits for those names had ended, so no process of
  theirs was stopped or waited for. Whoever queues here again: wait and stop by process number, not by name.
- State at the end: nothing of this study is running; engine_answer.md (728 lines) is the deliverable.
