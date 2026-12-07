async function __wf(args, agent, parallel, pipeline, phase, log, budget, workflow) {
const meta = {
  name: 'three-d-truth-volume-spec',
  description: 'Specification of the truth volume (a label for every voxel, drawn from the vessel graph) as part of the OCTA data sets of the package: scope, three designs, one text, two attacks, fix',
  phases: [
    { title: 'Scope', detail: 'two readers: the scratch truth of experiment 3D-1; the data set command, the network files and the rules of the package' },
    { title: 'Design', detail: 'three proposals answering the same questions: a 3D user, the exact rule, the maintainer' },
    { title: 'Write', detail: 'one specification, with the choices and why' },
    { title: 'Attack', detail: 'two independent readers: can it be built and used as written; does every number and equality hold' },
    { title: 'Fix', detail: 'every finding answered; the text a builder works from' },
  ],
}

const N = args.scratch
const E = N + '/three_d/exp1'
const OUT = N + '/three_d/spec_truth'
const INS = N + '/wt/octa_base'
const PORT = N + '/wt/port_base'
const REPO = '/home/user/vivarium_eye_vessels'
const lost = (stage, so_far) => ({ lost: stage, ...so_far })

const CONTEXT = `THE PROJECT
The package vivarium_eye_vessels (repository ${REPO}; its CLAUDE.md is in your context) simulates the development of the blood vessels of the healthy human retina. It is being extended, on side branches, by the capillary beds with the depth of every vessel and by a model of an OCT angiography (OCTA) instrument that renders en face pictures with exact labels, so that simulated data can train and test image-analysis methods.

THE OWNER'S STEER (4 December 2026): the simulated OCTA data are expected to be most useful for tasks in THREE DIMENSIONS, where the truth is much harder for human labellers to produce than in 2D. A plan for three dimensions was written, judged and adopted (decision D28): ${OUT}/inputs/plan_of_the_judge.md (read it whole first). Its first product is T, 'the truth in depth': with every data set, the files of the vessel network, one truth volume per scene that gives every voxel its label drawn from the graph as true tubes in space, and the crossings of arteries and veins. Its second product, V, a signal volume, comes later and only if an experiment allows it.

WHAT THIS RUN IS FOR
A SPECIFICATION from which the truth volume can be built INTO THE PACKAGE and into the OCTA data set that the package writes: steps 3 (package form) and 6 of the plan. Nothing is built in the package by this run and no branch is changed. The specification leaves V its place and specifies nothing of it.

WHERE THINGS STAND (all of it READ ONLY for you)
- A scratch form of the voxel truth exists and was checked by someone who did not build it: ${E}/truth (README.md, tubes.py, measure.py, faults.py, test_tubes.py and its number files; check/ holds the checker's scripts and numbers). It was built for an experiment, 3D-1, whose protocol defines the truth of its scores voxel by voxel: ${E}/protocol/protocol.md, sections 3 (3.1 to 3.7) and 12.4; ${E}/protocol/addendum_2.md, 1.5 and 1.7, where they touch the truth files. The experiment's grid (304 x 304 A-scans x 16 samples of 12.5 um) is the experiment's; the plan gives T the model's own grid with depth cells of 5 um.
- The instrument: branch wip/octa-instrument (worktree ${INS}): src/vivarium_eye_vessels/octa/ (scene.py, surfaces.py, raster.py, compose.py, acquire.py, motion.py, labels.py, randomise.py, presets.py, presets_noncommercial.py with its notice, dataset.py), the measures vnv/octa_*.py, tests/test_octa_*.py, docs/model.md section 12, docs/validation.md section 7, and the CLAUDE.md of that branch. Its specification: ${N}/octa/design/instrument_v3/instrument_spec_v3.md (VERY long; read by section: 6 the labels, 7 the data set command with 7.3 the tree and 7.4 the rules carried over, 12 what the instrument requires of the network and the layer model, and in 10.2 the dated decisions, among them the owner's decision D26 on the notice). Its data set has format version 1, and no data set of it has left the machine: by the plan's decision 2 (default yes) the truth volume enters version 1 before that version is reviewed.
- The capillaries: branch wip/capillary-port (worktree ${PORT}): src/vivarium_eye_vessels/retina/ (interchange.py is the exchange format of a network, version 1; beds.py, capillaries.py, nerve_fibre.py, wiring.py, fields.py, places.py make the networks), docs/model.md section 12, its CLAUDE.md. Its specification: ${N}/octa/design/v3/capillaries_spec_v3.md (VERY long; search it for what you need). The branch is under review and a fix follows; what a network holds (nodes with depth, segments with radius, kind, bed and role, the layer file with eleven surfaces on a grid of 20 um) is settled.
- The development branch, checked out at ${REPO}: src/vivarium_eye_vessels/retina/dataset.py is the 2D data set of arterioles and venules, whose rules (CLAUDE.md, 'Dataset Rules') a truth volume has to keep in spirit: a mask is one rule applied to the graph and nothing else; nothing is drawn with the line or polygon routines of a graphics library; TABLES, IMAGES and other_files are the one source of the data dictionary and check_dictionary refuses what they do not describe; every number of a README is computed from the run; what a recipient computes with is tested as it is written; the same run gives the same bytes.
- What the planning run's readers found (JSON, long): ${OUT}/inputs/scope_code.json (what the code holds in depth today, what is missing for a volume, costs), scope_tasks.json and scope_data.json (3D tasks and data sets in the literature, with their formats), design_a.json and design_b.json (the two designs the judge weighed), verify_sources.json (what a checker of the sources corrected). They bind nobody; the plan does.

CLOSED: not opened by anybody in this run
- Every file of the simulated test eyes 6007 and 6008, wherever it lies; ${E}/harness, ${E}/volumes, ${E}/gate, ${E}/followup, ${E}/reading and ${E}/protocol/answer (an experiment is being run there, and what it holds is sealed until it has ended). Of ${E} you read ${E}/truth, ${E}/protocol/protocol.md and the two addenda, nothing else.
- Every real picture, array or label of any data set; ${N}/octa/data; ${N}/octa/eval; everything under ${N}/octa/round3 but the prototype networks named below.
- Nothing is derived from the raw research volume (figshare 30334420) but numbers that the protocol's texts already cite.

IF YOU COMPUTE
- Prototype networks of simulated eyes for probes: ${N}/octa/round3/combined/networks/eye6001_3mm_fovea to eye6006_3mm_fovea, read through octa.scene.legacy_network of the instrument (PYTHONPATH=${INS}/src PYTHONDONTWRITEBYTECODE=1 /opt/vev/bin/python -B). They are prototypes, not the package's eyes, and their flow is not solved.
- Four processors shared with trainings and test runs of other work: everything at nice -n 15, one process at a time, each under ( ulimit -v 4000000; timeout 600 ... ); no PyTorch. Write only under ${OUT} (your stage's folder); the whole of ${OUT} stays under 300 MB. Look at df -m ${N} before writing more than 20 MB; below 9,500 MB free write nothing large and say so.
- Three presets of the instrument (angiovue_3mm, triton_3mm, triton_6mm) stand under a non-commercial notice (octa/presets_noncommercial.py and its notice file; decision D26 in the instrument's specification, 10.2). The notice covers what its own words name. State no number of such a preset that the notice covers in a file that is meant to be passed on, and make no picture with one for anybody to look at; counts and sizes are fine.
- Read the clock (date -u) in the same step as any time you write. Foreground sleep is blocked. If a tool or a safeguard refuses something, do not work around it: say what was refused, in your result.

RULES FOR WHAT YOU WRITE
- Plain words, short sentences, no jargon that the package's documents do not use. Every number says where it comes from (which file, which eye, which script) or is marked as assumed. Invent nothing: what you could not find out is listed as not settled.
- A text that is meant to last (the proposals, the specification) says nothing about how the work was organised and names no development tool and no AI product. Code in probes: Python with type hints, black style at 94 columns.
- Every stage writes its result IN FULL to the files its task names before it returns; the next stage reads those files.`

const QUESTIONS = `THE QUESTIONS that every proposal and the specification answer, each with a rule that a builder can follow and with the reason:
Q1. THE GRID. Lateral: the A-scans of the scene's scan pattern, or a grid of the model's own; the depth step (the plan: 5 um) and where depth 0 lies (the plan: the inner limiting membrane, so the volume is flat at its top); how deep the volume reaches; how a file says what its grid is in millimetres, so that a voxel can be found in the graph and in the picture.
Q2. WHAT A VOXEL HOLDS. The plan names: the share of the voxel's volume that is lumen; the en face share that the instrument's cells hold; kind; bed; calibre; the number of the vessel piece; the layer. For each: its meaning in one sentence, its code table, its number type, its unit, the value where there is no vessel, and who has a voxel that two pieces claim.
Q3. THE RULE THAT DRAWS A TUBE. What a piece of the graph is in space (its axis, its radius, its ends, what happens at a node where pieces of different radius meet, at the border of the field and at the top and bottom of the grid), and how the share of a voxel is computed (a closed form, or sample points: which, how many, with what error), so that the same graph gives the same bytes on every machine.
Q4. WHAT HAS TO AGREE WITH WHAT. With the 2D lumen label of the instrument, with the instrument's own cells, with the network's tables (lengths, volumes per bed), with the layer file. Which of these are equalities to the last bit, which hold within a stated tolerance, and which cannot hold and are counted (the scratch form counts faults of depth: walls below a layer, lumens through each other at crossings).
Q5. WHAT A SCAN COULD SHOW. The plan: per scan a small array says what that scan could show. What it is, from which settings of a scan it follows, and whether it belongs to the truth (the scene) or to the scan.
Q6. THE CROSSINGS of an artery and a vein, with which is on top: from where, as what table.
Q7. THE FILES. Which file format or formats (what people who train 3D methods read without writing a loader, against what the package can write with its declared requirements: numpy, scipy, pandas, pyarrow, pillow, scikit-image), compression, the same bytes twice, the size of a scene at 3 mm and at 6 mm, the names in the tree of the data set, the entries of the data dictionary, the sentences of the README (what the truth is, what it is NOT, how to load it in a few lines that a test runs).
Q8. THE CODE. Which module holds what, the public functions with their arguments, how the data set command calls them and with which options (is the truth volume always written; are the network's files always written), the bounds on memory and time at 3 mm and 6 mm and what is refused before a run begins.
Q9. THE TESTS. Named tests with what each holds: planted tubes with known voxels (level, at 45 degrees, along the beam, two that cross, one that ends in the field), volume against the tubes' volume, the agreements of Q4, the bytes twice, the dictionary, every sentence and line of code of the README.
Q10. WHAT WAITS AND WHAT THE README SAYS IT IS NOT. The faults of depth in the eyes (step 7 of the plan), the signal volume V, other devices and 6 mm, speed; and that the volume is geometry and no image of a device.
Q11. THE NOTICE. A truth volume of a scene whose preset stands under the non-commercial notice: which of its files does the notice cover and why, by the notice's own text.
Q12. THE WORK. Packages in an order that can be built, each with the files it touches and with what it is done when; what has to be merged first.`

const STAGE_SCHEMA = {
  type: 'object',
  properties: {
    result_file: { type: 'string' },
    in_three_sentences: { type: 'string' },
    files: { type: 'array', items: { type: 'string' } },
    key_points: { type: 'array', items: { type: 'string' }, description: 'what the next stage must not miss, each one sentence with its source' },
    not_settled: { type: 'array', items: { type: 'string' } },
    for_the_owner: { type: 'array', items: { type: 'string' }, description: 'questions only the owner can answer, each with what holds if they do not' },
    for_the_coordinator: { type: 'array', items: { type: 'string' } },
    not_checked: { type: 'array', items: { type: 'string' } },
    refused_by_a_safeguard: { type: 'string' },
  },
  required: ['result_file', 'in_three_sentences', 'files', 'key_points', 'not_settled', 'for_the_owner', 'for_the_coordinator', 'not_checked', 'refused_by_a_safeguard'],
}

const FINDINGS_SCHEMA = {
  type: 'object',
  properties: {
    result_file: { type: 'string' },
    in_three_sentences: { type: 'string' },
    verdict: { type: 'string', enum: ['a builder can work from it as it is', 'a builder can work from it after the mends I list', 'it has to be rethought in the places I name'] },
    findings: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          title: { type: 'string' },
          severity: { type: 'string', enum: ['cannot be built or gives wrong labels', 'will mislead a user or a builder', 'wording'] },
          where: { type: 'string' },
          what: { type: 'string' },
          how_shown: { type: 'string' },
          mend: { type: 'string' },
        },
        required: ['title', 'severity', 'where', 'what', 'how_shown', 'mend'],
      },
    },
    checked: { type: 'array', items: { type: 'string' } },
    not_checked: { type: 'array', items: { type: 'string' } },
    refused_by_a_safeguard: { type: 'string' },
  },
  required: ['result_file', 'in_three_sentences', 'verdict', 'findings', 'checked', 'not_checked', 'refused_by_a_safeguard'],
}

