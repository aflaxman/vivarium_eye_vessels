# The OCTA instrument model, version 3: what an experiment proposed and the text does not take

4 December 2026. Beside `instrument_spec_v3.md` and `changes.md`. Every entry names who proposed what,
what version 3 does instead, and why. The evidence files are those of `changes.md` (the short names are
the same). "Not taken" is not "wrong": several entries are forms that the evidence favours and whose
numbers nobody has fitted; they are in the text as declared options, and what is not taken is their use.

## The chain

1. **I1 and I2 at their start values as the forms of the presets.** Proposed by the continuity
   experiment (cont) and applied in the second version of the round 2 renderer (update); the continuity
   check recommended it for `angiovue_3mm` and `triton_3mm`. Version 3: both are declared forms of a preset
   (`looks_rule`, `look_law`), and every preset keeps `plus_one` and `lognormal`. Why: the raw check shows
   that the law, the count of looks, their limit and a correlation along depth move the plateau gain and a
   capillary's brightness together (1.74, 1.96, 1.72, 1.56; 0.74 against 0.57 to 0.63), so none can be
   switched alone; the patch made a lone capillary 22 % and 13 % dimmer and 10 of 17 quantities worse on
   the device that was held out (cont check); and the forms check finds that pictures of real layouts
   decide neither form. A preset moves only as a whole, through the joint fit of 4.3.
2. **The entries that the forms fit proposed for the specification**: `angiovue_3mm` with a CV of 0.52
   (D17) or 0.50 (I1) under the Weibull law and the published constant 0.32; `triton_3mm` with 0.30 or
   0.28, the constant 0.50 and "speckle_depth_um 0 to 4 um: no effect". Not taken (forms check, lines 4
   and 5): the pairs were never fitted together; rendered on the AngioVue's check parts they cost 16.3 and
   24.0 where the preset as it stands costs 10.9; on networks they undo what the renderer update's form
   had gained; and the correlation along depth is not without effect. The fitted numbers are quoted in 3.7
   so that the next fit knows where the last stood.
3. **"Pictures choose the law of I2 on the AngioVue."** The forms fit's reading. Not taken (forms check,
   "does not stand"): the law was chosen by the cost on the pictures that the numbers were fitted on,
   between forms of unequal freedom; on the check parts the order turns round. The Weibull form rests on
   the raw volume alone, and the text says so.
4. **The log-normal fit with a constant of 0.15 to 0.16**, which has the lowest cost on the AngioVue's
   check parts (5.5 to 6.0). Not entered: it was not the declared candidate of a fit with a check part
   named beforehand, its constant lies under every published value and moves with the lumen given to a
   traced line by a factor of 1.35 per um, and its capillaries have 3.7 too few free ends per mm on the
   check scans (forms check). It is a lead for the second variant of the joint fit (the constant free).
5. **The numbers that the renderer update fitted on networks** (AngioVue: Weibull, P 1, CV 0.60 with a
   constant of 0.14 under I1; Triton: P 3, 0.41 with 0.40; PLEX Elite: P 1, 0.30 with 0.44; a floor with
   `scale_per_um` 0.016 and 0.008). Not taken: nobody checked the fit ("nobody has checked my fit"), it
   was made on networks with some of their vessels left out (a probe), and the forms check shows that the
   floor so fitted counts twice on networks that hold thin vessels between the lines (+3.1 to +4.3 SD).
   Quoted in 3.7 and 3.9 as unchecked.
6. **A form of the looks that follows the light** (looks along lumen and tail down to the lower border
   of the slab, a length per look of the band), which the raw volume suggests and the forms fit rendered.
   Not adopted (forms check, line 2): of the fitted forms the worst by the check's own statistics on the
   regions and by the fit's cost on the check parts of the Triton and of the PLEX Elite. What speaks for
   it: on the AngioVue's check parts its cost (6.3) is lower than that of every Weibull form with D17 or
   I1, and it has the free ends of OCTAGON; the check calls both a lead, not a reason to adopt it.
