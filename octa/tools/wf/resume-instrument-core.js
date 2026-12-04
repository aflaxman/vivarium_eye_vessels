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

const ARGS = {
 "scratch": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad",
 "what": "instrument_core",
 "spec": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/instrument_spec.md",
 "base_worktree": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/octa_base",
 "base_branch": "wip/octa-instrument",
 "against": "19c8f284436a3c2891aa9191b1d551cd74377636",
 "context": "WHAT IS BUILT NOW, AND WHAT IS NOT\nThe core of the OCTA instrument model: work packages 0 to 5 of section 10.2 of the instrument specification (version 2, final after an independent attack of 27 faults; what became of each fault is in scratchpad/octa/design/judging_instrument/spec_answers.md, the attacked version is instrument_spec_v1.md). Package 0 is vnv/octa_measures.py; packages 1 to 5 are a new subpackage src/vivarium_eye_vessels/octa/ (presets.py, surfaces.py, raster.py, randomise.py, scene.py, acquire.py). Packages 6 to 11 (noise by zones, tails, removal, motion, labels, the fit of the presets, the data set command, the report) are NOT built now.\nThe branch you work on starts from the base branch of the capillary model, which already holds retina/tissue.py, retina/hemo.py, retina/interchange.py (the exchange format of a three-dimensional network, version 1, with its layer file) and retina/layers.py. The capillary beds themselves are not in the package yet, so there is no network of the capillary specification to render: section 10.1 of the specification says what to build and check on until then: (a) a synthetic network that a test builds, (b) and (c) networks of the round 1 prototypes, which have been copied into the cache directory ~/.cache/vivarium_eye_vessels/octa_gate/ (21 files; the MD5 sums of the specification's table hold). Tests that need them are skipped where they are absent.\nReference code, to port and to hold the package code against, is under scratchpad/octa/design/judging_instrument/: answer_work/scripts/ (chain2.py is the final chain: occupancy_looks, signals_looks, seen_looks, project_looks; a7_gate.py the synthetic network of the first checkpoint; a10_ramp.py the capped ramp), answer_work/LOG.md (experiments A1 to A10), measure_code/ (the measuring judge's measures.py, measure_run.py, insitu.py, bench.py with test_measures.py), engineering/ (label_measures.py), and the two prototypes scratchpad/octa/design/physics/proto and scratchpad/octa/design/export/proto.\nTwo experiments are running beside this build and may change parts that come after the core: why real capillary beds look broken where rendered ones are closed (it may change the flow response and what stands between signal and noise), and what becomes of thin tree twigs in a network. Build the chain as the specification has it, with each step of section 3 a function of its own, so that a step can be exchanged.\nNumbers: a preset holds start values from the specification's tables with their evidence. Nothing is fitted in these packages. Of the real numbers quoted in the specification, those of AngioVue measured on all 39 ROSE-1 scans are start values that a later package measures again on the development part; say so where code or a document quotes them. ROSE numbers carry the citation of the data set (Ma et al. 2021).",
 "waves": [
  {
   "key": "a",
   "packages": [
    {
     "key": "wp0",
     "worktree": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/octa_wp0",
     "branch": "wip/octa-wp0",
     "task": "Work package 0 of section 10.2, the measures: src/vivarium_eye_vessels/vnv/octa_measures.py and tests/test_vnv_octa_measures.py. A port, with the same definitions, of the measuring judge's code (measure_code/measures.py, measure_run.py, insitu.py, bench.py and its test_measures.py with 74 checks), the engineering judge's label_measures.py and the piece reader of answer_work/scripts/pieces_lib.py, as section 8.1 defines the functions, the tolerance rule and the phantoms. Tests T-M1 to T-M4 of section 9. The module reads no real data set by itself; where a function takes pictures it takes arrays. Hold the port against the judge's code on the same synthetic pictures, number for number."
    },
    {
     "key": "wp1",
     "worktree": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/octa_wp1",
     "branch": "wip/octa-wp1",
     "task": "Work package 1 of section 10.2, presets and surfaces: src/vivarium_eye_vessels/octa/__init__.py, octa/presets.py (the frozen record of section 4.1, the six presets of 4.2 with EVIDENCE beside each number, overlap_b, looks_gain, plateau_gain) and octa/surfaces.py (Surfaces, from_layer_grid on the layer file of retina/interchange.py, flat, slab_bounds; section 2.2 and the slab rules of the presets). Tests T-P1 to T-P5, T-S1, T-S2 of section 9. Every number of a preset is the specification's, with the place it comes from; a number the specification marks as a start value is marked so in EVIDENCE."
    },
    {
     "key": "wp2",
     "worktree": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/octa_wp2",
     "branch": "wip/octa-wp2",
     "task": "Work package 2 of section 10.2, the raster: src/vivarium_eye_vessels/octa/raster.py: occupancy and looks by depth cell, vectorised over segments, with the ramp capped at the width of the lumen; coverage by kind and bed; lines and strokes (sections 3.2 and 6.3). The reference is occupancy_looks with cap=True in answer_work/scripts/chain2.py and a10_ramp.py: hold your function against it on the synthetic network of a7_gate.py and on random segments, and time it (the specification's section 3.14 says what it may cost). Tests T-R1 to T-R4 of section 9. If octa/__init__.py does not exist on your branch, create it empty; a colleague writes its docstring on another branch."
    }
   ],
   "integrate": "3. Then prepare the next wave: from the integrated branch create two worktrees with branches of their own, with exactly these commands: git -C /home/user/vivarium_eye_vessels worktree add /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/octa_wp3 -b wip/octa-wp3 wip/octa-instrument ; git -C /home/user/vivarium_eye_vessels worktree add /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/octa_wp4 -b wip/octa-wp4 wip/octa-instrument . Check that both hold the merged modules."
  },
  {
   "key": "b",
   "packages": [
    {
     "key": "wp3",
     "worktree": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/octa_wp3",
     "branch": "wip/octa-wp3",
     "task": "Work package 3 of section 10.2, the randomiser: src/vivarium_eye_vessels/octa/randomise.py (Acquisition, QUIET, draw with amount, population and only; all variates drawn first in a fixed order, so that switching one off does not move the others; sections 5.1 and 5.3). Tests T-D1 to T-D4 of section 9. The randomiser returns the settings of one acquisition and leaves the preset alone. Its generator is its own, seeded from what the specification says, and never the growth engine's."
    },
    {
     "key": "wp4",
     "worktree": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/octa_wp4",
     "branch": "wip/octa-wp4",
     "task": "Work package 4 of section 10.2, the scene: src/vivarium_eye_vessels/octa/scene.py (check_network with the input cases of section 2.1, legacy_network of section 2.3 for the networks from before the exchange format had a version, build_scene with grids and depth axis of 3.1 and the flow weights of 3.3, counts, notes, the two caches). Tests T-C1 to T-C8 of section 9. A scene is built once per eye, field and preset; say what it costs in time and memory at 3 mm and at 6 mm on the cached networks (~/.cache/vivarium_eye_vessels/octa_gate/)."
    }
   ],
   "integrate": "3. Then prepare the next wave: git -C /home/user/vivarium_eye_vessels worktree add /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/octa_wp5 -b wip/octa-wp5 wip/octa-instrument . Check that it holds the merged modules."
  },
  {
   "key": "c",
   "packages": [
    {
     "key": "wp5",
     "worktree": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/octa_wp5",
     "branch": "wip/octa-wp5",
     "task": "Work package 5 of section 10.2, the core of the acquisition: src/vivarium_eye_vessels/octa/acquire.py (acquire and Shot): beam and overlap law per cell (3.4), sampling without offsets (3.6), the looks an A-scan sees, speckle and projection (3.7), merging and smoothing of 3.8, the display of 3.11, the record of 3.12; each step a function of its own. The reference is answer_work/scripts/chain2.py (signals_looks, seen_looks, project_looks). Tests T-A1 to T-A10, T-A14, T-A17 and the first checkpoint T-A18 of section 9: (a) on the synthetic network of section 10.1, always; (b) on the three cached networks when they are present. Run the bench B1 to B5 of section 8.2 once and report its numbers beside the published ones. The specification says that nothing after this package is started if T-A18 (a) is not met: say plainly whether it is met, with the numbers, and if it is not, find out whether the fault is in your code, in an earlier package or in the checkpoint as written, and say which."
    }
   ],
   "integrate": "3. State plainly, with numbers, whether the first checkpoint T-A18 is met on the synthetic network and on the cached networks, and what the bench gave."
  }
 ],
 "documents": "The instrument is under construction: only packages 0 to 5 exist. The documents say what the octa subpackage can do now (build a scene from a network in the exchange format, acquire the core picture of a slab for a preset, measure pictures) and what is not there yet (noise by zones, tails, removal, motion, labels, fitted presets, the data set command, validation). Add no console script and no command to the documents that does not exist. docs/model.md gets a section on the instrument chain as far as it is built, with the decisions of the specification's section 0 that the code carries; docs/validation.md says how the measures are defined and that no fitted number is in the package yet.",
 "review_specification": "- The first checkpoint T-A18: run it yourself on the synthetic network and on the cached networks (~/.cache/vivarium_eye_vessels/octa_gate/), and hold the package's acquire against the reference chain (answer_work/scripts/chain2.py) on the same network and noise seed, statistic by statistic, with the tolerance the specification gives.\n- The bench B1 to B5 as reported, against section 8.2.\n- Presets: every number against the specification's tables and its EVIDENCE entry; that a start value is marked as one; that no number was fitted on a test part.\n- The raster against the reference occupancy on random segments (10,000 of them, all orientations, lumens from 4 to 150 um, at cell borders).",
 "review_maintainer": "- Tests that need the cached networks are skipped where the cache is absent: run the suite with VEV_DATA_DIR set to an empty directory and with the cache present.\n- Time and peak memory of build_scene and acquire at 3 mm and at 6 mm against section 3.14 of the specification.\n- That the octa subpackage imports no Vivarium and nothing of vnv, and that vnv/octa_measures.py reads no real data set by itself.",
 "resume_notes": {
  "integrate:a": "RESTART NOTE FROM THE COORDINATOR. The session that runs this work was restarted at about 13:17 UTC on 3 December. It cut the colleague who had this very task after about 25 minutes; nothing on disk was lost. The worktree of the instrument branch holds that work: the three merges are made (git log: octa_measures.py, presets.py with surfaces.py, raster.py), and on top of them lie changes that are NOT committed yet (git status: octa/__init__.py, vnv/__init__.py, vnv/octa_measures.py, four test files, and a new tests/test_octa_package.py): the colleague's fixes of what did not fit, in mid-work. Read git log, git status and git diff first; judge every uncommitted change on its merits (finish it, or undo it if it is half done and you would do it otherwise), run the tests, commit. The worktrees of the next wave (octa_wp3, octa_wp4) do not exist yet: step 3 is still to do. Do not merge anything a second time and do not start over."
 }
}

