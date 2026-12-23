# Five new forms of the OCTA instrument, and a seventh preset that uses them

You work in the worktree `WT` = `/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/octa_forms`
(a detached checkout of the development branch). Your own folder for scripts and pictures is
`OWN` = `/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/package_v2/instrument/work`
(make it; keep it under 10 MB; the disk has little room).

## What this is for

A trial outside the package rendered fields of eyes with five small changes of the camera, and only
with them do its pictures have the numbers of published pictures of the same device (the grain of
the dark centre, how bright the deeper beds are, how the brightness changes along a capillary). The
trial put its changes into the package's modules from outside, at run time. Your work is to make
them **forms of the instrument** as the package has forms already (`tail_by_calibre_um`,
`scale_per_um`: numbers whose 0 means that the rule is off), each off by default, and to add one
preset that has them on. With every new form at its default **no picture, no map, no label, no digest
of the six presets of today changes, not by a bit**: the pinned digests in the tests are the judge.

The trial's code is `../trial_chain.py` beside this brief (functions `with_streaks`, `with_cap`,
`with_flicker`, `dimmed`, `camera`), its settings are `../trial_settings.json` (`cam.*`, `flick.*`,
`dim`). Read both first. They are a trial: its random generators, its patches and its names are not to
be copied, its arithmetic is.

## The five forms

1. **`Display.background_most: float = 0.0`** (V). The software takes a share of a Gaussian mean of the
   picture away from it (`local_background`). With this number above 0 that mean is taken of the
   picture held at so many V, so that a wide, bright vessel does not take its own brightness away.
   0: as today. In `acquire.processed`. (Trial: `with_cap`, `cam.cap`.)
2. **`Preset.fast_share: float = 0.0`**. The share of its signal that an A-scan gives to each of its
   two neighbours along the fast axis: the beam moves while the signal is gathered. A three-tap kernel
   (s, 1 - 2s, s) along the fast axis **of each volume** (rows of the picture for volume 0, columns for
   volume 1), before the volumes are merged and with `mode="nearest"`; for flow, tail and the noise-free
   map alike. 0 to 0.33 inclusive; anything else is refused by name. (Trial: `flick.fast_blur`, which
   had one volume.)