// ---------------------------------------------------------------------------------------------
phase('Scope')

const [scope_truth, scope_package] = await parallel([
  () => agent(`${CONTEXT}

YOUR TASK: SAY WHAT THE SCRATCH TRUTH IS, exactly, for people who will design its form in the package. You design nothing. Your folder: ${OUT}/scope_truth (make it).
Read ${E}/truth whole (README.md first, then every script, then check/), and the protocol's sections 3 and 12.4.
1. THE RULE AS BUILT: what a piece is in space, how the share of a voxel is computed (the sample points or the closed form, with the numbers), what happens at nodes, ends, the field's border, the top and the bottom; who has a voxel that two pieces claim; how kind, bed, calibre, piece and layer are given; what 'the scan could show' and the other masks of 3.3 to 3.5 are and which of them are the experiment's and not the truth's. File and line for each.
2. THE ARRAYS of 12.4 with type, unit and meaning, and what of them depends on the experiment's grid.
3. WHAT WAS MEASURED, with eye, script and number: the volume of the tubes against the shares (per bed), planted tubes, the largest en face share against the 2D lumen label, the bytes twice, time and peak memory at 3 mm and at 6 mm, the size of a file, the faults of depth (walls below a layer, lumens through each other at crossings, junctions nanometres apart), the positive class of the experiment (why 'half lumen by volume' leaves capillaries out on coarse voxels). What its checker found and what was mended after.
4. WHAT A PACKAGE FORM NEEDS THAT THE SCRATCH FORM LACKS: what is tied to prototype networks read through the legacy adapter, what changes on a grid of 5 um cells, what is untested, what is slow, what the README says was not checked.
You may run the scratch code's own tests and one or two of its measurements on eyes 6001 to 6006 to see a number yourself; say which you ran. Write your result in full to ${OUT}/scope_truth.json, and a text for the designers, ${OUT}/scope_truth.md (at most 400 lines, every number with its source). Return the summary asked for. About forty minutes.`, { label: 'scope:truth', phase: 'Scope', schema: STAGE_SCHEMA }),
  () => agent(`${CONTEXT}

YOUR TASK: SAY WHAT THE PACKAGE SIDE IS, exactly, for people who will design the truth volume's place in it. You design nothing. Your folder: ${OUT}/scope_package (make it).
1. THE DATA SET OF THE INSTRUMENT as built on its branch (octa/dataset.py, its tests, docs/model.md 12.8, the specification's 7): the tree of a data set, file by file; the data dictionary and how one source makes it; the README and which of its sentences tests hold; what a scene and a scan are; the options of the command; what is refused before a run; the bounds on memory; what 'format version 1' covers and that no data set has left the machine. Where the network's files are written today and on which option. The columns that already speak of depth (for example lumen outside the slabs).
2. THE LABELS AND THE CELLS (octa/labels.py, raster.py, scene.py, surfaces.py; specification 6 and 12): how the 2D lumen label is defined, what the instrument's cells are and on which depth grid, the slabs and their rules, how a displaced scan reads through its shifts. What exactly 'the en face share that the instrument's cells hold' can mean in this code.
3. THE NETWORK as the port writes it (retina/interchange.py and the modules that make a network; docs/model.md 12): files, columns, the order of rows, roles, kinds and beds, depth and what it is measured from, the layer file, the description's keys; where crossings of an artery and a vein stand, if anywhere; how the instrument reads a network (the format and the legacy adapter) and what it requires of one.
4. THE RULES a new file of a data set has to keep (CLAUDE.md of the development branch and of the instrument's branch: Dataset Rules, the notice rule, the rules of the sources, Labels, Doors), and the machinery of the 2D data set (retina/dataset.py: rasterise and its rule, TABLES, IMAGES, other_files, check_dictionary, TABLE_DECIMALS) that could be shared or mirrored.
5. THE NOTICE: the text of the notice and of D26, word for word where it says what it covers, and where a data set carries it today.
6. WHAT THE MACHINE AND THE PACKAGING ALLOW: declared requirements (setup.py), what is NOT one (no library for NIfTI, HDF5 or Zarr today), how PACKAGE_DATA and the console scripts are tested, how long the tests of the instrument take and what limit continuous integration has.
Write your result in full to ${OUT}/scope_package.json, and a text for the designers, ${OUT}/scope_package.md (at most 500 lines, file and line for every statement). Return the summary asked for. About forty minutes.`, { label: 'scope:package', phase: 'Scope', schema: STAGE_SCHEMA }),
])
if (!scope_truth || !scope_package) return lost('scope', { scope_truth, scope_package })

