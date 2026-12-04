## 7. The data set command

    octa_dataset OUT --eyes 0-99 --presets angiovue_3mm,plex_3mm --fields fovea
                 [--scans-per-scene 1] [--amount 1.0] [--population healthy] [--seed 0]
                 [--slabs superficial,deep,all] [--networks DIR [--legacy-networks]] [--keep-networks]
                 [--fine-labels] [--png-labels] [--no-harness] [--no-fixation] [--no-mirror]
                 [--eye-digits N] [--params FILE] [--no-finish]
    octa_dataset OUT --finish

also `python -m vivarium_eye_vessels.octa.dataset`, and `write_dataset(...)` and `finish_dataset(out)`
(1.1). The rules of the package's vessel data set (`retina/dataset.py`; Dataset Rules of `CLAUDE.md`) hold
for this command too; 7.4 says how.

### 7.1 What a run does

For every eye: grow it (`plexus.run`, `geometry.vessel_nodes`; an eye that `retina.dataset.unfinished`
does not pass is refused), make its plan once (`capillaries.eye_plan`), and for every field its network
(`capillaries.network`, which returns nodes, segments, meta and layer grid). With `--networks DIR` the four
files of each `<eye>_<field>` prefix in that directory are read with `retina.interchange.load` instead, so
the command works on delivered networks before the capillary model is in the package; with
`--legacy-networks` the three files of 2.3 are read through `scene.legacy_network`, and `--no-harness` is
then implied (no policy labels). For every preset one scene; for every scan `draw(preset, s, amount,
population)` and `acquire(scene, s, ...)`; then `labels`.

**Seeds and names.** Every random number of the command comes from `numpy.random.SeedSequence([seed,
DATASET_STREAMS[name], eye, f0, f1, f2, ...])`, with `DATASET_STREAMS` a table of stream numbers in
`dataset.py` (`scan`, `fixation`, `side`) and (f0, f1, f2) the code of the field: (0, 0, 0) for `fovea`,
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
What each preset accepts: `fovea` every preset; `disc` every preset (the capillary specification builds 4.5
and 6 mm on the disc; a 3 mm field lies inside); `temporal`, the capillary specification's field at
(-4.24, 4.24), the 3 mm presets only (at 6 mm its corners lie outside what `capillaries.check_field`
accepts); a named field that the preset does not accept is a usage error before an eye is grown. For `x,y`
the answer is `capillaries.check_field` for the grown eye: its `ValueError` ends the run for that eye with
a message that names eye and field. Fields away from the fovea are accepted and untested (risk R10).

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

`--params` names a YAML file with overrides for the engine, the capillary model and presets (`presets:
{angiovue_3mm: {speckle_cv: 0.4}}`); an unknown name raises. Its content is copied into `dataset.json`;
its path is not.

### 7.2 Work in pieces: rows, several processes, the closing step

The unit of work is an eye, and nothing that two eyes write has the same name. So several processes with
disjoint `--eyes` may fill one `OUT` at the same time (four processes on four cores; 3.14 for the memory).

- The first process writes `OUT/run.json` before any eye is grown (under a temporary name, then renamed):
  format version, package version, the settings that every scan of the data set must share (the presets
  used, each with all its numbers and with the names of those that `--params` replaced; the fields of
  view; slabs; scans per scene; amount; population; seed; fixation; mirror; the options of the labels; the
  content of the params file; eye digits) and their digest (SHA-256 of that list as JSON with sorted
  keys). The eyes are not part of it. `OUT` must not exist, be empty, or hold a `run.json` with the same
  digest (the run is then taken up again, or another process is filling it); anything else is a usage
  error, as is an `OUT` that cannot take files (as `retina.dataset.prepared_directory`).
- A scan is finished when its row `OUT/scans/<id>.json` exists; the row is written last, after every file
  of the scan, by writing a temporary name and renaming. A scan whose row exists is skipped; files of a
  scan without a row are written again. The row holds what `scans.parquet` will hold: id, eye, field,
  centre, fixation, mirrored, preset, seed, the settings of the acquisition, the events and strips, the
  counts of the scene and of the shot, the digest of the run, and the seconds each step took.
