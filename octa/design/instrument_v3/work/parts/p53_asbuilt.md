
**As built** (work package 3; `tests/test_octa_randomise.py`). `draw` has a sixth argument, `params`: the
numbers of the table above are `randomise.PARAMS` (21 rates, spreads and ranges; the spread of the display
gain is `display_gain_sd` of the preset), `parameters(params)` gives them with others in their place and
refuses unknown names, and `randomise.EVIDENCE` says where each comes from, in the form of the evidence
of the presets. The table is drawn by twelve calls for 17 numbers, in its order (`signal`, `display_gain`,
`speckle`, `background`, `black_shift`: one normal number each; `defocus_um` and `tilt` three uniform
numbers each; `vignette` two; `floaters`, `blinks`, `motion` one uniform each; `tails` one normal); a new
draw goes to the end. What is drawn depends on the seed alone, not on the preset: the normal number of the
display gain is drawn for Triton too. Where version 2 was silent the built code decided:

- one defocus in six is a strong one **by a uniform number of its own** (the three numbers of the defocus
  say whether there is one, whether it is strong, and where in its range it lies); the export prototype
  took the first number for both, so that a seed whose healthy scan has a weak defocus had a strong one
  at the rates of the clinic;
- the sizes of defocus, tilt and vignette are not multiplied by `amount`, only their rates (the table
  says "the rate");
- `tilt_angle` is 0 where a scan has no tilt, so that `amount` 0 gives `Acquisition()` with `motion` 0;
  keeping `tilt` in `only` keeps `tilt_angle` with it;
- `only` leaves `motion` at its nominal 1 where it is not named (the export prototype set 0);
- the count of floaters is read from the upper tail of the Poisson law, so that a scan has a floater
  exactly where u < rate x `amount`, the rule of every other rate;
- `Acquisition` checks kinds, finiteness, whole counts, and that no number is below 0 but `signal`,
  `black_shift` and `tilt_angle`; `draw` refuses what is no `Preset`, an unknown population and a
  negative `display_gain_sd`.

One scan is held as it is (`THE_SCAN_OF_THE_SEED` in the tests: seed 779 with `angiovue_6mm_hd` at the
rates of the clinic): a change of the order of the draws, of a stream number or of a rule makes every
scan of every seed another scan and moves it. The settings of a scan are drawn independently of each
other; in real scans artifacts come together (a patient who moves is also out of focus), and nothing
models that.
