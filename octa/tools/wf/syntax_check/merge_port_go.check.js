async function __wf(agent, parallel, pipeline, phase, log, budget, workflow) {
const meta = {
  name: 'merge-port-into-development',
  description: 'Bring the capillary beds (wip/capillary-port) into the development branch that holds the OCTA instrument: scout the first contact and map the conflicts, merge on a trial branch, bring the documents up, verify from two sides, mend, check',
  phases: [
    { title: 'Understand', detail: 'two scouts side by side: a real first contact of generator and instrument in a scratch tree; a map of conflicts, stale sentences, counts and safety nets' },
    { title: 'Merge', detail: 'trial branch off the development branch: eleven files resolved, the instrument on the format of the port, the data-set command growing its eyes, whole suite' },
    { title: 'Documents', detail: 'one text about one package: every sentence the merge made untrue, every count, the paragraph on time and memory' },
    { title: 'Verify', detail: 'two independent readers: what the merge holds, and what the merged tree does (suite from a wheel, outputs of both sides unchanged)' },
    { title: 'Mend', detail: 'mend what the readers found, then a last check' },
  ],
}

// No args: everything is written in, so that a resume retypes nothing.
const N = '/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad'
const REPO = '/home/user/vivarium_eye_vessels'
const DEV_BRANCH = 'claude/vivarium-simulation-modernize-ibx4a5'
const DEV_HEAD = '5361b5b32738205e6453ececb564540321900fa7'
const PORT_BRANCH = 'wip/capillary-port'
const PORT_HEAD = 'cdc6cc305afd8901b32f6773098834d12f9c0b8e'
const BASE = '3cbe420de3445024dc1ad47d91ab5dae7e116859'
const OUT = N + '/merge_port'
const TRIAL = N + '/wt/merge_port'
const TRIAL_BRANCH = 'wip/merge-port'
const PORT_WT = N + '/wt/port_base'
const SPEC_INSTRUMENT = N + '/octa/design/instrument_v3/instrument_spec_v3.md'
const SPEC_CAPILLARIES = N + '/octa/design/v3/capillaries_spec_v3.md'
const PORT_CHECK = OUT + '/port_check_result.json'
const PORT_FIX = OUT + '/port_fix_result.json'

const TRAILERS = `Commit messages are in the imperative, say what changed and why, and end with exactly these two lines:
[Left out of this copy: the line that names the co-author of a commit.]
Claude-Session: https://claude.ai/code/session_01U4Qk2Zw65JYjTrDCWeGrpE`

const CONTEXT = `THE PROJECT
The package vivarium_eye_vessels (repository ${REPO}; its CLAUDE.md is in your context: it is the one of the development branch) simulates the development of the blood vessels of the healthy human retina. Two extensions were built on side branches. The first is a model of an OCT angiography (OCTA) instrument that renders pictures with exact labels from a network of vessels with depths; it is in the development branch since today. The second is the capillary beds with the depth of every vessel: a generator that makes such a network for a field of an eye. This task brings the second into the development branch, where the two meet for the first time: until now the instrument has run on stand-in networks only, and the generator has been read by no instrument. The aim of the whole work is simulated OCTA data of healthy eyes that is realistic enough to pre-train machine-learning algorithms, in 3D as well. Nothing is pushed by anybody in this task and no pull request is made: the coordinator moves the development branch and pushes, after the last stage.

THE TWO SIDES
- The development branch ${DEV_BRANCH} at ${DEV_HEAD} (checked out at ${REPO}: NEVER touch that checkout, not its files, not its index, not its branch). Since the merge base ${BASE} it gained 68 commits: the subpackage src/vivarium_eye_vessels/octa/, the measures vnv/octa_*.py, their tests (tests/test_octa_*.py, tests/test_vnv_octa_*.py, tests/octa_helpers.py, tests/octa_presets_noncommercial.py), the command octa_dataset, documents, and a longer time limit of the test job.
- The port ${PORT_BRANCH} at ${PORT_HEAD} (worktree ${PORT_WT}: read it, change nothing in it). 53 commits on ${BASE}: retina/bed_params.py, beds.py, capillaries.py, fields.py, nerve_fibre.py, places.py, wiring.py, vnv/capillary_report.py, a changed retina/interchange.py (the exchange format with twelve roles under other names, more keys of the description), changed layers.py, tissue.py and vnv/capillary_anatomy.py, tests (tests/test_retina_*.py, tests/test_vnv_capillary_*.py, tests/test_documents.py, tests/test_reference_prototype.py, tests/reference/), documents. It was reviewed, fixed and checked by itself: its last check says 'ready to merge' (${PORT_CHECK}, JSON: head, findings_closed, new_findings, whole_suite, formatting, existing_outputs_unchanged, verdict, reasons); what its fix reports is ${PORT_FIX}.
- The two specifications, for whoever has to decide what a sentence or a function is meant to be. Both are very long: read only the part you need, found by searching for a heading, a number or a name. The instrument: ${SPEC_INSTRUMENT}; search for 'What changes in the instrument when the port' (the six steps that this moment was planned as), and its sections 2.1, 2.3, 7.1 and 10.2 and the questions Q16, Q21, Q26 and Q29. The capillaries: ${SPEC_CAPILLARIES}; its section 1.3 is the four files of a network.
- A trial merge in memory (git merge-tree --write-tree ${DEV_HEAD} ${PORT_HEAD}) names eleven files that git cannot merge by itself: CHANGELOG.rst, CLAUDE.md, MANIFEST.in, README.rst, docs/model.md, docs/validation.md, src/vivarium_eye_vessels/retina/__init__.py, src/vivarium_eye_vessels/retina/interchange.py, src/vivarium_eye_vessels/vnv/__init__.py, tests/conftest.py, tests/test_packaging.py. Git merges setup.py by itself; what it made of it has to be read all the same.

THE SEAM, as the coordinator read it before this run
- src/vivarium_eye_vessels/octa/dataset.py looks for the modules retina.capillaries and retina.wiring (_GENERATOR, _generator). Without them a run of octa_dataset without --networks is refused ('has no generator of capillary beds yet'), and tests/test_octa_dataset.py holds that refusal (test_a_run_without_networks_says_that_no_eye_can_be_grown). With them it grows the eye (plexus.run, geometry.vessel_nodes), makes its plan once (capillaries.eye_layers, wiring.eye_plan) and asks a network of every scene (capillaries.check_field, capillaries.network(state, nodes, centre, side, params, plan=plan, flow=flow)). The port has these two modules with these functions and these arguments. So in the merged tree the door opens by itself, the test of the refusal fails by design, and a run without networks grows eyes of the model. That path has run with stand-in modules only (class Generator in tests/test_octa_dataset.py).
- The instrument reads a network through retina/interchange.py (ROLES, TREE_ROLES, ROLE_KINDS, ROLE_BEDS, save, load) and by its own doors (octa/scene.py: check_network, build_scene, legacy_network). Its rule: a role is read by what it is, never by its number or its name. Its tests have run against the thirteen roles of the base and, by two tables of roles that tests/octa_helpers.py carries, against another table; they have not run against the port's interchange. Eighteen of its tests read test networks from the cache directory (octa_gate/ under ~/.cache/vivarium_eye_vessels).
- Many sentences on the development side say what is no longer true once the port is in (that the package has no generator, builds no capillary bed, makes no network of an eye, has rendered no eye of the model, can make no data set of the model's eyes), and no conflict marks them. The port side may say the reverse of the instrument.

WHAT THE COORDINATOR HAS DECIDED FOR THIS MERGE
D1. The exchange format of the merged tree is the port's: its interchange.py is the reviewed form. The instrument and its tests follow it; the instrument's rule on roles stands.
D2. With the generator in the package the command octa_dataset grows the eyes of the scenes for which no networks are given. The merge makes that true and holds it with the real modules: the test of the refusal is replaced by a test of a real, small run (it is not dropped and not skipped). The option --networks stays; legacy_network and the stand-in networks of the tests stay, as the instrument's specification keeps them until its report is built.
D3. Nothing is fitted, calibrated or compared in this merge. No number of a preset, of the randomiser, of a policy of the labels or of the capillary model changes. No rendered picture is measured against a target or held against a real picture. The documents go on saying that no preset is fitted, no rule of a label calibrated, no report against real pictures made and nothing of the instrument seen by a panel; they stop saying that no eye of the model can be rendered, and say exactly what stands: what the command does, what a test renders, and that nothing about realism follows from it.
D4. The seeds 9000 to 9023 are kept for the instrument's fit and calibration and the seeds 6001 to 6008 for other work: no run, test, example or document of this task uses them, beyond what the port's own reference tests already hold of 6001 to 6003.
D5. Every count that a document states of the code is taken again from the merged tree. The total of the tests and the counts per file that CLAUDE.md, docs/model.md and docs/validation.md state in the present tense are held by the test that holds the README's (tests/test_documents.py), so that a later merge cannot leave them stale. CHANGELOG.rst states a count as of its entry and is not held.
D6. The trial branch is ${TRIAL_BRANCH}, made off ${DEV_HEAD}. On it: at most a few commits that prepare the development side and are true of it alone; then ONE merge commit with the parents (the tip so far, ${PORT_HEAD}), whose tree passes the whole suite; then one commit for the documents. Whatever the merge needs beyond resolving conflicts is in the merge commit and named in its message.
D7. A test that this task adds takes under two minutes and under 2 GB on this machine.
D8. Two other branches are being worked on by others at this moment and are no part of this task: do not read, touch or anticipate ${N}/wt/notice_letter, ${N}/wt/truth_volume, ${N}/notice_letter and ${N}/truth_volume. Three presets of the instrument carry a notice of their own (angiovue_3mm, triton_3mm, triton_6mm: Data Use Rules of CLAUDE.md): write no new copy of one of their numbers outside their module and the two test files of the notice, and render no picture for a document, a figure or a report with them: use plex_3mm, plex_6mm or angiovue_6mm_hd.

THE RULES OF THIS MERGE
1. Nothing of either side is lost. Where both sides changed the same lines of a document, both things that they say stay. A sentence that counts or lists (how many tests and minutes, which modules, which commands, what the package holds and what it does not hold yet) is written anew so that it is true of the merged tree.
2. In code and tests each side holds the reviewed form of what is its own: the port for retina/ and vnv/capillary_*, the development side for octa/ and vnv/octa_*. Find with git log -p what each side changed in a conflicted file, and why. No test is dropped, weakened or skipped; a test whose statement the merge makes untrue is replaced by the test of what is true now.
3. The merge changes nothing but what the merge needs. No clean-up on the way, no rewording of sentences that the merge leaves true.
4. No existing output changes, on either side: the eyes are the eyes they were (tests/test_retina_engine.py holds seed 11), a network of the generator is the network it was at ${PORT_HEAD} (the reference tests of the port hold three eyes), and the pictures and labels of the instrument are the bytes they were (its tests hold digests).
5. The rules of the package hold (CLAUDE.md): Python 3.11 to 3.13; type hints on every function; black with line length 94 and isort with the black profile (/opt/vev/bin/black, /opt/vev/bin/python -m isort); code and documents say nothing about how the work was organised and name no development tool and no AI product; people whose pronouns are not known are 'they'; no image or label of the ROSE data sets and nothing derived from the raw research volume (figshare 30334420) but cited numbers; the test of the notice rule over src/ and tests/ has to pass on the merged tree; no composite realism score.
6. Not to be touched, by anybody: CODEOWNERS, everything under .github/, update_readme.py, environment.sh, artifact_requirements.txt, LICENSE, .zenodo.json, __uri__ and __license__ in __about__.py, the classifiers of setup.py.
7. ${TRAILERS}

MACHINE AND PLACES
- Four cores and 15 GB of memory, shared with other long jobs, one of which must not be slowed or starved (a queue of trainings; never touch its processes). Run one process at a time, at nice 15 (nice -n 15 ...), and keep every process under about 2.2 GB. Run the suite as processes one after the other, each with a log file: the tests of the instrument and its measures (tests/test_octa_*.py tests/test_vnv_octa_*.py), then all others (pytest tests --ignore-glob='tests/test_octa_*' --ignore-glob='tests/test_vnv_octa_*'); measure the peak of each (/usr/bin/time -v). If the second goes beyond 2.2 GB with the port's tests in it, split it by files and say so. A part takes 20 to 45 minutes under load.
- Python for everything: /opt/vev/bin/python, with PYTHONPATH=<your tree>/src SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1, and -p no:cacheprovider and a --basetemp under your own folder for pytest (remove the basetemp when the run is read). The package in /opt/vev is installed from the checkout at ${REPO}, so without PYTHONPATH you would test the development branch and not your tree.
- The cache of the real data and of the test networks is ~/.cache/vivarium_eye_vessels: read it through the package and its tests only, change nothing in it, copy nothing out of it.
- Write under ${OUT} and in the worktree your stage names, nowhere else. Check df -m ${N} before anything large: below 9,500 MB free, write nothing large and say so in your result. Remove what you no longer need (temporary folders of pytest, built environments, data sets of a trial) before you return, and say what you kept.
- Open nothing else under ${N}: in particular nothing under ${N}/three_d, ${N}/octa/eval and ${N}/octa/round3 (other experiments keep files there that must not be read).
- If a tool or a safeguard refuses something, do not work around it: say what was refused, in your result.
- Read the clock (date -u) whenever you write a time.`

const CONTACT_SCHEMA = {
  type: 'object',
  properties: {
    result_file: { type: 'string' },
    verdict: { type: 'string', enum: ['a run without networks works as the code stands', 'it works after the small changes I list', 'it needs a decision between the two specifications', 'it does not work and I could not find why'] },
    in_three_sentences: { type: 'string' },
    failures: { type: 'array', items: { type: 'object', properties: { tests: { type: 'string' }, kind: { type: 'string' }, reason: { type: 'string' }, smallest_change: { type: 'string' } }, required: ['tests', 'kind', 'reason', 'smallest_change'] } },
    changes: { type: 'array', items: { type: 'object', properties: { patch: { type: 'string' }, what_for: { type: 'string' }, belongs_to: { type: 'string' } }, required: ['patch', 'what_for', 'belongs_to'] } },
    runs: { type: 'array', items: { type: 'object', properties: { what: { type: 'string' }, outcome: { type: 'string' }, seconds: { type: 'string' }, peak_mb: { type: 'string' }, words: { type: 'string' } }, required: ['what', 'outcome', 'seconds', 'peak_mb', 'words'] } },
    pictures: { type: 'array', items: { type: 'string' } },
    smallest_real_run: { type: 'string' },
    readme_of_a_data_set: { type: 'array', items: { type: 'string' } },
    for_the_merger: { type: 'array', items: { type: 'string' } },
    not_done: { type: 'array', items: { type: 'string' } },
  },
  required: ['result_file', 'verdict', 'in_three_sentences', 'failures', 'changes', 'runs', 'pictures', 'smallest_real_run', 'readme_of_a_data_set', 'for_the_merger', 'not_done'],
}

const MAP_SCHEMA = {
  type: 'object',
  properties: {
    result_file: { type: 'string' },
    in_three_sentences: { type: 'string' },
    conflicts: { type: 'array', items: { type: 'object', properties: { file: { type: 'string' }, hunks: { type: 'integer' }, development_side: { type: 'string' }, port_side: { type: 'string' }, resolution: { type: 'string' } }, required: ['file', 'hunks', 'development_side', 'port_side', 'resolution'] } },
    untrue_after_the_merge: { type: 'string' },
    counts: { type: 'string' },
    merged_total_of_tests: { type: 'string' },
    safety_nets: { type: 'array', items: { type: 'object', properties: { test: { type: 'string' }, meets: { type: 'string' }, the_merge_adds: { type: 'string' } }, required: ['test', 'meets', 'the_merge_adds'] } },
    asks_of_the_specifications: { type: 'array', items: { type: 'object', properties: { ask: { type: 'string' }, state: { type: 'string' }, where: { type: 'string' } }, required: ['ask', 'state', 'where'] } },
    for_the_merger: { type: 'array', items: { type: 'string' } },
    not_done: { type: 'array', items: { type: 'string' } },
  },
  required: ['result_file', 'in_three_sentences', 'conflicts', 'untrue_after_the_merge', 'counts', 'merged_total_of_tests', 'safety_nets', 'asks_of_the_specifications', 'for_the_merger', 'not_done'],
}

const WP_SCHEMA = {
  type: 'object',
  properties: {
    result_file: { type: 'string' },
    branch: { type: 'string' },
    head: { type: 'string' },
    in_three_sentences: { type: 'string' },
    resolved: { type: 'array', items: { type: 'string' } },
    counts: { type: 'string' },
    tests: { type: 'string' },
    formatting: { type: 'string' },
    left: { type: 'array', items: { type: 'string' } },
    for_the_coordinator: { type: 'array', items: { type: 'string' } },
  },
  required: ['result_file', 'branch', 'head', 'in_three_sentences', 'resolved', 'counts', 'tests', 'formatting', 'left', 'for_the_coordinator'],
}

const VERIFY_SCHEMA = {
  type: 'object',
  properties: {
    result_file: { type: 'string' },
    verdict: { type: 'string', enum: ['merge as it is', 'merge after the mends I list', 'do not merge'] },
    in_three_sentences: { type: 'string' },
    findings: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          title: { type: 'string' },
          severity: { type: 'string', enum: ['loses or breaks something', 'says something untrue', 'small'] },
          where: { type: 'string' },
          what: { type: 'string' },
          mend: { type: 'string' },
        },
        required: ['title', 'severity', 'where', 'what', 'mend'],
      },
    },
    checked: { type: 'array', items: { type: 'string' } },
    not_checked: { type: 'array', items: { type: 'string' } },
  },
  required: ['result_file', 'verdict', 'in_three_sentences', 'findings', 'checked', 'not_checked'],
}