- The closing step, `octa_dataset OUT --finish` or `finish_dataset(out)`, is run by the command at the end
  of a run (not with `--no-finish`, which is what parallel processes pass) and may be run again at any
  time: it reads `run.json` and all rows, refuses rows of another digest, and writes from them everything
  that is shared: `scans.parquet`, `eyes.parquet`, `dataset.json`, `labels.json`, the harness folders,
  `README.md`, `DATA_DICTIONARY.md`; then it runs `check_dictionary`. It reads no network and renders
  nothing, so it takes seconds.

### 7.3 The tree

    OUT/
      run.json                     the settings of the run and their digest
      dataset.json                 format version, package version (7.4), the command with placeholders,
                                   every preset used with all fields and its EVIDENCE, POLICY_EVIDENCE,
                                   seeds, counts, the split of each harness folder, the note on restricted data
      labels.json                  the data dictionary of the labels (LABELS)
      README.md, DATA_DICTIONARY.md  (7.4)
      scans.parquet                one row per scan (the rows of scans/)
      eyes.parquet                 one row per eye: seed, mirrored, landmarks and traits, counts of its networks
      scans/<id>.json              the row of one scan, written last
      images/<slab>/<id>.png       8-bit grey picture
      raw/<slab>/<id>.png          the same slab before removal of projections, where the preset removes
      labels/<id>.npz              every label of the scan on the picture grid (compressed; keys are the names
                                   of LABELS; bool as uint8 0 / 1)
      labels_fine/<id>.npz         the `_fine` labels, with --fine-labels
      labels_png/<name>/<id>.png   boolean and uint8 labels as pictures (0 / 255 or the value), with --png-labels
      networks/<eye>_<field>...    the four files of the network, with --keep-networks
      harness/<preset>__svc/           \
      harness/<preset>__inner_retina/   } one folder per slab, in the layout of the harness
      harness/<preset>__dvc/           /

`<id>` is `e<eye>_f<field>_p<preset number>_s<scan, 3 digits>` (the name of the field and the number of
the preset as 7.1 defines them; more than 1,000 scans per scene are a usage error), the eye padded with
zeros to
`--eye-digits` (default: the digits of the largest eye of the first command, at least 5; recorded in
`run.json`; a later command whose eyes need more digits is a usage error), so that identifiers sort by
eye whatever the size of a seed. One npz per scan instead of a file per label: about 8 files per scan
besides the harness folders, where version 1 had about 57.

**The harness folders** (evaluation protocol, section 6; layout `octa-simset-1`), written by the closing
step. Each holds

    meta.json
    images/<id>.png              one en face picture per sample
    labels/all/<id>.png          every visible vessel, as pixels               (Giarratano policy)
    labels/large/<id>.png        large vessels only, as strokes                (OCTA-500 policy)
    labels/thick/<id>.png        the wider vessels as pixels                   (ROSE-1 thick_gt)
    labels/thin/<id>.png         centre lines, one pixel wide                  (ROSE-1 thin_gt)

with labels of the size of their picture, vessel where the value is above 127, the same stems in every
folder, and only the label folders of the tests the set is meant for:

| Folder | `slab` in meta.json | Picture | Label folders | Test of the harness |
|---|---|---|---|---|
| `<preset>__svc` | `svc` | slab `superficial` | `all` = `policy_all`, `thick` = `policy_thick`, `thin` = `policy_thin` | `giarratano`, `rose1_svc` |
| `<preset>__inner_retina` | `inner_retina` | slab `all` | `large` = `policy_large` | `octa500_3m` |
| `<preset>__dvc` | `dvc` | slab `deep` | `thin` = `policy_deep` | `rose1_dvc` |

`meta.json` has the keys `layout` ("octa-simset-1"), `name` (`vevocta_<first eight hex digits of the
digest of the run>_<preset>_<slab>`: the short name that the harness puts into its file names and tables;
it holds no name of a directory),
`pixel_size_um` (1000 `field_mm` / `export_pixels`), `device` (the preset's), `slab`, and `labels` (for each
folder one sentence on how the label was made, with the fitted numbers of 6.5 and the tag of the rule).

