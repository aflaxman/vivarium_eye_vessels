# The measuring harness of the macula study

One command takes a three-dimensional network of one field of one eye and writes a table of everything a
design of this study is held to: the real value beside the network's, each quantity by itself. There is no
composite score here and none is to be made of these rows.

Everything is under
`/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/harness/`
(below: `harness/`; `OCTA/` is `.../scratchpad/octa/`). Written on 3 December 2026 by one agent (an AI
model); the running log is `log.md`, the table of where the network as specified stands is
`start_table.md`. Nothing outside `harness/` was written; the colleagues' code is called from where it
lies, unchanged (`mh_paths.py` loads every module from its own file). Nobody, no person and no model, looked
at a picture for this work: the harness keeps numbers.

## 1. The commands

```
H=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/harness
cd $H

./py.sh measure.py PREFIX                       # the full table of one network      -> out/NAME.json, out/NAME.md
./py.sh measure.py PREFIX --quick               # a builder's inner loop: one device, one acquisition, no flow
./py.sh measure.py PREFIX --final               # two acquisitions per device and form instead of one
./py.sh measure.py PREFIX --probe no_nfl+drawnlt15          # pictures of a probe (pieces left out; pictures only)
./py.sh measure.py PREFIX --rules-builder "CMD {seed} {cx} {cy} {side} {prefix}"   # also the rule test
./py.sh rules.py --builder "CMD {seed} {cx} {cy} {side} {prefix}" --seed 6001      # the rule test by itself
./py.sh build_field.py PROTO_DIR SEED CX CY SIDE PREFIX [--flow]                   # a field by a prototype's make
./py.sh table.py OUT.md out/A.json=title out/B.json=title ... [--spread]           # several networks side by side
./py.sh start_table.py                          # start_table.md again from the results under out/
./py.sh mh_real.py                              # real_reference.json again from the experiments' records
tests/run_tests.sh [quick]                      # the tests
```

