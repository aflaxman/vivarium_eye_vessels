# Working material of the OCTA extension (an archive, not package code)

This branch holds a screened copy of the working material behind the extension of
`vivarium_eye_vessels` with capillary beds, vessel depth and a model of an OCT angiography (OCTA)
instrument: prototypes, specifications, measuring harnesses, logs and small result tables. It exists so
that the work can be taken up again if the machine it was done on is lost.

**It is not part of the package and is never to be merged into another branch.** It shares no history
with them. The package is developed on `claude/vivarium-simulation-modernize-ibx4a5`; what of this
material has been reviewed and tested is, or will be, package code there. The base for the capillary
beds is: it is on that branch from commit `6acab4b` on. The port of the capillary pattern and the
instrument are on two package branches that were not merged at the snapshot (`package_side_branches/`).

Snapshot: 4 December 2026, 18:42 UTC. This is the second snapshot; the first was taken on
3 December 2026 at 22:52 UTC and is the first commit of this branch. The copy of `octa/`
holds 12,168 files (138 MB). The material is unfinished work in progress: logs record hypotheses
that were later refuted, numbers that an independent check had not yet confirmed, and designs that were
set aside. Where a log and a later report differ, the later report holds. Several experiments were still
running at the snapshot, and their folders hold what they had written by then. The running account of
the experiments, hypotheses and decisions is kept outside this branch.

The reports, logs and reviews were written by AI agents, each of which did one stage of the work (a
builder, a designer, a judge, a verifier, a reviewer; 'a colleague' in one another's texts) for a
coordinating agent. Where such a text says 'he' or 'his' of a colleague, no person is meant. Judgements
of pictures are those of AI vision models unless a text names a person.

## What is new since the first snapshot

Of the 12,168 files of `octa/`, 7,947 are files of the first snapshot with the bytes they have
there, 4,161 are new and 60 have changed.
One file of the first snapshot is no longer here: a table of results of the experiment on what
graders mark, which has grown beyond the size that the rules let in.
New are:

- the tests with few real labels (`octa/eval/few_dev/`, `few_rate/`, `few_equal/`, `draws/`), the design
  of such a test with a larger network (`octa/eval/e35_design/`) and the first files of its preparation
  (`octa/eval/larger/`);
- a bounded variant of the closing stage of the growth engine, with its two checks (`octa/macula/bounded/`),
  and a test of whether the trees near the macula matter for training on simulated pictures
  (`octa/macula/transfer_by_trees/`);
- the judging of the rebuilt bed of the nerve fibre layer (`octa/round3/nfl/`), its mended form
  (`octa/round3/nfl2/`), a mend of the removal of parts of the pattern that lie on no way
  (`octa/round3/dead/`), and the two mends built together in both orders, judged and checked
  (`octa/round3/both/`);
- the third version of the instrument specification with its work (`octa/design/instrument_v3/`), and the
  third version of the capillary specification as it was amended while the pattern was ported
  (`octa/design/v3/`, with its earlier states as dated copies);
- the checks of the experiments on the instrument's forms and on what graders mark (`octa/forms/verify/`,
  `octa/forms/content/`, `octa/grader/verify/`);
- the scripts and arguments of the work of 4 December and the table of runs up to the snapshot
  (`octa/tools/wf/`);
- two package branches as diffs (`package_side_branches/`), the instrument's without the sections of
  six files.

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
| `octa/data/` | The checked inventory of the public data sets with their licences and how each was obtained (`inventory_checked.md`; the first inventory, which it corrects, is not in this copy), the record of the licence of the raw OCT volume, and the scripts that fetched and described the sets. No data |
| `octa/tools/wf/` | The scripts that organised the work, the arguments of their launches (`args/`), the scripts that were launched without a file (`from_session/`) and the table of runs (`RUNS.md`, with passages left out: see below) |
| `octa/tools/ENVIRONMENTS.txt`, `octa/tools/journal_state.py` | The versions of the three Python environments the material was run in, and the commits of the nine third-party clones that code reads from; a reader of the journals of the workflow tool |
| `package_side_branches/` | Two package branches that were not merged at the snapshot, as diffs with their commit lists. `capillary-port_d25b139_on_3cbe420.diff`: the port of the capillary pattern into the package up to its checkpoint, against commit `3cbe420` of the development branch, where that branch starts. `octa-instrument_86affe8_on_19c8f28.diff`: the core of the instrument as it was at the first snapshot, against commit `19c8f28` of the development branch, where that branch left it; it is the file of the first snapshot, unchanged. `octa-instrument_78feeba_on_19c8f28_without_six_files.diff`: the instrument with motion and the data set command as it was at the second snapshot, against the same commit, without the sections of six files, which `LEFT_OUT.md` names; `octa-instrument_78feeba_on_19c8f28.log.txt` is its commit list. The development branch has gone on to `3cbe420` since, and the two have not been merged. Apply a diff with `git apply` to a checkout of its commit; for the first two that gives the files of the branch, not a merge, and for the third the files of the branch but for those six (three modules and their tests), so its code does not run as it is. The diffs of the instrument hold the code, the tests and three of the five documents that the branch changes; its changes to `CLAUDE.md` and `docs/validation.md` are not in this copy |
| `staging/` | The scripts that made this copy and the lists they were given, as they stand after the checks; what they replaced, cut, mended and took over from the first snapshot, by file; what was left out after the checks of the second snapshot |
| `MANIFEST.tsv`, `LEFT_OUT.md`, `LEFT_OUT_BY_CONTENT.tsv` | Every file of `octa/` in this copy with its size and SHA-256; what was left out, by reason; every file that a rule on names or contents left out |