**Whole eyes on either side of the harness's cut.** The harness sorts the identifiers, takes the last
n_val = max(1, n // 10) of the n pictures for its threshold and trains on the rest
(`eval/code/simset.py`). Identifiers sort by eye, but the cut falls between two eyes only by luck (25 eyes
with 2 scans: the 23rd eye is on both sides). The closing step therefore chooses what goes into a harness
folder: the validation eyes are the last K = max(1, floor(E / 10 + 0.5)) of the E eyes; with v_all their
pictures and t_all the pictures of the other eyes, it writes v = min(v_all, floor(t_all / 9)) pictures
of the validation eyes and t = min(t_all, 9 v + 9) pictures of the others, leaving out the last scans
of the last eyes of each side. Then (t + v) // 10 = v and the cut lies between the two groups. A data
set with fewer than 9 pictures of training eyes gets no harness folder, with a note. `dataset.json`
lists, per folder, the training eyes, the validation eyes and the identifiers left out.

Pixel size: the harness resamples a set whose pixel is more than 5 % from the 9.87 um of its four tests.
`angiovue_3mm` (9.87 um) and `plex_3mm` (10.0 um) are used as they are; `triton_3mm` (9.375 um, 5.015 %
away) and the 6 mm presets are resampled by the harness. Pictures must be at least 96 px on a side.

The command does not call the harness (it is not part of the package). A test of the package checks the
folders against the rules above; the engineering judge's sets from both prototypes passed
`evaluate_simulated.py --check-only` after two things were added from outside, the wide vessels' centre
lines in `labels/thin` and a deep label, and both are part of the labels here.

### 7.4 The rules of a data set of the package, carried over

- **Format version.** `octa.dataset.FORMAT_VERSION` = 1 covers file names, columns, units, pixel values,
  the names and definitions of the labels and the layout of the tree. A change to any of them is a new
  version, and the dictionary changes with it. `run.json`, `dataset.json` and the README name it.
- **One data dictionary, checked.** `TABLES` (the columns of `scans.parquet` and `eyes.parquet`: name,
  type, unit, meaning), `PICTURES` (every kind of picture file: folder, type, what a pixel value means),
  `LABELS` (`labels.py`) and `other_files()` are the one source of `DATA_DICTIONARY.md` and
  `labels.json`. `check_dictionary(out)` refuses a data set in which a table has a column, an npz a key or
  a directory a file that the dictionary does not describe, or the reverse; the closing step then leaves
  the data set without a README and raises. That holds for the files that the run wrote; a file that
  something else put into the directory is named in a note.
- **A README computed from the run.** Every number in it is computed from the rows or from constants of
  the modules. It says what the pictures are: simulated en face OCTA pictures of healthy eyes of a model,
  which presets, how many eyes and scans, the pixel sizes, the slab rules; for every fitted number of
  the presets and label rules used the real set it was fitted on, with its licence and citation (from
  `EVIDENCE` and `POLICY_EVIDENCE`; for ROSE the words of 4.4). And what they are not: not pictures of a
  device and not of a person; no disease; one capillary model and one instrument model whose known misses
  are listed (the list of 8.6, as text of the module); labels that are exact for the model, not gradings;
  not validated by ophthalmologists or trained graders.
- **Version.** `network.package_version()` without its local part; where `network.runs_as_installed()` is
  false the README and `dataset.json` say that the version is not that of the code that ran. No address
  of a repository and no commit.
- **No path of the machine.** The command is recorded as `octa_dataset OUTPUT_DIRECTORY --eyes ...`,
  with `OUTPUT_DIRECTORY`, `NETWORKS_DIRECTORY` and `PARAMS_FILE` in place of paths, as `vessel_dataset`
  writes it.
- **What a recipient computes with is tested as written.** The formulas and lines of code of the README
  are run by a test, and the units and codes of the dictionary are read from its sentences and held
  against the files (T-DS5).
- The command reads no real picture and writes none.

`setup.py` gets the entry points `octa_dataset`, `vnv_octa_report` and `vnv_octa_fit`; the package gains no
data file (presets are code), so `PACKAGE_DATA` and `MANIFEST.in` do not change; every dependency of 1.1
is a declared requirement already.
