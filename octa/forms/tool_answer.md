# Real layouts through the instrument: the tool, and what it can tell apart (stage 1 of 3)

3 December 2026, 19:09 to 21:30 UTC. Written by the agent that did the work (an AI model). Every run with its
numbers is in `log.md`; all paths below are under
`/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/forms/`
unless they begin with `octa/`. No number of the instrument was fitted. Two numbers of the layout rules were
measured: the judge's wide mask against planted lumens (-2 um) and the ROSE-1 area stroke against the
half-height width of the vessel under it on the 20 fit scans (-4 um). No test part was opened (Giarratano 31
to 55, the ROSE-1 test folder, OCTA-500). No coordinator's note lay in the folder at the start, before the runs, or
before this text was written.

## 0. In short

1. **The tool is built and exact.** `code/forms.py` renders a layout (centre lines with a lumen and a depth
   each) as a superficial-slab picture of a device with every open choice as an argument. With D4 and D17 it
   gives version 1's form "all", with I1 and I2 version 2's form "vl": 0 pixels differ and the linear arrays
   are equal to the last bit, in 40 comparisons (a small network on three devices, a whole network of a
   design on two).
2. **Layouts exist for every set**, with the fit and check parts written before any fit: hand layouts of
   Giarratano's regions 1 to 30 and of the 30 ROSE-1 training scans, tracer layouts of both, of OCTAGON (36) and
   of AROMA Good (109).
3. **What these pictures can decide** (section 5): the CV and the correlation along depth, but only together
   and only where a picture has wide vessels; the tail's weight under a capillary, only in the form that
   follows the light; the blur, by the edge of wide vessels. **What they cannot**: the limit of looks (not in a
   region; on a scan a small trace in the grain of wide vessels and V over W, under 3 SE on six eyes); the
   overlap constant apart from the lumen of a traced capillary (1 um of
   lumen is 0.11 of the constant). **D17 against I1 is at the edge**: with the constant refitted the two differ
   by the width of ridges (+1.1 to +1.4 um under I1) and the closed share, not by brightness or beading; with
   the CV free as well, on the layouts with one lumen a planted D17 came back as "D17 at (B 0.32, CV 0.60) or I1
   at (0.45, 0.45)"; on the better layouts of point 5 the nearest twin of the other form is rejected by one to
   three statistics at 3.2 to 4.6 SE, on a grid with steps of 0.15 in the CV. And the width of ridges, the
   strongest of those statistics, is what the blur moves.
4. **The first look says something else is wrong first** (section 6). On real layouts with one lumen of 6.5
   um for every traced line all three candidate forms render ridges 3 to 4 um narrower than the real ones (17
   against 20 to 21 um), with shorter beads and more free ends at equal length, and on the Triton 0.08 to 0.10
   V too dim. Two causes were tested. (a) The layouts know only a capillary and vessels over 35 um, where a
   real picture has every calibre between (the sheet). (b) The blur: 0.2 px more smoothing closes 0.8 to 0.9
   of the gap in width, and the edge of real wide vessels is as soft as that (18.4 um against 16.3 rendered).
5. **A first mending of (a) is built and tested** (`layouts.width_lumens`): every traced stretch gets a lumen
   from the excess of its own ridge width over the picture's typical ridge. Planted lumens of 14 to 24 um
   come back 1.6 to 4 um low, 10 um is not seen, 11 to 22 % of capillaries are read fat. On such layouts,
   with no instrument number touched, the Triton's specification form is within one standard error of the
   real pictures in ridges over V (0.522 against 0.521), judge's beading (0.155, 0.155), grain of wide vessels
   (0.059, 0.064) and closed share; I1 + I2 at its start values beads too much on both devices. A look, not a
   verdict: nothing is fitted, the ridges are still 1.3 to 2.4 um too narrow, and the planted tables of
   section 5 were made on the layouts with one lumen.

## 1. How to call the tool

```
cd octa/forms/code
./run.sh SCRIPT ARGS        # nice 15, one thread, python -I -B (the scripts open downloaded pictures)
```

```python
import sys; sys.path.insert(0, ".../octa/forms/code")
import forms as F, layouts as L, stats, cases as C

layout = L.load_layout(L.layout_path("giarratano", "7", "hand"))       # or "octagon", KEY, "self"; "rose1" lies under octa/restricted/forms/
scene  = F.layout_scene(layout, "angiovue_3mm",                        # geometry once: about 1 s a region, 15 s a scan
                        slab_bottom_um=None, thickness_um=None,        # None: the device's superficial slab (102 um; PLEX 140)
                        rules=(F.Looks("d17"), F.Looks("i1")))         # rules of looks painted at once (others are painted when asked for)
form   = F.Form(law="weibull", pairs=1, cv=0.60,                       # law of a look: "lognormal" (D4) or "weibull" (I2, mean of `pairs` variates)
                looks=F.Looks("d17"),                                  # F.Looks("i1"); F.Looks("light", axial_um, per_look_um, offset)
                looks_max=8.0,                                         # a number, or None = "follow": no limit, tail under a lumen down the slab
                overlap_b=0.32, speckle_depth_um=0.0,
                tail_weight=0.61)                                      # a number, or a function of calibre: F.tail_by_calibre()
shot   = F.acquire(scene, form, seed=1, display=C.display_of("giarratano"))   # 0.1 to 1 s
shot["image"]       # uint8 picture;  shot["linear"]: float32 in units of V;  shot["gain_v"]: the unit V
stats.measure(shot["image"], um=3000 / 304, device="angiovue_3mm", whole=False)   # the statistics; whole=True for a scan
F.render_layout(layout, "angiovue_3mm", form, seed=1)                 # one call for one picture
F.candidates("angiovue_3mm")                                          # the three candidate forms at their start values
F.acquire(scene, form, 1, tail_below=True)["tail_below"]              # what D8 casts into the slab below (V)
```

