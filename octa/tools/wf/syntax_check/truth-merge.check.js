async function __wf(agent, parallel, pipeline, phase, log, args, budget, workflow) {
const meta = {
  name: 'truth-volume-onto-merged-tree',
  description: 'Bring the truth in depth (wip/truth-volume) into the development branch that now holds capillary beds and instrument: scout the contact and map the conflicts, merge on a trial branch, apply the rulings, pilot on the package\'s own eyes, count the faults of depth, bring the documents up, verify from two sides, mend, check',
  phases: [
    { title: 'Understand', detail: 'two scouts side by side: the truth on a network that the package grows; a map of conflicts, stale sentences, counts' },
    { title: 'Merge', detail: 'trial branch off the development branch: eight files resolved, a run without networks writes the truth, whole suite' },
    { title: 'Rulings', detail: 'the coordinator\'s rulings 16 to 20 as commits on top; the specification\'s addendum' },
    { title: 'Pilot', detail: 'package F: eight scenes of the package\'s own eyes written and read back by the README alone; sizes, times, reach, crossings, faults' },
    { title: 'Faults', detail: 'package G: each fault of depth is 0, or a column and a sentence' },
    { title: 'Documents', detail: 'one text about one package: every sentence the merge made untrue, every count' },
    { title: 'Verify', detail: 'two independent readers: what the merge holds, and what the merged tree does' },
    { title: 'Mend', detail: 'mend what the readers found, then a last check' },
  ],
}

// No args: everything is written in, so that a resume retypes nothing.
const N = '/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad'
const REPO = '/home/user/vivarium_eye_vessels'
const DEV_BRANCH = 'claude/vivarium-simulation-modernize-ibx4a5'
const DEV_HEAD = '4f50622c3b2e1a1f362579bcbecd9c870dd9ec66'
const TRUTH_BRANCH = 'wip/truth-volume'
const TRUTH_HEAD = '10b24aa81432c3b0d124e6e900c1bbd7a115b73c'
const BASE = '128277c36d64'
const OUT = N + '/merge_truth'
const TRIAL = N + '/wt/merge_truth'
const TRIAL_BRANCH = 'wip/merge-truth'
const TRUTH_WT = N + '/wt/truth_volume'
const TV = N + '/truth_volume'
const SPEC = N + '/three_d/spec_truth/truth_volume_spec.md'
const ADDENDUM = N + '/three_d/spec_truth/truth_volume_spec_addendum_1.md'
const SEEDS = N + '/three_d/seeds'

if (DEV_HEAD.startsWith('<')) {
  return { lost: 'DEV_HEAD is not set: put the head of the development branch into the script before it is launched' }
}

const TRAILERS = `Commit messages are in the imperative, say what changed and why, and end with exactly these two lines:
[Left out of this copy: the line that names the co-author of a commit.]
Claude-Session: https://claude.ai/code/session_01U4Qk2Zw65JYjTrDCWeGrpE`

const CONTEXT = `THE PROJECT
The package vivarium_eye_vessels (repository ${REPO}; its CLAUDE.md is in your context: it is the one of the development branch) simulates the development of the blood vessels of the healthy human retina. Its development branch now holds three parts that were built apart: the grown eye, the capillary beds with the depth of every vessel, and a model of an OCT angiography (OCTA) instrument whose command octa_dataset grows eyes and writes scans with exact 2D labels. A fourth part was built on a side branch before the capillary beds were merged: THE TRUTH IN DEPTH, a label for every voxel of a scene (how much of it is lumen, of which vessel kind, bed and layer), with the crossings of arteries and veins and what each scan could show, written with every data set. The owner of the project expects simulated data to matter most for 3D tasks, where people can hardly label the truth; this is the product that answers that. This task brings the truth in depth into the development branch, where for the first time it meets networks that the package grows itself, and then measures it on the package's own eyes. Nothing is pushed by anybody in this task and no pull request is made: the coordinator moves the development branch and pushes, after the last stage.

THE TWO SIDES
- The development branch ${DEV_BRANCH} at ${DEV_HEAD} (checked out at ${REPO}: NEVER touch that checkout, not its files, not its index, not its branch). Since the merge base ${BASE} it gained the stricter reading of the notice rule for numbers and the merge of the capillary beds: retina/bed_params.py, beds.py, capillaries.py, fields.py, nerve_fibre.py, places.py, wiring.py, vnv/capillary_report.py, the exchange format with TWELVE roles (retina/interchange.py), and a command octa_dataset that, without --networks, grows the eye of a number, has the capillary model build the field of every scene and scans it without a solved flow.
- The truth in depth ${TRUTH_BRANCH} at ${TRUTH_HEAD} (worktree ${TRUTH_WT}: read it, change nothing in it). 18 commits on ${BASE}: octa/tubes.py (the rule that draws a piece of vessel as a tube into voxels), octa/truth.py (the truth of a scene, the instrument's cells beside it, what a scan could show, the crossings, measures), a much changed octa/dataset.py (scenes.parquet, crossings.parquet, truth/, cells/, shown/, the four files of a network always written, --keep-networks gone, the closing step holding digests), tests (tests/test_octa_tubes.py, test_octa_truth.py, a much changed test_octa_dataset.py), documents. It was built in five packages, each read by someone who did not build it, reviewed against its specification and as a user, mended and checked: the check says 'ready with small fixes' (${TV}/check.json; the mend: ${TV}/fix.json; the reviews: ${TV}/review_specification.json and review_use.json). It was built against the exchange format of the base, which has THIRTEEN roles, and has never read a network of the capillary model.
- The specification of the truth in depth: ${SPEC} (1,415 lines; read the sections you need, found by their headings: 1 the grid, 2 what a voxel holds, 3 the rule, 4 what has to agree, 5 what a scan could show, 6 the crossings, 7 the files, 8 the code, 9 the tests, 10 what waits, 11 the notice, 12 the work with its packages A to G, 17 not settled, 18 the owner's questions). The coordinator's rulings on it: ${TV}/RULINGS_OF_THE_COORDINATOR_0617.md (1 to 15) and ${TV}/RULINGS_OF_THE_COORDINATOR_0854.md (16 to 21). Where a ruling and the specification differ, the ruling holds.
- A trial merge in memory (git merge-tree --write-tree --name-only ${DEV_BRANCH} ${TRUTH_BRANCH}, made by the coordinator against the trial branch of the capillary merge) names eight files that git cannot merge by itself: CHANGELOG.rst, CLAUDE.md, README.rst, docs/model.md, docs/validation.md, src/vivarium_eye_vessels/octa/__init__.py, src/vivarium_eye_vessels/octa/dataset.py, tests/test_octa_dataset.py. Git merges tests/octa_helpers.py, tests/test_octa_package.py, tests/test_octa_presets_noncommercial.py and tests/test_packaging.py by itself; what it made of them has to be read all the same.

WHAT THE COORDINATOR HAS DECIDED FOR THIS MERGE
T1. Each side holds the reviewed form of what is its own. The development side: the exchange format with twelve roles, retina/ and the capillary model, the door of octa_dataset that grows eyes (what a run without --networks does, what it refuses before an eye is grown, --flow, the sections of a params file), the stricter reading of the notice rule and the wording that it gave five files. The truth side: octa/tubes.py, octa/truth.py, scenes.parquet and crossings.parquet, truth/, cells/ and shown/, the network files that are always written, the closing step with its digests, the section 'Networks' of the data dictionary, the section 'The truth in depth' of a data set's README.
T2. In the merged tree a data set of grown eyes holds the truth in depth: a run without --networks grows the eye, has the capillary model build the network of every scene, writes its four network files, its truth and cells, and for every scan what it showed. That is new behaviour of the merged tree, made true by the merge and held by a test of a real, small run (under two minutes and under 2 GB on this machine).
T3. The truth reads a role through the tables of the exchange format and never by its number or its name, as the instrument does. Whatever of the truth side assumed thirteen roles follows the twelve of the development side; no role table is copied.
T4. A grown eye is scanned without a solved flow, as the development side decided: the truth has no array of speed (specification, section 10), and nothing of this merge solves a flow.
T5. Nothing is fitted, calibrated or compared in this task. No number of a preset, of the randomiser, of a label rule or of the capillary model changes. The documents go on saying that no preset is fitted, no label rule calibrated, no report against real pictures made, and nothing of the instrument seen by a panel; of the truth in depth they say what it is and what it is not (specification, section 10), and that it shows and counts the faults of depth of the eyes and mends none.
T6. Every count that a document states of the code is taken again from the merged tree and is held by tests/test_documents.py where that test reads the form. CHANGELOG.rst states a count as of its entry and is not held.
T7. The trial branch is ${TRIAL_BRANCH}, made off ${DEV_HEAD}. On it: ONE merge commit with the parents (${DEV_HEAD}, ${TRUTH_HEAD}), whose tree passes the whole suite; then the commits of the rulings, of package G and of the documents on top. No commit is rewritten. Whatever the merge needs beyond resolving conflicts is in the merge commit and named in its message.
T8. A test that this task adds takes under two minutes and under 2 GB on this machine.
T9. The pilot (package F) uses the eight eyes of the capillary report, 2001 to 2008, whose beds the package's documents already measure; it grows no other eye. No run, test, example or document of this task uses a seed of 6001 to 6032, of 9000 to 9023, or of the ranges that the register of seeds keeps free for the second 3D experiment (${SEEDS}/seeds_register.md, last section: 444001 to 444999, 385001 to 385100, 558001 to 558200, 366001 to 366050).
T10. Three presets of the instrument carry a notice of their own (angiovue_3mm, triton_3mm, triton_6mm: Data Use Rules of CLAUDE.md). Write no new copy of one of their numbers outside their module and the two test files of the notice. A scene of one of the three may be written and measured (sizes, times, counts are numbers and may be reported); no picture, array or label of such a scene goes into a document, a figure or a result that is shown: every picture is of plex_3mm, plex_6mm or angiovue_6mm_hd.
T11. Format version 1 of an OCTA data set stays: no data set has been passed on. A column or a sentence that this task adds is described in the data dictionary and held by its tests.
T12. A thing that the merge of the capillary beds saw and left for this task (${N}/merge_port/mend.json, for_the_coordinator, its fifth point, with ${N}/merge_port/mend_work/below_the_slabs.py and below_the_slabs.json): in eye 2001, in the 3 mm field temporal of the fovea whose centre lies at (-3.96, 4.33) mm, a drawn artery of 47 um radius passes below another drawn vessel with its axis 166 um deep, and 19 of its pieces, within 0.2 mm of (-4.18, 3.93) mm, reach up to 3.5 um below the surface RPE of the layer model. docs/model.md, section 10, says of that region that wide drawn vessels lie below the inner retina; it does not say that one reaches below the pigment epithelium. The pilot (package F) counts lumen below the surface RPE as a fault of depth of its own in every scene (voxels, share of the voxels with lumen, the deepest reach in um, one place), and makes that scene of eye 2001 one of its eight if a preset takes the field. The documents stage says it in section 10 of docs/model.md in one or two sentences with the pilot's numbers, as a limit that is known and not mended. Nothing of this task changes a depth of a vessel.

THE RULES OF THIS TASK
1. Nothing of either side is lost. Where both sides changed the same lines of a document, both things that they say stay. A sentence that counts or lists is written anew so that it is true of the merged tree.
2. No test is dropped, weakened or skipped; a test whose statement the merge makes untrue is replaced by the test of what is true now.
3. The merge changes nothing but what the merge needs. No clean-up on the way, no rewording of sentences that the merge leaves true.
4. No existing output changes, on either side: the eyes are the eyes they were (tests/test_retina_engine.py holds seed 11), a network of the capillary model is the network it was at ${DEV_HEAD} (its reference tests hold eyes), the pictures and 2D labels of the instrument are the bytes they were (its tests hold digests), and the truth, cells, shown and crossings of a stand-in network are the bytes they were at ${TRUTH_HEAD} (tests of the truth hold digests), except where a ruling changes a row and says so.
5. The rules of the package hold (CLAUDE.md): Python 3.11 to 3.13; type hints on every function; black with line length 94 and isort with the black profile (/opt/vev/bin/black, /opt/vev/bin/python -m isort); code and documents say nothing about how the work was organised and name no development tool and no AI product; people whose pronouns are not known are 'they'; no image or label of the ROSE data sets and nothing derived from the raw research volume (figshare 30334420) but cited numbers; the test of the notice rule has to pass on the merged tree; no composite realism score.
6. Not to be touched, by anybody: CODEOWNERS, everything under .github/, update_readme.py, environment.sh, artifact_requirements.txt, LICENSE, .zenodo.json, __uri__ and __license__ in __about__.py, the classifiers of setup.py.
7. ${TRAILERS}

MACHINE AND PLACES
- Four cores and 15 GB of memory, shared with other long jobs. Run one process at a time, at nice 15 (nice -n 15 ...), and keep every process under about 2.2 GB. Run the suite as processes one after the other, each with a log file, by the three commands that CLAUDE.md of the development branch gives (the instrument and its measures; the other validation tests; everything else); measure the peak of each with a small wrapper that prints ru_maxrss of its child (/usr/bin/time is not on this machine). A part takes 10 to 45 minutes under load.
- Python for everything: /opt/vev/bin/python, with PYTHONPATH=<your tree>/src SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1, and -p no:cacheprovider and a --basetemp under your own folder for pytest (remove the basetemp when the run is read). The package in /opt/vev is an old installed state of the package, so without PYTHONPATH you would not test your tree; the console script octa_dataset of /opt/vev is not the tree's: call python -m vivarium_eye_vessels.octa.dataset.
- The cache of the real data and of the test networks is ~/.cache/vivarium_eye_vessels: read it through the package and its tests only, change nothing in it, copy nothing out of it.
- Write under ${OUT} and in the worktree your stage names, nowhere else. Check df -m ${N} before anything large: below 9,500 MB free, write nothing large and say so in your result. Remove what you no longer need (temporary folders of pytest, built environments, data sets of a trial) before you return, and say what you kept.
- Open nothing else under ${N}: in particular nothing under ${N}/three_d but the specification, its addendum and ${SEEDS}; nothing under ${N}/octa/eval, ${N}/octa/round3 and ${N}/octa/data (other experiments keep files there that must not be read).
- If a tool or a safeguard refuses something, do not work around it: say what was refused, in your result. If the tool that writes files refuses a file name, write the file with a small script and say so; never leave a result out silently.
- Read the clock (date -u) in the command that writes a time into a file.`

const WP_SCHEMA = {
  type: 'object',
  properties: {
    result_file: { type: 'string' },
    branch: { type: 'string' },
    head: { type: 'string', description: 'the full commit id of the tip of the trial branch after this stage, or of the tree you read' },
    in_three_sentences: { type: 'string' },
    resolved: { type: 'array', items: { type: 'string' } },
    counts: { type: 'string' },
    tests: { type: 'string' },
    formatting: { type: 'string' },
    left: { type: 'array', items: { type: 'string' } },
    for_the_coordinator: { type: 'array', items: { type: 'string' } },
    refused_by_a_safeguard: { type: 'string' },
  },
  required: ['result_file', 'head', 'in_three_sentences', 'left', 'for_the_coordinator', 'refused_by_a_safeguard'],
}

const SCOUT_SCHEMA = {
  type: 'object',
  properties: {
    result_file: { type: 'string' },
    verdict: { type: 'string' },
    in_three_sentences: { type: 'string' },
    findings: { type: 'array', items: { type: 'string' } },
    for_the_merger: { type: 'array', items: { type: 'string' } },
    for_the_coordinator: { type: 'array', items: { type: 'string' } },
    refused_by_a_safeguard: { type: 'string' },
  },
  required: ['result_file', 'in_three_sentences', 'for_the_merger', 'for_the_coordinator', 'refused_by_a_safeguard'],
}

const VERIFY_SCHEMA = {
  type: 'object',
  properties: {
    result_file: { type: 'string' },
    verdict: { type: 'string', enum: ['merge it as it stands', 'merge after the mends I list', 'do not merge'] },
    in_three_sentences: { type: 'string' },
    findings: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          title: { type: 'string' },
          severity: { type: 'string' },
          where: { type: 'string' },
          what: { type: 'string' },
          mend: { type: 'string' },
        },
        required: ['title', 'severity', 'where', 'what', 'mend'],
      },
    },
    checked: { type: 'array', items: { type: 'string' } },
    not_checked: { type: 'array', items: { type: 'string' } },
    refused_by_a_safeguard: { type: 'string' },
  },
  required: ['result_file', 'verdict', 'in_three_sentences', 'findings', 'checked', 'not_checked'],
}

