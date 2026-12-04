export const meta = {
  name: 'instrument-specification-v3',
  description: 'The instrument specification amended by what the experiments and their independent checks settled since version 2 (the law of a look, forms, presets, floor, labels, slabs, the network interface), with the plan for the code; two independent reviews; fixes',
  phases: [
    { title: 'Write', detail: 'version 3 as a complete text, the list of changes with their evidence, and the work packages' },
    { title: 'Review', detail: 'every change against its evidence; and read as a builder against the built core and the capillary specification' },
    { title: 'Fix', detail: 'findings worked in; the work packages returned as data' },
  ],
}

const N = args.scratch
const D = N + '/octa/design'
const V3 = D + '/instrument_v3'
const CORE = N + '/wt/octa_base'
const NOTES = args.notes ? '\nNOTES FROM THE COORDINATOR (newer than everything above; where they differ, the notes hold)\n' + args.notes + '\n' : ''

const CONTEXT = `THE PROJECT
The Python package vivarium_eye_vessels (repository /home/user/vivarium_eye_vessels; its CLAUDE.md describes it) simulates the development of the blood vessels of the healthy human retina. It is being extended with the capillary beds, the depth of every vessel and a model of an OCT angiography (OCTA) instrument, so that simulated en face OCTA pictures with exact labels can pre-train machine-learning algorithms. The aim of this stage: healthy eyes, realistic enough for that use.

WHERE THE INSTRUMENT STANDS
- The instrument specification, version 2: ${D}/instrument_spec.md (2,742 lines; version 1 beside it). Its section 0 lists the decisions D1 to D19 with their evidence, section 3 the chain, 4 the presets, 5 the randomiser, 6 the labels, 7 the data set command, 8 the targets, 9 the tests, 10 the work packages 0 to 11, 11 risks and questions for the owner, 12 what the instrument requires of the network and of the layer model.
- Built from it, as package code with tests: work packages 0 to 5 (measures, presets and surfaces, raster, randomiser, scene, the core of the acquisition) on the branch wip/octa-instrument, checked out at ${CORE} (head f929a9f at the time of writing; read it, do not change it; git log and git diff 19c8f28 show everything). Two reviews of that code were worked in (commit f929a9f); a last check of it is running. The journal of that build, with what the builders, the reviewers and the fixer reported (departures from the specification among it): /root/.claude/projects/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/subagents/workflows/wf_d34bafe0-5de/journal.jsonl (one JSON object per line; rows of type "result" hold the reports).
- Not built: packages 6 (noise, tails, removal, reflectance), 7 (motion), 8 (labels), 9 (fit of the presets and of the label rules), 10 (the data set command), 11 (report and validation).

WHAT HAS BEEN LEARNED SINCE VERSION 2 WAS WRITTEN (each is an experiment with an answer file; where an independent check exists, THE CHECK'S WORDING IS WHAT MAY GO IN, not the builder's)
1. The law of one look on raw data (one raw OCT volume of one research system; checked): ${N}/octa/rawlaw/raw_answer.md, the check ${N}/octa/rawlaw/verify/raw_verify.md, and the coordinator's digest of what may and may not go into the specification: ${D}/NOTE_instrument_amendment_1905.md (read it first; its later additions hold over its earlier lines). The record of that volume states no licence: only numbers measured on it are quoted, with its citation (figshare doi:10.6084/m9.figshare.30334420.v1; Jie, Ruiz Lopera, Bouma, Uribe-Patarroyo, bioRxiv 2026, doi:10.64898/2026.09.30.755749); no series of values, no array, no picture.
2. Why real beds look open and rendered ones closed, and the renderer update that followed (forms 'all', 'loss', 'vl'; the candidates I1 for the count of looks and I2 for the law of a look; the number scale_per_um): ${N}/octa/continuity/model/model_answer.md with its check ${N}/octa/continuity/verify/verify_answer.md; ${N}/octa/round2/judging/render/update/update_final.md and README_final.md.
3. The instrument's forms and numbers on pictures of REAL layouts (hand tracings and tracer layouts rendered through candidate forms and held against the real pictures they were drawn on): the fit ${N}/octa/forms/fit/fit_answer.md; ITS CHECK ${N}/octa/forms/verify/verify_answer.md, which decides: its section 4 gives, line by line, what of the fit's 18 proposed lines stands, what needs a narrower wording and what falls, and its list 'before the specification changes' is binding for you. In short: the two rules for the count of looks of a thin lumen (D17 and I1) are not decided by pictures; the form that follows the light is not adopted; the published overlap constants stay; no number of an AngioVue or Triton preset changes on that fit; the PLEX Elite gets no entry; the law I2 may enter on the evidence of the raw volume alone and the text has to say that this is its only evidence; a pair of numbers that is entered has been fitted and checked as a pair; smooth_px is not to be fitted on the edge of wide vessels; scale_per_um is no law of the instrument.
   The companion measurement of what a real superficial slab holds: ${N}/octa/forms/content/content_answer.md (NOT independently checked: whatever you take from it enters as an open question or a hypothesis, named as unchecked): pictures do not decide the length of vessel in a slab; the floor between the vessels and the density of the bed have to be set together.
4. Trainings on simulated data alone (which slab, which label rule, which form of the renderer moves a network's score on real hand-labelled data): ${N}/octa/round2/judging/transfer/results.md and ITS CHECK ${N}/octa/round2/judging/transfer/verify.md. In short, by the check: for a test whose pictures are projections of the whole inner retina the training set has to be the slab of both complexes (+3.5 points); the large-vessel label rule large2 stands (+3.7); the form 'all' against 'loss' and the renderer in sign only; and the renderer's AngioVue numbers were fitted on all 30 scans of the ROSE-1 training folder, so that folder's validation part is not clean for pictures.
5. A model of what graders mark (rules of the picture fitted on the training parts of the real label sets, simulated pictures relabelled, 30 trainings): ${N}/octa/grader/rules_answer.md, ${N}/octa/grader/runs/runs_answer.md (written from 14 trainings; its tables ${N}/octa/grader/runs/out/tables.md hold all 30, with a failed reading for two deep variants) and ITS CHECK ${N}/octa/grader/verify/verify_answer.md, whose list 'before the specification changes' is binding for you. In short: for large vessels the label cut by lumen through the renderer is the best label (Dice 0.878 to 0.880 on OCTA-500 with no real label), and it comes with a calibration procedure that has to be run after every change of the renderer; a label that is read from the picture alone is a filter, and a network taught it learns the filter: such rules are measuring instruments for what graders do, not labels of a data set; for the thick and thin classes and for the deep centre lines nothing is settled and the labels of version 2 stay as start values; several numbers of the rules depend on the renderer and have to be read again after every change of it.
6. The capillary specification, version 3: ${D}/v3/capillaries_spec_v3.md (5,166 lines; its section 1.3 has the exchange format as the package will write it: twelve roles where the built base has thirteen, the column pathway, the keys of the description, the layer file; its section 9 the port into the package, which has started and will take some days). The instrument reads networks of that format (sections 2 and 12 of the instrument specification; scene.check_network and the raster in the built core read kinds, beds and roles). Until the port has written its first network the instrument is built and tested on the stand-in networks of section 10.1.
7. The base of the capillary model is merged into the development branch (commit 3cbe420): retina/layers.py is there with two defaults changed against the appendix of capillary specification version 2 (the thickness of the outer retina, fitted again to three published rings, which moves three outer surfaces of every eye by about 2 um at the fovea; and the blend between the sheets of the nerve-fibre bed). The instrument branch forked before that (at 19c8f28): its slabs are cut from surfaces of the older defaults.
${NOTES}
RULES OF EVIDENCE FOR THIS TEXT
- Nothing goes in stronger than its evidence. A checked result goes in in its checker's wording; an unchecked result goes in as an open question or as a hypothesis and is named as unchecked; a number is quoted with where it was measured (which set, which part, how many pictures) and by whom (the experiment's folder).
- No number of a preset changes without a fit that returned it together with the numbers it depends on and a check on a part that the fit did not use. Where the evidence says a form is right and its numbers are not yet fitted, the form enters as a declared option of the preset, and the preset keeps what was fitted until the fit of work package 9 has been run as the checks prescribe; write that procedure down so that it can be run.
- Test parts shape nothing: Giarratano regions 31 to 55, the ROSE-1 test folders, OCTA-500 eyes 10451 to 10500. Development parts only, and say for every real number which part it is from.
- The ROSE data sets are released for academic research only: numbers measured on them may be quoted with their citation (Ma et al. 2021; Hao et al. 2022; doi:10.5281/zenodo.12775880); no ROSE picture, label or array goes into the specification, the package or a data set.
- No composite realism score. The judges of every panel so far were AI vision models; say so where a judgement of a picture is quoted.
- The person who owns the project is 'the owner' and 'they'. A question for the owner is a question in section 11, in one sentence, with what depends on the answer.

MACHINE
Shared and busy: your work is reading and writing; where you run something (a count on the built code, a check of a number), prefix it with nice -n 15, one process at a time, under 2 GB, no PyTorch. Python: /opt/vev/bin/python; for the built core set PYTHONPATH=${CORE}/src (the interpreter imports the package of the main checkout otherwise). Read the clock (date -u) in the same step as any time you write down. Write only under ${V3}/ (your own sub-folder where your task names one); change nothing elsewhere. Look for files named NOTE_FROM_THE_COORDINATOR_*.md in ${V3}/ at the start and about every twenty minutes: they are newer than this text, and where they differ, they hold. The machine was restarted once tonight: keep a log (log.md in your folder) so that a successor can go on from it.`

