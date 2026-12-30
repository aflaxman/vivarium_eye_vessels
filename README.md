# Working material of the OCTA extension (an archive, not package code)

This branch holds a screened copy of the working material behind the extension of
`vivarium_eye_vessels` with capillary beds, vessel depth and a model of an OCT angiography (OCTA)
instrument, and, since 4 December 2026, behind the work on three-dimensional truth for the simulated
vessels: prototypes, specifications, measuring harnesses, protocols of experiments, logs and small
result tables. It exists so that the work can be taken up again if the machine it was done on is lost.

**It is not part of the package and is never to be merged into another branch.** It shares no history
with them. The package is developed on `claude/vivarium-simulation-modernize-ibx4a5`; what of this
material has been reviewed and tested is, or will be, package code there. The base for the capillary
beds is on that branch from commit `6acab4b` on. The port of the capillary pattern and the instrument
were on two package branches when the earlier snapshots were taken; both have since been merged into
the development branch (the instrument on 5 December 2026, the capillary beds on 6 December 2026).
The files under `package_side_branches/` are those of the second snapshot and stay as they are.

A fourth snapshot, 23 December 2026, 17:38 UTC, adds the folder `look/`: the working material of 21 to 23 December on the look of
the fine vessels, with the unfinished pieces of package work that came of it as patches (`look/README.md`).

A fifth snapshot, 24 December 2026, 10:25 UTC, adds the folder `look_2/`: the working material of 23 and 24 December on the
same question, with the package work in progress as patches against commit 87426e1 (`look_2/README.md`).

A sixth snapshot, 24 December 2026, 17:48 UTC, adds the folder `look_3/`: what was done on that question during the
day, with the package work in progress as one patch against commit 87426e1 (`look_3/README.md`).

A seventh snapshot, 24 December 2026, 23:05 UTC, adds to `look_3/` the package work that came after commit b4fcbb0,
as one patch, the trial code of the deep picture with its searches, and three readings (`look_3/README.md`).

Nothing else has
changed since the third snapshot, of which the rest of this page speaks.

Snapshot: 6 December 2026, 16:39 UTC, the time at which `octa/` was read; `three_d/` was read from 16:26 to
16:28 UTC, and the table of runs is a copy that was taken at 16:08 UTC and whose last section was written at
15:51 UTC. This is the third snapshot; the first was taken on
3 December 2026 at 22:52 UTC and is the first commit of this branch, the second on 4 December 2026 at
18:42 UTC. The copy of `octa/`
holds 12,466 files (149 MB), and `three_d/` has 3,173 files of 44 MB. The material is
unfinished work in progress: logs record hypotheses
that were later refuted, numbers that an independent check had not yet confirmed, and designs that were
set aside. Where a log and a later report differ, the later report holds. Several runs were still
at work at the snapshot; what they had written by then is left out of this copy (`LEFT_OUT.md` names the
places). The running account of
the experiments, hypotheses and decisions is kept outside this branch.