const CHECK_SCHEMA = {
  type: 'object',
  properties: {
    result_file: { type: 'string' },
    head: { type: 'string' },
    verdict: { type: 'string', enum: ['merge it', 'do not merge'] },
    findings_closed: { type: 'string' },
    new_findings: { type: 'array', items: { type: 'string' } },
    tests: { type: 'string' },
    reasons: { type: 'string' },
  },
  required: ['result_file', 'head', 'verdict', 'findings_closed', 'new_findings', 'tests', 'reasons'],
}

// ---------------------------------------------------------------------------------------------
phase('Understand')

const [contact, map] = await parallel([
  () => agent(
    `${CONTEXT}

YOUR TASK: the first contact. Before anybody merges, find out by running what happens when the generator of the port and the instrument of the development branch stand in one tree. You make no commit, no branch and no push; what you learn goes into your result, and what you changed to learn it into patch files.

1. A scratch tree. git -C ${REPO} worktree add --detach ${OUT}/wt_contact ${DEV_HEAD}; in it, git merge --no-commit --no-ff ${PORT_HEAD}. Save what git reports under ${OUT}/contact/. Resolve only as far as running needs, and write down each choice: the three source files whose conflict is a paragraph of a docstring; tests/conftest.py, tests/test_packaging.py and MANIFEST.in, where both sides added things (unite them by hand: the merger will read what you did); and for the five documents and CLAUDE.md take the port's file whole for this scratch tree, so that the port's tests of the documents read a page (a failure that comes only from that choice is no finding: list it apart). git add what you resolved, so that git lists every file once. Commit nothing.
2. The tests in the scratch tree, as two processes one after the other with logs under ${OUT}/contact/logs: the tests of the instrument and its measures; then all others. For every failure (group those with one cause): the tests, the reason in a sentence, and its kind: 'by design' (the package has a generator now), 'format' (the exchange format changed under the instrument: roles, keys of the description), 'cached networks' (test networks of the cache directory that no longer load or read differently), 'safety net' (a test of one side over the whole repository meets files of the other side: the list of files that are no Python source, large arrays in sources, type hints, the search for the names of two data sets, packaging, requirements, console scripts), 'scratch' (only from your scratch resolution) or 'other'. For the kinds format, cached networks and safety net: find the smallest change that lets the tests pass without weakening them, try it in the scratch tree, and save it as a patch under ${OUT}/contact/patches/ with a line that says what it is for and whether it belongs to the instrument, to the generator or to the tests. Read the instrument's specification on this moment before you propose one (the six steps, and its sections 2.1 and 2.3).
3. The first contact itself, with the package of the scratch tree. Eyes: 2001 and one more of your choice (not 6001 to 6008, not 9000 to 9023). Presets: plex_3mm, plex_6mm and angiovue_6mm_hd only (D8). Every run in a process of its own that measures the seconds of its steps and its peak (resource.getrusage at its end) and whose address space is limited to 4 GB, so that nothing runs away.
   a. octa.dataset.scene_of(2001, 'fovea', presets.PRESETS['plex_3mm']): a scene, or a refusal, and in whose words (the generator, check_network, build_scene, memory)? If it is refused: find why by reading both sides and the two specifications, try the smallest change that lets it through in the scratch tree (a patch file), and say whether that change is the instrument's, the generator's, or a decision between the two specifications that neither text makes.
   b. With a scene: its counts and notes, its depth cells, the seconds of growth, plan, network and scene; then acquire.acquire(scene, seed) of the nominal scan and labels.labels of the shot, with seconds and peak. Save the picture of every slab as a PNG, and one sheet that shows the slabs beside their lumen labels, under ${OUT}/contact/pictures/ (these are the first pictures that the instrument makes of an eye of the model: the coordinator will show them to the owner of the project, so label the sheet plainly: eye, field, preset, slab; say on it that no preset is fitted).
   c. The same question for the other fields and sizes, each as works or refused with the words, seconds, peak and number of pieces: the fields disc and temporal at 3 mm; fovea at 6 mm with plex_6mm and with angiovue_6mm_hd; a field given by its centre in mm; and each of the 3 mm cases with flow=True. Where the capillary model refuses a field (check_field: the field has to lie on the fine mesh of the eye), say which of the command's named fields can be built on an eye with the default parameters and which cannot.
   d. The command itself, to its end with the closing step: python -m vivarium_eye_vessels.octa.dataset ${OUT}/contact/ds_a --eyes 2001 --presets plex_3mm --fields fovea --scans-per-scene 2, and once more into ds_b with the same arguments; then with --flow and with --keep-networks into folders of their own. Exit codes, seconds, peaks, the list of what was written. Are ds_a and ds_b the same bytes but for times/? Does a kept network have the bytes of capillaries.network called directly and saved with interchange.save? Read the README and the data dictionary of ds_a as a recipient would: which of their sentences are untrue or missing for a data set of grown eyes (list them with the place in octa/dataset.py that writes each)?
   e. Nothing here is a result about realism. Do not measure a picture against a target, do not hold one against a real picture, and write no judgement of how the pictures look beyond what is plainly broken (an empty slab, a picture of one grey, vessels outside the field).
4. The smallest real run for a test. The merger has to replace the test of the refusal by a test of a real run that takes under two minutes and under 2 GB: find the cheapest true one (an eye on the coarse plexus that the port's tests use, a small pattern through params as the instrument's tests set it, a fixture of a grown eye that the port's tests/conftest.py already holds for the session) and give its lines, its seconds and its peak.
5. Before you return: save git diff of the scratch tree against git's own merge as patches, remove the basetemps and the trial data sets but for ds_a (keep its README, data dictionary, tables and JSON files; remove its arrays and pictures if they are more than 50 MB), remove the scratch worktree (git -C ${REPO} worktree remove --force ${OUT}/wt_contact) and say so.
Write your whole result to ${OUT}/contact.json (make the folder) and return its summary. The verdict is about 3a to 3d: 'a run without networks works as the code stands', 'it works after the small changes I list', 'it needs a decision between the two specifications' (then say exactly which decision, with the two readings and what each would cost), or 'it does not work and I could not find why'.`,
    { label: 'contact', phase: 'Understand', schema: CONTACT_SCHEMA },
  ),
  () => agent(
    `${CONTEXT}

YOUR TASK: the map of this merge, by reading. You run no suite (another scout runs the tests in a scratch tree at the same time), you change nothing in the repository and make no worktree: git show, git diff, git log and git merge-tree answer everything, and pytest --collect-only where a count is needed (in ${PORT_WT} for the port, with PYTHONPATH=${PORT_WT}/src; for the development side make an export of ${DEV_HEAD} with git archive under ${OUT}/map/dev_tree and collect there with PYTHONPATH of that tree; remove the export when you are done).

1. The three forms. For each of the eleven conflicted files save the base, the development side and the port side (git show ${BASE}:FILE, ${DEV_HEAD}:FILE, ${PORT_HEAD}:FILE) and git's own merge with its conflict marks (the tree that git merge-tree --write-tree writes holds it) under ${OUT}/three_way/, the slashes of a path written as two underscores.
2. Conflict by conflict (count the hunks of every file): what the development side changed against the base and for what (git log -p ${BASE}..${DEV_HEAD} -- FILE), what the port changed and for what, and the resolution that the rules of this merge ask for. For the code, the tests and MANIFEST.in give the resolved lines. For a document say in a line or two what the merged paragraph has to say, and from which side each part comes; do not write the paragraph.
3. What git merges by itself although both sides changed it (setup.py; look for others with git diff --name-only of each side against the base): read git's result for an entry that stands twice or is gone.
4. Sentences that no conflict marks and that the merge makes untrue. Search the whole tree of the development side (docstrings and texts of src/, docstrings and messages of tests/, docs/, README.rst, CHANGELOG.rst, CLAUDE.md) for every statement that the package has no generator of capillary beds, builds or draws no capillary bed, makes no network of an eye, has rendered no eye of the model, can make no data set of the model's eyes, refuses a run of octa_dataset without networks, that retina.capillaries and retina.wiring do not exist, that something stands 'until a generator' is in the package or has written its first network, and for every number of the exchange format, of tissue.STREAMS, of layers.TRAITS and LAYER_PARAMS and of capillary_anatomy.TARGETS that the port changes (thirteen roles, 'the roles 9 to 12', the keys of the description, 47 streams of which 42, 18 traits, 76 parameters, 53 quantities, and the like). Then the other direction: search the port's tree for every statement that the merge makes untrue because the development side now holds the instrument (that nothing reads a network, that no command or module reads the generator, that the package has no instrument or no model of OCTA, counts of console scripts, of modules, of files). Write the list to ${OUT}/map/untrue_after_the_merge.md, grouped by file: line, the sentence in a few words, why it is untrue of the merged tree, and what the other side says of the same thing (the wording to take). Mark apart the texts that the code writes at run time and that tests hold (the README and the data dictionary of a data set, messages of refusals, KNOWN_MISSES in octa/dataset.py). In your result give the number of places per file and the path.
5. Counts. Every number that a document or a docstring states of the code and that the merge changes: the total of the tests and the counts per file, the minutes, the megabytes of a process, the numbers of parameters, names, streams, roles, quantities, files and console scripts (for the instrument among them the 23 files of FILES_OF_THE_REPOSITORY and the 128 names of PUBLIC, if the merge moves them). For each: where it is stated on each side, which test holds it if one does, and the command that takes it again from a merged tree. The merged total of the tests: collect the test ids on both sides and give the size of their union, with the ids that only one side has counted per file. Write the table to ${OUT}/map/counts.md and give its path and the totals in your result.
6. Safety nets. Each side has tests over the whole repository that will meet the files of the other side: the instrument's (the list of every file that is no Python source and no document, byte copies of files of the cache directory, large arrays and long texts in sources, type hints, the search for the names of the two data sets of the notice over src/ and tests/, that no test of the instrument loads a test file, the tests that read sources of the checkout) and those of packaging (DATA_DIRECTORIES, PACKAGE_DATA, MANIFEST.in, declared requirements, CONSOLE_SCRIPTS); the port's (tests/test_documents.py, its additions to tests/test_packaging.py, tests/reference/). For each say, by reading, whether the other side's files will trip it and what the merge has to add (for example the lines for the port's JSON files under tests/reference/).
7. What the two specifications ask of each other at this moment (instrument: the six steps under 'What changes in the instrument when the port', the list 'What this text asks the capillary specification to say', 2.1, 2.3, 7.1, 10.2, Q16, Q21, Q26, Q29; capillaries: what it says of an instrument model, and its section 1.3): for each ask, is it done on the port branch or on the development branch, and where (for example: does interchange.load of the port refuse a network of thirteen roles; is there a name that says whether the solve of flow is in the package; do the port's documents keep the seeds 9000 to 9023)? What is not done and belongs to this merge, and what belongs to later work?
8. The two findings of the port's last check that go in with the merge (${PORT_CHECK}, new_findings 1 and 2): where each goes, and for the first the lines of a test that gives evaluate one small Field as a far field of one eye under both rules and counts the rows of reach_and_cost (read tests/test_vnv_capillary_report.py of the port for what is cheap there).
Write your whole result to ${OUT}/map.json and return its summary.`,
    { label: 'map', phase: 'Understand', schema: MAP_SCHEMA },
  ),
])
if (!contact || !map) return { lost: 'understand', contact, map }
log(`contact: ${contact.verdict}; map: merged total ${map.merged_total_of_tests}`)
if (contact.verdict === 'it needs a decision between the two specifications' || contact.verdict === 'it does not work and I could not find why') {
  return { stopped: 'the first contact needs the coordinator', contact, map }
}

