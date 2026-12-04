1. *Candidates, declared here.* K0: the preset as it stands, nothing free: the yardstick. K1:
   `lognormal` with `plus_one`, which are the forms that every preset holds, with the free numbers
   fitted again; K2: `lognormal` with `at_least_one`; K3: `weibull` with `plus_one`; K4: `weibull` with
   `at_least_one`. Each has the same free numbers, so that no form wins by its freedom. No candidate is
   added after a check part has been read.
2. *Free.* `speckle_cv` (0.15 to 0.90), `speckle_depth_um` (0 to 22 um), `looks_max` (6, 8, 10, 12, 16).
   *Held.* `overlap_b` at the preset's value (D5); `smooth_px` and the beam at the preset's;
   `speckle_pairs` and `speckle_corr` at the preset's (the CV of a Weibull candidate of a four-repeat
   preset is therefore conditional on its P of 3, which stands for six pairs that the device may not
   use: 3.7; the report says so beside the number); the floor, the tails and the motion of the preset;
   the lumens of the layouts (the curve made with K0, above); the white is solved after every rendering
   on the plateau V at its real grey level and is not fitted first. *A second variant, declared with
   the first:* the same with `overlap_b` free (0.08 to 1.2: the first fit's interval for the Triton
   ended at the edge of a box that ended at 0.80). It is reported beside the first; what it returns may
   be entered only as its whole set, under the same check, and the evidence of such a constant says
   that it is not the published one and with which count of looks it was fitted. The two variants make
   eight candidates beside K0.
3. *Pictures.* The real layouts of the fit part of the preset's set, three seeds a layout at the least
   (the seed is part of the error: one seed understates the noise of every statistic of continuity);
   the seeds of a layout are made from the identifier of its picture, so that no two pictures share a
   noise field. The minimum is searched on the grid of `looks_max`, with a bounded search of the other
   free numbers at each of its values. A response surface may stand in for renderings while the minimum
   is searched and in the bootstrap of an interval; the fitted point itself is rendered, and its
   numbers are those of the renderings.
4. *Cost.* The sum over the four statistics of step 2 of the squared mean miss (rendered less real of the
   same picture) in SDs between the real pictures of the fit part; no weights. For `angiovue_3mm` the
   Edinburgh regions 1 to 30 are in the cost with the statistics that a region has (the measures read a
   region as a small picture without a zone and without wide vessels, so it has no plateau V and no
   grain of wide vessels): the judge's beading, and the capillary ridges over the W of the region, in
   SDs between the regions; the two sums are added. *Kept out of the cost, to test with:* the width of
   ridges, the edge of wide vessels, the dimmest tenth of the ridges, the beading along strands and the
   measures at equal length of line (8.8). **The cost decides whether a candidate enters and is nothing
   else**: it is never printed as a measure of how real a preset is, and no report sums it over presets
   or sets (section 8: no composite score). Before a miss in the brightness of ridges is read as a wrong
   constant, the report says which ridges its measure takes, and the measure is held against a planted
   picture with dim lines beside bright ones (two measures had opposite signs on the same twelve eyes;
   T-F2).
5. *Planted truths first.* Before a real picture is fitted: each of the four forms is planted at two
   points on layouts of the fit part (a rendering with a seed of its own stands in for the real picture),
   in one of them with a smoothing that is not the held one, and fitted by all four. The report says
   what comes back and what does not: which form is told from which, each free number with its interval
   and its bias, and what the grain of a wide vessel laid out as a stroke returns. A number whose
   interval on real pictures is its box or ends at an edge of it, or that a planted truth does not
   return, is "not decided". **Nothing is frozen beside a value that it was not fitted with**: the fit
   of that candidate is run again with the undecided number held at the preset's value, and again if
   that leaves another number undecided; the frozen numbers of a candidate are those of its last fit,
   and the report keeps the earlier ones as what was tried. (In the first fit `looks_max` and
   `speckle_depth_um` were exactly such numbers: their intervals were their boxes, and a planted 8 and
   8 um came back as 10 to 13 and 1 to 14 um.) A candidate that is left with no decided number has the
   preset's numbers under its own forms: K1 is then K0, and K2 to K4 are presets switched by hand, which
   are not held against the check part (3.15).
