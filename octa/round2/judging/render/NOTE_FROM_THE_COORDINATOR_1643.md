# Note from the coordinator, 3 December, 16:43 UTC (renderer update and its check)

The independent verification of the continuity answer is written:
`octa/continuity/verify/verify_answer.md` (section 0 in brief, 4 the changes, 5 faults, 6 before the
instrument is changed). What it means for version 2 of this renderer:

1. **I1 and I2 stand as start values of a fit for `angiovue_3mm` and `triton_3mm`**, not as derived
   numbers: on an unseen eye (6006) they move 13 of 18 or 19 superficial quantities toward the real values and
   0 to 3 away. `speckle_cv` is a fitted number per export (0.60 follows for an AngioVue whose eleven
   overlapping bands are worth four; 0.35 for Triton and PLEX Elite follows from nothing those devices do).
2. **`plex_3mm` is not to get them as they are**: 10 of 17 superficial quantities get worse there (cut that
   leaves 15 mm/mm2 0.31 -> 0.28, real 0.302; tracer's free ends 12.8 -> 17.0, real 13.8). Until its CV is
   fitted on AROMA with I1 in (start from 0.30), pictures of PLEX Elite for judging are version 1's forms.
3. **A capillary is too dim after I1 and I2**: over the plateau of a wide vessel 0.574 against 0.740
   (AngioVue) and 0.701 against 0.809 (Triton); on a slab without the extra vessels the capillary ridges are
   2.0 to 2.5 SD too dim and 1.6 to 1.9 um too narrow. So `overlap_b` has to be fitted together with
   `speckle_cv`, on beading of ridges, grain of wide vessels and brightness of ridges over V, training parts
   only, and the white not before them. If version 2 as delivered has not done this, say so plainly under
   "still missed"; a stage of its own will do it next. Do not start it now on your own if you are closing.
4. **Where the beam stops.** With I1 a lumen reaches `looks_max` = 8 at 40 um where it did at 35 um. Decision:
   the beam stops at lumens of 35 um as specified, so under I1 the limit is 7 looks; the test "an A-scan sees
   the first 8 looks" changes its number with it. (If the form `vl` was built with 8, name it.)
5. **References.** The measuring judge's AngioVue medians 0.556 / 0.098 / 13.8 / 0.235 are over 39 scans, nine
   of them test folders. Use the training folders only: 0.563 / 0.099 / 14.0 / 0.239 (ridges over V, grain of
   wide vessels, skeleton mm/mm2, median grey over V); filter `train_` wherever that file is read.
6. **Trains (I3)** carry 2 to 3 free ends per mm of the tracer's drawing and the deep slab's numbers at a
   fixed share of white, for twice the time of an acquisition; without them `vl` does not reach those rows.
   `vlb` is wanted for the judging as a second arm beside `vl`.
7. **The probe is no model.** `drawn_cut_um` and `nerve_fibre_bed` stay switches for looking and fitting;
   a picture made with them is named as a probe wherever it is shown or scored, and network changes are
   judged at equal length of line or with the brightness matched, never at a fixed share of white.