const CHECK_SCHEMA = {
  type: 'object',
  properties: {
    result_file: { type: 'string' },
    head: { type: 'string' },
    verdict: { type: 'string', enum: ['merge it', 'do not merge'] },
    reasons: { type: 'array', items: { type: 'string' } },
    in_three_sentences: { type: 'string' },
    findings_closed: { type: 'array', items: { type: 'string' } },
    findings_open: { type: 'array', items: { type: 'string' } },
    for_the_coordinator: { type: 'array', items: { type: 'string' } },
    not_checked: { type: 'array', items: { type: 'string' } },
    refused_by_a_safeguard: { type: 'string' },
  },
  required: ['result_file', 'head', 'verdict', 'reasons', 'in_three_sentences', 'findings_open', 'for_the_coordinator'],
}

// ---------------------------------------------------------------------------------------------
phase('Understand')

const scouts = await parallel([
  () => agent(
    `${CONTEXT}

YOUR TASK: the first contact of the truth in depth with a network that the package grows. You are one of two scouts; the other maps the conflicts of the documents and the counts. You merge nothing and commit nothing: you work in a scratch tree of your own under ${OUT}/contact (an export or a detached worktree of ${DEV_HEAD}, and a copy of the truth side's files where you need them) and you leave both worktrees and the checkout as they are.
1. With the package of ${DEV_HEAD}, grow one eye of the capillary report (eye 2001) and build its network of 3 mm at the fovea as octa_dataset does without --networks (read octa/dataset.py of ${DEV_HEAD}: plexus.run, network.vessel_network, wiring.eye_plan, capillaries.network; about 20 s and 0.5 GB). Keep the four files of the network under ${OUT}/contact.
2. Give that network to the truth side's code as it stands (octa/tubes.py and octa/truth.py of ${TRUTH_HEAD}, with the instrument of ${DEV_HEAD}; say exactly which files of which side your scratch tree holds): build the scene for plex_3mm, draw the truth of the scene (truth.volume), the cells beside it, the crossings, the measures. Where it fails, find why, to the line: the roles (thirteen against twelve), a key of the description, a surface of the layer file, a column. Say for each what the smallest change is that follows decision T3, and try it in your scratch tree until the truth of a grown eye is drawn. Then say what it shows: voxels with lumen, class voxels, the depth reach on the standard axis, how many listed crossings and how many found by geometry, how many on a node, the seconds and the peak of memory.
3. The two forms of octa/dataset.py, function by function: which functions did both sides change (git diff ${BASE} ${DEV_HEAD} and git diff ${BASE} ${TRUTH_HEAD} for that file), and for each, what each side changed and how the two fit (the door that grows eyes on one side; the scenes, the truth files, the network files always written and the closing step on the other). The same for tests/test_octa_dataset.py by test: which tests of one side would the other side's changes make untrue. Name the places where a decision is needed that T1 to T11 do not give.
4. One real small run as the merged tree is to do it (decision T2), as far as your scratch tree can: a data set of one grown eye without --networks (a small pattern through a params file, plex_3mm, one scan) that holds scenes.parquet, its truth, cells, shown, crossings and network files and passes its closing step. Say what you had to change to get there, and how long it took.
Write your whole result to ${OUT}/contact.json (make the folder) and return its summary. The verdict is one of: 'the truth reads a grown eye as the code stands', 'it does after the small changes I list', 'it needs a decision of the coordinator', 'it does not work and I could not find why'.`,
    { label: 'contact', phase: 'Understand', schema: SCOUT_SCHEMA },
  ),
  () => agent(
    `${CONTEXT}

YOUR TASK: the map of this merge. You are one of two scouts; the other tries the truth on a grown eye. You merge nothing and commit nothing and change no worktree: you read both sides through git (git show, git diff, git merge-tree, git merge-file -p on the three blobs of a file) and write under ${OUT}/map.
1. The eight conflicted files, one by one: every conflict with what each side says there and a proposal for the merged text that loses nothing and is true of the merged tree (rule 1). Keep the three forms of each file under ${OUT}/three_way/.
2. The four files that git merges by itself (tests/octa_helpers.py, tests/test_octa_package.py, tests/test_octa_presets_noncommercial.py, tests/test_packaging.py): read what git made; say where it is wrong although it merged (a list such as PUBLIC or TAKEN_FROM_ANOTHER_MODULE with an entry of one side that the other side's code no longer has, a count, a helper for thirteen roles).
3. Every sentence of a document or a docstring of either side that the merge makes untrue although no conflict marks it: of the truth side, whatever says that the package grows no eye for the instrument, that every network is a stand-in, that a run without networks is refused, thirteen roles; of the development side, whatever says that a data set holds 2D labels only, that no volume is written, that --keep-networks exists, that networks/ is written on request. List each with file, line, the sentence and what is true now.
4. Every count that a document states of the code, with its value on each side and the command that gives it on a tree: tests (total, by the three processes, by file), public names of octa/ (tests/test_octa_package.py PUBLIC), files that are no source, parameters, streams, roles, columns of the tables of a data set, sentences of a README. Which of them does tests/test_documents.py hold, and in which form does it read them.
5. The notice rule: the development side reads it more strictly than the base of the truth side did. Run the development side's reading (the function of its tests/test_octa_presets_noncommercial.py; read it, do not change it) on the files of ${TRUTH_HEAD}: which lines of the truth side would fail it, and what wording does the development side have in the same places (decision T1: its wording wins).
6. What the truth side's check left as small fixes and open, and the rulings 16 to 21: for each, which file and which test it will touch after the merge, so that the stage of the rulings does not meet a surprise.
Write your whole result to ${OUT}/map.json and return its summary.`,
    { label: 'map', phase: 'Understand', schema: SCOUT_SCHEMA },
  ),
])

