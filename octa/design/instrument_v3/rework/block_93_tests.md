- T-P6 (C) The Weibull law: `looks_gain(0.60, n, "weibull", 1)` is 1.000, 1.125, 1.399, 1.961, 2.129 at
  n = 1, 1.3, 2.3, 8, 12, and `looks_gain(0.35, n, "weibull", 3)` 1.000, 1.076, 1.234, 1.536, 1.624
  (+/- 0.003); the quantile function of P = 2 and 3 has mean 1 and the asked coefficient of variation
  within 0.002; an unknown law and a P outside 1 to 3 raise; `looks_gain(c, n)` with two arguments is
  the log-normal gain it was, to the last bit; no call of `looks_gain` or `largest_look` under `src/`
  leaves the law or the pairs to their defaults (the tests may: a built test calls `looks_gain` with two
  arguments, and this test asks for such a call); and no more than two tables of the Weibull law are
  kept (3.7).
- T-P7 (C) `EVIDENCE` and 4.7: every preset has an entry for each of the six places that package C adds,
  with the kinds of the table of 4.1 (the built test of the kinds of every place holds them); no entry
  of a number that 4.6 calls a start value says "fitted"; the entry of `look_law` of every preset says
  "lognormal", names the raw volume with its citation and the form that the volume shows, and holds no
  number of the volume; the letter R stands at the head of no entry of the six presets; no entry of
  `plex_3mm` or `plex_6mm` names a fit on real pictures. `presets.NOT_CLAIMED` has the fourteen lines of
  4.7, each with presets that `PRESETS` has; `presets.rests_on_all_scans` gives 23, 4, 1 and 1 places
  for `angiovue_3mm`, `angiovue_6mm_hd` and the two Triton presets and none for the PLEX presets, and
  the built test of those numbers reads it; `presets.digest` is the same text for the same fields in a
  fresh process and another text when one field, a form among them, is another.
- T-R5 (C) `occupancy(..., looks_rule="at_least_one")`: under the axis of a level vessel of one piece
  the looks of its cells sum to max(1, 2 r / 5) within 0.01 per cell, at twenty depths; `cover` and
  `moving` are the arrays of `plus_one`; an unknown rule raises; with `plus_one` every array is the one
  of the call without the argument.
- T-C9 (C) Roles by what they are. The lookup of the two roles that the instrument writes (2.1) is three
  lines and stands twice, as a private function of `scene.py` and of `vnv/octa_measures.py`, each given
  the tables of the format (the measures import nothing of `octa/`); the helpers of the tests call the
  one of `scene.py`. The test holds the two equal under the thirteen roles of the base and under the
  twelve of the port, and searches the sources under `octa/`, `vnv/octa_*` and their tests for
  `ROLES.index`, of which there is none. That no number is used as a role cannot be read off a source:
  it is held by running the helpers, the phantoms of the bench and `legacy_network` under the port's
  tables, which the test swaps into `interchange` (they then write the roles 0 and 7, `check_network`
  accepts them and `interchange.validate` passes), and the eleven test lines that hold role numbers
  today read the tables. A network whose `meta["roles"]` holds the twelve names is accepted under the
  thirteen roles of the base and gives the pictures of the same pieces. A network with `flow["solved"]`
  false gives one note, and none on the cell-free layer where no piece has a speed.
  `scene.counts` holds `segments_over_15um`.
