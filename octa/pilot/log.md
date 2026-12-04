# Running log: making the pilot training sets (capillary designs x instrument designs)

Kept while the work is done, newest entries at the bottom. Each entry says what was looked at or
run, what was expected (the hypothesis), and what came out. Times are UTC of this machine
(3 December 2026). Everything written by this work is under
`/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/pilot/`
(pictures that show a ROSE image: only under `.../octa/restricted/_sheets/pilot/`).

## 00:32 Start

- Machine: 4 cores, 15 GB memory, 16 GB disk free, up 9 minutes (it restarted at about 00:22).
  Other jobs are running (pytest of the repository, a dataset review, the harness check): load 4.3.
  Rule for this work: one process at a time, under 2 GB, every script resumable.
- Folders made: `pilot/code`, `pilot/sets`, `pilot/sheets`, `pilot/work`, `restricted/_sheets/pilot`.
- Next: read the harness protocol whole, the engineering report on the three capillary prototypes,
  the two instrument designs and their label code, before anything is run.

## 00:40 Reading done; what the reading says, and the plan

Read whole: `eval/protocol.md`, `eval/results.md`, `eval/code/simset.py`, `evaluate_simulated.py`,
`datasets.py`; `design/judging/engineering.md` and its runner scripts (`tools/run_field.py`,
`run_variant.py`, `grow_eyes.py`); both instrument designs and their code (`physics/proto/
octa_instrument.py`, `labels.py`, `channels.py`; `export/proto/instrument.py`, `labels.py`,
`raster.py`, `randomise.py`, `README.txt`); the layer models of the three capillary prototypes.

Facts that shape the work:

- The designers' model files are the ones the engineer copied (compared byte by byte; growth has one
  new file, `report.py`, which is not model code). My copies: `pilot/code/proto/<name>/`, sha256 of
  every file in `pilot/code/proto_sha256_at_copy.txt`. No prototype file is edited: whatever has to
  be adapted is done from the calling script, as the engineer did.
- Both instruments were written on the stand-in networks, which have flat depths. Neither has been
  run on a network of the three designs by its designer. Each needs the layer model of the eye:
  the thin-volume one ("physics") as an object with `boundary(name, x, y)`; the picture-plane one
  ("export") as two flat depths. All three capillary designs give the same five inner boundaries
  (NFL/GCL, GCL/IPL, IPL/INL, INL/OPL, OPL/ONL) and the pigment epithelium as functions of place.
  So an adapter is needed on both sides; it is the first thing to write and to test.
- Label policies in the prototypes against what the protocol says the real labels mark:
  both have "every visible vessel" (Giarratano) and "wide vessels as pixels" (ROSE thick);
  both leave the centre lines of the wide vessels out of their ROSE thin lines (the real `thin_gt`
  holds them: protocol section 2); for the deep slab physics has no policy and export takes the
  widest deep segments anywhere up to a length measured on ROSE, where the real label is the ring of
  capillaries at the avascular zone; for OCTA-500 both draw wide vessels as wide as the instrument
  shows them, where the protocol found strokes of one width. To be settled by measuring the real
  labels (H2 to H4 below).
- Cost. The thin-volume instrument loops in Python over every wide segment and makes a response table
  (about 30 s) for every preset; its sampler changes the preset in nine scans of ten. 1,152
  acquisitions are asked for (4 networks x 2 instruments + 1 x 1, 32 eyes, 4 acquisitions).

Hypotheses and questions, to be answered by measurement:

- H1. The export instrument can be given a real layer model without touching its code, by handing it
  node depths re-expressed as a slab coordinate (0 to 0.091: superficial slab, 0.091 to 0.200: deep
  complex, by the boundaries of the eye at each node). To check: the slab membership of segments is
  the same as the thin-volume instrument computes from the layer model itself.
- H2. OCTA-500 strokes have one width whatever the vessel (protocol 5 and 9.3). To check on the
  labels: local stroke width along the skeleton, and whether it follows the width of the vessel in
  the image.
- H3. ROSE-1 deep labels are a ring at the avascular zone. To measure: how far out from the zone the
  traced lines reach, so that the rule "capillaries that border the zone" has a width that is
  measured and not chosen.
- H4. Of the ROSE-1 thin lines about half lie on wide vessels (protocol: 47 %). To measure: line
  length inside and outside `thick_gt`, so that the fraction of a rule can be read against it.
- Q1. How long do the prototypes take on real networks (120,000 to 170,000 segments per field)?
  Decides whether the full plan fits; measured on eye 6001 before anything is launched for all eyes.

Plan: (1) grow the 32 eyes (running now, `code/01_grow_eyes.py`, log `work/logs/01_grow_eyes.log`);
(2) measure the real labels; (3) networks of eye 6001 with all three prototypes, timed; (4) both
instruments on eye 6001: adapters, label rules, a first sheet; (5) all networks; (6) all renders;
(7) harness check, fractions, sheets, `sets.md`.

Choices already made (reasons in `sets.md` when it is written):

