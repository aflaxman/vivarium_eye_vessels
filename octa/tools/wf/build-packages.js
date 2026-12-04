export const meta = {
  name: 'build-packages',
  description: 'Build work packages of a specification in the package: waves of packages on side branches of their own, each wave integrated into one branch, then documents, two independent reviews, fixes and a last check',
  phases: [
    { title: 'Build', detail: 'work packages in waves: side by side on branches of their own, then integrated' },
    { title: 'Document', detail: 'documents, packaging, whole suite' },
    { title: 'Review', detail: 'two independent reviewers: against the specification, and as a maintainer' },
    { title: 'Fix', detail: 'findings fixed and checked' },
  ],
}

// args: { scratch, what, spec, base_worktree, base_branch, against, waves: [{ key, packages: [{ key, worktree, branch, task }], integrate }], context, review_specification, review_maintainer, documents }
const N = args.scratch
const REPO = '/home/user/vivarium_eye_vessels'
const BASE = args.base_worktree
const BASE_BRANCH = args.base_branch
const AGAINST = args.against
const env = wt => 'cd ' + wt + ' && PYTHONPATH=' + wt + '/src SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 /opt/vev/bin/python'

const TRAILERS = `Commit messages are in the imperative, say what changed and why, and end with exactly these two lines:
[Left out of this copy: the line that names the co-author of a commit.]
Claude-Session: https://claude.ai/code/session_01U4Qk2Zw65JYjTrDCWeGrpE`

const CONTEXT = `THE PROJECT
The package vivarium_eye_vessels (repository ${REPO}; read CLAUDE.md first) simulates the development of the blood vessels of the healthy human retina. It is being extended with the capillary beds, the depth of every vessel and a model of an OCT angiography (OCTA) instrument, so that simulated en face OCTA images with exact labels can pre-train machine-learning algorithms.

${args.context}

THE SPECIFICATION is the authority: ${args.spec}. Read the sections that your work names before you write. Where it is silent, contradicts itself or cannot be built as written, choose the simpler reading, do it, and report it. Where it says that a module is taken from a prototype, port that code, do not write it anew.

RULES OF THE PACKAGE (CLAUDE.md has them in full)
- No existing output changes: the eye of a seed is the eye it was (tests/test_retina_engine.py holds that), the node table and everything computed from it stay as they are, and nothing new draws from the growth engine's random generator.
- Python 3.11 to 3.13; type hints on every function; black with line length 94 and isort with the black profile (the pinned versions are in setup.py; run /opt/vev/bin/black and /opt/vev/bin/python -m isort); sparse comments; descriptive names; docstrings that say what a function gives, in plain words.
- Code and documents say nothing about how the work was organised, name no development tool and no AI product.
- Data-use rules (CLAUDE.md, "Data Use Rules"): no image or label of the ROSE datasets enters the repository, as a file, as an array in code or as part of a figure; numbers measured on them may, with their citation. The package never downloads ROSE. A test that needs a real data set reads it from the cache directory and is skipped where it is absent.
- Test parts of the real label sets (the ROSE-1 test folders, Giarratano regions 31 to 55, all of OCTA-500) shape nothing: no number in code or documents is fitted on them.
- Parameters live in a dictionary or a frozen record with defaults and are merged by a function that refuses unknown names and lists of the wrong length, as plexus.parameters does.
- Non-Python files that the package reads go into PACKAGE_DATA (setup.py) and MANIFEST.in; every import is a declared requirement; tests/test_packaging.py checks both.
- Do not touch CODEOWNERS, .github/, update_readme.py, environment.sh, artifact_requirements.txt, LICENSE, .zenodo.json, or __uri__ in __about__.py.
- ${TRAILERS}
- Commit on your branch only. Never push, never create a pull request, never touch the checkout at ${REPO} (work in the worktree you are given).

MACHINE
Four cores and 15 GB of memory that other jobs share: one process at a time, keep any process under about 2 GB. The whole test suite takes 10 to 20 minutes; run the tests of your own files often and the whole suite only where your task says so.`

const WP_SCHEMA = {
  type: 'object',
  properties: {
    branch: { type: 'string' },
    commit: { type: 'string' },
    files: { type: 'array', items: { type: 'string' } },
    public_functions: { type: 'array', items: { type: 'string' } },
    tests: { type: 'string', description: 'which tests of the specification are written, how many pass, which are left and why' },
    departures: { type: 'array', items: { type: 'string' }, description: 'every place where you departed from the specification or found it silent or wrong, with what you did' },
    not_done: { type: 'array', items: { type: 'string' } },
    for_the_documents: { type: 'array', items: { type: 'string' }, description: 'what CLAUDE.md, docs/model.md, docs/validation.md, README.rst and CHANGELOG.rst will have to say' },
  },
  required: ['branch', 'commit', 'files', 'public_functions', 'tests', 'departures', 'not_done', 'for_the_documents'],
}

