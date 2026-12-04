export const meta = {
  name: 'capillaries-base-packages',
  description: 'Build the pattern-independent base of the capillary model in the package (engine interface, tissue hashing, flow solver, network format, layer model, anatomy measurements), integrate, review from two sides, fix and check',
  phases: [
    { title: 'Implement', detail: 'four work packages on branches of their own' },
    { title: 'Integrate', detail: 'one branch, then the layer model and the anatomy measurements on top' },
    { title: 'Document', detail: 'documents, packaging, whole suite' },
    { title: 'Review', detail: 'two independent reviewers: against the specification, and as a maintainer' },
    { title: 'Fix', detail: 'findings fixed and checked' },
  ],
}

const N = args.scratch
const REPO = '/home/user/vivarium_eye_vessels'
const D = N + '/octa/design'
const SPEC = D + '/capillaries_spec.md'
const BASE = N + '/wt/cap_base'
const env = wt => 'cd ' + wt + ' && PYTHONPATH=' + wt + '/src SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 /opt/vev/bin/python'

const TRAILERS = `Commit messages are in the imperative, say what changed and why, and end with exactly these two lines:
[Left out of this copy: the line that names the co-author of a commit.]
Claude-Session: https://claude.ai/code/session_01U4Qk2Zw65JYjTrDCWeGrpE`

const CONTEXT = `THE PROJECT
The package vivarium_eye_vessels (repository ${REPO}; read CLAUDE.md first) simulates the development of the blood vessels of the healthy human retina. It is being extended with the capillary beds and the depth of every vessel. The specification of that extension is ${SPEC} (final, version 2; an attack on version 1 and the answers are ${D}/judging/spec_attack.md and spec_answers.md). It was written from three prototypes that independent judges measured: ${D}/mesh, ${D}/units, ${D}/growth (design.md and proto/ in each; they run on the engine as it was at commit c632059, a copy of which is ${N}/wt/engine_pin). The specification says for every part which prototype it comes from; where a module is "nearly as it is" in a prototype, port that code, do not write it anew.

WHAT IS BUILT NOW, AND WHAT IS NOT
Only the base that does not depend on the pattern of the beds: work packages 0 to 4 and 10 of the specification's section 9 (the engine interface, tissue.py, hemo.py, interchange.py, layers.py, and vnv/capillary_anatomy.py). The bed generators, the fields, the wiring and capillaries.py are NOT built now: the pattern of the beds is being redesigned in a second round, because blind raters told every prototype from real images. Build nothing that fixes the pattern.

RULES OF THE PACKAGE (CLAUDE.md has them in full)
- No existing output changes: the eye of a seed is the eye it was (tests/test_retina_engine.py holds that), the node table and everything computed from it stay as they are, and nothing new draws from the engine's random generator.
- Python 3.11 to 3.13; type hints on every function; black with line length 94 and isort with the black profile (the pinned versions are in setup.py; run /opt/vev/bin/black and /opt/vev/bin/python -m isort); sparse comments; descriptive names; docstrings that say what a function gives, in plain words.
- Code and documents say nothing about how the work was organised, name no development tool and no AI product.
- Data-use rules: no image or label of the ROSE datasets enters the repository; numbers measured on them may, with their citation.
- Parameters live in a dictionary with defaults, are merged by a function that refuses unknown names and lists of the wrong length, as plexus.parameters does.
- Do not touch CODEOWNERS, .github/, update_readme.py, environment.sh, artifact_requirements.txt, LICENSE, .zenodo.json, or __uri__ in __about__.py.
- ${TRAILERS}
- Commit on your branch only. Never push, never create a pull request, never touch the checkout at ${REPO} (work in the worktree you are given).

MACHINE
Four cores and 15 GB of memory that other jobs share: one process at a time, keep any process under about 2 GB. The whole test suite takes 10 to 15 minutes; run the tests of your own files often and the whole suite only where your task says so.`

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
  },
  required: ['branch', 'commit', 'files', 'public_functions', 'tests', 'departures', 'not_done'],
}

