export const meta = {
  name: 'macular-vessels',
  description: 'What becomes of the tree vessels between capillary and arteriole near the macula: a common measuring harness, two network-level designs built and measured, an independent judge, and a study of the growth engine in a copy',
  phases: [
    { title: 'Harness', detail: 'one command that holds a network against the real counts, layout measures, labels, branching and flow' },
    { title: 'Candidates', detail: 'two designs of the three-dimensional network, each built, looked at and measured' },
    { title: 'Judge', detail: 'independent measurement of the candidates and of the network as specified; what section 4 should say' },
    { title: 'Engine', detail: 'in a copy of the growth engine: what fewer and wider vessels toward the macula would gain and cost' },
  ],
}

const N = args.scratch
const D = N + '/octa/design'
const R2 = N + '/octa/round2'
const R3 = N + '/octa/round3'
const M = N + '/octa/macula'
const C15 = N + '/octa/continuity'
const TW = N + '/octa/twigs'
const PIN = N + '/wt/engine_pin'
const BED = args.bed_proto || (R2 + '/sprouts/proto')
const PY = 'PYTHONPATH=' + PIN + '/src:' + D + '/kit SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 nice -n 15 /opt/vev/bin/python'
const MODE = args.only
const NOTES = args.notes ? '\nNOTES FROM THE COORDINATOR (newer than everything above; where they differ, the notes hold)\n' + args.notes + '\n' : ''