`PREFIX` names the four files of the exchange format as the designs of round 2 and the bed generator of this
study write them (`PREFIX_nodes.parquet`, `PREFIX_segments.parquet`, `PREFIX.json`, `PREFIX_layers.npz`).
`py.sh` sets the pinned engine and the design kit on the path, one thread, `nice -n 15`, no window, no
bytecode. One process at a time: `measure.py` starts one child at a time (the judge's flow solve, a
builder's field) and waits for it. A result is written part by part; a run that was cut is taken up by
giving the same command again (a part that is in `out/NAME.json` with the same request is skipped; another
request, for instance other acquisition seeds, is measured anew; `--force` does everything again).

The modes:

| mode | what it does | cost (section 7) |
|---|---|---|
| `--quick` | AngioVue 3 mm, form VL, one acquisition; the network part. No flow, no rule test. | under a minute |
| (none) | Both devices, forms VL and VLB, one acquisition each; network; flow. | about 2.5 minutes |
| `--final` | The same with two acquisitions (seeds 1 and 2); a cell is their mean, both are shown. | about 3.5 minutes |
| `--rules-builder CMD` | Adds the rule test: three fields of the eye by the builder, compared piece for piece. | about 1 minute more |
| `--probe SPEC` | Pictures of the network with pieces left out. No network part, no flow. | as the pictures |

Other options of `measure.py`: `--name`, `--out DIR`, `--devices angiovue_3mm,triton_3mm`, `--forms VL,VLB`,
`--seeds 1,2`, `--cv DEVICE=VALUE` and `--overlap DEVICE=VALUE` (another coefficient of variation of a look,
another overlap constant: the two numbers of the instrument that are to be fitted again, section 3; the name
of the result then carries them), `--trains-from flow` (form VLB with the vessels of its trains cut by the
flow of the tables, as the experiment did), `--no-pictures`, `--no-network`, `--no-flow`, `--no-odd` (rule test without
the third field), `--keep-pictures` (the picture of the first acquisition of every device and form under
`OUT/pictures`; nothing is kept otherwise). A device, a form or a number that does not exist is refused
before anything is measured.

**The bed generator of this study** is built and measured like this (a copy of
`OCTA/macula/bed_proto_snapshot` lies under `work/bed_proto/proto`, checksums as `bed_proto_snapshot.md5`;
a builder gives the folder of his own copy instead):

```
./py.sh build_field.py work/bed_proto/proto 6001 0 0 3 out/nets/bed_generator_eye6001_3mm
./py.sh measure.py out/nets/bed_generator_eye6001_3mm --quick
./py.sh measure.py out/nets/bed_generator_eye6001_3mm --final \
        --rules-builder "./py.sh build_field.py work/bed_proto/proto {seed} {cx} {cy} {side} {prefix}"
```

`build_field.py` points the prototype's cache of grown eyes (`grow.CACHE`) at `harness/work/eyes` in its own
process, so nothing is written into the folder of the prototype. The built network (9 MB) is not kept
under `out/nets`: build it again (16 s).

## 2. What a network has to carry

Nodes `x`, `y`, `depth` (mm; node ids 0 to n - 1 in order, which the chain reads as row numbers); pieces `a`,
`b`, `radius`, `kind` (1 artery, 2 vein, 3 capillary), `bed`, `role`, `flow` (may be NaN); in the description
`roles` (the names), `seed`, `field` (`centre`, `side`, `margin`) and `anat.eye.caliber`,
`anat.eye.vein_to_artery`; the layer file with `z_ipl_inl`, `z_opl_onl`, `z_rpe`.

How the harness reads it (`mh_net.py`):

- A **drawn piece** is a piece whose role NAME is "drawn vessel" (round 2), "pathway vessel" (the thin-twigs
  code), "kept vessel of the node table" or "pathway vessel of the node table" (the specification). A design
  that draws arterioles or venules of its own and wants them counted with the trees lists the names of
  their roles under `tree_roles` in the description. Everything else is "not drawn".
- **Lumen** is 2000 x radius: the lumen the eye has. **Average lumen** is the lumen over the calibre trait
  (a vein's also over the vein-to-artery trait): the label cut of the specification (15 um, 0.205 mm2 of
  flow) is a cut of the average lumen. A **kept piece** is a drawn piece of 15 um of average lumen or more
  that has no pathway role.
- The **superficial slab** is taken by depth, as the chain's AngioVue and Triton presets cut it: the middle
  of a piece lies above the IPL/INL border of the layer file less 9 um. Not by bed label.
- Two parts read the role INDEX 0 as "drawn", because the colleagues' code does: the judge's flow solve
  (every piece of another index is solved) and, with `--trains-from flow`, `rbc.arcs`. In the networks at
  hand index 0 is "drawn vessel" and the two readings are the same pieces. A design that gives drawn pieces another index (a pathway role
  appended to the list, as `twigs.apply` does) gets those pieces solved as part of the bed, with the
  haematocrit of the bed: that is then a statement of the design, and the flow rows have to be read so.

No part reads the node table of the eye: a design may draw other vessels than the rows of the node table,
and every count is of what the network holds. (The tests hold the counts against the node table where the
two must agree.) The eye is grown only for the flow solve, which needs the demand of the tissue sites and
the pressures of the trees (`work/eyes/eye<seed>.pkl`, 6 to 10 s once).

## 3. The instrument, and how firm its rows are

The instrument is the chain of the continuity experiment (`OCTA/continuity/model/code/chainm.py`), called as
its `run_models.py` calls it, with its start values (overlap constant 0.32 / 0.50 on AngioVue / Triton, 8 looks
seen, saturated flow, no motion, the static noise of the specification), on the presets `angiovue_3mm`
(304 px, two volumes, one pair of repeats; real set: ROSE-1, training folders) and `triton_3mm` (320 px,
one volume, three pairs; real set: OCTAGON). Two forms:

- **VL**: the looks of a lumen by its height (one per 5 um and at least one: 1.3 for a capillary of 6.5 um)
  and the law of one look of the decorrelation estimate (the mean of P Weibull variates) at the coefficient
  of variation of four independent bands, 0.60 on the AngioVue and 0.35 on Triton.
- **VLB**: VL with red cells in single file as trains (spacing 20 um, cells 9 um, 1.3 mm/s).

VLB is in the full table because both forms together cost 1.5 times VL alone (the scene is built once), not
three times. The vessels of the trains are found from the wiring (`mh_pictures.vessel_arcs`), for every
network alike, whether its tables carry a flow or not: two designs are then read by one rule, and a picture
does not hang on a design's own solve of one field. The experiment took them from the flow of its tables
(`rbc.arcs`; `--trains-from flow` does the same), which cuts 52 of 22,300 vessels otherwise in sprouts 6001:
the picture is then another draw of the trains, not another picture. Tested (section 6): with the flow's
vessels the harness gives the experiment's VLB records again to the last digit; with the wiring's the record
looks like a fifth acquisition beside four. Seen there and not followed up: the record's free ends per mm
lie a little above the four acquisitions with the wiring's vessels on both devices (7.83 against 7.49 +-
0.07 on the AngioVue, 7.47 against 7.26 +- 0.14 on Triton), and on Triton the record reads more closed at
equal length (0.297 against 0.254 +- 0.014; on the AngioVue 0.261 against 0.260 +- 0.016). None of this is
beyond chance for eleven rows on two devices (the smallest probability of a row by itself is 0.03); a
dozen acquisitions of each kind would decide it. Hold VLB rows of this harness against VLB rows of this
harness.

**What the verification of the continuity experiment changes here**
(`OCTA/continuity/verify/verify_answer.md`, finished 16:46 on 3 December; read while this harness was built):

1. Its verdict lets both changes of the instrument stand for AngioVue and Triton "as start values of a fit".
   The AngioVue's 0.60 is confirmed on a real complex volume (0.61 to 0.64 with four bands). **Triton's 0.35
   has no derivation**: three pairs of four scans share scans and give 0.41 with four bands and about 0.86
   without a split spectrum; what Triton does between voxel and export is not known; the verification asks
   for a fit of this number together with the overlap constant and gives no value. The harness therefore
   keeps the experiment's 0.35 as its default, so that its Triton pictures are the experiment's (and equal
   its records to the last digit), says here that the number is open, and takes another with
   `--cv triton_3mm=VALUE`.