- `F.Display` holds floor and display (white, black point, grey levels, JPEG, local background, gain, the
  noise of the inner zone, `smooth_px`); `F.Display.of(device)` takes them from a renderer device,
  `C.display_of(SET)` those the update fitted for its form "vl" and the set's export.
- A changed overlap constant costs no new scene (the scene keeps the share of the beam over lumen at the four
  fine pixels round every A-scan); a new rule of looks is painted once and kept.
- `F.network_scene(R.load_network(prefix), device)` is the same for a network in the exchange format, on the
  renderer's depth axis and slab.
- **The light's rule**: looks = max(1, offset + hypot(height, axial_um) / per_look_um), from the raw volume's
  check ("a stretch of L holds 0.4 + L / 6.9 um draws of a four-band look"; without a split 0.5 + L / 2.9 um).
  Start values: AngioVue (0.4, 6.9 um, axial 10.7 um: a capillary of 6.5 um then stands over 12.5 um and has 2.2
  looks); Triton and PLEX (0.5, 2.9 um, axial 6 um, assumed). With `looks_max=None` every cell under a lumen
  that is not itself lumen carries tail_weight(calibre) x the largest noise-free signal above it, with a
  grain of its own and one look per `per_look_um`, down to the slab's lower border.
- The unit V: with a limit of looks and no correlation along depth the renderer's own number; with a
  correlation along depth a Monte Carlo of the same column; under "follow" a lumen of 40 um with its tail
  (`F.unit_v`).

## 2. The proof of the build

`code/test_forms.py quick` (4 min) and `full` (10 min): `out/test_forms_quick.json`, `out/test_forms_full.json`,
`out/test_forms_full.log`. References: `code/ref/octa_render_v1.py` (the snapshot of version 1, md5 11dfbbeb) and
`code/ref/octa_render_v2.py` (the update's module as of 18:19, md5 07f75f0f; `forms.py` is built on it; the
update was still closing at 20:25 and had built no form "v").

| | network | devices, seeds | comparisons | pixels that differ | largest difference of the linear arrays |
|---|---|---|---|---|---|
| D4 + D17 against "all" of version 1 and of version 2; I1 + I2 with the numbers of `Device.vl` against "vl" of version 2; "all" without speckle; "vl" without floor | hand tracings of nine regions as a network | AngioVue, Triton, PLEX; 1 and 2 | 30 | 0 | 0.0 V |
| the same | lobules, eye 6001, 3 mm | AngioVue, Triton; 1 | 10 | 0 of 92,416 and of 102,400 | 0.0 V |

`test_forms.py quick` was run again at 21:09 on the final `forms.py` (md5 39a65edd; the layout class had gained a
field after the full run): 44 of 44 checks, 30 comparisons, 0 pixels differ.

What is new has no reference and was tested otherwise (54 of 54 checks): the light's rule with the numbers of
I1 and of D17 is I1 and D17 (looks arrays equal, 0 pixels differ); the painted looks of a lumen sum to the
rule (D17 2.00, 2.30, 2.60, 3.80, 9.02 for 5 to 40 um; I1 1.00 to 8.00; light 2.12 to 6.40); the unit V under a
correlation along depth is the amendment's (Weibull 0.60, 8 looks: 1.960, 1.727, 1.557 at 0, 11, 18 um; amendment
1.96, 1.72, 1.56); vessels of 40 and 60 um read 0.985 to 1.002 V under every form with a limit; under "follow" 0.99 and
1.08. Lone capillary of 6.5 um over a vessel of 40 um, B 0.32: D4 + D17 0.559; I2 + D17 0.536; I2 + I1 0.425; with
11 / 18 um along depth 0.413 / 0.430; light with follow 0.568, and 0.636 if the tail is 0.61 under a capillary too.

## 3. The layouts and what they assume

`code/layouts.py`; files `out/layouts/SET/KEY__KIND.npz`; **everything made from ROSE-1 is under
`octa/restricted/forms/layouts/rose1/` (180 files) and nowhere else**; tables of numbers `out/layouts_SET.json`.
Parts: `out/splits.json`, written at 19:14 before anything was rendered (`code/splits.py` refuses to write twice).

