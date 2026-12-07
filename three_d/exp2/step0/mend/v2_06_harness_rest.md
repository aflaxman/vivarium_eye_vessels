`nets.py` and `data.py` read their places from a module called `places`. The step's scripts put
the changed copy `places_step0.py` under that name in memory; no file of the step is named
`places.py` *(proposal: a way to keep both files to the byte under rule 8)*. Of the byte copies
only these two import `places`.

Changed copies in `harness/` of the step's folder, each under a new name, each with a diff
against its original and the reason of every changed line in `harness/CHANGES.md`:

| original, SHA-256 | new name | may change | may not change |
|---|---|---|---|
| `places.py`, `@@SHA_places@@` | `places_step0.py` | the folders, which are fixed in the file: the two variables of the environment from which the original took its cache and its runs go out, so that a variable left in a shell cannot point the step at the closed cache of 3D-1; the three lists of eyes (section 3); one arm, R, with the number 0 and the family `random`; the 136 volumes (section 4); the closed places; the roles (below); the bounds on the disk (section 10); the guard does not start where no file is named for its list of opened files; everything that belongs to 3D-1's protocol alone goes out (its test eyes, tube fields, its file for the cache, its reading), but for four names that the byte copies read, which stay as names without content: `EYES_TEST = ()` (no test eye exists), `ARMS_2D = ()`, `is_a_job_of_the_queue()` (always false) and `MODELS_2D` (a path that the guard refuses) | the grid (16 samples of 12.5 um, 304 A-scans, pitch 3,000 / 304 um); the thresholds 0.05 to 0.95 in steps of 0.05 and the tie of 0.002; the form of the maker's digest; the names that the byte copies `nets.py` and `data.py` read of it; that every file which Python itself opens is noted (section 13, point 12) and that a refused path raises an error |
| `train.py`, `@@SHA_train@@` | `train_step0.py` | the names under which it finds places, loader and network; one option that keeps the weights after every N-th step (6.3): N is 1,000 in the two runs and 100 in the rehearsal, and nothing else of the option differs; the record: the digest of this text in the place of 3D-1's protocol and addenda, the niceness, the two thread variables and the peak memory of the process, and for the final weights and for every kept file the digest of the weights (6.4) with the SHA-256 of the file beside it | the seeds and their order (`set_seed` before the network is built); the generator of windows `[arm number, seed, steps]`; the draws of a window and their order; the changes of the values; the three losses and their weights 1, 0.5, 0.5; AdamW with weight decay 0.0001 and top rate 0.002; the schedule (5 % warm-up in a line, then a cosine down to 1 %); window 16 x 64 x 64 and batch 2; the log every 50 steps; the 64 fixed windows with the generator `[arm number, 99]`, and the function that computes their loss (`fixed_windows_loss`), which a look calls as it is; two threads |
| `evaluate.py`, `@@SHA_evaluate@@` | `looks_step0.py` | thresholds are set on the twelve random scans of the two threshold eyes; the weights are read from a kept file; development volumes are scored in the place of test volumes; a scorer is handed the two lumen marks of a volume and nothing else (no tail label, no answer on the kind, no projected answer); every score and every mark of a development volume is written into `sealed/` and nowhere else (6.5), and nothing of the threshold search is written at all; the path `test` of the original, its sealed part and its numbers for real volumes go out | `predict` (a whole volume in one pass, standardised with its own mean and standard deviation); `choose` (within 0.002 of the best the cut nearest 0.5, of two equally near the higher); a voxel is marked at or above its cut; every score is computed by `scores.py` as it is |
| `make_cache.py`, `@@SHA_make_cache@@` | `make_cache_step0.py` | the list of volumes; where the networks lie; no pictures and no tube fields are made; 3D-1's condition for the whole cache gives way to "the 22 eyes stand, each grown twice with the same digests"; the list of digests names this text; the mark of 9.4 is written before the first volume | a volume is written by `volumes.save` and by nothing else; the truth is written with `lumen` as half floats; the columns of the index; the maker's digest in every row; a file that the index holds with its digest and the maker's digest is not made again |

**The roles of the step.** The guard of 3D-1 knew four roles and refused a training nothing but
a file of a test eye. The step has no test eye, so its roles are made anew *(proposal)*:

| role | which processes | what it may open, beside its code and what it writes itself |
|---|---|---|
| `make` | growing; the cache; the checks; the counts; `stops_step0.py` | the grower, to read; `frozen/`; the networks; `cache/` |
| `train` | the two runs and the three runs of the rehearsal | the index of the cache; the 96 training volumes and the truth of the 16 training fields; no file of a threshold or development eye |
| `look` | `looks_step0.py` and the second scorer | the kept weights; the index of the cache; the 96 training volumes and their truth, for the loss on the fixed windows; the 12 random volumes of the threshold eyes and the 16 held volumes of the development eyes, with the truth of these six fields; the networks of the development eyes, where the second scorer makes "the scan could show" itself; `sealed/`, to write scores and marks and, for the second scorer, to read the marks; never a held volume of a threshold eye |
| `moves` | `moves_step0.py`, the one program that forms the differences | `sealed/`, to read; `looks.json` of the two runs and of the rehearsal, for the digests of the sealed files |
| `gate` | the gate and `result_step0.py` | every file of the step's folder but `sealed/`, to read; the originals and the texts of this section, to take their digests; the register, to read; it writes into `gate/` and `result/` alone |

