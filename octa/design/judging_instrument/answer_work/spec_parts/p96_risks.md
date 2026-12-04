## 11. Open risks, and questions for the owner

### Risks

- R1. **The chain has run as scripts, in pieces, and nothing is fitted.** Run in the final chain: the core
  on three networks and on the synthetic one (A2, A7); the whole composition of slabs, noise, tails,
  removal and display for all six presets on two eyes and one 6 mm network with real surfaces (A4);
  `visible` (A5); strips of the merged picture (A6). The capped ramp of 3.2 ran on one preset (A10); every
  other run had the ramp of version 1, which is the same for every lumen of those runs. Not run: the
  policy labels, labels on the fine grid and their registration, the randomiser, reflectance and blinks,
  the bench in the final chain, fields away from the fovea, the data set command, the slab `retina`, and
  anything on a network of the capillary specification, which does not exist yet. The checkpoint of
  package 5, the 6 mm check of package 6 and the fallbacks of section 10 are the answer.
- R2. **Slabs are too full once speeds are right.** With saturated flow, which published speeds give, the
  3 mm slabs of the final chain are 10 to 40 % too full by the fixed rule on every device (A3 density
  0.40 to 0.42 against 0.33 on the training folder, skeleton 19 to 21 against 14.0 mm/mm2; T3 0.37 to 0.39
  against 0.335; P3 0.39 against 0.28), and the slab of both complexes by 40 %. Version 1's best-looking
  runs used the flow response on speeds four to seven times below the published ones. The red-cell column
  (`scatter_inset_um` 0.9) brought density and skeleton to ROSE-1 in E3 and left the ridges too dim. The
  instrument must not be fitted on these numbers (4.3); the cure may be the network's.
- R3. **The real target is a range.** Two real AngioVue 3 mm sets differ by 1.6 in skeleton length, and
  ROSE-1 is not a healthy young sample. "Near ROSE-1" is not "right" (question 1).
- R4. **The Triton slab rule goes against a published number** (D16, question 2). If the published offsets
  are what OCTAGON's device used, the fault is elsewhere: in the depth of the intermediate bed, or in a
  deep bed that is too sparse.
- R5. **PLEX Elite is the least supported device.** P3 at its start values has a gap beside a ridge twice
  too bright, half the real share of black pixels and a slab 40 % too full: its local background, its
  noise floor and its white have to be fitted together (steps 4 and 5). P6's removal residue is too small
  (grey 30 against 55 on wide vessels). Its slab rule hangs on `z_rpe`, whose place in the layer model is
  assumed, and inside 0.9 mm the rule cuts below the deep bed (which helps the picture). P6 itself, which
  version 1 could not explain, is near on ridges, median, density and skeleton now.
- R6. **Speckle and looks are a model of an effect, and three things show its limits.** (a) On the
  one-volume devices no setting gives the real grain of wide vessels and the real beading of capillaries
  together; at 3 mm the beading is 0.02 low on every device. Real capillaries bead more than the speckle
  of their device accounts for, and the chain has no second source: more speckle on capillary cells and
  random gaps were tried in E5, a lumen that varies from piece to piece in A8, and none works. (b) The
  plateau of a wide vessel against its width is flat in the chain; in real exports it falls on AngioVue
  (-0.015 to -0.027 V per 10 um) and rises on Triton (+0.005 to +0.012). On PLEX Elite the fall is what
  the local background subtraction does; for the other two nothing in the chain gives it. (c) The
  constants are no longer one set: A3 is near with 8 looks seen and A6 with 12, on one instrument; T3
  and P3 start with an overlap constant of 0.50 and 0.55 where Su's bench has 0.32. An axial point-spread
  function, a threshold of the device on weak decorrelation, or the granularity of red cells could give
  the same statistics by another road. The cell of 5 um and the look of 5 um are part of the calibration.
- R7. **Bench targets B2, B4, B5 and B7 are not met** and nothing here mends them; the bench has not been
  run again in the final chain.
- R8. **A scan of low signal does not lose capillaries** (T-S).
- R9. **Motion.** Strips of the merged picture are new and have run once, on A3 (A6); every rate is a start
  value; Triton's start values give 1.4 bright lines per picture against 0.78, because the small raises
  are counted as lines; lines of part of the width are left out; the panel's objection to hairlines may
  stand.
- R10. **Fields away from the fovea** are untested: on a disc field the nerve fibre layer is up to 440 um
  thick (134 cells for a PLEX `retina` slab: 0.22 GB for each of the three arrays at 3 mm and 0.57 GB at
  6 mm, which breaks the limit of 2 GB unless the arrays are stored sparsely, 3.14), devices cut their
  slabs differently on the nerve head, and 18 to 38 % of the kept vessel length of a temporal field has
  its lower wall at the limit of the inner retina (capillary specification, 3.4): there the limit on the
  looks decides what of an arcade vessel a picture shows, and no real picture of such a field was
  measured. `temporal` is offered for the 3 mm presets only.