const contact = scouts[0]
const map = scouts[1]
if (!contact || !map) return { lost: 'a scout returned nothing', contact, map }
if (contact.verdict === 'it needs a decision of the coordinator' || contact.verdict === 'it does not work and I could not find why') {
  log('the contact stops here: ' + contact.verdict)
  return { stopped: contact.verdict, contact, map }
}

// ---------------------------------------------------------------------------------------------
phase('Merge')

const merged = await agent(
  `${CONTEXT}

YOUR TASK: the merge itself, on a trial branch.
Two scouts went before you: ${OUT}/contact.json (the truth on a grown eye: what failed, the smallest changes, the two forms of octa/dataset.py function by function, a real small run; its verdict: '${contact.verdict}') and ${OUT}/map.json (every conflict with a proposal, what git merged wrongly by itself, the stale sentences, the counts, the notice rule, what the rulings will touch); the three forms of the conflicted files are under ${OUT}/three_way/. What they told the coordinator: ${JSON.stringify({ contact: contact.for_the_coordinator, map: map.for_the_coordinator })}. Read both results in full before you begin; they are scouts' work, so check what you rely on.
1. Make the worktree: git -C ${REPO} worktree add -b ${TRIAL_BRANCH} ${TRIAL} ${DEV_HEAD} (if the branch or the folder exists from an earlier try, say so and stop). Work only there.
2. git merge --no-ff --no-commit ${TRUTH_HEAD}. Resolve the eight files by the rules and decisions; read what git made of the four it merged by itself. octa/dataset.py and tests/test_octa_dataset.py are the heart: the door that grows eyes is the development side's, everything of scenes, truth, cells, shown, crossings, network files and the closing step is the truth side's, and a run without --networks now writes the truth of a grown eye (decision T2) with a test of a real, small run. The truth follows the twelve roles through the tables of the format (T3).
3. The documents in this commit: resolve their conflicts so that nothing of either side is lost and nothing untrue stands where a conflict stood; leave the sentences that no conflict marks to the stage of the documents, and list them.
4. Before you commit: black, isort, git diff --check; the tests of every file you resolved; then the whole suite as three processes one after the other with logs under ${OUT}/logs (merge_instrument.log, merge_validation.log, merge_rest.log) and the peak of each. Every test passes or you say which does not and why. No stored digest changes (rule 4); if one would, stop and say which.
5. Commit the merge as ONE commit with both parents (T7); its message says what the merge needed beyond resolving conflicts.
Write your whole result to ${OUT}/merge.json: file by file what you resolved and how, every change beyond the conflicts with its reason, the tests and their peaks, what you left for the documents. Return its summary.`,
  { label: 'merge', phase: 'Merge', schema: WP_SCHEMA },
)
if (!merged) return { lost: 'merge', contact, map }

