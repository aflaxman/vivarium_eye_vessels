# The instrument specification, attacked before it is built

Written 3 December 2026, 07:14 to 08:32 UTC, against
`design/instrument_spec.md` as it stood at 07:12 (1,681 lines, md5 13482388...) and
`design/capillaries_spec.md` version 2 (md5 b8fdffc6...). All paths below are under
`/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/`.

What I did. I read the specification in full, its author's log and the three scripts behind its experiments
E3, E5 and E6, the capillary specification where the two meet, the verified research on imaging, sections 1,
2, 3, 6 and 9.3 of the evaluation protocol and the code of the harness that reads a simulated set, the
judges' reports where the specification quotes them, and the package's `CLAUDE.md` and `setup.py`. Then I
ran things. `design/judging_instrument/attack_work/scripts/chain.py` is a copy of the functions of
`e3_core_chain.py` with the device as an argument; on `mesh_2001_3` it gives E3's stored numbers to every
digit (white 2.26989, ridges 0.5216 V, grain 0.1101, skeleton 20.96 mm/mm2), so what I ran is the chain that
produced the numbers of the specification. To it I added, each written from the text of section 3, what E3
and E6 never ran: the zone noise, tails, removal, the display of 3.11, the scan plan with displaced
sampling, the bright and dark lines, slabs cut from real surfaces with the depth axis taken from the layer
file, and the 6 mm presets. Real pictures were measured with the measuring judge's own code; only open sets
were opened (OCTAGON, AROMA, the Edmond controls); for ROSE-1 I used the numbers the judge had already
stored. One process at a time, the largest 0.68 GB.

The running log of experiments and hypotheses, in the order of the work, is
`design/judging_instrument/attack_work/LOG.md` (17 hypotheses, 15 experiments; which were confirmed and
which refuted is said there). Scripts are in `attack_work/scripts/`, numbers in `attack_work/*.json`,
pictures of the runs in `attack_work/x4/` and `attack_work/x10/`.

## 1. In short

The core that E3 measured holds up where it was tested again: capillary ridges, beading and widths at 3 mm,
and, run here for the first time, capillary ridges at 6 mm (0.47 V on AngioVue HD against 0.49 real, 0.57 on
Triton against 0.51). Memory at 6 mm is 0.45 to 0.68 GB. The Zeiss rule cut from real surfaces gives a
better PLEX deep slab than the flat cut of E6 did.

What breaks is nearly all in the parts that were joined from the two designs and never run together, and in
three places the evidence quoted for a decision does not carry it:

1. **Deep slabs of 6 mm fields show the arcade trunks at full brightness** (grey 201 on wide vessels against
   73 beside them; real 70 against 78). The thin volume's rule "a vessel shows in every slab its lumen
   reaches" meets the export prototype's removal rule, which was fitted in a chain where a vessel lies in one
   slab only. Labels follow the picture, so they are wrong with it. (fault 2)
2. **Speckle before the maximum makes wide vessels brighter with calibre; in real exports they get dimmer**
   (slope +0.011 V per 10 um of width in the chain, -0.015 to -0.030 on three real sets, 17,800 pieces). This
   is a test of decision D4 that the specification says does not exist. It also moves "V", the unit of every
   preset, by 11 to 15 % between a 3 mm and a 6 mm field. (fault 6)
3. **The Triton display has no ceiling at grey 240.** Real OCTAGON pictures run evenly up to 255 and clip
   there; the ceiling leaves a hump that they do not have. The ceiling was what made Triton's wide vessels
   smooth in E5 and E6; without it the chain misses their grain by a factor of two, as it does on PLEX
   Elite. "One speckle constant for three devices" stands on AngioVue only. (fault 7)
4. **On a device that merges two volumes the held offsets of the scan plan are not breaks.** The judge's
   detector finds 8 of 222 planted ends; the target of the fit (0.23 and 0.18 breaks per AngioVue picture)
   cannot be reached with rates anywhere near the start values. (fault 13)
5. **The first checkpoint, the gate of the whole build, cannot be run as written** (the cached networks are
   refused by the input check the specification itself orders) and, once it runs, a right implementation
   fails it in about half of the tries with one seed per network. (fault 1)
6. **Two label rules miss their own targets**: `visible` in the deep slab (Dice 0.81 to 0.86, target 0.90),
   and the thin and deep policy labels, which give every picture the same length of label where real
   pictures differ by a factor of seven. (faults 3 and 4)

27 faults follow, most serious first within each class. Section 3 lists what I tested and found sound,
section 4 what I did not reach, section 5 what to change before which work package.

| # | Class | Place | In one line |
|---|---|---|---|
| 1 | blocks implementation | 9 T-A18, 10 | the first checkpoint cannot load its networks, and its windows are narrower than the noise between seeds |
| 2 | wrong images and labels | D1, D8, D12; 3.7 to 3.9 | trunks in the deep slab at full brightness wherever their lumen reaches it |
| 3 | wrong labels | 6.4; V3, T-L3 | `visible` misses 10 to 15 % of deep centre lines; Dice 0.81 to 0.86 |
| 4 | wrong labels | 6.5; V4, T-L10 | `policy_thin` and `policy_deep` are quotas; thin inside thick is 0.62 by construction |
| 5 | wrong images | 3.8 | the tail of a capillary is 0.82 to 0.91 of the capillary, not 0.61 |
| 6 | looks wrong | D4; 3.7, 8.1 | plateau rises with calibre, real plateaus fall; V is not one unit |
| 7 | looks wrong | D10; 3.11, 4.3 step 2 | no ceiling at 240 on Triton; grain and beading cannot both be met on Triton and PLEX |
| 8 | looks wrong | D10; 3.9, 3.11 | the slab gain multiplies noise and residue, which were fitted without it |
| 9 | looks wrong | D7; 3.9 | K as a straight line in thickness is not the fitted profile near the zone |
| 10 | looks wrong | 5.3 | the `speckle` setting moves the plateau: spread 0.067 against 0.013 to 0.034 real |
| 11 | looks wrong | 3.2, 3.7 | brightness of a capillary steps by 10 to 25 % with depth modulo 5 um |
| 12 | looks wrong | 3.9 table, 3.11 | start values of Triton and PLEX noise are off by a factor that is known now |
| 13 | looks wrong | D9; 3.5, 4.3 step 7 | two-volume breaks cannot be fitted; on Triton the raises are counted as lines |
| 14 | unclear | 1.1, 6.1, 6.4, 3.14 | what `labels` needs is not in `Shot`; labels are not in the cost |
| 15 | unclear | 7, 3.14 | 10,000 scans: no total, one process, a table that cannot be appended |
| 16 | unclear | 9 | ten tests fail a right implementation or cannot be coded as worded |
| 17 | unclear | 1.3, 2.1, 3.9, 3.11, 5.3 | behaviours left open: seeds, slab names, edges of filters, axes of the noise |
| 18 | unclear | 7 | the Dataset Rules of the package are not carried over |
| 19 | unclear | 5.3, 8.5 V1; 4.2, 4.3 | the spread target cannot be read on four eyes; presets are fitted on the harness's test parts |
| 20 | unclear | 3.11, 3.9 | the gains 1.25 and 1.05 are not the judge's measurement |
| 21 | minor | 6.3, 1.1 | scikit-image is a requirement of the package; the hand-written thinning is not needed |
| 22 | minor | 3.3, 3.9, 8.2 B6 | `flow_v_ref` is not Hwang's; Gao's floor is left out |
| 23 | minor | 7 | harness: split by eye only by luck, Triton is resampled, identifiers of five digits |
| 24 | minor | 2.1, 3.1 | the check asks 0.1 mm of network, the grid reads 0.15 mm |
| 25 | minor | 12 Q9, 7 | "the deep bed lies wholly in the Zeiss deep slab" is wrong for the centre; `temporal` at 6 mm |
| 26 | minor | 5.3, 7 | every foveal field is centred to the pixel and every eye has its disc on the same side |
| 27 | minor | 9 T-M4, 4.4 | the test for real pictures in the repository finds whole files only |

