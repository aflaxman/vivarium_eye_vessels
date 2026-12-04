# The OCTA instrument model: the specification

Final form, 3 December 2026. Written from two designs ("physics": a thin volume; "export": layers in the
plane of the exported picture), the reports of the measuring judge and of the engineering judge, a blind
panel, five experiments made while writing version 1, an attack on version 1 that found 27 faults, and the
experiments made to answer it. It says what is to be built in `vivarium_eye_vessels`, in a form that can
be implemented without the designs at hand. Version 1 is kept beside this file as
`design/instrument_spec_v1.md`.

Evidence, all under
`/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/judging_instrument/`:
`measure.md` (both prototypes against real exports, one code, twelve networks), `engineering.md` (both
prototypes on fifteen unseen networks), `panel.md` (the panel, scored), `spec_work/LOG.md` (the experiments
E1, E3, E4, E5 and E6 of version 1; the number E2 was not used), `spec_attack.md` with
`attack_work/LOG.md` (the attack and its experiments X0 to X16), `spec_answers.md` (what became of each
fault) with `answer_work/LOG.md` (the running log of the experiments A1 to A10 of this version; scripts in
`answer_work/scripts/`, numbers in `answer_work/out/`). The experiments are small: a chain of a few
hundred lines on networks of the designs, measured with the measuring judge's code. They decide between
alternatives; they are not a validation of the instrument, and sections 8 and 11 say what they did not
measure. The network that the instrument is given is specified in `design/capillaries_spec.md`, version
2 (written 06:52 on 3 December, 172,875 bytes, md5 b8fdffc680a9d5591edd17c0da925373); it has not changed
since version 1 of this text was checked against it.

Words used throughout. **Thin volume**: the prototype in `design/physics`. **Export prototype**: the one in
`design/export`. **Network**: nodes and segments of one field of one eye in exchange format version 1.
**Surfaces**: the layer boundaries of that eye as functions of place. **Preset**: one device, scan pattern
and export software, as numbers. **Scene**: one network and its surfaces seen by one preset; everything that
does not depend on a single scan. **Acquisition**: one scan of a scene. **Shot**: what an acquisition
returns. **Slab**: the part of the retina between two surfaces that a device projects into one picture.
**Cell**: one of the depth cells of 5 um into which the instrument divides every A-scan. **Look**: one
independent reading of the fluctuating signal of moving blood; a lumen has one look and one more for every
5 um of its height (3.2, 3.7). **V**: the grey level of the plateau of wide vessels in a picture, as the
measuring judge reads it; brightness "over V" is relative to it. **Development part**: of a real data set
that the evaluation harness also tests on, the part it does not test on (4.3). **Not run** marks whatever
no experiment of either version has run; for each such item the text says what, if anything, an
experiment showed instead.

Lengths are um unless mm is written; depths are below the inner limiting membrane (ILM) of the layer model at
the same (x, y);
the frame is the engine's (fovea at the origin, disc at positive x, +y superior). A picture has +y at the
top and positive x at the right.

Real pictures are named by their data set: ROSE-1 (Optovue AngioVue 3 mm; restricted: Ma et al. 2021,
doi:10.5281/zenodo.12775880), OCTAGON (Topcon Triton, CC BY-NC 4.0), AROMA (Zeiss PLEX Elite 9000, CC BY
4.0), the Edmond controls (taken to be AngioVue HD 6 mm; CC0), the Edinburgh regions of Giarratano et al.
(AngioVue 3 mm, CC BY 4.0). No UT-FSOCTA picture was read for this specification. A real number of ROSE-1
or of the Edinburgh regions is of all pictures of the set where it is quoted from the judges or the
designers, and of the development part where this version measured it; each place says which (4.3, 8.1).

### What changed from version 1

The attack's faults by number (`spec_attack.md`), what was done, and where. "Run" names the experiment of
this version that the change rests on.

