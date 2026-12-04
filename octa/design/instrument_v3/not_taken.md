# The OCTA instrument model, version 3: what an experiment proposed and the text does not take

4 December 2026. Beside `instrument_spec_v3.md` and `changes.md`. Every entry names who proposed what,
what version 3 does instead, and why. The evidence files are those of `changes.md` (the short names are
the same). "Not taken" is not "wrong": several entries are forms that the evidence favours and whose
numbers nobody has fitted; they are in the text as declared options, and what is not taken is their use.

Numbers of ROSE-1 in this file are quoted with its citation, and no picture, label or array of it is
here: Ma et al. 2021; Hao et al. 2022; doi:10.5281/zenodo.12775880 (released for academic research
only). Numbers of the raw volume likewise, and no series of values, array or picture of it: Jie, Ruiz
Lopera, Bouma, Uribe-Patarroyo, figshare 2026, doi:10.6084/m9.figshare.30334420.v1, with the preprint
bioRxiv 2026, doi:10.64898/2026.09.30.755749 (its record states no licence).

Reworked after two reviews of version 3 (the last part of `changes.md` has every finding): entries 11, 17, 22 and 28
were corrected, and the last part, "What a review proposed", is new.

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
    preset: nobody has rendered a deep slab with it. (The first text gave a second reason, that the
    lateral scale of the volume could not be read from its preprint. That is stale: the preprint was
    read afterwards, and by its scan geometry the scale that the experiment assumed holds to 2 %.) The
    option's weight is not capped at the preset's weight: the evidence still rises at 47 um (3.8).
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
    are the same operation, and neither makes the growth (forms check, line 10). On the raw volume a cut
    does make the grain grow (1.3 to 1.9 times, raw check), so what the family of 3.9 lacks is not a
    mask but a law of a cell in which a cut does that; 3.9 names such a law as the third thing to try,
    and nobody has tried it.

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
    version 2's, as start values, and 6.10 says what would settle each. What follows from this, and what
    6.10 now says: the start values of `policy_thick` and `policy_thin` are not the labels that the
    grader check says to keep on ROSE-1 superficial (those are the set maker's, which `labels.py` does
    not draw and a `Policy` record cannot say); a `rose1_svc` folder of this chain carries labels that
    no training has used, and a comparison "against the round 2 rule" is made with the set maker's code
    outside the package.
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
    finding that networks bead too little). Not added, and the reason is a hypothesis, not a finding: in
    the forms fit's first stage 58 to 85 % of the judge's beading of a real layout was there without any
    speckle (numbers that the forms check did not make again), and the check reads from it that what is
    missing may be the network's to have ("a hypothesis as to the cause"). What the rendering of a
    network keeps of its beading with the speckle off has been measured by nobody; package 11b measures
    it, and until then nothing is put into the instrument to make up for it. Q25 names it.

## Organisation

29. [Left out of this copy: a passage written for the owner of the project.]
30. **Keeping the list of forbidden words in the tests with its two patterns narrowed to the plural**
    (the last check's remedy for its finding 1). Superseded by the coordinator's decision on finding 2:
    the list leaves the repository.

## What a review of version 3 proposed

The two reviews of this text (`review_evidence/review.md`, `review_builder/review.md`) gave a remedy with
every finding, and for some findings two. The last part of `changes.md` has every finding; here is what of the remedies
the text does not take.

31. **A check part of seven ROSE-1 scans** (`train_11`, `14`, `17`, `20`, `23`, `26`, `29`: the builder's
    review, A2). Not taken for `train_20` and `train_23`. That review searched the row files under
    `octa/forms` only; under `octa/restricted/forms/fit/` `train_20` has eight rendered variants of the
    floor (`floor__rose1__self_w.jsonl`) and `train_23` has renderings under fitted forms
    (`check__rose1__self_w__kind.jsonl`, four rows; `check__rose1__hand__kind.jsonl`, two rows). The
    check part has the five scans that the evidence review found (its R1), and the search of all 54
    row files is kept with the lists (`rework/rendered.py`).
32. **Keeping the cap on the tail weight by calibre** (`min(1, ...)`, with 0.61 and 0.61 printed at
    37.5 and 47 um: one of the two ways that the builder's review left open, B2). Not taken: the option
    is there for a weight that still rises at 47 um (0.61 and 0.71 over the whole vessel at 37.5 and 47
    um: raw check), and with the cap it could not give that. The formula stands without the cap, and
    `tail_weight` is then the weight under a vessel of 35 um, not the largest weight.
33. **Asking the capillary specification for a column that names the vessel between two forks** (B5,
    its second way). Not asked: `labels` finds the chains of drawn pieces in the network that it is
    given, from `a`, `b` and the drawn roles, and the instrument does not wait for a change of the
    format for a thing that it can do itself. Q16 says that the format has no such name.
34. **Asking the capillary specification that `capillaries` hands `eye_plan` on** (B1, its second way).
    Not asked: 7.1 calls `wiring.eye_plan`, where capillary specification 3 has it.
35. **Rows that hold the seconds of each step, with the test leaving those columns out** (B6, its first
    way). Not taken: the times go into `OUT/times/<id>.json` and into no table, so that "the same
    bytes" of two runs needs no exception for a column.
36. **Two label folders with the slab `all` for the harness's fifth test, `rose1_svc_dvc`** (D6, its
    second way). Not taken: no folder is written for it. No policy of 6.5 is set for that slab (the
    two records are of the superficial slab, and nobody has measured what the graders mark of the deep
    complex in a picture of both). 7.3 says that the test gets no folder and how whoever wants it
    gives two records through `--params`.
37. **Defining the two numbers of the unit `sd` on the expected picture** (C7, its second way). Not
    taken: with the unit `sd` a policy reads the mean and the SD of the grey of the drawn picture and
    nothing else of it, which is how the graders' cut was measured (in SDs of the picture as it is),
    and T-L12 then asks that the labels of two seeds differ only in vessels within 0.05 SD of the cut.
    That bound is this text's and has not been run.
38. **"The regions are rendered and reported, and are in no cost"** (C25, its second way). Not taken:
    the Edinburgh regions stay in the cost of `angiovue_3mm` with the two statistics that a region has
    (the judge's beading, and the ridges over the W of the region). They are the only layouts from a
    hand tracing. The check is on the ROSE-1 check scans alone, because no region is left unread.
39. **Letting `signal` join `tilt_angle` among the settings without effect in the built test
    `test_the_acquisition_acts_on_every_setting_of_a_scan_or_refuses_it`** (B4 (b), its second way).
    Not taken: the test would then hold nothing of `signal`. Its scan gets a background above 0, on
    which `signal` acts through the noise.