2. With the two changes a lone capillary is 22 % (AngioVue) and 13 % (Triton) dimmer against a wide vessel
   than the experiment E3 had fitted; the overlap constant has to be fitted again, and until then "the network
   changes cannot be judged by anything read at a fixed share of white". `--overlap DEVICE=VALUE` takes the
   fitted value when there is one.
3. The rater's closed share is a switch: 0.05 W of line level or 0.05 of beading takes it from 0.7 to 0.1.
4. The tracer's free ends are half a count of specks (32 to 60 % of them in real pictures are the two ends
   of a piece of up to four pixels), and in a bed of real mesh size they are blind to a missing wall.
5. The closed share at equal length is read from a curve over cuts 0.05 W apart; computed at the cut itself
   the real medians are 0.157 (OCTAGON; tabulated 0.158) and 0.076 (ROSE-1; tabulated 0.089). The harness
   uses the tabulated form on both sides (one code), as the experiment did; the superficial rows stand.
6. The numbers of the thin-twigs experiment are taken here as its own verification corrected them (25.4
   rows of 15 um and more on the 1.2 mm circle; "9 pairs" and "7 pairs" are no counts on a circle).
7. Its reading of the network side, passed on as its own: "a direction with one firm part: fewer long
   straight vessels of 12 to 20 um in the macula and a bed of the nerve fibre layer by the specification's
   own rule. The probe is no model."

**Which rows hang on the two open numbers** was measured here (`start_table.md`, sections 5 and 6; sprouts
6001 and the bed generator's eye 6001, two acquisitions each, form VL; "moved": by more than twice the SD of
one acquisition in both networks and in the same direction):

| | moved | not moved |
|---|---|---|
| AngioVue, overlap constant 0.32 -> 0.24 and -> 0.40 (a quarter less, a quarter more; no fit) | rater's closed share (0.31 / 0.18 / 0.11 in sprouts), the cut that leaves 15 mm/mm2, length of line at 0.5 W, floor level, tracer's free ends (4.6 / 6.5 / 8.9) | closed share at 15 mm/mm2, links at 14 mm/mm2, largest piece, alignment, beading, grain; spokes on the 1.2 mm circle 12.5 / 12.5 / 13.0 |
| Triton, CV of a look 0.35 -> 0.41 | rater's closed share (0.23 -> 0.14), the cut, length of line at 0.5 W, beading, floor level, tracer's free ends | closed share at 15 mm/mm2 (0.319 -> 0.294), links, largest piece, alignment, grain |
| Triton, CV of a look 0.35 -> 0.86 | all of the above and the closed share at 15 mm/mm2 (0.319 -> 0.187; real 0.158), the grain; beading 0.156 -> 0.251 (real 0.181), tracer's free ends 6.0 -> 27.6 (real 10.4); the links row is not given (its cut falls below 0.3 W) | largest piece, alignment (-0.16 at all three) |

So, measured in this harness: **hold a design first to the rows at equal length of line** (closed share at the
cut that leaves 15 mm/mm2, links at 14 mm/mm2, largest piece at 15 mm/mm2), **to the alignment and to the
spokes, and on the AngioVue first**. The rater's closed share, the cut, the length of line at 0.5 W, the
tracer, the floor and the counts of bright lines at a share of the plateau read brightness against white:
they move with the overlap constant by many SDs of an acquisition (the rater's share of one network
between 0.11 and 0.31). On Triton the rows at equal length hold from 0.35 to 0.41 and give way at 0.86: a
closed network then reads nearly open, while beading and the tracer's free ends leave the real range far on
the other side, and the spokes of sprouts on the 1.2 mm circle fall from 13.0 to 7.5; only the alignment and
the largest piece stayed. Until that number is fitted, a Triton row other than the alignment is weak
evidence about a network. This is why the quick mode renders the AngioVue.

## 4. The rows

Every picture row is measured on the superficial slab of one acquisition, by the code that measured the
real pictures; with two acquisitions (`--final`) a cell is their mean and both values follow in brackets.
"Real" is the median over the scans of the real set with the SD between eyes in brackets (continuity
measures) or the mean +- SD between pictures (the two counters), as the experiments give them. The real
pictures themselves were not opened by the harness: their numbers are the experiments' records, written by
the same functions that the harness calls on a rendered picture, and the harness's own call of those
functions gives the experiment's rendered records again to the last digit (section 6).

### 4.1 Pictures: the continuity measures

