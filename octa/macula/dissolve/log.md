# Log of the design "dissolve" (macula study)

One agent (an AI model). Times are UTC by the clock of the machine (date -u), 3 December 2026.
Folder: octa/macula/dissolve/. Nothing outside it is written.

## 17:58 start
- Read the task, the coordinator's note of 16:43, SNAPSHOT.md, the harness README.
- Copied the bed generator (octa/macula/bed_proto_snapshot, 25 Python files) to proto/; its README is
  proto/README_bed_generator.txt; checksums of the copy as taken: work/md5_start.txt (equal to
  bed_proto_snapshot.md5).
- Next: read field.py (drawn_pieces), wire.py, assemble.py, beds.py; read the thin-twigs log and the
  two verifications; then round 1.

## 18:10 the design as a layer, first build
- Read field.py, plan.py, assemble.py, wire.py of the generator, the harness's mh_net.py and the judge's
  flow_solve.py. The generator takes everything it knows of the trees from plan.eye_plan(seed): so the design
  is a function of the eye that makes a second table (the "drawn table") from the node table, and the
  generator is given that table in the place of the node table. proto/dissolve.py (new), one line in
  plan.py, the role of the stems in assemble.py. field.py is not touched.
- Node table of eye 6001: 61,108 rows, segments 44 um (32 to 112), flows in steps of one tissue site
  (0.0346 mm2); lumen against flow is not Murray's cube in the thin range (15 um at 0.205, 20 um at 0.37,
  23.5 um at 0.50: about flow ** 0.5), so the lumen of a stem is read from the eye's own law of lumen against
  flow, with the cube law below the thinnest row.
- work/planstats.py (the drawn table alone, 0.6 s per eye): at a cut of 20 um, 1.2 mm2 of tissue handed over
  per mm, half of the blood left at the tip: 7.3 arterial and 7.1 venous stems per mm2 in the ring, 87 um long
  (90th percentile 140), 1.34 mm/mm2 of stem where the node table has 5.6 mm/mm2 under 20 um.
- First field built (12 s, 0.43 GB). Running: work/q1.sh (round 1: cuts 15, 20, 23.5; 0.6 against 1.2 per mm;
  tip share 0.2 against 0.5; the identity as a check of my copy), each: build, harness --quick, harness
  network and flow. Results under work/out/. Log: work/q1.log.
- The harness writes its own cache of grown eyes (harness/work/eyes) when it solves flow for an eye it has
  not seen; that is its doing, not a file of mine. My results go to work/out (--out).

