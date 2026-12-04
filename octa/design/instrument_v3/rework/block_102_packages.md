#### 6. Reflectance, static noise, tails, composition, removal

- *Sections*: 5.2 (reflectance), 3.8 (tails; lines and blinks of a volume are 7b's), 3.9 (zones,
  static noise with `scale_per_um`, composition, removal, the masks), 3.12 (the keys `reflectance_log10`,
  `reflectance_parts`, `replica`, `replica_left`, `removed_flow`), 1.3, point 4 (the keys of the
  streams `floaters`, `noise` and `tail`), T-A22.
- *Reference code to port*: `judging_instrument/answer_work/scripts/a4_compose.py` (the whole
  composition as it produced the tables of 3.9; its `cells_of`, its noise fields and its rule of removal)
  on `chain2.py`; for the reflectance the export prototype (`design/export/proto`), whose floaters,
  tilt and vignette are those of 5.2.
- *Public functions* (`compose.py`; all arrays on the A-scan grid of the picture unless said):

      def reflectance(shape: tuple[int, int], acquisition: Acquisition, seed: int
                      ) -> tuple[np.ndarray, dict[str, np.ndarray]]
          # Lr of 5.2: log10 of the reflectance at every A-scan, and its parts (signal, vignette, tilt,
          # floaters) for the record; floaters from generator(seed, "floaters", 0, 0), for each in turn
          # centre u, centre v, length, width, angle, depth
      def flow_factor(log10_reflectance: np.ndarray, signal: float, flow_coupling: float) -> np.ndarray
          # clip((Lr + 1) / 0.5, 0, 1) x 10^(flow_coupling x (Lr - signal))
      def noise_gain(log10_reflectance: np.ndarray) -> np.ndarray          # g = max(0.55, 1 + 2.164 Lr)
      def zone_fields(scene: Scene, seed: int) -> tuple[np.ndarray, np.ndarray]
          # u_Z of the two zones, zone Z from generator(seed, "noise", 0, Z)
      def static_noise(scene: Scene, fields: Sequence[np.ndarray], slab: str, unit: float,
                       gain: np.ndarray, background: float) -> np.ndarray   # N_S of 3.9, with scale_per_um
          # `fields` are the u_Z of the zones or, for the noise level of a place, constants: with
          # fields of 0.975 and unit=1 it gives theta_S of 6.4 before its floor of one grey level
      def tail_weights(scene: Scene, slab: str, shifts: np.ndarray | None = None) -> np.ndarray | float
          # the weight of the tail of a slab at every A-scan: tail_weight, or by calibre (3.8) where
          # tail_by_calibre_um > 0, from the calibre map of the lumen above the top of the slab, which
          # the scene keeps (Scene.kept) and which is read through the shifts of the volume: the
          # integer array (rows, columns, 2) of 3.5, None for a volume without a displacement
      class Composition(NamedTuple): linear; raw; replica; replica_left; removed_flow
      def composed(flow: np.ndarray, tail: np.ndarray | None, noise: np.ndarray, rule: SlabRule,
                   residue: float, unit: float) -> Composition              # the three cases of 3.9

- *In `acquire.py`*: the tail of a volume is a second projection of the cells above a slab,
  `project(scene, sampled, seed, volume, speckle_cv, slabs, stream="tail", above=True)` (the argument
  `above` is this package's; with it a slab takes the cells above its top that are seen, and nothing for
  a slab from the ILM); `flow` and `tail` of every volume are multiplied by `flow_factor` before the
  merge; the line `composed = preset.slabs[name].gain * flow` becomes the call of `compose.composed`;
  `Shot.raw` is the display of `raw`; the entries `signal`, `background`, `tilt`, `vignette`, `floaters`
  and `tails` leave `_WITHOUT_A_STEP`, and the tests that hold them refused become tests that they act.
- *A built test that this package changes, by name*:
  `test_the_acquisition_acts_on_every_setting_of_a_scan_or_refuses_it` (`tests/test_octa_package.py`).
  It holds that every setting, changed alone, changes a picture or is refused, and its scan has
  `background` 0. On that scan `signal` -0.1 does neither once this package lets it act: the flow
  factor of 5.2 is clip(0.9 / 0.5, 0, 1) x 10^0 = 1 and there is no noise, so `without_effect ==
  ["tilt_angle"]` fails. The scan of the test gets a background above 0, and the changed value of
  `background` another one, so that `signal` acts through the noise; the builder edits the test on the
  branch of the package (the rule of the shared files, above).