| Fault | Change | Section | Run |
|---|---|---|---|
| 1 first checkpoint cannot run, windows too narrow | a synthetic network that the test builds, windows for the mean of four seeds; the cached networks through an adapter, with checksums; both measured again on the final chain | 2.3, 9 (T-A18), 10.1 | A7 |
| 2 trunks in the deep slab | an A-scan sees the first `looks_max` looks of blood; labels follow the picture; two new targets | 3.7, 3.9, 6.2, 8.3 (I22), T-A10, T-A19 | A1, A4 |
| 3 `visible` in the deep slab | the rule compares the expected picture value (signal times the gain of the looks seen) with the noise, and the width is limited by the noise level | 6.4 | A5 |
| 4 thin and deep policy labels are quotas | a level per rule instead of a length; the spread between pictures is a target; the share inside the thick label is measured, not set; ring from 250 um | 6.5, 8.5 (V4), T-L10 | not run |
| 5 tail of a capillary too strong | the tail is the weight times a second speckled projection of the cells above | 3.8, T-A11 | A4 |
| 6 plateau rises with calibre | the limit on the looks makes V one unit; a new target (plateau against width), met on no device by the chain alone and said so | 3.7, 3.11, 8.3 (I23), R6 | A1, A3, A4 |
| 7 no ceiling on Triton; grain against beading | a white per picture, no `ceiling` field; start values of speckle and overlap constant per preset; the miss on the one-volume devices stated | 3.4, 3.7, 3.11, R6 | A4 |
| 8 slab gain on noise and residue | the gain of a slab multiplies its in situ flow only | 3.9, 3.11, T-A11, T-A14 | A4 |
| 9 K as a straight line in the thickness | checked by a run: the straight line is nearer to the real zone than the proposed saturating law; kept, with the ring as an explicit statistic of the fit | 3.9, 4.3 step 5 | A4 |
| 10 speckle setting moves the plateau | V follows the speckle of the acquisition; `display_gain_sd` per preset | 3.7, 3.11, 5.3, T-A16 | arithmetic |
| 11 brightness steps with depth modulo 5 um | looks by the height of the lumen, shared out over its cells | 3.2, 3.7, T-A9 | A1, A2 |
| 12 Triton and PLEX noise start values off | the chain's numbers are in the tables with stars; the display is fitted before the noise | 3.9, 4.3 | A4 |
| 13 two-volume breaks cannot be fitted | strips of the merged picture; raises fitted before events | 3.5, 4.3 step 7, T-A13 | A6 |
| 14 what `labels` needs is not in `Shot` | the scene keeps two fine maps per slab; `Shot.clean` defined; labels timed | 1.1, 1.2, 6.4, 3.14, T-A17 | - |
| 15 cost and resumption of a data set | a row per scan, a closing step, several processes, one npz per scan; totals | 7.2, 7.3, 3.14 | timings of A4 |
| 16 ten tests | each reworded with a tolerance that a right chain meets | 9 | A1, A5, A7, A9, A10 |
| 17 behaviours left open | seeds, slab names, axes of the noise, edges of filters, `amount`, grids, length of a line | 1.3, 2.1, 3.9, 3.11, 5.3, 6.1, 6.3 | - |
| 18 Dataset Rules not carried over | format version, checked dictionary, README from the run, version rule, no path | 7.4, T-DS5 | - |
| 19 spread on four eyes; fits on test parts | V1 on thirty eyes; fits and their targets on the development parts only; the new tables use the ROSE-1 training folder | 4.3, 5.3, 8.1, T-F1, R18 | - |
| 20 the gains are not the judge's measurement | start values, fitted on ridges; the judge's pairs reported as a check that one gain cannot meet | 3.9, 4.3 step 3 | - |
| 21 scikit-image is a requirement | `skeletonize`; no hand-written thinning | 1.1, 6.3 | - |
| 22 two sources | `flow_v_ref` is assumed; Gao's floor | 3.3, 3.9, 8.2 (B6) | - |
| 23 harness split, pixel, identifiers | whole eyes on either side of the cut; Triton is resampled; eye digits | 7.3, T-DS2 | - |
| 24 margin | border of 8 pitches plus 3 beam sigmas | 2.1 | - |
| 25 two sentences about fields | Q9 corrected; fields per preset | 7.1, 12 | - |
| 26 centring and side of the eye | a fixation offset per scene and left eyes | 7.1, T-DS6 | - |
| 27 the test for real pictures | also a list of allowed picture files and no large array literals | 9 (T-M4) | - |

Found while answering, beyond the 27 faults:

- The ramp at the edge of a lumen covered too much for lumens under half a fine pixel (up to 1.75 times
  the area at 0.2 fine pixels); the attack's own check had not placed a vessel where that shows. The rule
  is capped at the width of the lumen (3.2, T-R1; A10).
- On Triton the plateau of a wide vessel rises with its width in real pictures (+0.005 to +0.012 V per
  10 um), where AngioVue and PLEX Elite fall; the attack reported the fall only (3.11; A3).
- Two remedies of the attack were tested and not taken as proposed: the saturating law of K (fault 9)
  is further from the real zone than the straight line it would replace (3.9; A4), and the share of the
  thin label inside the thick one is not 0.62 by construction, because the public length of the thick
  label is a skeleton length (fault 4; 6.5).
- The seed of a scan in a data set was a 32-bit word; it is a 64-bit word now, and the seeds and names of
  the command are defined so that a scan does not depend on the order of a command's lists (7.1).