const PACKAGES = [
  {
    key: 'wp0', wt: N + '/wt/cap_wp0', branch: 'wip/cap-wp0',
    task: `Work package 0, the engine interface. Add to the growth engine's public interface what the specification's section 1.1 and work package 0 name (site_demand, eye_anatomy, and state["seed"] as a documented entry), in src/vivarium_eye_vessels/retina/plexus.py and retina/__init__.py, with tests in tests/test_retina_engine.py. Nothing about an existing eye may change: run tests/test_retina_engine.py and tests/test_retina_network.py and the dataset tests (tests/test_retina_dataset.py) before you commit. eye_anatomy must give the anatomy of a seed without growing the eye and must equal state["anat"] of the grown eye, entry for entry, for several seeds. Do not edit documents; say in your report what the documents will have to say.`,
  },
  {
    key: 'wp1', wt: N + '/wt/cap_wp1', branch: 'wip/cap-wp1',
    task: `Work package 1, retina/tissue.py: randomness fixed in the tissue. Port ${D}/growth/proto/tissue.py as the specification's sections 1.1 (tissue.py) and 6.1 say: hashes of whole-number names in place of its three uses of default_rng, seed_key, square_lattice, the list of streams. Tests 1 to 6 of section 8 in tests/test_retina_tissue.py. A hash must give the same number on every machine and for every length of seed that the engine accepts; test the values of a few hashes against numbers written into the test.`,
  },
  {
    key: 'wp2', wt: N + '/wt/cap_wp2', branch: 'wip/cap-wp2',
    task: `Work package 2, retina/hemo.py: viscosity, conductance and the sparse solve of flow in a network. Port ${D}/growth/proto/hemo.py nearly as it is, as the specification's sections 1.1 (hemo.py) and 5.4 say. Tests 14 to 16 of section 8 in tests/test_retina_hemo.py, on small hand-made networks whose answer is known in closed form (a single tube, tubes in series and in parallel, a ladder), and conservation at every junction of a random network.`,
  },
  {
    key: 'wp3', wt: N + '/wt/cap_wp3', branch: 'wip/cap-wp3',
    task: `Work package 3, retina/interchange.py: exchange format version 1 of the three-dimensional network of a field (nodes, segments, a layer file of eleven surfaces, a description), with save, load and validate, as the specification's section 1.3 defines it column by column. Start from ${D}/kit/interchange.py (version 0; its crude renderer does not go into the package). Tests in tests/test_retina_interchange.py: a round trip that gives every table back bit for bit, and a validate that names what is wrong with a hand-made network for each rule of section 1.3. If the format writes files that the package reads back, check what tests/test_packaging.py asks of new modules.`,
  },
]

phase('Implement')
const built = await parallel(PACKAGES.map(p => () => agent(
  `${CONTEXT}

YOUR TASK
${p.task}
Work in the worktree ${p.wt} (branch ${p.branch}, created from the development branch). Run Python as: ${env(p.wt)} -m pytest -q --no-header -p no:cacheprovider tests/<your test file>
Read the specification's sections that your package names, and section 8 for its tests, before you write. The specification is the authority; where it is silent, contradicts itself or cannot be built as written, choose the simpler reading, do it, and report it. Commit your work on the branch when your tests pass and black and isort are clean.`,
  { label: 'implement:' + p.key, phase: 'Implement', schema: WP_SCHEMA },
)))

phase('Integrate')
const integrated = await agent(
  `${CONTEXT}

YOUR TASK: integrate four work packages and build the next two on top.
Four colleagues built work packages 0 to 3 on branches of their own, each from the development branch: ${JSON.stringify(built)}
1. In the worktree ${BASE} (branch wip/capillaries-base, at the development branch's head) merge the four branches (git merge --no-ff, one after the other; they touch different files, resolve what conflicts all the same). Run the tests of the new files and the engine, network, dataset and packaging tests.
2. Work package 4, retina/layers.py: the layer model of the specification's section 2 and 1.1 (Layers), ported from ${D}/units/proto/layers.py with what version 2 of the specification adds (the outer boundaries, bed_present, bed_length and bed_depth kept apart, the fibre axis of growth), traits by hash through tissue.py, the engine's parameters passed in as the specification says. Tests 7 to 13 of section 8 in tests/test_retina_layers.py. Commit.
3. Work package 10, src/vivarium_eye_vessels/vnv/capillary_anatomy.py: the targets of the specification's section 7 as functions on a network in the exchange format, a port of the anatomy judge's code (${D}/judging/anatomy_code/, with its self-tests) to the package's style, with tests 54 and 55 in tests/test_vnv_capillary_anatomy.py on synthetic networks whose answers are known. A measurement that a target of section 7 needs and that cannot be made without the beds is written and tested on a synthetic network all the same. Commit.
Run Python as: ${env(BASE)} -m pytest ...
Do not edit CLAUDE.md, README.rst, CHANGELOG.rst or docs/ yet; report what they will have to say.`,
  { label: 'integrate', phase: 'Integrate', schema: WP_SCHEMA },
)

