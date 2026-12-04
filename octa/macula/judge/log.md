# Log of the judge of the macula study (dissolve, branches, as specified)

Folder: octa/macula/judge/. One process at a time, nice -n 15, through the harness's py.sh or my own copy.
A colleague who takes over: read the last entry; every queue is resumable (it skips what has an output file).

## 19:50 UTC start
- Read the task, the coordinator's notes of 16:43 and 18:47. Folder made: code/, work/, out/, sheets/, networks/.
- Next: read the harness (README, code, tests), then the two designs.

## 19:52 UTC set up
- Copies (nothing of a colleague is edited): judge/harness/ (the harness's code; one line changed so far: mh_paths.OCTA is
  parents[2] because the copy lies one folder deeper; its eye cache is judge/harness/work/eyes), judge/protos/spec (the snapshot,
  md5 checked), judge/protos/dissolve, judge/protos/branches (the builders' proto folders as delivered; protos/eyes is a link to
  my eye cache because dissolve's grow.CACHE is proto/../eyes).
- The queue: work/runner.sh runs work/queue/NNN_*.sh in order, one at a time, log in work/queue/log/, done markers in
  work/queue/done/. Started 19:5x as a background task (2 h limit; start it again with "bash work/runner.sh" if it is gone).
  Jobs 010 grow six eyes (6001-6004, 6103, 6104), 020 build eye 6001 x3, 030 measure eye 6001 x3 (--final, both devices,
  VL+VLB, pictures kept), 040 build the other five eyes x3, 050 measure them (both devices, VL, one acquisition).
- Next while it runs: read designs and harness code; write my own checks of three harness rows.

## 20:01 UTC first results, own code written
- Eyes grown (6 x 11 s). My builds of eye 6001 by both prototypes are the delivered networks byte for byte (nodes, segments, layers).
- out/spec_6001.{json,md}: my copy of the harness gives the harness maker's start line for the bed generator again
  (closed share 0.288, links 0.384, spokes 2.5/2.5/7/14, F7 64.0 against 46.1).
- Written: code/build_any.py (builder with --halo, --flow), code/compare_fields.py (same_tissue.compare + bytes),
  code/own_rows.py (my own network counts, flow rows, closed share), code/own_checks.py (driver).
- Harness copy, second change: measure.py keeps the flow file (out/flow/NAME__flow.npz) for my own rows.
- Seen while reading the judge's flow_solve.py: a "capillary" of rows F3 to F6 is any vessel between junctions under 10 um
  that is not role index 0, so thin stems (dissolve) and thin branches (branches) are counted as capillaries of bed 1.
  own_rows.flow gives the rows both ways.
- Queue now: 030 measure 6001 (running), 035 own checks, 040 build others, 045/046 rules, 050 measure others.

## 20:21 UTC eye 6001 measured; own checks; rules of eye 6001; fundus of eye 6001
- out/{spec,dissolve,branches}_6001.{json,md} (--final, both devices, VL and VLB, network, flow). The builders' tables
  of eye 6001 are reproduced to the last digit (their networks are mine byte for byte, eyes 6001 to 6004, both designs).
- out/own_checks.json (code/own_rows.py): my own network counts equal the harness's (kept length, crossings, circles,
  lengths by lumen, capillaries, places: 4 digits); my own solve gives the judge's pressures (difference under 1e-6
  mmHg) and F7; my own chains give its F3 to F6 by its rule. FAULT OF THE FLOW ROWS FOR THESE DESIGNS: the judge's
  rule "capillary = under 10 um and not role index 0" counts 44 vessels of stems (1.5 mm, 11.2 mm/s) as capillaries
  of the superficial bed in dissolve 6001: F4 superficial 1.59 by the harness, 1.28 without them (as specified 1.35);
  F3 1.20 -> 1.12 mm/s; F6 1.12 -> 1.16. Branches: 2 vessels, nothing changes.
- The closed share at equal length is steep: read at the harness's cut itself instead of between the tabulated cuts
  it moves by up to 0.06 in one acquisition (dissolve 6001: AngioVue 0.193 -> 0.252, Triton 0.228 -> 0.172). My code
  gives the harness's tabulated value to 4 digits. The rater's share moves by a quarter with the kind of enlargement.
- out/rules_6001.json: all three builders: same bytes from two fresh processes with other hash seeds; no differing
  piece in 3 mm at the fovea / 4 mm about (0.5, 0) / 3 mm about (0.137, -0.291), field proper and field and margin;
  built with flow=True: same pieces and lumens. Smaller halo: 0.5 mm leaves the field proper as it is and changes
  28 to 108 pieces of the margin (all three; deep bed and nerve fibre bed); 0.25 mm changes 700 to 1200 pieces of the
  margin and, for branches only, 15 pieces and 9 lumens of the field proper.
- out/fundus.json: eye 6001: all 26,016 rows of 23.5 um and more are in both plans bit for bit and in the written
  networks over their whole length; no own piece of 23.5 um or more (dissolve 23.08, branches 17.99);
  sheets/fundus_scale_eye6001.png: 0 pixels differ at fundus scale. Branches: a kept row within 1.5 mm of the fovea
  carries 1.43 times its flow of the node table (median; 0.62 to 2.52).
- Queue: 046 concentric (running), 047 instrument (straight lumens under the chain), 048 sheet, 050 the other five
  eyes, 052 probe no_nfl, 053 overlap 0.24 / 0.40, 054 own rows and fundus for all eyes, 055 rules on eye 6103,
  056 lattice and reach of branches, 057 crossings within a kind and stems, 058 probes without the designs' own pieces.