const WRITE_SCHEMA = {
  type: 'object',
  properties: {
    spec_path: { type: 'string' },
    lines: { type: 'integer' },
    changes_path: { type: 'string' },
    changes: { type: 'array', items: { type: 'object', properties: { section: { type: 'string' }, change: { type: 'string' }, evidence: { type: 'string' }, checked: { type: 'boolean' }, touches_built_code: { type: 'string' } }, required: ['section', 'change', 'evidence', 'checked', 'touches_built_code'] } },
    decisions: { type: 'array', items: { type: 'string' }, description: 'the table of decisions as it now stands, one line each, with what changed against version 2' },
    work_packages: { type: 'array', items: { type: 'object', properties: { key: { type: 'string' }, title: { type: 'string' }, files: { type: 'string' }, sections: { type: 'string' }, tests: { type: 'string' }, needs: { type: 'string' }, can_start: { type: 'string', description: 'now on the stand-in networks; or after which package; or only after the capillary port' } }, required: ['key', 'title', 'files', 'sections', 'tests', 'needs', 'can_start'] } },
    not_taken: { type: 'array', items: { type: 'string' }, description: 'what an experiment proposed and the text does not take, with the reason' },
    questions_for_the_owner: { type: 'array', items: { type: 'string' } },
    open: { type: 'array', items: { type: 'string' } },
  },
  required: ['spec_path', 'lines', 'changes_path', 'changes', 'decisions', 'work_packages', 'not_taken', 'questions_for_the_owner', 'open'],
}