// THE COORDINATOR STAYS IN THE LOOP HERE. The two scouts run with GO_ON = false and the run returns.
// The rest is launched by a resume of this file with GO_ON = true, when the scouts are read and the
// development branch stands where the merge is to be made (ONTO; ONTO_NOTE says what it gained since the
// scouts ran, and is added to every later prompt). Nothing above this line is changed for a resume.
const GO_ON = true
const ONTO = 'd4504983bb780d7aaad44b41baa673223a5e6e7b'
const ONTO_NOTE = `

THE DEVELOPMENT BRANCH HAS MOVED SINCE THE SCOUTS RAN, AND THE COORDINATOR HAS DECIDED WHAT THEY ASKED (written 22:18 UTC on 5 December 2026). Where this text and this task differ from the paragraphs above, this text holds.
- Where the text above says that the development branch stands at ${DEV_HEAD}, read: it stands at ${ONTO}, pushed. It gained the clean-up of the notice rule: two merge commits (61f1cf8 and 77cf684), which bring in seven commits of that clean-up, and one commit on top (d450498). Fifteen files, none under src/: CHANGELOG.rst, CLAUDE.md, docs/model.md, docs/validation.md, tests/octa_presets_noncommercial.py and ten test files of the instrument (tests/test_octa_acquire.py, test_octa_compose.py, test_octa_dataset.py, test_octa_labels.py, test_octa_motion.py, test_octa_package.py, test_octa_presets.py, test_octa_presets_noncommercial.py, test_octa_randomise.py, test_octa_scene.py). The development side has two tests more for it: 3163 in all, 1792 of the instrument. THE TRIAL MERGE IS MADE ONTO ${ONTO}. The scouts worked against ${DEV_HEAD}: their line numbers on the development side and their counts are of that commit and have shifted in those fifteen files, so find each place by what it says; the three forms under ${OUT}/three_way/ are of ${DEV_HEAD} too, and git's own conflict in a file of the fifteen may differ from them by a few lines. The merged total of the tests is two more than the map's.
- THE RULE OF THAT CLEAN-UP HOLDS FOR EVERYTHING THAT IS WRITTEN IN THIS TASK: no value of angiovue_3mm, triton_3mm or triton_6mm is written out as that preset's outside src/vivarium_eye_vessels/octa/presets_noncommercial.py and the two test files of the notice. A test reads such a value from the table of tests/octa_presets_noncommercial.py (NUMBERS) or from the preset in scope; a document says where the values stand and shows the presets without a notice. The test of that rule (tests/test_octa_presets_noncommercial.py: that no number of the two sets stands outside the files under the notice) reads every text file of the checkout, tracked or not, and takes the name of a field in any case and inside a longer name (so that gain is read in display_gain and top in k_top): it has to pass on the merged tree, a scratch file that you leave in the worktree can fail it, and a line of the port that names one of the three presets beside a number may have to be worded anew, never the test weakened.
- THAT CLEAN-UP IS COMPLETE ON ${ONTO}: nothing more of it is expected while this task runs. All the same THE MEND STAGE of this task looks first whether the development branch (git -C ${REPO} rev-parse ${DEV_BRANCH}) still stands at ${ONTO}; if it has moved, it merges the new head into the trial branch (a merge commit of its own), resolves, takes the counts again, and says what came in. The last check holds that against the development branch as it then stands.
- /usr/bin/time does not exist on this machine. Wherever the text above names it, read the peak of a process with resource.getrusage (the children of a small script that starts pytest and waits for it) or from /proc, as tests/conftest.py does.

THE COORDINATOR'S DECISIONS ON WHAT THE MAP ASKS, beside D1 to D8 (the map: ${OUT}/map.json, 'decisions_that_no_conflict_asks_for' and 'the_seam'):
D9. A RUN THAT GROWS ITS EYES IS MADE WITHOUT FLOW. The capillary model's rule stands: no picture, label or data set is made with the speeds of its solve. So octa_dataset --flow without --networks, and write_dataset and scene_of with flow=True and no networks, are refused as what is wrong with the arguments (the command: a usage error, exit code 2, before anything is made and before an eye is grown), in a sentence that says that rule and that networks which carry a solved flow can still be given. With networks that are given, --flow stays what it is. No branch of the code that cannot be reached any more stays, and none says otherwise; the test that held a generator without a solve becomes the test of this refusal, and the tests with the stand-in generator ask what the command still does.
D10. The port's three sentences that test parts of the real label sets shaped no number of the package are scoped to the numbers of the capillary beds, of which they are true. What the instrument's numbers rest on is said by the Data Use Rules of the development side, which stay as they are.
D11. The terms of the hand tracings of Giarratano et al. are read now (the map found them said in two ways in docs/validation.md, section 1): the article (doi:10.1167/tvst.9.13.5) is published under CC BY 4.0, and the record of the data (Edinburgh DataShare, doi:10.7488/ds/2729) carries the Creative Commons Attribution 4.0 International Public License among its files, beside the depositor agreement of the repository; its two licence files were read on 5 December 2026. Both places say that, in one wording, and the port's sentence that the terms of the record were not read goes.
D12. THE FOURTH BLOCK OF PYTHON OF README.rst NAMES A PRESET WITHOUT A NOTICE: plex_3mm in the place of angiovue_3mm, with the numbers of its comments taken from a run of the block as it is then written, and with its test (every block of the page is run by a test). The first example of the instrument that a reader copies must not be one that the notice covers.
D13. One sentence, where the documents name the eyes of the capillary report: the seeds 9000 to 9023 are kept for the fit and the calibration of the instrument, and no report, panel or check of the capillary model uses them. (By the map's search that is true of both sides today.)
D14. The branch of octa.dataset._generator that says that the package has no generator of capillary beds cannot be reached in the merged tree: it goes with its sentence, and the two modules are imported plainly. The help of --networks and every other text of the command say what a run without networks does now.
D15. THE DESCRIPTIONS THAT THE INSTRUMENT WRITES FOLLOW THE PORT'S FORMAT: the bench phantom of vnv/octa_measures.py and the helper as_format of the tests write 'eye' under 'anat' and 'solved' and 'note' under 'flow', as the port's interchange.validate asks. The map's trial mend (${OUT}/map/resolved/trial_mend.diff) is one way; the form is the merger's, within these bounds: no weight, picture, label or stored digest of the instrument changes; a phantom's speeds are given and not solved by the package, and its note says so; and what a scene says in its notes of a network whose flow is not solved stays TRUE of a phantom whose pieces carry given speeds (the scene reads the speed of every piece whatever 'solved' says: if the note or a sentence of the documents says that such a network is rendered with the full signal of every vessel, it is made to say what is the case, for pieces with and without a speed). The four statements of tests that then fail are replaced by what is true (the map lists them).
D16. What the map proposes under ${OUT}/map/resolved/ (three resolved files, the test of a real small run on eye 7, the test of the fourth block, the far-field test, the lines for the list of files) was tried by its scout and is a start, not a text to paste: each is held against the tree, against D9 and D12 (the proposed test of the fourth block ran the block as it stood), and against the rule of the notice.

THE COORDINATOR'S DECISIONS ON WHAT THE FIRST CONTACT FOUND (written 00:51 UTC on 6 December 2026, after ${OUT}/contact.json; its patches are under ${OUT}/contact/patches/, and it confirmed them on ${ONTO} merged with ${PORT_HEAD}: the patches 01 to 06 and 08, with which all 1,796 tests of the instrument and its measures passed there):
D17. THE DOOR FOR THE PARAMETERS OF AN EYE (the scout's patch 06) GOES IN: the sections plexus, geometry, layers and capillaries of the params are asked of the parameters() of their modules before the directory of a run is prepared, so that a name that a model does not have is a usage error (exit code 2) and leaves nothing. Whatever only a build refuses later (a halo below 0 and the like) ends the command with one sentence (exit code 1) and never with a traceback.
D18. A NETWORK THAT THE COMMAND KEEPS SAYS HOW ITS EYE WAS MADE (the scout's patch 07): the command hands the generator the node table with its provenance. It goes in if the geometry parameters of a params file still reach the geometry exactly as before (the node table has the same numbers; show it), and with a test of the provenance of a kept network. Of the files of a data set only networks/<prefix>.json may change by it.
D19. PIECES LONGER THAN 15 um (the instrument's requirement Q4, which the generator does not meet: 4,020 of 122,240 pieces of one field, up to 22.75 um in the plane and up to 45.9 um where a drawn vessel changes its depth). Nothing of the generator and nothing of how the instrument reads a piece changes in this merge. The README of a data set says the count of its scenes (the rows have segments_over_15um), and the documents list it among what is known and left as built, as a point that the two specifications have to settle: which side splits a long piece.
D20. WHAT A DATA SET OF GROWN EYES SAYS OF ITSELF is made true in a stage of its own after the merge (the scout's list: readme_of_a_data_set of ${OUT}/contact.json). The merge commit keeps every test passing and need not finish those texts.
D21. THE SUITE ON THIS MACHINE RUNS AS THREE PROCESSES: as one process the tests outside the instrument reach 2,758 MB with the port's tests among them, which is more than a process may take here. The three, each below 2 GB by the scout's run: (1) pytest tests/test_octa_*.py tests/test_vnv_octa_*.py; (2) pytest tests/test_vnv_*.py --ignore-glob='tests/test_vnv_octa_*'; (3) pytest tests --ignore-glob='tests/test_octa_*' --ignore-glob='tests/test_vnv_*'. Wherever the text above says two processes, read these three, and measure each. The documents say the three with the numbers of the merger's own run; the job of continuous integration stays one process (its machines have the memory) and .github is not touched.
D22. WHAT THE FIRST PICTURES SHOWED AND IS LEFT AS BUILT, to be listed in the documents among what is known, as plain facts and without a word on realism: at a crossing of two wide vessels in a thin retina the vessel that passes below can leave the slabs of a preset whose cut follows the Zeiss rule, so that pictures and lumen labels show it with a gap, and the record counts lumen outside the slabs; and a network with a solved flow has pieces without a speed (where a part of the beds reaches no vein in what is saved) and pieces at rest.
D23. THE TWO WAYS IN WHICH A DESCRIPTION SAYS ITS FLOW (beside D15): a phantom of the bench says solved False with a note, because its speeds are given. A stand-in of the tests (octa_helpers.as_format) may say solved True, with the keys that the format then asks, only where a test needs a network that says so, to ask the command what it does with one; everywhere else it says solved False with a note. The scout's patches 01 and 02 are one way to it.`
if (!GO_ON) return { stopped: 'the scouts are back; the coordinator reads them and launches the rest', contact, map }