| set, device | kind | n | line, mm/mm2 | fit / check |
|---|---|---|---|---|
| Giarratano 1 to 30, AngioVue | hand (skeleton of the tracing) | 30 | 26.8 | regions 1 to 21 / 22 to 30 |
| Giarratano 1 to 30 | self (the tracer) | 30 | 20.8 | the same |
| ROSE-1 training, superficial, AngioVue | hand (thin_gt lines outside thick_gt; thick_gt by area) | 30 | 10.3 | 20 / 10: sorted scan numbers, every third (03, 06, ..., 30) check |
| ROSE-1 training, superficial | self | 30 | 15.4 | the same |
| ROSE-1 training, deep | hand (gt lines) | 30 | **1.1** | the same |
| ROSE-1 training, deep | self | 30 | 19.4 | the same |
| OCTAGON, Triton | self | 36 | 17.8 | 24 / 12 eyes: by subject, subject 3 of each age group check |
| AROMA Good, PLEX Elite | self | 109 | 14.6 | 73 / 36: sorted by eye code, every third check; keys numbered, no folder name written |

Assumed, each an argument, each varied in section 5:

| assumption | value | why | what hangs on it |
|---|---|---|---|
| lumen of a traced line | 6.5 um, every line | nobody knows it; one number, as in experiment (17) | +-1 um moves the brightness statistics by 3 to 6 SE on regions and looks like the overlap constant |
| a hand's pen stroke (Giarratano) wider than 3 px | lumen = width - 14 um, and only where it is wide along 8 px of skeleton | 13 % of the skeleton is "wide" in runs of 2 px: forks, not vessels (the old rule, kind "hand_blobs", makes knots) | the old rule moves the bead correlation at one pixel by 14 SE; the lumen of the 4 % that stay wide moves "ridges over W" by 4 to 8 SE |
| a ROSE-1 stroke marked by area | lumen = width + 4 um | measured on 20 fit scans: the stroke is 1.7 um narrower than the vessel at half height (`out/rose_stroke.json`), which is 2 um narrower than the lumen | with width - 14 um (kind "hand_w14") the rendered scans have no wide vessel |
| wide vessels of a self-layout | the judge's wide mask (35 um and more); lumen = width + 2 um; width as area over length | planted lumens of 35 to 80 um come back within 4 um (`out/test_layouts.json`) | **a lumen of 25 um is not found: every vessel under about 30 um is a line of 6.5 um** |
| depth of a line | 50 um (a wide lumen as deep as it must) | one depth, as in (17) | 30 um for 50: nothing above 3 SE but the bead correlation (-3.1) |
| centre lines | pixel skeleton, smoothed once | | three times for once: nothing (1.2 SE) |

**Lumens from the picture** (kinds "hand_w", "self_w"; `code/width_lumens.py`; built after the first look).
For every thin stretch (fork to fork, 4 px and more) the width at half height of the picture's mean profile
across it; the picture's typical ridge is the median by length; a stretch that exceeds it by 2 um or more
gets the lumen that the model gives that excess (`out/width_curve.json`: straight vessels of 6.5 to 30 um
have ridges of 14.7 to 31.6 um on the AngioVue and 12.9 to 29.2 um on the Triton); the rest stay 6.5 um. Taking
the excess lets a blur the model lacks cancel in part. Planted (`out/test_width_lumens.json`: real layouts, a
quarter of the stretches given 10 to 24 um, rendered, read back): 14 um -> 12.4 (AngioVue) and 9.9 (Triton), 18
-> 16.0 and 14.7, 24 -> 21.7 and 19.9; 10 um is read as a capillary in 84 %; 11 and 16 % of capillary pieces are
read as over 9 um; from a picture with 0.2 px more blur than the model's the lumens come back 2.6 to 7.5 um
low. On the real pictures: typical ridge 21.2 um (Giarratano), 22.3 (OCTAGON), 23.0 (ROSE-1); 25 to 30 % of the
thin length over 9 um, 12 to 16 % over 15 um, about 3 % over 25 um; mean lumen of thin lines 9.0 to 9.5 um.
Made for Giarratano (hand), OCTAGON (self) and ROSE-1 (self; restricted); not for AROMA (no curve for PLEX).

What a layout is not: the hand did not draw every capillary (ROSE-1: 10.3 mm/mm2 where the tracer finds 15.4);
**ROSE-1's deep hand labels are no layout of the deep slab** (1.1 mm/mm2 against 19.4); the tracer on a rendering
of a known layout finds 0.927 of its lines and 0.886 of what it draws lies on them; not checked whether one
person appears under two AROMA codes.

## 4. The statistics