const history = []
phase('Build')
for (const wave of args.waves) {
  const built = await parallel(wave.packages.map(p => () => agent(
    `${CONTEXT}

YOUR TASK
${p.task}
Work in the worktree ${p.worktree} (branch ${p.branch}). Run Python as: ${env(p.worktree)} -m pytest -q --no-header -p no:cacheprovider tests/<your test file>
Do not edit CLAUDE.md, README.rst, CHANGELOG.rst or docs/: report what they will have to say. Commit your work on the branch when your tests pass and black and isort are clean.
${history.length ? 'What was built before you, as its authors reported it: ' + JSON.stringify(history) : ''}`,
    { label: 'build:' + p.key, phase: 'Build', schema: WP_SCHEMA },
  )))
  const integrated = await agent(
    `${CONTEXT}

YOUR TASK: integrate one wave of work packages.
Colleagues built these packages on branches of their own, each from the branch ${BASE_BRANCH}: ${JSON.stringify(built)}
1. In the worktree ${BASE} (branch ${BASE_BRANCH}) merge their branches (git merge --no-ff, one after the other; resolve what conflicts). Read every merged file once: do the pieces fit each other (names, units, types, what one hands the other)? Fix what does not fit, with a test, and say what you fixed.
2. Run the tests of the new files and the engine, network, dataset and packaging tests; black and isort.
${wave.integrate || ''}
Run Python as: ${env(BASE)} -m pytest ...
Do not edit CLAUDE.md, README.rst, CHANGELOG.rst or docs/ yet; report what they will have to say.${(args.resume_notes || {})['integrate:' + wave.key] ? '\n\n' + args.resume_notes['integrate:' + wave.key] : ''}`,
    { label: 'integrate:' + wave.key, phase: 'Build', schema: WP_SCHEMA },
  )
  history.push({ wave: wave.key, built, integrated })
}

phase('Document')
const documented = await agent(
  `${CONTEXT}

YOUR TASK: documents, packaging and the whole suite.
The branch ${BASE_BRANCH} in the worktree ${BASE} holds new work (git log and git diff against ${AGAINST}). What its authors reported: ${JSON.stringify(history)}
1. Read every new and changed file. Then bring the documents up to what the code is, in the manner of the documents as they stand (read how docs/model.md, docs/validation.md, CLAUDE.md, README.rst and CHANGELOG.rst speak, and write like them): the modules under "Architecture" in CLAUDE.md, commands under "Development Commands", the interface statements (CLAUDE.md and the package docstrings agree word for word where they state an interface), docs/model.md and docs/validation.md for what is modelled, what is not and how it is tested, an entry in CHANGELOG.rst under Unreleased, the number of tests and of parameters wherever the documents give them. Every number in a document is one you computed or read from the code. Say plainly what is not in the package yet.
${args.documents || ''}
2. Packaging: setup.py (requirements, console scripts, PACKAGE_DATA), MANIFEST.in and tests/test_packaging.py as they need to be.
3. Run black --check, isort --check, the reStructuredText check (uv run --no-project --with docutils --with pygments python ${N}/merge/rst_check.py README.rst CHANGELOG.rst) and the WHOLE test suite once at the end: ${env(BASE)} -m pytest -q --no-header -p no:cacheprovider
Commit. Report the count of tests and anything that fails.`,
  { label: 'document', phase: 'Document', schema: WP_SCHEMA },
)

const FINDINGS_SCHEMA = {
  type: 'object',
  properties: {
    examined: { type: 'array', items: { type: 'string' } },
    findings: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          severity: { type: 'string', enum: ['defect', 'departs from the specification', 'weak test', 'document', 'minor'] },
          where: { type: 'string' },
          finding: { type: 'string' },
          evidence: { type: 'string' },
          remedy: { type: 'string' },
        },
        required: ['severity', 'where', 'finding', 'evidence', 'remedy'],
      },
    },
    surviving_mutants: { type: 'array', items: { type: 'string' } },
  },
  required: ['examined', 'findings', 'surviving_mutants'],
}