const CONTEXT = `THE PROJECT
A Python package simulates the development of the blood vessels of the healthy human retina: for one eye (one seed) an arteriole tree and a venule tree in one plane (the "node table"), validated against fundus photographs by four blind panels. It is being extended with the capillary beds, the depth of every vessel and a model of an OCT angiography (OCTA) instrument, so that simulated en face OCTA images with exact labels can pre-train machine-learning algorithms. The aim of this stage: healthy eyes, realistic enough for that use.

THE QUESTION OF THIS STUDY
A three-dimensional network of a field is made from the node table of the eye plus capillary beds. The capillary specification (${D}/capillaries_spec.md, final version 2) keeps every row of the node table as a drawn vessel: rows of 15 um and more (flow 0.205 mm2 of tissue) are "kept vessels", arterioles and venules in the labels; rows below are "pathway vessels" that keep course, lumen and type and hand their blood to the beds (sections 3.4, 4, 5.1, 5.2). Two experiments today, by different measures, found that this is what gives a rendered superficial slab away, and that it is the largest single thing that does.
 1. ${TW}/log.md (closing section) with its independent verification ${TW}/verify/verify_answer.md (read both). On circles about the fovea a real picture shows 4.5 to 5.3 / 8.9 to 10.1 / 11.9 to 12.6 / 13.7 to 15.5 vessels that stand out at 0.6 / 0.8 / 1.0 / 1.2 mm radius (Triton, PLEX Elite, AngioVue), 9.6 of them 26 um or wider in apparent width on the outer circle; the node tables hold 15.4 / 31.5 / 37.5 / 48.0 rows there (eyes 6001 to 6008), on the outer circle 25.4 of 15 um and more, 16.9 of 20 um and more, 9.2 of 25 um and more by the lumen the eyes have. A rendered slab has 1.3 to 2.1 times the real number of vessels that stand out and three times the straight ones aimed at the fovea. Verified: the straight radial lines are the trees' (at least 94 % of the excess, three quarters of it on drawn vessels under 20 um); the count of vessels that stand out also depends on the bed and on how bright the instrument draws a thin vessel (none to half of that excess is inside the instrument's uncertainty of 0.07 of the wide-vessel level); a third to all of the missing width is the instrument's. No rule that only bends or tapers twigs mends it; a dive of twigs contradicts section 3.4.
 2. ${C15}/model/model_answer.md (sections 1, 6, 9 and the experiments (13) to (19); two agents' work, its independent verification may exist under ${C15}/verify/ when you read this: read it). The superficial slab of every design holds 7 to 8 mm/mm2 of drawn tree vessels in the ring of 0.5 to 1.4 mm, most of them 10 to 15 um, beside 24 to 33 mm/mm2 of capillaries and 6 to 9 of the bed of the nerve fibre layer. Under an instrument that draws a capillary as the experiment says it should (its forms VL and VLB), leaving out the drawn vessels under 20 um (a probe, not a design: they carry blood) gives the real share of closed cells, and leaving out those under 15 um together with the nerve fibre bed is the closest single combination found: both closed shares, the brightness of the lines, the beading and the floor are the real ones on two devices. What is then left: the bright lines hang together less than real ones (share of line in links 0.21 to 0.23 against 0.31, largest piece 0.05 to 0.06 against 0.10) and the bright end is short (5.3 mm/mm2 of line at half of white against 7.6 on AngioVue): a real slab has fewer vessels that stand out, and those it has are wider and longer than the 15 to 20 um twigs of the node tables. Narrowing the twigs to capillary-like lumens does a quarter of what leaving them out does: a vessel of 10 um is still a bright unbroken line.
 3. What a real macula has (the verification's correction of the specification): according to PubMed, Yu et al. 2010 (https://doi.org/10.1167/iovs.10-5415) describe about nine pairs of arterioles and venules that supply the parafovea, each arteriole with about ten generations of branches and 3.5 orders within 1.2 mm of its length, and Bonnin et al. 2015 (https://doi.org/10.1097/IAE.0000000000000839) seven pairs obvious on a 3 x 3 mm scan. The node tables have 23.4 vessels of 20 um and more running into a 3 mm field, with 2.9 side branches per mm and 1.2 orders along a supplying vessel: more trunks, far less branching. Histology of vessel orders (An 2020, in the verified research ${N}/octa/research/plexuses_verified.md): first order 8.4 um arterial and 9.8 venous, second 10.9 and 12.1, third 17.9 +- 4.2; capillaries 6.9.
 4. Labels of real pictures that a network has to keep (section 4 of the specification holds the table; the verification corrects two of its cells): graders mark about 4.4 mm/mm2 of thick vessel and 17.2 +- 8.4 artery-vein crossings on a 3 mm superficial slab (ROSE-1, ROSE-O; numbers only; Ma et al. 2021, Hao et al. 2022) and 2.8 mm/mm2 as "large vessels" on OCTA-500; the networks have 4.1 mm/mm2 and 20.8 crossings at the cut of 15 um, 2.4 and 4.0 at 20 um. So a plain higher cut loses what graders mark, and the cut as it is draws what pictures do not show: a cut by calibre on these trees cannot be right at both ends.
So: what should the three-dimensional network hold between capillary and arteriole near the macula, so that pictures, labels, branching and flow are right together, without changing the node table (the fundus pictures of every eye, which four panels judged, hang on it)? And separately: what would a change of the growth engine itself gain and cost?

MATERIAL
- The capillary beds: three round 2 prototypes (${R2}/lobules, sprouts, fitted; each proto/ with a README) and their independent judging (${R2}/judging/anatomy/report.md and code/, with flow_solve.py for the specification's flow). A combined pattern is being built in round 3 (${R3}/combined; its log says where it stands). The bed generator to build on in this study: ${BED} (copy it; do not edit the original).
- The instrument for this study is the experiment's chain, not the judging renderer: ${C15}/model/code/chainm.py (a library; forms VL and VLB), run_models.py (how variants and probes are run: drawn='drawnlt15', 'no_nfl'), quick_table.py and shares.py (the tables), with the measures of ${C15}/real/code/cont_measures.py (closed share by the rater's rule and at equal length of line, links, largest piece, alignment, beading, floor, the tracer). Counters of vessels on circles: ${TW}/code/spokes.py (stands out from the local bed; spokes) and ${TW}/verify/code/mycount.py (absolute threshold); trees: ${TW}/code/treestats.py, ${TW}/verify/code/tree_count.py, tree_tables.py. Real numbers of every one of these are in those folders' records (development parts only).
- Real pictures: ${N}/octa/data/inventory_checked.md. OCTAGON (Topcon Triton, healthy, 3 mm), AROMA (PLEX Elite, 3 mm), Giarratano tracings regions 1 to 30. ROSE under ${N}/octa/restricted: training folders only, numbers only, no ROSE image in any sheet outside ${N}/octa/restricted/_sheets/.
${NOTES}
RULES
- No composite score. Each quantity by itself, real beside simulated, by one code for both.
- Test parts stay unseen: Giarratano regions 31 to 55, the ROSE-1 test folder and OCTA-500 are not opened (name files in scripts, no wildcards).
- A pattern of the network is a function of the tissue: hashes of whole numbers that name something the tissue has, no generator with state, no rule that depends on an order or on the box of a field; two fields of one eye agree piece for piece where they overlap; a lumen, a place or the presence of a vessel does not depend on a flow solve of one field.
- The node table of an eye is not changed in the network-level designs; the growth engine is touched only in a copy and only in the part of the study that says so.
- When you pass on what a colleague found and nobody checked, say that it is unverified. Every judgement of a picture by eye is an AI vision model's and is said to be.

TOOLS AND MACHINE
- Python: ${PY} script.py (the pinned engine ${PIN}/src and the design kit; import interchange as ix). Growing an eye: from vivarium_eye_vessels.retina import plexus; plexus.run(seed) (6 to 10 s); prototypes cache grown eyes beside themselves (a CACHE path in grow.py): point it into your own folder.
- The machine has four cores that other work fills (load average about 4) and it restarted twice today under load: ONE process at a time, at low priority (nice -n 15, as in the command above), one thread, under 2 GB, every queue resumable. Keep log.md in your folder with the clock (date -u) at every entry, written so that a colleague could take over from it if you are cut: what is done, what is running, what is next.
- Disk is short (about 9 GB free for everything): a 3 mm network is about 12 MB; keep what you deliver, delete what you build for tests once it is measured.
- Write only under ${M}/. Do not edit the designers' folders, the experiments' folders, the specifications or the repository; copy what you need to change.
- A file named report.md cannot be written by you; name reports as the task says.
- Put nothing that identifies a person or this project into any web request.`