// ---------------------------------------------------------------------------------------------
phase('Design')

const DESIGNER = (x, who, lens) => `${CONTEXT}

YOUR TASK: A PROPOSAL for the truth volume in the package, as ${who}. Two others write proposals from other sides, apart from you; one writer then makes one specification of the three. Do not open ${OUT}/design_* of the others. Your folder: ${OUT}/design_${x} (make it).
What you have: the plan; what two readers found, with file and line: ${OUT}/scope_truth.md and ${OUT}/scope_package.md (their full results beside them as .json); the code itself, read only.
YOUR SIDE: ${lens}
${QUESTIONS}
Answer EVERY question, also those that are not your side (shortly there, with 'not my side' where you only pass on what the scope readers found). Where you choose between two ways, say what the other way would have cost. Where a choice needs a number that nobody has measured, measure it if a probe of a few minutes can (on planted tubes, or on prototype eyes 6001 to 6006), and say so; else mark it as assumed. Where only the owner can decide, put the question with a default.
Write the proposal as ${OUT}/design_${x}.md (at most 600 lines, the twelve questions as its headings) and your result in full to ${OUT}/design_${x}.json. Return the summary asked for. About fifty minutes.`

const designs = await parallel([
  () => agent(DESIGNER('user', 'someone who trains 3D segmentation and tracing methods and has never seen this package', `What does a person who trains a 3D network on vessels need from a truth volume, and what do they stumble over? The formats and conventions of the 3D data sets and tools in this field (use ${OUT}/inputs/scope_tasks.json and scope_data.json for which data sets and formats exist, and check a claim about a format or a tool at its source where you can reach it; say which you checked): axis order, spacing, label codes, one file a label or one file with several arrays, instance labels against class labels, soft against hard labels, how a partial volume is told, what 'ignore' means, splits. Whether the graph and the volume can be used together (a voxel to its piece, a piece to its voxels). What a loader of three lines looks like. What would make a reviewer of a data-set paper distrust the labels. The tasks the plan names in order (lumen and kind per voxel; arteries and veins from the volume; beds and the vessels between them; the graph in depth; true measures per eye): can each be trained from the files as you propose them?`), { label: 'design:user', phase: 'Design', schema: STAGE_SCHEMA }),
  () => agent(DESIGNER('rule', 'the one who is answerable for the labels being right', `The rule and its exactness. What a piece of the graph is as a body in space, and whether the union of the pieces is the vessel (gaps and double counts at nodes, at bends, where radii change). How the share of a voxel is computed and with what error, by probes on planted tubes: a closed form where there is one, sample points where not (how many, where, the same on every machine: no function whose last digit differs between numerical libraries may decide a byte). What is conserved (the volume per bed against the network's table) and to what tolerance. What exactly equals the instrument's 2D lumen label and cells, and what cannot. The precedence where two pieces claim a voxel, and what that does to the volume of the thinner. The faults of depth of the eyes: which are faults of the eye that the truth must show as they are and count, and which would be faults of the raster. The cost: time and peak memory at 3 mm and at 6 mm on 5 um cells, by measurement on eyes 6001 to 6006 with the scratch code or a probe of your own.`), { label: 'design:rule', phase: 'Design', schema: STAGE_SCHEMA }),
  () => agent(DESIGNER('maintainer', 'the maintainer of the package and of its data-set format', `The place in the package. Which module holds the raster and which the files; public functions and their arguments in the style of the package (parameters in a record with defaults, refusals by name, what is refused before a run begins); how octa/dataset.py calls them and what its options become; what enters TABLES, IMAGES or a new source of the dictionary for volumes; how check_dictionary learns of a volume file; the README's sentences and which test holds each; the format version (version 1 before its review, by the plan's decision 2) and what a later signal volume V will need so that its place does not have to move. Requirements: what can be written with the declared ones, and what a new requirement would cost (packaging tests, three Python versions, the wheel). The same bytes twice (compression with a stated level and no time stamp). Memory and time bounds as tests in a process of their own. The time of the test suite against the limit of continuous integration. What moves in the instrument's specification, sentence by sentence (7.3, 7.4, 6, 12), and in CLAUDE.md and docs/model.md. The notice: where the folder of a data set carries it and what the truth volume adds to that.`), { label: 'design:maintainer', phase: 'Design', schema: STAGE_SCHEMA }),
])
if (designs.filter(Boolean).length < 2) return lost('design', { scope_truth, scope_package, designs })