// ---------------------------------------------------------------------------------------------
phase('Merge')

const merged = await agent(
  `${CONTEXT}${ONTO_NOTE}

YOUR TASK: make the trial merge. Two scouts went before you. Read their reports first, in full: ${OUT}/contact.json (what happened when both sides stood in one scratch tree: every failing test with its cause, the patches under ${OUT}/contact/patches/ that let them pass, the first runs of the command on grown eyes, the smallest real run for a test; verdict '${contact.verdict}') and ${OUT}/map.json with ${OUT}/map/untrue_after_the_merge.md and ${OUT}/map/counts.md (every conflict with what each side changed, the sentences that the merge makes untrue, the counts, the safety nets, what the specifications ask). They are a list to work through, not a text to paste: hold each entry against the tree before you act on it, and say in your result where a scout was wrong.
1. From ${REPO}, without touching its working tree: git -C ${REPO} worktree add -b ${TRIAL_BRANCH} ${TRIAL} ${ONTO}. Work only in ${TRIAL}. Make ${OUT}/logs.
2. Only if something has to change on the development side before it can take the port, and the change is true of the development branch alone: a commit for it, before the merge.
3. git merge --no-ff --no-commit ${PORT_HEAD}. The three forms of every conflicted file are under ${OUT}/three_way/.
4. Resolve by the rules and the decisions of this merge.
   - Code and tests: retina/__init__.py, retina/interchange.py, vnv/__init__.py, tests/conftest.py, tests/test_packaging.py, MANIFEST.in. Read what git merged by itself in setup.py: every entry of both sides is there once.
   - The instrument on the format of the port (D1): what the instrument's sources and tests need so that every test of the instrument passes against the port's interchange.py, without weakening one. The stand-in networks and legacy_network stay; the tests that read cached networks are handled as the instrument's specification says for this moment (its six steps, 2.3).
   - The door (D2): the test of the refusal becomes a test of a real, small run of the command or of write_dataset with the modules of the package (under two minutes and 2 GB: say what you measured); the tests with the stand-in generator stay. Every text that the code writes at run time and that the merge makes untrue is made true (messages, the README and the data dictionary of a data set, docstrings of octa/dataset.py), with the tests that hold them.
   - The safety nets of each side over the files of the other (the map lists them): add what they ask, weaken none.
   - The two findings of the port's last check: the test that builds a far field through the report, and the counts held by the test of the documents (D5).
   - The six documents (CHANGELOG.rst, CLAUDE.md, README.rst, docs/model.md, docs/validation.md and the docstrings that conflict): resolve every conflict so that both sides' content stays and every count that a test holds is right. A second worker goes through the documents after you, sentence by sentence, for what no conflict marks: you need not rewrite paragraphs that git merged by itself, but leave no conflict mark and nothing that a test of the merged tree refuses. The entry of CHANGELOG.rst for this merge is yours.
5. black --check and isort --check on the whole tree, git diff --check, the reStructuredText of README.rst and CHANGELOG.rst (docutils, reporting from warning level up).
6. The whole suite, as processes one after the other with logs under ${OUT}/logs (merge_instrument.log, merge_rest.log), each under /usr/bin/time -v. Every test passes; say what was skipped and why (the caches of the real data and of the test networks are present on this machine, so nothing that needs them is skipped). Give for each process its number of tests, its minutes, the load beside them, and its peak.
7. Commit the merge: one merge commit whose parents are the tip of ${TRIAL_BRANCH} before the merge and ${PORT_HEAD}. Its message says what comes in, how the eleven files were resolved in a few lines, and what the merge needed beyond that.
Write your whole result to ${OUT}/merge.json: file by file how each conflict was resolved; what the instrument needed on the port's format; the door and its test; the safety nets; the counts with the command of each; the tests with their last lines, minutes, load and peaks; what you left for the documents; what you did not do. Return its summary; under for_the_coordinator, anything that the owner of the project should decide or know.`,
  { label: 'merge', phase: 'Merge', schema: WP_SCHEMA },
)
if (!merged) return { lost: 'merge', contact, map }

