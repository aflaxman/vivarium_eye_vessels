export const meta = {
  name: 'capillary-specification-v3',
  description: 'The capillary specification rewritten around the pattern that three rounds of prototypes arrived at, with work packages for porting the prototype into the package; two independent reviews; fixes',
  phases: [
    { title: 'Write', detail: 'version 3 of the specification from the refined prototype as built, and the plan of the port' },
    { title: 'Review', detail: 'the text against the code of the prototype; and read as a builder would have to build from it' },
    { title: 'Fix', detail: 'findings worked in; the work packages returned as data' },
  ],
}

const N = args.scratch
const D = N + '/octa/design'
const V3 = D + '/v3'
const R2 = N + '/octa/round2'
const R3 = N + '/octa/round3'
const C = R3 + '/combined'
const JA = R2 + '/judging/anatomy'
const JB = R3 + '/judging/anatomy_b'
const PIN = N + '/wt/engine_pin'
const BASE = args.base_worktree
const PY = 'PYTHONPATH=' + PIN + '/src:' + D + '/kit SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 nice -n 15 /opt/vev/bin/python'
const NOTES = args.notes ? '\nNOTES FROM THE COORDINATOR (newer than everything above; where they differ, the notes hold)\n' + args.notes + '\n' : ''

const CONTEXT = `THE PROJECT
The Python package vivarium_eye_vessels (repository /home/user/vivarium_eye_vessels; its CLAUDE.md describes it) simulates the development of the blood vessels of the healthy human retina: for one eye (one seed) the arteriole tree and the venule tree in one plane, with calibers down to about 8 um. It is being extended with the capillary beds, the depth of every vessel and a model of an OCT angiography (OCTA) instrument, so that simulated en face OCTA images with exact labels can pre-train machine-learning algorithms. The aim of this stage: healthy eyes, realistic enough for that use.

WHERE THINGS STAND
- The capillary specification, version 2: ${D}/capillaries_spec.md (2,043 lines). Its frame stands and part of it is built: the engine interface, tissue.py, hemo.py, interchange.py (the exchange format of a network, version 1), layers.py (the layer model and the avascular zone) and vnv/capillary_anatomy.py (the measurements on a network) are package code with tests on the branch wip/capillaries-base, checked out at ${BASE} (work packages 0 to 4 and 10 of section 9; two reviews are being worked in there now, so read it and do not change it).
- What version 2 got wrong is its pattern of a planar bed (3.1, 3.2: a honeycomb; it named that as its largest risk). Three rounds of prototypes replaced it. The pattern that stands is the refined combined prototype of round 3: ${C}/ (design.md, 573 lines; proto/ with README.txt, about 4,400 lines in assemble.py, bedgrow.py, beds.py, field.py, sprout.py, plan.py, wire.py, layers.py, tissue.py, hashing.py; networks/ for the eyes 6001 to 6008 at 3 mm and 6001 at 6 mm; measured.json; log.md). It starts from round 2's "sprouts" (${R2}/sprouts: tips that grow by local rules from seeds on a lattice fixed in the tissue, fuse, branch and regress) and takes parts from the other designs and from the rig of version 2.
- Two independent judges measured it. The second report: ${JB}/report.md and report.json (code in ${JB}/code). Verdict: every rule kept (the same tissue in 64 comparisons of two fields on twelve eyes, the same bytes from fresh processes, a removal whose bound of 0.5 mm holds, no lumen from a solve, cost inside the limits: a 3 mm field in under 20 s and 1 GB), and the only design in which every vessel lies on a way from an artery to a vein whatever field is cut. Owed: flow (the solve needs 68 mmHg at the arterial roots where the tree has 47, and the flow is uneven); a stated bound for the reach of growth (measured 0.87 mm of the 1.0 mm built); the superficial bed's largest connected part 0.948 / 0.938 where 0.95 is asked; a loop of the intermediate bed 38 % too large; lumens of the superficial and the intermediate bed through each other nine times per field near the fovea. In pictures its superficial slab is no nearer to real scans than sprouts'.
- Two parts are being settled elsewhere and are NOT yours to design; give each a clear interface and say that its text follows:
  (a) the bed of the nerve fibre layer (section 3.6): the prototype still carries round 1's rule; a stage that rebuilds it by the text of 3.6 is under way (${R3}/nfl/ when it exists);
  (b) the thinnest drawn vessels near the macula (section 4): which vessels of the node table are drawn at all, and how the beds are fed from them. Two designs on top of the prototype (${N}/octa/macula/dissolve/, ${N}/octa/macula/branches/: design.md each) are before a judge (${N}/octa/macula/judge/), and a study of the growth engine runs beside it. Until that is decided the prototype's own rule (the cut of version 2, section 4) is what the port carries.
- A decision that bears on priorities (log of experiments, decision D15): a test in which networks were trained on simulated pictures alone and scored on real labels found that the rule of the labels and the choice of slab move the score by 3 to 4 points each and the capillary pattern by 0 to 2 (unverified, an independent check is pending). So the pattern gets no further design round now: the task is to get the pattern that stands into the package, correct and tested, not to improve it.
${NOTES}
RULES OF EVIDENCE AND OF THE TEXT
- The CODE of the prototype is the source for what the pattern does; its design.md is orientation and may be behind the code. Where they differ, the code holds and you say so.
- A number of a generator that was set on data is listed with what it was set on. No number may lean on a test part (Giarratano's regions 31 to 55, the ROSE-1 test folders, all of OCTA-500).
- No composite realism score, anywhere.
- A specification is written for a reader who has not seen the prototypes: every rule complete enough to build from, every parameter with its default, unit and source, every term defined once. Plain words; no mention of how the work was organised, of tools or of who wrote what ("round 2", "the judge", "sprouts" may appear in a section on evidence and sources, as version 2 names its sources, never in a rule).
- When you pass on what a colleague found and nobody checked, say that it is unverified.

TOOLS AND RULES
- Python for running the prototype: ${PY} script.py (the prototype's README.txt says how a field is built; growing an eye takes 6 to 15 s; the prototype caches grown eyes beside itself: point the cache into your own folder).
- The machine has four cores and 15 GB that many jobs share; a queue of network trainings has priority. Run every compute at nice 15 (the command above does), one process at a time, one thread, any process under about 2 GB. Do not import torch. This task is reading and writing first: run the prototype to check a claim, not to explore.
- Write only under ${V3}/. Do not edit version 2, the prototypes, the judges' folders, the worktree ${BASE} or the repository.
- Keep a running log (${V3}/log.md); read the clock (date -u) for every time you write down. A cut stage continues from its log and from what is on disk.
- Evidence that arrives after this task was written is put into ${V3}/ as files named NOTE_FROM_THE_COORDINATOR_<time>.md: look for them when you start and about every hour, and say in your log that you read them.
- Put nothing that identifies a person or this project into any web request.`

