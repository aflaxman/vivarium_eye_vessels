async function __wf(agent, parallel, pipeline, phase, log, budget, workflow) {
const meta = {
  name: 'build-truth-volume',
  description: 'Build the truth in depth into the package by its specification: the rule that draws tubes, the truth of a scene, the data set with dictionary and README, the documents; each package read by someone who did not build it; two reviews of the whole, a fix and a check',
  phases: [
    { title: 'Rule', detail: 'package A: octa/tubes.py with its tests; a reader; a mend' },
    { title: 'Truth', detail: 'package B: octa/truth.py with its tests and measures; a reader; a mend' },
    { title: 'Data set', detail: 'packages C and D: the files, the dictionary, the README; a reader; a mend' },
    { title: 'Documents', detail: 'package E: the places of section 13' },
    { title: 'Review', detail: 'two reviews of the whole branch apart, a fix, a check with a verdict' },
  ],
}

// args: { scratch, base_branch, base_head, spec, plan, instrument_spec }; the launch's are written in, so the
// file takes NO args.
const LAUNCH = {"scratch": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad", "base_branch": "claude/vivarium-simulation-modernize-ibx4a5", "base_head": "128277c36d6472c4483bf44f5e473a50f3104ccd", "spec": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/spec_truth/truth_volume_spec.md", "plan": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/spec_truth/inputs/plan_of_the_judge.md", "instrument_spec": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/instrument_v3/instrument_spec_v3.md"}
const A = Object.assign({}, LAUNCH, (typeof args === 'object' && args) || {})
const N = A.scratch
const REPO = '/home/user/vivarium_eye_vessels'
const OUT = N + '/truth_volume'
const WT = N + '/wt/truth_volume'
const BRANCH = 'wip/truth-volume'
const SPEC_DIR = N + '/three_d/spec_truth'

const TRAILERS = `Commit messages are in the imperative, say what changed and why, and end with exactly these two lines:
[Left out of this copy: the line that names the co-author of a commit.]
Claude-Session: https://claude.ai/code/session_01U4Qk2Zw65JYjTrDCWeGrpE`

const CONTEXT = `THE PROJECT
The package vivarium_eye_vessels (repository ${REPO}; its CLAUDE.md is in your context: it is the one of the development branch) simulates the development of the blood vessels of the healthy human retina, and holds a model of an OCT angiography (OCTA) instrument (the subpackage src/vivarium_eye_vessels/octa/) that renders en face pictures with exact labels, so that simulated data can train machine-learning algorithms. The project's owner expects simulated data to matter most for tasks in THREE DIMENSIONS, where people can hardly draw the truth. This task builds the first piece of that into the package: THE TRUTH IN DEPTH. For every scene of an OCTA data set, the files of its vessel network, one truth volume that gives every voxel how much of it is lumen and of which vessel, drawn from the network as true tubes in space by one rule, what the instrument's depth cells hold, what each scan could show, and the crossings of arteries and veins. No signal volume: nothing of a picture in depth is built here.

THE SPECIFICATION BINDS
${A.spec} (about 137 KB, 18 sections; finished, attacked by two readers and answered). Read its head and section 0 first (what it is, what binds, how it cites, its words), then the sections of your package whole, then whatever they point to. Sections 1 to 7 say what is made (the grid, what a voxel holds, the rule that draws a tube, what has to agree with what, what a scan could show, the crossings, the files with every entry of the data dictionary and every sentence of the README); section 8 the code (modules, public functions, memory and time); section 9 the tests by name; section 10 what waits; section 11 the notice; section 12 the packages A to G with 'done when'; section 13 the places that change in the documents; section 14 the choices that were not taken; section 15 what its two readers found and what was changed; section 16 what was checked and what not; section 17 what is not settled; section 18 the questions for the owner, each with what holds without an answer (no answer has come: what holds without one, holds).
- Its sources lie beside it and may be read: ${SPEC_DIR} (scope_truth.md, scope_package.md, the folders design_rule, design_user, design_maintainer, write, attack_build, attack_numbers, fix with their number files and scripts; inputs/plan_of_the_judge.md is the plan it serves).
- The scratch form of the voxel truth, built for the first experiment in three dimensions and checked by someone who did not build it: ${N}/three_d/exp1/truth (READ ONLY; the specification cites it as ST with file and line). The package form is written anew by the specification, not copied: where the two differ the specification says so (PARTS, ADDS) and holds.
- The instrument's own specification: ${A.instrument_spec} (very long: read only the section you need, found by searching for its number or a name).
- Where the specification is silent or contradicts itself: do not guess silently. Take the reading that changes least, write the place, the readings and the one taken under 'departures' in your result, and go on.

WHERE THE WORK IS DONE
- The base is the development branch ${A.base_branch} at ${A.base_head}, which holds the instrument (checked out at ${REPO}: NEVER touch that checkout, not its files, not its index, not its branch).
- All work of this task is on the branch ${BRANCH} in the worktree ${WT}. The first stage makes them (git -C ${REPO} worktree add -b ${BRANCH} ${WT} ${A.base_head}); later stages find them. One stage at a time writes there. A reader who needs to change code to try something (planted faults) does so in a worktree of its own (git -C ${REPO} worktree add --detach ${N}/wt/truth_volume_reader_<name> <commit>), never in ${WT}, and removes it at the end (git worktree remove).
- Nothing is pushed by anybody in this task and no pull request is made: the coordinator moves branches and pushes.
- THE MERGED TREE IS NOT PUBLISHED YET: the development branch is ahead of its remote since the instrument was merged into it on 5 December 2026. Beside this task, on another branch from the same base, the rule of the notice is being brought to the letter FOR NUMBERS (no number of triton_3mm, triton_6mm or angiovue_3mm whose evidence names one of the data sets stands outside octa/presets_noncommercial.py and the two test files under the notice), and a test will hold it. So write NO number of those three presets into any file of yours: a test that needs one takes it from presets.PRESETS by name or from tests/octa_presets_noncommercial.py; a document says where the values stand and repeats none; tests, examples, the README of a data set and the documents use the presets that are free of the notice (plex_3mm, plex_6mm, angiovue_6mm_hd) wherever a preset has to be named. The two branches are brought together by the coordinator.
- Packages F (the pilot on the package's own eyes) and G (the faults of depth) of section 12 are NOT built here: they wait for the capillary port, which is on another branch. What the specification asks of the port is left as it says (until then the pieces of a crossing are found by geometry, R6.2).

THE RULES
1. No existing output changes. The eyes of the package are the eyes they were (tests/test_retina_engine.py, test_retina_layers.py, test_retina_tissue.py hold them), the vessel data set (retina/dataset.py) is the bytes it was, and the pictures and labels of the instrument are the bytes they were (its tests hold the digests of its presets). A data set of the instrument gains files and rows as the specification says and loses or changes none but those it names. No test is dropped, weakened or skipped.
2. The rules of the package hold (CLAUDE.md): Python 3.11 to 3.13; type hints for every function; black with line length 94 and isort with the black profile (/opt/vev/bin/black, /opt/vev/bin/python -m isort); sparse comments; names that say what a thing is; numpy raises in every test file. Code, tests and documents say nothing about how the work was organised and name no development tool and no AI product. People whose pronouns are not known are 'they'.
3. Data rules without exception: no image or label of the ROSE data sets anywhere; nothing derived from the raw research volume (figshare 30334420) but cited numbers; the three presets under the non-commercial notice stay in their module with the notice, the notice covers what the specification's section 11 says, and the test of the notice rule over src/ and tests/ passes.
4. Every number in a README or a data dictionary is computed from the run or from the constants of the module, and what a recipient computes with is tested as it is written (CLAUDE.md, 'Dataset Rules'): the lines of code of the README are run by a test, and codes, units and divisors are read from its sentences.
5. Non-Python files that the package reads are in PACKAGE_DATA and MANIFEST.in; every import is a declared requirement (tests/test_packaging.py). The specification adds no requirement, no console script and no data file (R8.1).
6. Not to be touched, by anybody: CODEOWNERS, everything under .github/, update_readme.py, environment.sh, artifact_requirements.txt, LICENSE, .zenodo.json, __uri__ and __license__ in __about__.py, the classifiers of setup.py.
7. One commit a coherent step, each leaving the tests of its package green. ${TRAILERS}

MACHINE AND PLACES
- Four cores and 15 GB of memory, shared with a training queue that has priority and with other long jobs: everything of yours runs at nice 15 (nice -n 15 ...), one process at a time, each under about 2.2 GB. Expect tests to take two to three times their usual time.
- Python for everything: /opt/vev/bin/python, with PYTHONPATH=<your worktree>/src SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 and -p no:cacheprovider for pytest (and --basetemp under ${OUT}/tmp). The package in /opt/vev is installed from the checkout at ${REPO}, so without PYTHONPATH you would test the development branch and not your tree.
- The whole suite is too large for one process on this machine: run it as two processes one after the other, as the last paragraph of README.rst gives them (the tests of the instrument and its measures, then all others), each with a log under ${OUT}/logs. A part takes 15 to 40 minutes under load. Run the tests of your own package often and the whole suite only where your task says so.
- Write under ${OUT} (make it) and in the worktree your stage names, nowhere else. Check df -m ${N} before anything large: below 9,500 MB free, write nothing large and say so in your result.
- CLOSED under ${N}, to everybody in this task: ${N}/three_d/exp1 but for its folder truth (an experiment is running there and its records must not be read), ${N}/three_d/exp1_kept, ${N}/octa/eval, ${N}/octa/data, and everything under ${N}/octa/round3 but for the network files ${N}/octa/round3/combined/networks/eye600[1-6]_3mm_fovea* (simulated prototype eyes; data to read, where the specification asks for a check on them). Never open anything under ${N}/octa/round3/nfl2.
- If a tool or a safeguard refuses something, do not work around it: say what was refused, in your result.
- Read the clock (date -u) whenever you write a time. Foreground sleep is blocked.
- Every stage writes its result IN FULL as JSON to the file its task names before it returns; later stages read that file.`

const WP = {
  type: 'object',
  properties: {
    result_file: { type: 'string' },
    head: { type: 'string', description: 'the full commit of the branch when you ended' },
    in_three_sentences: { type: 'string' },
    files: { type: 'array', items: { type: 'string' } },
    public_names: { type: 'array', items: { type: 'string' } },
    tests_run: { type: 'string', description: 'which tests, how many passed and failed, how long, with the log files' },
    done_when: { type: 'array', items: { type: 'string' }, description: "each clause of the package's 'done when' in section 12: met (with the evidence) or not met (with the reason)" },
    measured: { type: 'array', items: { type: 'string' }, description: 'memory, seconds, sizes, counts that the specification asks to be measured' },
    departures: { type: 'array', items: { type: 'string' }, description: 'every place where what was built is not what the specification says, or where it was silent: the place, the readings, the one taken, why' },
    not_done: { type: 'array', items: { type: 'string' } },
    for_the_documents: { type: 'array', items: { type: 'string' } },
    for_the_coordinator: { type: 'array', items: { type: 'string' } },
    refused_by_a_safeguard: { type: 'string' },
  },
  required: ['result_file', 'head', 'in_three_sentences', 'files', 'public_names', 'tests_run', 'done_when', 'measured', 'departures', 'not_done', 'for_the_documents', 'for_the_coordinator', 'refused_by_a_safeguard'],
}

const READ = {
  type: 'object',
  properties: {
    result_file: { type: 'string' },
    list_for_the_builder: { type: 'string', description: 'path of the file with what has to change' },
    verdict: { type: 'string', enum: ['as the specification, nothing to mend', 'to be mended from the list', 'not what the specification asks'] },
    in_three_sentences: { type: 'string' },
    defects: { type: 'integer' },
    departures_from_the_specification: { type: 'integer' },
    weak_tests: { type: 'integer' },
    planted_faults: { type: 'string', description: 'how many were planted, how many a test noticed, which were not noticed' },
    the_gravest: { type: 'array', items: { type: 'string' } },
    for_the_coordinator: { type: 'array', items: { type: 'string' } },
    not_checked: { type: 'array', items: { type: 'string' } },
    refused_by_a_safeguard: { type: 'string' },
  },
  required: ['result_file', 'list_for_the_builder', 'verdict', 'in_three_sentences', 'defects', 'departures_from_the_specification', 'weak_tests', 'planted_faults', 'the_gravest', 'for_the_coordinator', 'not_checked', 'refused_by_a_safeguard'],
}

const CHECK = {
  type: 'object',
  properties: {
    result_file: { type: 'string' },
    verdict: { type: 'string', enum: ['ready to merge', 'ready with small fixes', 'not ready'] },
    head: { type: 'string' },
    in_three_sentences: { type: 'string' },
    findings_closed: { type: 'string' },
    findings_open: { type: 'array', items: { type: 'string' } },
    small_fixes: { type: 'array', items: { type: 'string' } },
    tests: { type: 'string' },
    outputs_that_must_not_change: { type: 'string' },
    for_the_coordinator: { type: 'array', items: { type: 'string' } },
    not_checked: { type: 'array', items: { type: 'string' } },
    refused_by_a_safeguard: { type: 'string' },
  },
  required: ['result_file', 'verdict', 'head', 'in_three_sentences', 'findings_closed', 'findings_open', 'small_fixes', 'tests', 'outputs_that_must_not_change', 'for_the_coordinator', 'not_checked', 'refused_by_a_safeguard'],
}

const READER = (letters, what, sections, results) => `${CONTEXT}

YOUR TASK: READ PACKAGE ${letters} AS SOMEONE WHO DID NOT BUILD IT, AND TRY TO BREAK IT. ${what} The builder's account: ${results}. You change nothing in ${WT}: what has to change goes into a list for the builder. Your folder: ${OUT}/read_${letters.replace(/[^A-Z]/g, '')} (make it).
1. THE SPECIFICATION, CLAUSE BY CLAUSE: ${sections}. For every rule with a number (R...), every sentence with 'must', 'never', 'always', 'exactly', and every row of the tables: where is it in the code, and which test holds it? A clause without code is a defect; a clause whose test would pass with the clause broken is a weak test; code that does what no clause asks is a finding. Read section 15 (what the two readers of the draft found): each of those answers is a place where a builder easily builds the first draft's form.
2. THE TESTS BY NAME: section 9 names the tests of this package and what each holds. Is each there, under its name, holding that? Run the tests of the package alone (the file by itself, numpy raising) and say how long they take.
3. PLANT FAULTS in a worktree of your own, at least fifteen, one at a time, of the kinds a tired builder makes (an off-by-one in a cell or a line, a strict comparison turned loose, the wider vessel replaced by the later row, a rounding left out, an end not rounded, a sign of depth, a unit of 5 um against 12.5, a flip of a left eye forgotten, a key of a file renamed, a divisor of the dictionary changed, a sentence of the README that no longer matches). Each must be noticed by a test of the package. A fault that no test notices is a weak place: say which test would have to hold what.
4. WHAT MUST NOT CHANGE: with the package in, are the digests of the instrument's pictures and labels, the vessel data set and the eyes what they were (run the tests that hold them)? Does a run that does not ask for the new files write the bytes it wrote before?
5. THE BUILDER'S DEPARTURES and 'not done': is each a real silence of the specification, and is the reading taken the one that changes least? Is each 'done when' of section 12 met as the account says (open the evidence)?
6. WRITE ${OUT}/read_${letters.replace(/[^A-Z]/g, '')}/for_the_builder.md: every finding with the clause of the specification (section and words), the file and line, what happens and what the clause asks, and where you can a failing test of three to ten lines. Mark defects (behaviour is wrong), departures (it is other than specified and may be meant), weak tests.
Write your result in full to ${OUT}/read_${letters.replace(/[^A-Z]/g, '')}.json and return the summary asked for. About sixty minutes.`

const MEND = (letters, account) => `${CONTEXT}

YOUR TASK: MEND PACKAGE ${letters} FROM ITS READER'S LIST. The list: ${OUT}/read_${letters.replace(/[^A-Z]/g, '')}/for_the_builder.md (its reader's result: ${OUT}/read_${letters.replace(/[^A-Z]/g, '')}.json). The builder's account: ${account}. You work in ${WT} on ${BRANCH}.
For every point: read the clause of the specification yourself. If the reader is right, mend the code or the test, with a test that fails before and passes after (for a weak test: the test now notices the planted fault). If you hold the reader to be wrong, change nothing and say why with the clause. A departure that the builder took because the specification was silent stays unless the reader shows that another reading changes less. Then the tests of the package, black and isort, and the tests that hold what must not change. Commit.
Write your result in full to ${OUT}/mend_${letters.replace(/[^A-Z]/g, '')}.json (in 'done_when': every point of the list with 'mended', and how, or 'not mended', and why) and return the summary asked for. About forty-five minutes.`

// ---------------------------------------------------------------------------------------------
phase('Rule')

const a = await agent(`${CONTEXT}

YOUR TASK: PACKAGE A, THE RULE (section 12, row A; the specification's sections 1 to 3 whole, 4.1, 4.2 and 4.4 as far as they speak of the rule, 8 (R8.1 to R8.5 for tubes.py), 9 (tests/test_octa_tubes.py), and in section 15 every answer that touches the rule). First make the branch and the worktree as said above, and the folder ${OUT} with logs/ and tmp/.
Build src/vivarium_eye_vessels/octa/tubes.py and tests/test_octa_tubes.py: the rule that draws a tube into voxels and nothing else (pieces as arrays, sample lines, chords, whole units, the centre line; no scene, no file, no table), with the public functions of R8.2 under their names and the tests of section 9 under theirs. Its 'done when': its tests pass, also alone; before the rounding of R3.4 is added, the heights of prototype eye 6001 at 3 mm are those of the scratch module within 1e-9 um (a check outside the tests: write it as a script under ${OUT}/check_a/, keep its output, and say what it showed); the stored digest of R3.8 holds (say on which Python versions you could run it: /opt/vev is one; look for others with ls /opt and python3.x --version, and say plainly which could not be tried); the drawing in bands with 8 x 8 lines on 500 A-scans is measured in a process of its own (memory and seconds, under ${OUT}/measured_a/).
Run at the end: the tests of tubes alone and with tests/test_octa_package.py and tests/test_packaging.py. Not the whole suite.
Write your result in full to ${OUT}/a.json and return the summary asked for. About ninety minutes.`, { label: 'build:A-rule', phase: 'Rule', schema: WP })
if (!a) return { lost: 'build:A' }

const read_a = await agent(READER('A', 'Package A is the rule that draws a tube into voxels: src/vivarium_eye_vessels/octa/tubes.py and tests/test_octa_tubes.py on the branch ' + BRANCH + ' (worktree ' + WT + ', head ' + a.head + ').', 'sections 1, 2 and 3 whole, 4.1, 4.2 and 4.4 where they speak of the rule, R8.1 to R8.5 for tubes.py, the table of tests/test_octa_tubes.py in section 9', OUT + '/a.json'), { label: 'read:A', phase: 'Rule', schema: READ })
if (!read_a) return { lost: 'read:A', a }

let mend_a = null
if (read_a.verdict !== 'as the specification, nothing to mend') {
  mend_a = await agent(MEND('A', OUT + '/a.json'), { label: 'mend:A', phase: 'Rule', schema: WP })
  if (!mend_a) return { lost: 'mend:A', a, read_a }
}

// ---------------------------------------------------------------------------------------------
phase('Truth')

const b = await agent(`${CONTEXT}

YOUR TASK: PACKAGE B, THE TRUTH OF A SCENE (section 12, row B; the specification's sections 1, 2, 4, 5 and 6 whole, 8 for truth.py with its memory and time, 9 (tests/test_octa_truth.py, the helper network with eleven surfaces in tests/octa_helpers.py, the names in tests/test_octa_package.py), 10 and 11, and in section 15 every answer that touches the truth, the cells, 'shown' or the crossings). Package A is built and was read: ${OUT}/a.json, ${OUT}/read_A.json${mend_a ? ', ' + OUT + '/mend_A.json' : ''}. You work in ${WT} on ${BRANCH}; do not change tubes.py but for a defect, and then say so.
Build src/vivarium_eye_vessels/octa/truth.py with its tests: the truth of a scene in the types of its file, its depth axis and its layers, what the instrument's cells hold, what a scan could show (with BOTH conditions of 'shown': the answer to the reader's finding on blinks), the crossings with which vessel is on top, the numbers of a row, the digest, the flip of a left eye, and VOLUMES, the one source of the dictionary of volumes. Cells and 'shown' are never called truth, in a name or in a sentence. Its 'done when': the agreements of section 4 pass on two presets, still and moving; memory at the largest pattern and the time of the draws by kind and bed are measured (processes of their own; under ${OUT}/measured_b/) and stand in docs/model.md where section 13 says; PUBLIC has the names. Measure the new tests against the aim of section 9 (3 minutes for all new tests is an assumed aim: say what they take).
Run at the end: the tests of tubes and truth, tests/test_octa_package.py, tests/test_packaging.py, and the instrument's tests that hold its digests. Not the whole suite.
Write your result in full to ${OUT}/b.json and return the summary asked for. About two hours.`, { label: 'build:B-truth', phase: 'Truth', schema: WP })
if (!b) return { lost: 'build:B', a, read_a, mend_a }

const read_b = await agent(READER('B', 'Package B is the truth of a scene: src/vivarium_eye_vessels/octa/truth.py, tests/test_octa_truth.py and the helper network in tests/octa_helpers.py on the branch ' + BRANCH + ' (worktree ' + WT + ', head ' + b.head + '); package A (tubes.py) lies under it and was read before.', 'sections 2, 4, 5 and 6 whole, 1 for the depth axis, R8.2 to R8.5 for truth.py, section 10 and 11, the table of tests/test_octa_truth.py in section 9', OUT + '/b.json'), { label: 'read:B', phase: 'Truth', schema: READ })
if (!read_b) return { lost: 'read:B', a, read_a, mend_a, b }

let mend_b = null
if (read_b.verdict !== 'as the specification, nothing to mend') {
  mend_b = await agent(MEND('B', OUT + '/b.json'), { label: 'mend:B', phase: 'Truth', schema: WP })
  if (!mend_b) return { lost: 'mend:B', a, read_a, mend_a, b, read_b }
}

// ---------------------------------------------------------------------------------------------
phase('Data set')

const c = await agent(`${CONTEXT}

YOUR TASK: PACKAGE C, THE DATA SET (section 12, row C; the specification's section 7 whole (the format, the tree, every file as the data dictionary will say it, sizes), 8 for dataset.py, 9 (tests/test_octa_dataset.py, tests/test_packaging.py), 11 (the notice), and in section 15 every answer that touches the files, the doors or legacy networks). Packages A and B are built and were read: ${OUT}/a.json, ${OUT}/b.json, ${OUT}/read_B.json${mend_b ? ', ' + OUT + '/mend_B.json' : ''}. You work in ${WT} on ${BRANCH}.
Bring the truth into src/vivarium_eye_vessels/octa/dataset.py and the command octa_dataset: the four files of the network of every scene, always; the truth volume a scene; the cells; per scan what it could show; the crossings table; the rows and columns that section 7.3 names; the two doors as the specification has them. Its 'done when': a data set with every preset passes check_dictionary; two runs give the same bytes; a stopped scene is written again; --keep-networks is gone from the help; a legacy run writes none of the new files. The README and the sentences of the dictionary are package D: leave their places so that D can fill them, and keep every test green.
Run at the end the WHOLE suite, as two processes (logs under ${OUT}/logs/c_*).
Write your result in full to ${OUT}/c.json and return the summary asked for. About two hours.`, { label: 'build:C-data-set', phase: 'Data set', schema: WP })
if (!c) return { lost: 'build:C', a, read_a, mend_a, b, read_b, mend_b }

const d = await agent(`${CONTEXT}

YOUR TASK: PACKAGE D, THE DICTIONARY AND THE README (section 12, row D; the specification's sections 7.3 and 7.5 whole, 9 for the tests of the README and the dictionary, 11, and the package's 'Dataset Rules' in CLAUDE.md). Packages A to C are built: ${OUT}/a.json, ${OUT}/b.json, ${OUT}/c.json. You work in ${WT} on ${BRANCH}.
Write the section 'The truth in depth' of the README that a data set carries, and the entries of the data dictionary for every new file, with truth.VOLUMES as the one source for the volumes. Its 'done when': every sentence of 7.5 has its test; the lines of code of the README run as written, also for a left eye; codes, units and divisors are read from the sentences by the tests and held against the files. The README says what the truth is NOT (section 10): no signal volume, the cells and 'shown' are not truth, what a scan shows can lie beside the truth at rest. It names the version of the package as the README of the vessel data set does and carries no address of a repository and no commit.
Run at the end the tests of the instrument's data set, of the package and packaging, and the whole suite once (two processes; logs under ${OUT}/logs/d_*).
Write your result in full to ${OUT}/d.json and return the summary asked for. About ninety minutes.`, { label: 'build:D-dictionary', phase: 'Data set', schema: WP })
if (!d) return { lost: 'build:D', a, read_a, mend_a, b, read_b, mend_b, c }

const read_cd = await agent(READER('C and D', 'Packages C and D bring the truth into the data set that the command octa_dataset writes: the files, the rows, the dictionary, the check and the README in src/vivarium_eye_vessels/octa/dataset.py (and truth.VOLUMES), with their tests, on the branch ' + BRANCH + ' (worktree ' + WT + ', head ' + d.head + '). Write a small data set yourself with the command (two eyes, one of them a left eye if the command can; a preset that is under no notice and one that is) into your folder and read it back by the lines of its README alone, as a recipient would who has nothing but the data set.', 'section 7 whole (7.1 the format, 7.2 the tree, 7.3 every file, 7.4 sizes, 7.5 the README), R8 for dataset.py, section 11 (the notice), the tables of tests/test_octa_dataset.py and tests/test_packaging.py in section 9', OUT + '/c.json and ' + OUT + '/d.json'), { label: 'read:CD', phase: 'Data set', schema: READ })
if (!read_cd) return { lost: 'read:CD', a, read_a, mend_a, b, read_b, mend_b, c, d }

let mend_cd = null
if (read_cd.verdict !== 'as the specification, nothing to mend') {
  mend_cd = await agent(MEND('C and D', OUT + '/c.json and ' + OUT + '/d.json'), { label: 'mend:CD', phase: 'Data set', schema: WP })
  if (!mend_cd) return { lost: 'mend:CD', a, read_a, mend_a, b, read_b, mend_b, c, d, read_cd }
}

// ---------------------------------------------------------------------------------------------
phase('Documents')

const e = await agent(`${CONTEXT}

A RESTART OF THE MACHINE CUT THE WORKER BEFORE YOU at about 04:43 UTC on 6 December 2026, about forty minutes into this very task. It had made two commits on the branch (1d30a67 'Bring the documents up to the truth in depth of an OCTA data set' and 793e3af 'Say which numbers of a scene the rows of its scans hold'; the worktree is clean) and was writing its result with ${OUT}/write_e_json.py when it was cut: no e.json stands. You did not write those commits and nobody has checked them. Read the task below whole; then read what the two commits changed (git show) against it, place by place of the specification's section 13. Mend what is wrong or missing in commits of your own on top (no commit is rewritten), run the checks that the task names on the head, and write the result as the task asks, saying which commits are the worker's before you and which are yours. You may read ${OUT}/write_e_json.py for what that worker meant to report; every statement of your own result is one that you have held yourself.

YOUR TASK: PACKAGE E, THE DOCUMENTS (section 12, row E; the specification's section 13 whole: the places that change in CLAUDE.md, docs/model.md, docs/validation.md, README.rst, CHANGELOG.rst and the instrument's specification as far as it lies in the repository). Everything before is built and was read: ${OUT}/a.json, b.json, c.json, d.json, the readers' results read_A.json, read_B.json, read_CD.json and the mends beside them (every 'for_the_documents' in them is for you). You work in ${WT} on ${BRANCH}.
Its 'done when': section 13 is done, and the counts of tests and of public names are those of the code (count them from the tree: pytest --collect-only -q for the tests; none is carried over). A document says what the package holds NOW: the truth in depth is in the data set; a signal volume is not; the package's own capillary networks are not yet (the port is on another branch), so every number that the documents give for the truth is of prototype networks or of planted ones and says so. What was measured (memory, seconds, sizes) stands where section 13 puts it, with the machine and the load it was measured under. Nothing about how the work was organised.
Run at the end: the tests that read the documents (tests/test_packaging.py and whichever tests hold sentences of documents), black --check and isort --check on the tree.
Write your result in full to ${OUT}/e.json and return the summary asked for. About seventy minutes.`, { label: 'build:E-documents', phase: 'Documents', schema: WP })
if (!e) return { lost: 'build:E', a, read_a, mend_a, b, read_b, mend_b, c, d, read_cd, mend_cd }

// ---------------------------------------------------------------------------------------------
phase('Review')

const WHOLE = `The whole of it is on the branch ${BRANCH} (worktree ${WT}, head ${e.head}; base ${A.base_head}: git -C ${WT} diff ${A.base_head}...HEAD is everything that was added). The accounts of its builders, readers and menders: ${OUT}/a.json, read_A.json, mend_A.json, b.json, read_B.json, mend_B.json, c.json, d.json, read_CD.json, mend_CD.json, e.json (a mend file is missing where a reader found nothing). You change nothing in ${WT}: your findings go into a list.`

const [by_spec, by_use] = await parallel([
  () => agent(`${CONTEXT}

YOUR TASK: REVIEW THE WHOLE AGAINST THE SPECIFICATION. You built none of it. ${WHOLE} Your folder: ${OUT}/review_specification.
Go through the specification from section 1 to section 13, clause by clause, with the code and the tests open: for every rule (R...), every row of every table, every sentence of the README of 7.5 and every entry of 7.3, every test named in section 9, every place of section 13: is it there, as specified? The readers of the packages did this for one package each; you do it for the seams: what one package hands to the next (the types and axes between tubes, truth and dataset; the depth axis and its top; the flip of a left eye from the truth to the files to the README's lines; the notice from the presets to the files; the names in PUBLIC and OF_THE_LABELS), and what section 15 changed after the draft (each answer to a reader's finding is built as answered, not as first drafted). List every departure that a builder declared and say whether it is a real silence and the least change. Then section 16 and 17: what the specification says was not checked or not settled, and what the build has now measured or left.
Write ${OUT}/review_specification/findings.md (defects, departures, weak tests, places of the documents that say what the code does not do), each with clause, file and line, and what the clause asks.
Write your result in full to ${OUT}/review_specification.json and return the summary asked for. About seventy-five minutes.`, { label: 'review:specification', phase: 'Review', schema: READ }),
  () => agent(`${CONTEXT}

YOUR TASK: REVIEW THE WHOLE AS ITS MAINTAINER AND AS ITS FIRST USER. You built none of it. ${WHOLE} Your folder: ${OUT}/review_use.
1. AS A USER who has only the installed package: build a wheel from the worktree (python -m build or pip wheel into your folder), install it into a fresh virtual environment in your folder (python -m venv; pip install the wheel with the versions that /opt/vev has: no network may be needed; if the installation cannot be made, say why and use PYTHONPATH instead), and with it: write a data set with octa_dataset for two eyes and two presets (one under no notice), read it back by nothing but its README's lines and its data dictionary, and answer from the files alone: how much lumen has voxel (i, j, k); which vessel is it and of which kind and bed; how deep is it below the inner limiting membrane in um; which of two crossing vessels is on top; what did scan q show of it. Whatever you cannot answer from the data set's own texts is a finding. Check the sizes against 7.4.
2. AS THE MAINTAINER: the whole suite, as two processes (logs under ${OUT}/logs/review_*): every test passes; how long each part takes now against before (the base: count and time from the builders' logs), and whether the test job's 45 minutes of continuous integration can still hold (it runs pytest tests in ONE process: say what you find; do not touch .github). The outputs that must not change: the digests of the instrument's pictures and labels, a vessel data set of two seeds byte for byte against the base (write both with the command vessel_dataset from each tree), the eyes of two seeds (network.generate) against the base. black --check, isort --check. Every import declared; nothing new in PACKAGE_DATA that is not read.
3. AS A SECOND PAIR OF EYES ON THE CODE: memory (the arrays that are held at once at the largest pattern), loops over voxels in Python, files left open, a partial file left behind when a scene is stopped, what happens on a full disk and on a prefix that exists, error messages that name the entry (as the package's other commands do), a seed or a preset that is refused before an eye is grown.
4. PLANT TEN FAULTS across the seams (in a worktree of your own) and say which tests noticed them.
Write ${OUT}/review_use/findings.md, each finding with file and line, what happens, what should, and how to see it.
Write your result in full to ${OUT}/review_use.json and return the summary asked for. About ninety minutes.`, { label: 'review:use', phase: 'Review', schema: READ }),
])
if (!by_spec && !by_use) return { lost: 'review', a, read_a, mend_a, b, read_b, mend_b, c, d, read_cd, mend_cd, e }

const fix = await agent(`${CONTEXT}

YOUR TASK: FIX WHAT THE TWO REVIEWS OF THE WHOLE FOUND. ${by_spec ? 'Against the specification: ' + OUT + '/review_specification/findings.md (result ' + OUT + '/review_specification.json).' : 'THE REVIEW AGAINST THE SPECIFICATION RETURNED NOTHING: say so in your result; that review was not made.'} ${by_use ? 'As maintainer and user: ' + OUT + '/review_use/findings.md (result ' + OUT + '/review_use.json).' : 'THE REVIEW AS MAINTAINER AND USER RETURNED NOTHING: say so in your result; that review was not made.'} You work in ${WT} on ${BRANCH}; the head when the reviews began was ${e.head}.
READ FIRST ${OUT}/RULINGS_OF_THE_COORDINATOR_0617.md: the coordinator, who wrote the specification, has ruled on fifteen points that the reviews and the earlier readers left to decide (a left eye and the shifts of its file; the lines of the README look for a still scan first; the columns of the network files in the dictionary; nine drawings stay; the count of sample lines; doors; nothing without bound; a write that fails; a damaged volume file; the bound of memory on a grown depth axis; what a scan read beyond the axis of the truth; crossings at one depth; what is not in this mend). Where a finding and a ruling meet, the ruling holds, and it is built with its test; where a ruling parts from the specification you list the clause for an amendment and do not change the specification. THE TWO FILES findings.md NAMED ABOVE DO NOT EXIST (the tool that writes files refused them to the reviewers): every finding is in the two result files, ${OUT}/review_specification.json (keys defects_listed, departures_listed, weak_tests_listed, places_of_the_documents, the_gravest) and ${OUT}/review_use.json (key findings, each with where, what_happens, what_should and how_to_see). A first mender was stopped eight minutes into this task so that the rulings could be written; it had changed nothing in the worktree.
For every finding: read the clause and the code yourself. A defect is mended with a test that fails before and passes after. A departure is mended, or stated in the documents where a reader of the data set will meet it, with the reason. A weak test is made to notice its planted fault. A finding that you hold to be wrong is left, with the reason. Nothing else is changed: no clean-up on the way. Then: the whole suite as two processes (logs under ${OUT}/logs/fix_*), black and isort, the digests that must not change, the counts in the documents taken again. Commit.
Write ${OUT}/fix.md (every finding: mended and how, stated and where, or left and why) and your result in full to ${OUT}/fix.json, and return the summary asked for. About two hours.`, { label: 'fix', phase: 'Review', schema: WP })
if (!fix) return { lost: 'fix', a, read_a, mend_a, b, read_b, mend_b, c, d, read_cd, mend_cd, e, by_spec, by_use }

const check = await agent(`${CONTEXT}

YOUR TASK: CHECK THE FIX AND GIVE THE VERDICT. You built, reviewed and fixed none of it. The branch ${BRANCH} at ${fix.head} (worktree ${WT}; base ${A.base_head}); what the reviews found (${OUT}/review_specification/findings.md, ${OUT}/review_use/findings.md) and what the fix did (${OUT}/fix.md, ${OUT}/fix.json). You change nothing in ${WT}.
1. Every finding: closed as fix.md says (open the code and the test; for a weak test plant its fault again in a worktree of your own)? A finding left with a reason: does the specification bear the reason out?
2. The diff of the fix alone (git diff ${e.head}..${fix.head}): does it change anything that no finding asked for?
3. From a built wheel in a fresh environment (or with PYTHONPATH if that cannot be made; say which): the whole suite as two processes, every test passing; the digests of the instrument's pictures and labels; a vessel data set and two eyes against the base, byte for byte; a small OCTA data set written and read back by its README's lines.
4. The rules: black, isort, the notice test, the files that nobody touches are identical to the base (git diff --stat ${A.base_head} HEAD -- CODEOWNERS .github update_readme.py environment.sh artifact_requirements.txt LICENSE .zenodo.json prints nothing), no word about how the work was organised in code, tests or documents (search the diff), every commit message ends with the two lines.
5. What is left for the packages that wait (F, G) and for the owner (section 18), in one list.
The verdict: 'ready to merge' (nothing open), 'ready with small fixes' (name each: a line, a word, a test case; none changing behaviour), or 'not ready' (with what blocks).
Write your result in full to ${OUT}/check.json and return the summary asked for. About seventy-five minutes.`, { label: 'check', phase: 'Review', schema: CHECK })
if (!check) return { lost: 'check', a, read_a, mend_a, b, read_b, mend_b, c, d, read_cd, mend_cd, e, by_spec, by_use, fix }

return { a, read_a, mend_a, b, read_b, mend_b, c, d, read_cd, mend_cd, e, by_spec, by_use, fix, check, head: check.head, verdict: check.verdict }
}