Every role is refused the closed places and every path of the closed range (11.1, point 3). No
role but `look` and `moves` may open a path under `sealed/`.

Not copied, and not to be copied: `rules.py` and `rules_against_the_scorers.py` (rule 2);
`tube_fields.py` and `tube_lengths.py` (no tube field); `run_queue.py`, `gate.py`, `freeze.py`,
`print_scores.py`, `progress.py` and the two programs that read 3D-1's scores (they are 3D-1's
queue and reading). What the queue of 3D-1 set for each of its jobs, the runner of 11.1 sets for
every process of the step.

### 2.4 The two Pythons, and where a process finds its code

- `/opt/vev/bin/python -B` runs the grower, the maker, the truth, the checks, the counts and the
  second scorer. The Python that holds PyTorch is `S/octa/eval/venv/bin/python -B`, as in 3D-1
  (its protocol, "Places"). The records of 3D-1 name PyTorch 2.15.0+cpu. It runs the trainings,
  the rehearsal and the looks. That Python is run, with the libraries of its own folder
  `S/octa/eval/venv`, without which it cannot start. Nothing else under `S/octa/eval` is
  opened (ruling 14): the guard of `places_step0.py` refuses every other path under
  `S/octa`. The 2D network of the 2D harness is not loaded; arm R is a 3D network.
- A process finds its code on the path that the runner sets (11.1, point 2), and nowhere else:
  `harness/` of the step's folder, then `frozen/harness`, and for a process of the instrument's
  Python also `frozen/volumes` and `frozen/src_octa/src`. For growing, `src` of the grower
  stands in the place of `frozen/src_octa/src`. **No folder under `S/three_d/exp1` is ever on
  the path of a process**, and no process of the step writes there: the list of the processes
  that load PyTorch goes to the step's own folder. A digest cannot tell a copy from its
  original; the place can.
- Every process writes into its record the file from which each of these modules was loaded, as
  far as it loaded them: `vivarium_eye_vessels`, `volumes`, `checks`, `joined`, `field_truth`,
  `tubes`, `nets`, `data`, `scores`, `scores_second` and `places`. It stops if
  `vivarium_eye_vessels` does not lie under the grower (for growing) or under
  `frozen/src_octa/src` (for everything else), if another of them does not lie under `frozen/`,
  or if `places` is not `places_step0.py`. With a folder of 3D-1 on the path the original
  `places.py` would be loaded, and `nets.py` would then write a line into a log of 3D-1.
- Every process writes the versions of Python, NumPy, SciPy, pandas, pyarrow and, where loaded,
  PyTorch into its record.

### 2.5 The texts that this text quotes or leans on

The fixed texts of 3D-1:
`protocol.md` `@@SHA_PROTOCOL@@`,
`addendum_1.md` `@@SHA_ADDENDUM_1@@`,
`addendum_2.md` `@@SHA_ADDENDUM_2@@`.
They are read where they lie and not copied. The step takes from them: the grid (2.2); the
class, "the scan could show", "under another vessel" and the scores L and U (3.1 to 3.6); the
network, its training and its thresholds (4.2; addendum 2, 1.2 and 1.6); the two families
(addendum 1, E.2); and the checks C1 to C4 (addendum 1, B.6; addendum 2, 6.1, 6.4 to 6.6 and
8.5).

Other files are held by digest as well, as they stood when this text was written. They too are
read where they lie:

| file | SHA-256 | what it is here |
|---|---|---|
| `S/three_d/exp2_options/memo/judgement.md` | `@@SHA_JUDGEMENT@@` | the judged design (its section 3) |
| `S/for_the_owner/options_for_a_second_3d_test.md` | `@@SHA_PAGE@@` | the page that went to the owner; `S/three_d/exp2_options/memo/options_for_the_owner.md` has the same bytes |
| `S/three_d/exp2/step0/RULINGS_OF_THE_COORDINATOR_0959.md` | `@@SHA_RULINGS@@` | the rulings (0.4) |
| `tests/reference/params.json` of the grower | `@@SHA_REF_PARAMS@@` | the 164 parameters of the beds with which the package rebuilds the prototype's networks (3.3) |
| `tests/reference/layer_params.json` of the grower | `@@SHA_REF_LAYERS@@` | the 77 parameters of the layers that go with them |
| `S/three_d/seeds/register_work/search_range.sh` | `@@SHA_SEARCH@@` | the register's own search; the gate takes its pattern (11.2, point 12) |

The gate takes these digests again. Another digest of the design, of the page, of the rulings
or of the two files of parameters stops the step (7.4): section 12 leans on the design as it
stood ("both forms and their lengths were named before this step"), and a later change of such a
file would not be noticed otherwise. Another digest of the search script stops nothing: the gate
says so and searches with the pattern as it stood, which is written out in the gate.