// ---------------------------------------------------------------------------------------------
phase('Rulings')

const ruled = await agent(
  `${CONTEXT}

YOUR TASK: the coordinator's rulings 16 to 20 on the truth in depth, as commits on top of the merge commit.
The trial branch ${TRIAL_BRANCH} stands at ${merged.head} (worktree ${TRIAL}; work there). The rulings: ${TV}/RULINGS_OF_THE_COORDINATOR_0854.md; read them whole, and ${TV}/check.json (its keys findings_open, small_fixes, for_the_coordinator) and ${TV}/fix.json (departures 7 and 8, measured) for what they answer. What the merger says: ${OUT}/merge.json.
- Ruling 16, the door at the pattern: a usage error before anything is written for a pattern whose A-scans lie too close for the README's count of sample lines; the bound of tubes.lines_inside becomes a public name of octa/tubes.py with the unit in its name, the door computes the least pitch from it, PUBLIC and the counts of the documents follow; a test beside the test of a pitch above 20 um. Show with the command that the data set which could not be closed is now refused at the start with exit code 2 and that nothing is left in its directory.
- Ruling 17: the two cases of a truth value in the test of refused patterns, and 'nor a truth value' in the three places.
- Ruling 18: octa/tubes.py refuses text for a number, also text that spells one, by name, with a test; the documents say 'text is no number' of both modules.
- Ruling 19, room under the bound of memory on 128 depth cells: measure where the peak of the process arises (a script of your own that prints the resident size after each step of a scene at the largest pattern on 128 cells; one process, about four minutes); gain at least 200 MB of room without changing a byte of any output (an array freed sooner, arrays written one at a time), and show that the bytes are the same; if that cannot be had, lower the largest pattern that a data set takes on more than 64 depth cells by a usage error until the measured peak is at most 1,850 MB, with its test and its sentence in the documents. Say which of the two you did, with the peaks before and after from three runs each.
- Ruling 20: the tests of the tubes, of the truth and of the data set on Python 3.12 and 3.13 as well, by the source of the head (environments for them exist under ${TV}/venvs/py3.12 and py3.13; if they lack what the tests import, say exactly what, and install nothing into /opt/vev).
One commit for each ruling that changes the tree, each after black, isort, git diff --check and the tests of what it touched; at the end the three processes of the suite once more with logs under ${OUT}/logs (rulings_*.log). No stored digest changes but where ruling 19 lowers a pattern, and then you say which.
Write your whole result to ${OUT}/rulings.json: ruling by ruling what you did and how you saw that it holds. Return its summary.`,
  { label: 'rulings', phase: 'Rulings', schema: WP_SCHEMA },
)
if (!ruled) return { lost: 'rulings', contact, map, merged }