phase('Review')
const REVIEW_HEAD = `${CONTEXT}

You are an independent reviewer. The branch ${BASE_BRANCH} (worktree ${BASE}; do not change it, work on copies under ${N}/review_${args.what}/<your label>/) holds new work: see git log and git diff against ${AGAINST}. You did not write it; assume it has defects. For every finding give the place, the evidence (what you ran) and a remedy.`
const reviews = await parallel([
  () => agent(
    `${REVIEW_HEAD}
Your label: specification. Your side is whether the code is what the specification says and whether it is right.
- For each module, go through the specification's text for it line by line: a function, a column, a rule or a default that is missing, different or added.
- Numbers: hold what the code computes against the values the specification quotes and against the prototypes and experiments it was ported from, on the same inputs.
- "No eye changes": grow four eyes with ${AGAINST} and with this branch and compare the node tables and the state entry for entry; check that nothing new reads the growth engine's generator.
- Determinism: the same call twice in fresh processes with different PYTHONHASHSEED; with numpy's AVX-512 and AVX2 code switched off (NPY_DISABLE_CPU_FEATURES); say what is the same to the last bit and what within a tolerance, and whether the tests ask for the right one.
- Tests: for each new test file make at least six mutants of the code that a good test should catch (a sign, an off-by-one, a swapped argument, a wrong default, a missing rule) and report the ones that survive.
${args.review_specification || ''}`,
    { label: 'review:specification', phase: 'Review', schema: FINDINGS_SCHEMA },
  ),
  () => agent(
    `${REVIEW_HEAD}
Your label: maintainer. Your side is what a maintainer and a reader meet.
- The documents against the code: every sentence of CLAUDE.md, docs/model.md, docs/validation.md, README.rst and CHANGELOG.rst that the branch added or changed, held against what the code does; interfaces as CLAUDE.md and the docstrings state them; counts of tests and parameters.
- The rules of the package: type hints everywhere, black and isort clean, no word about how the work was organised, no development tool or AI product named, the governance files byte for byte as on ${AGAINST}, parameters refused by name, the data-use rules (no array that comes from a restricted image; numbers with their citations; nothing fitted on a test part).
- Packaging: build a wheel from a clone of the branch, install it into a fresh environment with uv, import every new module from the wheel, start every console script and run the new tests against the installed package; tests/test_packaging.py.
- Errors a user meets: wrong arguments to every public function and command: is the message one sentence that names what is wrong?
- Cost: time and peak memory of what a user will call, at the sizes the specification names.
- The whole test suite once, and its time.
${args.review_maintainer || ''}`,
    { label: 'review:maintainer', phase: 'Review', schema: FINDINGS_SCHEMA },
  ),
])

const findings = reviews.filter(Boolean).flatMap(r => r.findings)
const survivors = reviews.filter(Boolean).flatMap(r => r.surviving_mutants)
log(findings.length + ' findings, ' + survivors.length + ' surviving mutants')

phase('Fix')
const fixed = await agent(
  `${CONTEXT}

YOUR TASK: fix what two reviewers found on the branch ${BASE_BRANCH} (worktree ${BASE}).
Findings: ${JSON.stringify(findings)}
Mutants that no test caught: ${JSON.stringify(survivors)}
For each finding: reproduce it; if it is real, fix it and add or strengthen a test that would have caught it; if it is not, say why with the evidence. For each surviving mutant add a test that kills it. Keep the documents and the counts in them in step. Then black, isort, the reStructuredText check and the whole suite. Commit as a new commit (do not amend).
Run Python as: ${env(BASE)} -m pytest ...`,
  { label: 'fix', phase: 'Fix', schema: WP_SCHEMA },
)

const CHECK_SCHEMA = {
  type: 'object',
  properties: {
    head: { type: 'string' },
    findings_closed: { type: 'string' },
    new_findings: { type: 'array', items: { type: 'string' } },
    whole_suite: { type: 'string' },
    formatting: { type: 'string' },
    existing_outputs_unchanged: { type: 'string' },
    verdict: { type: 'string', enum: ['ready to merge', 'ready with small fixes', 'not ready'] },
    reasons: { type: 'string' },
  },
  required: ['head', 'findings_closed', 'new_findings', 'whole_suite', 'formatting', 'existing_outputs_unchanged', 'verdict', 'reasons'],
}

const checked = await agent(
  `${CONTEXT}

YOUR TASK: the last check before the branch ${BASE_BRANCH} (worktree ${BASE}; do not change it) is merged into the development branch.
What the reviewers found: ${JSON.stringify(findings)}. Surviving mutants: ${JSON.stringify(survivors)}. What the fixer reports: ${JSON.stringify(fixed)}
1. For each finding and mutant: is it closed? Run its scenario again or make the mutant again in a copy.
2. The whole suite once, black --check, isort --check, the reStructuredText check, git diff --check against ${AGAINST}.
3. No existing output changes: four eyes (two with default parameters, two with a coarse plexus) grown with ${AGAINST} and with this branch give the same node tables and the same state, entry for entry; 'simulate run' of the shipped specification writes the same result files; a dataset of two eyes written by vessel_dataset is the same bytes.
4. Read the whole diff once more for anything that names a tool or says how the work was organised, for anything from restricted data but cited numbers, and for anything fitted on a test part.
Verdict: ready to merge, ready with small fixes (name them), or not ready.`,
  { label: 'check', phase: 'Fix', schema: CHECK_SCHEMA },
)

return { history, documented, findings, survivors, fixed, checked }
