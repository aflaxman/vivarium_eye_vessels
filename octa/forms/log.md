# Running log: real layouts through the instrument with exchangeable forms (stage 1 of 3: the tool)

Folder: `octa/forms/` (code/, out/, sheets/, this log). Everything that reads ROSE-1 writes under
`octa/restricted/forms/` only. Clock: UTC, 3 December. One computation at a time, nice 15, one thread.

## 19:09 Start: what is on disk, what was read

- `octa/forms/` did not exist: a fresh start, no log to go on from. No `NOTE_FROM_THE_COORDINATOR_*` in it.
- Machine: load 6.6 to 7.2 on four processors.
- Read: `design/NOTE_instrument_amendment_1905.md` (whole); `design/instrument_spec.md` section 0 and 3.1 to
  3.8; `continuity/model/code/chainm.py` (whole), `chain2.py`, `chain_attack.py` (whole);
  `build_tracing_net.py`, `run_tracing.py`, `tracing_table.py`; `model_answer.md` (17) and section 7;
  `continuity/real/code/pictures.py`, `tracer.py`, `run_measure.py`, head and `measure_bed` of
  `cont_measures.py`; the judge's `measures.py` (wide vessels, ridges, grain); the renderer's
  `NOTE_FROM_THE_COORDINATOR_1905.md` and `_1816.md`, `update/README_final.md`, `LOG.md` from "The update of
  the afternoon" on.