// The addendum of the specification and the pilot do not touch the same files: side by side.
phase('Pilot')

const sideBySide = await parallel([
  () => agent(
    `${CONTEXT}

YOUR TASK: the addendum of the specification of the truth in depth (ruling 21). You change nothing in the repository or in a worktree: you write one file, ${ADDENDUM}, and a result under ${OUT}/addendum.json.
The specification ${SPEC} was written before the truth was built; since then two reviews, a mend, its check and 21 rulings of the coordinator changed clauses of it, and the merge with the capillary beds changed what it assumed of the networks. The specification itself is not rewritten. The addendum names every clause that no longer holds as written, with the words that hold now and the reason (the ruling by its number, the finding, or the merge), and says of every other clause that it stands. The list of clauses to start from is in ${TV}/check.json under what_is_left, the item that begins 'THE SPECIFICATION'; the rulings are ${TV}/RULINGS_OF_THE_COORDINATOR_0617.md and _0854.md; what was built is the tree of ${ruled.head} (worktree ${TRIAL}: read it, change nothing in it), with ${OUT}/merge.json and ${OUT}/rulings.json. Hold every sentence of your addendum against the code and the tests of that tree: an addendum that says what the code does not do is worse than none. For each clause give the place in the code or the test that holds it. End with the clauses of sections 12 (packages F and G), 17 (not settled) and 18 (the owner's six questions, each with what holds without an answer) as they stand today. Plain words; a reader who has the specification beside them must be able to find every clause by its number.`,
    { label: 'addendum', phase: 'Rulings', schema: WP_SCHEMA },
  ),
  () => agent(
    `${CONTEXT}

YOUR TASK: package F of the specification, the pilot: the first data sets of the package's own eyes that hold the truth in depth, written by the command and read back by the lines of their README alone. You change nothing in the repository or in a worktree (the tree is that of ${ruled.head}, worktree ${TRIAL}: read it and run it with PYTHONPATH, change nothing in it); you write under ${OUT}/pilot. Read section 12 of the specification (the row of package F), its section 17 (what is assumed and is to be measured by the pilot), ${TV}/check.json (what_is_left: the items 'For F to measure' and 'For F to count') and ${OUT}/contact.json.
1. THE SCENES. Eight scenes of the eyes 2001 to 2008 (decision T9), written by python -m vivarium_eye_vessels.octa.dataset WITHOUT --networks, chosen so that they cover: 3 mm at the fovea; 6 mm at the fovea; a field on the nerve head and one temporal of the fovea, as far as a preset takes them; a still scan and scans as the randomiser draws them; an eye written as a left eye; at least plex_3mm, plex_6mm and angiovue_6mm_hd. You may add scenes of a preset under the notice for sizes and times alone (decision T10: numbers, no picture). Plan the runs so that no process goes beyond 2.2 GB and the free disk stays above 9,500 MB; say the plan before you run it, in your result.
2. READ BACK BY THE README ALONE. For each data set, follow the lines of code of its README.md, and nothing else, to get the truth of a scene, the truth as a scan read it, what a scan showed, and the crossings; hold what you get against the files by a second way of your own. A line of the README that cannot be followed as written is a finding.
3. MEASURE. Sizes of every kind of file by scene; seconds and peak of memory of growing the eye, building the network, the scene, the truth, a scan with its labels, the closing step; the same at 6 mm. The depth reach: the deepest and the highest cell with lumen against the standard axis and against MOST_CELLS; how often a scan shows flow beyond the axis (voxels_shown_outside_axis). The crossings: how many a field has, how many are found by geometry, how many lie on a node, how many have two axes at one depth, how many are 'without pieces'. How many A-scans of a drawn scan are displaced and how many read beside the field; how many voxels a blink takes.
4. THE FAULTS OF DEPTH, counted and not mended (they are the input of package G): voxels where two vessels pass through each other away from a listed crossing; lumen above the inner surface or below the depth that its layer allows; capillaries of the bed of the nerve fibre layer that lie below their layer; a capillary inside the lumen of a drawn vessel; whatever else the truth shows that an eye cannot have. For each: its definition in one sentence, its count by scene, its share of the voxels with lumen, and one place (eye, field, A-scan, depth) where it can be seen.
5. THE ASSUMPTIONS of section 17 of the specification: each is measured, or said to be still assumed, with the number.
6. PICTURES for the owner, of scenes of plex_3mm, plex_6mm or angiovue_6mm_hd only, made with matplotlib from the files of a data set as a user would (2 pixels a point at least; no title that claims realism): one cut along depth through the fovea of the truth of a grown eye with the vessel kinds in colour; the same field from above; one crossing of an artery and a vein in depth. Put them under ${OUT}/pilot/pictures with the script that made each.
Remove the data sets you no longer need and say which you kept (keep at most about 600 MB). Write your whole result to ${OUT}/pilot.json: the plan, every number with the command that gave it, the findings, the faults, the pictures. Return its summary; 'left' lists what the pilot could not measure and why.`,
    { label: 'pilot:F', phase: 'Pilot', schema: WP_SCHEMA },
  ),
])
const addendum = sideBySide[0]
const pilot = sideBySide[1]
if (!pilot) return { lost: 'pilot', contact, map, merged, ruled, addendum }
if (!addendum) log('the addendum returned nothing: the run goes on, and the coordinator has it written again')