// args: { scratch, what, spec, base_worktree, base_branch, against, waves: [{ key, packages: [{ key, worktree, branch, task }], integrate }], context, review_specification, review_maintainer, documents }
const N = ARGS.scratch
const REPO = '/home/user/vivarium_eye_vessels'
const BASE = ARGS.base_worktree
const BASE_BRANCH = ARGS.base_branch
const AGAINST = ARGS.against
const env = wt => 'cd ' + wt + ' && PYTHONPATH=' + wt + '/src SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 /opt/vev/bin/python'

const TRAILERS = `Commit messages are in the imperative, say what changed and why, and end with exactly these two lines:
[Left out of this copy: the line that names the co-author of a commit.]
Claude-Session: https://claude.ai/code/session_01U4Qk2Zw65JYjTrDCWeGrpE`

const CONTEXT = `THE PROJECT
The package vivarium_eye_vessels (repository ${REPO}; read CLAUDE.md first) simulates the development of the blood vessels of the healthy human retina. It is being extended with the capillary beds, the depth of every vessel and a model of an OCT angiography (OCTA) instrument, so that simulated en face OCTA images with exact labels can pre-train machine-learning algorithms.

${ARGS.context}

THE SPECIFICATION is the authority: ${ARGS.spec}. Read the sections that your work names before you write. Where it is silent, contradicts itself or cannot be built as written, choose the simpler reading, do it, and report it. Where it says that a module is taken from a prototype, port that code, do not write it anew.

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
for (const wave of ARGS.waves) {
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
Do not edit CLAUDE.md, README.rst, CHANGELOG.rst or docs/ yet; report what they will have to say.${(ARGS.resume_notes || {})['integrate:' + wave.key] ? '\n\n' + ARGS.resume_notes['integrate:' + wave.key] : ''}`,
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
${ARGS.documents || ''}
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