- *Tests*: T-A11, T-A12, T-A16, T-A19, T-A22, the clauses on tails and background of T-A4 and T-A10;
  the bench B6 and B7 once, reported in 8.2 (B7 is known not to be met). T-A12 needs a layer grid with
  a pit for a zone without thickness: the helper of the built tests that makes one stands in a test
  file and cannot be imported, so this package writes its own in `tests/test_octa_compose.py`.
- *Needs*: C. The files of 10.1 (c) for T-A19, which is skipped without them.
- *Hands on*: to 7b an `acquire` whose only refused settings are `motion` and `blinks`; to 8 the noise
  level of a place for theta_S of 6.4 (`labels` calls `static_noise` with fields of the constant 0.975
  and unit 1, and `noise_gain`; it makes no noise of its own: 6.4) and the masks of the removal; to 9
  every number of step 5 and 6 of the fit.

#### 7. Motion

- *Sections*: 3.5 with its paragraphs on the order of the draws, on the convention of a displacement
  and on the reach, 3.6 with offsets, the lines and blinks of 3.8, 3.10, 3.12 (the keys `volumes` with
  `shift_px`, `strips`, `rise`, `line_gain`, `blink`, `displacement_um`, `doubling_um`, `limited`),
  1.3, point 4 (the keys of the streams `plan`, `strips` and `texture`), T-A23.
- *Reference code to port*: `judging_instrument/answer_work/scripts/a6_motion_strip.py` (`plan`,
  `strips`, `sampled` with offsets, as it produced the numbers of 3.5); the thin volume
  (`design/physics`) for the events, the export prototype for the kinds of lines and the texture. The
  reference is not the rule in three things that 3.5 says: the order of the draws, the sign of dy, and
  the limit of a sum of offset and strips.
- *7a, public functions* (`motion.py`; a plan is plain arrays, so that the labels can read it from the
  record of a shot):

      @dataclass(frozen=True)
      class Plan:                      # one volume
          offset_um: np.ndarray        # (lines, 2): displacement of every B-scan, along x and along y,
                                       # in the frame of the eye (3.5)
          bright: np.ndarray           # (lines,): strength of the bright line of each B-scan, 0 for none
          gain: np.ndarray             # (lines,): gain of its dark line, 1 for none
          rise: np.ndarray             # (lines,): the small raise of each B-scan
          blink: np.ndarray            # (lines,) bool
          events: tuple[dict[str, Any], ...]      # what was drawn, event by event, for the record
      def reach_px(preset: Preset, beam_fwhm_um: float) -> int             # 3.5; the end of the filter
                                       # from the code that filters
      def plan(preset: Preset, seed: int, volume: int, motion: float, blinks: int) -> Plan
      def strips(preset: Preset, seed: int, motion: float) -> tuple[np.ndarray, np.ndarray]
          # displacement (um, x and y) of every row and of every column of the merged picture:
          # two arrays of the shape (lines, 2)
      def shifts(grid: Grid, volume: int, offset_um: np.ndarray, strips: tuple[np.ndarray, np.ndarray],
                 reach: int) -> tuple[np.ndarray, np.ndarray]
          # the shifts of a volume by the convention of 3.5: an integer array (rows, columns, 2), fine
          # pixels along x and along y, summed in um, rounded with numpy.rint and limited to the reach;
          # and a boolean array (rows, columns) of the A-scans whose shift the reach cut
      def texture(shape: tuple[int, int], seed: int, volume: int) -> np.ndarray     # 3.10
      def rise(plans: Sequence[Plan], textures: Sequence[np.ndarray]) -> np.ndarray  # 3.10, on the picture grid

  Tests on arrays, without a picture (T-A23): the order and the count of the draws; that the events of
  a plan at `motion` 0.5 are the first events of the plan at 1, on the same lines, with half the steps,
  and that its raised lines are among those of the plan at 1; the rates over 200 seeds; the reach; the
  sign and the rounding of a shift.