phase('Document')
const documented = await agent(
  `${CONTEXT}

YOUR TASK: documents, packaging and the whole suite for the base of the capillary model.
The branch wip/capillaries-base in the worktree ${BASE} holds work packages 0 to 4 and 10. What their authors reported: ${JSON.stringify({ built, integrated })}
1. Read every new and changed file. Then bring the documents up to what the code is, in the manner of the documents as they stand (read how docs/model.md, docs/validation.md, CLAUDE.md, README.rst and CHANGELOG.rst speak, and write like them): the new functions of the engine interface (CLAUDE.md and retina/__init__.py agree word for word where they state the interface); the new modules under "Architecture" in CLAUDE.md; a section of docs/model.md on the layer model, tissue-fixed randomness and the network format, which says plainly that capillary beds are not in the package yet; an entry in CHANGELOG.rst under Unreleased; the number of tests wherever the documents give it. Every number in a document is one you computed or read from the code.
2. Packaging: setup.py, MANIFEST.in and tests/test_packaging.py as they need to be for the new modules and for any data file.
3. Run black --check, isort --check, the reStructuredText check (uv run --no-project --with docutils --with pygments python ${N}/merge/rst_check.py README.rst CHANGELOG.rst) and the WHOLE test suite once at the end: ${env(BASE)} -m pytest -q --no-header -p no:cacheprovider
Commit. Report the count of tests and anything that fails.${args.resume_document ? '\n\n' + args.resume_document : ''}`,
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

You are an independent reviewer. The branch wip/capillaries-base (worktree ${BASE}; do not change it, work on copies under ${N}/review_capillaries/<your label>/) adds the base of the capillary model: see git log and git diff against the development branch (commit 3c41a5f). You did not write it; assume it has defects. For every finding give the place, the evidence (what you ran) and a remedy.`
const reviews = await parallel([
  () => agent(
    `${REVIEW_HEAD}
Your label: specification. Your side is whether the code is what the specification says and whether it is right.
- For each module, go through the specification's text for it (sections 1.1, 1.3, 2, 5.4, 6.1, 7) line by line: a function, a column, a rule or a default that is missing, different or added.
- Numbers: the layer model against the values the specification quotes for it (thicknesses, depths of the beds at 1 mm temporal, the area of the avascular zone over many eyes); the hashes against the growth prototype's for the same names; the flow solver against closed forms and against the growth prototype's solve of one of its own networks (${D}/growth/networks); the anatomy measurements against the anatomy judge's numbers for one network of each round 1 design (${D}/judging/anatomy.json).
- "No eye changes": grow four eyes with the development branch and with this branch and compare the node tables and the state entry for entry; check that nothing new reads the engine's generator.
- Determinism across code paths: run the new tests with numpy's AVX-512 and AVX2 code switched off (NPY_DISABLE_CPU_FEATURES) and compare a few hashes and a layer model.
- Tests: for each new test file make at least six mutants of the code that a good test should catch (a sign, an off-by-one, a swapped argument, a wrong default, a missing rule) and report the ones that survive.`,
    { label: 'review:specification', phase: 'Review', schema: FINDINGS_SCHEMA },
  ),
  () => agent(
    `${REVIEW_HEAD}
Your label: maintainer. Your side is what a maintainer and a reader meet.
- The documents against the code: every sentence of CLAUDE.md, docs/model.md, README.rst and CHANGELOG.rst that the branch added or changed, held against what the code does; the interface as CLAUDE.md and retina/__init__.py state it; counts of tests and parameters.
- The rules of the package: type hints everywhere, black and isort clean, no word about how the work was organised, no development tool or AI product named, the governance files byte for byte as on the development branch, parameters refused by name as plexus.parameters does, data-use rules (no array that comes from a restricted image; numbers with their citations).
- Packaging: build a wheel from a clone of the branch, install it into a fresh environment with uv, import every new module from the wheel and run the new tests against the installed package; tests/test_packaging.py.
- Errors a user meets: wrong arguments to every public function (a negative seed, an unknown parameter, a network file with a column missing, a field outside the eye): is the message one sentence that names what is wrong?
- Whether anything in the new modules already fixes the pattern of the beds, which must stay open.
- The whole test suite once, and its time.`,
    { label: 'review:maintainer', phase: 'Review', schema: FINDINGS_SCHEMA },
  ),
])

const findings = reviews.filter(Boolean).flatMap(r => r.findings)
const survivors = reviews.filter(Boolean).flatMap(r => r.surviving_mutants)
log(findings.length + ' findings, ' + survivors.length + ' surviving mutants')

phase('Fix')
const fixed = await agent(
  `${CONTEXT}

YOUR TASK: fix what two reviewers found on the branch wip/capillaries-base (worktree ${BASE}).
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

YOUR TASK: the last check before the branch wip/capillaries-base (worktree ${BASE}; do not change it) is merged into the development branch.
What the reviewers found: ${JSON.stringify(findings)}. Surviving mutants: ${JSON.stringify(survivors)}. What the fixer reports: ${JSON.stringify(fixed)}
1. For each finding and mutant: is it closed? Run its scenario again or make the mutant again in a copy.
2. The whole suite once, black --check, isort --check, the reStructuredText check, git diff --check against the development branch.
3. No existing output changes: four eyes (two with default parameters, two with a coarse plexus) grown with the development branch (commit 3c41a5f) and with this branch give the same node tables and the same state, entry for entry; 'simulate run' of the shipped specification writes the same result files; a dataset of two eyes written by vessel_dataset is the same bytes.
4. Read the whole diff once more for anything that names a tool or says how the work was organised, and for anything that fixes the pattern of the beds.
Verdict: ready to merge, ready with small fixes (name them), or not ready.`,
  { label: 'check', phase: 'Fix', schema: CHECK_SCHEMA },
)

return { built, integrated, documented, findings, survivors, fixed, checked }