const REVIEW_SCHEMA = {
  type: 'object',
  properties: {
    review_path: { type: 'string' },
    verdict: { type: 'string', enum: ['can be built from as it is', 'can be built from after the findings are worked in', 'not yet'] },
    findings: { type: 'array', items: { type: 'object', properties: { severity: { type: 'string', enum: ['A: wrong or stronger than its evidence', 'B: cannot be built as written, or contradicts built code or the other specification', 'C: unclear or incomplete', 'D: small'] }, where: { type: 'string' }, finding: { type: 'string' }, evidence: { type: 'string' }, remedy: { type: 'string' } }, required: ['severity', 'where', 'finding', 'evidence', 'remedy'] } },
    checked: { type: 'array', items: { type: 'string' } },
    not_checked: { type: 'array', items: { type: 'string' } },
  },
  required: ['review_path', 'verdict', 'findings', 'checked', 'not_checked'],
}

phase('Write')
const written = await agent(
  `${CONTEXT}

YOUR TASK: write version 3 of the instrument specification. Your folder: ${V3}/ (make it).

1. Read version 2 in full, then the evidence in the order given above (the checks before the answers they check; the digest of item 1 first), then the built core (the modules under ${CORE}/src/vivarium_eye_vessels/octa/ and vnv/octa_measures.py with their tests; the reports in the journal of the build, above all every 'departure' and every review finding that says the code and the text differ, and what the fixer did with it).
2. Write ${V3}/instrument_spec_v3.md: the COMPLETE specification, not a list of differences, in the manner of version 2 (its section numbers stay wherever the content stays, so that tests and code that cite a section still find it; a new section gets a new number at the end of its chapter). A builder who has only version 3, the built core and the capillary specification must be able to build from it. What has to be decided in it, each by the evidence and in the wording that the checks allow:
   a. The law of one look (D4) and the count of looks (D17 against I1): what the text says the law is, what its evidence is, which form the presets hold now and why, and the procedure of the joint fit that may change them (which numbers are free, which are held, what is fitted on, which part is kept for the check and named beforehand, against what the result is held).
   b. The overlap constants, smooth_px, the limit of looks, the correlation of the looks along depth, the tail under a vessel by calibre: what is settled (and on which evidence: raw volume, pictures of real layouts, published numbers), what is a declared option, what is open.
   c. The floor and static noise (3.9): what scale_per_um is and is not; what the fit of the floor has to be done on; the unchecked finding that floor and density of the bed have to be set together, as a question.
   d. The presets (section 4) with their EVIDENCE as it now stands, the PLEX Elite as a preset without fitted numbers, and for every preset what must not be claimed for it (the lines of the fit's section 8.3 in the narrower wording of the check).
   e. Labels (section 6): the principle that a label of a data set is drawn from the truth of the simulation (the geometry that was acquired), that a rule which reads the picture may choose among true vessels and never draws, and that rules of the picture alone are measuring instruments kept with the validation code; the large-vessel label by lumen with its calibration procedure after every change of the renderer; what stays a start value (thick, thin, deep, every visible vessel) and what would settle it; the list of what has to be read again when the renderer changes.
   f. Slabs and the data set command (sections 3.9, 4, 7): which slabs a preset exports for which use (a training set for a test on projections of the whole inner retina is the slab of both complexes), and what the README of a data set has to say about label policies.
   g. The network interface (sections 2 and 12): the exchange format as capillary specification version 3 has it (roles, pathway, description keys, layer file), what the built core reads today, and what has to change in it when the port's first network exists; the stand-in networks of 10.1 until then; the surfaces after the base's changed defaults.
   h. Targets and tests (sections 8 and 9): targets whose real numbers were measured again or corrected by a check; tests that the built core already has (name them by the test files); new tests for everything this version adds.
   i. Section 11: risks and the questions for the owner as they now stand, each in one sentence with what depends on the answer.
3. Section 10, the work packages, written for builders who start now: (i) ONE package 'the core amended' for everything this version changes in what is built (packages 0 to 5), with its tests; it must leave every picture of the built core as it is unless the text says which pictures change and why. (ii) Packages 6 (noise, tails, removal, reflectance), 7 (motion), 8 (labels) and 10 (the data set command) as they can be built NOW on the stand-in networks: for each the files, the sections, the public functions with their signatures, the reference code to port (version 2 names prototypes for most), the tests, what it needs and what it hands on; say which can be built side by side without two builders writing one file. (iii) Packages 9 (the fits, with the procedure of 2a) and 11 (report and validation), which wait for networks of the capillary port: what exactly they wait for.
4. Write ${V3}/changes.md: every change against version 2, one row each: the section, what it said, what it says now, the evidence (experiment, file, and whether an independent check stands behind it), and which built module or test it touches if any. And ${V3}/not_taken.md: what an experiment proposed and this text does not take, with the reason.
5. Check your own text before you return: every number that you quote is in the file you cite (search for it); every section that the built code cites still exists; no statement is stronger than its check allows (read the checks' 'does not stand' lists against your text once more).
Return the summary the schema asks for.`,
  { label: 'write:instrument-spec-v3', phase: 'Write', schema: WRITE_SCHEMA },
)