- *7b, in `acquire.py`*: `cells_at_a_scans(scene, beam_fwhm_um, volume, shifts=None)` reads displaced,
  with the array of `motion.shifts` (the reference algorithm of 3.6: the three maps on the fine grid,
  then sampled; the kept cells of the undisplaced scan are used where a line is not displaced, and a
  test requires the same arrays); `compose.tail_weights` gets the same array;
  `flow` and `tail` of a line times the gain of its dark line, 0 in a blink band; the bright lines of
  3.10 after the smoothing; the record, with `shift_px` of every volume and `limited`; `motion` and
  `blinks` leave `_WITHOUT_A_STEP`, `acquire.settings_without_a_step` and the rule of the data set
  command that reads it are taken out (7.1), and `test_the_nominal_scan_is_not_taken_yet` becomes the
  test that `acquire(scene, seed)` gives the nominal picture.
- *Tests*: T-A13, T-A15, T-A3 as worded (in a process of its own), the sentence on motion of T-A2, the
  seam "every scan that the randomiser draws is taken".
- *Needs*: C for 7a; 6 merged for 7b.
- *Hands on*: to 8b the shifts of every volume, from the record (`shift_px`); to 9 the numbers of
  step 7; to 10 the nominal scan and every drawn scan.

#### 8. Labels

- *Sections*: 6.1 to 6.6 (and 6.7 for what `policy_large` holds and for `CALIBRATIONS`), 1.2 (b), 2.3
  (no policy label for a legacy network), 3.12.