## Where to start

- The specifications: `octa/design/v3/capillaries_spec_v3.md` and
  `octa/design/instrument_v3/instrument_spec_v3.md` are the third versions; the second
  (`octa/design/capillaries_spec.md`, `octa/design/instrument_spec.md`) and the first stand beside them.
- The pattern that stands: `octa/round3/combined/proto/README.txt` and `octa/round3/combined/design.md`.
- Pictures: `octa/round3/render_v1/README.md`.
- The test on real labels: `octa/eval/code/README.md` and `octa/eval/protocol.md`; what the tests with few
  labels leave for it: `octa/eval/FOR_THE_FINAL_COMPARISON.md`.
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
is the folder that held `octa/`. Under it `wt/engine_pin` is a checkout of commit `c632059` and
`wt/cap_wp2` one of commit `8301fc8`; other folders under `wt/` are checkouts of package branches;
`/home/user/vivarium_eye_vessels` is a checkout of the development branch and `/opt/vev/bin/python` the
Python of the package's environment. To run a script, put `octa/` and a checkout of the engine under one
folder and replace the old prefix by it in the wrapper. `OCTA_EVAL_ROOT` moves the harness of the test
(`octa/eval/code/paths.py`).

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
  fixed.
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
  `octa/round3/both/`. Numbers such as E3 inside a specification are that document's own.

## What is not here, and why

Only code, written documents, logs and small tables were copied. Of the tables, those are here that
the first review had read (see below), those whose name says they are a summary, a result or a
parameter and which hold no long list, and those that a review named as needed
(`staging/extra_allow.txt`): parameters, the keys and ratings of blind panels, the arguments of the
launches, and one record of scores per test image and training. Left out on purpose:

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
  the first snapshot, one table more in this one); five rows of one more table, which gave numbers of
  single pictures of ROSE, were cut from it (`octa/continuity/verify/out/repro_table.md`), and in the
  second snapshot numbers of single pictures of ROSE-1 that stood in the text of 19 documents
  were taken out and marked, and so were the names of two single pictures that stood in three of
  those documents beside what each of them does to a result. The range that a mean over the validation pictures
  of ROSE-1 takes when one picture is left out was taken out of 11 files of the tests with few labels
  and of the test of the trees, and marked: with the mean it gives the value of a single picture. Six
  tables of the new material that hold statistics of ROSE-1 under a general name are not here either,
  nor are the logs of four of them and the one that was also written out as a document
  (`LEFT_OUT.md`). So the records of scores per image of the tests on ROSE are not here; numbers
  of ROSE that are sums over the set (statistics, fitted numbers, the scores of a whole test) stand in
  reports, logs and some tables.
- **Everything derived from the raw OCT volume of Jie et al. 2026 but numbers** (figshare,
  doi:10.6084/m9.figshare.30334420.v1; method: bioRxiv, doi:10.64898/2026.09.30.755749). The record of
  the volume states no licence. The reports of the experiment on it (`octa/rawlaw/`) are here: they give
  numbers measured on the volume, in prose and small tables, with its citation. No picture, array or
  output file computed from it is, and one report gives a series of values by depth as ranges only.
  Until 3 December 2026 several working files called the volume "MIT licensed"; that is the licence of
  the authors' code. The files were corrected and say so.
- **Names of scan folders and codes of subjects of real data sets, and addresses of persons.** They are
  replaced by `<name of a scan removed>`, by a running number where a short hash of such a name stood, and
  by `<address removed>`. The numbers by which the public sets themselves count their images, subjects and
  regions (the image numbers of OCTA-500, Giarratano, DRAC and ROSE-1, the numbered subjects of OCTAGON and
  others) stand as they are.