Code: `OCTA/continuity/real/code/run_measure.measure_scan` (regions by the measuring judge's rules: white,
wide vessels, avascular zone; the bed is measured in the ring of 0.5 to 1.4 mm about the centre of the zone,
wide vessels with a margin of 30 um left out), `cont_measures.py`, `tracer.py`; rows read with
`tables_m.value`. W is the 99th percentile of the grey of the picture. Real values:
`real_reference.json`, made by `mh_real.py` from
`OCTA/continuity/real/out/measured__real__rose1.jsonl` (ROSE-1, the 30 scans of the training folders; numbers
only; Ma et al. 2021) and `OCTA/continuity/real/out/measured__real__triton_3mm.jsonl` (OCTAGON, 36 eyes).
"SD" in the last column: of one acquisition, the range over the two devices and forms in `start_table.md`.

| Row | Definition | What it cannot say | SD |
|---|---|---|---|
| rater's closed share | Picture enlarged twice, cut at 0.4 W; of the dark ground the share in closed cells (4-connected dark components of 265 to 66,000 um2 that do not touch the frame). The whole picture. | A switch (section 3, item 3). It hangs on the display, the overlap constant and the CV of a look. | 0.007 to 0.025 |
| closed share at the cut that leaves 15 mm/mm2 of line | The same share on the native grid in the ring, read at the cut at which the line set (crest pixels at or above the cut) is 15 mm/mm2 long; a straight line between the two tabulated cuts on either side. | Free of the display and, within a quarter, of the overlap constant. It answers to small things: the curve is steep (section 3, item 5). | 0.010 to 0.023 |
| the cut that leaves 15 mm/mm2 (W) | That cut: how bright the lines are against white. | Hangs on the overlap constant, which is to be fitted again. | 0.001 to 0.004 |
| share of the line in links at 14 mm/mm2 | Of the line set at the cut that leaves 14 mm/mm2: the share of its length in stretches with a fork at both ends (read between the cuts 0.3, 0.4, 0.5 W). How the bright lines hang together. | Nothing when that cut lies outside 0.3 to 0.5 W (5 of the 30 ROSE-1 scans; every Triton picture at a CV of 0.86). | 0.008 to 0.027 |
| largest piece at 15 mm/mm2 | Share of the length of that line set in its largest connected piece. | Little on one eye: the SD between real eyes is 0.042 to 0.045 and one acquisition scatters by as much. | 0.015 to 0.056 |
| length of line at 0.5 W | Length of the line set at the cut 0.5 W over the area of the ring (mm/mm2): the bright end. | A fixed share of white. | 0.1 to 0.2 |
| alignment between strands | In blocks of 300 um, line set at 0.3 W: the signed root of the mean of cos 2(angle between two strands of a block), pairs of pixels of one strand left out; zero without order, positive when strands run along each other, negative when across. | SD between real eyes 0.10 to 0.13. The root makes small means look large: -0.16 is a mean of -0.027. | 0.010 to 0.061 |
| beading | Along strands of 15 px and more of 0.3 W and more: SD of the brightness less its running mean of 9 px, over the mean. | Sampling alone reads 0.02 to 0.04 on a smooth line turned against the grid. It hangs on the CV of a look more than on the network. | 0.002 to 0.004 |
| floor level, grain | 20th percentile in windows of 5 x 5 px, its median over the ring, over W; robust SD of the picture less its 3 x 3 median over the darker half, over W. | The floor is the instrument's (the static noise) and what the slab holds; by the experiment the AngioVue floor of the chain is too clean in the ring (0.025 to 0.031 against 0.042), whatever the network. | 0.001; 0.002 |
| tracer: free ends per mm | The line set at 0.25 W without twigs of one or two pixels and without pieces under the tracer's least length; pixels with one neighbour, per mm of traced line. | Section 3, item 4. Form VL gives 6 to 7 where VLB gives 7 to 10 on the same network. | 0.22 to 0.61 |

Two cells that are each the mean of two acquisitions differ by about one such SD by chance; less than twice
that between two designs is nothing (three times in quick mode, which has one acquisition). Four
acquisitions of sprouts 6001 on Triton in form VLB (`tests/test_pictures.py`) gave the same sizes.

### 4.2 Pictures: vessels on circles about the fovea

Two counters on the same picture, on circles of 0.6 / 0.8 / 1.0 / 1.2 mm about the centre of the avascular
zone, per whole circle. One acquisition scatters by 1 to 3 per circle (stand out, bright lines) and by 0.5 to
1.6 (spokes).