`code/stats.py`: `measure(picture, um, device, whole)`, one code for the real picture and the rendering of its
layout, made of the tested code named in the task (`cont_measures.py`, the judge's `measures.py`). Added: the
statistics that depend on the display are taken at the cut c* (share of the picture's white W) at which the
line set is 15 mm/mm2 long, found on cuts 0.05 W apart and measured at c* itself. Tested: the line set at c*
is within 1.7 % of 15 mm/mm2; a real region shown at 0.8 of its brightness moves c* by 0.3 %, free ends 2.7 %,
closed share 2.6 %, beading 1.2 %, ridges over W 1.7 %, floor 0.4 %, the median run 12.8 % (weak: kept beside the
weighted run). Names: cut_15, length at 0.3 and 0.4 W, ridges over W and over V and their dimmest tenth, V over
W, beading along strands and its correlation at one pixel, the judge's beading and its correlation, width of
ridges, grain and width of wide vessels, edge of wide vessels (added at 20:20, not in the planted tables), free
ends per mm, runs, gaps, gap depth, largest piece, closed share (all at c*), floor level and grain. Regions
(91 px) are measured whole and have no V; scans in the ring.

## 5. What can be told apart

Planted cases (`code/cases.py`, `run_planted.py`, `tell_apart.py`): `out/tell_apart__giarratano__hand.md` (21 fit
regions, two seeds a case, 23 cases) and `out/tell_apart__octagon__self.md` (six fit eyes, one seed, 21 cases):
the whole tables, every statistic by itself, with the SD between acquisitions, between pictures (rendered and
real) and of (real - rendered base). Base: the settled law (one Weibull variate at 0.60 on the AngioVue, the
mean of three at 0.35 on the Triton), D17, 8 looks, the published constant. Unit SE: the standard error over
the pictures of (real - rendered base): what a comparison with real pictures has to live with. "Seen": 3 SE.

| choice | on 21 AngioVue regions | on 6 Triton scans | verdict |
|---|---|---|---|
| **D17 or I1, the constant refitted** (I1 needs B 0.158 for 0.32, and 0.378 for 0.50, to give a capillary the same brightness: the constants the update's fit arrived at) | width of ridges +1.1 um (+4.6 SE), closed share at equal length -0.043 (-3.9); brightness and beading come back (under 1.5 SE) | nothing reaches 3 SE (beading +2.8, width +0.2 um = +2.6, closed share -2.0) | **only together with the CV, the blur and the capillary's lumen; with the CV free as well, not decidable on regions** (blind return below) |
| D17 or I1 at the same constant | ridges kept -8.0, length at 0.4 W -6.5, beading +5.6, closed share -3.9 | ridges kept -7.8, ends per mm +7.2 | seen, but it looks like a lumen 1 um smaller (0.87 / 0.92) |
| the light's rule of looks (limit kept) | length at 0.4 W +5.3, ridges over W +3.3 | ends per mm -10.7, ridges kept +9.0, judge's beading -5.9 | only together with B and the lumen (0.90 to 0.96) |
| speckle_cv (0.45 for 0.60; 0.26 for 0.35) | closed share +8.4, judge's beading -7.9, length +7.7, beading -6.7 | judge's beading -9.7, ridges kept +6.7, ends -5.8; grain of wide vessels -0.010 (-2.0) | **decidable, together with speckle_depth_um** |
| speckle_depth_um (11, 18 for 0) | beading +5.9 / +7.4, length -5.3 / -6.3, closed share -3.1 / -3.8 | judge's beading +7.2 / +10.6; **grain of wide vessels +0.011 / +0.021 (+2.3 / +4.3)**; floor grain +4.4 | **decidable together with the CV, by beading against grain of wide vessels**: a lower CV lowers both (beading -8 %, grain -19 %), depth raises both and the grain more (+9 %, +39 %); needs wide vessels. 11 against 18 um: one direction, an amount (0.99) |
| law of a look (log-normal for Weibull at one CV) | length -5.4, beading +5.1, ridges over W -3.5 | judge's beading +3.1 | only together with CV and depth (looks like 11 um along depth, 0.89); settled on raw data anyway |
| looks_max (6 for 8) | nothing (1.8 SE) | nothing at 3 SE (ends -2.8, ridges kept +2.7, V over W -0.005 = -2.1, grain of wide vessels +0.005 = +1.0); on four eyes with lumens from widths grain +0.009 (of 0.062), V over W -0.015, judge's beading 0.000 | **not decidable on regions; on scans a small trace** (grain of wide vessels up by a tenth to a seventh, V over W down, beading unmoved), which a correlation along depth also leaves, with beading: only together with speckle_depth_um, and not shown to reach 3 SE |
| overlap_b (0.24 for 0.32; 0.375 for 0.50) | length at 0.4 W +3.2 | ends -8.1, ridges kept +6.7, ridges over V +0.031 (+3.6) | **only together with the lumen of a traced capillary** (0.98 / 0.96): +1 um of lumen is B lower by 0.11 |
| the tail's weight, one number or by calibre | with a limit of looks: does not act. Under "follow", 0.61 everywhere against "by calibre" (0.20 under a capillary): closed share +0.163 (+14.6), length at 0.4 W +5.5, beading -5.2, judge's beading -5.7, ridges over W +3.6 | closed share +0.052 (+3.5), judge's beading -0.006 (-4.5); V over W +0.9, grain of wide vessels -0.2 | **under a capillary: decidable in the form "follow"**; against the base it looks like a lower CV (0.95 / 0.98) with 5.5 SE left in the closed share. **For wide vessels (0.47 to 0.71 by calibre against 0.61): not seen on six scans.** The tail in the slab below (D8): needs deep pictures, not done |
| "follow" for a limit of looks | not seen beyond the light's rule (0.97; 1.1 SE left) | V over W +0.013 against the light's rule with a limit (5.7 SE) | on scans, by V over W and the brightness of capillaries; together with B |
| smooth_px (+0.2 px), added after the first look | width of ridges +3.5 um (+14), bead correlation +0.135 (+20), judge's beading -0.052 (-14), ends per mm -4.9, floor +0.040 | width +2.5 um (+31), judge's beading -0.030 (-21), grain of wide vessels -0.020 (-4.0), ridges over V -0.042 (-4.8) | **decidable, by the edge of wide vessels** (16.3 -> 18.4 um; a lumen of 9 um leaves it at 16.0: `out/edge_check.json`); it moves every statistic the forms are decided on |
| what makes the floor (mask, black point, scale_per_um) | not planted | not planted | not done; the tool has the black point and the noise as arguments. A first sight: the floor's grain follows what the layout holds (ROSE-1: 0.020 W with 10 mm/mm2 of line, 0.031 with 15, real 0.042) |

**A wrong assumption about the layout** (same tables):

| | regions (SE) | scans (SE) |
|---|---|---|
| lumen of a capillary -1 / +1 um | length at 0.4 W -6.4 / +4.7; ridges over W -0.032 / +0.029 (-3.8 / +3.4); cut -0.026 / +0.021; beading +3.0 / -2.7; width of ridges -0.2 / +0.3 um; closed share -0.7 / +0.4 | ridges kept -9.2 / +8.1; ends per mm +8.4 / -10.4; ridges over V -0.028 / +0.043 (-3.2 / +4.9); width +0.1 / -0.1 um |
| a tenth of the lines missing, at random / the dimmest | length at 0.3 W -1.6 / -1.5 mm/mm2 (-6.4 / -6.0); cut -0.015 (-1.6); gaps per run -3.1 / -2.0; all else under 2.5 SE (closed share +0.2 / +1.0, beading +1.5 / +1.1, ridges over W -0.7 / -0.5, width +0.4 / +0.1, ends -1.8 / -1.9) | ends per mm -2.5 / -5.2; gap depth -3.9 / -3.0; gaps per run -2.9 / -3.7; length -2.0; all else under 2 SE |
| wide lumens -4 / +4 um | length at 0.4 W +4.6 / -5.6; ridges over W +3.9 / -3.9 (W is set by them) | V over W +0.015 / -0.013 (+6.8 / -5.8); width of wide vessels -0.5 / +1.8 um |

So: missing capillaries are harmless for everything but the length of line (and the floor); the lumen of a
capillary is as strong as any choice of form and cannot be told from the constant; in a region, statistics
"over W" carry what one assumes of its few brightest stretches.

**How much of "beading" is speckle at all**: with the speckle off the strand measure keeps 0.166 of 0.212
(regions) and 0.198 of 0.210 (Triton scans), the judge's 0.111 of 0.191 and 0.145 of 0.170, the grain of wide
vessels 0.034 of 0.054. Forks, crossings, neighbours, the floor and the grey levels make the rest, in real
pictures too. A CV read from beading rests on a small difference of large numbers.

**The same cases on the layouts with lumens from ridge widths** (`out/tell_apart__giarratano__hand_w.md`; 21
regions; section 3 says what these layouts are). The rendered base is nearer the real regions (mean of real -
base: cut -0.058 -> +0.008 W, width of ridges +3.9 -> +1.4 um, free ends per mm -5.9 -> +0.5, judge's beading -0.023
-> -0.007; worse: bead correlation +0.057 -> -0.060, closed share -0.020 -> -0.040, floor level -0.001 -> +0.025)
and follows them more closely (SD of real - base: cut 0.044 -> 0.031, width 1.1 -> 0.63 um, ends 4.0 -> 3.0), so
a SE is smaller and the same planted differences are larger in SE:

| choice | in SE on these layouts |
|---|---|
| I1 at the matched constant for D17 | **width of ridges +1.4 um (+10.3)**, length at 0.4 W +5.0, floor level +4.0, closed share -2.5; beading -0.7, judge's +0.8 |
| CV 0.45 for 0.60 | length at 0.4 W +11.9, judge's beading -7.1, closed share +6.4, beading -5.5 |
| 18 um along depth | judge's beading +8.7, beading +5.3, bead correlation -5.2 |
| B 0.24 for 0.32 | length +7.3, width +3.6, cut +3.3; looks like lumen + 1 um (0.97) |
| looks_max 6 | nothing |
| log-normal for Weibull | looks like a higher CV (-0.95 with CV low), 3.3 SE left in the closed share |
| smooth_px + 0.2 | **width of ridges +3.5 um (+25)**, bead correlation +13.0, judge's beading -12.0, floor +9.2, ends per mm -6.5 |
| a tenth of the lines missing | length at 0.3 W -5.5 / -5.3, at 0.4 W -4.5 / -3.9; nothing else |
| wide stretches -4 / +4 um | nothing |

The look-alikes are the same; the verdicts of the table above stand.

On four OCTAGON eyes with lumens from widths (`out/tell_apart__octagon__self_w.md`; the run was stopped after four
of six eyes when the machine's load rose; four eyes give no SE to trust, so differences only): the base
against the real pictures: ridges over V +0.091 -> -0.002, judge's beading -0.015 -> -0.003, grain of wide vessels
+0.016 -> -0.003, closed share +0.034 -> +0.003, free ends per mm -9.9 -> -2.7, width of ridges +3.1 -> +1.3 um, bead
correlation +0.089 -> -0.067. Planted: I1 at the matched constant: width of ridges +0.27 um and nothing else
(within 0.004); CV 0.26: judge's beading -0.015, grain -0.016; 18 um along depth: +0.018, +0.033, V over W -0.024;
follow: grain -0.014, V over W +0.018; smooth_px + 0.2: width +2.9 um, grain -0.028, judge's beading -0.027.

**The blind return** (`code/blind.py`, `out/blind__giarratano__hand.md`): pictures rendered with a known form on
the 21 fit layouts stand in for real ones; a grid of looks (d17, i1) x B (0.10 to 0.45) x CV (0.45, 0.60) is
held against them; a cell is rejected if any one of 17 statistics differs by 3 SE (the SE of real pictures).
Planted D17 at (0.32, 0.60): returned, **and with it I1 at (0.45, 0.45)**; the 18 other cells rejected. Planted
I1 at (0.158, 0.60): returned, with I1 at (0.24, 0.60); all ten D17 cells rejected (the grid has no CV above 0.60,
where D17's twin of this truth would lie: not run). At the planted pictures' own precision every wrong cell
is rejected by 4 to 15 statistics: the code returns planted answers; the precision of real pictures does not
separate the forms on regions with one lumen for every line.

On the layouts with lumens from widths (`out/blind__giarratano__hand_w.md`; the grid with CV 0.45, 0.60, 0.75: 30
cells; the SE of those layouts): planted D17 at (0.32, 0.60): only the truth is not rejected; its old twin, I1
at (0.45, 0.45), is rejected by three statistics (length at 0.4 W -4.6, judge's beading -3.3, bead correlation
+3.2). Planted I1 at (0.158, 0.60): only the truth is not rejected; the nearest D17 cell, (0.158, 0.75), is
rejected by ONE statistic (judge's beading +3.2 SE). So on better layouts the forms are told apart by a hair,
on a grid whose steps are 0.15 in the CV and a factor of 1.4 in the constant: a finer grid may hold a twin
that no statistic rejects. Not run: a free blur, a correlation along depth, the same on scans.

## 6. A first look, no fit

`code/first_look.py`; `out/first_look.md` (all rows, also ROSE-1 in numbers), `out/first_look.json`;
**`sheets/first_look.png`** (Giarratano fit regions 1 to 4 and parts of two OCTAGON fit eyes: real, layout, three
forms; one lumen for every thin line) and **`sheets/first_look_w.png`** (the same with lumens from ridge widths). Fit parts only. Start values: `forms.candidates`. One floor and display per export for all three.
Median over the pictures; in brackets the mean of (rendered - real) in standard errors of that mean.

| | real | D17 (specification) | I1 + I2 (continuity) | light, follow |
|---|---|---|---|---|
| **AngioVue: 21 regions, hand layouts** | | log-normal 0.45, B 0.32 | Weibull 0.60, B 0.32 | Weibull 0.60, B 0.32 |
| cut that leaves 15 mm/mm2 (W) | 0.409 | 0.458 [+7.6] | 0.416 [+2.7] | 0.475 [+12.7] |
| ridges over W | 0.619 | 0.609 [+0.1] | 0.583 [-3.3] | 0.635 [+3.8] |
| beading along strands; judge's | 0.189; 0.166 | 0.199 [+0.8]; 0.178 [+3.3] | 0.232 [+9.3]; 0.208 [+12.5] | 0.203 [+0.8]; 0.182 [+4.1] |
| bead correlation at 1 px | 0.344 | 0.268 [-7.1] | 0.271 [-6.6] | 0.262 [-6.9] |
| width of ridges (um) | 21.1 | 17.3 [-16.0] | 17.4 [-14.6] | 17.2 [-16.8] |
| free ends per mm at equal length | 23.0 | 28.9 [+6.1] | 31.5 [+10.2] | 28.2 [+5.2] |
| gaps per run; median gap (um) | 0.473; 19.7 | 0.597; 9.9 | 0.596; 9.9 | 0.600; 14.8 |
| closed share at equal length | 0.056 | 0.161 [+5.0] | 0.038 [-1.9] | 0.120 [+3.6] |
| floor level; grain (W) | 0.189; 0.048 | 0.179; 0.053 | 0.184; 0.054 | 0.179; 0.051 |
| **Triton: 8 eyes, tracer layouts** | | log-normal 0.30, B 0.50 | 3 Weibull 0.35, B 0.50 | 3 Weibull 0.35, B 0.50 |
| ridges over V | 0.521 | 0.435 [-8.1] | 0.421 [-9.4] | 0.444 [-7.2] |
| cut that leaves 15 mm/mm2 (W) | 0.363 | 0.340 [-1.7] | 0.322 [-4.0] | 0.353 [-0.5] |
| beading along strands; judge's | 0.185; 0.155 | 0.208 [+9.4]; 0.169 [+8.2] | 0.223 [+13.5]; 0.175 [+9.8] | 0.198 [+6.1]; 0.162 [+2.9] |
| grain of wide vessels | 0.064 | 0.040 [-4.2] | 0.039 [-3.6] | 0.040 [-5.1] |
| bead correlation at 1 px | 0.311 | 0.231 [-10.4] | 0.219 [-9.4] | 0.226 [-11.5] |
| width of ridges; of wide vessels (um) | 20.0; 41.8 | 16.9 [-61]; 40.6 [-1.2] | 17.1 [-34]; 40.8 [-1.2] | 16.9 [-67]; 40.8 [-1.2] |
| free ends per mm at equal length | 25.7 | 35.5 [+25] | 38.2 [+41] | 33.9 [+20] |
| closed share at equal length | 0.104 | 0.078 [-1.6] | 0.034 [-5.2] | 0.085 [-0.9] |
| floor level; grain (W) | 0.183; 0.056 | 0.172; 0.056 | 0.171; 0.053 | 0.175; 0.056 |

ROSE-1 (six fit scans, numbers only, no picture written): tracer layouts: ridges over V 0.437 / 0.376 / 0.457
(real 0.553), width of ridges 16.9 to 17.1 um (20.5), judge's beading 0.191 / 0.218 / 0.196 (0.180), grain of wide
vessels 0.106 / 0.111 / 0.107 (0.095), bead correlation 0.240 to 0.243 (0.331). Hand layouts (which hold vessels of
15 to 30 um with lumens of their own, and a third fewer capillaries): width of ridges 20.0 / 21.5 / 20.3 um,
width of wide vessels 41.2 to 41.9 (42.9), cut 0.185 to 0.188 (0.335), floor grain 0.020 (0.042).

**The same look on layouts with lumens from the ridge widths** (hand_w, self_w; one lumen -> lumens from
widths; real in brackets; `out/first_look.md` has every row with its standard errors):

| | D17 (specification) | I1 + I2 | light, follow |
|---|---|---|---|
| **Triton, 8 eyes**: ridges over V (0.521) | 0.435 -> 0.522 | 0.421 -> 0.527 | 0.444 -> 0.505 |
| judge's beading (0.155) | 0.169 -> 0.155 | 0.175 -> 0.165 | 0.162 -> 0.148 |
| beading along strands (0.185) | 0.208 -> 0.205 | 0.223 -> 0.217 | 0.198 -> 0.198 |
| grain of wide vessels (0.064) | 0.040 -> 0.059 | 0.039 -> 0.051 | 0.040 -> 0.047 |
| closed share at equal length (0.104) | 0.078 -> 0.109 | 0.034 -> 0.073 | 0.085 -> 0.108 |
| free ends per mm (25.7) | 35.5 -> 28.6 | 38.2 -> 30.7 | 33.9 -> 27.7 |
| width of ridges, um (20.0) | 16.9 -> 18.7 | 17.1 -> 18.8 | 16.9 -> 18.6 |
| bead correlation at 1 px (0.311) | 0.231 -> 0.374 | 0.219 -> 0.369 | 0.226 -> 0.381 |
| **AngioVue, 21 regions**: cut for 15 mm/mm2 (0.409) | 0.458 -> 0.397 | 0.416 -> 0.351 | 0.475 -> 0.422 |
| judge's beading (0.166) | 0.178 -> 0.171 | 0.208 -> 0.184 | 0.182 -> 0.168 |
| free ends per mm (23.0) | 28.9 -> 20.9 | 31.5 -> 23.6 | 28.2 -> 21.9 |
| width of ridges, um (21.1) | 17.3 -> 19.6 | 17.4 -> 20.1 | 17.2 -> 19.5 |
| closed share at equal length (0.056) | 0.161 -> 0.169 | 0.038 -> 0.078 | 0.120 -> 0.141 |
| bead correlation at 1 px (0.344) | 0.268 -> 0.396 | 0.271 -> 0.402 | 0.262 -> 0.381 |
| floor level, W (0.189) | 0.179 -> 0.159 | 0.184 -> 0.157 | 0.179 -> 0.163 |
| **ROSE-1, 6 scans (numbers)**: ridges over V (0.553) | 0.437 -> 0.475 | 0.376 -> 0.439 | 0.457 -> 0.493 |
| width of ridges, um (20.5) | 16.9 -> 18.1 | 17.1 -> 18.9 | 16.9 -> 18.0 |

About half of the gap in the width of ridges and most of the gap in brightness, free ends and gaps go with
the lumens alone. What stays wrong for all three: ridges 1.3 to 2.4 um too narrow, a bead correlation that
now overshoots (lumens step from stretch to stretch), a floor of the regions that is too low over W, and on
ROSE-1 capillaries still 0.06 to 0.11 V too dim. On these layouts the width of ridges is no test any more
(the widths are the picture's); brightness and beading are.

Reading of the first table (a look, by an AI model; nothing fitted):
1. What all three forms miss alike is larger than what sets them apart: ridges 3 to 4 um too narrow, beads
   too short (0.22 to 0.27 against 0.31 to 0.34), 5 to 12 free ends per mm too many at equal length, more and
   shorter gaps. With `smooth_px` + 0.2 px the base has 20.7 um (AngioVue regions; real 21.1) and 19.5 um
   (Triton; real 20.0), the edge of wide vessels on the Triton 18.4 um (real 18.4; base 16.3), ends per mm 24.2
   on the regions (real 23.1), median gaps 17.5 and 17.7 um (16.1 and 17.7); it overshoots the bead
   correlation on the regions (0.41 against 0.33) and lowers beading, grain and brightness. A hypothesis, not
   a fit: the presets' blur, fitted on networks, is about 0.2 px short on real layouts.
2. On the Triton and on ROSE-1 the rendered capillaries are 0.08 to 0.18 V too dim. A lumen of 9 um for every
   traced line gives the real 0.53 V on the Triton and leaves the width alone. On the sheet the cause can
   be seen: the real pictures hold vessels of every calibre between a capillary and a trunk; a tracer
   layout has lines of 6.5 um and the few vessels over 35 um.
3. On the Triton the rendered capillaries bead too much for the grain of the rendered wide vessels (judge's
   beading over grain 4.1 to 4.5 against 2.4 real): the opposite of the probe networks' finding (1.9 to 2.1
   against 2.55). The one planted choice that raises the grain more than the beading is a correlation along
   depth. A hypothesis.
4. Among the three on the AngioVue regions: I1 + I2 at 0.60 has the real brightness of lines and closed share
   and beads far too much; D17 with the log-normal look at 0.45 and the light's form have the real beading
   and are too bright and too closed: the trade the planted cases predict.

## 7. Not done, and what the next stage needs first

- No fit of any number. No check part was rendered or measured against (the check regions, scans and eyes
  were only made into layouts and, for the real statistics files, measured as real pictures; no rendering of
  a check layout was compared with anything).
- **Lumens of traced lines from the picture**: a first version only (section 3): low by 2 to 4 um, blind
  under 14 um, 11 to 22 % of capillaries read fat, its curve from the base form at the preset's blur. The
  planted tables and the blind return of section 5 were made BEFORE it, on layouts with one lumen: which
  choices look alike should carry over, the sizes in SE need not. No curve for PLEX Elite.
- Planted cases on ROSE-1 and on AROMA / PLEX Elite: not run (ROSE-1 and AROMA have layouts; ROSE-1 has a
  first look in numbers on six scans; PLEX Elite has nothing rendered).
- The deep slab: layouts exist (ROSE-1, tracer); nothing rendered. The tail that D8 casts into the slab below
  is returned by the tool (`tail_below`) and was not held against a deep picture.
- The floor (point 4 of the open list): no planted case for a black point, a mask on weak signal or
  `scale_per_um`; the mask is not in the tool.
- The blind return has no cell with a CV above 0.60, no free blur and no correlation along depth; on scans
  none at all.
- OCTAGON planted cases: six eyes, one seed a case (base three): thin. "SE" there is of six eyes. On the
  layouts with lumens from widths: four eyes only (stopped; `run_planted.py octagon self_w limit=6 seeds=1` goes
  on where it stopped).
- "follow", the correlation along depth and the light's rule have no reference chain; they are tested against
  the amendment's three numbers, the two rules they contain and a column's expected value only.
- A spread between two REAL acquisitions of one eye was not measured; the spread between acquisitions in the
  tables is the model's (seed to seed).
- The planted tables were made before `wide_edge_um` was a statistic; `out/edge_check.json` holds its one test.

**For stage 2, in this order** (a proposal): (1) put `smooth_px` into the joint fit, with the edge of wide
vessels (`wide_edge_um`) as its own statistic, on scans (24 OCTAGON fit eyes, 20 ROSE-1 fit scans); (2) fit on
the layouts with lumens from ridge widths and carry the lumen of thin lines as a nuisance (+-1 um), since
the overlap constant cannot be told from it; (3) pin the CV and the correlation along depth by the beading of
capillaries against the grain of wide vessels, then read the looks from the width of ridges and the closed
share at equal length; (4) leave looks_max where it is unless the grain of wide vessels on 24 eyes carries
it; (5) before any fitted number is believed, the blind return with that number free.

## 8. Files

- `log.md`: the running log (question, run, result, reading; UTC).
- `code/`: `README.md` (a line per script), `forms.py`, `layouts.py`, `stats.py`, `cases.py`, `splits.py`,
  `run_real.py`, `run_planted.py`, `tell_apart.py`, `match_b.py`, `blind.py`, `first_look.py`, `edge_check.py`,
  `rose_stroke.py`, `width_lumens.py`, `test_forms.py`, `test_layouts.py`, `run.sh`, `queue2.sh`, `queue3.sh`, `ref/`
  (the two renderer versions).
- `out/`: `splits.json`; `test_forms_quick.json`, `test_forms_full.json`, `test_layouts.json`, `test_width_lumens.json`,
  `width_curve.json`, `width_lumens_SET__KIND.json`; `layouts/` and
  `layouts_SET.json`; `real__SET.jsonl`; `matched_b.json`; `planted__SET__KIND.jsonl`, `tell_apart__SET__KIND.md`
  and `.json`; `blind__giarratano__hand.md`, `.json`, `.jsonl`; `first_look__SET__KIND.jsonl`, `first_look.md`,
  `first_look.json`; `edge_check.json`; `rose_stroke.json`.
- `sheets/first_look.png`, `sheets/first_look_w.png`; `sheets/work/` (the renderings of the sheets' sets: Giarratano
  fit regions and OCTAGON fit eyes only).
- Restricted (made from ROSE-1 labels and pictures): `octa/restricted/forms/layouts/rose1/` (30 scans x hand,
  hand_w14, self, self_w superficial; hand, self deep: 180 files). In `out/` ROSE-1 appears as numbers only (`layouts_rose1.json`,
  `real__rose1.jsonl`, `first_look__rose1__*.jsonl`, `rose_stroke.json`); no ROSE picture or array is in any sheet
  or outside the restricted folder.