const WRITE_SCHEMA = {
  type: 'object',
  properties: {
    spec_path: { type: 'string' },
    summary: { type: 'string', description: 'what version 3 changes against version 2, section by section, in plain words' },
    code_and_design_differ: { type: 'array', items: { type: 'string' }, description: 'where the prototype code and its design.md differ, and which the text follows' },
    rules_not_carried: { type: 'array', items: { type: 'string' }, description: 'rules of version 2 that version 3 strikes or replaces, each with the evidence' },
    open_in_the_text: { type: 'array', items: { type: 'string' }, description: 'what the text leaves open, each with who settles it and the interface it has to the rest' },
    work_packages: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          key: { type: 'string' },
          title: { type: 'string' },
          files: { type: 'array', items: { type: 'string' } },
          sections: { type: 'string' },
          ported_from: { type: 'array', items: { type: 'string' } },
          public_functions: { type: 'array', items: { type: 'string' } },
          tests: { type: 'string' },
          needs: { type: 'array', items: { type: 'string' } },
          wave: { type: 'integer' },
          size: { type: 'string' },
        },
        required: ['key', 'title', 'files', 'sections', 'ported_from', 'public_functions', 'tests', 'needs', 'wave', 'size'],
      },
    },
    reference_test: { type: 'string', description: 'how the port is held against the prototype: which eyes and fields, what must be equal and to what tolerance, where the reference files are' },
    questions_for_the_owner: { type: 'array', items: { type: 'string' } },
  },
  required: ['spec_path', 'summary', 'code_and_design_differ', 'rules_not_carried', 'open_in_the_text', 'work_packages', 'reference_test', 'questions_for_the_owner'],
}

const REVIEW_SCHEMA = {
  type: 'object',
  properties: {
    report_path: { type: 'string' },
    findings: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          where: { type: 'string' },
          what: { type: 'string' },
          evidence: { type: 'string' },
          severity: { type: 'string', enum: ['would build the wrong thing', 'cannot be built as written', 'ambiguous', 'missing', 'minor'] },
          proposed_text: { type: 'string' },
        },
        required: ['where', 'what', 'evidence', 'severity', 'proposed_text'],
      },
    },
    checked_and_right: { type: 'array', items: { type: 'string' } },
    verdict: { type: 'string' },
  },
  required: ['report_path', 'findings', 'checked_and_right', 'verdict'],
}