- T-A20 (C) **The forms change no picture of the built core.** Neither of the two built tests that the
  text of this test first named stores a digest (the first check holds windows of five statistics,
  T-A1 compares two runs), and a digest of float maps does not span machines (1.3, point 9). So the test
  stores, for one shot of each of the six presets on `little_eye()` (`Acquisition(background=0, tails=0,
  motion=0)`, seed 1), the SHA-256 of the 8-bit pictures, with the note that `REFERENCE_SCAN_SHA256`
  has (compared by numbers before a digest is replaced on a new machine), and of `linear` and `clean`
  their mean, their SD and the values at twenty fixed pixels to 1e-6; all of them taken at the tip of
  the branch **before** anything else of package C is written. With the six presets as C leaves them
  they are unchanged, and `SPECIFIED` differs from before by the new fields alone. Once, on one machine,
  the builder also compares every array of such a shot at the head with the tip before C, to the last
  bit, and says so in the report of the package. And the other forms act: with `look_law` "weibull" and
  a `speckle_cv` of 0.60 the mean along a wide vessel is the unit V of that preset within 2 % (T-A9
  (a)). The speckle factor of a lone capillary of 6.5 um (the mean of `flow` over the mean of `clean`
  of the projection at the A-scans on its axis; `angiovue_3mm` on the small pattern, 8 seeds, twenty
  depths 60 + u um, both volumes) over that of a vessel of 60 um **is not the quotient of the gains**
  (3.7): for the log-normal law at 0.45 with `plus_one` the built core gives 0.697 (0.698 and 0.695 in
  the two volumes) where the gains give 0.740, and the test holds 0.697 within 0.02, measured before C
  is begun. For the three other cases (log-normal 0.45 with `at_least_one`; Weibull 0.60 with either
  rule) the builder of C measures the number, writes it into this text beside the quotient of the
  gains (0.625, 0.713, 0.574), and the test holds it within 0.02; each is expected a little below its
  quotient, for the same reason.
- T-A21 (C) The unit V with a correlation along depth: `plateau_gain` of a preset with `speckle_depth_um`
  above 0 is the mean of the reference column of 3.7 (200,000 columns, the normals of
  `speckle_normals(0, "plateau", 0, j, ...)`), the same number in two processes; it falls with the
  correlation and is the gain without correlation at 0 to the last bit; it is held against numbers
  from outside the construction: 1.72 and 1.55 within 0.02 for the Weibull law at 0.60 with `plus_one`
  and 8 looks at 11 and 18 um (the raw check's model volumes have 1.72 and 1.56, the two reviews' own
  implementations 1.716 to 1.717 and 1.546 to 1.548), and 1.54 and 1.41 within 0.02 for the log-normal
  law at 0.45; a wide vessel of T-A9 (a) rendered with 11 um along depth reads that unit within 2 %
  (measured on the built core: within 1 %); and with 500 um along depth the peak of the process stays
  under 100 MB above what it holds otherwise.
- T-A22 (6) Reflectance, noise and tails leave the core as it is: for `Acquisition(background=0,
  tails=0, motion=0)` every array of a shot is the array of the built core (the stored digests and
  numbers of T-A20).
- T-A23 (7a) The plan and the reach of a displaced B-scan (3.5). `motion.reach_px` is 17, 21, 16, 23,
  17, 19 fine pixels for the six presets at a defocus of 20 um and 24 without defocus, with the end of
  the filter taken from the code that filters (the test asks the beam step for the radius of its
  kernel and does not compute 4 s + 0.5 a second time); no shift that `motion.shifts` returns is beyond
  the reach, and its second array marks the A-scans that were cut. The draws are nested: the events of
  a plan at `motion` 0.5 are the first events of the plan at 1, on the same lines, with half the
  steps, and its raised lines are among those of the plan at 1 with the same raises; the strips of the
  two axes do not move each other, and a blink moves no event. The convention: an offset of (+f, 0)
  makes an A-scan read one fine column to the right, one of (0, +f) one fine row up; the sum of an
  offset and two strips is formed in um and rounded once.
- T-L11 (8a) Policies are data: `labels(..., policies={"x": record})` draws by the record and by nothing
  else (two records that differ in one field give labels that differ as the field says: `whole`,
  `lumen_um`, `level`, `level_unit`, `ring_um`, `draw`, `stroke`, `expected_level`, `grey`, `add`); a
  record of another kind in a field raises by the name of the field; a policy of a slab that was not
  asked for is left out of the table and raises where it was given by name; a policy label is a bool
  array with an entry in `LABELS`, and there is no array `policy_rose`; no branch of `labels.py` names a
  policy.