The reports, logs and reviews were written by AI agents, each of which did one stage of the work (a
builder, a designer, a judge, a verifier, a reviewer; 'a colleague' in one another's texts) for a
coordinating agent. Where such a text says 'he' or 'his' of a colleague, no person is meant. Judgements
of pictures are those of AI vision models unless a text names a person.

## What is new since the second snapshot

The folder `three_d/` is new: 3,173 files. Of the 12,466 files of `octa/`, 12,143 are files of the
second snapshot with the bytes they have there, 298 are new and 25 have changed.
No file of the second snapshot is gone.
New are:

- the 3D work (`three_d/`): the plan with its designs, the specification of the truth in depth, the
  register of seeds, the first 3D experiment, the options for a second one and the first step of that
  second experiment as its text was fixed. The first 3D experiment (`three_d/exp1/`) ran to its end; its
  fixed rule gave 'not decided' for every question, because the main network was still improving, and
  its two test eyes are spent. Its report says so in fixed words (`three_d/exp1/report/report.md`). The
  text of the first step of a second experiment is fixed by its digest
  (`three_d/exp2/step0/text_of_step_0.md`, `three_d/exp2/step0/text_of_step_0.sha256`); that step has
  not run. Of the first experiment the protocol and its first addendum are not in this copy (see 'What
  is not here'); its second addendum, the coordinator's amendments, the code and the report are;
- the run, the answer and the check of the test with few real labels and a larger network
  (`octa/eval/larger/`);
- the third version of the capillary specification as it was amended while the pattern was ported into
  the package (`octa/design/v3/`, with its later states as dated copies);
- the scripts and arguments of the work of 5 and 6 December and the table of runs as it stood at 16:08 UTC
  on 6 December (`octa/tools/wf/`), and seven more scripts that were launched without a file
  (`octa/tools/wf/from_session/`).

One document that has changed since the second snapshot is here as the second snapshot has it, because
its present form holds what this snapshot leaves out: the third instrument specification
(`staging/held_as_in_the_second_snapshot.txt`).

## What was new in the second snapshot

The second snapshot added the tests with few real labels (`octa/eval/few_dev/`, `few_rate/`,
`few_equal/`, `draws/`), the design of such a test with a larger network (`octa/eval/e35_design/`), a
bounded variant of the closing stage of the growth engine with its two checks
(`octa/macula/bounded/`), a test of whether the trees near the macula matter for training on simulated
pictures (`octa/macula/transfer_by_trees/`), the judging of the rebuilt bed of the nerve fibre layer
(`octa/round3/nfl/`), its mended form (`octa/round3/nfl2/`), a mend of the removal of parts of the
pattern that lie on no way (`octa/round3/dead/`), the two mends built together in both orders
(`octa/round3/both/`), the third versions of both specifications (`octa/design/instrument_v3/`,
`octa/design/v3/`), the checks of the experiments on the instrument's forms and on what graders mark
(`octa/forms/verify/`, `octa/forms/content/`, `octa/grader/verify/`), the scripts of 4 December, and
two package branches as diffs (`package_side_branches/`), the instrument's without the sections of six
files.

## What is here

| Folder | What it holds |
|---|---|
| `octa/design/` | The two specifications (`capillaries_spec.md`, `instrument_spec.md`, their first versions, and their third versions in `v3/` and `instrument_v3/`); the first round of prototypes (`units`, `growth`, `mesh` for the beds; `export`, `physics` for the instrument); the shared kit that the prototypes import (`kit/`, which also holds the code that makes the stand-in network); the judging of those designs |
| `octa/round2/` | Three patterns for a capillary bed (`lobules`, `sprouts`, `fitted`), the code that measured them (`judging/anatomy/code`), the common renderer (`judging/render`) and the training sets and trainings of the test with networks trained on simulated pictures alone (`judging/sets`, `judging/transfer`) |
| `octa/round3/` | The pattern that stands: `combined/proto` with `combined/design.md`; the codes and reports of its two judges (`judging/anatomy_a`, `judging/anatomy_b`); the fixed renderer of that round (`render_v1`); the bed of the nerve fibre layer rebuilt by a rule of the specification (`nfl/`) and mended (`nfl2/`); the mend of the pattern's removal (`dead/`) and both mends together (`both/`) |
| `octa/macula/` | What becomes of the thin tree vessels near the macula: a measuring harness, two designs (`dissolve`, `branches`), their judge, a study of the growth engine in a copy of the package (`engine/`, with `variants/engine_study.patch`), the independent check of that study (`engine_verify/`), a bounded variant of the studied stage (`bounded/`) and a test of what the trees mean for training (`transfer_by_trees/`) |
| `octa/eval/` | The harness of the test on real labels: `protocol.md`, `splits.json`, `code/`, its two checks (`check/`, `verify/`), logs, the records of the trainings (`runs/`, `runs_dev/`: scores per test image; none of ROSE), the tests with few real labels (`few_dev/`, `few_rate/`, `few_equal/`, `draws/`, `e35_design/`, `larger/`) and what they leave for the final comparison (`FOR_THE_FINAL_COMPARISON.md`) |
| `octa/forms/`, `octa/grader/`, `octa/continuity/`, `octa/twigs/`, `octa/rawlaw/` | Experiments on the instrument's laws on real layouts, on what graders mark, on why real capillary beds look open, on thin vessels in pictures, and on a raw OCT volume: code, written reports, logs and small result tables (for the raw volume, code and reports only) |
| `octa/pilot/` | The pilot of the test on real labels |
| `octa/coord_checks/`, `octa/proto/`, `octa/recount/`, `octa/scout/`, `octa/tools_depth_flow/`, `octa/tools_imaging/`, `octa/updates/` | Small working folders, 51 files in all: single checks and counts, two early sketches, the working scripts and report parts of two of the research tasks, and the scripts and small tables behind pictures of progress. `octa/_tmp_look.py` is an empty file |
| `octa/research/` | The written research on anatomy, depth and flow, image formation and prior work, each with its independent check (`*_verified.md`), and the scripts that measured the existing model |
| `octa/data/` | The checked inventory of the public data sets with their licences and how each was obtained (`inventory_checked.md`; the first inventory, which it corrects, is not in this copy), the record of the licence of the raw OCT volume, notes on downloads that were deleted to free disk, and the scripts that fetched and described the sets. No data |
| `octa/tools/wf/` | The scripts that organised the work, the arguments of their launches (`args/`), the scripts that were launched without a file (`from_session/`) and the table of runs (`RUNS.md`, with passages left out: see below) |
| `octa/tools/ENVIRONMENTS.txt`, `octa/tools/journal_state.py` | The versions of the three Python environments the material was run in, and the commits of the nine third-party clones that code reads from; a reader of the journals of the workflow tool |
| `three_d/scope/`, `three_d/design_t/`, `three_d/design_u/`, `three_d/judge/`, `three_d/verify/` | The plan of the 3D work: what the code of the instrument holds in depth and what it costs (`scope/`), the probes of two designs, one for the truth in depth and one for a signal volume (`design_t/`, `design_u/`), the checks of the judge of the two (`judge/`), and the scripts that fetched records for the check of the sources (`verify/code/`; nothing that was fetched) |
| `three_d/spec_truth/` | The specification of the truth in depth for the data sets of the instrument (`truth_volume_spec.md`), with one of its two scopes, the working files of its three designs, its attacks and the checks of its fix; the three designs themselves, its draft and the earlier forms of its text are not in this copy (see below) |
| `three_d/seeds/` | The register of every seed that was used or reserved (`seeds_register.md`), with the scripts and the working lists that made it |
| `three_d/exp1/` | The first 3D experiment: the second addendum of its protocol and the work on it, with the counts, probes and attack scripts that were made for the protocol itself (`protocol/`; the protocol and its first addendum are not in this copy), the amendments and the disclosures of the coordinator with their earlier states (`COORDINATOR.md`, `DISCLOSURES.md`), the code of the truth, of the maker of the volumes and of the harness with their tests (`truth/`, `volumes/`, `harness/`), records of its gate (`gate/`), the follow-up that brought the addenda into the code (`followup/`), of the runs the log of the queue, the record `trained_out.json` and the log of each run (`harness/runs/`), the reading of its scores as it was fixed before any test eye was read (`reading/`), and its report (`report/`) |
| `three_d/exp2_options/` | The options for a second 3D experiment that were put before the owner of the project, with the designs and reviews behind them |
| `three_d/exp2/step0/` | The first step of the second experiment as its text was fixed (`text_of_step_0.md`, `text_of_step_0.sha256`), with the drafts, attacks, rulings and checks that led to it. That step has not run |
| `three_d/exp3d2/` | The second 3D experiment as it is run since 29 December 2026: its text and its code, fixed by digest before any training (`protocol/protocol.md`, `protocol/fixed.json`), the package that grows its eyes as a patch against commit `14d49103` (`pkg/`), the records and weights of its networks, the thresholds and the one reading of 30 December 2026 (`RESULT.md`). It takes the place of the plan in `exp2/`. The volumes and the networks of the eyes are not here; the code makes them again |
| `package_side_branches/` | Two package branches as they were at the earlier snapshots, as diffs with their commit lists; both have since been merged into the development branch, and these files are those of the second snapshot. `capillary-port_d25b139_on_3cbe420.diff`: the port of the capillary pattern into the package up to its checkpoint, against commit `3cbe420` of the development branch, where that branch starts. `octa-instrument_86affe8_on_19c8f28.diff`: the core of the instrument as it was at the first snapshot, against commit `19c8f28` of the development branch, where that branch left it. `octa-instrument_78feeba_on_19c8f28_without_six_files.diff`: the instrument with motion and the data set command as it was at the second snapshot, against the same commit, without the sections of six files, which `LEFT_OUT.md` names; `octa-instrument_78feeba_on_19c8f28.log.txt` is its commit list. Apply a diff with `git apply` to a checkout of its commit; for the first two that gives the files of the branch, not a merge, and for the third the files of the branch but for those six (three modules and their tests), so its code does not run as it is. The diffs of the instrument hold the code, the tests and three of the five documents that the branch changes; its changes to `CLAUDE.md` and `docs/validation.md` are not in this copy |
| `staging/` | The scripts that made this copy and the lists they were given; what they replaced, cut, mended, held and took over from the earlier snapshots, by file; the folders that were not entered; the searches for numbers under the notice named below (`staging/scans/`) |
| `MANIFEST.tsv`, `MANIFEST_three_d.tsv`, `LEFT_OUT.md`, `LEFT_OUT_BY_CONTENT.tsv`, `LEFT_OUT_BY_CONTENT_three_d.tsv` | Every file of `octa/` and of `three_d/` in this copy with its size and SHA-256; what was left out, by reason; every file that a rule on names or contents left out |

## Where to start

- The specifications: `octa/design/v3/capillaries_spec_v3.md` and
  `octa/design/instrument_v3/instrument_spec_v3.md` are the third versions; the second
  (`octa/design/capillaries_spec.md`, `octa/design/instrument_spec.md`) and the first stand beside them.
  What of them is built is package code on the development branch, with its own documents.
- The pattern that stands: `octa/round3/combined/proto/README.txt` and `octa/round3/combined/design.md`.
- Pictures: `octa/round3/render_v1/README.md`.
- The test on real labels: `octa/eval/code/README.md` and `octa/eval/protocol.md`; what the tests with few
  labels leave for it: `octa/eval/FOR_THE_FINAL_COMPARISON.md`.
- The 3D work: the report of the first experiment (`three_d/exp1/report/report.md`), the coordinator's
  amendments and disclosures to it (`three_d/exp1/COORDINATOR.md`, `three_d/exp1/DISCLOSURES.md`), the
  specification of the truth in depth (`three_d/spec_truth/truth_volume_spec.md`), the fixed text of the
  first step of a second experiment (`three_d/exp2/step0/text_of_step_0.md`) and the register of seeds
  (`three_d/seeds/seeds_register.md`).
- How the work was run: `octa/tools/wf/RUNS.md`.

## To run something

The prototypes run on the growth engine of the package as it was at commit `c632059` of this
repository, with `PYTHONPATH=<checkout of c632059>/src:octa/design/kit` and the folder of the prototype.
They cache each grown eye in a folder `cache/` beside themselves. For the same eye and field a prototype
of a bed writes the same node table, segment table and layer file, byte for byte, on the same versions
of the numerical libraries; the description file beside them holds timings and differs. So the networks
and pictures that are not in this copy can be built again.

Paths of the machine the work was done on stand in many files as they were when the code ran, in most
of the wrapper scripts (`py.sh`, `run.sh`, `env.sh`) among them. A long path that ends in `/scratchpad`
is the folder that held `octa/` and `three_d/`. Under it `wt/engine_pin` is a checkout of commit
`c632059` and `wt/cap_wp2` one of commit `8301fc8`; other folders under `wt/` are checkouts of package
branches; `/home/user/vivarium_eye_vessels` is a checkout of the development branch and
`/opt/vev/bin/python` the Python of the package's environment. To run a script, put `octa/` and a
checkout of the engine under one folder and replace the old prefix by it in the wrapper.
`OCTA_EVAL_ROOT` moves the harness of the test (`octa/eval/code/paths.py`).

The code of the first 3D experiment reads the instrument from a copy of its source that the experiment
froze, a cache of volumes and the records of its runs; the copy of the source and the cache are not in this
copy, and of the records of its runs only the log of the queue, `trained_out.json` and the log of each run
are, so the code does not run as it is. The description of the maker of its volumes is not in this copy
either (see below). The instrument is package code on the development branch.

A run that a reviewer made on 3 December 2026 from a clean copy of `octa/round3/combined/proto`,
`octa/design/kit` and the engine at `c632059`, with the three folders on the import path:
`import assemble as A; A.make(6001, (0.0, 0.0), 3.0, 0.4, prefix=".../eye6001_3mm_fovea")` took about 20
seconds on one core and wrote the network of the 3 mm field of eye 6001 with these SHA-256 values:

    eye6001_3mm_fovea_nodes.parquet     5cca4b5a0a1a404b5cde40b3b099e1d5647dedf6d9fceaac446e319e2d5541b7
    eye6001_3mm_fovea_segments.parquet  44c94cb33f49f0f1dbefa004ffa15d58208e31a821c5fb385c64a490287f6af6
    eye6001_3mm_fovea_layers.npz        1928f99ec503ea2be7a81191a62db98e29a837124d0b977766e2ac5f862be966

The environments are in `octa/tools/ENVIRONMENTS.txt`: the package's own for prototypes, renderers and
judges; one with PyTorch for the trainings; one with h5py for the raw volume. The data sets go where
`octa/eval/code/paths.py` and `octa/data/inventory_checked.md` say; ROSE, which comes from its authors
on request, goes under a folder `restricted/` that is never copied anywhere public.

## What a reader will miss, and how the files are named

- Documents name pictures and tables that are not in this copy (see below why). The code beside a
  document makes them again; tables measured on real pictures need the data sets for that.
- Many folders are copies that a judge or a checker worked on: `**/build/*/proto`, `**/protos/*` and
  `octa/pilot/code/proto` are copies of prototypes; `octa/eval/verify/shadow*` and
  `octa/eval/check/out/shadow_root` are trees of the harness; `octa/pilot/code/package_c632059/src`,
  `octa/macula/engine/src` and `octa/macula/engine_verify/src` are the Python code of the package at
  commit `c632059`, the last two with a patch of the engine study applied. `octa/round3/render_v1`,
  `octa/macula/bed_proto_snapshot` and `octa/round3/combined/v1` are states that documents refer to as
  fixed. Under `three_d/exp1/followup/` the folders named `planted` hold copies of the experiment's code
  with one fault planted in each, by which a reader's checks were tried.
- `NOTE_FROM_THE_COORDINATOR_hhmm.md` is a note that was passed to a running stage at that time (UTC);
  `log.md` is the running log of whoever did the work in a folder; `*_answer.md` and `report.md` are what
  a stage delivered; `*_result_from_journal.json` is what a stage returned to the workflow tool.
- Experiments carry numbers in the notes and in `RUNS.md`: E14 the base for the capillary beds (package
  code), E15 `octa/continuity/`, E16 `octa/round2/judging/render/update/`, E17 `octa/twigs/`, E18 the
  core of the instrument model (package code), E19 `octa/round2/judging/transfer/`, E20 `octa/round3/`,
  E21 `octa/macula/`, E22 `octa/rawlaw/`, E23 `octa/forms/`, E24 `octa/grader/`, E25 `octa/round3/nfl/`,
  E26 `octa/design/v3/`, E27 `octa/eval/few_dev/` (E27b `few_rate/`, E27c `few_equal/`, E27d `draws/`),
  E28 `octa/macula/bounded/`, E29 the port of the capillary pattern (package code;
  `package_side_branches/`), E31 `octa/design/instrument_v3/`, E32 `octa/round3/nfl2/`, E33
  `octa/macula/transfer_by_trees/`, E34 the second stage of the instrument (package code;
  `package_side_branches/`, in part), E35 `octa/eval/e35_design/` and `octa/eval/larger/`, E36 `octa/round3/dead/`, E37
  `octa/round3/both/`, E39 the first 3D experiment (`three_d/exp1/`; 'experiment 3D-1' in its texts).
  Numbers such as E3 inside a specification are that document's own.

## What is not here, and why

Only code, written documents, logs and small tables were copied. Of the tables, those are here that
the first review had read (see below), those whose name says they are a summary, a result or a
parameter and which hold no long list, and those that a review named as needed
(`staging/extra_allow.txt`, `staging/three_d_allow.txt`): parameters, the keys and ratings of blind
panels, the arguments of the launches, one record of scores per test image and training, and the logs
of the trainings of the first 3D experiment. Left out on purpose:

- **Every picture, array, network and trained network.** Many sheets place real pictures beside
  simulated ones, and no file that holds pixels of a real picture may be passed on from here.
- **Every data set.** Each is obtained from its source under its own terms; `octa/data/` says where.
- **Everything of the ROSE and ROSE-O data sets but numbers.** They are released on request for academic
  research use only (Ma et al. 2021; Hao et al. 2022; doi:10.5281/zenodo.12775880). No image or label of
  them, and no file that holds their pixels or the lines of their labels in any form, is in this copy.
  Numbers measured on them (statistics, fitted parameters, scores of tests) appear in logs, reports and
  tables; whoever uses such a number cites the data set. Networks trained or fine-tuned on ROSE are not
  distributed. Tables whose name or path holds the name of that data set were left out as well, although
  they hold numbers only, and so were seven files found to hold one number per picture of ROSE (six in
  the first snapshot, one table more in the second); five rows of one more table, which gave numbers of
  single pictures of ROSE, were cut from it (`octa/continuity/verify/out/repro_table.md`), and in the
  second snapshot numbers of single pictures of ROSE-1 that stood in the text of 19 documents
  were taken out and marked, and so were the names of two single pictures that stood in three of
  those documents beside what each of them does to a result. The range that a mean over the validation pictures
  of ROSE-1 takes when one picture is left out was taken out of 11 files of the tests with few labels
  and of the test of the trees, and marked: with the mean it gives the value of a single picture. Six
  tables that hold statistics of ROSE-1 under a general name are not here either,
  nor are the logs of four of them and the one that was also written out as a document
  (`LEFT_OUT.md`). So the records of scores per image of the tests on ROSE are not here; numbers
  of ROSE that are sums over the set (statistics, fitted numbers, the scores of a whole test) stand in
  reports, logs and some tables.
- **Everything derived from the raw OCT volume of Jie et al. 2026 but numbers** (figshare,
  doi:10.6084/m9.figshare.30334420.v1; method: bioRxiv, doi:10.64898/2026.09.30.755749). The reports of
  the experiment on it (`octa/rawlaw/`) are here: they give
  numbers measured on the volume, in prose and small tables, with its citation. No picture, array or
  output file computed from it is, and one report gives a series of values by depth as ranges only. The
  folder of the 3D work in which the forms of depth were measured on that volume is left out whole.
  Numbers of that measurement are quoted, with the citation, in texts of `three_d/exp1/` (the
  coordinator's amendments, the second addendum, the report), in two launch scripts under
  `octa/tools/wf/from_session/` and in the part of the table of runs that was written since the second
  snapshot. After the checks of this snapshot a series of four values by depth in the coordinator's
  amendments was replaced by its range and the citation was added there, and three files that quote a
  number of that volume without its citation were left out.
  Until 3 December 2026 several working files called the volume "MIT licensed"; that is the licence of
  the authors' code, and the record of the volume was then read as stating no licence. The files were
  corrected and say so. On 5 December 2026 the registry entry of the record was found to name the MIT
  License, while one interface of its host gives none (`octa/tools/wf/RUNS.md` has the detail). The rule
  of this copy stands as it was.
- **Numbers of three device presets, where a file is new or has changed.** Files of this archive hold
  numbers of three device presets of the instrument (`angiovue_3mm`, `triton_3mm`, `triton_6mm`) which
  rest on data sets with non-commercial terms; in the package these presets carry a notice of their own,
  which stands in `src/vivarium_eye_vessels/octa/presets_noncommercial_notice.txt` on the development
  branch, and that notice holds for those numbers here as well. The files of the earlier snapshots that
  hold such numbers stay as they are. A file that is new or has changed since the second snapshot and
  writes such a number out as a preset's is left out of this one: 14 files of `octa/` and
  106 of `three_d/` (92 when the copy was staged and 14 after its checks), the protocol of the first 3D experiment, its first addendum and the
  description of the maker of its volumes among them; the working parts of that addendum are left out
  as one folder, also those in which the searches found no such number (`LEFT_OUT.md` says which and
  how they were found; `staging/extra_deny.txt` and `staging/three_d_deny.txt` name those of the staging,
  `staging/left_out_after_the_checks_of_the_third_snapshot.tsv` the others). In the new forms of the
  capillary specification one row of a table was taken out and marked instead, and so were words of the
  notice where files of `three_d/` and two scripts of `octa/tools/wf/` repeat them
  (`staging/mended_when_staged.tsv`, `staging/mended_after_the_checks_of_the_third_snapshot.tsv`); after the
  checks one such number was also taken out of one line of the table of runs. The searches read lines; a number that stands far from the name of
  its preset and of its field, or in other words than those of the code, is not found by them.
- **Of the 3D work**, beside what the rules above leave out: the closed and kept folders of the first
  experiment, the copy of the instrument's source that it froze, its caches of volumes, its trial runs,
  what its networks answered on the threshold and test eyes, and of the folder of its runs everything
  but the log of the queue, the record `trained_out.json` and the log of each run; the build
  of the first step of the second experiment, every folder named `sealed`, and whatever was written into
  that step's folder after its text was fixed; the work on the literature log, which is a private
  document, and the pages that were fetched for it and for the check of the sources; and two files of
  results that a run returned, which hold what searches of the literature found. These folders were not
  entered: nothing in them was listed, opened or counted (`staging/three_d_NOT_ENTERED.tsv`). After the
  checks of this snapshot 72 more files of the 3D work were left out for what a check left for the
  owner or the coordinator of the project to decide (the last point of this list).
- **Names of scan folders and codes of subjects of real data sets, and addresses of persons.** They are
  replaced by `<name of a scan removed>`, by a running number where a short hash of such a name stood, and
  by `<address removed>`. The numbers by which the public sets themselves count their images, subjects and
  regions (the image numbers of OCTA-500, Giarratano, DRAC and ROSE-1, the numbered subjects of OCTAGON and
  others) stand as they are.
- **Notes written for the owner of the project, and judgements of what other people posted.** Texts
  that were written for the owner about the work itself are in the copy all the same: the page for the owner
  of the report of the first 3D experiment (`three_d/exp1/report/summary_for_the_owner.md`) and the options
  for a second one (`three_d/exp2_options/memo/options_for_the_owner.md`); the questions that the plan of the
  3D work put to the owner are taken out of it and marked (`three_d/spec_truth/inputs/plan_of_the_judge.md`).
  Of what is left out: two
  passages are cut from one document (`octa/data/inventory_checked.md`) and marked there. After the last
  check of the first snapshot a column and a row of that document's table and one more paragraph of it
  were taken out (the paragraph is marked), and single sentences and questions of these kinds were taken
  out of further documents, the two specifications among them (a question that went whole and one line of
  a list of risks left the same mark); `staging/mended_in_the_first_snapshot.tsv` names every file of
  `octa/` that was mended then and took its mended bytes from the first snapshot, and why. In the second
  snapshot the same kinds
  were taken out by pattern (`staging/mended_in_the_second_snapshot.tsv`): in the documents of the third
  instrument specification every paragraph, bullet or row of a table that speaks of a question which is
  the owner's to decide carries the mark of a cut passage, and so do five sentences of the table of runs.
  The scripts and lists that made these mends quote what they took out and are not published. Where a
  text said he, his or her of an author of a paper or of the person who labelled a data set, the name,
  'the rater' or they now stands. Checksums that logs and lists of the material record are those of the
  files as they were; a file that a list of mends names no longer has them.
- **Passages of the table of runs.** In `octa/tools/wf/RUNS.md` passages
  on a matter that is no part of this work are left out; one line stands in the place of each, and three
  headings are shorter. In the part of the table that was written since the second snapshot, passages on
  private questions of the owner are left out: 16 passages, each replaced by one line, and one heading
  is shorter; 3 more passages, which gave numbers under the notice named above, carry a mark of
  their own (`staging/runs_md_cuts.tsv` gives the counts). After the checks of this snapshot 14 passages
  that tell of a deck of slides made for the owner, which is no part of this copy, were left out as well,
  each replaced by one line; 6 headings are shorter for it; and words of the owner that were quoted from
  exchanges are worded anew there. Identifiers of a private document, of an
  artifact of the owner, of requests and of scheduled tasks of the session are replaced there by a mark,
  and the name of a model by the words 'the model'.
- **Names of models.** A line that scripts of `octa/tools/wf/` quote for the end of a commit message was
  replaced by a mark, because it names a model; the lists of mends name the scripts.
- **Texts of articles, downloaded pages, texts of licences, and code of other projects.**
- **What the checks of the second snapshot left for the owner of the project to decide.** It is not in this
  copy unless the first snapshot holds it in the same form: the tables and the ranges named above, the
  sections of six files of the instrument's diff, and the list of the places where the table of runs was
  cut. `LEFT_OUT.md` names each.
- **What the checks of the third snapshot left for the owner or the coordinator of the project to decide.**
  It is not in this copy unless an earlier snapshot holds it in the same form: the account of a deck of
  slides that was made for the owner; passages on the notice of three device presets, with the designs and
  the earlier forms of the specification of the truth in depth that hold them; small series by depth sample of volumes that were simulated with such a preset; a
  number of a check whose record the coordinator has closed, with the note that quotes it; two texts of the
  options for a second 3D experiment that were held back from the owner; the printed scores of the first 3D
  experiment and three more files at the top of its folder; and three files that quote a number of the raw
  OCT volume without its citation. `LEFT_OUT.md` names each, and `staging/left_out_after_the_checks_of_the_third_snapshot.tsv`
  names the files.

`LEFT_OUT.md` gives the counts. The copy was made by a script with an allow-list (`staging/stage.py`):
by kind of file, with a deny-list of folders and names, checks of the contents for anything that could
hold data in the form of text, a gate for secrets and identifiers, and the replacements named above.

For the first snapshot a first copy was read by independent reviewers for data derived from real
pictures, for third-party text and code, for secrets and personal details, and for completeness. The
files they named for what they held were left out; twelve code files that only named scan folders are in
the copy with those names replaced; and the rules were made stricter by what the reviewers found. A file
whose bytes are those the reviewers read is kept as reviewed; what was new or had changed since had to
pass the stricter rules. A further independent check, with two lenses, then scanned all of that copy and
read a part of it, and further checks of the changes followed. What they named was taken out or mended.
One remark in `octa/data/inventory_checked.md`, which states this project's own rule for the raw volume,
was named by a check and left as it is on purpose.

The second snapshot was staged by the same script with the same lists, which were extended, and was
checked before it was pushed by two independent checks, one for data derived from real pictures and one
for persons, secrets, third-party text and the passages left out of the table of runs; a third check
read what was changed after them. What they named was taken out or mended, and what they left for the
owner of the project to decide is not in the copy unless the first snapshot holds it in the same form.

The third snapshot was staged by the same script, which was given five options more so that a second
folder can be staged of which whole places are closed (`staging/stage.py` says which), with the lists
of the second snapshot, extended (`staging/extra_deny.txt`, `staging/extra_allow.txt`), and with lists
of its own for `three_d/` (`staging/three_d_only.txt`, `staging/three_d_prune_paths.txt`,
`staging/prune_names.txt`, `staging/three_d_deny.txt`, `staging/three_d_allow.txt`,
`staging/three_d_add_paths.txt`, `staging/three_d_not_newer.txt`). Then `staging/after_stage.py` gave
every file of `octa/` that has not changed since the second snapshot the bytes it has there
(163 of them are files that an earlier round had mended:
`staging/carried_over_from_the_earlier_snapshots.txt`), mended 37 of the files that are new or
have changed by the patterns of the earlier rounds and of this one (`staging/mended_when_staged.tsv` names
the 31 of them that are still in the copy),
and gave the document named above the form it has in the second snapshot. The table of runs was cut
before the staging: its first part is the file of the second snapshot, byte for byte, and what was
written since was cut by a script. Things that the scripts were given are not published: identifiers,
names and words that must not occur, the names of scans, which were read from the folders of the data,
the lists of the files of the earlier copies with their checksums, the patterns of the mends, a part of
each deny list that names files which are no part of this work, and the script that cut the table of
runs. Whoever staged this snapshot read the table of runs in part and searched the rest of it, searched
the new and changed files by pattern, and read no new document in full.

The third snapshot was checked before it was pushed by two independent checks: one for data derived from
real pictures and for numbers under terms, one for persons, secrets, third-party text, the passages left out
of the table of runs and this copy's own account. The first looked at every file by its first bytes, searched the new and changed
files by pattern and read the places that the searches found; the second read the part of the table of
runs that was written since the second snapshot line by line, searched the whole copy by pattern and read
the new documents of `three_d/` only where a search pointed. What they named was taken out or mended
(`staging/left_out_after_the_checks_of_the_third_snapshot.tsv`,
`staging/mended_after_the_checks_of_the_third_snapshot.tsv`), and what they left for the
owner or the coordinator of the project to decide is not in the copy unless an earlier snapshot holds it in
the same form. A last look then held the mended copy against the copy that the two checks had read, file by
file, read every change and repeated the searches; the nine files and the one passage that it named were
taken out as well. A check of that last step then named one more clause, in the table of runs, and one more
small record, and a check after it three more sentences of the table of runs and two scripts of the first 3D
experiment; all were taken out too. Each of these readers found a leftover that the readers before had
passed, so more of the same kinds may stand where no search points. Nobody has read every new file of this
snapshot in full.

## References for the data named above

- Ma Y, Hao H, Xie J, Fu H, Zhang J, Yang J, Wang Z, Liu J, Zheng Y, Zhao Y. 2021. ROSE: a retinal
  OCT-angiography vessel segmentation dataset and new model. IEEE Trans Med Imaging 40:928-39.
  doi:10.1109/TMI.2020.3042802. The data set: doi:10.5281/zenodo.12775880.
- Hao J, Shen T, Zhu X, Liu Y, Behera A, Zhang D, Chen B, Liu J, Zhang J, Zhao Y. 2022. Retinal
  structure detection in OCTA image via voting-based multitask learning. IEEE Trans Med Imaging
  41:3969-80. doi:10.1109/TMI.2022.3202183.
- Jie T, Ruiz Lopera S, Bouma BE, Uribe-Patarroyo N. OCTA mini-dataset: phase-unstable fovea.
  figshare, 2026. doi:10.6084/m9.figshare.30334420.v1.
- The other data sets are listed with their host records in `octa/data/inventory_checked.md` and with
  their citations in `octa/data/_scripts/build_sources.py`.