- R11. **Labels.** `visible` meets its target where it was run (A3, three configurations, on the picture
  grid); the rule does not follow the local background of PLEX Elite, and on P3 it has not run (6.4). The
  policy rules have not run; the share of the thin label inside the thick one may come out above 0.6
  (6.5); lengths and strokes of the public labels have not been measured on the training parts alone.
- R12. **The panel.** Both prototypes stand at 5 % against 90 %. Closed cells, named on 14 and 23 of 24
  tiles, are the network's and no instrument cures them. This chain has not been before a panel.
- R13. [Left out of this copy: a passage written for the owner of the project.]
- R14. **Cost.** 100 to 160 CPU hours per 10,000 scans at 3 mm and 325 to 555 at 6 mm with one scan per
  scene, three quarters of it eye, network and scene; the labels are not timed (the estimate is the export
  prototype's); the occupancy loop has to be vectorised. Four processes at 6 mm need 5.4 GB.
- R15. **JPEG bytes** depend on the library; tests compare before that step.
- R16. **A straight display curve is assumed.** If a device bends it, the lumen that a real ridge
  brightness stands for shifts with it; nothing in the pictures settles this (measuring judge).
- R17. **The capillary specification** is at its version 2 and nothing of it is built. Its flow targets (F3
  to F5) are shown in a rig, not in a prototype, and never through an instrument. Section 12 lists what
  does not fit yet.
- R18. **A leak that was found and closed.** Version 1 would have fitted the AngioVue 3 mm preset on all 39
  ROSE-1 scans and all 55 Edinburgh regions, 9 and 25 of which are test parts of the harness. Fits and
  their targets are now of the development parts only, the fit code refuses other files (T-F1), and the
  tables of this version that compare the final chain with ROSE-1 use the training folder. The real
  AngioVue numbers that the judges and designers measured on all scans are still quoted where their
  reports are quoted, marked as such; they are start values. The fourteen noise numbers of A3 were fitted
  by the export designer on all 39 scans (and UT-FSOCTA); they are start values until step 5 has run on
  the training folder.
- R19. **The networks of three tests are in a scratch directory.** The first checkpoint's synthetic part
  needs no file. Its second part, the 6 mm check and the test of `visible` need the files of 10.1 (b) and
  (c), about 50 MB with checksums there, which a restart can clear. This session could write under the
  scratch folder only; whoever starts work package 5 copies them into the cache directory first.
- R20. **Start values are single runs.** One or two eyes, two or three seeds, one network at 6 mm; the
  tolerance of 8.1 asks for eight eyes. A star in the tables of 3.7 and 3.9 is an indication, not a
  verdict; the two eyes of a 3 mm column differ by 0.06 V in the ridges.
- R21. **Fixation offset and side of the eye** (7.1) are assumed in size and form, and the left eye is a
  flip of the finished picture.

### Questions that only the owner can answer

1. **Which real pictures define a healthy slab?** ROSE-1 (14 mm/mm2 of skeleton, restricted, not a healthy
   young sample) or the Edinburgh regions (22.3)? It decides whether the pair is too full.
2. **Triton slabs.** By OCTAGON's pictures the intermediate bed is in the deep slab, against the published
   offsets (cut 15.6 um below IPL/INL), which put it in the superficial slab. This specification follows the
   pictures. Is that acceptable, and which slabs and labels should the data set carry: device slabs, beds,
   or both? (The capillary specification asks the same from its side: its question 4.)
3. **What scatters: the lumen or the red-cell column?** Default: the lumen as the network gives it. With
   the column the slabs have ROSE-1's density and dimmer capillaries (R2). It is tied to the capillary
   specification's question 5 (which lumen) and question 2 (whether the instrument should be given solved
   speeds as they are; this specification takes them as they are).
4. **Which devices first?** `angiovue_3mm` has the pixel of all four tests of the harness, is the one
   preset whose constants are the published ones, and misses least. Are Triton and PLEX Elite, and the
   6 mm fields, needed for the first data set, with the misses of R5 and R6 written into its README?
5. **The next panel:** human graders or AI raters again?
6. **Licences.** [Left out of this copy: a passage written for the owner of the project.]
7. **Is a volume wanted?** The cells exist; an exported volume would need an axial point-spread function
   and reflectances that nobody has measured for this model.
8. **Training data: which population and how much artifact?** The default is `population="healthy"`,
   `amount=1`; and are the fixation offset and the left eyes of 7.1 wanted by default?
9. **The ROSE-1 deep label** marks a ring round the zone and nothing else. Should the data set imitate it
   (`policy_deep`, needed to score on that test) or carry only what is visible?
10. **Grain against beading (R6 a).** The chain cannot give a one-volume device its smooth wide vessels and
    its beaded capillaries at once. Accept the miss, as the fallback of section 10 does, or spend a design
    round on a second source of capillary beading before Triton and PLEX presets are frozen?
11. **Constants per device (R6 c).** The start values now fit the overlap constant and the looks seen per
    preset. Is that acceptable for devices whose bench numbers nobody has published, or should a preset
    without published constants carry them from AngioVue and its misses be reported?
12. **Where do the networks of 10.1 live?** They are in a scratch directory; the cache directory is the
    proposal (R19).
