## 6. Limits

- **Eight eyes for the trees, eight other eyes for the fundus scorecards, two eyes for the OCTA step, one
  acquisition of one device.** The SD between eyes is in `work/scan/NAME.json` beside every mean (for the rows
  across the 1.2 mm circle 3.6 in the unchanged eyes; for the supplying vessels 2.6); differences of one or two between variants
  on one circle are within it. The thirty seeds of `docs/validation.md` were not run.
- **Counts on a node table are not counts on a picture.** The real numbers on circles are vessels that stand
  out from the bed in pictures, by a counter that depends on the bed and on the instrument; "14 to 18 supplying
  vessels" and "ten generations, 3.5 orders" are read from two abstracts, and neither is a count on a circle
  (the verification's statement). No row of this study was fitted to how bright a thin vessel looks.
- **The Strahler row cannot be met on this mesh** (section 1): every variant stays at 1.1 to 1.3.
- **The rules are devices.** That thin channels do not follow the foveal template, and that a capillary-level
  channel of the macula conducts worse than elsewhere, have no measurement behind them here; they stand beside
  the engine's other prescribed fields (`docs/model.md`, section 9). Their numbers are not calibrated
  (section 5, what could go wrong, 5).
- **Looked at by an AI vision model only**: three sheets of drawings of node tables (`sheets/`), two eyes. No
  person and no panel saw a picture of a changed eye, at fundus scale or at OCTA scale. The fault of the first
  form of the stage was found by such a look and by no count.
- **The measure "running round the fovea"** (a row more than 60 degrees off the radius) was made after that
  fault; what its real value is, I do not know. Real vessels that stand out lie within 20 degrees of the
  radius in 38 to 40 % of the crossings (the verification), so most real vessels of that size are oblique; a
  share that runs round the fovea is not published in what I read.
- **The OCTA step** used the snapshot of the bed generator (version 1; a second version exists) and the
  harness's quick mode: no flow rows, no rule test, AngioVue only, the instrument at its start values while it
  is being fitted. The harness's rows at equal length of line are the ones to read; rows at a fixed share of
  white are not (harness README, section 3).
- **The comparison of drawings** has a floor of 1.5 % (the labeller's hand is drawn again when the list of
  vessels changes) and a tolerance of 42 um; it is my measure, tested on nothing but these reports.
- **Not tried**: a stage in which a thin channel may move only within the territory of the vessel of
  0.485 mm2 that it hangs on (then the lumens of a photograph would stay as well as its courses, and the gain
  would be what can be had inside each territory); a demand that falls towards the zone; a finer mesh in the macula (which would lift the limit
  on orders and change every eye); look-ahead sweeps below 0.5 mm2 while the eye develops; the stage on the
  coarse plexus beyond the pinned eye; the stage outside the macula (the thin vessels of the rest of the eye
  are the engine's shortest ways too, and a 6 mm or a disc field will show them); a fit of the gain, of
  `fine_q` and of the reach.
- **The copy is study code**: one file changed, not formatted with black, names to be changed (`fine_gain`
  beside the package's `fine_axes` and `fine_twigs` reads badly), no tests of its own beyond the check that
  the defaults give the pinned eyes.
- **Unverified**: everything in this answer is one agent's work of three hours; nobody checked it. Numbers of
  colleagues that I pass on are named with their source; the harness, the bed generator and the verified
  counters were used as they lie and not changed.
