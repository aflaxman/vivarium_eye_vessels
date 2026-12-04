## 11. Open risks, and questions for the owner

### Risks

R1 to R21 keep their numbers from version 2, each as it stands now; R22 to R29 are new.

- R1. **The core is built; the rest has run as scripts, and nothing is fitted.** Built as package code
  with tests: grids, occupancy and looks, the flow weight, beam and law, sampling without displacement,
  looks seen, speckle and projection, merging and smoothing, display and export, the randomiser, the
  measures (9.2); on the synthetic network and on three cached networks the core gives the numbers that
  the scripts gave (T-A18). Not built: static noise, tails, removal, reflectance, motion, labels, the
  data set command: the built core refuses the nominal scan. Run nowhere in package code: anything on a
  network of the capillary specification, which does not exist yet; the forms of 3.15 other than the
  presets' (they ran in the experiments' own chains); the policy labels; the fit.
- R2. **Slabs are too full once speeds are right.** With saturated flow, which published speeds give, the
  3 mm slabs of the final chain are 10 to 40 % too full by the fixed rule on every device (A3 density
  0.40 to 0.42 against 0.33 on the training folder, skeleton 19 to 21 against 14.0 mm/mm2; T3 0.37 to 0.39
  against 0.335; P3 0.39 against 0.28), and the slab of both complexes by 40 %. A network without a solve
  (the port's default) is rendered saturated. The red-cell column (`scatter_inset_um` 0.9) brought
  density and skeleton to ROSE-1 in E3 and left the ridges too dim. The instrument must not be fitted
  on these numbers (4.3); the cure may be the network's (R27).
- R3. **The real target is a range.** Two real AngioVue 3 mm sets differ by 1.6 in skeleton length, and
  ROSE-1 is not a healthy young sample. "Near ROSE-1" is not "right" (question 1).
- R4. **The Triton slab rule goes against a published number** (D16, question 2).
- R5. **PLEX Elite is a preset without fitted numbers** (4.6). Its start values have a gap beside a ridge
  twice too bright, half the real share of black pixels and a slab 40 % too full; on tracer layouts of
  six scans its constant and its CV ran to the edges of their boxes; the continuity patch made 10 of 17
  superficial quantities worse on it; B5 is not met as it shows a picture. Its slab rule hangs on
  `z_rpe`, whose place in the layer model is assumed and has moved by up to about 1 um with the base's
  new defaults (2.2). P6's removal residue is too small.
- R6. **Speckle and looks are a model of an effect, and its forms are open.** The raw volume of one
  research system shows another law of a look than the one every preset holds, no limit of looks in the
  light, and a correlation along depth that the presets do not have; en face pictures decide none of
  them (3.7, 3.15). Until the joint fit of 4.3 has run and been checked, every picture is made with the
  forms that the start values were set with, which are known not to be the forms of the light. Still
  true from version 2: on the one-volume devices no setting gives grain of wide vessels and beading of
  capillaries together; the plateau of a wide vessel against its width is flat where real exports fall
  or rise; A3 is near with 8 looks seen and A6 with 12; T3 and P3 start with constants that nobody
  published. The cell of 5 um and the look of 5 um are part of the calibration.
- R7. **Bench targets B2, B4 and B7 are not met, B3 and B5 only without the smoothing or the processing
  of a preset** (8.2), and nothing here mends them.
- R8. **A scan of low signal does not lose capillaries** (T-S).
- R9. **Motion.** Strips of the merged picture have run once, on A3 (A6); every rate is a start value;
  Triton's start values give 1.4 bright lines per picture against 0.78; lines of part of the width are
  left out; the reach of a displacement in a defocused scan (3.5) is new and not run. Real pairs of
  scans of one eye differ in more than this model moves (3.13).
- R10. **Fields away from the fovea** are untested, and the pattern that the port carries was measured
  within 0.5 mm of the fovea only; its bed of the nerve fibre layer is under revision. On a disc field
  the nerve fibre layer is up to 440 um thick (134 cells for a PLEX `retina` slab), devices cut their
  slabs differently on the nerve head, and no real picture of such a field was measured. `temporal` is
  offered for the 3 mm presets only.
- R11. **Labels.** `visible` meets its target where it was run (A3, three configurations, as a script);
  it does not follow the local background of PLEX Elite. Four of five policy rules are start values
  that no training has used, and the labels that trainings did use held 1.3 to 3.1 times what the real
  labels hold (6.5, 6.9). A label that is read from the picture is a filter (D21). The share of the thin
  label on the thick one may come out above 0.6.
- R12. **The panel.** Both prototypes stood at 5 % against 90 %; this chain has not been before a panel,
  and every judge so far was an AI vision model.
- [Left out of this copy: a passage written for the owner of the project.]
- R14. **Cost.** The built core is measured (3.14): seconds for a scene and for a first scan, at 0.4
  and 0.7 GB. The labels, the composition and displaced sampling are not timed, and three quarters of
  the cost of a data set is eye, network and scene of the capillary model, which the port will measure.
- R15. **JPEG bytes** depend on the library; tests compare before that step. Between processors stored
  numbers need a tolerance (1.3, point 9).
- R16. **A straight display curve is assumed.**
- R17. **The capillary specification** is at its version 3 and its port has started; nothing of it
  exists as package code that writes a network. Its own declared misses reach the pictures: flow is
  owed (the spread of speed is 1.04 to 1.41 where 0.50 is measured in man, a tenth of each bed is nearly
  at rest, and an instrument that dims slow capillaries will dim it); the drawn table is an interim
  rule; fields off the fovea were not measured; the superficial slab of its pattern is more closed than
  a real one. Section 12 lists what does not fit yet.
- R18. **Leaks, found.** Version 1 would have fitted on test parts; version 2 closed that. Still open:
  the numbers of `angiovue_3mm` that rest on all 39 scans of ROSE-1 (23, and those that three other
  presets carry) are not measured again; the validation parts of ROSE-1 and of the Giarratano regions
  are not clean for pictures of a renderer fitted on the whole development part; and the check parts of
  4.3 have to stay unread (D18).
- R19. **Reference code in a scratch directory.** The stand-in networks are in the cache directory now.
  The code that packages 9 and 11 port (the forms tool and its layouts, the continuity measures, the
  graders' rules, the set maker's calibration), the real layouts, the lists of the check parts and every
  answer and check that this text cites lie under a scratch directory that a restart can clear, and the
  machine was restarted once in the night in which this was written (question 12).
- R20. **Start values are single runs.** One or two eyes, two or three seeds, one network at 6 mm; the
  tolerance of 8.1 asks for eight eyes. A star in the tables of 3.7 and 3.9 is an indication.
- R21. **Fixation offset and side of the eye** (7.1) are assumed in size and form, and the left eye is a
  flip of the finished picture.
- R22. **The built core is "ready with small fixes"** by its last check. Until package C has made
  them, one refusal of `preset()` is held by no test, one test hangs instead of failing if a refusal is
  lost, and the tree fails one test after a merge with the development branch.
- R23. **The forms multiply what is untested.** Two laws, three numbers of pairs, two rules of the
  looks, a correlation along depth with a unit of its own, a tail by calibre and a floor that grows: in
  package code only the presets' combination will have rendered a picture that was held against
  anything. T-A20 and T-A21 hold the mechanics of the others, not their pictures.
- R24. **The joint fit may decide nothing.** In the forms experiment pictures of real layouts did not
  tell the law, the rule of the looks, their limit or the correlation along depth, and a constant moved
  with the lumen given to a traced line. The procedure of 4.3 is built to say "not decided" and to
  leave a preset alone. If it does so for every preset, the presets stay start values until data of
  another kind exist: a raw volume of a commercial band, or a known point response (question 10).
- R25. **The check parts are small and not all independent**: ten scans of ROSE-1, fourteen eyes of
  OCTAGON of which ten are fellow eyes of fit eyes, thirty scans of AROMA; the Edinburgh regions have
  none left. Their statistics entered medians that earlier start values were set on.
- R26. **The cut of the large-vessel label is a property of the renderer** and is not calibrated for
  this chain: 18.2 um was read on a form with dimmed capillaries, and on a form with every capillary the
  same rule in its picture form starts at 23 to 24 um. The graders' cut and the graders' amount cannot
  both be had while rendered pictures hold more vessel of the graders' look than real ones.
- R27. **Rendered beds are too closed and too little beaded** on the networks that exist (8.6, items
  18 and 19), under every form of the instrument. A data set made now carries both, whatever the
  instrument does, and the instrument must not be bent to hide them.
- R28. **The evidence of this version is one night's.** Seven experiments, five checked by a second
  agent, some checks within ninety minutes on parts of 9 to 12 pictures with one seed; two results are
  unchecked (the renderer update, the content of a slab) and are used only as questions.
- R29. **What the data sets are for has no result yet** (8.9), and what trainings on simulated pictures
  alone have shown is of another renderer, on development parts, at sizes that are mostly a matter of
  how much a network marks (8.10).

### Questions that only the owner can answer

Each is one sentence, followed by what depends on the answer.

1. **Which real pictures define a healthy superficial slab at 3 mm: ROSE-1 (14.0 mm/mm2 of skeleton on
   its training folder; restricted; not a healthy young sample) or the Edinburgh regions (22.3)?**
   Depends on it: whether network and instrument together are "too full" (R2), and which of the two the
   capillary model is set against.
2. **May the Triton presets cut their slabs as AngioVue's, as OCTAGON's pictures ask and against the
   published offsets, and should a data set carry device slabs, beds, or both?** Depends on it: D16, the
   deep pictures and labels of Triton, and the same question of the capillary specification (its
   question 4).
3. **What scatters: the lumen as the network gives it, or the column of red cells inside it?** Depends
   on it: `scatter_inset_um` (0 or 0.9 um), and with it the density of a slab and the brightness of its
   capillaries (R2); it is tied to the capillary specification's question 5.
4. [Left out of this copy: a passage written for the owner of the project.]
5. **Who judges the next panel, human graders or AI vision models again?** Depends on it: 8.7, and whether AngioVue can be judged at all.
6. [Left out of this copy: a passage written for the owner of the project.]
7. **Is an exported volume wanted, beside en face pictures?** Depends on it: an axial point response
   and reflectances of the layers, which nobody has measured for this model and which D15 left out.
8. **Which population and how much artifact should training data have by default, and are the fixation
   offset and the left eyes of 7.1 wanted by default?** Depends on it: the defaults of `octa_dataset`
   (now "healthy", `amount` 1, both on).
9. **Should a data set imitate the ROSE-1 deep label, a ring of lines round the zone, which is needed to
   be scored on that test, or carry only what is visible?** Depends on it: `policy_deep` and the `__dvc`
   folder of the harness, for a test whose rows have carried no difference between labels so far.
10. **If the joint fit of 4.3 decides nothing, are presets that stay at their start values acceptable,
    or is a round to be spent on data that could decide (a raw volume of a commercial device, a line
    phantom)?** Depends on it: whether any preset ever leaves "start value" (R6, R24), and what a README
    may say of realism.
11. **Should a device whose constants nobody published (Triton, PLEX Elite: overlap constants of 0.50 and
    0.55) keep constants of its own, or carry AngioVue's 0.32 with its misses reported?** Depends on it:
    the start values of T3 and P3 and what the joint fit holds for them.
12. **Where are the experiments' code, the real layouts, the lists of the check parts and the answers
    that this text cites to be kept, now that they lie in a scratch directory?** Depends on it: whether
    packages 9 and 11 can port what they name, and whether a check part stays unread (R19).
13. **Are the floor of a preset and the density of the capillary bed to be set together, the floor
    first and on vessel-free tissue?** Depends on it: step 5 of the fit and the capillary model's target
    for the length of line in a slab (25 to about 40 mm/mm2 by an unchecked experiment; 3.9).
14. **Does the first data set carry the solved flow of the capillary model, no flow, or does it wait for
    a repair of the flow?** Depends on it: the brightness of capillaries only (`--flow`; a tenth of each
    bed would be dimmed), and the same question of the capillary specification (its question 2).
15. **Are the interscan times of `angiovue_6mm_hd` (5.0 ms) and `plex_6mm` (3.5 ms) meant as those of
    the 3 mm patterns, or as what 400 and 500 A-scans in a B-scan give?** Depends on it: the flow
    response of the two presets once flow is solved; nothing while it is saturated.
16. **May the first data set carry the labels `all`, `thick`, `thin` and deep by rules that are start
    values, or does it wait for the experiment on labels drawn from the truth with the graders' choice
    and strokes?** Depends on it: whether the harness folders for the Giarratano regions and for ROSE-1
    are written into the first data set, and with which tags.
17. **May the documents of the package quote numbers measured on the raw volume, whose record states no
    licence, with its citation, as this text does?** Depends on it: the evidence of kind R in the
    presets, and D4, of whose second form that volume is the only evidence.
18. **Are trains of red cells in single file wanted in the chain, at about twice the time of an
    acquisition?** Depends on it: 2 to 3 free ends per mm in a tracer's drawing of a rendered bed and a
    more open deep slab at a fixed share of white, by the continuity check; this text leaves them out
    (3.7).