- Sample name `e<seed>_a<acquisition>`: sorted, the last tenth (12 of 128) are eyes 6030 to 6032.
- Even seeds are mirrored left to right (picture and labels after rendering).
- Acquisition seed `10 * seed + acquisition`, the same for every design and both instruments.
- Ablation b (no twigs under 12 um) with the design "mesh": its beds are fixed in the tissue and do
  not follow flow, so removing twigs changes the capillaries least (engineering.md 4.3: same
  density, a whole network); "units" makes one unit per drawn terminal and "growth" lets flow
  choose capillaries, so both would change the bed together with the twigs.
- Trees only: the drawn vessels (role "tree") of the mesh network of the eye with its depths and
  layer model, so that mesh, mesh without thin twigs and trees only are one series.

## 00:48 The 32 eyes are grown

`code/01_grow_eyes.py`, 6.5 to 18.5 s per eye (the load rose from 4 to 9 while it ran), 11,400 to
12,200 tissue sites and 59,800 to 62,000 node-table rows per eye, peak 259 MB; 335 MB of pickles in
`work/eyes/`. Records: `work/records/eye<seed>.json`.

## 00:49 Experiment: what the real labels mark (H2, H3, H4)

Run: `code/measure_real_labels.py` with the harness's interpreter and loaders (11 s; numbers in
`work/real_labels.json`; nothing of ROSE is copied). Training parts unless said.

- H2, OCTA-500 strokes are of one width: mostly confirmed. Pixel fraction 0.066 (test 0.068);
  2.81 mm of skeleton per mm^2; area over skeleton length 2.37 px. Along the skeleton 71 % of the
  length is 1 to 2 px wide, 25 % is 3 to 4 px, 3 % is 5 px or more. The width does follow the vessel
  a little (correlation 0.71 with the smoothed grey value under the skeleton), but inside a range of
  1 to 4 px: a vessel whose lumen is 40 um shows 4.7 px wide in the picture, and almost no stroke is
  that wide. Both prototypes join a 2.25 px stroke with the width the instrument shows, so on every
  vessel above their cut (apparent width 2.6 px and more) they draw the visible width and the stroke
  never acts. Decision: `labels/large` is a rule of mine, the same for both instruments: centre
  lines of the vessels of lumen 19.8 um or more as strokes 2.3 px wide (the protocol's number; my
  2.37 is area over skeleton length, which runs a few per cent high because a skeleton is shorter
  than its stroke). The prototypes' own large-vessel labels are measured beside it on eye 6001.
