## 7. The data set command

    octa_dataset OUT --eyes 0-99 --presets angiovue_3mm,plex_3mm --fields fovea
                 [--scans-per-scene 1] [--amount 1.0] [--population healthy] [--seed 0]
                 [--slabs superficial,deep,all] [--networks DIR [--legacy-networks]] [--keep-networks]
                 [--flow] [--fine-labels] [--png-labels] [--no-harness] [--no-fixation] [--no-mirror]
                 [--eye-digits N] [--params FILE] [--no-finish]
    octa_dataset OUT --finish

also `python -m vivarium_eye_vessels.octa.dataset`, and `write_dataset(...)` and `finish_dataset(out)`
(1.1). The rules of the package's vessel data set (`retina/dataset.py`; Dataset Rules of `CLAUDE.md`) hold
for this command too; 7.4 says how. Nothing of this section is built: it is work package 10, which can be
built now on networks that are given to it (`--networks`), and which grows its own eyes as soon as the
capillary model is in the package.

### 7.1 What a run does

For every eye: grow it (`plexus.run`, `geometry.vessel_nodes`; an eye that `retina.dataset.unfinished`
does not pass is refused), make its plan once (`capillaries.eye_plan(state, nodes, params)`), and for
every field its network (`capillaries.network(state, nodes, centre, side, params, plan=plan, flow=flow)`,
which returns nodes, segments, meta and layer grid; the names are those of capillary specification 3,
section 1.1). `retina.capillaries` is imported when a network is first asked for; until the port has it
(its third wave) a run without `--networks` is a usage error that says so. With `--networks DIR` the four
files of each `<eye>_<field>` prefix in that directory are read with `retina.interchange.load` instead,
so the command works on delivered networks before the capillary model is in the package; with
`--legacy-networks` the three files of 2.3 are read through `scene.legacy_network`, and `--no-harness` is
then implied (no policy labels). For every preset one scene; for every scan `draw(preset, s, amount,
population, params=...)` and `acquire(scene, s, acquisition)`; then `labels`.

**Flow** (new in version 3). `--flow` asks the network with its solve (`flow=True`: the port's work
package K; until it is in, the capillary model raises `NotImplementedError`, which the command turns
into a usage error before the first eye is grown). The default is without: every speed is NaN, every
vessel is rendered saturated, which is how every start value of this text was run, and the flow
response of 3.3 does nothing. `run.json` records the choice, the row of a scan records
`meta["flow"]["solved"]` of its network (with `--networks` the networks say it themselves), and the
README says which it was (7.4). Whether the first data set carries flow is a question for the owner from
both specifications (question 14; the capillary specification's question 2).

**Seeds and names.** Every random number of the command comes from `numpy.random.SeedSequence([seed,
DATASET_STREAMS[name], eye, f0, f1, f2, ...])`, with `DATASET_STREAMS` a table of stream numbers in
`dataset.py` (`scan` 7101, `fixation` 7102, `side` 7103: above every stream of the instrument and never
0, for the reason of 1.3, point 4) and (f0, f1, f2) the code of the field: (0, 0, 0) for `fovea`,
(1, 0, 0) for `disc`, (2, 0, 0) for `temporal`, and (3, x + 1,000,000, y + 1,000,000) for a centre given in
mm, x and y in whole micrometres (a centre is rounded to micrometres when it is read). The seed of a scan
is s = `SeedSequence([seed, scan stream, eye, f0, f1, f2, number of the preset, number of the
scan]).generate_state(1, numpy.uint64)[0]`; the number of a preset is its place in `PRESETS` (0
`angiovue_3mm` to 5 `plex_6mm`; a preset changed through `--params` keeps the number of its name), and
scans are numbered from 0. So a scan does not depend on which other eyes, fields or presets a command
names, or in which order. (Version 1 took a 32-bit word, which gives two of 10,000 scans the same seed
with a probability of about 1 %.) The name of a field in identifiers and file names is `fovea`, `disc`,
`temporal`, or for a centre `c<x>_<y>` with the signed whole micrometres, as in `c+1500_-0250`.

**Fields.** A field is `fovea`, `disc`, `temporal` or `x,y` in mm; its side is the `field_mm` of the preset.
What each preset accepts: `fovea` every preset; `disc` every preset; `temporal`, the capillary
specification's field at (-4.24, 4.24), the 3 mm presets only (at 6 mm its corners lie outside what
`capillaries.check_field` accepts); a named field that the preset does not accept is a usage error before
an eye is grown. For `x,y` the answer is `capillaries.check_field(state, centre, side, params)` for the
grown eye: its `ValueError` ends the run for that eye with a message that names eye and field. **Fields
away from the fovea are accepted and untested, and since version 2 less is known of them, not more**:
the pattern that the port carries was built and measured on fields of 3, 4 and 6 mm within 0.5 mm of the
fovea only, and its bed of the nerve fibre layer is under revision (capillary specification 3, sections
1.1 and 3.6; its question 12). A data set with a field off the fovea says so in its README (R10).

**Fixation and side.** Real pictures are not centred on the fovea to the pixel, and half of them are left
eyes: the centre of the avascular zone lies 118 to 185 um (medians of six sets; quartiles 71 to 321 um)
from the centre of the picture (measuring judge's files). So, per scene (eye, field, preset), the centre of
the field is the named centre plus a fixation offset from the stream `fixation` (`SeedSequence([seed,
fixation stream, eye, f0, f1, f2, number of the preset])`): two normal numbers with SD `FIXATION_SD_MM` =
0.12 mm, x first (median distance 0.14 mm), each clipped to +- 0.3 mm; the network is asked for at that
centre, so `check_field` and the border of 2.1 see the field that is acquired (with `--networks` the
network exists already: each axis is clipped to +- (its margin less the border of 2.1) instead, and the
offset is 0 where that is negative). And per eye, with probability one half (stream `side`:
`SeedSequence([seed, side stream, eye])`, one uniform number below 0.5), the eye is written as a left eye:
every picture and every label array of the eye is flipped left to right as it is written. The row of a
scan records
`centre_x_mm`, `centre_y_mm`, `fixation_x_mm`, `fixation_y_mm` and `mirrored`; places in the row and in the
record are in the engine's frame, before the flip. `--no-fixation` and `--no-mirror` switch each off
(tests; training on the engine's frame). The harness does not see either (it trains on random windows
with flips and quarter turns); a whole-picture task does. Both are assumed in size and form (A).

`--params` names a YAML file with overrides, in sections: `plexus:` and `geometry:` (the engine),
`layers:` and `capillaries:` (the layer model and the capillary model, as their `parameters` take them),
`presets:` (`{angiovue_3mm: {speckle_cv: 0.4, display: {white: 1.2}, noise: {0: {scale: 0.04}}}}`: the
command translates the nested entries into the records of a preset and gives the result to `preset()`,
which refuses what it does not know; a form of 3.15 is changed here like any other field),
`randomise:` (numbers of `randomise.PARAMS`) and `labels:` (records of `POLICIES`, field by field, each
with a `tag` of its own if a number of a rule is changed). An unknown section or name raises. The content
is copied into `run.json` and `dataset.json`; its path is not.