// ---------------------------------------------------------------------------------------------
phase('Faults')

const faults = await agent(
  `${CONTEXT}

YOUR TASK: package G of the specification, the faults of depth: each fault that the pilot counted in the eyes of the package is 0, or it is a column and a sentence of a data set. You mend no eye and change nothing of the capillary model: this task shows and counts.
The trial branch ${TRIAL_BRANCH} stands at ${ruled.head} (worktree ${TRIAL}; work there). The pilot: ${OUT}/pilot.json (its part on the faults of depth, with definitions, counts by scene and places) and what it told the coordinator: ${JSON.stringify(pilot.for_the_coordinator)}. Read section 4.4 of the specification (what cannot hold, and is said and counted), section 10 (what waits) and the row of package G in section 12, and how the truth side already counts and words what an eye cannot have (octa/truth.py: measures; octa/dataset.py: the columns of scenes.parquet and the sentences of the README's section on the truth).
For every fault of the pilot's list: make its count again yourself on one scene. If it is 0 in every scene of the pilot, say so and add nothing. If it is not: a column of scenes.parquet with its definition in the data dictionary (count, by the code that the truth already has where it has it), a sentence of the README's section on the truth that says what the eyes have and that the truth shows it and mends none, a test with a planted fault of that kind that holds the count, and the places in the documents that name what a data set says of the faults. A fault that needs more than a count to be told (a place, a map) is listed for the coordinator and not built. Format version 1 stays (T11).
Commit on top (one commit for the code and tests, one for the documents), each after black, isort, git diff --check and the tests of what it touched; then the three processes of the suite with logs under ${OUT}/logs (faults_*.log).
Write your whole result to ${OUT}/faults.json: fault by fault its definition, its counts, what you added, and how the test holds it. Return its summary.`,
  { label: 'faults:G', phase: 'Faults', schema: WP_SCHEMA },
)
if (!faults) return { lost: 'faults', contact, map, merged, ruled, addendum, pilot }

