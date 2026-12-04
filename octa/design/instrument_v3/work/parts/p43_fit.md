### 4.3 On which pictures a number is fitted, and how the fit is run

**Development parts only.** A network that is trained on pictures from a preset that was fitted on
statistics of the test pictures has seen the test part, however faintly. So every fit of a preset, and
every target that a fit aims at, uses of the sets that are in the harness (`eval/protocol.md`, section 2;
`eval/splits.json`) the development parts only: the ROSE-1 training folder (30 scans: the harness's
training and validation parts), the Edinburgh regions 1 to 30, and OCTA-500 not at all. The label rules of
section 6 stay with the training parts proper (ROSE-1 01 to 25, regions 1 to 21, OCTA-500 10301 to
10440). OCTAGON, AROMA and the Edmond controls are in no test and are used whole. `vnv/octa_fit.py` holds
the list of the files of each set that a fit may read and raises for any other file of a set that is in
the harness, whatever the caller passes (T-F1). **Every real number of AngioVue 3 mm that this text
quotes without saying otherwise was measured by the judges and the designers on all 39 ROSE-1 scans and
all 55 Edinburgh regions, 9 and 25 of which are test parts.** Such numbers are start values and
descriptions; the code marks the 23 numbers of `angiovue_3mm` that rest on them (and the 4, 1 and 1 that
`angiovue_6mm_hd` and the Triton presets carry, and `speckle_sd` of the randomiser), and a test lists
them (`test_the_numbers_that_rest_on_all_scans_of_rose_are_known`): that list is what the fit empties.
Until it is empty, no result on the ROSE-1 test folder is reported as one on unseen data for a method
that saw pictures of such a preset, and the README of a data set says so (7.4).

**The rule of a fit** (D20). No number of a preset changes without a fit that returned it together with
the numbers it depends on, and a check on a part that the fit did not use. A fit declares beforehand,
in its report, its candidates, its free and its held numbers, its cost, the statistics that it keeps out
of the cost to test with, and its check part; a variant that is defined after a check part has been read
is a new fit and needs a new check part. What a fit returns is entered as it was returned: a number is
never entered beside a value of another number that it was not fitted with (the forms fit proposed a CV
with a constant it was not fitted with; that pair, rendered, was worse than the preset).

**Check parts, named now.** The forms experiment has read parts of every set; what is left unread is
named here so that it stays so, as the forms check proposed. "Unread": no rendering of a layout of the
picture exists, and no fit has held a rendering against it. (The real statistics of these pictures did
enter medians and SDs over their sets: the start values of version 2, the renderer update's fits and
the SDs of the forms fit's cost. A fit of work package 9 takes its targets and its SDs from its fit part
alone.)

| Preset | Real set, development part | Fit part | Check part: not read until the numbers of a fit are frozen in its report |
|---|---|---|---|
| A3 | ROSE-1 training folder, 30 scans (restricted) | the 20 scans that the forms experiment rendered or read: `train_01`, `03`, `04`, `06`, `07`, `09`, `10`, `12`, `13`, `15`, `16`, `18`, `19`, `21`, `22`, `24`, `25`, `27`, `28`, `30` | `train_02`, `05`, `08`, `11`, `14`, `17`, `20`, `23`, `26`, `29` |
| A3 | Edinburgh regions 1 to 30, with their hand tracings | all 30: the forms experiment fitted on 1 to 21 and checked on 22 to 30 | none is left: the regions cannot check a fit again, and regions 31 to 55 are a test part |
| T3 | OCTAGON 3 mm, 36 eyes | the 22 eyes that the forms experiment rendered: 10 of its fit list and its 12 check eyes (subject 3 of every decade) | the 14 eyes of its fit list that it never rendered: `10-19_1_L`, `10-19_2_L`, `20-29_1_L`, `20-29_2_R`, `30-39_1_R`, `30-39_2_R`, `30-39_2_L`, `40-49_1_L`, `40-49_2_L`, `50-59_1_L`, `50-59_2_R`, `60-69_1_R`, `60-69_2_R`, `60-69_2_L` (ten of them are the fellow eye of an eye of the fit part) |
| P3 | AROMA 3 mm graded Good, 109 scans | the 73 scans of the forms experiment's fit list and the 6 scans of its check list that it rendered | the 30 other scans of its check list (`octa/forms/out/splits.json`) |
| T6 | OCTAGON 6 mm, 36 eyes | the eyes of T3's fit part | the eyes of T3's check part |
| A6, P6 | Edmond controls (80 eyes); AROMA 6 mm graded Good (95 scans) | two of every three pictures in the sorted order of their identifiers | every third |

`vnv/octa_fit.py` holds these lists as file names and refuses to read a file of a check part unless it is
given the fit report whose numbers are frozen (a file with their digest); T-F1 holds both refusals.