const HARNESS_SCHEMA = {
  type: 'object',
  properties: {
    folder: { type: 'string' },
    how_to_call: { type: 'string' },
    rows: { type: 'array', items: { type: 'object', properties: { quantity: { type: 'string' }, real: { type: 'string' }, as_specified: { type: 'string' }, probe_no_drawn_under_15_no_nfl: { type: 'string' }, source_of_real: { type: 'string' } }, required: ['quantity', 'real', 'as_specified', 'probe_no_drawn_under_15_no_nfl', 'source_of_real'] } },
    tests: { type: 'string' },
    cost: { type: 'string' },
    limits: { type: 'array', items: { type: 'string' } },
  },
  required: ['folder', 'how_to_call', 'rows', 'tests', 'cost', 'limits'],
}

const CANDIDATE_SCHEMA = {
  type: 'object',
  properties: {
    design_path: { type: 'string' },
    summary: { type: 'string', description: 'what the network holds between capillary and arteriole, in plain words' },
    rule_step_by_step: { type: 'array', items: { type: 'string' } },
    harness_table: { type: 'array', items: { type: 'object', properties: { quantity: { type: 'string' }, real: { type: 'string' }, as_specified: { type: 'string' }, mine: { type: 'string' }, verdict: { type: 'string', enum: ['meets', 'near', 'misses', 'not measured'] } }, required: ['quantity', 'real', 'as_specified', 'mine', 'verdict'] } },
    rules_kept: { type: 'string', description: 'same tissue in two fields, hashes only, bounded reach, nothing from a solve of one field: how each was tested' },
    flow: { type: 'string' },
    labels: { type: 'string' },
    still_gives_it_away: { type: 'array', items: { type: 'string' } },
    what_section_4_would_say: { type: 'string' },
    networks: { type: 'array', items: { type: 'string' } },
    sheets: { type: 'array', items: { type: 'string' } },
    not_done: { type: 'array', items: { type: 'string' } },
    cost: { type: 'string' },
  },
  required: ['design_path', 'summary', 'rule_step_by_step', 'harness_table', 'rules_kept', 'flow', 'labels', 'still_gives_it_away', 'what_section_4_would_say', 'networks', 'sheets', 'not_done', 'cost'],
}

