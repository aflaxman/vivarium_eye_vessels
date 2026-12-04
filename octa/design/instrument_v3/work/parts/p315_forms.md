### 3.15 Forms: what a preset declares, and why no preset has moved (new in version 3)

A **form** is a choice between two rules of the chain that the evidence has not closed, or has closed for
the rule and not for its numbers. A preset declares each as a word or as a number whose 0 means "as
before", and the record of a shot carries them (3.12). The forms of this version:

| Form | Field | What every preset holds | The other form | Settled, and on which evidence | Open |
|---|---|---|---|---|---|
| law of one look | `look_law`, `speckle_pairs` | `lognormal` | `weibull`: the mean of P Weibull variates (3.7) | that a look of a normalised estimator has the Weibull form and not the log-normal one: the raw volume, checked, and nothing else (one eye, one research system). That the look multiplies the flow signal per A-scan before the maximum over the cells: the same | P for a device (which pairs of its repeats it uses); the CV under this law for every preset; whether a picture can show the law at all (on real layouts it did not) |
| count of looks | `looks_rule` | `plus_one` (D17) | `at_least_one` (I1) | nothing: neither the raw volume nor pictures of real layouts decide | which rule; it may differ by device (brightness of blood against tissue, width of the bands: a hypothesis from one synthetic) |
| limit of the looks | `looks_max` | 8 (12 on A6) | another number | that it is a model of the device's output and not of the light (raw volume, checked); that the plateau of a projection does not rise with the calibre (the same; A1) | its value: pictures do not pin it (interval = box; a planted 8 came back as 10 to 13); why A3 is near with 8 and A6 with 12 |
| correlation of the looks along depth | `speckle_depth_um` | 0 | a Gaussian of that FWHM along depth | that it is real for a split spectrum and follows the band: 18.8, 13.8, 9.4 um for bands of a quarter, a third, a half, 4.2 um without a split (raw volume, checked) | its value for a device (the split is not public); pictures do not pin it |
| overlap constant | `overlap_b` | 0.32 by Su's table; 0.50, 0.55 (T3, P3: start values of version 2) | another number | the law (D3, published); the AngioVue's numbers as published numbers | whether real layouts want a lower one on the AngioVue (every fit says so, and the lumen of a traced line can say the same); the Triton's and the PLEX Elite's |
| blur beyond the beam | `smooth_px` | 0.5, 0.5, 0.55, 0.55, 0.58, 0.42 | another number | that it is not to be fitted on the edge of wide vessels (forms check) | the 0.9 to 1.7 um of ridge width that every form misses on tracer layouts at these values (0.55 um of it is the tracer's choice of lines on a planted truth); beam or blur |
| tail by calibre | `tail_by_calibre_um` | 0: one weight | a weight that rises with the calibre (3.8) | that the weight rises with the calibre and that the tail has its own grain (raw volume, checked) | the function and its number on any device; the tail under a capillary |
| growth of the floor's grain | `Noise.scale_per_um` | 0 | a scale that grows with the tissue (3.9) | that it is no law of the instrument, and that a cut does not make the growth in this family (forms check) | what does grow on the AngioVue's vessel-free tissue; what the ring holds between its lines |

**Why every preset keeps what it has.** Every number of every preset was set with the forms of its
column "holds": the CVs, the looks seen, the constants, the whites and the noise in units of V. The forms
are not independent switches:

- With the Weibull law at 0.60 and 8 looks the plateau gain is 1.96 where the preset has 1.74; with 11
  um along depth 1.72, with 18 um 1.56. A capillary of 6.5 um over the plateau is 0.74 under the preset,
  0.71 to 0.79 under the Weibull law with D17 and 0.58 to 0.62 with I1 (raw volume check, on volumes built
  by the model's laws).
- A CV does not carry from one law to the other (3.7), and a constant belongs to the count of looks it was
  fitted with (3.4). The nearest that any experiment has to an equivalent: on the AngioVue's check
  regions the Weibull law at a CV of 0.52 with the published constant gave, to the check's statistics of
  thin vessels, the same picture as the preset (the log-normal law at 0.45), and wide vessels that were
  2.6 SD too smooth by the judge's grain on the ROSE-1 check scans, where the preset is 0.2 SD off (forms
  check). It is no entry: a preset that is switched to `weibull` by hand has no CV that anybody fitted.
- The patch of the continuity experiment (I1, I2 and its start values) made 13 of 18 or 19 superficial
  quantities better on an unseen eye on Triton and AngioVue and 10 of 17 worse on the PLEX Elite; a lone
  capillary became 22 % (AngioVue) and 13 % (Triton) dimmer against a wide vessel, and the open look that
  it gave was in part a capillary that was too dim (continuity check; the renderer update saw the same
  once it had fitted the constant).
- The numbers that the fit on real layouts proposed for the specification were pairs that no fit had
  returned; rendered, they were worse on the check parts than the preset they would have replaced, and
  on networks they undid what the renderer update's form had gained (forms check).

So a preset moves from one form to another only as a whole and only through the joint fit of 4.3, with
its check. Until then: the pictures of this chain are those of the built core, a data set is made with
the forms that its presets hold, and its README names them (7.4).

**What the forms cost in code** (package C, 10.2): `look_law` and `speckle_pairs` act in `largest_look`
and in the gains; `looks_rule` in `raster.occupancy`; `speckle_depth_um` is built, and the unit V follows
it (3.7); `tail_by_calibre_um` and `scale_per_um` act in package 6. With every form at what the presets
hold, every array of the built core is the array it is today (T-A20).