// ---------------------------------------------------------------------------------------------
phase('Write')

const written = await agent(`${CONTEXT}

YOUR TASK: WRITE THE SPECIFICATION of the truth volume in the package. One text that a builder who was not part of any of this can work from. Your folder: ${OUT}/write (make it for your notes); the text itself: ${OUT}/truth_volume_spec_draft.md.
What you have: the plan; the scope readers' texts (${OUT}/scope_truth.md, ${OUT}/scope_package.md, their .json beside them); the proposals that were written, each answering the same twelve questions: ${['user', 'rule', 'maintainer'].filter((x, i) => designs[i]).map(x => OUT + '/design_' + x + '.md').join(', ')} (their .json beside them)${designs.filter(Boolean).length < 3 ? '. One of the three proposals was not written: say in the text which side is missing and cover its questions from the scope readers as far as they reach' : ''}. The code, read only.
${QUESTIONS}
HOW TO WRITE IT
1. Section by section in the order of the questions, each rule ONE sentence that can be followed and tested, then its reason in a few. Numbers with their source. Where the proposals agree, that is the rule. Where they differ, decide by what serves a person who trains and tests 3D methods on these data and by what can be shown to be right; write the way not taken and what it would have cost into a section 'Choices, and what was not taken'. Where a proposal measured something, give the measurement with eye and script; where two measurements differ, say both.
2. A table of every file with its arrays or columns, types, units and codes: it is the future data dictionary, so write it as the dictionary would say it.
3. The sentences the README of a data set will carry about the truth volume, word for word, each with the test that will hold it; among them what the truth is NOT.
4. Every place of the instrument's specification, of docs/model.md and of CLAUDE.md that changes, with the sentence as it will read.
5. The tests by name, the work packages in an order that can be built with what each is done when, what waits for the port and for the signal volume V, what is not settled, and the questions that only the owner can answer, each with what holds if they do not.
6. Keep it as short as a builder can bear: no history of how the proposals came about, no praise, nothing twice.
Write your result in full to ${OUT}/write.json and return the summary asked for. About sixty minutes.`, { label: 'write', phase: 'Write', schema: STAGE_SCHEMA })
if (!written) return lost('write', { scope_truth, scope_package, designs })