const JUDGE_SCHEMA = {
  type: 'object',
  properties: {
    report_path: { type: 'string' },
    table: { type: 'array', items: { type: 'object', properties: { quantity: { type: 'string' }, real: { type: 'string' }, as_specified: { type: 'string' }, dissolve: { type: 'string' }, branches: { type: 'string' }, nearest: { type: 'string' } }, required: ['quantity', 'real', 'as_specified', 'dissolve', 'branches', 'nearest'] } },
    rules: { type: 'array', items: { type: 'object', properties: { candidate: { type: 'string' }, rule: { type: 'string' }, result: { type: 'string' }, kept: { type: 'boolean' } }, required: ['candidate', 'rule', 'result', 'kept'] } },
    claims_not_reproduced: { type: 'array', items: { type: 'string' } },
    what_each_still_gets_wrong: { type: 'array', items: { type: 'string' } },
    share_of_the_instrument: { type: 'string', description: 'how much of what is left could be the instrument (width and brightness of vessels of 10 to 30 um), and what would settle it' },
    section_4_text: { type: 'string', description: 'what section 4 and the sections it touches should say, rule by rule, or that the evidence does not decide' },
    verdict: { type: 'string' },
  },
  required: ['report_path', 'table', 'rules', 'claims_not_reproduced', 'what_each_still_gets_wrong', 'share_of_the_instrument', 'section_4_text', 'verdict'],
}

const ENGINE_SCHEMA = {
  type: 'object',
  properties: {
    report_path: { type: 'string' },
    what_sets_the_trunks: { type: 'string', description: 'which rules and parameters of the growth engine decide how many vessels run toward the macula, how wide, how branched' },
    variants: { type: 'array', items: { type: 'object', properties: { name: { type: 'string' }, change: { type: 'string' }, macula: { type: 'string', description: 'trunks into the 3 mm field, rows on the circles by lumen class, side branches per mm, orders' }, fundus_cost: { type: 'string', description: 'which of the 49 anatomy quantities and 31 image statistics move, by how much, against their tolerances; the two pinned eyes' }, octa_gain: { type: 'string' } }, required: ['name', 'change', 'macula', 'fundus_cost', 'octa_gain'] } },
    best: { type: 'string' },
    what_it_would_take: { type: 'string', description: 'to take the best variant into the package: code, parameters, which validations to run again' },
    limits: { type: 'array', items: { type: 'string' } },
    verdict: { type: 'string' },
  },
  required: ['report_path', 'what_sets_the_trunks', 'variants', 'best', 'what_it_would_take', 'limits', 'verdict'],
}

const HARNESS_PROMPT = `${CONTEXT}

YOUR TASK: build the one measuring harness of this study, ${M}/harness/, and with it the table of where the network as specified stands.
One command that takes a network in the exchange format (a prefix: PREFIX_nodes.parquet, PREFIX_segments.parquet, PREFIX.json, PREFIX_layers.npz) and writes a table, real value beside the network's, of everything a design of this study is held to. Use the experiments' code where it exists and was tested (the list under MATERIAL); write only the glue and what is missing; test what you write on inputs whose answer you know.
1. Pictures: the superficial slab of the network through the experiment's chain in form VL (and VLB if it costs under three times), angiovue_3mm and triton_3mm, one seed (two for a final table): the rater's closed share, the closed share at the cut that leaves 15 mm/mm2 of line, the cut itself, the share of line in links at 14 mm/mm2, the largest piece at 15 mm/mm2, the length of line at 0.5 of white, alignment between strands, beading, floor level and grain, the tracer's free ends; vessels that stand out and spokes per circle by both counters, and the number by class of apparent width on the 1.2 mm circle. Real beside each from the experiments' records (say which file).
2. Network: drawn length in the superficial slab by lumen class (under 12, 12 to 15, 15 to 20, 20 to 25, 25 um and more) in the ring of 0.5 to 1.4 mm; drawn rows across the circles by the lumen the eye has; trunks of 20 um and more running into the field, side branches per mm of a supplying vessel, generations and orders along it within 1.2 mm (define them as Yu 2010 does as far as the abstract and the verified research allow, and say what you assumed); the labels: kept length, artery-vein crossings and bifurcations among kept vessels at the label cut (the thin-twigs experiment's ${TW}/code/labels.py), beside the real label statistics.
3. Flow by the specification's solver and boundary conditions (${R2}/judging/anatomy/code/flow_solve.py): the rows F3 to F8 of section 7 of the specification, the pressure the solve needs at the arterial roots beside what the tree has, and the longest and the median way through capillaries from a drawn artery to a drawn vein.
4. Rules: a test that builds two fields of one eye with a candidate's builder (given as a command) and compares them piece for piece where they overlap (the judge's same_tissue.py does this).
5. Run it on: sprouts eye 6001 as delivered; the same with the probe "no drawn vessel under 15 um, no bed of the nerve fibre layer" (pictures only: a probe carries no flow of its own); and the bed generator this study builds on (${BED}) for eye 6001. That table is the starting line of the study.
Deliver ${M}/harness/README.md (the command, every row with its definition and the file its real value comes from, what a row cannot say), the code with its tests, and ${M}/harness/start_table.md. Say what a full table costs in minutes, and offer a quick mode (one device, one seed, no flow) for the builders' inner loop.`