| Row | Definition | Real value from | What it cannot say |
|---|---|---|---|
| vessels that stand out (`OCTA/twigs/code/spokes.py`) | A crossing is a maximum of the grey along the circle; its line is followed 100 um each way; brightness and apparent width are the least of three thirds of that course; it stands out when its excess of brightness and of width over the crossings within 400 um, in their robust SDs, add up to 4 or more. | `OCTA/twigs/work/real_spokes.json` (OCTAGON 36, ROSE-1 training 30) | A count against the local bed: by the thin-twigs experiment it gave 16.3, 20.9 and 14.5 on the same trees in three designs, and 0.07 of the plateau in the brightness of thin vessels is a third to a half of the excess. The real values and the experiment's own renderings were counted on pictures of the judging renderer, so the count on a picture of the chain is new here. |
| spokes among all crossings (same file) | A crossing whose 200 um of course are straight (length over chord at most 1.03) and within 20 degrees of the radius, among all crossings. | the same | Misses dim thin spokes rather than invents them; a bed without direction gives half a spoke per circle (the experiment's statement). Did not move with the overlap constant here. |
| by apparent width on the 1.2 mm circle | Those that stand out, by full width at half height: under 22 / 22 to 26 / 26 to 30 / 30 to 36 / 36 um and more. | the same | The judging renderer widened a lumen of 12 um to 19.5 um and one of 25 um and more not at all (the experiment's statement); what the chain does to a width was not measured. |
| bright lines at or above T (`OCTA/twigs/verify/code/mycount.py`) | The same crossings by the verification's own tracker: the 20th percentile of the smoothed picture along 150 um of the ridge, over the 99th percentile of the picture, at least T = 0.50 or 0.60. No statistic of the bed enters. | `OCTA/twigs/verify/work/measured.jsonl` (OCTAGON 36, ROSE-1 training 30) | A fixed share of the plateau (section 3, item 2). T 0.50 lets thin bright lines in, T 0.60 counts wide bright vessels. |
| straight radial lines (same file) | Crossings whose ridge lies within 3 um rms of a line over 150 um and within 20 degrees of the radius. | the same | A wave of 8 um rms still reads "straight" in 0.28 of the cases (the verification's statement). |

### 4.3 Network (`mh_network.py`; read from the network alone)

| Row | Definition | Beside it | What it cannot say |
|---|---|---|---|
| drawn length in the superficial slab by lumen | Projected length of drawn pieces whose middle lies in the ring of 0.5 to 1.4 mm and in the slab, by the lumen the eye has (under 12, 12 to 15, 15 to 20, 20 to 25, 25 um and more), per mm2 of ring. With it: capillaries of the three beds in the slab (kind 3, not bed 0), the bed of the nerve fibre layer (not drawn, bed 0), other arterioles and venules that the network adds. The experiment's `net_calibre.py`, by role. | No measurement by lumen exists. The experiment's reading: 7 to 8 mm/mm2 of drawn vessel, most of 10 to 15 um, is what closes the picture; the nerve fibre bed should be about 2 mm/mm2 here by the specification's own rule. | Length is no picture: what a vessel looks like is the instrument's. The slab is the AngioVue and Triton cut. |
| drawn pieces across circles | Drawn pieces of the slab whose two ends lie on either side of the circle, by lumen (all; 15, 20, 25 um and more). | The vessels that stand out in real pictures (4.5 to 5.3 / 8.9 to 10.1 / 11.9 to 12.6 / 13.7 to 15.5), of which 9.6 look 26 um or wider on the outer circle. | A count of lumens is not a count of bright lines; a vessel that crosses a circle twice counts twice. |
| supplying vessels | Drawn vessels of the slab of 20 um and more where they cross the circle of 1.5 mm about the fovea towards their tips. | About nine pairs supply the parafovea (Yu 2010), seven pairs are obvious on a 3 x 3 mm scan (Bonnin 2015); both from abstracts (the bodies were not read), neither a count on a circle. | "Towards the tips" is found without the node table (below). The 20 um and the 1.5 mm are the verification's choice. |
| side branches per mm; generations per 1.2 mm | From the entry, the main course (at every fork the widest hanging drawn piece) for 1.2 mm or until nothing drawn hangs on it. A fork is a node of that course at which something leaves. Counted twice: forks with a drawn side branch; forks of any kind (a drawn branch, an arteriole or venule that the network adds, a capillary). Per mm: sum over the vessels over the length followed. | About 10 generations within 1.2 mm of an arteriole's length (Yu 2010, abstract). | **Assumed**: that a generation is a fork of the main course, and (second count) that a capillary or a tie that leaves the trunk is one. The abstract does not say. A fork of any kind depends on where a design hangs its beds. |
| Strahler orders | Order 1 where nothing of the kind hangs on a vessel, the highest order of what hangs on it, one more where two share the highest. Three numbers: the order at entry less the order where the course ends, among drawn vessels; the order at entry among drawn vessels; the order at entry when the network's own arterioles count (a tie is then the first order, as An 2020 orders upward from the capillaries). | 3.5 orders within 1.2 mm (Yu 2010); orders by lumen 8.4 / 10.9 / 17.9 / 31.5 um (An 2020). | **Assumed**: Horton-Strahler. Whether "3.5 orders within 1.2 mm" is the drop along a trunk or the orders an arteriole runs through down to its capillaries is not in the abstract; the first reading is the verification's (the node tables: 1.2), the second compares with the order at entry. A tree is known inside field and margin only: a branch that leaves counts as a tip (in sprouts 6001 every order equals the one counted on the whole eye). |
| labels: kept length, crossings, bifurcations | Kept pieces of the slab in the 3 x 3 mm field: projected length per mm2; proper crossings of a kept arterial with a kept venous piece (the thin-twigs `labels._crossings`); nodes at which three or more kept pieces meet, and nodes at which three or more drawn pieces meet of which one is kept. Also at a cut of 20 um. | ROSE-O: 4.4 mm/mm2 drawn 3 px or wider, 17.2 +- 8.4 crossings (39 images), 80.5 +- 18.5 bifurcations marked; OCTA-500: 2.8 mm/mm2 "large vessel" (published label statistics as the specification cites them; numbers only, the sets are not opened here). | Not one code for both sides: these are the labels a network implies by a cut of calibre, beside what graders marked on pictures. Not what the instrument model writes as visible. |
| pathway twigs per mm2 | Drawn pieces below the label cut where they leave a kept vessel, in the ring. | 9 to 11.6 feeding, 10 to 11 draining (An 2020, Cabral 2022): vessels of the third order. | The twigs of the node table have 10.5 to 15 um, the third order 17.9 um: not the same vessels (the verification's correction 3). |
| places | Nodes of drawn vessels in the field at which a vessel that is not drawn hangs, per mm2, and the share of them on drawn vessels under 15 and under 20 um of average lumen. | No measurement. The builder of the bed generator counted 90.5 % of the arterial places on arteries under 15 um (eight eyes; here 89 % for eye 6001). | How much a design leans on the thin drawn vessels; not flow. |
| ways (geometry) | For every piece of a bed in the field: the shortest way along vessels in space from a drawn artery to it and on to a drawn vein. Median, 95th percentile and longest over the length of the bed. Twice: in vessels that are not drawn only; and from kept artery to kept vein with the drawn pieces under 15 um as part of the way. | No measurement of a whole way; 447 um (178 to 817) from a feeding arteriole wider than 8 um to a capillary at the zone (Neriyanuri 2023b). | The shortest way is not the way of the blood (4.4 has that). |

**Which end of a vessel lies towards the root** is found without the node table: a connected part of the
drawn pieces of one kind is a part of a tree of the eye, and its lumen never grows away from the root, so its
root side is its free end with the widest lumen (between equal lumens the end nearer the edge of what is
saved); the network's own arterioles and venules then point away from the drawn ones. This holds for the
node table's vessels (all 5,343 arterial and 5,623 venous drawn pieces of sprouts 6001 come out as the
node table's parents have them). A design that draws vessels whose lumen grows towards the tips, or loops of
drawn vessels, breaks it; the row "pieces in no tree" of the result file says how many pieces the search
left out.

### 4.4 Flow (`mh_flow.py`)

The solve is the anatomy judge's `OCTA/round2/judging/anatomy/code/flow_solve.py`, run unchanged in a process
of its own: the solver and the boundary conditions of section 5.4 of the capillary specification as the
judge read them. Every piece of role index 0 is a vessel of the node table and is not solved; every other
piece is (Poiseuille, in vivo viscosity, haematocrit 0.36). A node where a solved piece touches a drawn vein
holds the pressure of the venous tree (18 mmHg at the disc, nominal flows); a node where one touches a drawn
artery receives the demand of the tissue that is nearer to it than to any other such node (the judge's one
reading; the specification hands the demand through its plan of places, which no network has). Its case A
is read. Targets and tolerances: section 7 of `OCTA/design/capillaries_spec.md`.

| Row | Definition | What it cannot say |
|---|---|---|
| F3 | Flow per capillary (mean per vessel between junctions, lumen under 10 um, not drawn) within 0.75 mm of the fovea, three beds; speed of red cells there (flow over the lumen less a cell-free layer of 0.9 um): mean and median. | A vessel that runs out of what is saved ends there; numbers are read in the middle of the field. |
| F4, F5 | Per bed, ring of 0.5 to 1.4 mm: SD over mean of the speed per vessel; share of the capillary length below a tenth of the mean speed of the bed. | By bed label. |
| F6 | Mean speed (by length) of the deep bed over that of the two beds above. | |
| F7 | The pressure the solve needs at the arterial roots, weighted by inflow: mean and the highest; beside it the pressure the arterial tree has there (62 mmHg at the disc, nominal flows) and the share of roots whose tree pressure lies below the solved one; the solved pressure above the nearest venous root, and what the trees leave there. | The inflows are given, so the pressures are what they must be: a high root is a place without a way wide enough, and the highest is one root. |
| F8 | Share of venous roots that give blood to the beds. | |
| way of the blood | From the solved flow of case A: 200,000 ways are followed down the flow from the drawn artery to the drawn vein (at a node a way takes a piece with its share of what leaves; the ways are spread over the roots by their inflow, one seeded generator steers them, so the same network gives the same numbers). Median and 95th percentile by share of the blood; the longest way whose every piece carries a millionth of the inflow (exact). | It is the way under these boundary conditions. The mean of the followed ways is held against the identity sum(flow x length) / inflow (0.998 in sprouts 6001). |

A probe has no flow rows: what it leaves out carries no flow of its own. A lumen, a place or the presence of
a vessel must not depend on a solve of one field; the harness solves to report and changes nothing.

### 4.5 Rules (`mh_rules.py`, `rules.py`)

A builder (a command) builds 3 mm at the fovea, 4 mm about (0.5, 0) and 3 mm about (0.137, -0.291) of one
eye, each in a process of its own with another hash seed; the fields are compared piece for piece where they
overlap with the judge's `same_tissue.compare` (a piece is a row of the segment table; the same when both
ends agree to 1 nm in x, y and depth; lumen to 1e-9 mm, kind, bed and role apart), over the field proper and
over field and margin. Rows: pieces of the 3 mm field proper; of them without the same piece in the other
field; with another lumen; with another label; the same three over field and margin; the largest count in
a field proper and over field and margin, over all comparisons; the fields that were built. `rules.py`
exits with 0 when the count in a field proper is 0. The built fields are deleted after the comparison.

What it cannot say: that a rule has a bounded reach (three fields are a demonstration, as the judge wrote);
anything about a flow solve of one field; that no generator with state is used (only that none shows in
these three fields and three hash seeds); and, with the first two fields alone (the judge's pair), nothing
about a lattice that hangs on the corner of the built box when its step divides 0.5 mm, because the corners
of that pair are 0.5 mm apart. `tests/test_rules.py` shows a toy builder of that kind passing the pair and
failing on the third field, which is why the third field is built by default.

## 5. What a probe is

`--probe` leaves pieces out of the drawing (`Scene.set_drawn`): `no_nfl` (pieces of bed 0 that are not
drawn), `drawnltNN` (drawn pieces whose lumen is under NN um), joined by "+". The probe of the study is
`no_nfl+drawnlt15`, the closest single combination the experiment found. A probe is no design: a wide
vessel ends where its thin continuation was taken, and what is left out carries no blood. It has picture
rows only.

## 6. Tests

`tests/run_tests.sh` runs them one after the other (17 minutes on the shared machine;
`tests/run_tests.sh quick` runs the first five in under a minute); every test writes its checks to
`tests/results/<test>.json` and ends with a status. The runs behind the numbers below:
`tests/results/run_tests.log` (all of them, 17:18 to 17:35 on 3 December) and `tests/results/last_tests.log`
(the three that were changed after it: `test_measure.py` and `test_pictures.py` on both devices).

| Test | What is known beforehand | Checks |
|---|---|---|
| `test_network.py` | A network built by hand (`tests/synthetic.py`: two trunks, twigs, a twig below the slab, two capillaries, a blind arteriole, a piece of nerve fibre bed; every length, crossing, fork, order, place and way counted by hand, one vessel stored tip first). On sprouts 6001: the thin-twigs `labels.py` counts, the verification's `network_circles` and `tree_tables`, the experiment's `net_calibre`, and the node table's own parents. | 120 of 120 |
| `test_flow.py` | The harness's rows against the judge's stored result for sprouts 6001; the solve run again from the harness against the stored one; the ways of the blood on small systems whose answer is known (two ways of different length that share the blood 3 : 1, a way that splits twice, a node that keeps half of what reaches it) and against the identity sum(flow x length) / inflow. | 65 of 65 |
| `test_pictures.py` (per device) | The experiment's records of rendered pictures (`continuity/model/out/models__<device>.jsonl`): form VL on the delivered network, form VLB and the probe under VLB on the experiment's network with the vessels from its flow must give them again to the last digit; the probe's mask is `run_models.drawn_mask`'s; a network with a flow in its tables is read by default as one without; with the vessels from the wiring the record has to look like a fifth acquisition beside four (t with three degrees of freedom, a level of 1 % for the eleven rows together; the values are stored). | 43 of 43 on each device |
| `test_real.py` | The real values that the experiments published (continuity model answer, thin-twigs log and its verification): `real_reference.json` built again from the records gives them; the ROSE-1 rows are the 30 of the training folders; the constants of the two forms are the experiment's. | 50 of 50 |
| `test_rules.py toy / sprouts / lobules` | A toy builder that is a function of the tissue passes; three that are not (a lattice that hangs on the corner of the box, a lumen that depends on the field, a lumen that depends on the order of the pieces) are caught, the first only by the third field. The prototypes of round 2: sprouts 6001 has no differing piece, lobules 6001 has 37 and 43 pieces without a partner, as the judge's records. | 10 of 10, 9 of 9, 9 of 9 |
| `test_table.py` | Made-up results with known acquisitions: a cell is their mean, the last column the pooled SD, an empty column is left out, no row adds rows up; the synthetic network's lengths as the table prints them. | 14 of 14 |
| `test_measure.py` | The command: what quick mode does, the same command again does nothing twice, a run cut before the network part is taken up there, another request is not answered with old pictures, the name carries probe and changed numbers, wrong arguments are refused before anything is measured. | 20 of 20 |
| `test_full.py` | The full table of sprouts 6001: every part is there, and pictures, network and flow equal the start table's first acquisition to the last digit (another process, the same seeds). Its seconds are the cost of section 7. | 13 of 13 |

Not tested: the colleagues' code itself (it is called unchanged; its own tests are its authors'); the real
pictures (not opened: the real values are the records'); whether the wiring's cut of the vessels shifts a
VLB row by a little against the flow's (section 3: it would take a dozen acquisitions of each kind); the
two options `--cv` and `--overlap` beyond their default, which gives the experiment's records.

One check failed when the tests were first run together and was wrong itself, not the harness: it asked
for the experiment's VLB record "within 4 SD of four acquisitions", which a fifth acquisition misses in 3 to
4 % of the cases, and one of 22 rows missed it (the tracer's free ends on the AngioVue: 7.83 against 7.49 +-
0.07 in those four, where the pairs of the start table differ by 0.5). It is now the t test described
above, and the same four acquisitions pass it (probability 0.03 for that row by itself, eleven rows).

## 7. Cost

One process, one thread, `nice -n 15`, on the shared machine at a load average of about 4; peak memory
1.5 GB (the scene of a device).

| what | seconds |
|---|---|
| quick mode (AngioVue, VL, one acquisition, network) | 50 (0.8 minutes; peak memory 1.1 GB) |
| the full table (both devices, VL and VLB, one acquisition; network; flow) | 144 (2.4 minutes: pictures 79 on the AngioVue and 58 on Triton, network 1, flow 5) |
| `--final` (two acquisitions) | 206 and 223 (measured with the rule test: 253 and 279) |
| the rule test (three fields by the builder and three comparisons) | 47 to 56 |
| a probe with `--final` (pictures only) | 183 to 190 |
| parts: a scene of a device about 30; an acquisition 6 to 13 (VL) or 15 to 25 (VLB); measuring a picture 2 to 3; network 1; flow 5 (8 more the first time an eye is grown) | |

The start table (four runs with `--final`, two with the rule test) took 15 minutes; the two sensitivities
of section 3 took 11.

## 8. Limits

- One eye (6001) and one field in the start table. A cell is one or two acquisitions; the SD of one
  acquisition is pooled from pairs (four degrees of freedom). The spread between eyes of a design is not
  in a table of one eye: run the command on several eyes and give their median and SD as the real column
  does.
- Quick mode is one acquisition: the closed share at equal length is then known to 0.02 on the AngioVue, and
  less than 0.06 between two designs is nothing. The two networks of the start table stand 0.18 and 0.20
  above the real value there.
- The instrument's two forms are start values of a fit that has not been made (section 3). The harness
  shows which rows hang on the open numbers; it fits nothing.
- The real values are the experiments' records, not measured again here: ROSE-1 training (30 scans) for
  the AngioVue, OCTAGON (36 eyes) for Triton. Both are 3 x 3 mm scans of adults; neither is the eye that a
  seed is. Giarratano's regions 31 to 55, the ROSE-1 test folders and OCTA-500 were not opened by anything
  here, and no ROSE picture is read, written or shown: the harness opens no real picture at all.
- Network and label rows stand beside published numbers, most of them read from abstracts by the colleagues
  (said row by row). "One code for both" holds for the picture rows only.
- The flow rows are those of one reading of the specification's boundary conditions (the judge's case A).
- The rule test is a demonstration on three fields of one eye.
- Statements of colleagues that nobody checked are named as theirs where they stand (the experiment's "eye
  6001 is the most closed of the four"; the widening of lumens by the judging renderer; half a spoke per
  circle in a bed without direction).
- Counts on circles by `spokes.py` were made on real pictures and on pictures of the judging renderer by
  their author; on pictures of the chain they are new, and nobody has looked whether the crossings that
  the counter marks there are vessels.

## 9. Files

```
README.md  start_table.md  log.md  real_reference.json
py.sh            the interpreter with paths, one thread, low priority
measure.py       the command                      rules.py        the rule test by itself
table.py         results side by side             start_table.py  start_table.md from out/
build_field.py   a field by a prototype's make    mh_real.py      real_reference.json from the records
mh_paths.py      where the colleagues' code lies; modules loaded by file
mh_net.py        the network as the harness reads it (drawn, kept, slab, ring)
mh_pictures.py   the chain in forms VL and VLB, probes, the measures on a picture
mh_network.py    lengths, circles, trees without a node table, branching, labels, places, ways
mh_flow.py       the judge's solve, rows F3 to F8, the ways of the blood
mh_rules.py      fields by a builder, compared piece for piece
mh_table.py      the table; the published numbers and their sources (PUBLISHED)
out/             the twelve results behind start_table.md (NAME.json, NAME.md: four of the table, four at
                 other coefficients of variation on Triton, four at other overlap constants on the
                 AngioVue) and the judge's flow results of the two networks (out/flow)
tests/           the tests, tests/results/ their checks
work/            the three queues and their logs (start_queue, cv_queue, overlap_queue), last_tests.sh, the copy
                 of the bed generator (bed_proto/proto), the grown eye 6001 (eyes/), and the rows of the
                 start table as a list (structured_rows.py, structured_rows.json)
```