## 2. The faults

Each has: the place in the specification, the fault, the evidence (what I ran or read), a remedy.
"Real" numbers are medians of the measuring judge's files `work/measured/real__*.jsonl` unless said.

### Blocks implementation

**1. The first checkpoint cannot load its networks, and its windows are narrower than the noise between
seeds.**
- Place: section 9, T-A18; section 10 ("if E3's table is not reproduced, nothing after it is started";
  "until the capillary model is in the package, the designs' networks as the measuring judge cached them ...
  read through `--networks`").
- Fault: (a) The cached networks (`judging_instrument/work/nets/`) hold the columns `a`, `b`, `radius`,
  `kind`, `bed`, `flow`, `speed` and a JSON with `seed`, `field`, `anat`, the outline in degrees,
  `bed_coding`, `source`. They have no `role`, `strand`, `tree_segment`, no `format_version`, no
  `avascular_zone`, no `flow` entry and no layer file. Section 2.1 has `check_network` refuse a missing
  column and a `format_version` other than 1, 2.2 refuses a missing layer array, and `--networks` reads "the
  four files of each PREFIX". So the gate, T-L10 and every package that "is built and checked on the
  designs' networks" need an adapter that nobody has specified. (b) The files are in a scratch directory
  that a restart may clear; the test is "skipped where absent", so the gate can silently not exist.
  (c) The windows are E3's two-seed means with about one SD of room, and the package must use other random
  numbers than E3 (streams by cell, 1.3).
- Evidence: listing of the tables. X12 (`x12_checkpoint.py`, 16 seeds on each of the three networks, the
  checkpoint's own settings and the display of 3.11): grain of wide vessels has an SD between seeds of 0.008
  and a range of 0.097 to 0.131 against the window 0.10 to 0.12; it is outside in 3, 4 and 2 of 16
  pictures, beading in 2 of 16 on one network. All four windows are met by 13, 12 and 13 of 16 pictures:
  with one seed per network a right implementation passes all three in about half of the tries. With the
  mean of two seeds 23 of 24 pass.
- Remedy: write `octa.scene.legacy_network(nodes, segments, meta)` into work package 4 (adds `role` from
  `kind`, `strand` and `tree_segment` -1, the meta keys, flat surfaces) and say that `check_network` is run
  after it. Copy the three networks to a place that outlives the session, or better make the gate a
  synthetic network that the test builds (a mesh of 6.5 um capillaries over 60 um vessels) with windows
  measured on it. Say "mean of four seeds" and take the windows from X12: ridges 0.50 to 0.54, beading
  0.145 to 0.170, grain 0.095 to 0.125, median 0.21 to 0.28.

### Wrong images or labels

**2. Trunks in the deep slab at full brightness wherever their lumen reaches it.**
- Place: D1 ("a wide vessel shows in every slab its lumen reaches"), D8 and 3.9 (the "resolved" rule), D12
  (label in every slab the lumen reaches), 3.8 ("no shadow ... no measurement constrains it"), 3.9 evidence
  ("at 6 mm ... the thin volume a bright copy on T6: the residue has to be fitted per preset").
- Fault: the removal rule keeps in situ flow where it is above rho times the tail (0.29 to 0.34 V). The
  lower part of a trunk is in situ flow of about 1 V, so it is always kept. The export prototype, where the
  rule and its numbers come from, sorts a vessel into one slab by its axis: under a superficial trunk its
  deep slab holds the tail and nothing else, and that is what the rule was fitted on. No residue mends
  this; the misses the specification puts down to the residue are this. The capillary specification allows
  it: the lower wall of a drawn vessel may lie 6 um above INL/OPL (its 3.4, rule 5), which is 30 to 45 um
  below AngioVue's cut between 1 and 3 mm from the fovea.
- Evidence: X9 (`x9_surfaces.py`, units networks with their own depths and layer files): by the cell rule a
  drawn vessel of 35 um or more has lumen in the deep slab of AngioVue and Triton on 1.6 % of its length in
  a 3 mm field, 17.8 % in a 6 mm field (47.6 % from 60 um on), 96 % in the temporal-superior field. X10
  (`x10_surfaces_render.py`, the chain with slabs cut from the surfaces, 3 seeds): Triton 6 mm deep slab
  with removal: grey 201 on wide superficial vessels, 73 beside them, copy +0.75; real OCTAGON 70, 78,
  -0.05 (4.8 robust SDs). AngioVue HD 6 mm deep slab without removal: 201 of V 209 on wide vessels (0.96
  V), copy 0.80, correlation of the two slabs 0.68; real Edmond 120 of 189 (0.63 V), 0.48, 0.32. The real
  0.63 V is the tail weight and nothing more: real deep slabs hold no in situ signal of the trunks, with or
  without removal. On the judge's bed-coded 6 mm network (X2) the same: copy +0.68. At 3 mm the fault does
  not show (copy +0.12 to +0.15, within 1.4 robust SDs). Sheet of open pictures:
  `attack_work/x10/sheet_triton_6mm_deep.png` (real deep slabs: nothing, or a dark trace; chain: white
  trunks).
- Remedy: this number does constrain a shadow. Either (i) attenuate the signal of a cell by the blood above
  it in the same A-scan before the speckle, s[k] x exp(-blood above / L), with L fitted on "deep over wide
  vessels without removal = 0.63 V" (Edmond); or (ii) in a slab below the first keep in situ flow only
  where it is above kappa times the flow of the slabs above (kappa fitted on the copy, target -0.05). I
  tried (ii) with kappa 1 on the speckled flows: copy 0.75 -> 0.32, grey on wide vessels 201 -> 122, so
  kappa has to be above 1 or (i) is needed as well. `visible_<slab>` and the policy labels then follow the
  rule; `lumen_<slab>` stays geometric and says so. Add to 8.3 the target "grey on wide superficial vessels
  in the deep slab" per preset (A3 63 of 198, T3 85 of 239, T6 70 of 238, P6 55 of 171; without removal 120
  of 189) and run one 6 mm network before work package 6 is closed. Put to the capillary specification
  whether a drawn lumen may lie below IPL/INL - 9 um at all.

**3. `visible` misses a tenth of the deep centre lines; target V3 is not met in the deep slab.**
- Place: 6.4; 8.5 V3; T-L3.
- Fault: the rule sets a ridge without the gain of the speckled maximum against a noise level given in
  units of the speckled plateau, and draws a vessel "as wide as at half height" also where the noise stands
  above half the ridge. The specification names the first half of this as a risk and still sets the target
  at Dice 0.90 in both slabs.
- Evidence: X14 (`x14_visible.py`: the rule of 6.4 on the picture grid; detector as the engineering
  judge's, 20 noise seeds, with the zone noise, tails and removal of the tables; A3). Superficial: Dice
  0.951, 0.944, 0.949 (mesh saturated, mesh and units with the flow response). Deep: 0.855, 0.809, 0.842;
  9.5 to 15 % of the deep centre-line pixels are above the noise in the picture and not labelled. A deep
  capillary: ridge 0.59 to 0.66 in signal units without speckle, 0.75 to 0.85 in the picture, noise level
  0.53. With the ridge times 1.3 the centre-line misses fall to 1 % and Dice is 0.857 and 0.879; what is
  left is width (16 to 19 % of the labelled pixels are under the noise).
- Remedy: seen = ridge x gain(n) >= theta, with gain(n) the expected largest of the n cells the lumen fills
  at that place (1.24, 1.38, 1.49, 1.74 for 2, 3, 4, 8; `plateau_gain` generalised); visible = seen and
  c x gain >= max(theta, 0.5 x ridge x gain). Then measure V3 again; keep 0.90 only if it is met.

**4. `policy_thin` and `policy_deep` are quotas, and the thin label lies 62 % inside the thick one.**
- Place: 6.5 (rules of `policy_thin`, `policy_deep`); 8.5 V4; T-L10.
- Fault: both rules take vessels "until the length is" a fixed number, so every picture of the data set has
  the same length of label whatever it shows: in a dim scan the rule reaches down to capillaries it leaves
  out of a bright one. A grader has a level, not a quota. And `policy_thin` holds the centre lines of all
  thick vessels, so at the fitted lengths its share inside `policy_thick` is 5.80 / 9.4 = 0.62 by
  construction, outside the 0.4 to 0.6 that T-L10 asks.
- Evidence: reading. Public labels (engineering judge, `engineering.md` 3.3): ROSE-1 thin 9.36 mm/mm2 with
  quartiles 7.65 to 12.3; share of the thin label inside the thick one 0.50; ROSE-1 deep 225 to 1,582
  labelled pixels per picture (evaluation protocol, section 2). The start value `deep_ring_um` 400 puts
  labels out to 0.7 to 0.8 mm from the centre, where the public 95th percentile is 63 px (0.62 mm).
- Remedy: one level per rule (`thin_level`, `deep_level`: mean ridge over theta at or above it), fitted so
  that the mean length over the fit eyes is the public mean; add to V4 that the spread between pictures
  lies within 0.67 to 1.5 of the public one. For the thick part of the thin label fit a share (0.8 of the
  thick length gives 0.50), or set T-L10 to what the rule gives. Start `deep_ring_um` at 250.

**5. The tail of a capillary is 0.82 to 0.91 of the capillary, not 0.61.**
- Place: 3.8, T = `tail_weight` x plateau_gain x (noise-free signal above) x eta; D8.
- Fault: `plateau_gain` is the gain of the largest of 8 cells. A capillary's own picture value is its
  noise-free signal times the gain of 2 or 3 cells (1.17 to 1.29 measured). So the weight that was fitted as
  "copy over vessel" on trunks is applied to capillaries 1.3 to 1.5 times too strong. In the export design
  the tail was the weight times the speckled signal itself.
- Evidence: X1 for the gains (clean ridge 0.658, picture 0.77 to 0.85 in signal units, tail 0.70). X4
  (`x4_compose.py`, A3, `mesh_2001_3`, 3 seeds, everything of 3.8, 3.9 and 3.11 as written): without removal
  the correlation of the deep with the superficial slab is 0.57 (0.60 with the flow response), on the 6 mm
  network 0.68 to 0.71; real (Edmond) 0.32, export prototype 0.35, thin volume 0.62. With removal 25 % of
  the deep picture is residue of tails, density 0.53 saturated and 0.46 with the flow response (real 0.40),
  skeleton 29.5 and 26.0 mm/mm2 (20.3). With the tail as 0.61 times a second speckled projection of the
  cells above (same seeds): correlation without removal 0.34 at 3 mm and 0.51 at 6 mm, with removal 0.115
  (real 0.148), density 0.45 and 0.38.
- Remedy: T_v,S = `tail_weight` x largest over the cells above of S_v[k] x xi'_v[k], xi' a speckle of its
  own; no `plateau_gain` in it. T-A11 then also checks a lone capillary: its copy is `tail_weight` of its
  own picture value within 5 %.

### Looks wrong

**6. The plateau rises with calibre; in real exports it falls. V is not one unit.**
- Place: D4 and 3.7 ("a vessel that fills many cells reads above its mean"; `plateau_gain` = largest of 8
  cells = "one V"); 8.1; risk R6 ("a device that projects the mean would be a test; none is among the
  presets").
- Fault: the mechanism that sets a capillary against a wide vessel also sets a 100 um vessel against a 40
  um one. Real pictures show the opposite sign, so there is a test of D4 on disk, and D4 fails it. As a
  consequence "V" depends on the calibres in the field: every level given "in units of V" (noise, white,
  black) is 11 to 15 % off at 6 mm.
- Evidence: X3 (`x3_plateau.py`): the axis of a straight vessel over `plateau_gain`: 0.94, 1.01, 1.10,
  1.17, 1.21 at 30, 40, 60, 80, 100 um (expected largest of n cells: 1.74, 1.89, 2.00, 2.09 for 8, 12, 16,
  20). X11 (`x11_plateau_real.py`, the judge's `wide_vessel_measures`, per piece of 100 um: plateau over V of
  the picture against width at half height), plateau by class of width 35-50 / 50-65 / 65-80 / 80-100 /
  100-140 um:

  | | plateau over V | slope per 10 um |
  |---|---|---|
  | real Edmond, AngioVue HD 6 mm (80 pictures, 6,422 pieces) | 1.076 / 1.023 / 0.973 / 0.955 / 0.857 | -0.027 +- 0.0007 |
  | real AROMA 6 mm (95 pictures, 9,900 pieces) | 1.041 / 1.007 / 0.985 / 0.971 / 0.949 | -0.015 +- 0.0004 |
  | real AROMA 3 mm (109 pictures, 1,524 pieces) | 1.004 / 0.978 / 0.947 / 0.866 / - | -0.030 +- 0.003 |
  | chain A6 (mesh; units with real surfaces) | - / 0.944, 0.970 / 0.962, 0.972 / 0.961 / 1.052, 1.031 | +0.011, +0.009 |
  | chain P6 (mesh) | 0.932 / 0.932 / 0.958 / - / 1.070 | +0.013 |
  | chain A6 without speckle (control) | - / 0.988 / 0.996 / 0.986 / 1.000 | +0.002 |

  X2 (the 6 mm presets, first run): AngioVue HD V at grey 209 to 216 and 99th percentile 221 to 225, real 189
  and 202; PLEX 6 mm 188 against 171.
- Remedy: add "plateau against width" to 8.3 as a target the instrument alone decides. The attenuation by
  blood above of fault 2 (i) takes the rise away (deeper cells of a lumen are weaker looks, so the number
  of looks stops growing); whether it can also give the real fall has to be tried before it is specified:
  fit L on this slope and on fault 2's number together, then fit `speckle_cv` again. Until then define V
  in 3.7 as "a vessel of 40 um" and scale the `white` of the 6 mm presets by 1.11 to 1.15.

**7. Triton has no ceiling at grey 240; grain and beading cannot both be met on Triton and PLEX Elite.**
- Place: D10 ("in all 36 OCTAGON pictures the plateau equals the 99th percentile at grey 239: a ceiling");
  3.11 (`ceiling` 240, `white` 0.89 and 0.93; "dropped: a display white per picture"); D4 and D5 ("one
  constant on three devices"); 4.3 step 2.
- Fault: V and the 99th percentile are 239 in every real picture because each picture is scaled to its own
  bright end and clips at 255; a ceiling at 240 before the JPEG step leaves a hump at 232 to 243. With the
  ceiling gone, so is the explanation of Triton's smooth wide vessels. In the chain grain over beading
  rises with the speckle from 0.50 at a CV of 0.20 to 0.72 at 0.60 and is 0.65 at 0.45, where the beading
  fits (E3's series); real AngioVue 0.55, PLEX Elite 0.44, Triton 0.39. Fit step 2 has one knob for two
  targets.
- Evidence: X13, X13b (`x13_ceiling.py`, `x13b_triton_display.py`; OCTAGON 3 mm superficial, 36 pictures,
  against the chain on two networks with the same signal and noise, JPEG 75):

  | | per mille of pixels at grey 226 / 236 / 240 / 246 / 255 | 238 to 241 | above 241 | V; 99th percentile | grain; beading |
  |---|---|---|---|---|---|
  | real | 0.72 / 0.66 / 0.66 / 0.56 / 2.19 | 0.26 % | 0.89 % | 239; 239 | 0.062; 0.159 |
  | 3.11 as written | 1.28 / 2.09 / 2.24 / 1.51 / 1.70 | 0.91 % | 1.81 % | 237; 246 | 0.052; 0.168 |
  | white per picture (99th percentile at 240, clip at 255) | 0.47 / 0.50 / 0.45 / 0.45 / 3.46 | 0.18 % | 0.88 % | 217; 239 | 0.112; 0.169 |

  Triton 6 mm the same (238 to 241: 0.22 % real, 0.91 % chain). PLEX 3 mm in the full composition (X10):
  grain 0.147 against 0.076.
- Remedy: Triton display = white per picture at a percentile of the superficial slab, clipping at 255, no
  `ceiling` field; the superficial linear picture is then needed for every slab (cheap; say so in 1.3,
  point 4). State grain over beading as a target per device and that the chain has one number for it.
  Nothing in the chain lowers the grain of wide vessels without lowering the beading of capillaries (less
  speckle for a device with four repeats lowers both); E5's two forms of extra beading were rejected. This
  is open and has to be said so, in D4, D5 and in the table of 3.7, before `speckle_cv` 0.45 is written
  into six presets.

**8. The slab gain multiplies noise and residue, which were fitted without it.**
- Place: 3.9 slab table (gain 1.25 for the deep slabs of A3, A6, T3, T6), 3.11 first line, D10; T-A11 and
  T-A14.
- Fault: the export designer fitted the deep noise and `removal_residue` on deep pictures as exported, with
  one display scale for all slabs ("ROSE-1 67 against 122 without removal"). Shown 1.25 times brighter, both
  are 1.25 times too bright. And real pictures say the factor is not a gain on the whole slab: the
  avascular zone of the real deep picture and of the real picture of both complexes have the same level.
  T-A11 ("reads `tail_weight` V in the raw deep picture, within 5 %") contradicts T-A14 ("the gain of a slab
  scales `linear`") on every preset with a gain.
- Evidence: real A3 (39 scans): zone of the deep slab mean 0.114 V, SD 0.078, black share 0.028; of the
  slab of both complexes 0.114, 0.075, 0.030. X4 as specified: deep zone 0.137 and 0.092; grey 95 on wide
  superficial vessels in the deep slab (real 63), copy +0.15 (real -0.05); slab of both complexes 0.122.
  With the gain on the kept flow only: deep zone 0.110 and 0.074, grey 84.
- Remedy: L_S = max(gain x kept, rho T, N), the display gain of every slab 1; fit the gain in step 3 on
  ridges only, as planned. Word T-A11 on the linear signal before any gain.

**9. K as a straight line in thickness is not the profile the noise numbers were fitted with.**
- Place: 3.9 ("K_Z = cells_min + cells_per_um x thickness", `cells_per_um` "his cells in tissue less his
  cells in the pit, over the nominal thickness"); D7; the fallback of section 10.
- Fault: the export designer's K rises from the pit value at 0.35 zone radii to the tissue value at 1.5
  zone radii (0.34 to 0.46 mm), a profile fitted on the fall of black pixels away from the zone. In the
  layer model the superficial zone reaches its nominal 102 um only at 1.0 mm. Between 0.2 and 0.8 mm the
  rule gives fewer cells than his fit, so a ring of dark speckle twice as wide. The fallback named in
  section 10 (his form) inherits this: his t is "the share of the slab's full thickness", a straight line in
  thickness again once it is read from surfaces; his numbers were fitted with a profile of his own.
- Evidence: X9, units layer files (the capillary specification's layer model), thickness of ILM to IPL/INL
  - 9 um: 0 to 16 um out to 0.2 mm, 15 to 29 um at 0.3 mm, 42 to 58 um at 0.5 mm, 78 to 87 um at 0.75 mm,
  101 to 103 um at 1.0 mm. K of the inner zone on A3, rule against fitted profile: 2.6 to 3.3 against 5.5
  to 6.3 at 0.3 mm, 3.2 to 3.9 against 6.2 to 6.6 at 0.4 mm, 5.5 to 5.9 against 6.6 at 0.75 mm. Share of
  zeros at 0.4 mm by the law: 7 to 11 % against 1 %. The deep zone is never thinner than 9 to 25 um in the
  pit (its two offsets), so its K there is 6.3 to 6.9 where the fit had 5.94.
- Remedy: K = `cells_min` + (`cells_full` - `cells_min`) (1 - exp(-thickness / h)), h a third number of the
  zone, fitted in step 4 on the ring (start 15 um); for the outer zone count the thickness above 18 um.
  With real surfaces the core of the zone is fine as it is (A6 zone 0.030 V, SD 0.039, black 0.40 against
  0.021, 0.039, 0.53; T6 0.056, 0.061, 0.22 against 0.042, 0.061, 0.26).

**10. The `speckle` setting of the randomiser moves the plateau.**
- Place: 5.3 table (`speckle`: log-normal, SD of the logarithm 0.10; `display_gain` 0.05); 3.7
  (`plateau_gain` "is computed from the preset, not from the acquisition's speckle setting"); V1.
- Fault: in the export design, where the setting comes from, speckle had mean 1 and did not move a wide
  vessel. Before a maximum it does. The brightness of wide vessels then varies between scans by more than
  in any real set, and against a fixed white.
- Evidence: X15 (c): `plateau_gain` 1.60, 1.74, 1.92 at settings 0.82, 1, 1.22; SD of the logarithm of the
  plateau 0.045 from this setting alone, 0.067 with `display_gain`; real 0.034 (ROSE-1), 0.013 (OCTAGON),
  0.063 (AROMA), the numbers 5.3 itself quotes.
- Remedy: divide the picture by the plateau gain of the acquisition's speckle (the unit V follows the scan),
  and fit the SD of `display_gain` per device on the real spread; or drop the randomisation of speckle.

**11. The brightness of a capillary steps with its depth modulo 5 um.**
- Place: 3.2 (cells floor((z - h) / 5) to floor((z + h) / 5), full coverage in each), 3.7; R6.
- Fault: a lumen is a whole look in every cell it touches, so a capillary has two looks or three by where
  it lies in the raster, and a thin one sometimes one.
- Evidence: X1 (`x1_phase.py`, A3, 8 seeds, parallel capillaries at 60 + u um): 6.5 um reads 0.403 to 0.414
  of the plateau in two cells and 0.444 to 0.452 in three (u = 2.0 to 3.0 um), with beading 0.20 to 0.21
  against 0.18 to 0.19; 5.0 um reads 0.311 in one cell (u = 2.25 to 2.75) against 0.38 to 0.39 in two; 8 um
  steps by 8 %. The noise-free signal is the same at every u. The calibration is not biased by this (two
  and three cells in 0.66 and 0.33 of the pieces, in the bed-coded networks as in the designs' own), but a
  bed whose depth drifts by a few um over 0.1 to 0.25 mm, as the capillary specification's beds do, is
  brighter and smoother in patches.
- Remedy: weight a cell's look by the height of lumen in it (signal x min(1, height / 5 um)^p with p small,
  or speckle interpolated between cell centres at the lumen's own depth). If it is left, say it in 3.13 with
  these numbers and add a test that pins the step.

**12. Start values of the Triton and PLEX noise are off by a factor that is known now.**
- Place: 3.9 noise table (T3, T6, P3), 3.11 (`white` 0.89, `ceiling`, `local_background`), 8.3 I9, I10.
- Fault: the Triton numbers were fitted behind a white of 1.05 without ceiling; behind 0.89 with a ceiling
  every level is 1.12 times higher against the measured V, 1.4 times in the deep slab with its gain. The P3
  floor (offset 0.133) refills the black that the local background of E6 had made.
- Evidence: X10 and X4 on `units_2001_3` (3 seeds). T3 superficial zone 0.048 to 0.055 V, SD 0.063 to
  0.068, black 0.25 to 0.29; real 0.027, 0.040, 0.335 (2.2 to 3.4 robust SDs). T3 deep zone 0.133 and 0.068;
  real 0.073 and 0.028. P3: black share of the picture 0.09 (real 0.20; E6 without the zone noise 0.21),
  zone SD 0.064 and black 0.058 (real 0.048 and 0.008).
- Remedy: none needed beyond the fit, but write these as the "chain" column of I9 and I10 so that nobody
  takes the table's values for tested, and fit the display (step 2, then 6) before the noise (step 4).

**13. Two-volume breaks cannot be fitted; on Triton the raises are counted as lines.**
- Place: D9; 3.5 (table and targets); 4.3 step 7 ("rates in closed form from the counts"); T-A13.
- Fault: a held offset in one of two volumes that are merged by their mean is a ghost at half weight for a
  few lines, not a break. The real AngioVue pictures have breaks (0.23 per picture along rows, 0.18 along
  columns; HD 0.12 and 0.21). On Triton the small raises alone produce as many detected bright lines as the
  events do, so one count has two sources.
- Evidence: X6 (`x6_motion.py`: the plan of 3.5 with its start values, displaced sampling, lines, full
  composition of the superficial slab, the judge's `line_events`; 200, 200 and 150 nominal pictures).
  A3: rows bright 0.085 (real 0.08), breaks 0.03 (0.23); columns bright 0.08 (0.15), breaks 0.01 (0.18).
  Of the 222 ends of the 111 planted held offsets that begin without a line, 64 of them of 2 px or more,
  the detector found 8 (and none of the 31 far ends of those that begin with a bright line). On P3 (one
  volume) it found 60 of 156 ends of the offsets of 2 px or more: breaks 0.365 per picture (real 0.58),
  which a rate of about 0.95 mends. T3: bright 1.40 (real 0.78), of which 0.66 are events; dark 0.29
  (0.17); breaks 0.19 (0.17); all 1.64 (0.97). To reach 0.23 on A3 the rate would have to be about six
  times the start value: four to five doublings of the vessels in every picture.
- Remedy: for merged devices add an event of the merged picture (a strip of B-scans displaced in both
  volumes, which is what a failed registration leaves), with `doubling_um` 0 and `displacement_um` set, and
  keep the one-volume ghost as the rarer kind. Fit the raises first with events off (on the share of
  variance in rows), then the events on what the detector finds beyond them.

### Unclear: cannot be coded or tested without a decision

**14. What `labels` needs is not in `Shot`, and labels are not in the cost.**
- Place: 1.1 (`Shot.clean` "in the acquired geometry", grid not said), 6.1, 6.4 ("on the fine grid, in the
  acquired geometry, with the beam of the shot"), 1.2 (the cache holds sampled cells), 3.14.
- Fault: `visible` and the policy labels need the largest s[k] of each slab on the fine grid for each
  volume with the shot's beam. `acquire` has it one cell at a time and returns it on the picture grid at
  most. `labels(scene, shot)` therefore repeats the beam step of the acquisition (two Gaussian filters per
  cell and volume on the fine grid), or `acquire` has to keep per slab and volume one fine map (6.5 MB each
  at A3, 17 MB at P6), which the specification forbids ("nothing else is cached"). In the export prototype
  labels were two thirds of the time of a scan (7.8 of 11 to 15 CPU s, engineering judge); 3.14 gives the
  cost of occupancy and acquisition only.
- Remedy: the scene keeps, per fast axis and beam width, the fine map of the largest noise-free cell of
  each slab beside the sampled cells (a displaced B-scan is a shift of it); say on which grid `Shot.clean`
  is; measure the labels in T-A17 and write the number into 3.14.

**15. A data set of 10,000 scans: no total, one process, a table that cannot be appended.**
- Place: 7 ("one process, one scene alive at a time; a scan whose files exist is skipped ...; the row of a
  scan is written last"; default `--scans-per-scene 1`); 3.14.
- Fault: with one scan per scene, the default, D2's saving is not used: every scan pays eye, network and
  scene. `scans.parquet` cannot be appended row by row, and a run taken up again skips the scans whose
  files exist, so their rows (settings, events, counts) are not in memory when the table is written.
  Nothing allows several processes to share one output directory.
- Evidence (CPU seconds, timed here unless said; X16): eye 8 (`plexus.run` 7.0, `vessel_nodes` 1.1);
  network of a 3 mm field 5 to 10 (capillary specification); scene 15 to 17 at 3 mm (occupancy of 87,000
  segments 9 to 12, beam and law 5 to 6) and 31 to 55 at 6 mm (occupancy of 347,000 to 382,000 segments 30
  to 48); one acquisition of three slabs without motion and without labels 0.4 to 0.9; labels unknown, 6
  to 10 at 3 mm and 11 to 28 at 6 mm in the export prototype. Per scan with a new eye about 35 to 46 s at
  3 mm and 70 to 130 s at 6 mm: 100 to 130 and 200 to 370 CPU hours for 10,000 scans, four to five days
  and one to two weeks in one process, nearly all of it eye, network, scene and labels. About 57 files
  per scan (45 label arrays, each its own file): 570,000 files and of the order of 20 GB (the engineering
  judge's 63 label arrays of one scan were 1.15 MB compressed); with `--fine-labels` sixteen times the
  label pixels. Memory is not the limit: peak 0.39 to 0.47 GB at 3 mm and 0.45 to 0.68 GB at 6 mm for scene
  and acquisitions (X2, X10).
- Remedy: one JSON row per scan beside its pictures, written last; `scans.parquet` made from the rows by a
  closing step that can be run again; `--eyes` as the unit of a process, so that four processes with
  disjoint eyes fill one directory; the float labels of a scan in one npz; state the totals above in 3.14;
  vectorise the occupancy over segments (it is half of a scene).

**16. Ten tests fail a right implementation or cannot be coded as worded.**
- T-R1 (raster "within 1 % ... at 0, 30 and 45 degrees, whatever its place within a fine pixel, radius 2 to
  50 um"): the coverage rule of 3.2 is exact only along the axes of the grid. X15 (a): coverage over true
  area 0.958 to 1.049 at a radius of 0.81 fine px (a 4 um lumen at A3), 0.977 to 1.018 at 1.5 px, 0.978 to
  1.000 at 4 px; below half a fine pixel 0.91 to 1.13 (a lumen under 4.7 um at T6, half of all capillaries
  if `scatter_inset_um` is 0.9). Remedy: 5 % up to 2 fine px, 2.5 % above; or sub-pixel
  centres at the edge, as the mask rule of `retina/dataset.py` has them (4 x 4).
- T-A12 (share of zeros of the noise "within 3 %" on one empty field): in tissue the share is 1.03 % and
  varies by 3.3 % of itself between fields; 78 of 200 fields are outside (X15 b). Remedy: test zeros at the
  pit's K (26.6 %, varies by 0.9 %), mean and SD anywhere.
- T-A9 ("over a vessel that fills exactly 8 cells the mean of the projection is `plateau_gain` within 1 %"):
  true only for a lumen whose top and bottom lie on cell borders; a round vessel of 30 um in 7 cells reads
  0.939 where the largest of 7 would give 0.972, one of 40 um in 9 cells 1.010 against 1.025 (X3); E3
  itself had 1.71 against 1.741. Remedy: a flat channel 40 um deep, or 3 %.
- T-A11 against T-A14: fault 8.
- T-L3: fault 3. T-L10: fault 4.
- T-C1 ("`check_network` refuses each of the seventeen cases"): the list (`engineering/tools/edge_cases.py`)
  holds the baseline, which must pass, three seeds, a field centre, an acquisition setting and a slab name,
  none of which `check_network` is given. Remedy: name for each case the function that refuses it.
- T-M3 ("no function of `octa_measures` takes anything but a picture, a pixel size and a mask"): the code
  to be ported reads a deep slab against V and the zone of the superficial picture
  (`measure_picture(..., reference=...)`, `slab_relation(sup, deep, ...)`) and masks an icon by device
  (`valid_mask(device, shape)`). Remedy: "no function takes a flag that says real or rendered".
- T-A3 ("the process has grown by less than 100 MB"): the allowed cache alone is 62 MB at A3, 154 MB at A6
  and 120 MB at P6 (cells x A-scans x 4 bytes x axes x two beams). Remedy: say from when it is counted and
  on which preset.
- T-A4 (speckle of two seeds on a wide vessel correlates below 0.05): on the 2,000 to 5,000 pixels of a
  wide vessel the standard error is 0.014 to 0.022; the bound is 2.3 to 3.5 of them. Remedy: 0.08, or
  several vessels.

**17. Behaviours left open.**
- Place and fault: (a) 1.1, 1.3: `acquire`, `draw` and `write_dataset` with a seed of -1, 1.5 or 2^64 + 5
  (three of the seventeen cases; the package's rule is a whole number from 0 up, `ValueError` otherwise);
  `acquire(slabs=...)` and `labels(slabs=...)` with a name the preset does not have. (b) 3.9: "Gaussian-
  filtered with (`corr_slow_px` along rows, `corr_fast_px` along columns)": read as English this puts the
  slow correlation along the fast axis; read as array axes it is right. It matters on PLEX (0.85 and 0.6).
  (c) 3.11: how the Gaussian of the local background and the trend of the row means treat the edge (3.8
  says "edges repeated" for `smooth_px` only; E6 used "nearest"). (d) 5.3: `speckle`, `background` and
  `black_shift` do not say how `amount` enters, yet T-D3 wants `amount` 0 to give the nominal scan. (e) 3.1
  and 6.1: "both use the mean of four" against "the mean of each block of 4 x 4 fine pixels"; "fine row R
  belongs to B-scan floor(R / 4)" holds for the fine grid of the field, not for the scene's, which begins 32
  fine pixels earlier. (f) 6.5, V4: "length" of a one-pixel line label (the public 9.36 mm/mm2 at a
  fraction of 0.082 implies a length that counts diagonal steps as 1.41).
- Remedy: one sentence each; for (b) name the axes ("across B-scans", "along a B-scan").

**18. The Dataset Rules of the package are not carried over.**
- Place: 7 (`dataset.json`: "command line, package version, ..."; `labels.json`); `CLAUDE.md`, Dataset Rules.
- Fault: the existing data set command has a format version, a data dictionary with one source that the
  written tree is checked against, a README whose every number is computed from the run and which says what
  the data are not, a version string without its local part that says when it is not the code that ran,
  and it prints `vessel_dataset OUTPUT_DIRECTORY ...`, never a path of the machine. Section 7 has none of
  these; "command line" as typed would put local paths into a data set that is passed on. T-L8 covers
  arrays against `LABELS` only.
- Remedy: `octa.dataset.FORMAT_VERSION`; a dictionary of tables, pictures and other files with a check as
  `retina.dataset.check_dictionary`; a README written from the run (what the pictures are: simulated, which
  presets, which numbers come from which real set with its licence and citation; what they are not); the
  version by `network.package_version()` and `runs_as_installed()`; the command with `OUT` and `DIR` in
  place of paths.

**19. The spread target cannot be read on four eyes, and presets are fitted on the harness's test parts.**
- Place: 5.3 and 8.5 V1 ("60 randomised acquisitions ... on at least four eyes ... between 0.67 and 1.5 of
  the real SD"); 4.2 and 4.3 (A3 fitted on "ROSE-1, 39 scans").
- Fault: the real SD of median grey, 99th percentile or zone level is taken over 36 to 109 eyes and holds
  what differs between eyes; four eyes give that part with three degrees of freedom (a 95 % range of 0.27
  to 1.77 for the ratio of SDs), so V1 passes or fails by the draw of the eyes. And the 39 ROSE-1 scans
  include the 9 test subjects of the harness, the 55 Edinburgh regions its test regions 31 to 55; the
  protocol keeps label rules to the training part, and a preset tuned on the test pictures' own statistics
  is a softer form of the same leak. Every real AngioVue 3 mm number in sections 3 and 8 is over all 39
  scans or all 55 regions. A note that appeared in `judging_instrument/` while I worked
  (`NOTE_FROM_THE_COORDINATOR_0810_TEST_PARTS.md`, file time 08:01) asks for the same; I found the point
  before I saw it and the two agree.
- Remedy: V1 on one scan per eye over as many eyes as real pictures (the acquisitions are cheap), or on
  the within-eye part alone against repeated real scans where a set has them. As the note has it: every
  fit of a preset and every target a fit aims at uses, of the sets in the harness, the development parts
  only (ROSE-1 train folder, 30 scans; Edinburgh regions 1 to 30; OCTA-500 not at all), the AngioVue
  numbers quoted so far are start values to be measured again there, OCTAGON, AROMA and the Edmond
  controls may be used whole, and a test of the fit code refuses a list of files that holds a test-part
  file. Label rules stay with the training parts proper (ROSE-1 01 to 25, regions 1 to 21), as the
  protocol says. The same holds for the two targets I propose in faults 2 and 6 where they are read on
  ROSE-1: the A3 number given there (63 of 198) is the judge's over all 39 scans.

**20. The gains 1.25 and 1.05 are not the judge's measurement.**
- Place: 3.9 slab table; 3.11 evidence.
- Fault and evidence: `measure.md` 4.5: where the deep slab is the brighter, the combined picture shows
  grey 50, 90, 130, 170 as 39, 71, 105, 142 (0.78 to 0.84); where the superficial is, as 51, 93, 139, 183
  (1.02 to 1.08). So deep over combined is 1.20 to 1.28 and deep over superficial about 1.31; the table has
  1.25 / 1.05 = 1.19. The superficial factor is not constant (1.02 at grey 50, 1.08 at 170), which a gain
  cannot be.
- Remedy: with fault 8's form, fit the two gains on ridges in step 3 and report the pairs above as the
  check.

### Minor

**21. scikit-image is a requirement of the package.** 6.3 has the thinning "written in `raster.py` (no
dependency on scikit-image, which the package does not have)". `setup.py` lists `scikit-image`,
`vnv/structure.py` imports `skimage.morphology.skeletonize`, the judge's `measures.py` that work package 0
ports uses it, and the harness thins centre lines with it. Remedy: use `skeletonize`; drop T-R5 and the
"numpy alone" of T-R4 for lines; add scikit-image to the dependencies of 1.1.

**22. Two sources.** (a) 3.3 marks `flow_v_ref` 1.3 mm/s "P: Hwang 2023". Hwang gives a decay rate; the 1.3
mm/s is the adaptive-optics speed of another study that the thin-volume designer paired with it
(`physics/design.md`: "speeds: depth_flow_verified, row 33"), and the research file says "no link from decay
rate to speed in mm/s". Kind A, and T-P2 should not let it pass as P. (b) 3.9 takes Gao's line to zero (g =
0 at a reflectance 0.46 decades down) and B6 tests it at S 767; the research file has "floor below S about
900". With tilt, vignette and floaters the reflectance falls below that floor routinely: between -0.46 and
-0.5 decades the noise is exactly 0 while flow is still at full strength. Remedy: g not below its value at S
900 (0.55).

**23. The harness.** (a) "The identifiers sort by eye, so no eye is on both sides" of the 90 % cut: only
when the number of pictures per eye divides the cut (25 eyes with 2 scans: the 23rd eye is on both sides).
(b) `simset.load` resamples when abs(pixel / 9.87 - 1) > 0.05; 9.375 / 9.87 = 0.94985, so `triton_3mm` is
resampled, not "on the border". (c) `e<eye, 5 digits>` sorts wrongly from eye 100000, and the package takes
seeds of any size. Remedy: the command puts whole eyes on either side and says which; pad to the longest
eye of the run.

**24. Margin.** 2.1 raises when "the field with a border of 0.1 mm" is not inside the network; the fine
grid reaches 8 A-scans beyond the field, which is 75 um (T3; the text says 79), 120 um (A6) and 150 um (T6).
A delivered network with a margin of 0.1 mm passes the check and leaves the outer 20 to 50 um of the grid
empty, which a displaced B-scan reads. Remedy: border = 8 pitches + 3 beam sigmas.

**25. Two sentences about fields.** (a) Section 12, Q9: "with it the deep bed lies wholly in the Zeiss deep
slab". Inside 0.9 mm the Zeiss cut lies below the deep bed (at 0.5 mm: cut 101 to 121 um, INL/OPL 77 to 98
um); 20 to 21 % of the deep bed of a 3 mm field is in the superficial slab only (X9); the capillary
specification's K1 is measured between 1 and 3 mm. It is no fault of the picture: with real surfaces the P3
deep slab has density 0.063 and skeleton 3.2 mm/mm2 against 0.093 and 4.8 with E6's flat cut (real 0.068
and 2.9). But E6's P3 numbers were found with three beds in the superficial slab everywhere, where the
real rule has all four inside 0.9 mm.
(b) 7: `temporal` "the side taken from the preset": the capillary specification's temporal field is 3 mm at
(-4.24, 4.24); at 6 mm its corners lie 9 mm out and `check_field` may refuse it.

**26. Constant centring and laterality.** Every `fovea` field is centred on the fovea exactly and every eye
has its disc at positive x. In the real sets the centre of the avascular zone lies 118 to 185 um (median;
quartiles 71 to 321 um) from the centre of the picture, and both eyes occur. The harness trains on random
windows with flips and quarter turns, so its scores do not see this; a whole-picture task (zone
segmentation, artery and vein) does. Remedy: a fixation offset (normal, SD 0.10 to 0.15 mm per axis; the
field centre is an argument of `build_scene`, so it is drawn per scene, and the labels follow by
construction) and a mirror flag recorded in the row of the scan.

**27. T-M4** searches the repository for files with the digests of the cached sets. A crop, a re-encoded
picture or an array in a test passes; 4.4 forbids those too. Remedy: also refuse any picture file in the
repository outside a named list, and any array literal above a size in `octa/` and its tests.

## 3. Tested and found sound

- The copy of the E3 chain reproduces E3 to every digit (X0).
- `plateau_gain` (1.000, 1.427, 1.479, 1.741, 2.005), `overlap_b` (0.32 at 3 mm; 0.41, 0.52 and 0.33 for
  A6, T6 and P6), the flow weights 0.54 and 0.42, and Gao's numbers in B6 and B7 are right as arithmetic.
- The bed-coded depths did not bias the calibration of `speckle_cv` (X1, part B).
- 6 mm capillaries are not too dim, which I had expected from Su's B rising with the pitch on top of the
  travel of the beam and `smooth_px` (X2): AngioVue HD ridges 0.468 V, beading 0.153, grain 0.091, density
  0.289, skeleton 9.0 mm/mm2 against 0.492, 0.164, 0.086, 0.291, 8.1; Triton 6 mm ridges 0.574, beading
  0.154, wide vessels 80 um, density 0.36, skeleton 9.0 against 0.512, 0.151, 78, 0.33, 9.4 (saturated
  flow). PLEX 6 mm misses as the specification says it would (ridges 0.59 against 0.72, grain 0.165 against
  0.107, density 0.50 against 0.68).
- The zone noise law of 3.9 gives the export prototype's zone on A3 when it is run in this chain (0.037 V,
  SD 0.041, black 0.29; export prototype 0.037, 0.045, 0.32; real 0.024, 0.033, 0.40), and with it the gap
  beside a ridge rises to 0.121 V (real 0.135; E3 without it 0.07 to 0.10).
- Slabs cut from real surfaces give the same A3 and T3 pictures as the flat cuts of E3 and E6 at 3 mm, and
  a better P3 deep slab (X10).
- The intermediate bed lies in the deep slab by AngioVue's cut (96 % of its length) and in the superficial
  slab by the published Topcon cut, with real depths as with the bed-coded ones (X9): D16 was tested on the
  right question.
- Held offsets do not leave breaks in tell-tale pairs: P3 pictures with 0, 1, 2, 3 or more breaks 145, 42,
  9, 4 of 200; real AROMA 71, 20, 15, 3 of 109 (X6).
- Memory: 0.39 to 0.68 GB for scene and acquisitions, 3 and 6 mm; a disc field needs 134 cells for a PLEX
  `retina` slab (greatest Bruch's membrane 667 um), under the limit of 200.
- The registration rule of 3.1 and 6.1 (picture: mean of the four fine pixels at the A-scan centre; labels:
  block mean) is symmetric about the A-scan centre: no offset by construction. I did not build the label
  module to measure it.

## 4. Not tested

The label module beyond `visible` (fine grid, lines, thinning, zone labels, artery and vein); the
randomiser (order of draws, rates); reflectance, floaters, blinks, defocus; `speckle_corr` and the row
offsets of PLEX; the PLEX `retina` slab; any rendering of a disc or temporal field; the data set command;
the harness itself. Networks: three of the judge's bed-coded networks and three units networks with their
own depths, one eye per size; nothing was run on a network of the capillary specification, which does not
exist yet. The remedies marked "tried" were run once each and are sketches, not fits.

## 5. What to change before which work package

- Before anything: fault 1 (the gate), fault 16 (tests), fault 17 (open behaviours), fault 21. One hour of
  editing each; they cost days only if met in the middle of a package.
- Before work package 1 (presets): fault 7 (no `ceiling` field; white per picture for Triton), fault 8
  (gain on kept flow), fault 9 (third number of a zone), fault 22.
- Before work package 5 (core): decide faults 2 and 6 together. If the signal of a cell is attenuated by
  the blood above it, that is one line in step 4 or 7, and it changes `plateau_gain`, the calibration of
  `speckle_cv` and the checkpoint. If it is put off, E3 can be rebuilt as it is, but then say in the
  specification that deep slabs of 6 mm fields are wrong and that V is the plateau of a 40 um vessel.
- Before work package 6: fault 5 (tail), fault 12.
- Before work package 7: fault 13 (an event of the merged picture).
- Before work package 8: faults 3, 4, 14.
- Before work package 10: faults 15, 18, 23, 26.
- Before work package 9 and 11: faults 10, 19, 20; add the two new targets (grey on wide superficial
  vessels in the deep slab; plateau against width) to section 8, both measurable today on open sets with
  `attack_work/scripts/x11_plateau_real.py` and the judge's `slab_relation`.

## 6. Files

- `design/judging_instrument/spec_attack.md`: this report.
- `design/judging_instrument/attack_work/LOG.md`: the running log.
- `design/judging_instrument/attack_work/scripts/`: `chain.py` (the chain), `selfcheck.py` (X0),
  `x1_phase.py`, `x3_plateau.py`, `x4_compose.py` with `x4_presets.py` (X4, X2), `x6_motion.py`,
  `x9_surfaces.py`, `x10_surfaces_render.py`, `x11_plateau_real.py`, `x12_checkpoint.py`,
  `x13_ceiling.py`, `x13b_triton_display.py`, `x14_visible.py`, `x15_small_checks.py`, `x16_timing.py`. Run as the task
  says (`PYTHONPATH=... /opt/vev/bin/python script.py`); the three that open real pictures with
  `python -I`.
- `design/judging_instrument/attack_work/*.json`, `x4/`, `x10/`: numbers and rendered pictures. The one
  sheet with real pictures (`x10/sheet_triton_6mm_deep.png`) shows OCTAGON only. No ROSE picture was opened
  and no UT-FSOCTA file was read.