// ---------------------------------------------------------------------------------------------
phase('Attack')

const ATTACK_HEAD = `${CONTEXT}

THE DRAFT of the specification of the truth volume: ${OUT}/truth_volume_spec_draft.md (its writer's result: ${OUT}/write.json). What it was written from: ${OUT}/scope_truth.md, ${OUT}/scope_package.md, ${OUT}/design_*.md. You wrote none of it and you change nothing in it: its author answers you. Find what is wrong with it. A finding has a place, what is wrong, how you showed it (a sentence of another text, a line of code, a number you computed), and the smallest mend. Do not report taste. If you are not sure that something is wrong, say what you would need to know, under not_checked.`

const attacks = await parallel([
  () => agent(`${ATTACK_HEAD}

YOUR SIDE: CAN IT BE BUILT AND USED AS WRITTEN? Your folder: ${OUT}/attack_build (make it).
1. As a builder: go rule by rule. Could you write the code tomorrow without asking anybody? Two rules that cannot both hold; a rule that names something the code does not have (check against the instrument's and the port's code: function, column, file); a number type that cannot hold its values (count the pieces and nodes of a 3 mm and of a 6 mm network); an order of work packages that cannot be built; a test that cannot fail.
2. As a user who trains a 3D method and has only the data set's folder and its README: can you load a volume and find a voxel's place in millimetres, its piece in the graph and its pixel in the picture from what the files and the README sentences say? Is every code of every array explained? What would you get wrong?
3. As a reviewer of a data set who distrusts simulated labels: where would these labels be wrong or misleading and the text does not say so (partial volumes, a thin vessel in a coarse voxel, two vessels in one voxel, vessels cut by the field or by the bottom of the grid, the faults of depth of the eyes, the difference between what is there and what a scan could show)?
4. Against the rules of the package (CLAUDE.md: Dataset Rules, the notice, no word on tools or organisation), the instrument's specification 7.3 and 7.4, and the exchange format of a network: every contradiction.
5. Try at least three of the planted cases of the tests by a small computation of your own (a tube along the beam, one at 45 degrees, two that cross): does the rule as written give the numbers the text says?
Write your result in full to ${OUT}/attack_build.json and return the summary asked for. About fifty minutes.`, { label: 'attack:build', phase: 'Attack', schema: FINDINGS_SCHEMA }),
  () => agent(`${ATTACK_HEAD}

YOUR SIDE: DOES EVERY NUMBER, EQUALITY AND COST HOLD? Your folder: ${OUT}/attack_numbers (make it).
1. Every number of the draft, traced: to the file and line or the script and eye it names. A number without a source, a number that its source does not hold, a number carried over from the experiment's grid (12.5 um samples) to the truth's grid (5 um cells) without being measured there.
2. Every equality and tolerance that the draft claims (the largest en face share over a slab against the 2D lumen label; the shares against the volume of the tubes per bed; the cells against the chain's map; the bytes twice): make the ones you can again, on prototype eyes 6001 to 6006 with the scratch code or a probe of your own, on the grid that the draft specifies. Say for each: holds, holds within what, does not hold, could not be made.
3. The costs: time and peak memory of one scene at 3 mm on the draft's grid, measured (a process of its own; /usr/bin/time -v); at 6 mm measured if it stays under the limits of this machine, else estimated with the reasoning; the size of the files with the compression the draft names; and whether the bounds the draft states as tests would pass.
4. The same bytes on another machine: which step of the rule could differ in its last digit between numerical libraries, and does the draft keep such a step from deciding a byte?
Write your result in full to ${OUT}/attack_numbers.json and return the summary asked for. About fifty minutes.`, { label: 'attack:numbers', phase: 'Attack', schema: FINDINGS_SCHEMA }),
])
if (!attacks[0] && !attacks[1]) return lost('attack', { scope_truth, scope_package, designs, written })