## 18:21 round 1 measured (eye 6001, 3 mm; harness --quick, one acquisition; network and flow)
work/q1.log, work/out/r1_*.json; my reading aid work/rows.py prints chosen rows side by side.
Stems: 1.2 mm2 handed over per mm, half of the blood left at the tip, unless said. Real / identity (cut 1 um:
the bed generator as specified; it gives the harness's start line again) / cut 15 / cut 20 / cut 23.5 /
cut 23.5 with 0.6 per mm / cut 23.5 with tip share 0.2:
- closed share at 15 mm/mm2: 0.089 / 0.260 / 0.264 / 0.148 / 0.155 / 0.214 / 0.189
- links at 14 mm/mm2: 0.312 / 0.376 / 0.371 / 0.294 / 0.283 / 0.345 / 0.297
- alignment: 0.187 / -0.212 / -0.173 / +0.116 / -0.084 / -0.135 / -0.137
- spokes on 0.6 / 0.8 / 1.0 / 1.2 mm: 0.8 1.7 2.7 4.0 / 3 2 6 14 / 2 6 6 14 / 1 2 8 11 / 1 2 5 7 / 2 2 7 8 / 1 2 5 9
- bright lines at 0.60 of the plateau: 5.6 10.4 12.7 14.9 / 6 13 17 27 / 4 8 17 23 / 2 8 13 22 / 3 6 12 18 / 3 8 15 23 / 3 6 10 22
- kept length, crossings: 4.4, 17.2 / 4.18, 11 / 4.18, 11 / 2.88, 4 / 2.64, 1 / 3.15, 7 / 2.65, 2
- capillaries of the three beds in the slab: - / 39.6 / 40.1 / 41.6 / 42.2 / 42.1 / 41.8 (the bed fills what the thin vessels leave: to be taken back)
- speed near the fovea (mean): 1.0 to 1.6 / 0.88 / 1.23 / 1.46 / 1.73 / 1.48 / 1.78
- pressure needed at the arterial roots (the tree has): - / 64 (46) / 76 (48.5) / 74 (49) / 83 (49) / 72 (49) / 87 (49)
- way of the blood, median mm: - / 0.49 / 0.71 / 0.85 / 0.95 / 1.04 / 0.96
What this says. (1) A cut of 15 um changes nothing in the picture rows: the picture is closed by the vessels
of 15 to 20 um as much as by the thinner ones. A cut of 20 um halves the excess of the closed share, brings
the links to the real value and turns the alignment positive. (2) Longer stems (0.6 per mm, or a thin tail)
close the picture again: short is right for the picture. (3) Labels: at 20 um 2.9 mm/mm2 and 4 crossings.
(4) Flow: with stems solved as part of the bed (their role index is not 0), the solve needs 74 mmHg where the
tree has 49 (identity: 64 against 46); the ratio of what the solve needs between artery and vein to what the
trees leave is 2.0 in both. work/pressure_parts.py and work/funnel.py on the cut of 20 um: capillaries use 62 %
of the pressure, the stems 15 %, the vessels between beds 20 %; 71 % of it is used in the 16 % of the length
in which red cells run faster than 2 mm/s (47 % in 4 % faster than 4 mm/s): few vessels of entry carry the
blood of a whole stem. The generator's ties were sized for twigs that carry a third of what a stem carries.
(5) Sheet work/sheets/r1_c20_first.png (real OCTAGON beside the cut of 20 um under the chain's AngioVue). My
reading, an AI vision model's: the long thin radial lines are gone; what gives it away now: trunks thinner
and with fewer thick side branches than the real picture's, they end farther from the zone; the bed's own
radial texture round the zone and its density (the generator's); the zone is larger (the eye's trait).
- Running: work/q2.sh (round 2): a probe without the nerve fibre bed (whose spokes?), a cut that falls from
  23.5 um at 1.2 mm to 15 um at 0.8 mm (the real counts on the inner circles ask for it), the same with 20
  and 15 um, and more entries per stem by parameters of the generator (landings, arms).

## 18:29 round 2 measured (eye 6001, quick; work/q2.log, work/out/r2_*, t1 to t3)
- **Whose spokes.** The harness's probe without the nerve fibre bed on the cut of 20 um (work/out/r1_c20__no_nfl):
  spokes 1 2 7 9 against 1 2 8 11, closed share 0.140 against 0.148. So the spokes that are left are not the
  nerve fibre bed's. Of the vessels that stand out on 1.0 and 1.2 mm, 0.82 and 0.68 are straight (real 0.53
  and 0.57): they are the kept vessels of 20 um and more (10 and 17 cross those circles), which the node table
  draws straighter and more radial than real ones. Not mine to mend below the network level: above 23.5 um
  nothing may move.
- **A cut that falls towards the fovea** (15 um inside 0.8 mm rising to 23.5 um at 1.2 mm: r2_e1; 15 um inside
  0.7 mm rising to 20 um at 1.0 mm: r2_e2), against the uniform cut of 20 um: bright lines at 0.60 of the
  plateau on 0.6 / 0.8 / 1.0 / 1.2 mm 5 10 12 20 and 5 11 14 21 against 2 8 13 22 (real 5.6 10.4 12.7 14.9):
  the inner circles come right. Closed share 0.193 and 0.180 against 0.148 (one acquisition: less than 0.06
  is nothing), alignment -0.13 and -0.09 against +0.12; kept length 2.94 and 3.04 against 2.88; pressure 85
  and 73 against 74. Not decided on one eye: queued on four (work/q3.sh).
- **More entries per stem** (r2_f: up to 4 landings in the deep bed, one per 120 pL/s; 5 and 4 short vessels at
  the hubs of the intermediate bed): pressure needed 74 -> 64.7 mmHg (highest 125 -> 102), speed near the fovea
  1.46 -> 1.18 mm/s, picture rows unchanged within one acquisition. t3 (up to 6 landings, one per 80 pL/s, 6 and
  5 short vessels, 3 at a landing): 60.9 mmHg (highest 89). Three vessels instead of two at a place of the
  superficial bed (t2): nothing. So the entries are taken into the design (dissolve.BED_PARAMS, values of t3).
- **The capillary length of the slab**: 41.6 to 42.2 mm/mm2 with stems where the generator laid 39.6 beside the
  whole node table. Drive of the superficial bed 1.10 -> 1.00: 37.5 (t1). Taken: 1.04 (aimed at 39.5).
- Both are parameters of the generator, set by the design in one place (dissolve.BED_PARAMS, laid under a
  caller's own changes in assemble.make); no file of the generator is changed for them.
- Running: work/q3.sh: cuts A (20 um everywhere), B (20 um, 15 um inside 0.7 to 1.0 mm), C (23.5 um, 15 um
  inside 0.8 to 1.2 mm) on eyes 6001 to 6004, each quick + network + flow, then the identity on 6002 to 6004.

## 18:55 round 2b: three cuts on four eyes (work/q3.log, work/out/r3_*, work/out/q3_summary.txt)
With the design's entries and drive (dissolve.BED_PARAMS). Means over eyes 6001 to 6004, one acquisition each
(AngioVue, form VL): real / identity / A (20 um everywhere) / B (20 um, 15 um inside 0.7 to 1.0 mm) / C (23.5 um,
15 um inside 0.8 mm, rising to 23.5 um at 1.2 mm):
- closed share at 15 mm/mm2: 0.089 / 0.277 / 0.190 / 0.212 / 0.182
- links at 14 mm/mm2: 0.312 / 0.419 / 0.323 / 0.341 / 0.338;  largest piece: 0.110 / 0.179 / 0.114 / 0.123 / 0.105
- alignment: 0.187 / -0.184 / -0.005 / -0.089 / +0.092
- vessels that stand out: 5.3 10.1 12.4 13.7 / 3.2 9.0 15.2 22.5 / 5.2 12.5 18.2 22.8 / 4.5 10.8 18.5 21.8 / 5.0 11.2 16.2 20.8
- spokes: 0.8 1.7 2.7 4.0 / 2.8 6.0 8.2 11.8 / 1.2 1.5 7.5 8.8 / 1.8 3.0 7.5 9.0 / 1.2 3.0 5.8 8.2
- bright lines at 0.60: 5.6 10.4 12.7 14.9 / 4.2 11.8 19.0 26.5 / 2.0 7.0 16.0 19.2 / 3.5 8.0 15.0 20.0 / 4.0 8.5 13.2 17.8
- straight radial lines: 0.5 0.7 1.6 2.1 / 1.5 4.5 6.0 8.2 / 1.2 1.5 4.2 7.0 / 1.2 3.2 4.5 6.5 / 1.2 2.5 4.5 5.5
- kept length: 4.4 / 4.10 / 2.84 / 2.98 / 2.80;  crossings: 17.2 / 19.8 / 7.8 / 8.2 / 6.2
- capillaries in the slab: - / 34.2 / 33.1 / 33.0 / 33.1 (every eye a little below what the generator laid)
- speed near the fovea, mean: 1.0 to 1.6 / 0.87 / 0.99 / 1.02 / 1.15
- pressure needed less what the tree has, mmHg: 0 / 32.0 [17.9 28.8 51.7 29.5] / 16.3 [11.6 11.4 35.3 6.6] / 15.7 / 21.6 [20.3 16.8 37.8 11.4];
  the highest root: - / 614 / 99 / 135 / 168;  venous roots that give blood: - / 0.042 / 0 / 0 / 0.002
What it says: every cut takes half of the excess of the closed share and brings links and largest piece to
the real values; flow is better than the generator's beside the whole node table in every eye (the stems are
solved as part of the bed). C has the real number of bright lines on three of four circles and the alignment
on the real side in all four eyes; it costs 5 mmHg and 1.5 crossings against A. B is no better than A in any
picture row. Labels: no cut keeps them (2.8 to 3.0 mm/mm2, 6 to 8 crossings).
- **What the stems do to the picture** (harness probes on A, eye 6001: work/out/r3_A_6001__drawnlt20): without
  the stems drawn the closed share is 0.173 (with: 0.150): the stems do not close the picture; what is left
  of the excess is the bed's and the kept vessels'. But spokes 1 0 4 5 without against 1 2 8 9 with them, and
  bright lines at 0.60 2 5 9 16 against 3 8 15 22: about half of the spokes that are left on 1.0 and 1.2 mm
  lie on stems. That is mine.
- Stems half as long (2.4 per mm, r4_short on A, eye 6001): spokes 1 2 5 6, straight lines 1 1 3 4, but closed
  share 0.232 and 5 mmHg more. Not taken unless eye 6002 says the same of the spokes and not of the rest.
- Next (work/q5.sh): a swing of the stems (8 um, wavelengths 60 to 180 um, growing over the first 60 um) on C,
  four eyes: a stem that is no straight line is no spoke.

## 19:09 round 3 measured; the design is fixed; the final queue runs
- Stems half as long (2.4 per mm) on A: eye 6001 spokes 1 2 5 6 (A: 1 2 8 9) but closed share 0.232 (0.150)
  and 5 mmHg more; eye 6002 spokes 1 2 9 7 (2 1 10 8), closed 0.196 (0.217). Tip share 0.7 on eye 6001: spokes
  2 3 5 7, closed 0.223, 2.4 mmHg more. On eye 6001 every departure from 1.2 per mm and a tip share of 0.5
  (0.6 and 2.4 per mm, tip 0.2 and 0.7) read more closed (0.19 to 0.23 against 0.15, three builds of the
  default within 0.008); no departure gains on both eyes. Kept: 1.2 per mm, tip share 0.5.
- A swing of the stems (8 um, on C; work/q5.log, r5_Cw_*): spokes per circle on three eyes 3 5 4 6, 1 1 8 8,
  1 3 9 7 with it against 2 3 4 12, 0 1 7 7, 1 5 8 6 without; straight radial lines 2 4 4 5, 3 1 4 6, 1 2 5 6
  against 2 2 5 4, 0 1 4 6, 1 1 6 5. Nothing. The spokes on stems are not a matter of their straightness over
  their 70 to 150 um: a stem that runs on from a radial trunk makes the trunk's line longer. Not taken
  (wave_um = 0; the code stays, off).
- More entries for the larger stems of C (up to 9 landings, 8 and 6 short vessels; t5_C9_*): 69.6 -> 67.6 mmHg
  (eye 6001), 84.3 -> 82.4 (eye 6003). Too little for more vessels; not taken.
- **The design as delivered** (the defaults of proto/dissolve.py): cut 23.5 um, 15 um inside 0.8 mm rising to
  23.5 um at 1.2 mm; 1.2 mm2 of tissue handed over per mm; a stem ends with half of its blood; pieces of 25 um;
  the generator's parameters: up to 6 landings (one per 80 pL/s), 6 / 5 / 3 short vessels at a hub, at the
  beginning of a venule of the intermediate bed, at a landing; drive of the superficial bed 1.04.
  Why C and not A (20 um everywhere), which costs 5 mmHg less and keeps 1.5 crossings more: the counts on
  circles (the coordinator's first criterion) are nearer the real ones on every circle in every eye, and the
  alignment is on the real side in all four eyes. A is one parameter away (cut_um = cut_inner_um = 20).
- Running: work/final.sh -> networks/ (eyes 6001 to 6004), final/ (the harness's full table of eye 6001 with
  the rule test, tables of 6002 to 6004, the rule test on eyes 6101 and 6102, eye 6001 at 6 mm against 3 mm).
  Resumable: a step whose result exists is skipped. Log: work/final.log.
- Next: sheets from final/pictures, table.md by the harness's table.py, design.md.

## 19:24 the full table of eye 6001 is in; one more try at the balance between the beds, not taken
- final/dissolve_6001.{json,md} (harness --final with the rule test, 5.5 minutes under load); beside the
  harness's own start line: final/table_6001_start_and_dissolve.md. The rule test: no piece differs between
  3 mm at the fovea, 4 mm about (0.5, 0) and 3 mm about (0.137, -0.291), in the field proper and over field and
  margin (93,733 pieces of the 3 mm field proper).
- Seen in the full table: F6 (speed in the deep bed over the two beds above) is 1.12 where the generator beside
  the whole node table has 0.68 and the tolerance is 0.7 +- 0.15. It was 1.06 already at the first cut of 20 um
  without any change of the entries (r1_c20) and 0.82 at a cut of 15 um: it comes with the dissolving, not
  with the landings. Tried, flow only, eye 6001 (work/out/u0 to u3): places on a stem half as far apart
  (the generator's factor 0.8 made a parameter and set to 0.4: 13.7 places per mm2 on arteries instead of
  12.3, F6 1.12, 68.7 mmHg), fewer landings (up to 3, 4 short vessels at a hub: F6 1.09, 76.4 mmHg). Neither
  moves F6. Not taken; field.py is as the generator has it again (md5 equal). F6 is reported as not met.
- Sheets: sheets/round3_final_triton.png, sheets/round3_final_angiovue.png (real OCTAGON beside eye 6001 under
  the chain, forms VL and VLB). My reading of the Triton sheet, an AI vision model's: the trunks now read as
  trunks with short side stubs; what gives the picture away: (the generator's) the bed is denser and combed,
  long parallel strands and a radial order round the zone where the real bed is a patchy mesh; (the node
  table's) smooth trunks without the long thick side branches and the tortuosity of the real ones; (mine) a
  stem ends bluntly at 10 to 16 um where its blood goes down, a real side branch fades into the bed; (the
  eye's trait) the zone is larger.
- The final queue was stopped for the try and runs again (work/final2.log; it skips what is done).

## 19:40 final: everything delivered is measured; closing
**Done** (work/final.log, work/final2.log; results under final/):
- networks/eye600{1,2,3,4}_3mm (the delivered design; 125,000 to 153,000 pieces, 9 to 10 MB each). The
  delivered code builds eye 6001 again bit for bit (final/reproduced_6001.json; two processes, two hash seeds).
- The harness's full table of eye 6001 (--final, both devices, VL and VLB, network, flow, rule test):
  final/dissolve_6001.{json,md}; tables of eyes 6002 to 6004 (AngioVue, VL, one acquisition, network, flow):
  final/dissolve_600x.{json,md}; all in table.md beside the bed generator as specified (work/make_table.sh,
  the harness's table.py).
- Rule tests: eye 6001 (in the full table), eyes 6101 and 6102 (final/rules_610x.json), eye 6001 at 6 mm against
  3 mm (final/six_mm_6001.json): no piece, lumen or label differs anywhere, field proper and field with margin.
- work/check_fundus.py on six eyes: the node table is not changed; every row of 23.5 um and more is kept with
  place, radius, type, flow and parent; no stem piece wider than the node table.
- The judge's solve saved for the delivered eye 6001 (work/flow/final_6001.npz): every stem piece carries
  blood, every stem tip in the field has a vessel of a bed; pressure shares in work/out/pressure_parts_final_6001.txt
  (capillaries 53 %, stems 22 %, of which 14 points in 2.2 mm of stem under 10 um).
- **A floor on the lumen of a stem, tried last** (flow only, v1_6001, v1_6003, v2_6001): 69.6 -> 64.9 and
  84.3 -> 77.7 mmHg, SD over mean of the superficial speeds 1.59 -> 1.31 and 1.74 -> 1.41; F6 1.12 -> 1.25 and
  1.07 -> 1.16; venous roots that give blood 0.009 -> 0.017 in eye 6003. Not taken (two rows better, two worse,
  no picture measured, 25 minutes of final runs to repeat); in the code, off.
- Seen in the full table and written into design.md: the alignment of eye 6001 reads +0.04 and -0.10 in its
  two acquisitions (SD of one acquisition 0.07): the four positive values of the four eyes are one acquisition
  each and weaker evidence than I took them for at 19:09; the counts on circles carry the choice of the cut.
  And 1,157 arterial pieces close a loop among the short arterioles of eye 6001 (generator: 172): the six
  landings of a pathway stand 80 to 110 um apart and their short arterioles meet.
- Sheets: sheets/round1_cut20_angiovue.png, round2_two_cuts_angiovue.png, round3_final_triton.png,
  round3_final_angiovue.png (a real OCTAGON picture beside eye 6001 under the chain; no ROSE picture).
- design.md, table.md, proto/README.txt written.
- **A note from the coordinator of 18:47 (NOTE_FROM_THE_COORDINATOR_1847.md) was there and I had not seen it**:
  I looked at 17:57 and 18:22 and not again at the later rounds, as the task asks. Read at 19:40. It says: the
  generator has a second version (not opened here; I stay on the snapshot); its entry points are unchanged;
  what it mended and did not mend; its superficial bed grows from places on the thin twigs and from the ring,
  so a design that shortens twigs takes places away; and it asks for the functions of the generator that the
  layer calls or replaces. Nothing of the design changes by it. Added to design.md, section 7: the layer
  replaces no function, changes what plan.eye_plan returns, calls assemble.make, does not use
  field.drawn_pieces (which cannot take rows away), and leans on the generator's places on twigs and ties at
  tips, which are now the stems (12 places per mm2 on arteries where the twigs gave 41: the flow rows are
  measured with that). Its numbers for the second version (67.8 mmHg needed where the tree has 46.8; alignment
  -0.15) are the coordinator's, not checked by me.
**Running:** nothing.
**Not done / next for whoever takes over:** design.md, section 11. In short: eight eyes; a second acquisition
on eyes 6002 to 6004; a panel; the floor on the lumen with pictures; the blunt end of a stem; F6; moving the
layer onto the refined generator (design.md, section 7 says how: one call in plan.eye_plan, the role and the
bed parameters in assemble.py, dissolve.py and build.py copied).
- Read design.md once more against the results and corrected four statements (the unevenness of the
  superficial speeds is worse than the generator's, not equal; the bright lines are nearer the real counts on 13
  of 16 circles eye by eye, not on all; 15 to 20 drawn pieces of 15 um and more cross the 1.2 mm circle, not 20
  to 22; 17 to 22 vessels of 20 um and more run into a field).
**What was written outside this folder:** nothing by me. The harness, called as its README says, kept its own
cache of grown eyes (harness/work/eyes: eyes 6002 to 6004 for the flow solve).

## 19:42 one more measurement while there is time: the two eyes on which nothing was chosen
- Running: work/q6.sh: eyes 6101 and 6102, the delivered design and the bed generator as specified (quick,
  network, flow; work/out/r6_*). They go into table.md as a section of their own and into design.md, section 0.
  If I am cut here: everything above is complete without them; table.md and design.md do not yet name them.

## 19:47 the two eyes on which nothing was chosen are measured (work/q6.log, work/out/r6_*)
- As specified -> dissolve, means of eyes 6101 and 6102: closed share 0.306 -> 0.233, links 0.472 -> 0.299, largest
  piece 0.249 -> 0.104, alignment -0.21 -> 0.00, spokes 2 5 12.5 15 -> 1 2 6.5 9.5, straight radial lines 2 3.5 7
  10.5 -> 0.5 1 4 4.5, bright lines at 0.60 2 12 20 25.5 -> 2.5 6.5 11.5 16.5, kept length 3.71 -> 2.55, crossings
  14.5 -> 3.5, speed near the fovea 0.70 -> 0.93, pressure needed less available 9.9 -> 5.8 mmHg (eye 6101: -6.7,
  the tree has enough), highest root 273 -> 128, venous roots that give blood 0.034 -> 0.009, F6 0.63 -> 1.11.
- The same directions as on the four eyes. Three things are worse than there and are written into design.md
  (section 0, section 2, section 11) and table.md (section 2b): the closed share gains 0.07, not 0.095; the bright
  lines on the inner circles fall short (2.5 and 6.5 against 5.6 and 10.4); and **in eye 6101 the slab holds
  30.1 mm/mm2 of capillary where the generator laid 28.4**: the drive of 1.04 does not keep "no more capillary
  than it found" in every eye. Not set again: it would change every delivered network.
- Networks of these two eyes were deleted after measuring.
**Running:** nothing. **State:** complete as delivered; what is not done is in design.md, section 11.