const texts = await agent(
  `${CONTEXT}${ONTO_NOTE}

YOUR TASK: what a data set of grown eyes says of itself. The trial merge is the commit ${merged.head} on ${TRIAL_BRANCH} (worktree ${TRIAL}; work there, and commit on top of it: the merge commit is not rewritten). A RESTART OF THE MACHINE CUT THE WORKER BEFORE YOU at about 04:43 UTC on 6 December 2026, some forty minutes into this very task, before it had committed anything or written a result. What it left: uncommitted changes in the worktree to src/vivarium_eye_vessels/octa/dataset.py and tests/test_octa_dataset.py (git diff shows them: about 340 and 410 lines), and its trials and logs under ${OUT}/texts_work (data sets written before and after, a small params file, logs). You did not write any of it and nobody has checked it. Begin by reading the task below whole; then read that diff critically against it, point by point: keep what is right, mend what is not, and give back what you cannot stand behind (git checkout -- <file> gives a file back as the merge commit has it). Commit only what you have held yourself by the tests and the readings that the task names, and say in your result what you took over from the worker before you and what you wrote yourself. Stray folders of its test runs under ${OUT}/texts_work may be removed once you have looked into them. With it the command octa_dataset grows the eyes of its scenes, so a data set of eyes of the model can be made for the first time, and its README and its data dictionary were written when every network was given. The first contact read both as a recipient would and lists, with the place in src/vivarium_eye_vessels/octa/dataset.py that writes each, what is untrue, missing or superfluous for grown eyes: ${OUT}/contact.json, readme_of_a_data_set (ten points and an eleventh on docstrings, comments and the help of the command), with ${OUT}/contact/ds_a as the data set that it read. Read ${OUT}/merge.json first for what the merger already changed there.
Work through the points, each held against the tree before you act on it:
1. The units of what a description says of its eye. The columns anat_<name> and trait_<name> of the table of the eyes carry numbers in the units of the model that made the network: for a grown eye the traits of the individual eye that the growth engine drew (factors, ratios, a count, lengths in mm) and the traits of the layer model (um where anatomy is, degrees, uL per minute). The first paragraph of the data dictionary and the two column entries say what is true, and say where each name is explained (the modules of the package that define them). Do not add a table of every name: one true rule, and the names of the modules.
2. The sentence on the flow where networks carry one: it says what the rows count (pieces without a speed are rendered with their full signal; pieces at rest give none), not 'every vessel'. By D9 a data set of grown eyes carries no flow, and its README says so in the words that stand.
3. The fields: what is known of a picture away from the fovea, said from the documents of the capillary beds as the merged tree has them (where its report measured the beds, and that less is known there), without 'only'; and the sentence on the fixation offset by case, for networks that are given and for eyes that are grown.
4. What the pictures are: for grown eyes, with which parameters the eyes and their networks were made (the defaults, or the sections of a params file), by which rule a network draws the node table, that the number of an eye is its seed, and a wording that is right for one scene and for many.
5. What the pictures are not, and what they have seen of test data: every one of the 21 known misses is the instrument's and was found on a stand-in, and none was measured on a network of the capillary model of the package: say that. Say in a sentence or two what the model of the vessels itself is known to miss, by pointing to where the documents of the package list it; and of the numbers of the growth engine, of the layer model and of the capillary model what the merged documents say of their sources and of test parts, no more (D10).
6. The pieces that are longer than 15 um: one sentence with the count of the run, from the rows (D19). And one sentence where two slabs of a scan can have the same picture (no lumen and no noise zone between their bottoms).
7. The docstrings, the comments and the help of the command that still say that the package has no generator, as far as the merger left one.
THE RULES FOR THESE TEXTS (CLAUDE.md, Dataset Rules): every number of a README is computed from the run, from the rows or from constants of the modules; it holds no path of the machine, no address of a repository and no commit; the tests read its sentences, so a changed sentence has its test changed with it and a new sentence gets one; the layout of the data set (file names, columns, units, pixel values, names and definitions of labels) does NOT change: this stage changes words, not what is written. Keep every change local to the sentence it mends: another branch is adding a section of its own to this README and to the data dictionary, and a restructured text would collide with it. A data set of networks that are given must read as it did, but for the points above that hold for it too.
Then: black --check, isort --check, git diff --check; tests/test_octa_dataset.py whole, the test of the rule of the notice, and one run of the command on a grown eye (plex_3mm, the small pattern of the tests or the fovea at 3 mm) whose README and data dictionary you read once more as a recipient: give the sentences that changed, as they are written for that run. One commit, or one per point.
Write your whole result to ${OUT}/texts.json: point by point what you changed, with the sentence before and after; the tests; what you left and why. Return its summary.`,
  { label: 'data-set-texts', phase: 'Merge', schema: WP_SCHEMA },
)
if (!texts) return { lost: 'data-set-texts', contact, map, merged }