phase('Write')
const written = await agent(
  `${CONTEXT}

YOUR TASK: write version 3 of the capillary specification, ${V3}/capillaries_spec_v3.md, and in it the plan for porting the prototype into the package.

Read first, in this order: version 2 in full (it is long; its sections 0, 1, 3, 5, 6, 8, 9 and the appendix matter most); ${C}/design.md; ALL of the prototype's code (${C}/proto: README.txt, then hashing.py, tissue.py, layers.py, plan.py, beds.py, sprout.py, bedgrow.py, wire.py, field.py, assemble.py); section 0, the rules and "what is left" of ${JB}/report.md; the package code on the base: ${BASE}/src/vivarium_eye_vessels/retina/{tissue,hemo,interchange,layers}.py, retina/__init__.py, vnv/capillary_anatomy.py and ${BASE}/docs/model.md (the sections on depth and beds), so that version 3 names the functions that exist as they are named there.

WHAT VERSION 3 IS
Version 2 with its pattern replaced by what was built and measured, and everything that follows from that. Start from a copy of version 2 and keep what stands (say in a short section at the head what changed and why, with the evidence; keep version 2's table of decisions and add the new ones).
1. Section 3.1 and 3.2 (the planar beds): the rules of the prototype as the code runs them, bed by bed and step by step: the seeds on a lattice fixed in the tissue; how a tip grows, turns, branches, fuses and regresses; what a bed reads from the bed built before it; the ring at the avascular zone; the third dimension of the superficial and the intermediate bed; the deep bed's convergence on its venules; the removal with its bounded reach; the capillary-free zone beside arteries (3.3). Each rule so that a builder who has never seen the prototype writes the same function: inputs, outputs, the hash that makes each choice (which whole numbers name the thing), the order of steps where order matters and the proof that it does not where it must not, every parameter with default, unit and source.
2. Section 5 (places, pathways, ties, vessels between beds, lumens, flow) as the prototype has them; where it departs from version 2, the old rule struck with the reason. Flow is owed: write what the solve gives now (the second judge's numbers), that it is outside F3 to F7, and that the rule of places and pathways is the open point; do not design a repair.
3. Section 6 (randomness, independence of the field): the rules A1 to A3 of round 3 as requirements, the halo that is built (1.0 mm) and saved, the reach as measured by rule (removal 0.5 mm, a way 0.30 mm) and the plain statement that growth has a measured reach (0.87 mm) and no proven bound, with the test that guards it.
4. Section 7 (targets): each target of version 2 with what the second judge measured for this pattern (met, near, outside), targets that the three rounds showed to be wrong or unmeasurable changed or struck with the reason, the new ones of round 3 added. A target is a diagnostic, not a test threshold; only invariants are tests.
5. Section 8 (tests): per module, the tests the port must pass. Among them a REFERENCE TEST: the package builds the 3 mm field of the eyes 6001, 6002 and 6003 and the result is the prototype's network of ${C}/networks piece for piece (positions, lumens, labels; say what tolerance, if any, a different order of floating-point operations may need, and how a builder finds the first piece that differs); and the round 3 rules as tests (two fields of one eye agree where they overlap; the same bytes from two processes; cost).
6. Section 9 (work packages): the port, cut so that three or four builders can work side by side on branches of their own on top of the base and be integrated in waves. For each package: the files, the sections it implements, which prototype files and functions it ports (by name), the public functions with signatures and types, the tests, what it needs from other packages, an honest size. The package's layout of version 2 (beds.py: generators that know nothing of the retina; fields.py: the fields of an eye and the parameter dictionary; wiring.py: the plan of an eye; capillaries.py: one field, the tables, the layer grid, the meta) is the starting point: keep it where the prototype's code fits it and change it where it does not, with the reason. The prototype's own tissue.py, layers.py and hashing.py are older siblings of package modules that exist: say exactly which package function replaces which prototype function, and where the two differ in what they return (run both on an eye where the text of the base leaves a doubt).
7. Sections 3.6 and 4: keep version 2's text, marked as under revision, with the interface each has to the rest stated exactly (what a generator of the nerve fibre bed takes and returns; what the rule of the thinnest drawn vessels takes and returns), so that the port can carry the prototype's present rule behind that interface and swap it later without touching the rest.
8. Section 10 (risks, questions for the owner) brought up to date.
9. The appendix of parameters: every parameter of the prototype's PARAMS as the package will name it, with default, unit, source, and "set on data" where it was.

Also write ${V3}/port_map.md: a table of every function of the prototype's ten core files with the package module and function that will hold it (or "not ported: reason"), so that a reviewer can see nothing is lost.

Return the structured summary; work_packages must be complete enough to brief a builder from.`,
  { label: 'write:spec-v3', phase: 'Write', schema: WRITE_SCHEMA },
)