- T-L12 (8a) A policy label never marks a pixel that no true vessel explains: every marked pixel lies
  within the stroke or the expected footprint of a piece of the network. For a record of the unit
  `noise` the label does not read the noise: on 20 noise seeds of one scene it is the same array. A
  record of the unit `sd` reads two numbers of the picture as it was drawn, its mean and its SD, and
  nothing else of it: two seeds then differ only in vessels whose level lies within 0.05 SD of the cut
  (a bound that is to be confirmed when the test is written; the mean and the SD of a picture of 300
  pixels a side move far less than that between seeds), and with the mean and the SD given to the test
  as fixed numbers the 20 labels are the same array.
- T-L13 (8a) `policy_large` on the phantom of the bench (lumens of 10 to 60 um): the vessels from
  `lumen_um` on are marked and no other; the stroke of a vessel of lumen d is max(1, sqrt(w0^2 +
  (a d)^2) / pixel - margin) px wide within 0.3 px by area over length.
- T-L14 (8a) A whole drawn vessel is a chain (6.5): on a hand-made tree whose trunk forks twice, drawn
  as pieces of 10 um with a `tree_segment` that changes every 40 um, a policy with a level keeps or
  drops each of the five vessels between forks and ends whole, and never a stretch of one
  `tree_segment`; pieces of a bed that hang on a node of the trunk end no chain; a chain that leaves
  the field ends at its last piece. And the marks: every number of `POLICIES` that rests on a
  measurement over all pictures of its set says so in `POLICY_EVIDENCE`, and the test lists them, as
  the built test of the presets lists theirs.
- T-G1 (9; `tests/test_vnv_octa_graders.py`) The measuring instruments on planted pictures: the
  estimator of 6.7 returns the ridge grey and the width at half height of planted lines of 3, 5 and 8 px
  within 0.5 px; the picture form of the large rule marks the lines above Z_STAR and no other; the cut
  at T_ALL marks a planted line at the grey scale it is given and the test records that it does not at
  another (26 grey levels brighter); the stroke of the thick rule is held against the width at half
  height at three heights; the calibration returns a planted cut within 0.5 um on phantoms rendered by
  the chain, and its record has the keys of 6.7; the readers refuse a file of a validation or test part
  by its name.
- T-K1 (11a; `tests/test_vnv_octa_continuity.py`) The 58 checks of the continuity measures on synthetic
  pictures; a planted net of 80 um meshes with planted gaps returns its closed share and its free ends
  per mm at the cut for 15 mm/mm2 within the tolerances of the reference's tests.
- T-DS7 (10) The README says what 7.4 lists: for a run with each of the six presets the sentences on the
  forms, the labels, the slabs, the flow, the fields and the test data are present, each computed from
  the run (a run with `--flow` and one without differ in that sentence and in no other; the sentence on
  test data names the ROSE-1 test folder and the Giarratano regions 31 to 55; the known misses are as
  many as 8.6 has items). A `large` label says "calibrated for these pictures" exactly when a record of
  `labels.CALIBRATIONS` has the digest of its preset, its slab, its pixel size and the digest of the
  parameters of its networks (the test gives a record and takes it away), and else that it is not.
  `run.json` holds the forms, `randomise.PARAMS` and every policy record with its tag, and a second
  process with another policy record is refused by the digest.
- T-F2 (9) The joint fit on planted truths (4.3, step 2, rule 5): on renderings of the synthetic network
  that stand in for real pictures, each of the four forms planted at one point is fitted by all four
  candidates; the fit returns the planted `speckle_cv` within its interval (the percentiles of 200
  bootstrap draws, 4.3) for the planted form; it writes "not decided" for a number whose interval is its
  box or ends at an edge of it, fits again with that number held at the preset's value and freezes the
  numbers of that last fit; it refuses to make a layout of a picture of a check part, or to render one,
  before its numbers are frozen. And the measure of ridge brightness of the cost is held against a
  planted picture with dim lines beside bright ones: the test says which share of the planted lines
  the measure took, and the report of a fit carries that share. Needs no real picture.