phase('Review')
const REVIEW_HEAD = `${CONTEXT}

A colleague wrote version 3 of the instrument specification: ${V3}/instrument_spec_v3.md, with ${V3}/changes.md and ${V3}/not_taken.md. Their own summary (nobody checked it): ${JSON.stringify(written)}

You are an independent reviewer. You did not write it; assume that it says more than its evidence bears and that a builder cannot build from parts of it. Change nothing of the colleague's files (work in your own folder). For every finding give the place, the evidence (the file and line that shows it, or what you ran) and a remedy in words that could go into the text.`
const reviews = await parallel([
  () => agent(
    `${REVIEW_HEAD}
Your folder: ${V3}/review_evidence/. Your side: every change against its evidence.
1. Go through changes.md row by row: open the evidence it cites and hold the new text against it. A statement stronger than its check allows, a number that is not in the file cited or is of another set, part or measure than the text says, a result of an unchecked experiment written as settled, a fit's proposal that its check withdrew: each is a finding. The three checks' lists of what does not stand and of what has to happen before the specification changes (forms/verify, grader/verify, transfer/verify; and rawlaw/verify with the coordinator's digest) are your checklists: go through each of their items and say where version 3 deals with it, or that it does not.
2. The other direction: what the evidence settled and version 3 left out or left as it was (read not_taken.md: is each reason sound?).
3. The rules: no number shaped on a test part; every real number with its part; ROSE as numbers with citation only; the raw volume as numbers with its citation and nothing else; no composite score; judgements of pictures named as an AI model's; no 'he' or 'she' for the owner.
4. The procedure of the joint fit (the law of a look, CV, constant, depth correlation): could it return a wrong answer by its design (unequal freedom of the forms compared, a check part seen before the variant was named, a pair entered that was never fitted together, a statistic that carries the answer and is not known)? The check of the first fit found exactly these faults: does the procedure rule each out?
Write ${V3}/review_evidence/review.md and return the summary.`,
    { label: 'review:against-the-evidence', phase: 'Review', schema: REVIEW_SCHEMA },
  ),
  () => agent(
    `${REVIEW_HEAD}
Your folder: ${V3}/review_builder/. Your side: can it be built, and does it fit what is built and the other specification.
1. Read version 3 as the builder of each work package of its section 10 in turn, with only the text, the built core (${CORE}) and the capillary specification (${D}/v3/capillaries_spec_v3.md) at hand: list every place where you would have to guess (a function without a signature, a rule without its numbers, a unit, an order of steps, a default, a file that two packages write, a test that cannot be written from its sentence, a reference prototype that does not exist at the path named: look).
2. Version 3 against the built core: every public name, signature, default and section number that the text states for packages 0 to 5, held against the code and its tests (import the modules with PYTHONPATH=${CORE}/src and look; grep the code for the sections it cites). Where they differ and the text does not list the difference under 'the core amended', it is a finding. Does 'the core amended' leave the pictures of the built core as they are where the text says so (the tests that pin pictures: which are they, and would they still pass)?
3. Version 3 against capillary specification version 3: roles and kinds by number and name, the columns of the node and segment tables, pathway, the keys of the description, the layer file and its grid, the surfaces, what a field and its margin are; and against retina/layers.py and retina/interchange.py of the development branch (git -C /home/user/vivarium_eye_vessels show 3cbe420:src/vivarium_eye_vessels/retina/interchange.py, and touch that checkout in no other way).
4. The work packages: can 6, 7, 8 and 10 really start now on the stand-in networks (do the stand-ins hold what each needs)? Which packages write the same file, and does the text give an order or a split? Is anything that the data set command needs missing from every package?
5. Consistency inside the text: a number or a rule stated twice with two values; a section that cites one that is gone; the table of decisions against the sections that carry the decisions out.
Write ${V3}/review_builder/review.md and return the summary.`,
    { label: 'review:as-a-builder', phase: 'Review', schema: REVIEW_SCHEMA },
  ),
])