- State of the renderer update: `update/update_final.md` and `README_final.md` still hold placeholders
  (@NAME@): not finished; `LOG.md` last entry 18:32. `update/octa_render.py` (md5 07f75f0f) has
  `NEW_FORMS = ("vl", "vlb")`: **no form "v"** (D17's looks with the law of I2) was built. The module in
  place (`render/octa_render.py`) is still version 1 (md5 11dfbbeb).

## 19:14 The fit and check parts, written before any fit

`code/splits.py` -> `out/splits.json` (the script refuses to write it a second time). Rules set without
looking at a picture: Giarratano 1 to 21 fit, 22 to 30 check (the task's); ROSE-1 training folder, sorted scan
numbers, every third (03, 06, ..., 30) check: 20 / 10; OCTAGON by subject (both eyes of a person on one side),
subject 3 of each age group check: 24 / 12 eyes; AROMA Good, numbered good000 ... as `run_measure.py` numbers
them (folder names are subject codes and stay out), sorted by eye code, every third check: 73 / 36.
Not checked: whether one person appears under two AROMA codes (all 109 codes are single).

## 19:26 The tool (`code/forms.py`) and the proof of the build on a small network

**Build.** On the renderer, version 2: `code/ref/octa_render_v2.py` is a copy of `render/update/octa_render.py`
(md5 07f75f0f; the update is still closing, so the copy is the fixed reference), `code/ref/octa_render_v1.py`
the snapshot of version 1 (md5 11dfbbeb). `forms.py` uses the renderer's constants, devices, normal fields,
floor and display as they are and has its own scene and projection: the scene keeps, per volume and cell,
the share of the beam over lumen at the four fine pixels round every A-scan (so the signal under ANY overlap
constant is one line, no filter), and the looks under any rule (painted and filtered once per rule). Choices
(`Form`): law (log-normal D4 / mean of P Weibull variates I2), CV, looks (`Looks`: d17, i1, light with
axial_um, per_look_um, offset), looks_max (number, or None = "follow": no limit and the tail under a lumen
down to the slab's lower border), overlap_b, speckle_depth_um, tail_weight (number or function of calibre).

**The light's rule** (written from the raw volume's check: "a stretch of L holds 0.4 + L / 6.9 um draws of a
four-band look, whatever the calibre"; without a split 2.2, 3.4, 5.9, 8.4 draws at 5, 9, 16, 23 um, which is
0.5 + L / 2.9 um): looks = max(1, offset + hypot(height, axial_um) / per_look_um). Start values AngioVue:
offset 0.4, 6.9 um per look, axial 10.7 um (a capillary of 6.5 um then stands over 12.5 um, the middle of the
9 to 16 um that were read: 2.2 looks; a lumen of 40 um 6.4). Without a split: 0.5, 2.9 um, axial 6 um
(assumed). Under "follow" the cells under a lumen carry w(calibre) x the largest noise-free signal above them,
where they are not lumen themselves, with a grain of their own and one look per `per_look_um`.

**Run**: `code/run.sh test_forms.py quick` (3 min 40 s; `out/test_forms_quick.json`). Network: the hand
tracings of nine regions as a network (`continuity/model/work/nets/tracing_0_3`, kind set to 3 so that the
renderer reads it), on angiovue_3mm, triton_3mm, plex_3mm, seeds 1 and 2.
**Result**: 30 comparisons, **0 pixels differ and the linear arrays are equal to the last bit** in every one:
D4 + D17 against version 1's "all" and version 2's "all"; I1 + I2 with the numbers of `Device.vl` against
version 2's "vl"; also with the speckle off and with the floor off.
- unit V under a correlation along depth (Monte Carlo of a column): Weibull 0.60, 8 looks: 1.960, 1.727, 1.557
  at 0, 11, 18 um; the amendment's 1.96, 1.72, 1.56. So the correlation along depth is the raw experiment's.
- the light's rule with (axial 0, 5 um per look, offset 0) is I1 and with offset 1 is D17: looks arrays equal,
  0 pixels of a picture differ.
- lone vessels at 50 um of depth, B 0.32, mean of 24 seeds (the noise-free signal of a 6.5 um capillary is
  0.782 of a wide vessel's in all):

| form | V | capillary 6.5 um | vessel 40 um | 60 um | capillary / 40 um |
|---|---|---|---|---|---|
| D4 0.45 + D17 | 1.741 | 0.559 V | 0.999 | 1.002 | 0.559 |
| I2 0.60 + D17 | 1.960 | 0.535 | 0.998 | 1.002 | 0.536 |
| I2 0.60 + I1 | 1.960 | 0.422 | 0.993 | 1.002 | 0.425 |
| I2 0.60 + I1, 11 um along depth | 1.727 | 0.407 | 0.985 | 0.999 | 0.413 |
| I2 0.60 + I1, 18 um | 1.557 | 0.424 | 0.986 | 1.001 | 0.430 |
| I2 0.60 + D17, 18 um | 1.557 | 0.561 | 0.994 | 0.995 | 0.565 |
| light, follow, tail by calibre | 1.891 | 0.564 | 0.993 | 1.077 | 0.568 |
| light, follow, tail 0.61 | 1.886 | 0.631 | 0.993 | 1.074 | 0.636 |

  The gains alone (no overlap law): 2.3 looks over 8: 0.714; 1.3 over 8: 0.574 (amendment: 0.71 to 0.79 and
  0.58 to 0.62).
**Reading**: the build is exact where it has to be. D17 against I1 moves a lone capillary by a quarter (0.536
against 0.425); the correlation along depth moves V by a fifth and the capillary over the plateau hardly
(0.425, 0.413, 0.430): what a correlation along depth changes in a picture is the grain, not the ratio. Under
"follow" a tail of one number (0.61) under a capillary brightens it by 12 % against a tail by calibre: the
one place where a superficial picture sees the tail's weight. Two checks of my own test failed and were the
test's fault (looks summed at an A-scan that is not on the axis); rewritten on the painted arrays.
Running (19:26): `test_forms.py full` (a whole network of a design, lobules 6001, AngioVue and Triton).

## 19:36 The proof of the build on a whole network of a design

**Run**: `code/run.sh test_forms.py full` (10 min 17 s; `out/test_forms_full.json`, `out/test_forms_full.log`): the
small network on three devices and `round2/lobules/networks/6001_fovea3mm` on angiovue_3mm and triton_3mm.
**Result**: 54 of 54 checks hold. On the whole network, seed 1: D4 + D17 against "all" of version 1 and of
version 2, I1 + I2 (the numbers of `Device.vl`: CV 0.60 / B 0.14 / P 1 on the AngioVue, 0.41 / 0.40 / P 3 on the
Triton) against "vl" of version 2, with the speckle off, with the floor off: 0 of 92,416 and 0 of 102,400 pixels
differ, the linear arrays are equal (largest difference 0.0 V), the plateau gain is the same. Looks of a lumen
summed over its cells on the painted arrays: D17 2.00, 2.30, 2.60, 3.80, 9.02 for 5, 6.5, 8, 14, 40 um (rule 2.00,
2.30, 2.60, 3.80, 9.00); I1 1.00, 1.30, 1.60, 2.80, 8.00; light (10.7 um, 6.9 um, 0.4) 2.12, 2.22, 2.34, 2.94, 6.40.
Cost: my scene of the whole network 80 s (the renderer's 60 to 70 s: I paint a third looks array and keep four
values per A-scan), then every other overlap constant costs 0.1 s instead of a new scene.
**Reading**: proven. What is not proven by a reference, because none exists: the form "follow", the
correlation along depth (checked against the amendment's three numbers only), the light's rule (checked
against the two rules it contains).

## 19:42 Layouts (`code/layouts.py`), their tests, the real statistics of the regions, the matched constant

**Built** (`out/layouts/<set>/`, for ROSE-1 `restricted/forms/layouts/rose1/`; tables of numbers
`out/layouts_<set>.json`):

| set | kind | layouts | line, mm/mm2 (median) | of it in wide strokes | lumen of wide pieces (median) |
|---|---|---|---|---|---|
| Giarratano 1 to 30 | hand | 30 | 26.8 | 0.92 | 15.6 um |
| Giarratano 1 to 30 | hand_blobs (the rule of build_tracing_net.py) | 30 | 26.8 | 4.61 | 11.1 um |
| Giarratano 1 to 30 | self (tracer) | 30 | 20.8 | 0 (regions: no wide vessels looked for) | - |
| ROSE-1 training, superficial | hand (thin_gt lines + thick_gt areas) | 30 | 10.3 | 5.88 | 8.0 um |
| ROSE-1 training, superficial | self | 30 | 15.4 | 0.55 | 38.2 um |
| ROSE-1 training, deep | hand (gt lines) | 30 | 1.1 | 0 | - |
| ROSE-1 training, deep | self | 30 | 19.4 | 0 | - |
| OCTAGON | self | 36 | 17.8 | 0.69 | 37.4 um |
| AROMA Good | self | 109 | 14.6 | 0.35 | 37.4 um |

**Found while building.**
- Giarratano: 13 % of the skeleton of a tracing is "wide" by build_tracing_net's rule (distance to the ground
  above 1.5 px), in 1,684 runs of 2 px (median); half of it in runs under 5 px. Those are forks and crossings
  (two strokes meeting), not vessels: read as lumens of 15.6 um they are bright knots. My rule: a wide stretch
  counts only from 8 px (80 um) of skeleton on (4 % of the skeleton); the old rule is kept as the kind
  "hand_blobs" and is one of the varied assumptions.
- **ROSE-1's deep hand labels are no layout of the deep slab**: 1.1 mm/mm2 of line (0.5 to 0.8 % of the pixels)
  where the tracer finds 19.4. For the deep slab only the tracer's layout can serve.
- ROSE-1's superficial labels: thin_gt holds the centre lines of ALL labelled vessels, thick_gt the area of the
  thicker ones (15 % of the pixels, strokes of 2.2 to 3 px: most of them arterioles and venules of 20 to 30 um
  apparent width, not trunks). The hand layout takes the thick strokes by their own skeleton and width and the
  thin lines outside them: 10.3 mm/mm2, less than the tracer's 15.4: the hand did not draw every capillary.
- The lumen of a wide vessel from a mask: the distance to the ground comes in steps of a pixel and reads a
  ragged edge at its nearest dent (planted lumens of 35 to 80 um came back 5 to 14 um too small). Replaced by
  area over length in a window of 9 px (`layouts.local_width_px`).
**Tests** (`code/run.sh test_layouts.py`, 15 s, `out/test_layouts.json`): 9 of 9.
- planted lumens through the instrument (straight vessels of 25 to 80 um among capillaries, base form, three
  seeds, then `self_layout` on the rendering): the judge's wide mask is 2.3, 0.3, 0.8, 1.1 um (AngioVue) and 5.9,
  1.6, 3.5, 3.3 um (Triton) NARROWER than lumens of 35, 45, 60, 80 um; `SELF_WIDENING_UM` = -2.0, lumens back within
  4 um. **A lumen of 25 um is not found as a wide vessel at all** (the judge's rule needs 35 um): in a
  self-layout every vessel under about 30 um is a traced line with the capillary's lumen.
- the tracer on renderings of four hand layouts (base form): 0.886 of its pixels lie on the layout's lines and
  0.927 of the layout's are found, at one pixel. So a self-layout of a rendering misses 7 % of what was
  rendered and adds 11 %.
- a tenth of the thin length removed: 0.101 to 0.104; "dimmest" raises the mean brightness of what is left by
  0.020 to 0.022 W.
- the cut at equal length: the line set at c* is within 1.7 % of 15 mm/mm2; a real region shown at 0.8 of its
  brightness moves cut_15 by 0.3 %, ends per mm 2.7 %, closed share 2.6 %, beading 1.2 %, ridge over W 1.7 %,
  floor level 0.4 %; the median run moves by 12.8 % (a median of a few short runs: a weak statistic, kept
  beside the weighted run).
**The matched constant** (`code/run.sh match_b.py`, 50 s, `out/matched_b.json`): mean of the picture before the
display at the pixels of the thin pieces, six Giarratano hand layouts (two OCTAGON self layouts), four seeds.
AngioVue: base (I2 0.60, D17, B 0.32) 0.444 V; I1 at B 0.32: 0.380 V; I1 reaches 0.444 V at **B = 0.158**.
Triton: base (I2 0.35, P 3, D17, B 0.50) 0.401 V; I1 at 0.50: 0.365; matched at **B = 0.378**.
**Reading**: these are the constants the renderer update's fit arrived at under I1 (0.14 and 0.40): its fall of
the overlap constant is I1 paid back, as the coordinator's note of 18:16 guessed, now shown on real layouts.
Whether a picture can tell (D17, 0.32) from (I1, 0.158) is the planted pair "i1_b" below.
Running (19:43): `run_planted.py giarratano hand` (21 fit regions, 22 s a region).

## 19:49 What regions can tell apart: the planted cases on Giarratano's hand layouts

**Question**: which of the open choices move which statistic on the 21 fit regions, against the spread between
acquisitions and between regions, and which choices look alike.
**Run**: `code/run.sh run_planted.py giarratano hand` (365 s; `out/planted__giarratano__hand.jsonl`, 966 rows: 21
regions x (11 forms + 10 changes of the layout) x 2 seeds, base 4 seeds), `run_real.py giarratano` (7 s),
`tell_apart.py giarratano hand` -> `out/tell_apart__giarratano__hand.md` (the whole table), `.json`. Base: I2
(one Weibull variate, CV 0.60), D17, 8 looks, B 0.32, no correlation along depth; floor and display of the
update's `vl` for the export "giarratano", the same for every case. Unit "SE": the standard error over the 21
regions of (real - rendered base), i.e. what a comparison with the real pictures has to live with.
**Result** (mean of case - base over the regions, in SE; "seen" from 3 SE):

| choice | statistics that see it | looks like | left after the look-alike |
|---|---|---|---|
| I1 for D17 at the same B (0.32) | ridges kept by the judge -8.0, length at 0.4 W -6.5, beading +5.6 / +4.0, closed share -3.9, ends per mm +3.2 | "follow" (-0.92) | under 3 SE |
| **I1 at the matched B (0.158) for D17 at 0.32** | **width of ridges +1.1 um (+4.6 SE); closed share at equal length -0.043 (-3.9 SE)**; brightness (cut +0.3, length +0.3, ridges over W +1.4) and beading (+0.2, +1.1) not at all | nothing | - |
| CV 0.45 for 0.60 | closed share +0.094 (+8.4), judge's beading -0.029 (-7.9), length at 0.4 W +7.7, beading -6.7, cut +3.7, ridges over W +3.6 | tail 0.61 under "follow" (+0.95) | -2.8 SE |
| looks_max 6 for 8 | nothing (largest 1.8 SE): a region has no wide vessel | - | - |
| 11 um / 18 um along depth | beading +5.9 / +7.4, judge's beading +5.7 / +7.4, length at 0.4 W -5.3 / -6.3, closed share -3.1 / -3.8, bead correlation at 1 px -3.1 / -3.3 | each other (0.99) | 1.5 SE: one direction, two amounts |
| log-normal for Weibull at CV 0.60 | length at 0.4 W -5.4, beading +5.1, ridges over W -3.5 | 11 um along depth (0.89) | -2.9 SE |
| B 0.24 for 0.32 | length at 0.4 W +3.2 | **lumen + 1 um (0.98)** | 0.7 SE |
| light's looks, limit 8 | length at 0.4 W +5.3, ridges over W +3.3 | "follow" (0.97) | 1.0 SE |
| follow (tail by calibre) | as the light's looks; closed share +3.2 | light's looks with the limit (0.97) | 1.1 SE: the follow part is not seen in a region |
| follow, tail 0.61 | closed share +0.199 (+17.9), length at 0.4 W +10.8, beading -8.1, ridges over W +7.1 | CV 0.45 (0.95) | +5.5 SE in the closed share |
| lumen of a capillary - 1 um / + 1 um | length at 0.4 W -6.4 / +4.7, ridges over W -3.8 / +3.4, cut -2.7 / +2.2 | B (0.98) | 1.0 SE |
| a tenth of the lines missing, at random / the dimmest | length at 0.3 W -1.6 / -1.5 mm/mm2 (-6.4 / -6.0), at 0.4 W -3.9; gaps per run -3.1 / -2.0; everything else under 2.5 SE (closed share +0.2 / +1.0, beading +1.5 / +1.1, ridges over W -0.7 / -0.5, width of ridges +0.4 / +0.1, ends per mm -1.8 / -1.9) | each other (0.96) | 1.6 SE |
| depth of the lines 30 for 50 um | bead correlation at 1 px -3.1; nothing else | - | - |
| the wide stretches (4 % of the line) as capillaries | length at 0.4 W +8.8, ridges over W +0.066 (+7.9), bead correlation -7.9, cut +5.2, floor +4.7 | wide lumen - 4 um (0.96) | -3.0 SE |
| forks as wide lumens (build_tracing_net's rule) | **bead correlation at 1 px +0.093 (+13.8)**, length at 0.4 W -4.9, judge's bead correlation +4.5, gaps per run -4.2, width of ridges +0.9 um (+3.8), ends per mm -3.8 | - | +7.4 SE |
| centre lines smoothed three times for once | nothing (largest 1.2 SE) | - | - |
| lumen of wide stretches -4 / +4 um | length at 0.4 W +4.6 / -5.6, ridges over W +3.9 / -3.9 | each other | - |

Spreads (base): cut 0.444 W, SD between acquisitions 0.009, between regions 0.040 rendered and 0.071 real, SD of
(real - base) 0.044; beading 0.212, 0.008, 0.012 / 0.025, 0.018; closed share 0.089, 0.048, 0.047 / 0.068, 0.051;
width of ridges 17.2 um, 0.3, 0.4 / 1.0, 1.1; ends per mm 29.0, 1.8, 4.8 / 4.1, 4.0.
**Reading.**
1. **D17 against I1 at a refitted constant is not a question of brightness or beading: both come back.** What
   is left are 1.1 um of ridge width (the lower constant widens the line) and the closed share at equal length
   (-0.043: I1 leaves the bed more open even when it is as bright). The width is also what the blur
   (`smooth_px`) was fitted on, and regions have nothing else that pins the blur; the closed share is moved by
   the CV (+8.4 SE) and the correlation along depth (-3.8), which beading pins. So on regions: decidable only
   together with the blur, the CV and the correlation along depth, and only by those two statistics.
2. The CV and the correlation along depth pull the same statistics in opposite directions (beading, length,
   closed share); the bead correlation at one pixel is the one that goes its own way (-3.3 SE at 18 um, +2.1 at
   CV 0.45). Together only.
3. **The overlap constant cannot be told from the lumen of a traced capillary**: +1 um of lumen is B lower by
   0.11. A fitted B is worth as much as the assumed 6.5 um.
4. A tenth of missing lines moves the length of line (and with it the cut for 15 mm/mm2 by -0.015 W, 1.6 SE)
   and little else: the statistics at equal length, the beading and the widths are safe against the hand not
   drawing every capillary.
5. In a region the picture's own white W is set by its few brightest structures, here the wide stretches:
   what one assumes of 4 % of the line moves "ridges over W" by 8 SE. Statistics over W on regions carry that
   assumption; the old rule (forks as wide lumens) made knots that a bead correlation sees at 14 SE.
Running (19:50): `run_real.py octagon` done (56 s); `run_planted.py octagon self limit=6 seeds=1`.

## 20:02 What whole pictures with wide vessels can tell apart: the planted cases on six OCTAGON self-layouts

**Question**: the same as at 19:49, where a picture has wide vessels (limit of looks, tail, grain of wide
vessels, V), on the Triton.
**Run**: `code/run.sh run_planted.py octagon self limit=6 seeds=1` (636 s, 119 s an eye; 22 rows an eye: 11 forms,
8 changes of the layout, base 3 seeds; `out/planted__octagon__self.jsonl`), `run_real.py octagon` (36 pictures, 56 s),
`tell_apart.py octagon self` -> `out/tell_apart__octagon__self.md`. Base: I2 (mean of three Weibull variates, CV
0.35), D17, 8 looks, B 0.50; matched constant for I1 0.378; CV low 0.26. Six eyes, one seed a case: thin.
**Result** (in SE of real - base over the six eyes):
- I1 at the matched constant: **nothing reaches 3 SE**; largest: judge's beading +0.004 (+2.8), width of ridges
  +0.2 um (+2.6), closed share -0.030 (-2.0). At the same constant: ridges kept -7.8, ends per mm +7.2.
- looks_max 6 for 8: **nothing** (ends per mm -2.8, ridges kept +2.7, V over W -2.1, grain of wide vessels +0.005
  = +1.0); it looks like a lower B (cosine 0.81).
- CV 0.26 for 0.35: judge's beading -0.014 (-9.7), ridges kept +6.7, ends per mm -5.8, gap depth +5.5; grain of
  wide vessels -0.010 (-2.0).
- 11 / 18 um along depth: judge's beading +0.010 / +0.015 (+7.2 / +10.6), **grain of wide vessels +0.011 / +0.021
  (+2.3 / +4.3)**, grain of the floor +4.4 at 18 um, ridges over V +3.4 at 18 um.
- B 0.375 for 0.50: ends per mm -8.1, ridges kept +6.7, length at 0.4 W +4.0, ridges over V +0.031 (+3.6).
- follow (tail by calibre) / follow with tail 0.61: judge's beading -6.4 / -10.9, gap depth +4.4 / +6.8, closed
  share +1.5 / +5.0, V over W +2.5 / +3.4, grain of wide vessels -1.1 / -1.3. The two differ by an amount (cosine
  0.98; 2.7 SE left in the closed share).
- lumen of a capillary -1 / +1 um: ridges kept -9.2 / +8.1, ends per mm +8.4 / -10.4, ridges over V -0.028 / +0.043
  (-3.2 / +4.9), cut -3.4 / +4.9. Width of ridges: +0.1 / -0.1 um.
- a tenth of the lines missing (random / dimmest): ends per mm -2.5 / -5.2, gap depth -3.9 / -3.0, gaps per run
  -2.9 / -3.7; length at 0.3 W -1.0 mm/mm2 (-2.0); the rest under 2 SE.
- depth of the lines 30 um: nothing. Wide lumens -4 / +4 um: V over W +0.015 / -0.013 (+6.8 / -5.8), width of wide
  vessels -0.5 / +1.8 um, floor.
- Spreads (base): ridges over V 0.431, SD between acquisitions 0.003, between eyes 0.012 rendered / 0.018 real,
  SD of (real - base) 0.021; judge's beading 0.170, 0.003, 0.001 / 0.003, 0.003; grain of wide vessels 0.054, 0.007,
  0.012 / 0.010, 0.012; width of ridges 16.9 um, 0.1, 0.1 / 0.2, 0.2.
**Reading.**
1. Only the beading of capillaries and the grain of wide vessels TOGETHER separate the CV from the
   correlation along depth: a lower CV lowers both (beading -8 %, grain -19 %), a correlation along depth
   raises both and the grain more (beading +9 %, grain +39 % at 18 um). That needs wide vessels: regions
   cannot do it.
2. The limit of looks is not decidable on a superficial picture at all: with 6 for 8 the plateau falls by 6 %
   in signal and nothing else happens; it is a brightness of capillaries over V, like B and like the lumen.
3. D17 against I1 at the matched constant: on whole pictures the planted difference is 0.2 um of ridge width
   and 0.004 of beading. **The rendered base is 3.3 um narrower in its ridges than the real pictures (16.9
   against 20.2 um) and 0.11 V dimmer (0.43 against 0.54 V)**: the misfit of the model on real layouts is ten
   times what the choice of looks moves. Until that is explained the choice cannot be read.
4. **A first sight of the grain-against-beading question on real layouts** (not a fit): rendered base has
   judge's beading 0.170 over a grain of 0.054 = 3.1; the real pictures of these eyes about 0.158 over 0.065 =
   2.4. On the probe networks the model's ratio was BELOW the real one (1.9 to 2.1 against 2.55). On real
   layouts it is above. So that miss of the networks' fits belongs at least in part to the networks (or to
   what a traced line adds to its own beading: next entry tests the layout without speckle).
Running (20:02): the first looks (Giarratano hand, self; OCTAGON self, eight eyes).

## 20:07 A first look, no fit: the three candidate forms at their start values beside the real pictures

**Question**: how do the specification's form (D17, log-normal look), the continuity experiment's (I1 + I2) and
the form that follows the light stand to real pictures when the layout is real and nothing is fitted?
**Run**: `code/run.sh first_look.py giarratano hand` (65 s), `giarratano self` (60 s), `octagon self limit=8 seeds=1`
(about 3 min); `first_look.py table` -> `out/first_look.md`, `.json`. Fit parts only (the check parts stay
unseen). Start values (`forms.candidates`): AngioVue D17: log-normal 0.45, 8 looks, B 0.32; I1 + I2: one Weibull
variate 0.60, 8 looks, B 0.32; light: the same law, looks 0.4 + hypot(height, 10.7 um) / 6.9 um, no limit, tail
by calibre. Triton: log-normal 0.30 / mean of three Weibull variates 0.35, B 0.50; light 0.5 + hypot(height, 6
um) / 2.9 um. One floor and display per export for all three (the update's `vl`).
**Result** (median over pictures; in brackets the mean of rendered - real in standard errors of that mean):

| | real | D17 (specification) | I1 + I2 | light, follow |
|---|---|---|---|---|
| **AngioVue, 21 regions, hand layouts** | | | | |
| cut that leaves 15 mm/mm2 (W) | 0.409 | 0.458 [+7.6] | 0.416 [+2.7] | 0.475 [+12.7] |
| ridges over W | 0.619 | 0.609 [+0.1] | 0.583 [-3.3] | 0.635 [+3.8] |
| beading along strands | 0.189 | 0.199 [+0.8] | 0.232 [+9.3] | 0.203 [+0.8] |
| judge's beading | 0.166 | 0.178 [+3.3] | 0.208 [+12.5] | 0.182 [+4.1] |
| bead correlation at 1 px | 0.344 | 0.268 [-7.1] | 0.271 [-6.6] | 0.262 [-6.9] |
| width of ridges (um) | 21.1 | 17.3 [-16.0] | 17.4 [-14.6] | 17.2 [-16.8] |
| free ends per mm at equal length | 23.0 | 28.9 [+6.1] | 31.5 [+10.2] | 28.2 [+5.2] |
| gaps per run; median gap (um) | 0.473; 19.7 | 0.597; 9.9 | 0.596; 9.9 | 0.600; 14.8 |
| closed share at equal length | 0.056 | 0.161 [+5.0] | 0.038 [-1.9] | 0.120 [+3.6] |
| floor level; grain (W) | 0.189; 0.048 | 0.179; 0.053 | 0.184; 0.054 | 0.179; 0.051 |
| **Triton, 8 eyes, tracer layouts** | | | | |
| ridges over V | 0.521 | 0.435 [-8.1] | 0.421 [-9.4] | 0.444 [-7.2] |
| cut that leaves 15 mm/mm2 (W) | 0.363 | 0.340 [-1.7] | 0.322 [-4.0] | 0.353 [-0.5] |
| beading along strands | 0.185 | 0.208 [+9.4] | 0.223 [+13.5] | 0.198 [+6.1] |
| judge's beading | 0.155 | 0.169 [+8.2] | 0.175 [+9.8] | 0.162 [+2.9] |
| grain of wide vessels | 0.064 | 0.040 [-4.2] | 0.039 [-3.6] | 0.040 [-5.1] |
| bead correlation at 1 px | 0.311 | 0.231 [-10.4] | 0.219 [-9.4] | 0.226 [-11.5] |
| width of ridges (um) | 20.0 | 16.9 [-61] | 17.1 [-34] | 16.9 [-67] |
| width of wide vessels (um) | 41.8 | 40.6 [-1.2] | 40.8 [-1.2] | 40.8 [-1.2] |
| free ends per mm at equal length | 25.7 | 35.5 [+25] | 38.2 [+41] | 33.9 [+20] |
| closed share at equal length | 0.104 | 0.078 [-1.6] | 0.034 [-5.2] | 0.085 [-0.9] |
| floor level; grain (W) | 0.183; 0.056 | 0.172; 0.056 | 0.171; 0.053 | 0.175; 0.056 |

On the tracer's layouts of the same 21 regions every form is brighter against W (cut 0.512 / 0.455 / 0.503): a
self-layout of a region has no wide stretch, so W is set by capillaries.
**Reading** (a look, not a verdict).
1. **What all three forms miss alike is larger than what sets them apart.** On both devices the rendered ridge
   is 3 to 4 um narrower than the real one (17 against 20 to 21 um), its beads are shorter (correlation at one
   pixel 0.22 to 0.27 against 0.31 to 0.34), and at equal length of line it has more free ends (+5 to +12 per
   mm) with more and shorter gaps. No candidate form holds the mending of that: a traced line rendered as one
   lumen of 6.5 um through beam and smoothing is 17 um wide whatever the looks. Candidates for the cause, none
   tested yet: more blur than `smooth_px` (which was fitted on networks), wider lumens of the traced lines, two
   capillaries where a hand drew one line. The case "blur+" (running) tests the first.
2. On the Triton the rendered capillaries are 0.08 to 0.10 V too dim and bead too much for the grain of the
   wide vessels (judge's beading over grain 4.1 to 4.5 rendered, 2.4 real): the opposite of what the fits on
   probe networks found. By the planted cases a correlation along depth is the one choice that raises the
   grain more than the beading.
3. Among the three: on the AngioVue I1 + I2 at CV 0.60 has the real brightness of the lines and the real
   closed share and beads far too much (0.232 against 0.189); D17 with the log-normal look at 0.45 and the
   light's form have the real beading and are too bright and too closed. This is the trade the planted cases
   predict (the CV, the looks and the constant pull the same statistics).
Running: the second queue (`code/queue2.sh`): blur+ and no_speckle, ROSE-1 (numbers only), table, sheet, blind.

## 20:10 Two cases added after the first look: more blur, and no speckle at all

**Question**: (a) does more smoothing after the merge give the width of ridges, the bead correlation and the
gaps that all three forms missed alike? (b) how much of the "beading" of a rendered layout is not speckle?
**Run**: `code/run.sh run_planted.py giarratano hand only=blur+,no_speckle` (43 s), the same on `octagon self limit=6
seeds=1`; `tell_apart.py` again (the two cases are columns of the tables now). blur+: `smooth_px` + 0.2 px (0.5 ->
0.7 on the AngioVue, 0.55 -> 0.75 on the Triton) under the base form; no_speckle: the base form with the speckle
off (floor and display stay).
**Result** (base -> case; real in brackets):

| statistic | Giarratano, base -> blur+ (real) | OCTAGON, base -> blur+ (real) | Giarratano, base -> no speckle | OCTAGON, base -> no speckle |
|---|---|---|---|---|
| width of ridges, um | 17.2 -> 20.7 (21.1) | 16.9 -> 19.5 (20.0) | 18.4 | 17.7 |
| bead correlation at 1 px | 0.277 -> 0.412 (0.334) | 0.224 -> 0.271 (0.313) | 0.262 | 0.227 |
| beading along strands | 0.212 -> 0.188 (0.197) | 0.210 -> 0.206 (0.180) | **0.166** | **0.198** |
| judge's beading | 0.191 -> 0.139 (0.168) | 0.170 -> 0.140 (0.155) | **0.111** | **0.145** |
| free ends per mm at equal length | 29.0 -> 24.2 (23.1) | 35.6 -> 34.7 (25.7) | 30.9 | 39.8 |
| median gap, um | 11.1 -> 17.5 (16.1) | 9.4 -> 17.7 (17.7) | 10.4 | 8.3 |
| floor level (W) | 0.181 -> 0.221 (0.180) | 0.168 -> 0.178 (0.180) | 0.259 | 0.237 |
| ridges over V | - | 0.431 -> 0.389 (0.522) | - | 0.545 |
| grain of wide vessels | - | 0.054 -> 0.034 (0.070) | - | **0.034** |
| closed share at equal length | 0.089 -> 0.120 (0.069) | 0.063 -> 0.041 (0.097) | 0.620 | 0.306 |

(real here: median of base + mean of real - base over the same pictures.)
**Reading.**
1. **0.2 px more smoothing closes 0.8 to 0.9 of the gap in the width of ridges on both devices** and moves the
   bead correlation and the gaps to or past the real values. It also takes a quarter off the judge's beading,
   a third off the grain of wide vessels and 0.04 V off the ridges, and on the AngioVue lifts the floor by
   0.04 W. So the blur is the strongest single lever on the statistics that no form could reach, and it
   moves the statistics the forms are decided on: `smooth_px` belongs with the numbers that are fitted
   together. Whether the real width IS blur (and not wider lumens, or two capillaries under one line) is not
   shown by this: the edge of wide vessels can say (`edge_check.py`, queued).
2. **Most of what the measures call beading on a real layout is not speckle.** With the speckle off the
   strand measure keeps 78 % (regions) and 94 % (whole Triton pictures) of its value, the judge's measure 58 %
   and 85 %, the grain of wide vessels 63 %. Forks, crossings, neighbours, the course of the line, the floor
   and the grey levels make it, and they are in the real picture too. In quadrature the speckle's part of the
   judge's beading on the Triton is 0.089 in the base and about 0.055 in the real pictures, and of the grain
   of wide vessels 0.042 and about 0.06 (a rough subtraction; a hypothesis until a fit shows it): on real layouts
   the model's capillaries bead too much for its plateaus, not too little.
   A CV fitted on beading therefore rests on a small difference of large numbers (CV 0.26 for 0.35 moved the
   judge's beading by 0.014 of 0.170).

## 20:22 A blind return of planted forms on the regions (`code/blind.py`)

**Question**: if pictures made with a KNOWN form stand in for the real ones, which forms does the comparison
return at the precision that a comparison with real pictures has? Above all: does a planted D17 come back as
D17 when the overlap constant AND the CV are free?
**Run**: `code/run.sh blind.py giarratano hand` (about 5 min; `out/blind__giarratano__hand.md`, `.json`, `.jsonl`).
Truths on the 21 fit layouts, seeds 11 and 12: T1 = I2 0.60, D17, B 0.32; T2 = I2 0.60, I1, B 0.158. Grid, seeds 1 and
2: looks (d17, i1) x B (0.10, 0.158, 0.24, 0.32, 0.45) x CV (0.45, 0.60) = 20 cells. A cell is rejected by a statistic
if the mean over the regions of (cell - truth) is 3 SE or more; SE = that of (real - rendered base) from 19:49.
17 statistics, each by itself; nothing summed.
**Result.**
- T1 (D17, 0.32, 0.60): not rejected: the truth, **and I1 at B 0.45 with CV 0.45**. Every other cell is rejected
  (I1 at 0.158 / 0.60 by the width of ridges +4.7 and the closed share -4.0; D17 at 0.24 / 0.60 by the length at
  0.4 W +4.4; D17 at 0.45 / 0.60 by the length -3.7).
- T2 (I1, 0.158, 0.60): not rejected: the truth and I1 at B 0.24 / 0.60. Every D17 cell of the grid is rejected (the
  nearest, D17 at 0.32 / 0.60, by the width of ridges -4.3, the ridges kept +3.6, the closed share +3.3). The
  grid has no CV above 0.60: by the symmetry of T1's twin a D17 with a higher CV and a lower constant may come
  back too; not run.
- At the planted pictures' own precision (no misfit of the model, 21 regions, two seeds) every wrong cell is
  rejected by 4 to 15 statistics, T1's twin by 6 (floor level +6.1 SE of the pairs the largest).
**Reading**: the measures do return a planted answer, and the fit code can be trusted that far. But at the
precision real pictures allow, **21 regions cannot tell D17 from I1 once the constant and the CV are both
free**: a planted D17 came back as "D17 at (0.32, 0.60) or I1 at (0.45, 0.45)". With the CV held, the two are
told apart by the width of ridges and the closed share. So the CV has to be pinned by something a region does
not have (the grain of wide vessels), and the blur by the edge of wide vessels, before the looks can be read.

## 20:25 Blur or lumen? The edge of wide vessels; the stroke of a ROSE-1 label; ROSE-1 in numbers; the sheet

**(a) `code/run.sh edge_check.py`** (six OCTAGON fit eyes, base form, seed 1; `out/edge_check.json`). Medians:

| | edge of wide vessels, 10 to 90 % (um) | width of wide vessels (um) | width of ridges (um) | ridges over V |
|---|---|---|---|---|
| real | 18.4 | 40.6 | 19.9 | 0.53 |
| rendered base | 16.3 | 40.0 | 17.0 | 0.43 |
| base, smooth_px + 0.2 px | 18.4 | 39.9 | 19.4 | 0.39 |
| base, every thin line a lumen of 9 um | 16.0 | 39.3 | 17.0 | 0.53 |

Reading: the edge of wide vessels, which the lumen of thin lines does not touch, says the same as the ridges:
on a real layout the Triton preset's blur is about 0.2 px short. A lumen of 9 um does nothing for the width
and gives the real brightness. So (a hypothesis from six eyes, not a fit): more blur for the widths, and
either wider lumens of what was traced or a lower constant for the brightness; more blur alone makes the
brightness worse (0.39). `wide_edge_um` is now a statistic of `stats.py` (added after the planted runs).

**(b) `code/run.sh rose_stroke.py`** (20 ROSE-1 fit scans, numbers only; `out/rose_stroke.json`): 98 % of the
judge's wide skeleton lies within 2 px of a stroke marked by area; there the hand's stroke is 34.1 um wide
(median) and the vessel at half height 36.1 um: the stroke is 1.7 um narrower (quartiles -9.7 to +4.6). So a
ROSE-1 area stroke is the vessel as it looks, and its lumen is stroke + 4 um (`AREA_WIDENING_UM` = -4), not
stroke - 14 um as for Giarratano's pen. The layouts were rebuilt (wide lumen 25.9 um median; before 8.0 um, kept
as the kind "hand_w14"). With 14 um the rendered scans had no wide vessel that the judge's rule accepts.

**(c) ROSE-1 in numbers** (six fit scans, one seed, the three candidates; `out/first_look.md`; no picture
written): on the hand layouts (10.3 mm/mm2 of line) the rendered scans are too empty: cut for 15 mm/mm2 0.185 to
0.188 W (real 0.335), floor level 0.087 to 0.090 W (0.141), **floor grain 0.020 to 0.021 W (0.042)**; width of wide
vessels 41.2 to 41.9 um (42.9), width of ridges 20.0 to 21.5 um (20.5), grain of wide vessels 0.107 to 0.113
(0.095), ridges over V 0.43 to 0.51 (0.553). On the tracer's layouts (15.4 mm/mm2): cut 0.292 to 0.357 (0.335),
ridges over V 0.376 to 0.457 (0.553), judge's beading 0.191 / 0.218 / 0.196 (0.180), grain of wide vessels 0.106 to
0.111 (0.095), width of ridges 16.9 to 17.1 um (20.5), floor grain 0.030 to 0.033 (0.042).
Reading: the floor between lines follows what the layout holds: 0.020 with 10 mm/mm2 of line, 0.031 with 15,
0.042 real. A hypothesis for point (4) of the open list: part of the real floor's level and grain is dim
capillaries that neither hand nor tracer draws. The ridges of the hand layouts are as wide as real ones
because vessels of 15 to 30 um are in them with their own lumens.

**(d) The sheet** (`sheets/first_look.png`; Giarratano fit regions 1 to 4 and parts of two OCTAGON fit eyes; real,
layout, three forms). What the eye sees before any number: the real pictures hold vessels of every calibre
between a capillary and a trunk, bright and three to four pixels wide; the tracer's layout knows two kinds
(a line of 6.5 um, and the few vessels over 35 um that the judge's rule finds), and Giarratano's pen drew a
venule with the same stroke as a capillary. So the renderings are an even fine mesh with a few thick
vessels, sharper and thinner-lined than the real pictures, and the three forms are hard to tell apart by
eye. **The lumen of the traced lines, not the form of the looks, is the first thing wrong.** For the next
stage: give every traced stretch a lumen from the width of its own ridge in the real picture (the excess over
the picture's typical ridge, so that the unknown blur cancels); not built.

## 20:44 A lumen for every traced stretch from the width of its own ridge (`layouts.width_lumens`, `code/width_lumens.py`)

**Question**: the sheet shows that the layouts lack every calibre between a capillary and a trunk. Can the
picture's own ridge widths give the traced stretches their lumens, does that return planted lumens, and what
does it do to the first look?
**Rule**: for every thin stretch (fork to fork, 4 px and more) the width at half height of the picture's mean
profile across it (the judge's rule for a thin line; a profile about every pixel, made symmetric); the
picture's typical ridge is the median of those widths by length; a stretch whose width exceeds it by 2 um or
more gets the lumen that the model gives that EXCESS (so that a blur the model lacks cancels); the others
stay capillaries of 6.5 um.
**Runs.**
- `width_lumens.py curve` (7 s; `out/width_curve.json`): straight vessels of 6.5 to 30 um, base form, four seeds.
  Width: AngioVue 14.7, 15.5, 17.5, 18.5, 20.4, 22.9, 25.5, 28.3, 31.6 um for 6.5, 8, 10, 12, 15, 18, 22, 26, 30 um of
  lumen; Triton 12.9 to 29.2. Excess over the capillary 0.7, 2.8, 3.7, 5.7, 8.2, 10.8, 13.5, 16.8 um (AngioVue);
  with 0.2 px more blur 0.8, 2.6, 3.5, 4.9, 7.0, 9.0, 11.3, 14.3: the excess of a lumen of 22 um shrinks by 1.8 um.
  (A first run gave a curve that was not monotone: my planted vessels were one piece each, so one profile
  each. The function now takes a profile about every pixel of a piece.)
- `width_lumens.py test` (52 s; `out/test_width_lumens.json`): six Giarratano hand layouts and two OCTAGON
  self-layouts, a quarter of the thin stretches given 10, 14, 18 or 24 um, rendered (base form, seed 1), read
  back with the curve of the preset's blur. Median read (share read as a capillary):

  | planted | AngioVue | AngioVue, picture with 0.2 px more blur | Triton | Triton, 0.2 px more blur |
  |---|---|---|---|---|
  | 6.5 um | 6.5 (0.89) | 6.5 (0.82) | 6.5 (0.84) | 6.5 (0.78) |
  | 10 um | 6.5 (0.84) | 6.5 (0.82) | 6.5 (0.85) | 6.5 (0.86) |
  | 14 um | 12.4 (0.09) | 11.4 (0.14) | 9.9 (0.40) | 6.5 (0.64) |
  | 18 um | 16.0 (0.02) | 14.1 (0.02) | 14.7 (0.01) | 12.1 (0.15) |
  | 24 um | 21.7 (0.04) | 18.6 (0.04) | 19.9 (0.00) | 16.6 (0.00) |

  So lumens of 14 um and more come back 1.6 to 4 um low (2.6 to 7.5 um low if the picture is blurrier than
  the model), a lumen of 10 um is not seen, and 11 to 22 % of the capillary pieces are read as over 9 um.
- `width_lumens.py apply` on the real pictures (kinds "hand_w", "self_w"; ROSE-1 under restricted): typical
  ridge 21.2 um (Giarratano), 22.3 (OCTAGON), 23.0 (ROSE-1); of the thin length 25 / 30 / 30 % get a lumen over 9
  um, 12 / 16 / 14 % over 15 um, 3.6 / 3.3 / 2.7 % over 25 um; mean lumen of the thin lines 9.0 / 9.5 / 9.3 um. (By
  the test up to half of the "over 9 um" may be capillaries read fat.)
- First look again on these layouts (`first_look.py giarratano hand_w`, `octagon self_w limit=8 seeds=1`, `rose1
  self_w limit=6 seeds=1`; `out/first_look.md`). Median, 6.5 um for every line -> lumens from widths (real):

  | | D17 (specification) | I1 + I2 | light, follow |
  |---|---|---|---|
  | **Triton, 8 eyes**: ridges over V (0.521) | 0.435 -> 0.522 | 0.421 -> 0.527 | 0.444 -> 0.505 |
  | judge's beading (0.155) | 0.169 -> 0.155 | 0.175 -> 0.165 | 0.162 -> 0.148 |
  | grain of wide vessels (0.064) | 0.040 -> 0.059 | 0.039 -> 0.051 | 0.040 -> 0.047 |
  | closed share at equal length (0.104) | 0.078 -> 0.109 | 0.034 -> 0.073 | 0.085 -> 0.108 |
  | free ends per mm (25.7) | 35.5 -> 28.6 | 38.2 -> 30.7 | 33.9 -> 27.7 |
  | width of ridges, um (20.0) | 16.9 -> 18.7 | 17.1 -> 18.8 | 16.9 -> 18.6 |
  | bead correlation at 1 px (0.311) | 0.231 -> 0.374 | 0.219 -> 0.369 | 0.226 -> 0.381 |
  | cut for 15 mm/mm2 (0.363) | 0.340 -> 0.342 | 0.322 -> 0.329 | 0.353 -> 0.354 |
  | **AngioVue, 21 regions**: cut for 15 mm/mm2 (0.409) | 0.458 -> 0.397 | 0.416 -> 0.351 | 0.475 -> 0.422 |
  | judge's beading (0.166) | 0.178 -> 0.171 | 0.208 -> 0.184 | 0.182 -> 0.168 |
  | free ends per mm (23.0) | 28.9 -> 20.9 | 31.5 -> 23.6 | 28.2 -> 21.9 |
  | width of ridges, um (21.1) | 17.3 -> 19.6 | 17.4 -> 20.1 | 17.2 -> 19.5 |
  | closed share at equal length (0.056) | 0.161 -> 0.169 | 0.038 -> 0.078 | 0.120 -> 0.141 |
  | bead correlation at 1 px (0.344) | 0.268 -> 0.396 | 0.271 -> 0.402 | 0.262 -> 0.381 |
  | floor level, W (0.189) | 0.179 -> 0.159 | 0.184 -> 0.157 | 0.179 -> 0.163 |
  | **ROSE-1, 6 scans (numbers)**: ridges over V (0.553) | 0.437 -> 0.475 | 0.376 -> 0.439 | 0.457 -> 0.493 |
  | width of ridges, um (20.5) | 16.9 -> 18.1 | 17.1 -> 18.9 | 16.9 -> 18.0 |
  | bead correlation at 1 px (0.331) | 0.240 -> 0.344 | 0.240 -> 0.347 | 0.243 -> 0.332 |

**Reading.** With lumens from the pictures' own ridge widths, and no instrument number touched, about half of
the gap in the width of ridges and most of the gap in brightness, free ends, gaps and (Triton) grain and
closed share are gone, and the forms then stand apart more clearly at their start values: on the Triton the
specification's form is within one standard error of the real value in ridges over V, judge's beading, grain
of wide vessels, closed share and gaps per run, I1 + I2 beads too much (0.165 against 0.155, strands 0.217
against 0.185), the light's form too little (0.148). What stays wrong for all three: the ridges are still 1.3
to 2.4 um too narrow (a blur: the edge check), the bead correlation now overshoots (lumens that step from
stretch to stretch), the floor of the regions is too low over W. Limits: the widths ARE the picture's, so the
width of ridges is no test any more; brightness and beading are; the rule reads 11 to 22 % of capillaries
fat and wide lumens low; nothing is fitted; six to eight scans. **This is a look that says which layout the
fits of stage 2 should stand on, not which form is right.**

## 20:55 The planted cases again, on the layouts with lumens from ridge widths (Giarratano, hand_w)

**Question**: do the verdicts of 19:49 hold on the layouts the next stage should use, and how large are the
planted differences in the SE of those layouts?
**Run**: `code/queue6.sh`: `run_planted.py giarratano hand_w` (607 s; 21 fit regions, two seeds a case; "lumen-1 / +1"
now shift every thin lumen by 1 um, `layouts.shift_capillary`), `tell_apart.py giarratano hand_w` ->
`out/tell_apart__giarratano__hand_w.md`. The matched constant for I1 is the one of the first layouts (0.158).
**Result.** The base on these layouts against the real regions (mean of real - base; first layouts -> these):
cut -0.058 -> +0.008 W; length at 0.4 W -3.4 -> +1.0 mm/mm2; width of ridges +3.9 -> +1.4 um; free ends per mm -5.9 ->
+0.5; judge's beading -0.023 -> -0.007; gap depth -0.040 -> -0.004; but bead correlation +0.057 -> -0.060, closed
share -0.020 -> -0.040, floor level -0.001 -> +0.025 W. The SD of (real - base) falls: cut 0.044 -> 0.031, length
1.47 -> 0.96, width 1.11 -> 0.63 um, ends 4.0 -> 3.0 (the layouts follow their regions more closely), so a SE is
smaller: cut 0.0068, width 0.14 um, judge's beading 0.0035.
Planted, in these SE: I1 at the matched constant: **width of ridges +1.4 um (+10.3)**, length at 0.4 W +5.0, floor
level +4.0, closed share -2.5, beading -0.7 / +0.8. CV 0.45 for 0.60: length +11.9, judge's beading -7.1, closed
share +6.4, beading -5.5. 18 um along depth: judge's beading +8.7, beading +5.3, bead correlation -5.2. B 0.24: length
+7.3, width +3.6, cut +3.3; it looks like lumen + 1 um (0.97). looks_max 6: nothing. Log-normal for Weibull:
looks like a higher CV (-0.95 with CV low; 3.3 SE left in the closed share). Tail 0.61 under "follow" against by
calibre: one direction (0.98), 4.1 SE left in the judge's beading. Wide stretches -4 / +4 um: nothing now (W is
no longer set by them alone). smooth_px + 0.2: width +3.5 um (+25), bead correlation +13.0, judge's beading -12.0,
floor +9.2, ends per mm -6.5.
**Reading**: the look-alikes are the same as on the first layouts (constant and lumen; CV, depth and law;
the limit of looks unseen). What changed: with layouts that follow the regions more closely the width of
ridges is measured to 0.14 um, so D17 against I1 at a refitted constant is a 10 SE difference in the width of
ridges, and the width is exactly what the blur moves (25 SE for 0.2 px). The two can be separated only if the
blur is pinned elsewhere: by the edge of wide vessels, which regions do not have.
Running: `blind.py giarratano hand_w wide` (CV 0.45, 0.60, 0.75), then `run_planted.py octagon self_w limit=6 seeds=1`.

## 21:06 The blind return again on the layouts with lumens from widths, with a third CV

**Run**: `code/run.sh blind.py giarratano hand_w wide` (about 10 min; `out/blind__giarratano__hand_w.md`): truths as at
20:22, grid looks (d17, i1) x B (0.10, 0.158, 0.24, 0.32, 0.45) x CV (0.45, 0.60, 0.75) = 30 cells; SE of (real -
rendered base) on these layouts.
**Result.** T1 (D17, 0.32, 0.60): only the truth is not rejected. Its twin of 20:22, I1 at (0.45, 0.45), is rejected
by three statistics: length at 0.4 W -4.6, judge's beading -3.3, bead correlation +3.2. T2 (I1, 0.158, 0.60): only
the truth is not rejected; the nearest cell of the other form, D17 at (0.158, 0.75), is rejected by one
statistic, the judge's beading (+3.2 SE); D17 at (0.24, 0.75) by five (+4.2 the largest).
**Reading**: the D17 twin of an I1 truth lies where the symmetry said: the same constant and a higher CV. On
layouts that follow their regions more closely the two forms are told apart, by a hair (3.2 to 4.6 SE in one
to three statistics) and on a coarse grid; a finer grid may hold a twin that passes. The better the layout,
the more the pictures tell; the choice of looks stays tied to the CV, the constant and the blur.

## 21:09 The tests again on the final files; the last run

`code/run.sh test_forms.py quick` on the final `forms.py` (md5 39a65edd; after the full proof the layout class had
gained the field `per_piece`): 44 of 44 checks, 30 comparisons, 0 pixels differ (183 s). `test_layouts.py`: 9 of 9.
The queue was stopped before its last job so that the tests could run alone; that job
(`run_planted.py octagon self_w limit=6 seeds=1`) was started again at 21:09.

## 21:26 The planted cases on four OCTAGON eyes with lumens from widths; the second sheet; state at the end of stage 1

**Run**: `code/run.sh run_planted.py octagon self_w limit=6 seeds=1`, stopped by me after four eyes (874 s; the
machine's load had risen to 10 and an eye took 220 s; `out/planted__octagon__self_w.jsonl` holds four whole eyes,
the same command goes on where it stopped); `tell_apart.py octagon self_w` -> `out/tell_apart__octagon__self_w.md`.
Four eyes and one seed: the SE of four eyes is not to be trusted (V over W has an SD of real - base of 0.002
there); I read the differences themselves.
**Result.** The base (I2 mean of three at 0.35, D17, B 0.50) against the real pictures (mean of real - base; six
eyes with one lumen -> four eyes with lumens from widths): ridges over V +0.091 -> -0.002; judge's beading -0.015 ->
-0.003; grain of wide vessels +0.016 -> -0.003; closed share +0.034 -> +0.003; gap depth -0.024 -> +0.005; free ends
per mm -9.9 -> -2.7; width of ridges +3.1 -> +1.3 um; bead correlation +0.089 -> -0.067; cut +0.028 -> +0.026 W.
Planted, as differences from the base: I1 at the matched constant: width of ridges +0.27 um, all else within
0.004. CV 0.26: judge's beading -0.015, grain of wide vessels -0.016 (of 0.062). 18 um along depth: judge's beading
+0.018, grain +0.033, V over W -0.024. **looks_max 6: grain of wide vessels +0.009, V over W -0.015, judge's beading
0.000.** Follow: grain -0.014, V over W +0.018, judge's beading -0.009; with tail 0.61: -0.015, +0.017, -0.013, closed
share +0.046. smooth_px + 0.2: width +2.9 um, grain -0.028, judge's beading -0.027, V over W +0.033.
**Reading**: on the Triton too the layouts with lumens from widths put the base on the real values of
brightness, beading, grain and closed share without a fit. The limit of looks does leave a trace on a scan:
6 for 8 raises the grain of wide vessels by a seventh and lowers V over W and leaves the capillaries' beading
alone, where a correlation along depth raises grain and beading together; on six eyes with one lumen that
trace was 1.0 and 2.1 SE. So the verdict "not decidable" for looks_max holds for regions; on scans it is
"small, and only together with the correlation along depth"; whether 24 eyes carry it is for stage 2.
A fault of `tell_apart.py` found here and mended: a statistic without any spread over the pictures (median gap
on four eyes) had a SE of 0 and spoiled the look-alike table; such a statistic is now left out.
**Sheets**: `sheets/first_look.png` (one lumen) and `sheets/first_look_w.png` (lumens from widths; blue in the
layout). By eye (an AI model's, weak evidence): with lumens from widths the Triton renderings have the
arterioles and venules of the real pictures and are hard to tell from them at a glance but for their sharper,
thinner capillaries; in the regions the fat stretches come out as short bright pieces where the real vessel
is one long band (the rule reads stretch by stretch), and the three forms still look alike.

**State.** Done: tool and proof (again on the final files at 21:09); layouts of every set (ROSE-1 under
`octa/restricted/forms/`); statistics; planted tables on Giarratano (hand, hand_w) and OCTAGON (self six eyes,
self_w four eyes); blind return (hand, hand_w); first look (tables, two sheets); `tool_answer.md`.
Nothing is running. Next (stage 2), in this order: (1) the joint fit needs `smooth_px` in it, with
`wide_edge_um` as its statistic, on scans; (2) fit on the layouts with lumens from widths (hand_w, self_w) and
carry the lumen as a nuisance (+-1 um); (3) pin the CV and the correlation along depth by beading against the
grain of wide vessels on scans, then read the looks from the width of ridges and the closed share; (4) the
check parts are untouched.