const candidateHead = (key, harness) => `${CONTEXT}

THE HARNESS of this study: ${M}/harness/ (README.md; start_table.md is where the network as specified stands). What its maker reported: ${JSON.stringify(harness)}
Hold every version of your design against it; your own measures may guide you, what you report is the harness's table.

YOUR TASK: design, build and measure one answer to the question, as a prototype under ${M}/${key}/.`

const CANDIDATE_TAIL = key => `
WHAT YOUR NETWORK IS HELD TO (the harness has every row)
- Pictures of the superficial slab under the experiment's instrument: the real closed shares, the real share of line in links and largest piece, the real length of bright line, alignment, beading, floor; vessels that stand out and straight radial lines per circle near the real counts, by both counters, with the real classes of apparent width (a real 1.2 mm circle: 5.9 vessels under 26 um, 5.0 of 30 um and more).
- Labels: about 4 mm/mm2 of kept vessel and 10 to 28 artery-vein crossings among kept vessels on a 3 mm field, as graders mark them; say which vessels of your network are arterioles and venules in the labels and which are capillaries, and why a grader would agree.
- Branching: nearer to few trunks with many short branches than to many long thin vessels.
- Flow by the specification's solver: red-cell speed 1.0 to 1.6 mm/s near the fovea, the pressure the solve needs at the arterial roots not above what the tree has, no bed starved (rows F3 to F8), and every vessel on a way from an artery to a vein.
- The rules: the same tissue in two fields (concentric, shifted, odd centre), hashes only, a bounded reach, nothing taken from a solve of one field, seconds per field.
- The fundus picture of the eye does not change: every vessel that a fundus photograph shows (a lumen of 23.5 um and more in an eye of average calibre, geometry.GEOMETRY_PARAMS["twig"]) keeps its course and lumen.
HOW TO WORK
- Build on a copy of the bed generator (${BED}); eyes 6001 to 6004 as 3 mm fields at the fovea, and before you call a rule kept, two eyes you did not tune on (6101, 6102) and eye 6001 as a 6 mm field.
- At least three rounds of build, look and measure: after each, the harness's quick table and a sheet (a real OCTAGON picture beside your eye 6001 under the experiment's instrument, superficial slab, the 3 mm field and the middle 1.2 mm; no ROSE image), and in the log what gives the picture away and whether it is yours.
- The beds have to be wired to what your design leaves of the trees: say exactly where a bed is fed and drained now, and show by the flow rows that it still is.
- You have about three hours. If time runs short, deliver what keeps the rules and say what is not done.
DELIVER under ${M}/${key}/: design.md (the rule step by step, every parameter with its value and source, what section 4 of the specification and the sections it touches would have to say, what still gives it away), proto/ with README.txt, networks/ (eyes 6001 to 6004 at 3 mm), sheets/, table.md (the harness's full table for eye 6001 and the quick table for the others), log.md.`

const DISSOLVE_TASK = `
THE DESIGN TO BUILD: "dissolve". The trees stay as the node table has them down to a cut by flow; a vessel below the cut hands its blood to the bed along its course, at places a few tens of micrometres apart, its lumen follows the blood it still carries (Murray's law on the remaining flow, never wider than the node table), and from where it has capillary calibre on it is a capillary of the bed: capillary lumen, the bed's wavy course, a capillary in the labels, part of the bed's mesh. So a pathway vessel is a short tapering stem and no long bright line. Questions that your design has to answer by experiment: the cut (15 um as specified, or higher, up to the 23.5 um below which no fundus photograph shows a vessel; a cut by calibre cannot be right for pictures and labels at once, so which vessels stay arterioles and venules in the labels?); over what length a stem gives its blood away, so that no long thin pipe carries much blood (the thin-twigs experiment found that a cap on the lumen alone takes a quarter to two fifths of the blood from the beds); what the stems look like in a picture (a vessel of 10 um is still a bright unbroken line under this instrument); how the bed carries the blood on, and what that does to speeds and pressures.`