You are an independent reviewer. The branch ${BASE_BRANCH} (worktree ${BASE}; do not change it, work on copies under ${N}/review_${ARGS.what}/<your label>/) holds new work: see git log and git diff against ${AGAINST}. You did not write it; assume it has defects. For every finding give the place, the evidence (what you ran) and a remedy.`
const reviews = await parallel([
  () => agent(
    `${REVIEW_HEAD}
Your label: specification. Your side is whether the code is what the specification says and whether it is right.
- For each module, go through the specification's text for it line by line: a function, a column, a rule or a default that is missing, different or added.
- Numbers: hold what the code computes against the values the specification quotes and against the prototypes and experiments it was ported from, on the same inputs.
- "No eye changes": grow four eyes with ${AGAINST} and with this branch and compare the node tables and the state entry for entry; check that nothing new reads the growth engine's generator.
- Determinism: the same call twice in fresh processes with different PYTHONHASHSEED; with numpy's AVX-512 and AVX2 code switched off (NPY_DISABLE_CPU_FEATURES); say what is the same to the last bit and what within a tolerance, and whether the tests ask for the right one.
- Tests: for each new test file make at least six mutants of the code that a good test should catch (a sign, an off-by-one, a swapped argument, a wrong default, a missing rule) and report the ones that survive.
${ARGS.review_specification || ''}`,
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
${ARGS.review_maintainer || ''}`,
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