// ---------------------------------------------------------------------------------------------
phase('Fix')

const fixed = await agent(`${CONTEXT}

YOUR TASK: ANSWER ITS READERS AND FINISH THE SPECIFICATION. You take the part of its author. The draft: ${OUT}/truth_volume_spec_draft.md (keep it as it is; work on a copy). Its readers' findings, IN FULL: ${attacks[0] ? OUT + '/attack_build.json' : '(the reader of whether it can be built did not return: say so in the text under what was not checked)'}${attacks[1] ? ' and ' + OUT + '/attack_numbers.json' : ' (the reader of the numbers did not return: say so in the text under what was not checked)'}. What the draft was written from: ${OUT}/scope_truth.md, ${OUT}/scope_package.md, ${OUT}/design_*.md.
1. For every finding: make it again yourself. If it is real, change the text so that the fault is gone (a finding of the first severity is never left standing without a change or a measurement that refutes it); if it is not, say why in a sentence the reader could check. Where a mend needs a number, measure it (the limits of the machine as above) or mark it as assumed with what would settle it.
2. The finished text: ${OUT}/truth_volume_spec.md. At its head: what it specifies in five lines, what it rests on (the plan, the scratch truth, the two branches with their commits), and its state: a specification that was attacked by two readers and answered, of which nothing is built. At its end: an appendix 'What two readers found in the draft, and what was changed', finding by finding in one or two lines; what was checked and what was not; what is not settled; the questions for the owner with their defaults.
3. Two or three plain sentences for the owner: what the first data set will hold in three dimensions once this is built, what it will not hold, and how long the building is estimated to take after the two branches are merged.
Write your result in full to ${OUT}/fix.json and return the summary asked for (key_points: the rules a builder must not miss; for_the_owner: the questions with defaults). About fifty minutes.`, { label: 'fix', phase: 'Fix', schema: STAGE_SCHEMA })
if (!fixed) return lost('fix', { scope_truth, scope_package, designs, written, attacks })

return { scope_truth, scope_package, designs, written, attacks, fixed }
}