// ---------------------------------------------------------------------------------------------
phase('Documents')

const documents = await agent(
  `${CONTEXT}${ONTO_NOTE}

YOUR TASK: the documents of the merged tree. The trial branch ${TRIAL_BRANCH} stands at ${texts.head} (worktree ${TRIAL}; work there, and commit on top: no commit is rewritten): the merge commit ${merged.head}, and on top of it the commits that made the README and the data dictionary of a data set of grown eyes true (${OUT}/texts.json). The merger resolved the conflicts and made every test pass; what no conflict marks in the documents is yours. Read first: ${OUT}/merge.json (what the merger did and measured, and what was left for you), ${OUT}/texts.json (which run-time texts changed: the documents that quote or describe them follow), ${OUT}/map/untrue_after_the_merge.md and ${OUT}/map/counts.md (a scout's lists of the sentences that the merge makes untrue and of the counts: a list to work through and to hold against the tree, not a text to paste), and ${OUT}/contact.json (what the first runs of the command on grown eyes did, with seconds and megabytes).
1. Sentence by sentence through the scout's list, and then by your own search, since the scout may have missed some: CLAUDE.md, README.rst, CHANGELOG.rst (the entry of this merge only: earlier entries are history and stay), docs/model.md, docs/validation.md, and every docstring and comment of src/ and tests/. A sentence that the merge made untrue is written so that it is true of the merged tree, in the words that the other side's documents use for the same thing where they have them. What the instrument's documents say of realism stays as strict as it was (D3): the package can now render eyes of the model; no preset is fitted, no rule of a label calibrated, no report against real pictures made, nothing seen by a panel, and what a test renders says nothing about realism. Say exactly what stands and no more.
2. CLAUDE.md as a whole, read as someone who knows neither branch: the overview, the commands with their counts, the architecture (the modules of retina/ in one order, with what reads what), the data structure, the rules. It has to be one text about one package, not two laid side by side. It says nowhere that something is not built which the tree holds, or that something exists which the tree does not hold. Every path, command, name and number in it is that of the tree.
3. Counts (D5): every count of the scout's table and of your own search, taken again from the merged tree with its command; the total of the tests and the counts per file in CLAUDE.md, docs/model.md and docs/validation.md are held by the test of the documents (the merger may have done this: check it, and that the test fails when a count is wrong). The paragraph of CLAUDE.md and of README.rst on the time and the memory of the suite states the merger's measured numbers (${OUT}/logs), each as what it is: of one run on this machine.
4. The rules of the package for a document: nothing about how the work was organised, no development tool, no AI product, no person by 'he' or 'she', no number of the three presets under the notice outside their module, no image of a real data set. The notice of the three presets is repeated nowhere.
5. black --check and isort --check if you touched a Python file, git diff --check, the reStructuredText of README.rst and CHANGELOG.rst, and the tests that read documents or sources: tests/test_documents.py, tests/test_packaging.py, tests/test_octa_package.py, tests/test_octa_presets_noncommercial.py, tests/test_vnv_octa_measures.py, tests/test_octa_dataset.py, and any other test that your changes touch (a docstring is a change of a source: if you changed one under src/, run the tests of that module).
One commit, or one per document. Write your whole result to ${OUT}/documents.json: for every document how many sentences you changed and the ten most important with before and after; the counts with their commands; the tests with their last lines; what you left and why. Return its summary.`,
  { label: 'documents', phase: 'Documents', schema: WP_SCHEMA },
)
if (!documents) return { lost: 'documents', contact, map, merged, texts }