- *Reference code to port*: `judging_instrument/answer_work/scripts/a5_visible.py` for 6.4 (its `theta`
  and its rule, there on the picture grid); the export prototype's label module for the geometry of
  6.1 and for the exact labels; `round2/judging/sets/code/large2_rule.py` (`label_of`) for the stroke
  of the large-vessel label (it chooses piece by piece by the lumen, as the record of `policy_large`
  does, and also takes a capillary of such a lumen that its form shows, where the record takes the
  kinds 1 and 2 only: with the port's lumens that is the same set).
- *Public*: `LABELS`, `Policy`, `POLICIES`, `POLICY_EVIDENCE`, `CALIBRATIONS` (empty until a calibration
  has run), and

      def labels(scene: Scene, shot: Shot, slabs: Sequence[str] | None = None, fine: bool = False,
                 policies: Mapping[str, Policy] | bool = True) -> dict[str, np.ndarray]

- *8a* (after C; side by side with 6 and 7a): every label of 6.2 and 6.3, `visible` and its two
  companions for a slab without static noise and without tails (theta_S is then its floor of one grey
  level; the calls of `compose.static_noise` and of the removal clause are written against the
  signatures above and switched on when 6 is merged), the gain of the looks from its table (6.4), the
  policies as data with the whole drawn vessels as chains (6.5), the stand-ins of 10.1 (d):
  `gate_network(named=True)` and `forked_tree()`.
  Tests: T-L2, T-L5, T-L6, T-L8, T-L9, T-L11 to T-L14, T-C3 and T-C8 for `labels`.
- *8b* (after 7b): 6.1 through displaced B-scans and strips (from `shift_px` of the record), 6.6, and
  with 6 merged the noise level and the removal in 6.4. Tests: T-L1, T-L3, T-L4, T-L7, and the label
  clauses of T-A14 (the shape of labels) and of T-A17 (the time of the labels), which this package
  writes into `tests/test_octa_labels.py`, the one test file that it writes; T-L3 again on `plex_3mm`
  (R11).
- *Needs*: C; networks with names (10.1 (d)); the cached networks for T-L3.
- *Hands on*: to 10 the dictionary `LABELS` and the policy records with their tags; to 9 the rules whose
  numbers it sets.

#### 10. Data set command

- *Sections*: 7; `retina/dataset.py` for the rules of 7.4.
- *Reference*: `retina/dataset.py` (`prepared_directory`, `check_dictionary`, the README built from
  the run and tested as written); the export prototype's command for the tree.
- *Public*: `FORMAT_VERSION`, `TABLES`, `PICTURES`, `KNOWN_MISSES`, `DATASET_STREAMS`, `FIXATION_SD_MM`,
  `other_files`, `check_dictionary`, `scene_of`, `write_dataset`, `finish_dataset` (1.1), the command
  `octa_dataset`.
- *Now*: on networks given with `--networks`, which a test writes with `interchange.save` from the
  stand-ins of 10.1 made into networks of the format by `tests/octa_helpers.as_format` (this package
  adds it; of the stand-ins as they are only the phantoms of the bench pass the format, and they hold
  no zone), with the scans that the chain takes at the time. **Before 6 and 7b no drawn scan is
  taken**: `draw` at `amount` 0 still asks for background and tails, which the built `acquire` refuses,
  so the command renders every scan with the refused settings at the values at which their steps do
  nothing and says so in `run.json`, in every row and in the README (7.1,
  `acquire.settings_without_a_step`). The tree, the rows, the closing step, the harness folders,
  README and dictionary can all be built and tested so.
- *To decide in this package and to have reviewed before the first data set leaves the machine*: the
  full list of the columns of the two tables (7.3).
- *Tests*: T-DS1 to T-DS7.
- *Needs*: 8a for the labels and their dictionary; 3 (built) for the settings of a scan; C for
  `presets.digest`, `rests_on_all_scans`, `NOT_CLAIMED` and `acquire.settings_without_a_step`; nothing
  of 6 and 7 to be built, everything of them to be complete. Its run without `--networks` needs the
  capillary model in the package.
- *Hands on*: to the harness, outside the package, folders that it reads as they are (7.3); to
  packages 9 and 11b `scene_of`, by which the fit eyes, the calibration eyes and the report eyes are
  made in memory; to package 11b the data sets of its report.

#### 11a. The measures at equal length of line

- *Sections*: 8.8. *Reference code to port*: `octa/continuity/real/code/cont_measures.py` and
  `tracer.py`, with their 58 checks on synthetic pictures.
- *Public* (`vnv/octa_continuity.py`; like the measures of 8.1, no function knows whether a picture is
  real):

      LINE_MM_PER_MM2 = 15.0
      def continuity(picture: np.ndarray, pixel_um: float, valid: np.ndarray | None = None,
                     line_mm_per_mm2: float = LINE_MM_PER_MM2) -> dict[str, float]
          # 8.8: W, the cut for that length of line and, at that cut, the closed share, the free ends
          # per mm, the run weighted by length, the depth of a gap and the share of the largest piece;
          # the floor level; the beading along strands
      QUANTITIES: tuple[str, ...]              # the keys of that dict, with a line each

- *Tests*: T-K1. *Needs*: nothing of `octa/`; it can start now, beside C. *Hands on*: to 9 the
  statistics that the joint fit keeps out of its cost and guards with (4.3, rules 4 and 8); to 11b the
  rows of 8.8.

#### 9. Fit of the presets, calibration of the labels: what it waits for

It waits for three things, all of them: **(i)** networks of the capillary specification as the port
writes them, with the solve of flow (the port's work package K) and the drawn table (M), which is its
fourth wave, for the fit eyes 9000 to 9007 and the calibration eyes 9000 to 9023; **(ii)** packages 6,
7b, 8b and 10 merged, because steps 3 to 7 of the fit and the labels need the whole chain and
`dataset.scene_of`, and 11a, with which it guards; **(iii)** the real sets in the cache directory
(ROSE-1 on request from its authors; the others public).

Public names, so that the two modules can be written against each other and against 4.3:

    # vnv/octa_fit.py
    FIT_PARTS: dict[str, tuple[str, ...]]     # preset -> the file names of its fit part (4.3)
    CHECK_PARTS: dict[str, tuple[str, ...]]   # preset -> the file names of its check part: the lists of
                                              # 4.3 to the name
    def real_files(preset: str, part: str = "fit", frozen: Path | None = None,
                   labels: bool = False) -> list[Path]
        # the files of a part in the cache directory; raises for a test part, with labels=True for a
        # validation part as well, and for a check part without the frozen report of the fit
    def real_statistics(preset: str) -> dict[str, Any]         # step 0, and its table by part
    def layout(picture: np.ndarray, pixel_um: float, preset: Preset, tracing: np.ndarray | None = None
               ) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any]]
        # a real layout as a network (4.3): thin lines with lumens by the curve made with K0, wide
        # vessels as strokes
    CANDIDATES = ("K1", "K2", "K3", "K4")
    def joint_fit(preset: Preset, layouts: Sequence[Any], real: Sequence[Mapping[str, float]],
                  candidates: Sequence[str] = CANDIDATES, free_overlap: bool = False,
                  seeds: int = 3) -> dict[str, Any]
        # rules 1 to 6 of the procedure: the declaration, the planted truths, every free number with
        # its interval and its verdict, the frozen numbers and their digest
    def check(report: Mapping[str, Any], layouts: Sequence[Any], real: Sequence[Mapping[str, float]]
              ) -> dict[str, Any]              # rules 7 and 8: once, on the check part
    # the command: vnv_octa_fit PRESET --steps 0,1,2,... | --labels

    # vnv/octa_graders.py
    Z_STAR = 1.61; MARGIN_PX = 0.51; T_ALL = 64                # and Z_HI, Z_LO, REACH_THICK_PX,
                                                               # LEVEL_THICK, S_THIN, L_THIN_PX, D_RING_PX, S_DEEP
    def estimator(picture: np.ndarray, pixel_um: float, valid: np.ndarray | None = None) -> pd.DataFrame
        # 6.7: the pieces of every centre line that a picture shows, each with its place, its length,
        # its ridge grey, its z and its width at half height
    def rule_all(picture: np.ndarray) -> np.ndarray
    def rule_thick(picture: np.ndarray, pixel_um: float) -> np.ndarray
    def rule_thin(picture: np.ndarray, pixel_um: float) -> np.ndarray
    def rule_deep(picture: np.ndarray, pixel_um: float) -> np.ndarray
    def rule_large(picture: np.ndarray, pixel_um: float) -> np.ndarray
        # 6.8: the five rules of the picture alone, each a bool label; measuring instruments
    def calibrate_large(pictures: Sequence[np.ndarray], truths: Sequence[Mapping[str, np.ndarray]],
                        pixel_um: float, cuts_um: Sequence[float] = tuple(np.arange(13.0, 26.5, 0.5))
                        ) -> dict[str, Any]
        # 6.7: `truths` are the labels of each picture (`centreline_all`, `centreline_kind`); returns
        # the cut, the width curve and what a calibration reports, as the record of 6.7 without its
        # digests, which the caller adds
    def read_again(pictures: Mapping[str, Sequence[np.ndarray]], pixel_um: float) -> dict[str, Any]
        # the report of 6.9