// ---------------------------------------------------------------------------------------------
phase('Documents')

const documents = await agent(
  `${CONTEXT}

YOUR TASK: the documents of the merged tree: one text about one package.
The trial branch ${TRIAL_BRANCH} stands at ${faults.head} (worktree ${TRIAL}; work there): the merge commit ${merged.head}, the commits of the rulings up to ${ruled.head} and of the faults of depth. The reports: ${OUT}/map.json (the stale sentences and the counts), ${OUT}/merge.json (what the merger left for you), ${OUT}/rulings.json, ${OUT}/pilot.json (numbers measured on the package's own eyes: they replace numbers of stand-ins and of planted tubes where a document gives one, each said as what it is: one run on this machine, eight eyes), ${OUT}/faults.json.
1. Every sentence that the merge made untrue (the map's list, the merger's list, and your own reading of CLAUDE.md, README.rst, docs/model.md, docs/validation.md and the docstrings of octa/): written so that it is true of the merged tree, and no more. What the documents may now say: a data set of grown eyes holds the truth in depth; what the pilot measured, with its limits. What they still say as strictly as before: no preset is fitted, no label rule calibrated, no picture of an eye of the model held against a real one, no panel; the truth shows and counts the faults of depth and mends none; a truth volume is no picture of a device and no signal.
2. Every count of the code that a document states, taken again from the tree, and the test that holds them (T6).
3. The changelog entry of this merge. No earlier entry is touched.
4. black, isort, git diff --check, the tests that read documents and sources (tests/test_documents.py, tests/test_packaging.py, tests/test_octa_presets_noncommercial.py, the tests of a data set's README), and a trial that a count raised by one in a copy of a document fails its test.
One commit for the documents. Write your whole result to ${OUT}/documents.json and return its summary.`,
  { label: 'documents', phase: 'Documents', schema: WP_SCHEMA },
)
if (!documents) return { lost: 'documents', contact, map, merged, ruled, addendum, pilot, faults }

// ---------------------------------------------------------------------------------------------
phase('Verify')