// ---------------------------------------------------------------------------------------------
phase('Verify')

const VERIFY_HEAD = `${CONTEXT}${ONTO_NOTE}

THE TRIAL BRANCH ${TRIAL_BRANCH} stands at ${documents.head} (worktree ${TRIAL}: do not change it, and run nothing in it that writes into it): the merge commit ${merged.head}, whose second parent should be ${PORT_HEAD}, then the commits for what a data set of grown eyes says of itself (up to ${texts.head}), then the commits for the documents. The three forms of every conflicted file as they were before anybody resolved them are under ${OUT}/three_way/. You made none of this and you mend none of it: you find what is wrong with it. Do your own work first; only when you have your findings open the workers' own reports (${OUT}/contact.json, ${OUT}/map.json, ${OUT}/merge.json, ${OUT}/texts.json, ${OUT}/documents.json) and hold what they claim against what you found (a claim that you could not confirm is a finding). A finding has a place (file and line or commit), what is wrong, and the smallest mend. If you are not sure that something is wrong, say what you would need to know, under not_checked. Verdict: 'merge as it is', 'merge after the mends I list', or 'do not merge'.`

const [content, behaviour] = await parallel([
  () => agent(
    `${VERIFY_HEAD}

YOUR SIDE: what the merge holds.
1. The history: the commits of ${TRIAL_BRANCH} on ${ONTO}, that there is one merge commit with ${PORT_HEAD} as its second parent, and that every commit ends with the two required lines. For EVERY file of the three trees (base ${BASE}, development ${ONTO}, port ${PORT_HEAD}) and of the head: where only one side changed a file and the merge had no reason to touch it, the head has that side's file, byte for byte; where neither did, the base's; list the files that differ from both sides, each with the reason. Do this by a script over git ls-tree, not by eye, and keep the script and its output under ${OUT}/verify_content/.
2. For the files that git merged by itself: make git's own merge of the three forms again (git merge-file -p) and hold the head against it; read the result for an entry that stands twice or is gone.
3. For the eleven files resolved by hand: every hunk that the development side changed against the base, and every hunk that the port changed, is in the head, or is replaced by a sentence that says both things and is true. Go hunk by hunk (git diff base..side -- FILE), and for a document say in your result how many hunks each side had and how many you found unchanged, merged into a new sentence, or missing.
4. Every file outside the eleven that the head changes against BOTH sides (the instrument's sources and tests that follow the port's format, the data-set module and its tests, the safety nets): does each change belong to this merge, is a test weakened, dropped or skipped anywhere (hold the test ids of the head against the union of the ids of both sides: collect them; an id that is gone needs a reason and a successor)?
5. The documents as one text: CLAUDE.md, README.rst, docs/model.md, docs/validation.md and the entry of CHANGELOG.rst, read as someone who knows neither branch. Search them and every docstring yourself for a sentence that the merge makes untrue (that the package has no generator, builds no capillary bed, makes no network of an eye, has rendered no eye, can make no data set of the model's eyes; that nothing reads a network; a number of the format, of the streams, of the traits or of the tests that is no longer that of the tree). Check every number against the tree (count tests with pytest --collect-only -q per file; count parameters, names, columns and roles where a sentence states them). Does a document claim more than stands: a fit, a calibration, a comparison with real pictures, a statement about realism of the rendered eyes?
6. The whole diff of the head against each parent, searched for: a name of a development tool or of an AI product, a word on how the work was organised, 'he' or 'she' for a person, a file or an array from the ROSE sets or from the raw research volume, a NEW copy of a number of the three presets under the notice outside their module and the two test files of the notice (the copies that ${ONTO} already has are another task's), the seeds 9000 to 9023 or 6004 to 6008 in a test, an example or a document.
7. The files that nobody touches (rule 6) are byte for byte those of ${ONTO}.
Write your whole result to ${OUT}/verify_content.json and return its summary.`,
    { label: 'verify:content', phase: 'Verify', schema: VERIFY_SCHEMA },
  ),
  () => agent(
    `${VERIFY_HEAD}

YOUR SIDE: what the merged tree does.
Work in a worktree of your own at the head: git -C ${REPO} worktree add --detach ${OUT}/wt_behaviour ${documents.head} (remove it with git worktree remove when you are done, and say so).
1. Build the source distribution and from it the wheel, as the job of continuous integration does (python -m build in a virtual environment of its own under ${OUT}/build_env if /opt/vev has no 'build'; the package registries are reachable). Hold the wheel's file list against the tree: every file that is no Python module and that the package reads or ships is in it (PACKAGE_DATA, MANIFEST.in).
2. Install the wheel without its dependencies into a folder of its own (pip install --no-deps --target ${OUT}/wheel_site dist/*.whl) and run the WHOLE suite of the merged tree with the package of the wheel and not of the tree: PYTHONPATH=${OUT}/wheel_site, from the worktree, as processes one after the other with logs under ${OUT}/logs (wheel_instrument.log, wheel_rest.log), each under /usr/bin/time -v. First show, by printing vivarium_eye_vessels.__file__ under that PYTHONPATH from inside the worktree, that the wheel's copy is the one imported. Every failure is a finding unless you show that the test cannot pass with an installed package by its nature (then say which, and whether the test says so itself).
3. Outputs unchanged, each compared as bytes but for what holds a time or a version:
   - the shipped model: simulate run of src/vivarium_eye_vessels/model_specifications/model_spec.yaml with SDL_VIDEODRIVER=dummy, once with the wheel's package and once with the package of ${ONTO} (the checkout at ${REPO}, read only: PYTHONPATH=${REPO}/src);
   - vessel_dataset with two seeds and one field, with the package of ${ONTO} and with the merged one;
   - a network of the generator: one field of one eye (not of the seeds 6001 to 6008 or 9000 to 9023) built and saved with the package of ${PORT_HEAD} (PYTHONPATH=${PORT_WT}/src) and with the merged one: the four files are the same bytes;
   - the instrument: octa_dataset on networks that are given (the stand-ins that its tests build; write them once with a helper of tests/octa_helpers.py in the form that each tree reads), with the package of ${ONTO} and with the merged one: the pictures and the labels are the same bytes. If the two trees cannot read the same network files because the format changed, say exactly what differs between what they read and compare the pictures and labels of the same vessels all the same. Name the tests of the merged tree that hold digests of pictures and labels and show their lines in the log.
4. The door: python -m vivarium_eye_vessels.octa.dataset on one grown eye without --networks, with plex_3mm, the field fovea and two scans, from the wheel's package, to its end with the closing step: exit code, seconds, peak. Twice, into two folders: the same bytes but for times/. Read its README and data dictionary as a recipient would: is every sentence true of a data set of grown eyes, does every number in it follow from the run? And the refusals that should still be refusals: a field that the capillary model cannot build, --flow where it cannot be solved, --legacy-networks with networks of the format: each ends with the exit code and the sentence that CLAUDE.md gives, and leaves the directory as it was where CLAUDE.md says so.
5. Every console script of setup.py starts (--help) from the wheel's package; python -m of each as CLAUDE.md gives it.
6. The time and the memory: minutes and peak of each process of the suite, at what load (uptime before and after); hold them against what CLAUDE.md and README.rst of the head say.
Do not measure a rendered picture against a target and do not hold one against a real picture (D3). Keep scripts and outputs under ${OUT}/verify_behaviour/; remove the wheel site, the build environment, the basetemps and the trial data sets before you return. Write your whole result to ${OUT}/verify_behaviour.json and return its summary.`,
    { label: 'verify:behaviour', phase: 'Verify', schema: VERIFY_SCHEMA },
  ),
])
if (!content || !behaviour) return { lost: 'verify', contact, map, merged, texts, documents, content, behaviour }