- code/summary.py (plain python3) makes out/summary.md from whatever is measured; code/peek.py prints rows side by side.

## 20:26 UTC concentric fields, instrument, sheet
- out/rules_6001.json: 3 mm at the fovea and 3 mm about (0.137, -0.291) inside 6 mm at the fovea: no differing piece,
  field proper and field and margin, both candidates (6 mm: 40 s and 0.64 GB dissolve). The fundus rows are whole in
  the 6 mm fields too (out/fundus.json, "network dissolve_D", "network branches_D"). Test networks deleted.
- out/instrument_synth.json (code/instrument.py; work/synth/): the chain in form VL on the thin-twigs verification's
  synthetic scenes (4 scenes, 32 crossings per lumen). Lumen 10 / 12 / 15 / 20 / 25 / 30 / 40 um -> brightness over
  the plateau 0.42 / 0.50 / 0.58 / 0.70 / 0.78 / 0.87 / 0.96 (AngioVue), 0.46 / 0.53 / 0.61 / 0.74 / 0.82 / 0.89 / 0.97
  (Triton); apparent width 18.3 / 20.1 / 20.9 / 23.7 / 26.8 / 30.5 / 39.5 and 17.3 / 18.7 / 19.6 / 22.4 / 26.2 / 29.6 /
  38.4 um; stands out 0.28 / 0.78 / 0.97 / 1 ... and 0.34 / 0.81 / 1 ... The bed there: 0.33 to 0.34 V, 17 um.
- out/widths_real.json: real crossings by class of apparent width from the records (no picture opened): on the 1.2 mm
  circle of ROSE-1 training those that stand out and look 22 to 26 um wide are 3.2 per picture at 0.82 V, 26 to 30 um
  5.0 at 0.87 V; OCTAGON 4.2 at 0.75 V and 4.5 at 0.85 V. So at equal apparent width the chain's vessels are 0.05 to
  0.12 V dimmer than real ones on the AngioVue and about right on Triton.
- sheets/look_eye6001_triton_both.png (+ _triton.png, _triton_middle.png, look_big_*.png): two real OCTAGON eyes
  beside eye 6001 as specified, dissolve, branches (Triton preset, VL). Looked at by me (an AI vision model).
- Running: 050 (the other five eyes, about 1.5 min per network). Then 052 to 058.

## 21:00 UTC six eyes measured (6001-6004, 6103, 6104), three networks each
- out/<design>_<seed>.json (18), out/summary.md and out/summary.json (python3 code/summary.py), out/own_checks.json (18:
  my network counts equal the harness's in every network, my solve the judge's), out/fundus.json (plans and networks
  of all six eyes: every row of 23.5 um and more kept, covered, no own piece of that calibre), out/widths_rendered*.json,
  out/counterfactual.json (python3 code/counterfactual.py).
- In short (six eyes, AngioVue VL; real / as specified / dissolve / branches): closed share at equal length
  0.089 / 0.295 / 0.196 / 0.241; links 0.312 / 0.429 / 0.332 / 0.413; largest piece 0.110 / 0.170 / 0.102 / 0.226;
  alignment 0.187 / -0.173 / +0.042 / -0.210; spokes on 1.2 mm 4.0 / 11.7 / 7.7 / 6.9; stand out on 1.2 mm
  13.7 / 23.2 / 21.6 / 20.2; line at 0.5 W 7.6 / 7.8 / 5.5 / 7.7; labelled length 4.4 or 2.8 / 4.04 / 2.79 / 3.34;
  crossings 17.2 / 20.0 / 6.5 / 10.5; needed less available 24.8 / 17.5 / 5.9 mmHg; F6 0.64 / 1.14 / 0.82;
  capillaries of the slab 32.7 / 31.9 / 33.8 (branches above as specified in 5 of 6 eyes, dissolve in none).
- Running: 055 rules on eye 6103; then 056 lattice and reach, 057 crossings within a kind and stems, 061 probes without
  the designs' own pieces, 062 probe no_nfl, 063 overlap 0.24 / 0.40 (all eye 6001, AngioVue).
- Next: write judge_answer.md (the table is out/summary.md; extra tables by python3 code/tables_extra.py).
- 21:49 UTC: queue 064 to 067 done (plain beds on two eyes, rule test of eye 6101, quick tests of the harness copy, network part of eye 6101). Added 068: dissolve with only the lower drive of the superficial bed, two eyes, network and flow.
- 21:56 UTC: 068 done (the lower drive alone holds the length; the entries alone win the pressure and make the loops). Networks of eyes 6002 to 6104 and 6101, the plain and drive builds, their flow files and the eye caches but 6001 deleted (329 MB -> 65 MB). Added 069: the three fields of eye 6101 for dissolve.
- 21:59 UTC: 069 done (dissolve, eye 6101, three fields: 0 differing pieces in field proper and in field and margin; branches 4 pieces of the nerve fibre bed in a margin, as specified 0). judge_answer.md assembled from work/answer/part_0..6.md with out/summary.md and out/tables_extra.md (code/assemble_answer.py). Queue stopped; nothing of mine is running.
- 22:00 UTC: judge_answer.md delivered (1264 lines); the folder holds 65 MB (eye 6001's three networks, the records, the sheets, the code).