- **Notes written for the owner of the project, and judgements of what other people posted.** Two
  passages are cut from one document (`octa/data/inventory_checked.md`) and marked there. After the last
  check of the first snapshot a column and a row of that document's table and one more paragraph of it
  were taken out (the paragraph is marked), and single sentences and questions of these kinds were taken
  out of further documents, the two specifications among them (a question that went whole and one line of
  a list of risks left the same mark); `staging/mended_in_the_first_snapshot.tsv` names every file of
  `octa/` that was mended then and took its mended bytes from the first snapshot, and why. In the second
  snapshot the same kinds
  were taken out by pattern (`staging/mended_when_staged.tsv`): in the documents of the third instrument
  specification every paragraph, bullet or row of a table that speaks of a question of licences which is
  the owner's to decide carries the mark of a cut passage, and so do five sentences of the table of runs.
  The scripts and lists that made these mends quote what they took out and are not published. Where a
  text said he, his or her of an author of a paper or of the person who labelled a data set, the name,
  'the rater' or they now stands. Checksums that logs and lists of the material record are those of the
  files as they were; a file that a list of mends names no longer has them.
- **Passages of the table of runs.** In `octa/tools/wf/RUNS.md` passages
  on a matter that is no part of this work are left out; one line stands in the place of each, and three
  headings are shorter (`staging/runs_md_cuts.tsv` gives the counts). Identifiers of a private document, of
  requests and of scheduled tasks of the session are replaced there by a mark, and the name of a model
  by the words 'the model'.
- **Names of models.** A line that scripts of `octa/tools/wf/` quote for the end of a commit message was
  replaced by a mark, because it names a model; the lists of mends name the scripts.
- **Texts of articles, downloaded pages, and code of other projects.**
- **What the checks of the second snapshot left for the owner of the project to decide.** It is not in this
  copy unless the first snapshot holds it in the same form: the tables and the ranges named above, the
  sections of six files of the instrument's diff, and the list of the places where the table of runs was
  cut. `LEFT_OUT.md` names each.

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

The second snapshot was staged by the same script with the same lists, which were extended
(`staging/extra_deny.txt`, `staging/extra_allow.txt`): the ten files that the last check of the first
snapshot took out are on the deny list, with a table of the new material that holds scores of single
pictures of ROSE-1, eight tables that are documents by their ending and are named after ROSE, and two
listings of the processes of the machine; the arguments of the launches of 4 December are on the allow
list. Then `staging/after_stage.py` gave every file that has not changed since the first snapshot the
bytes it has there (100 of them are files that the first round had mended), and mended
51 of the files that are new or have changed by the patterns named above (with what the checks named,
the list of the mended files has 66; see below). Things that the
scripts were given are not published: identifiers and names that must not occur, the names of scans,
which were read from the folders of the data, the list of the files of the first copy with their
checksums, the patterns of the mends, a part of the deny list that names files which are no part of
this work, the script that cut the table of runs, and the scripts that changed the copy after the checks.

Before it was pushed the second snapshot was checked by two independent checks, one for data derived
from real pictures and one for persons, secrets, third-party text and the passages left out of the
table of runs. The first looked at the first bytes of every file and searched the files that are new
or have changed; the second searched all of the copy; both read parts of it, and neither read every
new document in full. What they named was taken out or mended: a second listing of the processes of
the machine was left out, numbers and names of single pictures of ROSE-1 were taken out of nine
documents, and identifiers of scheduled tasks of the session were replaced in the table of runs.
What they left for the owner of the project to decide is not in this copy unless the first snapshot
holds it in the same form. `staging/left_out_after_the_check.txt` lists the files that were left out
after the checks, and `staging/mended_when_staged.tsv` names every file of `octa/` that was mended in
the second snapshot, 66 in all, 15 of them after the checks for the first time. What was changed after
the checks was changed by scripts and searched again. A third independent check, with two lenses as
before, then read those changes, the last part of the table of runs, this README, `LEFT_OUT.md` and the
lists under `staging/` that had changed, searched all of the copy once more and held the counts and the
paths of these texts against the tree; of the diffs of the instrument it compared the sections and
searched them, and did not read them. It named five more places in five documents that were already
mended (two numbers of one single picture of ROSE-1 in two of them, and the lowest and the highest of
single pictures of ROSE-1 in three) and some sentences of this README. They were taken out and marked
or put right, and that was not checked again.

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
