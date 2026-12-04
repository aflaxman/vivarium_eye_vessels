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
 "what": "instrument_stage2",
 "spec": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/instrument_v3/instrument_spec_v3.md",
 "base_worktree": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/octa_base",
 "base_branch": "wip/octa-instrument",
 "against": "7315828cb5f38470ca0e5f61c1e3ef85bc8e5f98",
 "context": "WHAT IS BUILT NOW, AND WHAT IS NOT\nThe OCTA instrument model, second stage, by version 3 of the instrument specification (5,470 lines; written from version 2 and from the experiments and independent checks since, reviewed twice, reworked). The core is built and checked on this branch (work packages 0 to 5: vnv/octa_measures.py and the subpackage src/vivarium_eye_vessels/octa/ with presets.py, surfaces.py, raster.py, randomise.py, scene.py, acquire.py; 940 tests; tip 7315828). Built now, in four waves: C (the core amended); then 6 (reflectance, static noise, tails, composition, removal), 7a (motion: the plan), 8a (labels without motion) and 11a (the measures at equal length of line) side by side; then 7b (motion into the chain) and 10 (the data set command); then 8b (labels through displaced B-scans). NOT built now: 9 (the fit of the presets and the calibration of the labels) and 11b (the report), which need networks of the capillary model.\nThe capillary model is being ported into the package on another branch and no network of it exists yet: everything here is built and tested on the stand-in networks of section 10.1 of the specification (a synthetic network that a test builds; networks of earlier prototypes in the cache directory ~/.cache/vivarium_eye_vessels/octa_gate/, 21 files, which is not distributed: tests that read them are skipped where they are absent). Nothing found on a stand-in is a result about the model's eyes.\nNo number of a preset changes in this stage: the forms (the law of a look, the count of looks) are declared words of a preset and every preset keeps the form its numbers were set with (decision D20). No number is fitted on a test part of a real label set, and no real picture or number of a single real picture enters the repository.\nThis branch is NOT merged into the development branch by anybody in this stage, and nothing is pushed: the merge is the coordinator's and waits. [Left out of this copy: a passage written for the owner of the project.]\nReference code, to port and to hold the package code against, is named by each entry of 10.2; it lies under /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/ (design/judging_instrument/answer_work/scripts, round2/judging/sets/code, continuity, grader). Files under octa/restricted/ hold restricted data: read numbers, copy no picture and no per-pixel array.\nWhat the last check of the built core found, and what was decided on it: /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/instrument_v3/LAST_CHECK_RESULT.md. What the two reviews of the specification found and what became of each finding: the last part of /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/instrument_v3/changes.md.\nA person whose pronouns nobody has stated (an author of a paper, a rater, a grader) is never called he or she in code, tests or documents: the name, or they.",
 "waves": [
  {
   "key": "c",
   "packages": [
    {
     "key": "c",
     "worktree": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/octa_c",
     "branch": "wip/octa-c",
     "task": "Work package C of section 10.2 of the instrument specification, version 3: the core amended. Your entry in 10.2 names your files, the sections to read, the tests, what you need from other packages and what you hand on. Build exactly that. Read first: the head of the specification, section 0 (the decisions), section 1 (what is built and the public names), 10.1 (the networks to build and check on), your entry in 10.2, then every section that the entry names, and 9.1 and 9.3 for the wording of your tests. Read the built modules that you call or change before you write. This package changes built code: before you write anything, take the numbers that your entry asks to be taken at the tip (T-A20: the quotient 0.697 within 0.02) and run the tests of the eight built test files once, so that you know what passes now. No picture of a preset as it stands may change: show it for every preset on the synthetic network by the bytes of a picture before and after your work. The key of the measures that named an author with a pronoun is already renamed on the branch (as_mo_2016_with_mo_lumens); look for other gendered pronouns for authors, raters or graders in the code, tests and documents of the instrument and make them neutral (they, their, or the name). The list of forbidden words leaves the repository, as the specification says."
    }
   ],
   "integrate": "3. Check the merge condition of package C as its entry in 10.2 states it, and say with numbers whether every picture of every preset on the synthetic network is byte for byte what it was at commit 7315828.\n4. Then prepare the next wave: from the integrated branch create four worktrees with branches of their own, with exactly these commands: git -C /home/user/vivarium_eye_vessels worktree add /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/octa_6 -b wip/octa-6 wip/octa-instrument ; git -C /home/user/vivarium_eye_vessels worktree add /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/octa_7a -b wip/octa-7a wip/octa-instrument ; git -C /home/user/vivarium_eye_vessels worktree add /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/octa_8a -b wip/octa-8a wip/octa-instrument ; git -C /home/user/vivarium_eye_vessels worktree add /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/octa_11a -b wip/octa-11a wip/octa-instrument . Check that each holds the merged modules."
  },
  {
   "key": "d",
   "packages": [
    {
     "key": "6",
     "worktree": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/octa_6",
     "branch": "wip/octa-6",
     "task": "Work package 6 of section 10.2 of the instrument specification, version 3: reflectance, static noise, tails, composition, removal. Your entry in 10.2 names your files, the sections to read, the tests, what you need from other packages and what you hand on. Build exactly that. Read first: the head of the specification, section 0 (the decisions), section 1 (what is built and the public names), 10.1 (the networks to build and check on), your entry in 10.2, then every section that the entry names, and 9.1 and 9.3 for the wording of your tests. Read the built modules that you call or change before you write. You are the one package of this wave that edits octa/acquire.py and tests/test_octa_acquire.py; the others do not touch them."
    },
    {
     "key": "7a",
     "worktree": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/octa_7a",
     "branch": "wip/octa-7a",
     "task": "Work package 7a of section 10.2 of the instrument specification, version 3: motion: the plan and its arrays. Your entry in 10.2 names your files, the sections to read, the tests, what you need from other packages and what you hand on. Build exactly that. Read first: the head of the specification, section 0 (the decisions), section 1 (what is built and the public names), 10.1 (the networks to build and check on), your entry in 10.2, then every section that the entry names, and 9.1 and 9.3 for the wording of your tests. Read the built modules that you call or change before you write. You write octa/motion.py and its tests and do not touch octa/acquire.py."
    },
    {
     "key": "8a",
     "worktree": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/octa_8a",
     "branch": "wip/octa-8a",
     "task": "Work package 8a of section 10.2 of the instrument specification, version 3: labels without motion. Your entry in 10.2 names your files, the sections to read, the tests, what you need from other packages and what you hand on. Build exactly that. Read first: the head of the specification, section 0 (the decisions), section 1 (what is built and the public names), 10.1 (the networks to build and check on), your entry in 10.2, then every section that the entry names, and 9.1 and 9.3 for the wording of your tests. Read the built modules that you call or change before you write. A label of a data set is drawn from the truth of the network (decision D21): a rule may choose among true vessels and never draws from the picture. A policy is a data record: an experiment that is planned will change the start values of the policies without changing the code that draws, so hold that seam by a test."
    },
    {
     "key": "11a",
     "worktree": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/octa_11a",
     "branch": "wip/octa-11a",
     "task": "Work package 11a of section 10.2 of the instrument specification, version 3: the measures at equal length of line. Your entry in 10.2 names your files, the sections to read, the tests, what you need from other packages and what you hand on. Build exactly that. Read first: the head of the specification, section 0 (the decisions), section 1 (what is built and the public names), 10.1 (the networks to build and check on), your entry in 10.2, then every section that the entry names, and 9.1 and 9.3 for the wording of your tests. Read the built modules that you call or change before you write. It reads pictures only and needs nothing of octa/. The reference code is the continuity experiment's (the specification names the files); port its definitions and hold your functions against it on the same synthetic pictures."
    }
   ],
   "integrate": "3. Check that the four packages fit: what package 6 hands to labels (the noise level, the removal masks), what the plan of 7a hands to the chain, and that 8a and 11a import nothing they should not.\n4. Then prepare the next wave: git -C /home/user/vivarium_eye_vessels worktree add /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/octa_7b -b wip/octa-7b wip/octa-instrument ; git -C /home/user/vivarium_eye_vessels worktree add /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/octa_10 -b wip/octa-10 wip/octa-instrument . Check that each holds the merged modules."
  },
  {
   "key": "e",
   "packages": [
    {
     "key": "7b",
     "worktree": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/octa_7b",
     "branch": "wip/octa-7b",
     "task": "Work package 7b of section 10.2 of the instrument specification, version 3: motion: into the chain. Your entry in 10.2 names your files, the sections to read, the tests, what you need from other packages and what you hand on. Build exactly that. Read first: the head of the specification, section 0 (the decisions), section 1 (what is built and the public names), 10.1 (the networks to build and check on), your entry in 10.2, then every section that the entry names, and 9.1 and 9.3 for the wording of your tests. Read the built modules that you call or change before you write. You are the one package of this wave that edits octa/acquire.py and its tests."
    },
    {
     "key": "10",
     "worktree": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/octa_10",
     "branch": "wip/octa-10",
     "task": "Work package 10 of section 10.2 of the instrument specification, version 3: the data set command. Your entry in 10.2 names your files, the sections to read, the tests, what you need from other packages and what you hand on. Build exactly that. Read first: the head of the specification, section 0 (the decisions), section 1 (what is built and the public names), 10.1 (the networks to build and check on), your entry in 10.2, then every section that the entry names, and 9.1 and 9.3 for the wording of your tests. Read the built modules that you call or change before you write. Read src/vivarium_eye_vessels/retina/dataset.py and tests/test_retina_dataset.py first: the rules of a data set of this package (CLAUDE.md, 'Dataset Rules') hold for this one too: every number of a README is computed from the run, the data dictionary and the files are held against each other, and the README says what the data are not. Until packages 7b and 8b are merged every scan is rendered with the refused settings off and the data set says so. The capillary model is not in the package: the command runs on networks that it is given, and says plainly that it cannot grow one yet."
    }
   ],
   "integrate": "3. Check that the nominal scan of every preset now gives a picture (no setting is refused any more), and that the data set command writes a data set from the named stand-in network that its own checks pass.\n4. Then prepare the next wave: git -C /home/user/vivarium_eye_vessels worktree add /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/octa_8b -b wip/octa-8b wip/octa-instrument . Check that it holds the merged modules."
  },
  {
   "key": "f",
   "packages": [
    {
     "key": "8b",
     "worktree": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/octa_8b",
     "branch": "wip/octa-8b",
     "task": "Work package 8b of section 10.2 of the instrument specification, version 3: labels through displaced B-scans. Your entry in 10.2 names your files, the sections to read, the tests, what you need from other packages and what you hand on. Build exactly that. Read first: the head of the specification, section 0 (the decisions), section 1 (what is built and the public names), 10.1 (the networks to build and check on), your entry in 10.2, then every section that the entry names, and 9.1 and 9.3 for the wording of your tests. Read the built modules that you call or change before you write. "
    }
   ],
   "integrate": "3. State plainly, with numbers, what of the chain now runs end to end on the stand-in networks: a drawn scan of every preset with motion gives a picture and its labels in the acquired geometry; what the data set command now writes; the bench (time and peak memory of a scene, an acquisition and a label at 3 mm and at 6 mm) beside the limits of the specification; and what still waits for networks of the capillary model (the fits, the calibration of the labels, the report)."
  }
 ],
 "documents": "The instrument is under construction. The documents say what the octa subpackage can do after this stage (build a scene from a network in the exchange format, acquire a picture of a slab for a preset with static noise, tails, removal and motion, draw labels from the truth in the acquired geometry, write a data set from networks that it is given, measure pictures) and what is not there yet (the fit of the presets, the calibration of the labels, the report, a capillary model that could give it eyes: so every preset number is a start value or rests on what its EVIDENCE says, and no data set of the model's eyes can be made). Every command that the documents name exists and starts. [Left out of this copy: a passage written for the owner of the project.] The documents name no fitted realism and promise none.",
 "review_specification": "- The nominal scan and a drawn scan with motion of every preset on the synthetic network and on the cached networks: run them, and hold the package's chain against the reference scripts that the specification names for packages 6, 7 and 8, statistic by statistic, with the tolerance the specification gives.\n- That no picture of the core changed without a declared reason: every preset on the synthetic network with the new steps switched off against the same picture at commit 7315828.\n- Labels: that every label is drawn from the truth and none from the picture (read the code for a read of a picture array in the drawing of a label); on the tree stand-in, that a policy keeps or drops whole vessels; that changing a start value of a policy changes no code path.\n- The data set command: write a data set from the named stand-in, and hold its README, its data dictionary and its files against each other as tests/test_retina_dataset.py does for the other command; every sentence of the README that states a number.\n- Presets: that no number changed against commit 7315828 and that every new field has its evidence.",
 "review_maintainer": "- Tests that need the cached networks are skipped where the cache is absent: run the suite with VEV_DATA_DIR set to an empty directory and with the cache present.\n- Time and peak memory of a scene, an acquisition with every step, and the labels at 3 mm and at 6 mm against the limits of the specification.\n- That the octa subpackage imports no Vivarium and nothing of vnv, that vnv reads no real data set by itself, and that the new console script starts (tests/test_packaging.py).\n- Run the tests of the octa files with NPY_DISABLE_CPU_FEATURES=\"X86_V4 AVX512_ICL AVX512_SPR\" as well: say what is the same to the last bit and what within a tolerance, and whether the tests ask for the right one.\n- No gendered pronoun for an author, a rater or a grader anywhere in the branch's code, tests and documents."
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