const BRANCHES_TASK = `
THE DESIGN TO BUILD: "branches". The trees stay as the node table has them where a fundus photograph shows them (lumen of 23.5 um and more in an eye of average calibre), and perhaps a little below; the thinner rows of the node table are not drawn. In their place every kept vessel gets side branches by a rule fixed in the tissue, as a real macular arteriole or venule has them: about ten generations within 1.2 mm of its length, leaving at wide angles, short, tapering through the orders of histology (third order about 18 um, second 11 to 12, first 8 to 10) into the bed, arterial and venous branches interleaved so that the bed between them is fed and drained; each branch carries the blood of the tissue it reaches (the demand of the tissue is a function of the eye: plexus.site_demand in the capillary base branch, or the flow of the node table's rows that you replace), and the kept vessel carries the sum, which it carried before through the rows you took out. So the network has few trunks, each with many short branches, and no long thin vessel. Questions that your design has to answer by experiment: where exactly the node table is cut (and that the kept part still carries the same blood: its lumen is the node table's, so say what its flow and pressure become); how branches are placed so that two fields agree and none crosses a vessel of its own type; how the 15 to 23.5 um rows that graders may mark are replaced in the labels (the counts and crossings of section 4); what the picture then shows on circles and in the layout measures; how far the blood runs through capillaries and at what pressure.`

const judgePrompt = (harness, dissolve, branches) => `${CONTEXT}

THE HARNESS of this study: ${M}/harness/ (what its maker reported: ${JSON.stringify(harness)}).
Two colleagues each built an answer: ${M}/dissolve/ and ${M}/branches/ (design.md, proto/, networks/, table.md, log.md). Their summaries, for orientation only and not to be trusted:
dissolve: ${JSON.stringify(dissolve)}
branches: ${JSON.stringify(branches)}

YOUR TASK: measure both candidates and the network as specified yourself, and say what section 4 of the capillary specification should hold. Write under ${M}/judge/.
Assume there are faults, in the candidates and in the harness.
1. The harness: read its code and tests; check three of its rows with code of your own on one network (one picture measure, one network count, one flow row). Where it is wrong, fix a copy and say which numbers of the builders change.
2. Build each candidate yourself from its proto for the eyes 6001 to 6004 and for two eyes its builder did not use (6103, 6104), and measure with the harness: pictures (two devices, two seeds for eye 6001), network, labels, flow; the network as specified beside them (the same bed generator, nothing changed).
3. The rules, by running the prototypes: the same tissue in two fields (concentric, shifted, odd centre), the same bytes from two fresh processes with different PYTHONHASHSEED, reach by a smaller halo, whether anything is taken from a flow solve of one field, cost.
4. The fundus picture: that no row of 23.5 um and more (lumen of an eye of average calibre) changed its course or lumen, and what a fundus-scale drawing of the network's drawn vessels of that calibre shows against the node table.
5. What is left of the tell in each candidate, and how much of it could be the instrument rather than the network: how wide and how bright the experiment's chain draws a single straight lumen of 10, 12, 15, 20, 25 and 30 um against what real pictures show by class of apparent width (the thin-twigs verification measured this for the judging renderer: its verify/work/synth_tables_a160.json), and what would settle it.
6. Look: one sheet with a real OCTAGON picture beside eye 6001 as specified, dissolve and branches, superficial slab under the experiment's instrument, the 3 mm field and the middle 1.2 mm (no ROSE image); say what would give each away first.
Deliver ${M}/judge/judge_answer.md: the table (quantity, real, as specified, dissolve, branches, which is nearest), the rules, the builders' claims you could not reproduce, what each still gets wrong, and a verdict: one of the two, a combination, neither; then, if the evidence carries it, the text that section 4 and the sections it touches (3.4, 5.1, 5.2, the targets G and H of section 7) should hold, rule by rule with every number and its source; if it does not, say what is still needed. No composite score.`