7. **Red cells in single file as trains along a capillary, new at every repeat (I3; the renderer's form
   `vlb`).** Not part of the chain: the raw volume has nothing at the voxel that needs them ("nothing
   follows", not derived again by the check), and on an unseen eye they add 2 to 3 free ends per mm to a
   tracer's drawing and open the deep slab at a fixed share of white, for about twice the time of an
   acquisition (cont check). Question 18 leaves it to the owner.
8. **"Keep D17, do not replace it by I1" as decided by the raw volume** (raw). Not taken as decided (raw
   check, "does not follow"): the measure behind it does not see a lumen. The text records the count of
   looks as open and keeps `plus_one` because the presets were set with it, not because the volume chose
   it.
9. **"`scale_per_um` is not an instrument law (the data allow -0.002 to 0 per um)" as a reason to drop
   it** (raw). Not taken as worded (raw check): with a mask on weak signal the grain of a floor can grow
   with its thickness. Version 3 keeps it as a declared option at 0 and says, with the forms check, that
   it is no law of the instrument and that a mask or a black point does not make the growth in the family
   of 3.9.
10. **"The CV of a four-repeat device is 0.69 of its one-pair CV"** (raw). Wrong as a general number (raw
    check): that is the three neighbouring pairs; with all six pairs it is 0.55 to 0.61. The text gives
    the ranges and says that the pairs a device uses are not known.
11. **A tail weight 1 - exp(-h / 32 um) fitted on the axis values of the raw volume.** Version 3 takes the
    form (a weight that rises with the calibre) as a declared option with another start value (37.5 um:
    the check finds that a weight laid on the whole footprint needs 35 to 40 um) and with 0 in every
    preset: nobody has rendered a deep slab with it, and the lateral scale of the volume, on which the
    number depends, could not be read from its preprint.
12. **A beam of 12.5 um for the Triton** (forms: the width at which tracer layouts give the real ridge
    width). Not taken: a probe on five fit eyes, in which the wider beam also takes the judge's beading
    from -0.9 to about -2 SD; after the layout's share it is 10 to 11 um (forms check, line 7). The beam
    stays 8.6 um and is named as open.
13. **Fitting `smooth_px` on the edge of wide vessels**, as version 2's step 1 and the forms fit's
    declared fits did. Not taken (forms check, lines 8 and 13): the check regions reject the smoothing
    that buys the edge (ridges 1.0 um too wide).
14. **Correcting a constant that was fitted on a tracer's layout by a factor of 1.3 to 2** (forms). Not
    taken (forms check, fault 7): on planted truths the constant comes back 1.06 to 1.18 times high, not
    low; what a tracer's layout reads low is the CV, by 0.04 to 0.1.
15. **The saturating law of K** (the attack on version 1; kept out by version 2 already). Still not the
    law of a zone: it fills the zone itself with noise. It remains the first thing to try in step 5.
16. **A white per export set from the curve of length of line against the cut, and the Giarratano regions
    as a display 1.25 times brighter than ROSE-1.** Two ideas that the renderer update tried and gave up
    itself (unchecked): the cuts of that curve are shares of a picture's own 99th percentile, and the two
    sets agree at the top and at the bottom of their grey scales.
17. **A mask on weak signal as a step of its own in the chain.** Suggested by the raw check's finding
    that a cut makes the grain of a floor grow. Not added: in the family of 3.9 a mask and a black point
    are the same operation, and neither makes the growth (forms check, line 10).

## Labels

18. **A cut of the grey of the picture (64 of 255) as the `all` label of a data set**, and the other
    rules of the picture that the grader experiment fitted (thick, thin, deep) as labels. The grader check
    allows the grey cut into a specification ("a point in the row, no loss anywhere") and says "not yet"
    of the three others. Version 3 takes none as a label: a label of a data set is drawn from the truth
    (D21, the coordinator's direction of 4 December, which the check's own finding bears: a network taught
    a rule of the picture does the rule). The rules are kept as measuring instruments (6.8), and the
    number 64 is offered as an alternative value of the `all` policy on the *expected* picture, which has
    not run.
19. **"The hypothesis does not hold"** (the grader experiment's second stage: a label that marks what a
    grader marks does not help). Not taken as a verdict (grader check, "does not stand", point 1): what
    was trained are labels by rules that do not mark what the graders mark. Shown: those rules do not
    close the gap.
20. **The large-vessel rule in its picture form as a label** (marks read from the noisy picture). Not
    taken: it is what sets the cut, not a label (grader check, section 6, point 1); the lumen form is ahead
    of it by 4.1 and 3.6 points.
21. **Version 2's large-vessel rule** (role 0, median lumen from 19.8 um, strokes of 2.3 px). Replaced by
    D22; 19.8 um reads back at 1.73 SDs where the graders have 1.61.
22. **The round 2 set maker's rules for thick, thin and deep as the start values of `POLICIES`** (every
    artery and vein from 9 um as a stroke of 2.6 px; the widest capillaries up to 9.9 mm/mm2; a ring of
    245 um beyond the innermost deep vessel of each direction). They are the labels that trainings have
    used, and on ROSE-1 superficial nothing read from the picture has beaten them. Not taken as they are:
    they hold 1.3 to 3.1 times what the real labels hold, the thin rule is a quota chosen piece by piece
    (the attack's fault 4 of version 1), and the planned experiment on labels drawn from the truth is to
    set these numbers. The lumen of 9 um is taken as the start value of `policy_thick`; the rest stays
    version 2's, as start values, and 6.10 says what would settle each.
23. **A second label `shown_<slab>`: what the picture of this scan shows, the dark stretches of its
    speckle left out.** Named by the continuity experiment and not built there. Not added: such a label
    follows the noise that was drawn, which is reading the picture (D21); `visible` is drawn through a
    gap, and "a label drawn through a gap is what a grader draws" (cont check). 6.4 says how often that
    happens under each law.
24. **Handing on the three sizes of the transfer experiment as gains to be had together** (+9.6 for the
    label rule, +11.8 for the slab, +4.2 for the form). Not taken (transfer check, section 6): two of the
    three are in the best sets already, and the form has 1.0 to 1.4 points left there at the most.

## Network, and what is not the instrument's

25. **The switches `drawn_cut_um`, `nerve_fibre_bed` and `course_rule` of the round 2 renderer.** They
    change what of a network is rendered; the first two "make a probe, not a model" (update). The
    instrument renders the network it is given: which vessels a network draws is the capillary
    specification's (its section 4), and the instrument has no switch for it.
26. **The network changes N1 to N6 of the continuity experiment** (fewer long straight vessels of 12 to 20
    um in the macula, a bed of the nerve fibre layer by the specification's own rule, a thinner bed,
    flux by segment, the deep bed). The network's, and partly taken up by capillary specification 3;
    nothing of them is put into the instrument, and 4.3 forbids fitting the instrument on what they move.
27. **The target numbers that the content experiment derives for the capillary model** (25 to about 40
    mm/mm2 of projected length for everything in a superficial slab; how much to thin the pattern under a
    floor that grows). Unchecked. Version 3 takes one thing from it, as a question: whether floor and
    density of the bed have to be set together (3.9; question 13).
28. **A second source of beading of capillaries inside the instrument** (more speckle on capillary cells,
    random gaps, a lumen that varies along a vessel: E5 and A8 of the earlier versions; asked again by the
    finding that networks bead too little). Not added: 58 to 85 % of the beading of a real layout is there
    without any speckle, so what is missing is the network's to have (forms check); Q25 names it.

## Organisation

29. [Left out of this copy: a passage written for the owner of the project.]
30. **Keeping the list of forbidden words in the tests with its two patterns narrowed to the plural**
    (the last check's remedy for its finding 1). Superseded by the coordinator's decision on finding 2:
    the list leaves the repository.