What of it does not wait and can be built now, by a builder who touches no file of the others:

- `vnv/octa_fit.py` with its lists of files (the parts of 4.3, the check parts among them, to the
  name), its refusals (T-F1), step 0 (reading real pictures with the built measures: it needs no
  network), and the joint fit of step 2 as code, on planted truths (T-F2);
- the real layouts of step 2 (`octa/forms/code/layouts.py`, `forms.py` as the reference): they are
  networks made from real pictures and need the built core only. The joint fit on real layouts could
  be run on the fit parts as soon as C is merged; what it may **enter** still waits for its rule 8 (c),
  the guard on networks of the port, and nothing is entered before;
- `vnv/octa_graders.py`: the port of the measuring instruments and of the calibration (6.7, 6.8), with
  T-G1.

Its results, when it runs: the fitted presets with `EVIDENCE` and fit reports, first A3, T3, P3, then
the 6 mm presets; the numbers of 6.5 on the training parts and the calibration of 6.7; the real numbers
of A3 measured again on the fit part (step 0); the tables of 3.7, 3.9 and 8.3 written again. Tests:
T-F1, T-F2, T-G1, T-L10.

#### 11b. Report and validation: what it waits for

It waits for 9 and 10, for the capillary model in the package (the port's fifth wave, with eight report
eyes and thirty for V1 that are no fit eyes), and for the harness, which lives outside the package.
`vnv/octa_report.py` has the command `vnv_octa_report` and one public function, `report(presets, eyes,
out) -> dict[str, Any]`, which prints the tables of section 8 from `dataset.scene_of`, the measures and
the measures at equal length of line, and which also measures what the rendering of a network keeps of
its beading with the speckle off (8.6, item 19). With 11b, `scene.legacy_network` and the stand-ins of
10.1 (b) and (c) leave the package, the tests that read the cached files (2.3: five built test
functions with 14 cases, and T-A19 and T-L3) are measured again on networks of the port and their
windows set again, and the documents of the package are written anew for the whole instrument.

**What the packages depend on from outside**: 9 on the real sets being in the cache directory; 9 and
11b on networks of the port; 11b on the harness; the first check, 6 and 8b on the files of 10.1 (b) and
(c) for the tests of 2.3 that read them, which are skipped without them.