**How a fit is run.** Every fit is a function of `vnv/octa_fit.py` and a step of the command
`vnv_octa_fit PRESET --steps ...`. It renders, measures real and rendered pictures with the same
functions of `vnv/octa_measures.py` (and of `vnv/octa_continuity.py` for what is kept out of a cost) and
the same field mask, and writes `octa_fit_<preset>.json`: the declaration, the numbers with their
intervals, each statistic before and after, the data set, its part, its citation and the count of
pictures. A person then changes the preset in `presets.py`, its line in `EVIDENCE` and its row of
`SPECIFIED` in the tests. Two kinds of rendering:

- **Fit eyes**: seeds 9000 to 9007 of the capillary model (which no panel and no report of section 8
  uses), one field at the fovea each, held against the medians of the real pictures of the fit part.
  They show network and instrument together.
- **Real layouts** (the forms experiment's way; `octa/forms/code/layouts.py` and `forms.py` are the
  reference): the vessels of a real picture laid out as a network, from its hand tracing where one exists
  (the Edinburgh regions) or by a tracer of the picture, with a lumen from the width of each ridge, and
  rendered through the chain; each rendering is held against the real picture it was drawn on. They show
  the instrument on a real structure, with known faults: a tracer's layout reads the CV 0.04 to 0.1 low
  and renders ridges 0.55 um narrower than the true layout; a constant moves by a factor of 1.35 per um
  of the lumen given to a traced line; wide vessels as pieces of one lumen have too sharp an edge.
  A layout of a restricted picture is restricted (4.4).

Steps, in this order; a later step leaves earlier numbers alone, except where the table says "again":

| Step | Numbers | Statistic matched | How |
|---|---|---|---|
| 0 | none: the real numbers | every statistic of sections 3 and 8 that this text quotes for `angiovue_3mm` from all 39 scans, measured again on the fit part of the training folder; the grain of wide vessels with the wide vessels of the real pictures taken as strokes, on all scans of the fit part (it is 0.097 on one part of the training folder and 0.116 on the other; the forms check asked for all 30 scans, ten of which are the check part of this procedure and stay out until the fit is frozen) | reading only; needs no network. The tables of section 8 are then written again from it |
| 1 | none. `smooth_px` and the beam stay | reported: the width at half height of capillary ridges and the 10 to 90 % edge of wide vessels, with B1 to B3 of the bench beside them (the smoothing moves all three) | - . The edge of wide vessels is in no cost (D11) |
| 2 | **the look, jointly** (below): `speckle_cv`, `speckle_depth_um` and `looks_max` under each of four forms; `display.white` (or nothing, where the white is per picture) solved after each rendering; in the second declared variant also `overlap_b` | capillary ridges over V; the judge's beading of capillary ridges; the grain of wide vessels; V over W | the procedure below |
| 3 | `SlabRule.gain` of the deep and of the combined slab | brightness of capillary ridges of the deep and of the combined slab over that of the superficial slab of the same scan | closed form after one rendering of the fit eyes. Reported as a check, not fitted on: the grey level of the combined picture where one slab is the brighter (A3: 3.9) |
| 4 | `display.local_background`, `row_offset_removal`, `black` | share of black pixels of the picture and gap beside a ridge; plateau of wide vessels against their width (3.11); share of the variance in whole rows; 5th percentile of grey | grid; then `white` of step 2 again. B5 of the bench is reported beside it (the local background of `plex_3mm` narrows wide vessels in that reading) |
| 5 | the numbers of each noise zone | on vessel-free tissue of real pictures (3.9): the core of the pit and the slope inside the avascular zone from 0.7 of its radius, in the superficial and in the deep picture: mean, SD and share of black pixels of each, skewness, autocorrelation at 1 px along rows and columns. Reported and not in the cost: the same between the lines of the ring (25 um and more from every line), and the share of black pixels of the whole picture | least squares in real SDs from the start values. If core and slope cannot be met together: the saturating law of K, then `scale_per_um` (3.9) |
| 6 | `tail_weight`; as a candidate beside it `tail_by_calibre_um`; `removal_residue` | copy of wide superficial vessels in the deep slab, grey level on them and beside them, by class of calibre (under 25, 25 to 40, above 40 um), and correlation of the two slabs outside the zone: without removal (Edmond) for the weight, with removal for the residue | one number each, by bisection; the weight by calibre enters only if it is nearer in every class on the check part |
| 7 | `motion` | first, with events and strips off, `raise_share` and `raise_mean` on the share of the variance in whole rows and on the bright lines that the detector finds from the raises alone; then `event_rate`, the shares and `strip_rate` on the line events per picture along rows and along columns, by kind, beyond those; from at least 200 nominal acquisitions | the raises by a search of two numbers; the rates by iteration (render, count, scale each rate by real over found), because the detector finds a share of what is planted that differs by kind and device (3.5) |

The display (steps 2 and 4) is fitted before the noise (step 5): the noise numbers are levels in units of
V behind a display. Steps 3 to 7 render the fit eyes; step 2 renders both kinds.