phase('Fix')
const findings = reviews.filter(Boolean).flatMap(r => r.findings)
log(findings.length + ' findings from ' + reviews.filter(Boolean).length + ' reviews')
const fixed = await agent(
  `${CONTEXT}

YOUR TASK: work the findings of two independent reviews into version 3 of the instrument specification (${V3}/instrument_spec_v3.md, with changes.md and not_taken.md; the writer's summary: ${JSON.stringify(written)}). Keep the text as the reviewers read it under ${V3}/before_reviews/ first.
The reviews: ${V3}/review_evidence/review.md and ${V3}/review_builder/review.md. Their findings: ${JSON.stringify(findings)}
For each finding: check it yourself against the evidence, the built code or the other specification (a reviewer can be wrong); if it holds, change the text (and changes.md, not_taken.md, the work packages) so that it is right; if it does not, say why with the evidence. Where the two reviewers disagree, the evidence or the code decides, and you say by what. Write ${V3}/findings.md: every finding, whether it holds, and what changed. Then read the whole text once more for what the changes broke (a section cited that moved, a number stated twice). Return the summary the schema asks for, with the work packages as they now stand.`,
  { label: 'fix:instrument-spec-v3', phase: 'Fix', schema: WRITE_SCHEMA },
)

return { written, reviews, fixed }