const verified = await parallel([
  () => agent(
    `${CONTEXT}

YOUR TASK: an independent reading of WHAT THE MERGE HOLDS. You built none of it and you change nothing: you read the trial branch ${TRIAL_BRANCH} at ${documents.head} through git (the worktree ${TRIAL} is read only for you) and write under ${OUT}/verify_content.
Is anything of either side lost, and is anything untrue? File by file against the three trees (${BASE}, ${DEV_HEAD}, ${TRUTH_HEAD}): a file of the head is one side's blob, or every change in it belongs to this task (the merge, a ruling, package G, the documents) and you can say which. Hunk by hunk for the eight conflicted files. Test id by test id: every id of both sides is in the head or has a named successor; no skip, skipif or xfail is new; a changed test holds no less than it held. The decisions T1 to T11 and the rules 1 to 7, one by one. The counts of the documents against the tree. The sentences of the documents on the truth in depth against what the code does (make three of the README's claims again with the package). The addendum of the specification (${ADDENDUM}) against the tree: a clause that it words otherwise than the code behaves is a finding. Every stored digest of either side is untouched, or a ruling says why not. The files that nobody touches are those of ${DEV_HEAD}; every commit on top of ${DEV_HEAD} ends with the two required lines, each once. The workers' reports (${OUT}/merge.json, rulings.json, faults.json, documents.json) held against the tree: where a report says more than the tree shows, say so.
Write your whole result to ${OUT}/verify_content.json and return its summary.`,
    { label: 'verify:content', phase: 'Verify', schema: VERIFY_SCHEMA },
  ),
  () => agent(
    `${CONTEXT}

YOUR TASK: an independent reading of WHAT THE MERGED TREE DOES. You built none of it and you change nothing in the trial branch ${TRIAL_BRANCH} at ${documents.head}: you build a wheel of that commit in a folder of your own under ${OUT}/verify_behaviour, install it into a fresh environment there (uv or python -m venv; nothing into /opt/vev), and run from it.
1. The whole suite from the wheel as three processes one after the other, with their peaks and minutes; and, because the build on GitHub runs 'pytest tests' as ONE process, the whole suite once as one process with an empty data directory (VEV_DATA_DIR to an empty folder), with its peak and its minutes. Say the peaks beside what the documents state.
2. Outputs that must not change, byte for byte: the eye of two seeds and a vessel data set against ${DEV_HEAD}; a network of the capillary model against ${DEV_HEAD}; the pictures and 2D labels of an OCTA data set of stand-in networks against ${DEV_HEAD} (same command, the files that both write); the truth, cells, shown and crossings of a data set of stand-in networks against ${TRUTH_HEAD} (its wheel or its source). Where a ruling changes a row, show that only that changes.
3. The door: a run without --networks on one grown eye (plex_3mm, fovea, one scan) ends with exit code 0 and holds the truth; the closing step alone; every usage error that the documents list for the truth and for a grown eye, with exit code 2 and nothing left; the data set that could not be closed before ruling 16 is refused at the start.
4. A data set of a grown eye read back by the lines of its README alone, for a right and for a left eye, a still and a moved scan.
5. Planted faults, in a copy of your own: ten changes to the code of the truth, of the door and of package G that a test should notice; say which test noticed each, and which change went unnoticed.
6. Python 3.12 and 3.13, by the source: the tests of the tubes, the truth, the data set and the documents.
Write your whole result to ${OUT}/verify_behaviour.json and return its summary. Remove the environment and the data sets when you are done, and say what you kept.`,
    { label: 'verify:behaviour', phase: 'Verify', schema: VERIFY_SCHEMA },
  ),
])
const content = verified[0]
const behaviour = verified[1]
if (!content || !behaviour) return { lost: 'a verifier returned nothing', contact, map, merged, ruled, addendum, pilot, faults, documents, content, behaviour }

// ---------------------------------------------------------------------------------------------
phase('Mend')

const mended = await agent(
  `${CONTEXT}

YOUR TASK: mend what two independent readers found in the trial merge.
The trial branch ${TRIAL_BRANCH} stands at ${documents.head} (worktree ${TRIAL}; work there). The workers' reports: ${OUT}/merge.json, rulings.json, pilot.json, faults.json, documents.json, and the scouts' contact.json and map.json. The readers' reports, in full: ${OUT}/verify_content.json (${content.findings.length} findings, verdict '${content.verdict}') and ${OUT}/verify_behaviour.json (${behaviour.findings.length} findings, verdict '${behaviour.verdict}'). If a file ${OUT}/NOTE_FROM_THE_COORDINATOR_*.md exists, read it first: it holds the coordinator's word on findings that ask for it.
For every finding: make it again yourself first. If it is real, mend it in the smallest way, by the rules and the decisions of this task; if it is not, say why in a sentence that the reader could check. A finding that asks for a decision which T1 to T11 and the rulings do not give is not decided by you: take the more careful reading, and put the question to the coordinator. A mend goes into a commit on top (no commit is rewritten); documents and counts follow what you changed. Then black, isort, git diff --check, the tests of what you touched, and the whole suite as three processes with logs under ${OUT}/logs (mend_*.log).
Write your whole result to ${OUT}/mend.json: finding by finding what you did and how you saw that it is closed. Return its summary ('resolved' lists the findings, 'left' those you did not mend and why).`,
  { label: 'mend', phase: 'Mend', schema: WP_SCHEMA },
)
if (!mended) return { lost: 'mend', contact, map, merged, ruled, addendum, pilot, faults, documents, content, behaviour }

const checked = await agent(
  `${CONTEXT}

YOUR TASK: the last look before the coordinator moves the development branch to the trial branch. You change nothing.
The trial branch ${TRIAL_BRANCH} stands at ${mended.head} (worktree ${TRIAL}). The readers' findings: ${OUT}/verify_content.json and ${OUT}/verify_behaviour.json. What the mender says it did: ${OUT}/mend.json. A note of the coordinator, if there is one: ${OUT}/NOTE_FROM_THE_COORDINATOR_*.md.
1. Finding by finding: is it closed? Make it again (the reader's own script where there is one). A finding that the mender called not real: is the reason right?
2. What the mends changed (git diff ${documents.head} ${mended.head}): does each change belong to a finding, and does it break none of the rules and decisions?
3. The suite: read the mender's logs; run again the test files that the mends touched and, if a mend touched code under src/, the whole suite as three processes.
4. black --check, isort --check, git diff --check; the files that nobody touches are those of ${DEV_HEAD}; every commit on top of ${DEV_HEAD} ends with the two required lines; the history is ${DEV_HEAD}, ONE merge commit with ${TRUTH_HEAD} as its second parent, and commits on top.
5. One run of the door from the tree (python -m vivarium_eye_vessels.octa.dataset on one grown eye without --networks, plex_3mm, fovea, one scan): exit code 0, and the data set holds its truth and passes its closing step.
Write your whole result to ${OUT}/check.json and return its summary. Verdict: 'merge it' or 'do not merge', with the reasons.`,
  { label: 'check', phase: 'Mend', schema: CHECK_SCHEMA },
)
if (!checked) return { lost: 'check', contact, map, merged, ruled, addendum, pilot, faults, documents, content, behaviour, mended }

return { contact, map, merged, ruled, addendum, pilot, faults, documents, content, behaviour, mended, checked }
}