6. *Freeze.* The numbers of the candidates are written into the report with its digest, together with
   the search of the row files (above) and the table of step 0. Only then:
7. *The check*, once, on the check part of the table: K0 and the frozen candidates rendered on its
   layouts with the same seeds; the cost (for A3 over the four statistics of the scans: no region is
   left to check on) and every statistic kept out, with a bootstrap over pictures and seeds (2,000
   draws). The one check renders the layouts three ways, declared here: as built, with every thin lumen
   1 um smaller, and with every thin lumen 1 um larger (in the first fit "the regions lean to I1" did
   not survive 1 um more of lumen, and planted truths cannot see this, because they share the lumens
   of their layout).
8. *What may enter.* A candidate takes the place of the preset only if all of these hold: (a) on the
   check part, on its layouts as built, its cost is below that of K0 in at least 90 % of the draws; (a') **equal freedom**: a
   candidate whose law or whose rule of the looks is not the preset's (K2, K3, K4) is also below K1 in
   at least 90 % of the draws, and K4, which changes both, also below K2 and below K3, which differ from
   it in one form each: against K0, which has nothing free, a gain may be the fitting and not the form
   (the first fit chose a law between forms of unequal freedom); (b) in no statistic kept out it lies
   farther from the real pictures than K0 by more than one SD between real pictures; (c) **networks
   before presets**: rendered on the fit eyes of the capillary model with the candidate's numbers, the
   judge's beading, the beading along strands and the measures at equal length of line (closed share,
   free ends, share of the largest piece) are not farther from the real pictures than under K0 by more
   than one SD each; (d) no number of it is a point value at an edge of its box, or outside what raw
   data allow for the estimator once the bias that its planted truths showed is carried (for the PLEX
   Elite K0 has no fit behind it and cost 39.1 on the six check scans of the first fit, so that nearly
   any candidate passes (a) there). Two forms have a condition of their own:
   - **The law of a look** is chosen by this check only if the table of step 0 shows the real grain of
     wide vessels of the fit part and of the check part within two standard errors of their
     difference, and only if the candidate passes (a) and (a') also with the real grain of the check
     part set to the mean of all scans of the development part: with five scans two standard errors
     are a wide gate (0.006 for a standard error of 0.007 by the rows of the forms experiment, where
     the two laws render 0.02 to 0.03 apart), and the grain is the statistic that turned the order of
     the laws between the halves of the first fit. If either fails, the law is "not decided", and only
     a candidate with the preset's law may enter.
   - **A rule of the looks** other than the preset's enters only if the candidate passes (a) and (a')
     on all three layouts of rule 7; otherwise the count of looks is "not decided", and only a
     candidate with the preset's rule may enter.

   Where the form is not decided, K1 enters if it passes (a) to (d). Where two candidates pass every
   condition, the one whose forms are nearer the preset's enters (K1 before K2 and K3, these before K4),
   unless the other is below it on the check part in at least 90 % of the draws: a difference that is
   not tested chooses no form. Where none passes, the preset stays, and that is the result. Eight
   candidates are held against one small part; were they independent and none better than K0, one of
   them would pass (a) by chance in about half of such checks (1 - 0.9^8 = 0.57), which is what (a'),
   (b), (c) and (d) stand beside it for, and the report gives the number of candidates that were held
   against the part beside every verdict. The numbers of a form that passes all but (c) are written
   into `EVIDENCE` as what real layouts ask for and what today's networks cannot carry; they do not
   render data sets.
9. *What a passed fit changes*: the forms and the free numbers of the candidate, as one set; then steps
   3 to 7 are run again under it (the unit V has moved), and the calibration of 6.7 and the list of 6.9
   are read again, because every one of them is a property of the pictures. **The set that enters is
   the set that was checked**: after steps 3 to 7 the four statistics of step 2 and those kept out are
   measured again on the fit part, with the display, the noise and the tails as they now are, and if
   one of them has moved by more than 0.5 SD between real pictures from what the frozen candidate had
   there, the preset is not entered (the check part can be read only once, so it cannot be asked
   again; the report then says which later step moved the look).