const ENGINE_PROMPT = `${CONTEXT}

YOUR TASK: find out, in a copy of the growth engine, what a change of the trees themselves would gain and cost. Write under ${M}/engine/. This part touches the engine; nothing of it goes into the package: its result is a basis for the owner's decision.
The growth engine: ${PIN}/src/vivarium_eye_vessels/retina/plexus.py (the plexus, the two trees and their remodelling; 124 parameters in PARAMS) and geometry.py (which channels are vessels, calibers from flow, courses); its model is described in the repository's docs/model.md and its validation in docs/validation.md (read both: /home/user/vivarium_eye_vessels/docs/). Copy the package source into your folder and run the copy (PYTHONPATH on your copy before everything else).
1. Understand first: which rules and parameters decide how many vessels run toward the macula, how wide they are, how often they branch and how straight they run (the template of directions, the graded demand of the macula, the remodelling of the plexus into trees, the caliber law, the elastic-rod courses)? Measure on the eyes 6001 to 6008 as they are: trunks of 20 um and more into the 3 mm field, rows across the circles of 0.6 to 1.2 mm by lumen class, side branches per mm and orders along a supplying vessel (${TW}/verify/code/tree_count.py, tree_tables.py), straightness over 200 um.
2. Try changes in the copy, parameters before code, each as a named variant on the same eight seeds: fewer and wider vessels toward the macula with more side branches (the real macula: seven to nine pairs, about ten generations per 1.2 mm), courses of the thin vessels as crooked as real ones (real vessels that look 20 to 30 um wide lie 4.4 to 5.7 um rms off a straight line over 200 um; the node table's 3.4). For each variant: the macular numbers of step 1 beside the real counts on circles.
3. The cost at fundus scale, for the two or three best variants: the anatomy scorecard (49 quantities with tolerances) and the image statistics (31) on eight seeds with the package's own report (python -m vivarium_eye_vessels.vnv.report MODEL_SPEC -o OUT, from your copy; the HRF data are cached under ~/.cache/vivarium_eye_vessels; the report says how it is read: no composite score), beside the same report of the unchanged engine: which quantities move, by how much against their tolerances and against the spread between seeds; whether the two eyes that the tests pin (seed 11) would change, which any change of growth does; how long development takes.
4. The gain at OCTA scale for the best variant: build a 3 mm network of two eyes with the bed generator of this study (${BED}) on the changed trees and run the harness's quick table (${M}/harness/README.md, if it exists when you get here) beside the unchanged eyes.
5. Say what it would take to bring the best variant into the package: the code and parameters, which validations would have to be run again (four blind panels judged the engine as it is; the package pins two eyes), and what could go wrong.
Deliver ${M}/engine/engine_answer.md and the variants as parameter files and patches. You have about three hours; growing an eye takes 6 to 10 s and a report of eight seeds some minutes: plan the scans accordingly, one process at a time.`

if (MODE === 'harness') {
  phase('Harness')
  const harness = await agent(HARNESS_PROMPT, { label: 'macula:harness', phase: 'Harness', schema: HARNESS_SCHEMA })
  return { harness }
}

if (MODE === 'candidates') {
  const harness = args.harness
  phase('Candidates')
  const built = await parallel([
    () => agent(candidateHead('dissolve', harness) + DISSOLVE_TASK + CANDIDATE_TAIL('dissolve'), { label: 'macula:dissolve', phase: 'Candidates', schema: CANDIDATE_SCHEMA }),
    () => agent(candidateHead('branches', harness) + BRANCHES_TASK + CANDIDATE_TAIL('branches'), { label: 'macula:branches', phase: 'Candidates', schema: CANDIDATE_SCHEMA }),
  ])
  phase('Judge')
  const judged = await agent(judgePrompt(harness, built[0], built[1]), { label: 'macula:judge', phase: 'Judge', schema: JUDGE_SCHEMA })
  return { dissolve: built[0], branches: built[1], judged }
}

if (MODE === 'engine') {
  phase('Engine')
  const engine = await agent(ENGINE_PROMPT, { label: 'macula:engine', phase: 'Engine', schema: ENGINE_SCHEMA })
  return { engine }
}

return { error: 'args.only must be harness, candidates or engine' }