phase('Review')
const reviews = await parallel([
  () => agent(
    `${CONTEXT}

YOUR TASK: review version 3 of the capillary specification, ${V3}/capillaries_spec_v3.md (and ${V3}/port_map.md), AGAINST THE CODE of the prototype it describes (${C}/proto). You did not write it. The writer's summary, for orientation only and not to be trusted: ${JSON.stringify(written).slice(0, 6000)}

Write under ${V3}/review_code/. Method: go through the prototype's code function by function (hashing.py, tissue.py, layers.py, plan.py, beds.py, sprout.py, bedgrow.py, wire.py, field.py, assemble.py) and find for each rule in the code its sentence in the text; then the other way for sections 3.1 to 3.3, 5, 6 and the appendix. Report: rules in the code that the text lacks or states differently (a builder would build the wrong thing); numbers in the text that are not the code's defaults; orders of steps that the text leaves free and the code does not; hashes whose keys the text does not name; statements of the text that the code does not do. Check at least ten claims by running the prototype (a parameter changed, a step left out, a field built twice): say which. Check the reference test of section 8 for feasibility: build the 3 mm field of eye 6001 in two fresh processes and compare with the delivered network as the text says to; is "piece for piece" what you get? Check port_map.md for functions that are missing from it. For every finding give the text that should stand there.`,
    { label: 'review:text-against-code', phase: 'Review', schema: REVIEW_SCHEMA },
  ),
  () => agent(
    `${CONTEXT}

YOUR TASK: review version 3 of the capillary specification, ${V3}/capillaries_spec_v3.md, AS A BUILDER WHO HAS TO BUILD FROM IT. You did not write it. Do NOT read the prototype's code before you have gone through the text once: the question is whether the text suffices.

Write under ${V3}/review_builder/. For each work package of section 9, in order: could you write the module from the text, the named sections and the package code that exists on the base (${BASE}/src/vivarium_eye_vessels/retina/ and ${BASE}/tests/)? List every place where you would have to guess: an input or output whose type or unit is not said, a term used before it is defined, a rule with two readings (give both), a parameter without default or source, a test that cannot be written as stated, a function of the base that is named wrongly or does not return what the text assumes (open the base's code and check every name the text uses), a dependency between packages of one wave, a size that is not believable. Then, and only then, open the prototype to resolve your guesses, and say for each which reading the code has. Check the plan as a plan: can the waves be built side by side without two packages editing one file; is there one place where the parameter dictionary lives; does the exchange format of the base (interchange.validate) accept what the prototype writes (run it on a delivered network if the two are compatible enough to try: ${C}/networks); does anything in the plan change an existing output of the package (it must not). For every finding give the text that should stand there.`,
    { label: 'review:as-a-builder', phase: 'Review', schema: REVIEW_SCHEMA },
  ),
])

phase('Fix')
const fixed = await agent(
  `${CONTEXT}

YOUR TASK: work two independent reviews into version 3 of the capillary specification, ${V3}/capillaries_spec_v3.md, and return its work packages as data. You did not write it and did not review it.

The reviews: ${V3}/review_code/ and ${V3}/review_builder/ (reports there). Their summaries: ${JSON.stringify(reviews.filter(Boolean)).slice(0, 30000)}

For every finding: check it yourself against the prototype's code (${C}/proto) or the base (${BASE}); if it holds, change the text (the code of the prototype is the source for the pattern; the base is the source for names that exist); if it does not hold, say why. Keep a table ${V3}/findings.md: finding, holds or not, what changed. Where the two reviewers disagree, decide by the code. Bring port_map.md and section 9 into agreement with the changed text. Do not shorten the text to make it tidy and do not add rules that the code does not have. When you are done read the whole of section 9 once more as a builder would and make sure each package can be briefed from it alone.

Return the final work packages (complete, as section 9 has them), the reference test, what is still open in the text and the questions for the owner.`,
  { label: 'fix:spec-v3', phase: 'Fix', schema: WRITE_SCHEMA },
)

return { written, reviews, fixed }