- H4, half of the ROSE-1 thin lines lie on wide vessels: confirmed. `gt` 0.198, `thick_gt` 0.157,
  `thin_gt` 0.083 of the pixels; 51 % of the thin pixels lie on thick vessels. Line length:
  9.9 mm/mm^2 in all, 4.6 on thick vessels, 4.5 off them (sd 2.0 between images; test 5.3).
  Thick strokes: 6.2 mm of skeleton per mm^2 (test 5.3), area over length 2.57 px, 59 % of the
  length 1 to 2 px wide, 37 % 3 to 4 px, 4 % wider. So the traced capillaries amount to 4.5 to
  5.3 mm/mm^2. The export prototype's thin rule takes 10.0 mm/mm^2 of capillaries (the length of
  all thin lines, the wide vessels' included) and leaves the wide vessels out: its capillary lines
  will be about twice the real length. Noted, not changed (it is the prototype's policy).
- H3, ROSE-1 deep labels are a ring: confirmed and measured. Lines on 0.94 % of the pixels
  (grown: 0.036; test 0.033), 1.1 mm per mm^2 of image. About the centroid of the lines' convex
  hull, in 36 sectors: innermost line at a median radius of 321 um (sd 75 between images),
  outermost at 537 um. Measured outward from the innermost line of its direction (smoothed over
  three sectors), half of the line pixels lie within 122 um, 90 % within 245 um, 95 % within 275 um.
  Inside that ring the graders traced 14.8 mm of line per mm^2 (sd 2.5).
  Decision: the deep-slab label is a rule of mine, the same for both instruments: centre lines of
  every vessel of the deep slab that lies within 245 um outward of the innermost deep-slab vessel of
  its direction (the same construction as the measurement, about the fovea). The width is measured;
  the amount is not fitted: the networks hold more than 14.8 mm/mm^2 of capillaries there, so the
  fraction will come out above the real one, and that is to be reported, not corrected.
- Giarratano: 0.434 of the pixels (test 0.389), 26 mm of skeleton per mm^2 (the whole superficial
  capillary bed), area over length 1.69 px: every capillary, drawn 17 um wide.

## 00:50 Experiment: the five networks of eye 6001 (Q1, first half)

Running: `code/02_build_networks.py` for mesh, units, growth, meshnotwigs, trees on seed 6001, one
process after the other (`work/logs/02_test_6001.log`). Expected from the engineering report, in CPU
seconds: mesh about 5, units about 2, growth 11 to 15; 120,000 to 170,000 segments (growth 70,000
to 90,000).

Result (load 9 to 10, so wall time is twice the CPU time):

| network of eye 6001 | CPU s | wall s | peak MB | segments (in the field) | MB on disk |
|---|---|---|---|---|---|
| mesh | 8.3 | 18.9 | 411 | 149,906 (91,330) | 13.3 |
| units | 3.8 | 6.1 | 326 | 207,866 (94,819) | 12.9 |
| growth | 17.3 | 37.5 | 345 | 78,140 (45,381) | 8.0 |
| meshnotwigs (11,082 rows of twigs under 12 um removed) | 7.7 | 15.6 | 410 | 151,937 (91,753) | 13.4 |
| trees (the 2,950 tree segments of the mesh network) | 0.2 | 0.5 | 189 | 2,950 (1,730) | 2.7 |

A little above the engineer's CPU times (his eyes: 4.7 to 5.1, 1.5 to 1.7, 10.8 to 15.1 s), as
expected on a busier machine. Projected vessel length in the field, mm per mm^2 (all / capillaries /
lumen 19.8 um and more / 15 um and more / 12 um and more): mesh 80.4 / 64.8 / 2.45 / 3.85 / 5.76;
units 94.5 / 73.7 / 2.45 / 4.07 / 6.40; growth 77.6 / 62.4 / 2.46 / 3.73 / 5.19; trees 7.43 / 0 /
2.45 / 3.65 / 4.86. To read against the real labels: OCTA-500 strokes run along 2.8 mm/mm^2, ROSE-1
thick strokes along 5.3 to 6.2, the Giarratano skeleton along 24 to 26.

Twigs: of the 3,623 tree ends of eye 6001, 1,987 are thinner than 12 um; without them the drawn
length falls from 7.43 to 4.86 mm/mm^2, and mesh keeps its capillaries (65.6 against 64.8 mm/mm^2).
Mesh does not redraw the removed twigs: a site below the drawn level gives the beds a port and no
vessel (`build.py`: "The channels below the drawn level are not drawn as vessels of their own"), so
ablation b removes what it is meant to remove.

## 00:53 All networks: started, then paused for the instrument tests

`02_build_networks.py` for all 32 eyes was started (mesh first) and stopped at 01:00 with 21 mesh
networks done, because the tests of the instruments on eye 6001 must run alone (one process at a
time). It skips what exists and is started again when the tests are through.

## 01:00 Experiment: the export instrument on a real network (H1)

Run: `python -I -B code/04_render_export.py verify mesh 6001` (log `work/logs/04_verify_mesh_6001.log`).
The prototype's code is unchanged; the scene gets a copy of the node table whose depth is the slab
coordinate (`label_rules.Bounds.slab_coordinate`).

- H1 holds. Of 101,903 uncut segments in the scene none is in another slab than the layer model of
  the eye puts the middle of its axis; 1,240 segments are cut at a boundary. In mesh's layer model
  the whole superficial bed (and the bed of the nerve fibre layer) is in the superficial slab and
  the intermediate and deep beds are in the deep complex; nothing lies below.
- The label lines that I take out of `labels.labels` (it makes 63 arrays in 23.7 s; the part used
  takes 4.8 s) give arrays identical to its own for `visible_superficial`, `policy_giarratano`,
  `policy_rose_thick`, `policy_rose_thin`, `policy_octa500_large`.
- The labels lie on the picture: for all five label kinds the mean grey value under the label is
  highest at no shift (tried: -2 to 2 pixels both ways), in a clean acquisition and in one with ten
  times the motion (12 bands of displaced B-scans, up to 1.25 px).
- Cost on a real network (load 11): scene 10.5 s once per eye, one acquisition 9.5 s, labels about
  5 s; peak 964 MB with the whole of `labels.labels`, 481 MB after the scene.
- First fractions (one acquisition, mesh): `all` 0.678 (real 0.39 to 0.43); `thick` 0.233 (0.14 to
  0.16); thick or thin 0.321 (0.185 to 0.198); thin lines 20.9 mm/mm^2, of them the capillary rule
  11.6 (real: 9.9 in all, 4.5 off the wide vessels); `large` by my stroke rule 0.056 (real 0.066),
  by the prototype's own policy 0.081; deep ring, grown, 0.088 (real 0.033 to 0.036). Why they
  differ is to be worked out per rule once the other instrument and the other designs are seen;
  nothing is tuned towards them.

## 01:02 Experiment: the thin-volume instrument on a real network

Running: `py.sh code/03_render_physics.py verify mesh 6001` (log `work/logs/03_verify_mesh_6001.log`).
It checks that keeping the lumen canvases between acquisitions leaves the pictures bit-identical,
that my label lines equal `labels.make`'s, that slabs agree with `label_rules`, and where the label
lies on the picture. Expected cost: 20 to 30 s CPU per acquisition.

Result (01:07):

- The pictures, the decorrelation and the noise-free signal of both slabs are bit-identical with
  and without the kept lumen.
- `giarratano_all`, `rose_thick`, `octa500_large` made with the lines I take from `labels.make` are
  identical to its own arrays; the segments chosen for `rose_thin`, drawn with the prototype's
  `centre_lines`, give its array.
- Slabs: none of 43,118 superficial and 62,267 deep-complex segments differs between the
  prototype's rule on my layer adapter and `label_rules` (H1 holds on this side too).
- Labels lie on the picture: mean grey under every label is highest at no shift.
- Cost under load 10: prototype alone 66 s for one acquisition; with the kept lumen 63 s the first
  time and 23 s after. The response table took about 63 s.
- A fault found in the prototype while reading, not fixed in its files: `labels.centre_lines`
  takes half a pixel off the coordinate before Pillow drops the fraction, so its one-pixel lines sit
  half a pixel up and to the left. I draw all centre lines with one drawer of mine that marks the
  pixel holding the point (for both instruments; the export prototype's own lines are not one pixel
  wide after its 4 x 4 "any" reduction). Which vessels are traced stays each prototype's rule.

## 01:08 Experiment: eye 6001 through the production path (9 combinations)

Export, 4 networks x 4 acquisitions: about 9 s per acquisition and 6 to 7 s per scene, peak 660 to
760 MB. Fractions of `labels/all` 0.55 to 0.68, thick or thin 0.28 to 0.33 (trees only: 0.19), deep
ring grown 0.064 (units) to 0.088 (mesh), trees only 0 (no vessel in the deep slab: empty label).

Physics: PROBLEM. The first run went to 1,926 MB and then 2,402 MB peak, over the 2 GB limit of
this machine; I stopped it at 01:17 (two networks rendered). Cause: (a) the response tables were
made inside the render process (a full render of straight vessels, about 0.8 GB, on top of what the
eye holds); (b) I kept the lumen canvases dense (0.5 GB).
Fix: tables are made in a run of their own; the kept lumen is held sparse and the sample points
of the thin segments are dropped after the first acquisition; the volumes of an acquisition are
dropped before the labels are drawn. Verified again (`work/logs/03_verify_mesh_6001_b.log`):
pictures still bit-identical over three renders, kept lumen 72 MB, peak 1,146 MB. The prototype
alone peaks at 1,142 MB on this network (its designer measured 0.71 to 0.87 GB on the stand-ins),
so nothing is added to its own need.

## 01:20 Experiment: the response table on a smaller field

Question: `labels.response` renders 15 straight vessels on the full 3 mm pattern (63 s under this
load) for each of about 115 presets. Does a field of 100 x 100 A-scans at the same pitch give the
same table? Run: `code/physics_table_check.py 6001` (`work/logs/physics_table_check.log`), the four
presets of eye 6001. Result: same 15 rows; largest difference in drawn width 0.20 um (at lumens of
3 to 7 um, where the 3 mm table itself is not smooth to 0.2 um), in peak 0.0036; 5 s instead of
63 s. With either table the labels of the verified acquisition agree to the third decimal
(`giarratano_all` 0.6272 against 0.6268). Decision: the small-field table (`physics_tables.py`,
`TABLE_KIND = "small"`); it is the prototype's `channels.widening` with a smaller field, nothing
else.

## 01:24 Running: all 128 response tables, then eye 6001 through physics (5 networks), then sheets

Log `work/logs/test_physics_6001.log`.

Result (01:37): 117 tables for the 128 acquisitions (12 acquisitions are the sampler's clean scan and
share the preset's table), 3 s each. Physics on eye 6001: first acquisition of a network 23 to 39 s
(27 s CPU), the others 11 to 16 s (11 to 12 s CPU), labels 1 s; peak 1,081 to 1,142 MB (trees only:
854 MB). Fractions of `labels/all` 0.46 to 0.65 (trees only 0.14 to 0.18), thick or thin 0.16 to
0.25, deep ring as with the other instrument (same rule, same network).

## 01:38 Looking at the first sheets (eye 6001, acquisition 1)

Sheets: `sheets/physics_e6001_a1.png`, `sheets/export_e6001_a1.png`,
`sheets/giarratano_regions_e6001_a1.png`, and beside ROSE-1 in
`restricted/_sheets/pilot/rose_beside_e6001_a1.png`. What they show:

- Both instruments give recognisable pictures of every network; labels sit on their vessels.
- Physics pictures are darker than real ones and than export's (capillaries at about a third of
  the wide vessels' grey); export's capillaries are bright, smooth and regular. Both as their
  designers describe.
- Giarratano regions: real labels cover 0.21 to 0.28 of a foveal region and 0.46 to 0.49 of a
  region beside it; the simulated `labels/all` 0.23 to 0.34 and 0.55 to 0.67. Beside the fovea the
  simulated labels run together into patches where the real rater kept capillaries apart.
- ROSE-1 deep: the real label is one row of large capillary loops round the zone with spokes; my
  ring rule on the simulated beds gives a dense band, because the beds of all three designs keep
  their full density (mesh: 43 mm/mm^2 inside the ring) up to the edge of the zone, where the
  graders found 15 mm/mm^2 to trace. The rule says "every deep-slab vessel within the measured
  reach"; it is not thinned to fit. To be stated with the fractions.
- PROBLEM found in the deep pictures of the physics instrument (plain in the trees-only row): a
  darker crescent on the nasal side and contour lines in the background. Cause: the prototype's
  volume ends 205 um below the inner limiting membrane, which fits its stand-in layers (deep slab
  down to 190 um). In mesh's layer model the deep slab (OPL/ONL border + 9 um) reaches 201 to
  230 um in the 25 eyes built so far and lies below 205 um over 19 % of the field on average (61 %
  in one eye); there the lower part of the slab was missing. (units and growth, eye 6001: 199.5
  and 197.5 um, no cut.) Fix, from the calling script: the module value `INNER_BOTTOM_UM` is set to
  250 um (59 depth bins instead of 50), the same for every network so that one acquisition seed
  gives the same noise in every set; the render stops with an error if an eye's slab comes within
  10 um of it. The contour lines (the slab gains a 5 um bin from one place to the next) belong to
  the prototype and stay.

## 01:37 Stage 2 running again (the rest of the networks); then verify physics once more, then
stages 3 to 8 in one chain (`code/run_all.sh`).

## 01:42 PROBLEM: the repository changed under the pilot; the growth prototype stopped working

Stage 2 failed for growth at once: `KeyError: 'faz'` in `plexus.avascular_zone_radius`, called from
the prototype's `layers.py` through `plexus._faz_outline(q, self.faz)`.

Cause: at 01:37:42 the working tree of the repository moved from commit c632059 (where it stood
when the pilot started and the eyes were grown, 00:40) to 3c41a5f (four new commits: the command
`vessel_dataset`, and in `plexus.py` a public `avascular_zone_radius(anat, theta)`; the private
`_faz_outline` now takes the anatomy, not its `faz` entry). The growth prototype calls the private
function with the old argument. `geometry.py` is unchanged; the diff of `plexus.py` (37 lines)
touches only that function and its callers.

What ran with which version: eyes (00:40), the networks of eye 6001 (00:50), mesh 6001 to 6032:
c632059 (the last mesh process started 12 s before the change); units 6002 to 6032 and meshnotwigs
6002 on: 3c41a5f.

Decision: every stage that imports the package now runs a snapshot of commit c632059
(`code/package_c632059/src`, made with `git archive`; the repository is only read; `py.sh` points
at it). Reason: the eyes were grown with it, the prototypes were written against it, and a
repository that another session is changing must not decide what a set contains. Not chosen:
wrapping `_faz_outline` from my script for the new argument (it would leave the pilot on a moving
package).

Hypotheses to check before going on (`code/package_check.py`):
- H5. The new commit grows the same eye (the change is a renaming): eye 6001 grown with 3c41a5f
  equals the stored one.
- H6. mesh and units do not depend on the change (they use `geometry` and constants only): a units
  network and a meshnotwigs network built with 3c41a5f are byte-identical when built again with
  c632059. If so, nothing built so far has to be redone.

Result (02:04, `work/logs/package_check.log`):
- H5 holds: eye 6001 grown with the snapshot of c632059 and grown with the working tree (3c41a5f)
  is the stored eye both times (node table of 61,108 rows, tissue sites and both trees identical).
- H6 holds: units 6002 and meshnotwigs 6020 (stored: built with 3c41a5f), mesh 6030 and growth 6001
  (stored: built with the working tree at c632059), built again with the snapshot: node and segment
  tables identical byte for byte, layer boundaries identical. Nothing is redone.
- The 31 growth networks were then built with the snapshot (02:03 done).

## 02:04 All 160 networks are built

| network | eyes | segments per eye (median) | CPU s per eye (median) | peak MB | MB on disk | vessel length in the field, mm per mm^2: all / capillaries / lumen 19.8 um and more |
|---|---|---|---|---|---|---|
| mesh | 32 | 112,569 to 178,539 (145,339) | 7.5 | 456 | 412 | 76.6 / 61.7 / 2.48 |
| units | 32 | 159,931 to 207,866 (187,308) | 2.8 | 397 | 376 | 84.2 / 64.6 / 2.50 |
| growth | 32 | 70,172 to 108,109 (85,843) | 18.1 | 479 | 277 | 83.4 / 67.6 / 2.50 |
| meshnotwigs | 32 | 114,289 to 180,356 (146,563) | 6.5 | 461 | 415 | 75.6 / 62.5 / 2.48 |
| trees | 32 | 2,343 to 3,024 (2,750) | 0.0 | 239 | 84 | 7.19 / 0 / 2.48 |

Notes: units reports one unit without a flow solution in one eye of 32 (214 to 296 units per
field); half of the tree ends of these eyes are thinner than 12 um (meshnotwigs loses 5,297 to
17,269 node-table rows per eye); no eye has a shared plexus edge left. Eyes: caliber trait 0.905 to
1.104, planned zone radius 0.352 to 0.534 mm.

Depth of the deep slab (OPL/ONL border + 9 um), deepest place of each eye: mesh 196 to 230 um
(median 211), units 189 to 233 (209), growth 187 to 226 (202). Below the prototype's 205 um in 25,
20 and 15 of the 32 eyes, over 19 %, 16 % and 11 % of the field on average. So the volume of
250 um is needed for all three designs, and it is enough (the guard is at 240).

## 02:06 Physics verified with the 250 um volume; the harness check under strace

- `03_render_physics.py verify mesh 6001` once more (`work/logs/03_verify_mesh_6001_c.log`): 59 bins;
  pictures bit-identical with the kept lumen over three renders; labels identical to `labels.make`;
  slabs agree; every label highest on the picture at no shift; peak 1,203 MB; 12 to 15 s per
  acquisition after the first (27 s).
- The test renders of eye 6001 made with the 205 um volume were deleted (records and files).
- Harness check: `evaluate_simulated.py --check-only` on a copy of four samples, run under strace
  with `-I -B` and the harness's own switch `OCTA_EVAL_ROOT` pointed at `work/harness_root`
  (`work/logs/check_strace.txt`): the only calls that create anything are the harness's five
  `mkdir` (runs, cache, weights, simsets, sheets), and they land under `work/harness_root/eval`;
  no call opens, creates, renames or removes anything under `octa/eval/`. So the harness's own code
  is run as it stands, not a copy. Output for a superficial set: policies all, large, thick_thin,
  thin, thick; warnings that the set's slab (svc) is not the slab of ROSE-1 deep and of OCTA-500.

## 02:07 Running: stages 3 to 8 (`code/run_all.sh 3 8`)

Export renders of mesh, units, growth, trees (32 eyes x 4 acquisitions each), the response tables
(all there already), physics renders of mesh, units, growth, trees, meshnotwigs, then meta.json,
the harness check, the sheets. Expected: export about 1.5 h, physics about 4 to 5 h at the present
load (5 to 7). Progress: `work/logs/run_all.log`.

## 03:02 Export renders done (stage 3), physics renders started (stage 5)

Export: 512 acquisitions in 56 minutes (02:06 to 03:02; mesh 18 min, units 19, growth 15, trees 4),
no error. From the records of mesh and units while it ran: `labels/all` 0.60 +- 0.06 and 0.58 +- 0.04
of the pixels, `large` 0.057 and 0.058, thick or thin 0.31 and 0.32, deep ring grown 0.076 and 0.060;
edge of the deep zone at 0.39 mm (mesh) and 0.28 mm (units) on average; the sampler gave defocus in 21
of 128 acquisitions, tilt in 10, floaters in 20, a blink in 6, displaced B-scans up to 1.75 px in up to
7 bands; no picture is dark or empty. Peak memory 950 MB.

Physics: about 70 s per eye and network at load 4.5 (first acquisition 25 to 30 s, the others 11 to
15 s), peak 1,134 MB. Expected end of stage 5: about 05:45. The background run is stopped by its
two-hour limit at about 04:06 and has to be started again (`run_all.sh 5 8`); it goes on where it
stopped.

## 04:07 The background run was stopped at its two-hour limit, as expected

Stopped at 04:06:31 during units e6024 (its first acquisition was stored; the other three were not
begun or not stored). Done by then: all export sets; physics mesh (32 eyes, 03:02 to 03:37, 66 s per
eye) and physics units up to eye 6023. No half-written file (pictures and records are written
whole or not at all; checked: no `.tmp` left).

The session's tool tells me not to start a run again that already had the longest limit. So the
rest is not the same run again but two parts that each fit well inside the limit (`run_all.sh` now
takes the list of networks of a stage from `PHYSICS_NETWORKS`):
- part A, started 04:07: physics for units (the 9 eyes left), growth, trees; expected about 60 min;
- part B, after it: physics for meshnotwigs, then stages 6 to 8; expected about 45 min.

## 05:14 Part A done

`PHYSICS_NETWORKS="units growth trees" run_all.sh 5 5`, 04:07 to 05:14, no error: units (the rest)
to 04:17, growth 04:17 to 04:54 (67 s per eye), trees 04:54 to 05:14 (37 s per eye). Peak memory
1,282 MB (units), 1,261 MB (growth), 969 MB (trees).

## 05:54 Part B done: all 18 sets are complete

`PHYSICS_NETWORKS="meshnotwigs" run_all.sh 5 8`, 05:15 to 05:54, no error: meshnotwigs to 05:52
(peak 1,275 MB), then meta.json and fractions (36 s), the harness check of every set (40 s), the
sheets (12 s). The only `FAILED` line of `work/logs/run_all.log` is the growth networks at 01:42
(the changed repository, see above).

- Sets: 18 folders, 128 pictures each (32 eyes x 4 acquisitions), every picture and label
  304 x 304, 8-bit grey; 7.9 to 14.6 MB per set, 200.0 MB together.
- Harness check (`work/check/<set>.txt`, `summary.txt`): all 18 exit 0. A superficial set satisfies
  the policies all, large, thick_thin, thin, thick; a deep set thin. Warnings for a superficial
  set: its slab is not the slab of ROSE-1 deep (it would be used for it through `labels/thin`
  unless `--tests` is given) and not the inner-retina projection of OCTA-500.
- Fractions, mean over the 128 pictures of a set (`work/fractions.md`, `work/fractions.json`):

| set | all (real 0.39; training part 0.43) | large (0.068) | thick | thin | thick or thin (0.185; 0.197) |
|---|---|---|---|---|---|
| mesh_physics_svc | 0.551 | 0.057 | 0.113 | 0.148 | 0.220 |
| mesh_export_svc | 0.598 | 0.057 | 0.224 | 0.178 | 0.314 |
| units_physics_svc | 0.542 | 0.058 | 0.130 | 0.137 | 0.219 |
| units_export_svc | 0.573 | 0.058 | 0.240 | 0.176 | 0.320 |
| growth_physics_svc | 0.547 | 0.057 | 0.116 | 0.107 | 0.181 |
| growth_export_svc | 0.603 | 0.057 | 0.216 | 0.159 | 0.288 |
| trees_physics_svc | 0.161 | 0.057 | 0.111 | 0.054 | 0.131 |
| trees_export_svc | 0.185 | 0.057 | 0.191 | 0.062 | 0.191 |
| meshnotwigs_physics_svc | 0.547 | 0.057 | 0.113 | 0.142 | 0.214 |

  Deep slab, `labels/thin` grown by one pixel (real 0.033; training part 0.036): mesh 0.076, units
  0.060, growth 0.077, meshnotwigs 0.076, the same for both instruments (same rule, same network);
  trees only: 0, the label is empty in all 128 pictures of both instruments.
- What the stroke measures say (same estimators as on the real labels): `all` has about the real
  skeleton length (24 to 28 against 26 mm/mm^2) and wider marks (2.1 to 2.4 px against 1.69);
  `large` 2.59 mm/mm^2 x 2.22 px against 2.81 x 2.37; `thick` physics 3.8 to 4.2 mm/mm^2 x 3.0 px,
  export 7.6 to 8.2 x 2.9 px, real 6.2 x 2.57; deep ring: edge of the zone at 386 um (mesh), 281
  (units), 344 (growth) against 321, and 37, 44 and 49 mm of vessel per mm^2 of ring against the
  14.8 that the graders traced.
- Ablation b against mesh, same instrument: `all` 0.547 against 0.551, thin lines 16.5 against
  17.3 mm/mm^2, `large` and `thick` the same (0.057, 0.113). The twigs under 12 um are a small part
  of what the picture and the labels hold.

## 05:57 Sheets made again from the finished sets, and looked at

- `sheets/physics_e6001_a1.png`, `sheets/export_e6001_a1.png`: one row per network, the same eye and
  acquisition. The dark crescent in the deep pictures of the thin-volume instrument is gone with the
  250 um volume. Its contour lines (faint arcs, plainest in the trees-only deep picture) are still
  there: they are the prototype's 5 um depth bins. Labels sit on their vessels in every panel.
- `sheets/giarratano_regions_e6001_a1.png`: six simulated regions beside six real ones.
- `sheets/acquisitions_physics.png`, `sheets/acquisitions_export.png`: eight eyes, each with another
  acquisition of the sampler.
- `restricted/_sheets/pilot/rose_beside_e6001_a1.png` was made again from the finished sets (the
  earlier one showed the test renders with the 205 um volume). It is the only picture of this work
  that shows a ROSE image, and it is in the restricted folder only.

## 05:58 Experiment: where does a label lie on its picture, and which pictures fail the test? (H7, H8)

Stage 6 tests every stored picture: is the mean grey under a label highest where the label lies,
against the label moved by one pixel up, down, left, right? It passed in 124 to 128 of 128 pictures
per label and set. The failures had to be explained before the sets are handed on.

- H7. The failures of the thin-volume instrument are acquisitions that show the vessels twice (its
  sampler misregisters the second of its two merged volumes by 10 to 40 um in one scan of ten).
- H8. The failures of the picture-plane instrument are acquisitions whose second volume has
  displaced B-scans (its labels follow the first volume: `labels.py`, "first volume's geometry:
  lines do not average").
- And a number for all pictures: a parabola through the grey under the label at -1, 0 and +1 pixel
  gives the shift at which the label would lie best, to a fraction of a pixel.

Run: `code/label_registration_check.py` (20 s; `work/logs/label_registration_check.log`,
`work/label_registration.json`).

Result:
- H7 holds exactly. 4 of the 128 acquisitions drew a misregistered second volume: e6003_a2 (24 um),
  e6013_a2 (32), e6015_a2 (34), e6030_a0 (35). These four, and no other, are the pictures of the
  thin-volume sets that fail (`large` and `thick` fail in all four, the other labels in one to
  three of them). The picture is the mean of two copies 2.4 to 3.6 px apart; the label lies on the
  first. That is what the prototype's own label code does; my two rules follow it.
- H8 holds. 53 of 128 acquisitions have a displaced B-scan in the first volume (the labels follow
  it), 69 in the second (the labels do not; 31 of them in the second only), by 0.25 to 1.5 px (1 px
  or more in 31). The failing pictures (1 to 3 per set: e6019_a3, e6001_a1, e6013_a0, e6016_a0,
  e6030_a1) are all among those 69, with 1.0 to 1.25 px. So in about half of the export pictures a
  part of the picture is the mean of two copies up to 1.5 px apart, with the label on one of them.
- Fitted shift over all pictures: thin-volume instrument +0.04 px down and +0.05 px to the right for
  the labels drawn by my drawer, +0.10 and +0.11 px for the prototype's strokes (`all`, `thick`);
  picture-plane instrument -0.09 px (up) and -0.10 px (left) for every label, its own and mine
  alike (sd 0.01 px for `all`). A tenth of a pixel is 1 um: no label is misplaced by a pixel or a
  half, in no set. Mirrored and unmirrored eyes show the same shift with the sign of the mirror, so
  the mirror is applied to picture and label alike.

## 06:04 Experiment: the every-vessel label like for like (H9)

The fraction of `labels/all` (0.54 to 0.60 of a whole picture) is far above the real 0.39 to 0.43.
But the real labels are regions of 91 x 91 px, some of them centred on the avascular zone.

- H9. Part of the difference is where the regions lie; like for like (region with the zone against
  the tile at the fovea, region beside it against the neighbouring tiles) the difference is smaller,
  and what is left is the width of the marks.

Run: `code/all_by_region.py` (7 s; `work/logs/all_by_region.log`, `work/all_by_region.json`). All 55
real regions sorted by the largest disc without label: 41 regions hold a disc of 3.6 to 10 px, 14
one of 20 to 36 px (the zone); nothing in between.

| | regions with the zone / tile at the fovea | regions beside it / the four neighbouring tiles |
|---|---|---|
| real (one rater) | 0.236 (sd 0.042); skeleton 14.5 mm/mm^2; marks 1.65 px wide | 0.460 (sd 0.040); 28.4 mm/mm^2; 1.64 px |
| mesh, physics / export | 0.266 / 0.299; 13.3 / 14.8; 2.04 / 2.06 px | 0.567 / 0.618; 27.7 / 28.4; 2.08 / 2.21 px |
| units, physics / export | 0.196 / 0.212; 9.2 / 9.6; 2.17 / 2.26 px | 0.546 / 0.576; 24.7 / 25.0; 2.24 / 2.34 px |
| growth, physics / export | 0.294 / 0.366; 15.4 / 19.0; 1.94 / 1.95 px | 0.546 / 0.599; 26.9 / 28.7; 2.06 / 2.12 px |

Result: H9 holds. At the fovea the simulated labels cover what the rater's do (0.20 to 0.37 against
0.24; units has the largest zone, growth the smallest: free disc 32, 25 and 23 px for units, mesh,
growth against 28 px real). Beside the fovea they cover 0.55 to 0.62 against 0.46: the skeleton is
as long as the rater's (25 to 29 against 28 mm/mm^2) and the marks are a quarter to two fifths
wider (2.06 to 2.34 px against 1.64). So the difference of this label is the width at which a
vessel is marked: both prototypes mark a vessel as wide as the instrument shows it at half height,
the rater marked capillaries about 16 um wide. Not tuned; reported.

## 06:06 Time, memory, disk; what is kept

`code/08_summary.py` (`work/summary.json`), from the records:

| stage | wall | CPU | peak memory |
|---|---|---|---|
| 32 eyes | 7 min | 4 min | 259 MB |
| 160 networks (mesh 9 min, units 3, growth 14, meshnotwigs 7, trees 0) | 33 min | 19 min | 479 MB |
| export renders, 512 acquisitions | 56 min | 40 min | 954 MB |
| 117 response tables | 6 min | | under 1 GB |
| physics renders, 640 acquisitions (mesh 35 min, units 38, growth 36, trees 20, meshnotwigs 37) | 2 h 45 min | 2 h 36 min | 1,282 MB |
| meta, fractions, harness check, sheets | 2 min | | |

Recorded stages together 4.35 h wall and 3.64 h CPU; the whole night from 00:32 to 05:54, with the
reading, the experiments and two starts that were thrown away, 5 h 22 min. No process of mine went
over 1.3 GB after the fault of 01:08 (2.4 GB once, stopped). One process at a time throughout.

Disk: the sets 200 MB; sheets 10 MB; code with the package snapshot and the prototype copies 2 MB;
records, logs and checks 4 MB. The eyes (350 MB) and the networks (1,565 MB) are intermediate and
are deleted now: the sets need neither, and `run_all.sh` makes them again (7 and 33 minutes).

## 06:12 Last checks, cleanup, and what is handed over

- Prototype copies: all 110 files have the sha256 they had when they were copied.
- The package snapshot is identical to `git archive c632059 src` of the repository (made again in a
  scratch folder and compared; the repository is only read).
- A slip of mine, for the record: for these two comparisons I wrote a list of checksums and the
  second copy of the snapshot (2 MB) into the session's scratch folder beside `octa/`, which is
  outside `pilot/`, where alone I was to write. Both were removed at once; nothing else was ever
  written outside `pilot/` and `restricted/_sheets/pilot/`.
- Under `pilot/` the only pictures are the sets and the five sheets; no `__pycache__`, no `.tmp`.
- Deleted: the eyes and networks of seeds 6002 to 6032 (651 files, 1.86 GB). Kept: the eye and the
  five networks of seed 6001 (60 MB), which every `verify` run uses. The render stages skip a sample
  whose pictures and record exist, so nothing is rendered again if the chain is started.
- Disk now: `pilot/` 285 MB (sets 207 MB on disk, 200.0 MB of files in 8,082 files; sheets 10; code
  2.5; work 66, of which the kept eye 60); the restricted sheet 4 MB. 14 GB are free on the machine.
- `sets.md` is finished: the sets, how they were made, the label rules, the fractions beside the real
  ones with the reason for each difference, the checks, time and disk, every choice, every problem.
  `code/README.md` says how to make everything again.

What a user of the sets should read first (`sets.md`, sections 4 and 8): the `all` labels are wider
than the rater's marks; export's thick label marks much more than ROSE-1's; the deep label traces
three times the length that the graders traced; the trees-only deep sets have empty labels; a
superficial set needs `--tests giarratano,rose1_svc,octa500_3m`, a deep one `--tests rose1_dvc`.