const n_findings = content.findings.length + behaviour.findings.length
if (n_findings === 0 && content.verdict === 'merge as it is' && behaviour.verdict === 'merge as it is') {
  return { contact, map, merged, texts, documents, content, behaviour, head: documents.head, verdict: 'merge it', mended: null, checked: null }
}

// ---------------------------------------------------------------------------------------------
phase('Mend')

const mended = await agent(
  `${CONTEXT}${ONTO_NOTE}

YOUR TASK: mend what two independent readers found in the trial merge.
The trial branch ${TRIAL_BRANCH} stands at ${documents.head} (worktree ${TRIAL}; work there): the merge commit ${merged.head} and the commits for the documents. The workers' reports: ${OUT}/merge.json, ${OUT}/texts.json, ${OUT}/documents.json, and the scouts' ${OUT}/contact.json and ${OUT}/map.json. The readers' reports, in full: ${OUT}/verify_content.json (what the merge holds; ${content.findings.length} findings, verdict '${content.verdict}') and ${OUT}/verify_behaviour.json (what the merged tree does; ${behaviour.findings.length} findings, verdict '${behaviour.verdict}'). The three forms of the conflicted files: ${OUT}/three_way/.
For every finding: make it again yourself first. If it is real, mend it in the smallest way, by the rules and the decisions of this merge; if it is not, say why in a sentence that the reader could check. A mend goes into a commit on top (no commit is rewritten); documents and counts follow what you changed. Then black, isort, git diff --check, the tests of what you touched, and the whole suite as processes one after the other with logs under ${OUT}/logs (mend_instrument.log, mend_rest.log).
Write your whole result to ${OUT}/mend.json: finding by finding what you did and how you saw that it is closed. Return its summary ('resolved' lists the findings, 'left' those you did not mend and why).`,
  { label: 'mend', phase: 'Mend', schema: WP_SCHEMA },
)
if (!mended) return { lost: 'mend', contact, map, merged, texts, documents, content, behaviour }

const checked = await agent(
  `${CONTEXT}${ONTO_NOTE}

YOUR TASK: the last look before the coordinator moves the development branch to the trial branch. You change nothing.
The trial branch ${TRIAL_BRANCH} stands at ${mended.head} (worktree ${TRIAL}): the merge commit ${merged.head}, the commits for the documents up to ${documents.head}, and the mends on top. The readers' findings: ${OUT}/verify_content.json and ${OUT}/verify_behaviour.json. What the mender says it did: ${OUT}/mend.json.
1. Finding by finding: is it closed? Make it again (the reader's own script where there is one, under ${OUT}/verify_content/ or ${OUT}/verify_behaviour/). A finding that the mender called not real: is the reason right?
2. What the mends changed (git diff ${documents.head} ${mended.head}): does each change belong to a finding, and does it break none of the rules and decisions of this merge?
3. The suite: read the mender's logs; run again the test files that the mends touched and, if a mend touched code under src/, the whole suite as processes one after the other.
4. black --check, isort --check, git diff --check; the files that nobody touches are those of ${ONTO}; every commit on ${ONTO} ends with the two required lines; the test ids of the head hold every id of both sides or its named successor.
5. One run of the door from the tree (python -m vivarium_eye_vessels.octa.dataset on one grown eye without --networks, plex_3mm, fovea, one scan): it ends with exit code 0.
Write your whole result to ${OUT}/check.json and return its summary. Verdict: 'merge it' or 'do not merge', with the reasons.`,
  { label: 'check', phase: 'Mend', schema: CHECK_SCHEMA },
)
if (!checked) return { lost: 'check', contact, map, merged, texts, documents, content, behaviour, mended }

return { contact, map, merged, texts, documents, content, behaviour, mended, checked, head: mended.head, verdict: checked.verdict }
}
