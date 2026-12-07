async function __wf(args, agent, parallel, pipeline, phase, log, budget, workflow) {
const meta = {
  name: 'merge-instrument-into-development',
  description: 'Trial merge of the OCTA instrument branch into the development branch: small fixes, resolve, test, verify from two sides, mend',
  phases: [
    { title: 'Merge', detail: 'small fixes of the last check, then a trial branch off the development branch: seven files resolved by hand, counts taken again, whole suite' },
    { title: 'Verify', detail: 'two independent readers: what the merge holds, and what the merged tree does (suite with the package of a built wheel)' },
    { title: 'Mend', detail: 'only if a verifier found something: mend on the trial branch, then a last check' },
  ],
}

// args: { scratch, dev_branch, dev_head, instrument_branch, instrument_head, base, fix_file, check_file,
//         small_fixes: [strings], spec }
// The arguments of the launch of 10:39 UTC, 5 December 2026, written in so that nothing is typed again:
// a run resumed with this file takes NO args.
const RESUME = {"scratch": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad", "dev_branch": "claude/vivarium-simulation-modernize-ibx4a5", "dev_head": "3cbe420de3445024dc1ad47d91ab5dae7e116859", "instrument_branch": "wip/octa-instrument", "instrument_head": "772b677282022f7f618f6a46a96b1705e8fe2660", "base": "19c8f284436a3c2891aa9191b1d551cd74377636", "fix_file": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa_fix_stage2_result_from_journal.json", "check_file": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa_check_stage2_result_from_journal.json", "small_fixes": ["New finding 1 of the check: no test holds that the check of a scan asks the strips (octa/acquire.py, check_scan: motion.strips_drawn). One case more in test_the_check_of_a_scan_refuses_what_the_acquisition_refuses_in_its_words: a device of two volumes with a strip_rate beyond its lines, refused in the words of acquire. With that line of check_scan taken out in a copy, the new case fails.", "New finding 3 of the check: test_importing_the_package_opens_no_file_but_its_own_code (tests/test_octa_presets.py) fails once when that file is run by itself on a tree whose src/ holds no compiled files, because a module is compiled inside the script's process. The line 'sys.dont_write_bytecode = True' in the script before the hook is set; show on a copy of the tree without any __pycache__ that the file passes by itself the first time.", "New finding 4 of the check: docs/model.md, section 12.5, the parenthesis on the deep slab of a pit ('Taken by depths, the deep slab of a pit showed ... then differed') describes in the past tense a state that only this branch had. Put it into the conditional ('would show', 'would differ'), as docs/validation.md 7.4 words the same thing; the numbers stay.", "New finding 2 of the check (it calls it optional; do it): a whole vessel exactly at its level is not held by a test (octa/labels.py, the line 'keep &= over_the_vessel(level) >= record.level': with '>' all tests pass). Ask marked(of_white, whole=True) as well in the test that holds a piece at its level, where the mean over pieces of one level is that level; with '>' in a copy the test fails.", "New finding 5 of the check (it calls it optional; do it): where the documents and the docstring say that the check of a scan takes milliseconds (octa/acquire.py near check_scan; docs/model.md 12.5, 12.8 and 12.11), a clause that this holds for the six presets and that with a speckle correlated in depth (speckle_depth_um above 0, which no preset has) the check computes the unit for every drawn scan, about 0.6 to 0.7 s a scan by the check's own measurement."], "spec": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/instrument_v3/instrument_spec_v3.md"}
const A = Object.assign({}, RESUME, (typeof args === 'object' && args) || {})
const N = A.scratch
const REPO = '/home/user/vivarium_eye_vessels'
const OUT = N + '/merge_instrument'
const TRIAL = N + '/wt/merge_instrument'
const TRIAL_BRANCH = 'wip/merge-instrument'
const INS_WT = N + '/wt/octa_base'

const TRAILERS = `Commit messages are in the imperative, say what changed and why, and end with exactly these two lines:
[Left out of this copy: the line that names the co-author of a commit.]
Claude-Session: https://claude.ai/code/session_01U4Qk2Zw65JYjTrDCWeGrpE`

const CONTEXT = `THE PROJECT
The package vivarium_eye_vessels (repository ${REPO}; its CLAUDE.md is in your context: it is the one of the development branch) simulates the development of the blood vessels of the healthy human retina. Two extensions are built on side branches: the capillary beds with the depth of every vessel, and a model of an OCT angiography (OCTA) instrument that renders en face pictures with exact labels, so that simulated pictures can pre-train machine-learning algorithms. This task brings the second, the instrument, into the development branch. Nothing is pushed by anybody in this task and no pull request is made: the coordinator moves the development branch and pushes, after the last stage.

THE TWO SIDES
- The development branch ${A.dev_branch} at ${A.dev_head} (checked out at ${REPO}: NEVER touch that checkout, not its files, not its index, not its branch). Since the instrument branched off, at ${A.base}, it gained eight commits, all on the base for the capillary beds: retina/tissue.py, layers.py, hemo.py, interchange.py, vnv/capillary_anatomy.py, their tests and their documents.
- The instrument branch ${A.instrument_branch} at ${A.instrument_head} (worktree ${INS_WT}; read it, and change it only where a stage of this task says so). 59 commits and more on ${A.base}: the subpackage src/vivarium_eye_vessels/octa/, the measures vnv/octa_*.py, their tests (tests/test_octa_*.py, tests/test_vnv_octa_*.py, tests/octa_helpers.py, tests/octa_presets_noncommercial.py), the command octa_dataset, and documents. It was reviewed twice, fixed and checked by itself. What the fix reports: ${A.fix_file} (JSON; keys files, public_functions, tests, departures, not_done, for_the_documents). What the last check reports: ${A.check_file} (JSON).
- Its specification, for whoever has to decide what a sentence or a function is meant to be: ${A.spec} (very long: read only the section you need, found by searching for its number or a name).
- A trial merge in memory (git merge-tree --write-tree ${A.dev_head} ${A.instrument_head}) names seven files that git cannot merge by itself: CHANGELOG.rst, CLAUDE.md, README.rst, docs/model.md, docs/validation.md, src/vivarium_eye_vessels/retina/hemo.py, tests/test_retina_layers.py. Git merges setup.py, src/vivarium_eye_vessels/vnv/__init__.py and tests/test_retina_hemo.py by itself; what it made of them has to be read all the same.

THE RULES OF THIS MERGE
1. Nothing of either side is lost. Where both sides changed the same lines of a document, both things that they say stay. A sentence that counts or lists (how many tests and minutes, which modules, which commands, what the package holds and what it does not hold yet) is written anew so that it is true of the merged tree. Every count is taken again from the merged tree; none is carried over from a side.
2. In code and tests the development side holds the reviewed form of the base for the capillary beds. Find with git log -p what each side changed in a conflicted file, and why. Where both sides made the same mend in different words, the development side's form stays and the instrument's tests have to pass with it. Where the instrument's side changed something that its own code needs, that stays as well. No test is dropped, weakened or skipped.
3. The merge changes nothing but what the merge needs. No clean-up on the way, no rewording of sentences that neither side touched.
4. No existing output changes, on either side: the eyes of the development branch are the eyes they were (tests/test_retina_engine.py holds seed 11; tests/test_retina_layers.py and tests/test_retina_tissue.py hold the layers and the hashes), and the pictures and labels of the instrument are the bytes they were (its tests hold the digests of six presets).
5. The rules of the package hold (CLAUDE.md): Python 3.11 to 3.13; type hints; black with line length 94 and isort with the black profile (/opt/vev/bin/black, /opt/vev/bin/python -m isort); code and documents say nothing about how the work was organised and name no development tool and no AI product; people whose pronouns are not known are 'they'; no image or label of the ROSE data sets and nothing derived from the raw research volume (figshare 30334420) but cited numbers; the three presets under the non-commercial notice stay in their module with the notice, and the test of the notice rule over src/ and tests/ has to pass on the merged tree.
6. Not to be touched, by anybody: CODEOWNERS, everything under .github/, update_readme.py, environment.sh, artifact_requirements.txt, LICENSE, .zenodo.json, __uri__ and __license__ in __about__.py, the classifiers of setup.py.
7. ${TRAILERS}

MACHINE AND PLACES
- Four cores and 15 GB of memory, shared with three other long jobs. Run one process at a time, at nice 15 (nice -n 15 ...), and keep every process under about 2.2 GB. The whole suite in one process reaches 2.06 GB; run it as two processes one after the other, as the instrument's README.rst gives them in its last paragraph (the tests of the instrument and its measures, then all others), each with a log file under ${OUT}/logs. One part takes 12 to 20 minutes under load.
- Python for everything: /opt/vev/bin/python, with PYTHONPATH=<worktree>/src SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 and -p no:cacheprovider for pytest. The package in /opt/vev is installed from the checkout at ${REPO}, so without PYTHONPATH you would test the development branch and not your tree.
- Write under ${OUT} and in the worktree your stage names, nowhere else. Check df -m ${N} before anything large: below 9,500 MB free, write nothing large and say so in your result.
- Open nothing else under ${N}: in particular nothing under ${N}/three_d, ${N}/octa/eval and ${N}/octa/round3 (other experiments keep files there that must not be read).
- If a tool or a safeguard refuses something, do not work around it: say what was refused, in your result.
- Read the clock (date -u) whenever you write a time.`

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
phase('Merge')

let instrument_head = A.instrument_head
let small = null
if (A.small_fixes && A.small_fixes.length) {
  small = await agent(
    `${CONTEXT}

YOUR TASK: the small fixes that the last check of the instrument branch names, on that branch, before it is merged.
Work in ${INS_WT} (branch ${A.instrument_branch}, at ${A.instrument_head}). The check's whole report is ${A.check_file}; what it asks for:
${A.small_fixes.map((s, i) => (i + 1) + '. ' + s).join('\n')}
For each: reproduce what the check saw, mend it in the smallest way that the specification bears, and add or change the test that would have noticed it (a test that fails on the code of before and passes now; say for each how you saw that). Where a point is a sentence of a document, mend the sentence in every document that has it. Then black, isort, the tests of the files you touched, and at the end the whole suite as two processes. One commit, or one per point. Write your whole result to ${OUT}/small_fixes.json (make the folder) and return its summary; 'resolved' lists the points with what you did, 'left' what you did not do and why.`,
    { label: 'small-fixes', phase: 'Merge', schema: WP_SCHEMA },
  )
  if (!small) return { lost: 'small-fixes' }
  instrument_head = small.head
}

const merged = await agent(
  `${CONTEXT}

YOUR TASK: make the trial merge.
The instrument branch stands at ${instrument_head}${small ? ' (after the small fixes of the last check: ' + OUT + '/small_fixes.json)' : ''}.
1. From ${REPO}, without touching its working tree: git -C ${REPO} worktree add -b ${TRIAL_BRANCH} ${TRIAL} ${A.dev_head}. Work only in ${TRIAL}. Make ${OUT}/logs.
2. git merge --no-ff --no-commit ${instrument_head}. Before you resolve anything, save what git reports and the three forms of every conflicted file (base, development side, instrument side: git show :1:FILE, :2:FILE, :3:FILE) under ${OUT}/three_way/, so that a reader can hold your result against them.
3. Resolve by the rules of this merge. For hemo.py and tests/test_retina_layers.py write down, in your result, what each side had changed and for what, and which form stands now. For the five documents go conflict by conflict; the paragraphs of CLAUDE.md that describe the package as a whole (the overview, the list of test commands with their counts, the architecture, the data structure, the rules) have to read as one text about one package that holds the base for the capillary beds AND the instrument, not as two texts laid side by side. Where the two sides order the same list differently, keep the development side's order and put the instrument's entries where its own CLAUDE.md has them relative to their neighbours.
4. Read what git merged by itself in setup.py, src/vivarium_eye_vessels/vnv/__init__.py, tests/test_retina_hemo.py and MANIFEST.in: every entry of both sides is there once.
5. Counts, from the merged tree: the number of tests (pytest --collect-only -q, last line), the tests of every file that a document counts, the number of parameters or names wherever a document states one that the merge could have changed. Put them into the documents. The minutes of the suite are those of your own run (say the load beside them in your result, not in the documents).
6. black --check and isort --check on the whole tree, git diff --check, and the reStructuredText of README.rst and CHANGELOG.rst (the instrument branch's fix report says how it checked them). Then the whole suite as two processes with logs under ${OUT}/logs. Every test passes, none is skipped that passes on its side (the caches of the real data are present on this machine: say what was skipped and why).
7. Commit the merge (one merge commit with the two parents ${A.dev_head} and ${instrument_head}; its message says what comes in and how the seven files were resolved, in a few lines). If the counts needed the suite's run first, amend nothing: put them into the same commit by resolving, counting (collection needs no run) and committing after the run.
8. The job of continuous integration runs 'pytest tests' in one process with a limit of 45 minutes (.github/workflows/build.yml, which you do not touch). Say under for_the_coordinator how many minutes your two parts took together and at what load, so that the limit can be judged.
Write your whole result to ${OUT}/merge.json: for every one of the seven files how each conflict was resolved; what you read in the files that git merged; the counts with the command of each; the tests with their last lines; what you left. Return its summary.`,
  { label: 'merge', phase: 'Merge', schema: WP_SCHEMA },
)
if (!merged) return { lost: 'merge', small }

// ---------------------------------------------------------------------------------------------
phase('Verify')

const VERIFY_HEAD = `${CONTEXT}

THE TRIAL MERGE is the commit ${merged.head} on the branch ${TRIAL_BRANCH} (worktree ${TRIAL}: do not change it, and run nothing in it that writes into it). Its parents should be ${A.dev_head} and ${instrument_head}. The three forms of every conflicted file as they were before anybody resolved them are under ${OUT}/three_way/. You did not make this merge and you do not mend it: you find what is wrong with it. Do your own work first; only when you have your findings open the merger's own report, ${OUT}/merge.json, and hold what it claims against what you found (a claim that you could not confirm is a finding). A finding has a place (file and line or commit), what is wrong, and the smallest mend. If you are not sure that something is wrong, say what you would need to know, under not_checked. Verdict: 'merge as it is', 'merge after the mends I list', or 'do not merge'.`

const [content, behaviour] = await parallel([
  () => agent(
    `${VERIFY_HEAD}

YOUR SIDE: what the merge holds.
1. The parents, and that the commit is one merge commit. For EVERY file of the three trees (base ${A.base}, development ${A.dev_head}, instrument ${instrument_head}) and of the merge: where only one side changed a file, the merge has that side's file, byte for byte; where neither did, the base's; list the files that both sides changed. Do this by a script over git ls-tree, not by eye, and keep the script and its output under ${OUT}/verify_content/.
2. For the files that git merged by itself: make git's own merge of the three forms again (git merge-file -p) and hold the merge against it; read the result for an entry that stands twice or is gone.
3. For the seven files resolved by hand: every hunk that the development side changed against the base, and every hunk that the instrument side changed, is in the merge, or is replaced by a sentence that says both things and is true. Go hunk by hunk (git diff base..side -- FILE), and for a document say in your result how many hunks each side had and how many you found unchanged, merged into a new sentence, or missing. A sentence that the merger wrote anew: is it true of the merged tree? Check every number in it against the tree (count tests with pytest --collect-only -q per file; count parameters, names, columns and steps where a sentence states them).
4. CLAUDE.md of the merge, read as a whole, as someone who knows neither branch: does it describe one package? Does it say anywhere that something is not built yet which the merge now holds, or that something exists which is on neither side? Does every path and command that it names exist (setup.py CONSOLE_SCRIPTS; the files under src/ and tests/)?
5. The whole diff of the merge against each parent, searched for: a name of a development tool or of an AI product, a word on how the work was organised, 'he' or 'she' for a person, a file or an array from the ROSE sets or from the raw research volume, a number of the three presets under the notice outside their module and the two test files of the notice.
6. The files that nobody touches (rule 6) are byte for byte those of ${A.dev_head}.
Write your whole result to ${OUT}/verify_content.json and return its summary.`,
    { label: 'verify:content', phase: 'Verify', schema: VERIFY_SCHEMA },
  ),
  () => agent(
    `${VERIFY_HEAD}

YOUR SIDE: what the merged tree does.
Work in a worktree of your own at the merge commit: git -C ${REPO} worktree add --detach ${OUT}/wt_behaviour ${merged.head} (remove it with git worktree remove when you are done, and say so).
1. Build the source distribution and from it the wheel, as the job of continuous integration does (python -m build in a virtual environment of its own under ${OUT}/build_env if /opt/vev has no 'build'; the package registries are reachable). Hold the wheel's file list against the tree: every non-Python file that the package reads at run time is in it (PACKAGE_DATA, MANIFEST.in), the subpackage octa/ and the data of vnv/ among them.
2. Install the wheel without its dependencies into a folder of its own (pip install --no-deps --target ${OUT}/wheel_site dist/*.whl) and run the WHOLE suite of the merged tree with the package of the wheel and not of the tree: PYTHONPATH=${OUT}/wheel_site, from the worktree, as two processes with logs under ${OUT}/logs (wheel_instrument.log, wheel_rest.log). First show, by printing vivarium_eye_vessels.__file__ under that PYTHONPATH from inside the worktree, that the wheel's copy is the one imported. Every failure is a finding unless you show that the test cannot pass with an installed package by its nature (then say which, and whether the test should say so itself).
3. The shipped model from the wheel's package: simulate run of src/vivarium_eye_vessels/model_specifications/model_spec.yaml with SDL_VIDEODRIVER=dummy into ${OUT}/sim_merge; the same with the package of ${A.dev_head} (the checkout at ${REPO}, read only: PYTHONPATH=${REPO}/src) into ${OUT}/sim_dev; the result files of the two runs are the same bytes but for what holds a time or a version.
4. Outputs of the development side unchanged: vessel_dataset with two seeds and one field, written once with the package of ${A.dev_head} and once with the merged one, the same bytes file by file but for what names the version. Outputs of the instrument side unchanged: its tests hold the digests of six presets; name the tests that do and show their lines in the log. If the instrument's command can be run on a network that the tests make, run it once with the instrument branch's package (PYTHONPATH=${INS_WT}/src) and once with the merged one and compare the bytes; if that needs files outside this task's places, do not fetch them and say so.
5. Every console script of setup.py starts (--help) from the wheel's package; python -m of each as CLAUDE.md gives it.
6. The time: how many minutes the two parts of the suite took, at what load (uptime before and after).
Keep scripts and outputs under ${OUT}/verify_behaviour/. Write your whole result to ${OUT}/verify_behaviour.json and return its summary.`,
    { label: 'verify:behaviour', phase: 'Verify', schema: VERIFY_SCHEMA },
  ),
])
if (!content || !behaviour) return { lost: 'verify', small, merged, content, behaviour }

const n_findings = content.findings.length + behaviour.findings.length
if (n_findings === 0 && content.verdict === 'merge as it is' && behaviour.verdict === 'merge as it is') {
  return { small, merged, content, behaviour, head: merged.head, verdict: 'merge it', mended: null, checked: null }
}

// ---------------------------------------------------------------------------------------------
phase('Mend')

const mended = await agent(
  `${CONTEXT}

YOUR TASK: mend what two independent readers found in the trial merge.
The trial merge is ${merged.head} on ${TRIAL_BRANCH} (worktree ${TRIAL}; work there). The merger's report: ${OUT}/merge.json. The readers' reports, in full: ${OUT}/verify_content.json (what the merge holds; ${content.findings.length} findings, verdict '${content.verdict}') and ${OUT}/verify_behaviour.json (what the merged tree does; ${behaviour.findings.length} findings, verdict '${behaviour.verdict}'). The three forms of the conflicted files: ${OUT}/three_way/.
For every finding: make it again yourself first. If it is real, mend it in the smallest way, by the rules of this merge; if it is not, say why in a sentence that the reader could check. A mend goes into a commit on top of the merge commit (the merge commit itself is not rewritten); documents and counts follow what you changed. Then black, isort, git diff --check, the tests of what you touched, and the whole suite as two processes with logs under ${OUT}/logs (mend_instrument.log, mend_rest.log).
Write your whole result to ${OUT}/mend.json: finding by finding what you did and how you saw that it is closed. Return its summary ('resolved' lists the findings, 'left' those you did not mend and why).
YOU ARE THE SECOND AT THIS STAGE. The worker of the session was restarted at 15:46 UTC on 5 December 2026 and cut the first mender after 37 minutes. Read /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/merge_instrument/mend/NOTE_FROM_THE_COORDINATOR_1552.md before anything else: it says what the first mender committed (cafe47e on top of the merge commit), what was cut in mid-run, and what the coordinator decided on findings 4 and 5 and on the run of the whole suite.`,
  { label: 'mend', phase: 'Mend', schema: WP_SCHEMA },
)
if (!mended) return { lost: 'mend', small, merged, content, behaviour }

const checked = await agent(
  `${CONTEXT}

YOUR TASK: the last look before the coordinator moves the development branch to the trial merge. You change nothing.
The trial branch ${TRIAL_BRANCH} stands at ${mended.head} (worktree ${TRIAL}): the merge commit ${merged.head} and the mends on top of it. The readers' findings: ${OUT}/verify_content.json and ${OUT}/verify_behaviour.json. What the mender says it did: ${OUT}/mend.json.
1. Finding by finding: is it closed? Make it again (the reader's own script where there is one, under ${OUT}/verify_content/ or ${OUT}/verify_behaviour/). A finding that the mender called not real: is the reason right?
2. What the mends changed (git diff ${merged.head} ${mended.head}): does each change belong to a finding, and does it break none of the rules of this merge?
3. The suite: read the mender's two logs; run again the test files that the mends touched and, if a mend touched code under src/, the whole suite as two processes.
4. black --check, isort --check, git diff --check; the files that nobody touches are those of ${A.dev_head}.
Write your whole result to ${OUT}/check.json and return its summary. Verdict: 'merge it' or 'do not merge', with the reasons.`,
  { label: 'check', phase: 'Mend', schema: CHECK_SCHEMA },
)
if (!checked) return { lost: 'check', small, merged, content, behaviour, mended }

return { small, merged, content, behaviour, mended, checked, head: mended.head, verdict: checked.verdict }
}