3. **`Preset.gaps: Gaps | None = None`**, a new frozen record `Gaps(looks, power, left, soft,
   width_px)`: a thin vessel shows no flow where no red cell passed in any of the looks. In every
   volume, for every A-scan and depth cell with lumen: `column` = the looks of lumen within two depth
   cells above and below (the sum over five cells of lumen x looks), the largest of it over 3 x 3
   A-scans; the share of places without a red cell is `exp(-(column / looks) ** power)`; a random field
   over the A-scans (standard normal, Gaussian-smoothed with `width_px`, scaled to unit variance, one
   field a volume) says where they are: the hole at a place is
   `clip((field - quantile(1 - share)) / soft + 0.5, 0, 1)` with the share held to at most 0.95, and the
   signal there is multiplied by `1 - (1 - left) * hole`. The step stands between the sampling of the
   cells and their projection, for the flow of a slab and for the copy of the vessels above it alike
   (one field for both), and it acts on the noise-free map as well. A new public step of
   `octa/acquire.py`, a stream of its own in `randomise.STREAMS` (`gaps`: 7010), the key the volume and 0.
   (Trial: `with_flicker`, `flick.looks_0` ... ; the trial's `power` is 1.7, its `soft` 0.6.)
4. **`SlabRule.fade: tuple[float, float, float] = (0.0, 0.0, 1.0)`**: a slab shows what lies near its
   bottom more weakly. A share, and two shares of the way from the top of the slab to its bottom: the
   signal of a depth cell falls by that share, linearly between the two places, by the depth of the
   middle of the cell and the bounds of the slab at the A-scan (as `scene` cuts the slab: at the place at
   rest, also for a displaced A-scan, as today's cut). It acts on the flow of the slab itself and on its
   noise-free map, not on tails or noise. (Trial: `dimmed`, `dim` 0.757 for every vessel of the deeper
   beds; measured since: in this slab the superficial vessels lie at 0.10 to 0.55 of the way and the
   deeper beds at 0.59 and more, so `fade=(0.243, 0.55, 0.70)` does the same without knowing beds.) Refused by
   name: a share outside 0 to 1, places outside 0 to 1, a second place that is not above the first.
5. **`Noise.streak: float = 0.0`, `Noise.streak_px: float = 8.0`**: a share of the variance of the static noise of
   a zone is drawn out along the rows of the picture (the B-scans of the first volume): a second standard
   normal field, smoothed with sigma `streak_px` along a row and 0.35 px across, scaled to unit variance,
   is mixed with the first as `sqrt(1 - streak) z + sqrt(streak) along`. In `compose.zone_fields`; its
   random numbers have a key of their own (the stream `noise`, the key (0, zone, 1)), so that a zone without
   streaks draws what it drew. (Trial: `with_streaks`.)

Names may be improved where the package has a better habit; say so in your report. Each number is
checked where its record is made, as the others are, and nothing takes memory or time without bound
(`streak_px`, `width_px`: the bound of the other filters, 256 px).

**What has to know the forms.** The record of a shot (`forms`), `preset_changes`, `digest(preset)`, the
labels, the data set, the tests that list the fields.
- `digest`: a new field that has its default is left out of what is digested, so that the six digests of
  today stand (`DIGESTS` in `tests/test_octa_presets_noncommercial.py`), and two presets have one digest
  exactly when they are equal, as its docstring says.
- `EVIDENCE`: the six presets of today leave the new forms at their defaults and get no new entry; the
  documents of the module say that a form that is off needs none. The seventh preset has an entry for
  every number and form that it has.
- the labels (`octa/labels.py`): what a vessel is expected to show (`visible_<slab>`, `visible_kind_<slab>`,
  `zone_visible_<slab>`, the policies that count in expected levels) follows the fade of its slab, the
  mean that the gaps leave of it (`1 - (1 - left) x share`), and the smoothing along the fast axis. The
  level that hides a vessel follows the streaks only if its quantile does: the mixed field has the same
  law at a place, so it does not. `background_most` acts after the composition like today's local background,
  which `visible_<slab>` does not follow: leave that as it is and say so where the documents say it.
- the truth in depth (`octa/truth.py`): `shown` says where a scan *could* have shown flow; the gaps are an event of one
  scan. Decide by its docstring whether a gap makes a voxel unseen, do the least, and say what you did.
- `plateau_gain` (the unit V) is of a wide vessel: neither gaps nor fade act on it.

## The seventh preset

`plex_3mm_matched`, the last of `PRESETS` (number 6; the numbers of the others stay). It is `plex_3mm` with the numbers of the trial
settings that begin with `cam.` (rounded to three significant digits), with `gaps`, `fast_share`, the `fade` of its
superficial slab, `background_most` and the streaks of its inner noise zone. Put its numbers in **one place**, as a
small table of changes against `plex_3mm`, so that I can set them anew in one minute: they will be replaced by
the outcome of a search that runs now. Its evidence: kind `E`, the experiment "a search over the settings of
bed and camera together", the statistic "the greys, the correlation of the greys, the grain of the dark centre, the
brightness along single capillaries and the lines beside the dark centre of five published pictures of PLEX Elite
9000 at 3 x 3 mm", and as data: Sacconi et al. 2020 (Scientific Reports, doi:10.1038/s41598-019-57034-1), Singer et
al. 2020 (PLOS ONE 15(9): e0233871, doi:10.1371/journal.pone.0233871), Terheyden et al. 2020 (PLOS ONE 15(3): e0230260,
doi:10.1371/journal.pone.0230260), Kawai et al. 2021 (TVST 10(13):16, doi:10.1167/tvst.10.13.16), Zheng et al. 2026 (IOVS 67(10):16,
doi:10.1167/iovs.67.10.16), each published under CC BY 4.0; numbers of those pictures alone, no picture of them, are in the
package. Every number that it carries from `plex_3mm` says so, as the other presets do. `NOT_CLAIMED` gets the lines
that this preset needs: its numbers were matched to printed pictures of five eyes together with vessels of the model,
so they are no measurement of the device; whoever fits a preset fits it anew; its deep slabs were not looked at. It
carries no notice (none of the sets behind the notice is behind it).
`vnv/octa_measures.py` knows the names of the presets (no icon on this device).

## Tests

In the style of the test files that are there (type hints, `numpy_raises`, a docstring that says what a test holds):
every form off gives today's arrays to the bit (the pins that exist do most of it); every form on does what its rule
says, held against the rule evaluated in the test in another way than in the code, on small synthetic scenes
(`tests/octa_helpers.py`); refusals by name; the labels follow; determinism; the seventh preset complete (evidence for
every place, digest, order). `tests/test_octa_package.py` holds lists of public names, of streams' readers and of modules: a new name is
added there. A test must fail when the rule that it holds is taken out: try that for each new test and say so.

## Documents

`docs/model.md` section 13 (the forms where the chain is described; the table of the presets; the seventh preset), the module docstrings
(`octa/__init__.py`, `presets.py`, `acquire.py`, `compose.py`, `labels.py`), `README.rst` where it lists presets, `CHANGELOG.rst` (the unreleased part), and
`CLAUDE.md` where it counts fields, forms, streams, presets ("six"). Plain short sentences, what is so and what is not, no
sentence about how the work was organised, no name of a person or a tool, no word about blind tests or realism: a later change
writes those. British or American spelling as the file has it.

## Rules

- Python is `/opt/vev/bin/python -B` with `PYTHONPATH=WT/src` (never the bare word python3, never pip); black and isort are
  `/opt/vev/bin/black`, `/opt/vev/bin/isort` (line length 94, profile black; run both on what you change). Run tests as
  `cd WT && PYTHONPATH=WT/src nice -n 10 /opt/vev/bin/python -B -m pytest -q -x tests/test_octa_presets.py ...`, file by file; a full run of the instrument's tests takes
  20 to 30 minutes on this machine, which other jobs share: run it once, at the end, in the background, and read its end.
  Set none of the variables MKL_NUM_THREADS, NPY_DISABLE_CPU_FEATURES, OMP_NUM_THREADS, OPENBLAS_CORETYPE, OPENBLAS_NUM_THREADS.
- Files are read and written with the file tools where one fits. No program on a command line longer than a few
  lines: put it into a file in OWN.
- Read only WT, this folder, and `/opt/vev`. Do not open any other folder of the scratchpad, nor `~/.cache/vivarium_eye_vessels` yourself (tests that need it read
  it or are skipped). No download. No git command that writes (no commit, no stash, no checkout): `git diff` and `git status` in WT are fine.
- Do not touch `retina/`, the governance files (`CODEOWNERS`, `.github/`, `LICENSE`, `update_readme.py`, `environment.sh`, `artifact_requirements.txt`, `.zenodo.json`), nor
  `presets_noncommercial*`.
- The machine of this session can stop and start again without notice; if a call fails for that reason, make the same call once more.
- If a built-in safeguard stops or refuses something, do not try another way round it; say what was refused.
- Times come from the clock (`date -u`).

## Report

Write `REPORT.md` beside this brief: what was done, file by file; every decision that the brief left to you; what each new test holds and that it fails without its
rule; which tests were run with their counts and times; what is not done or not sure. Under 200 lines. If a report is there already, a
hand before you was stopped: read it and WT's `git status`, and go on from there.