**The joint fit of the look (step 2): the procedure.** It is the only way by which a preset moves from
one form of 3.15 to another, and it is written so that it can be run for one preset at a time.

1. *Candidates, declared here.* K0: the preset as it stands, nothing free: the yardstick. K1 to K4: the
   four forms `lognormal` or `weibull` with `plus_one` or `at_least_one`, each with the same free numbers,
   so that no form wins by its freedom. No candidate is added after a check part has been read.
2. *Free.* `speckle_cv` (0.15 to 0.90), `speckle_depth_um` (0 to 22 um), `looks_max` (6, 8, 10, 12, 16).
   *Held.* `overlap_b` at the preset's value (D5); `smooth_px` and the beam at the preset's;
   `speckle_pairs` and `speckle_corr` at the preset's; the floor, the tails and the motion of the preset;
   the white is solved after every rendering on the plateau V at its real grey level and is not fitted
   first. *A second variant, declared with the first:* the same with `overlap_b` free (0.08 to 0.80). It is
   reported beside the first; what it returns may be entered only as its whole set, under the same check,
   and the evidence of such a constant says that it is not the published one and with which count of
   looks it was fitted.
3. *Pictures.* The real layouts of the fit part of the preset's set, three seeds a layout at the least
   (the seed is part of the error: one seed understates the noise of every statistic of continuity).
   A response surface may stand in for renderings while the minimum is searched; the fitted point itself
   is rendered, and its numbers are those of the renderings.
4. *Cost.* The sum over the four statistics of step 2 of the squared mean miss (rendered less real of the
   same picture) in SDs between the real pictures of the fit part; no weights. *Kept out of the cost, to
   test with:* the width of ridges, the edge of wide vessels, the dimmest tenth of the ridges, the beading
   along strands and the measures at equal length of line (8.8). Before a miss in the brightness of ridges
   is read as a wrong constant, the report says which ridges its measure takes (two measures had opposite
   signs on the same eyes).
5. *Planted truths first.* Before a real picture is fitted: each of the four forms is planted at two
   points on layouts of the fit part (a rendering with a seed of its own stands in for the real picture),
   in one of them with a smoothing that is not the held one, and fitted by all four. The report says
   what comes back and what does not: which form is told from which, each free number with its interval
   and its bias. A number whose interval on real pictures is its box, or that a planted truth does not
   return, is "not decided": it stays at the preset's value, whatever the minimum says.
6. *Freeze.* The numbers of K1 to K4 are written into the report with its digest. Only then:
7. *The check*, once, on the check part of the table: K0 to K4 rendered on its layouts with the same seeds;
   the cost and every statistic kept out, with a bootstrap over pictures and seeds (2,000 draws).
8. *What may enter.* A candidate takes the place of the preset only if all three hold: (a) on the check
   part its cost is below that of K0 in at least 90 % of the draws; (b) in no statistic kept out it lies
   farther from the real pictures than K0 by more than one SD between real pictures; (c) **networks
   before presets**: rendered on the fit eyes of the capillary model with the candidate's numbers, the
   judge's beading, the beading along strands and the measures at equal length of line (closed share,
   free ends, share of the largest piece) are not farther from the real pictures than under K0 by more
   than one SD each. Where two candidates pass, the one with the lower cost on the check part; where
   none does, the preset stays, and that is the result. The numbers of a form that passes (a) and (b)
   and fails (c) are written into `EVIDENCE` as what real layouts ask for and what today's networks
   cannot carry; they do not render data sets.
9. *What a passed fit changes*: the forms and the free numbers of the candidate, as one set; then steps
   3 to 7 are run again under it (the unit V has moved), and the calibration of 6.7 and the list of 6.9
   are read again, because every one of them is a property of the pictures.

For the PLEX Elite the same procedure is the first fit that it gets (4.6): its start values have no fit
behind them, and the continuity check asks that it be left as it is until its CV and its constant have
been fitted on AROMA. For the 6 mm presets the procedure runs on tracer layouts of their own sets.

Two rules for every fit.

- A number of the instrument is fitted only on a statistic that the instrument decides: widths, edges,
  grain, ridge brightness, the noise of vessel-free tissue, rows, lines, copies. **Vessel density, skeleton
  length, median grey, distance to the nearest vessel, the area of the zone, the floor between the lines
  of the ring and every measure of continuity are never fitted on**: they depend on network and
  instrument together (measuring judge: they move by 3 to 20 real SDs with the instrument and by 0.4 to 2
  with the capillary design), they are the targets of the pair (section 8), and an instrument fitted on
  them would hide what the network gets wrong. (Ridge brightness over V is the instrument's as long as
  the lumens are the network's and are not fitted with it.) **The beading of capillary ridges is the
  instrument's only on a real layout**: a real layout carries most of its beading without any speckle,
  and a network has less of it (3.7); that is why step 2 fits on real layouts and guards on networks.
- The same code reads real and rendered pictures, with the same field mask.
