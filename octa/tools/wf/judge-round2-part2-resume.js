export const meta = {
  name: 'judge-round2-part2',
  description: 'Judge the round 2 capillary patterns, part 2, in pieces that run on their own: the pre-training test of each design, the update of the common renderer, and the matched measurements with the blind panels',
  phases: [
    { title: 'Sets', detail: 'training sets from each design through the common renderer' },
    { title: 'Transfer', detail: 'networks trained on each set alone, scored on real development parts, then verified' },
    { title: 'Renderer', detail: 'the common renderer brought up to date and checked by a second reader' },
    { title: 'Judge', detail: 'matched measurements on real and rendered pictures; tiles for the panels' },
    { title: 'Panel', detail: 'blind raters: single images, drawings, pairs of designs; then the scoring' },
  ],
}

const N = args.scratch
const D = N + '/octa/design'
const R2 = N + '/octa/round2'
const J = R2 + '/judging'
const E = N + '/octa/eval'
const P = N + '/octa/pilot'
const PIN = N + '/wt/engine_pin'
const PY = 'PYTHONPATH=' + PIN + '/src:' + D + '/kit SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 /opt/vev/bin/python'
const MODE = args.only
const ORIGINAL_NOTES = "- RESTART. The session that runs this work was restarted at about 13:17 UTC on 3 December. It cut the colleague who had the task of the first stage (make the training sets) after 44 minutes of work; nothing on disk was lost. If you are the set maker: octa/round2/judging/sets/ holds that work: log.md, the set folders that exist so far (r2_units_* and r2_sprouts_*, begun 12:50 to 12:54 and not known to be complete), sheets/, and work/ (eyes/, networks/, kept/, large2/, logs/, records/, real_labels.json, real_pictures.json). A queue over all 24 eyes and four designs was running in the background and was stopped with the session; its records under work/records and work/logs say how far it came. Read the log first, look at the files and their times, and go on from there: do not start over and do not make again what has its result, but check a result before you build on it (a file whose time is 13:15 to 13:18 may have been cut while it was written: verify every picture and label of the eye that was in work then, or make that eye again). Look with ps for jobs that are still running before you start a queue, and never run two copies. Say in the log that you took over and from which point.\n- This run is the pre-training branch of the judging and starts before the renderer is brought up to date. An experiment on why real capillary beds look open (octa/continuity/, report of its real-picture part: continuity/real/report.md; one agent's work, not verified yet) says that the open look of a real superficial slab is first where an export puts its capillaries against its white and second speckle along a line, and not a loss of whole capillaries; so the stand-in loss of the renderer is probably the wrong tool for the superficial slab, and the renderer says itself that with the loss an AngioVue picture is 2.4 real SDs too dark. That is why both forms are made here. The renderer will get a further form later and some of these sets will then be made again with it: keep the form a parameter everywhere, keep the list of eyes and builds, and write the set code so that a third form can be added by name without touching the rest.\n- A second experiment (octa/twigs/, log.md, closing section; one agent's work, not verified) counts 17.9 vessels per circle that stand out near the fovea in rendered slabs against 10.2 in real pictures and three times as many straight ones aimed at the fovea, mostly drawn vessels of 15 um and more, which every design shares. It is a property of the trees, not of a pattern.\n- The designs are judged as delivered: do not mend a design. fitted's saved field proper is right (its margin beyond the field is not); build 3 mm fields and use the field proper.\n- The designers' prototypes cache grown eyes beside themselves (cache/eye<seed>.pkl, a module-level CACHE path in their grow.py): point that cache into your own folder before you build, so that nothing is written into a designer's folder.\n- The harness's development mode scores OCTA-500 eyes 10301 to 10450; the second large-vessel rule is set on 10301 to 10440 only.\n- Other work shares the machine (a package build that runs test suites, a design round, model experiments). Trainings are never run beside another training; if the load average is above 4, wait."
const NOTES = '\nNOTES FROM THE COORDINATOR (newer than everything above; where they differ, the notes hold)\n' + ORIGINAL_NOTES + '\n'
const TAG = args.tag || 'r2'
const SETS_DIR = J + '/' + (args.sets_dir || 'sets')
const TRANSFER_DIR = J + '/' + (args.transfer_dir || 'transfer')

const CONTEXT = `THE PROJECT
A Python package simulates the development of the blood vessels of the healthy human retina: for one eye (one seed) the arteriole tree and the venule tree in one plane, with calibers down to about 8 um. It is being extended with the capillary beds, the depth of every vessel and a model of an OCT angiography (OCTA) instrument, so that simulated en face OCTA images with exact labels can pre-train machine-learning algorithms. The aim of this stage: healthy eyes, realistic enough for that use.

WHERE THINGS STAND
- Round 1: three prototypes of the capillary beds (${D}/mesh, ${D}/units, ${D}/growth). A blind panel told every simulated tile from the real ones: honeycombs of closed cells, no terminal ring round the avascular zone, a deep slab without lobules, lines too smooth. One specification was written from all three: ${D}/capillaries_spec.md (final, version 2).
- Round 2: three designers each replaced only the pattern of the beds and the ring round the avascular zone, starting from the prototype "units" and keeping its layer model, zone outline, drawn vessels in depth and exchange format: ${R2}/lobules (long capillaries laid first, junctions second; stems with ribs in the deep bed), ${R2}/sprouts (growth of tips by local rules), ${R2}/fitted (each bed the foam between line-shaped islands of tissue, with drawn vessels as seams). Each folder: design.md, proto/ (with a README that says how to build a field), networks/ (seeds 6001 to 6008 as 3 mm fields at the fovea, seed 6001 as a 6 mm field), sheets/, measured.json, log.md.
- An independent judge measured all three with one code and checked the rules a pattern must keep: ${J}/anatomy/report.md (summary: ${J}/part1_anatomy.json). No design can be taken as it is: sprouts is the only one that is the same tissue in every field but leaves vessels on no way from artery to vein; lobules is not a function of the tissue and lets capillaries of one bed cross without joining; fitted needs one constant mended for its margin and has a lane beside every drawn vessel. All three meet length per area, the collecting venules and the zone area.
- The instrument: its specification is final (${D}/instrument_spec.md, version 2). Every design is looked at through one renderer built on its core chain: ${J}/render/ (README.md says exactly how to call it; LOG.md and out/ hold its checks; what its maker reported: ${J}/part1_renderer.json). It reads a network in the exchange format and a device (angiovue_3mm, 304 px at 9.87 um; triton_3mm; plex_3mm) and gives the superficial slab, the deep slab and the slab of both, each in two forms (every capillary: "all"; after a stand-in loss of capillaries: "loss"), with labels registered to the picture. About 40 to 50 s per eye and device, 0.7 GB.
- The main test (${E}/protocol.md, results_dev.md): a network trained on simulated pictures alone is scored on real labels; a simulator must beat a tuned filter, a set of random curves without anatomy and the earlier public simulator. A development mode scores on the training and validation parts of the real sets so that the test parts stay unseen. A pilot put the round 1 prototypes through it (${P}/results.md) and was verified (${P}/verify.md, read its verdict and sections 4 and 7): the prototypes stay below the tuned filter; on OCTA-500 the networks mark as much as their label on their own pictures and 15 to 40 % less on real ones, and at the graders' marked fraction the sets with capillaries score where the earlier simulator does; two trainings of one set differ by up to 4.7 points at the chosen threshold and by 0.2 at equal marked fractions.
${NOTES}
RULES OF EVIDENCE
- No composite realism score. Report each quantity by itself, real beside simulated, by one measurement applied to both.
- Test parts stay unseen by everything that shapes the simulator or a label rule. Giarratano's traced regions 1 to 30 are the development part (1 to 21 training, 22 to 30 validation), 31 to 55 the test part (${E}/splits.json); of ROSE-1 only the training folders may be measured; OCTA-500: eyes 10301 to 10440 are the training part, and it is not for fitting a pattern. OCTAGON, AROMA and the reference figures are in no test.
- The ROSE data under ${N}/octa/restricted are restricted (read its README.txt): numbers only; any picture that shows a ROSE image goes under ${N}/octa/restricted/_sheets/round2_judging/ and nowhere else; no ROSE image in any panel; no weights of a network that saw ROSE images or labels are kept.
- Every rater so far was an AI vision model; that is weak evidence, and reports say so.
- When you pass on what a colleague found and nobody checked, say that it is unverified.

TOOLS AND RULES
- Python: ${PY} script.py  (import interchange as ix: ix.load(prefix) gives nodes, segments, meta). The prototypes run on this pinned copy of the engine (${PIN}/src). Growing an eye: from vivarium_eye_vessels.retina import plexus; state = plexus.run(seed) (about 6 s).
- Real pictures on disk: ${N}/octa/data/inventory_checked.md says what each set is. OCTAGON (Topcon Triton, healthy eyes by age group, 3 mm), AROMA (Zeiss PLEX Elite, 3 mm, quality grades), Giarratano (Optovue AngioVue superficial regions of 91 x 91 px with every visible vessel traced by hand).
- Independent measuring code that applies to real and rendered pictures alike: ${D}/judging_instrument/measure_code/ (measures.py with its tests, realdata.py for reading the real sets).
- The machine has four cores and 15 GB of memory that other jobs share, and it restarted once under load: one process at a time, one thread each, no parallel pools, keep any process under about 2 GB, make every queue resumable (what has its result is not made again), and start nothing heavy while the load average (uptime) is above 4: wait and look again.
- Disk is short (about 10 GB free for everything): a built network is about 12 MB, so delete each network when its pictures and labels are made and keep only a record from which it can be built again (design, seed, field); PNG for pictures; say in your report how much your folder holds.
- Write only under ${J}/ (and the restricted sheets folder named above); the harness writes its own records under ${E}/runs_dev/. Do not edit the designers' folders, the specifications, the harness's code, the pilot or the repository; copy what you need to change.
- Keep a running log of every hypothesis, what you ran and what came out, in your own folder, with the time of the clock (date -u) at every entry.
- Put nothing that identifies a person or this project into any web request.`

const SETS_SCHEMA = {
  type: 'object',
  properties: {
    sets: { type: 'array', items: { type: 'object', properties: { name: { type: 'string' }, path: { type: 'string' }, slab: { type: 'string' }, form: { type: 'string' }, images: { type: 'integer' }, label_fractions: { type: 'string' }, passes_the_harness_check: { type: 'boolean' } }, required: ['name', 'path', 'slab', 'form', 'images', 'label_fractions', 'passes_the_harness_check'] } },
    how_made: { type: 'string' },
    label_rules: { type: 'string', description: 'each label policy: the rule, where it comes from, what was set on which training part, its pixel fraction beside the real training part' },
    registration: { type: 'string', description: 'evidence that every label sits on its picture' },
    pictures_against_real: { type: 'string', description: 'how the pictures of each slab compare with the real training pictures of the test they are for, by measurement' },
    problems: { type: 'array', items: { type: 'string' } },
    disk: { type: 'string' },
  },
  required: ['sets', 'how_made', 'label_rules', 'registration', 'pictures_against_real', 'problems', 'disk'],
}

const TRANSFER_SCHEMA = {
  type: 'object',
  properties: {
    results_path: { type: 'string' },
    table: {
      type: 'array',
      items: {
        type: 'object',
        properties: { set: { type: 'string' }, test: { type: 'string' }, seeds: { type: 'string' }, score_at_its_threshold: { type: 'string' }, score_at_the_graders_fraction: { type: 'string' }, marks_on_own_pictures_and_on_real: { type: 'string' }, against_filter: { type: 'string' }, against_null: { type: 'string' }, against_earlier_simulator: { type: 'string' } },
        required: ['set', 'test', 'seeds', 'score_at_its_threshold', 'score_at_the_graders_fraction', 'marks_on_own_pictures_and_on_real', 'against_filter', 'against_null', 'against_earlier_simulator'],
      },
    },
    questions: { type: 'array', items: { type: 'object', properties: { question: { type: 'string' }, answer: { type: 'string' }, size_and_spread: { type: 'string' }, carried_by_the_evidence: { type: 'string', enum: ['yes', 'in sign only', 'no', 'not run'] } }, required: ['question', 'answer', 'size_and_spread', 'carried_by_the_evidence'] } },
    not_run: { type: 'array', items: { type: 'string' } },
    verdict: { type: 'string' },
  },
  required: ['results_path', 'table', 'questions', 'not_run', 'verdict'],
}

const VERIFY_SCHEMA = {
  type: 'object',
  properties: {
    report_path: { type: 'string' },
    tables_reproduced: { type: 'string' },
    test_parts_unseen: { type: 'string' },
    run_reproduced: { type: 'string' },
    answers_that_stand: { type: 'array', items: { type: 'string' } },
    answers_that_do_not_stand: { type: 'array', items: { type: 'string' } },
    faults: { type: 'array', items: { type: 'string' } },
    verdict: { type: 'string' },
  },
  required: ['report_path', 'tables_reproduced', 'test_parts_unseen', 'run_reproduced', 'answers_that_stand', 'answers_that_do_not_stand', 'faults', 'verdict'],
}

const RENDERER_SCHEMA = {
  type: 'object',
  properties: {
    folder: { type: 'string' },
    how_to_call: { type: 'string', description: 'the exact commands or function calls, and what a caller of the earlier version has to change' },
    what_changed: { type: 'array', items: { type: 'string' }, description: 'each change with the evidence it rests on and whether that evidence was verified' },
    targets: { type: 'array', items: { type: 'object', properties: { target: { type: 'string' }, real: { type: 'string' }, before: { type: 'string' }, after: { type: 'string' }, met: { type: 'string', enum: ['met', 'near', 'missed', 'not measured'] } }, required: ['target', 'real', 'before', 'after', 'met'] } },
    earlier_forms_kept: { type: 'string' },
    cost: { type: 'string' },
    limits: { type: 'array', items: { type: 'string' } },
  },
  required: ['folder', 'how_to_call', 'what_changed', 'targets', 'earlier_forms_kept', 'cost', 'limits'],
}

const RENDERER_CHECK_SCHEMA = {
  type: 'object',
  properties: {
    report_path: { type: 'string' },
    tests_and_reproduction: { type: 'string' },
    targets_measured_again: { type: 'array', items: { type: 'object', properties: { target: { type: 'string' }, real: { type: 'string' }, claimed: { type: 'string' }, measured: { type: 'string' }, agrees: { type: 'boolean' } }, required: ['target', 'real', 'claimed', 'measured', 'agrees'] } },
    what_still_separates_a_render_from_a_real_picture: { type: 'array', items: { type: 'string' }, description: 'by the instrument alone, most telling first, each with a number or a crop' },
    favours_a_design: { type: 'string', description: 'whether anything in the renderer treats the designs unequally' },
    faults: { type: 'array', items: { type: 'string' } },
    verdict: { type: 'string', enum: ['fit to judge the designs through', 'fit with the faults named', 'not fit'] },
  },
  required: ['report_path', 'tests_and_reproduction', 'targets_measured_again', 'what_still_separates_a_render_from_a_real_picture', 'favours_a_design', 'faults', 'verdict'],
}

const MEASURE_SCHEMA = {
  type: 'object',
  properties: {
    report_path: { type: 'string' },
    table: {
      type: 'array',
      items: {
        type: 'object',
        properties: { quantity: { type: 'string' }, slab_and_device: { type: 'string' }, real: { type: 'string' }, units_round1: { type: 'string' }, lobules: { type: 'string' }, sprouts: { type: 'string' }, fitted: { type: 'string' }, nearest: { type: 'string' } },
        required: ['quantity', 'slab_and_device', 'real', 'units_round1', 'lobules', 'sprouts', 'fitted', 'nearest'],
      },
    },
    what_still_separates_real_from_each_design: { type: 'array', items: { type: 'string' } },
    common_to_all_designs: { type: 'array', items: { type: 'string' }, description: 'what separates every design from real alike, and whether it lies in the trees, in the beds or in the instrument' },
    verdict: { type: 'string' },
  },
  required: ['report_path', 'table', 'what_still_separates_real_from_each_design', 'common_to_all_designs', 'verdict'],
}

const TILES_SCHEMA = {
  type: 'object',
  properties: {
    panel_a_dir: { type: 'string' },
    panel_b_dir: { type: 'string' },
    panel_c_dir: { type: 'string' },
    key_path: { type: 'string' },
    counts: { type: 'string' },
    how_made: { type: 'string' },
    trivial_differences_left: { type: 'array', items: { type: 'string' } },
    problems: { type: 'array', items: { type: 'string' } },
  },
  required: ['panel_a_dir', 'panel_b_dir', 'panel_c_dir', 'key_path', 'counts', 'how_made', 'trivial_differences_left', 'problems'],
}

const RATING_SCHEMA = {
  type: 'object',
  properties: {
    ratings_path: { type: 'string' },
    n_rated: { type: 'integer' },
    what_decided: { type: 'array', items: { type: 'string' } },
  },
  required: ['ratings_path', 'n_rated', 'what_decided'],
}

const SCORE_SCHEMA = {
  type: 'object',
  properties: {
    report_path: { type: 'string' },
    panel_a: { type: 'array', items: { type: 'object', properties: { source: { type: 'string' }, slab: { type: 'string' }, mean_p_real: { type: 'string' }, share_above_50: { type: 'string' }, anatomy: { type: 'string' }, instrument: { type: 'string' } }, required: ['source', 'slab', 'mean_p_real', 'share_above_50', 'anatomy', 'instrument'] } },
    panel_b: { type: 'array', items: { type: 'object', properties: { source: { type: 'string' }, mean_p_real: { type: 'string' }, share_above_50: { type: 'string' } }, required: ['source', 'mean_p_real', 'share_above_50'] } },
    panel_c: { type: 'array', items: { type: 'object', properties: { pair: { type: 'string' }, slab: { type: 'string' }, wins: { type: 'string' }, raters_agree: { type: 'string' } }, required: ['pair', 'slab', 'wins', 'raters_agree'] } },
    reasons: { type: 'array', items: { type: 'string' }, description: 'what the raters named, sorted into faults of the trees, of the beds and of the picture, with counts' },
    what_the_panels_support: { type: 'array', items: { type: 'string' } },
    what_they_do_not: { type: 'array', items: { type: 'string' } },
    tells_that_are_not_the_pattern: { type: 'array', items: { type: 'string' } },
  },
  required: ['report_path', 'panel_a', 'panel_b', 'panel_c', 'reasons', 'what_the_panels_support', 'what_they_do_not', 'tells_that_are_not_the_pattern'],
}

// ---------------------------------------------------------------- the pre-training test

const SETS_PROMPT = `${CONTEXT}

YOUR TASK: make training sets from each design for the main test.
Write under ${SETS_DIR}/. The pilot made such sets for the round 1 prototypes: ${P}/ (sets.md says how, code/ holds the scripts, among them label_rules.py with the label policies of the real sets, mended by an independent check: ${P}/check.md; ${P}/results.md section 10 and ${P}/verify.md say what went wrong with the sets and their labels). Reuse its code and its label rules; replace its two instruments by the renderer (${J}/render/README.md), used as it is.
1. Eyes and networks. For each of lobules, sprouts, fitted and round 1 "units" (${D}/units/proto): 24 new eyes (seeds 6301 to 6324, the same seeds for every design, even seeds mirrored as the pilot did), each built as a 3 mm field at the fovea with the design's prototype as its README says. Grow each eye once and share it between the designs where the prototypes allow. Delete a network when its pictures and labels are made.
2. Pictures. Each network as angiovue_3mm with four noise seeds, in both forms of the renderer ("loss" and "all"; the second form of a seed costs little): the superficial slab, the deep slab, and the slab of both. The slab of both is the picture for the OCTA-500 test, whose images are maximum projections of the whole inner retina (ILM to OPL); the pilot trained on superficial slabs for that test, and the harness warned of it.
3. Sets, in the layout the harness reads (${E}/protocol.md section 6: meta.json, images/, label folders by policy; names e<seed>_a<k>.png so that the last tenth of the names are whole eyes). Per design and form: a superficial set (labels all, large, thick, thin), an inner set (the slab of both as images; the labels the OCTA-500 test needs), a deep set (labels/thin). Names: ${TAG}_<design>_<form>_svc, _inner, _dvc. That is 24 sets of 96 pictures.
4. Label rules. The policies of the pilot (set on training parts only), unchanged, so that these sets can be held beside the pilot's: say for each where it comes from. Report the pixel fraction, the skeleton length and the stroke width of each label beside the real training part's.
5. A second rule for the large-vessel label, as sets of their own (same pictures, another labels/large): for units and sprouts, form "loss", the inner slab: ${TAG}_<design>_loss_inner_large2. The pilot's rule cuts at a lumen (19.8 um) that the picture does not show; whether that label or the pictures make the networks under-mark real OCTA-500 images is open. The second rule follows what the picture shows: a vessel is in the label where a grader who marks "large vessels" would mark it in this picture, drawn as the graders draw (their stroke). Define it from the renderer's noise-free pictures and labels (calibre_*, lumen_*, visible_*), set its one or two numbers on the OCTA-500 training part only (eyes 10301 to 10440: label fraction, skeleton length per area, stroke width, and how far down the tree the graders went, which you can measure as the share of labelled length by the apparent width of the vessel in the picture), try it on a handful of training-part images by eye beside the graders' labels (sheet under ${SETS_DIR}/sheets/; OCTA-500 is not restricted), and say what you set and on what.
6. Check each set with the harness's own check (evaluate_simulated.py --check-only) and check registration (the pilot's label_registration_check.py or the renderer's).
7. Pictures against real, by measurement, before anyone trains on them: with ${D}/judging_instrument/measure_code/measures.py compare the pictures of each slab and form with the real training pictures of the test they are for (OCTA-500 training part for the inner slab; ROSE-1 training folder, numbers only, for the superficial and the deep slab; Giarratano regions 1 to 21 for regions of the superficial slab): median grey, the grey histogram's ends, density by its fixed rule, skeleton length, and how vessels that look 15 to 30 um wide stand out from the bed. Say plainly where a slab and form is far from the real pictures it is meant to stand for.
Deliver ${SETS_DIR}/README.md with what a user of the sets must know, and a sheet with one picture of each slab and form per design beside its labels (no ROSE image).`

const transferPrompt = sets => `${CONTEXT}

YOUR TASK: the pre-training test of the round 2 designs, on the development parts.
Training sets were made from each design through one renderer: ${SETS_DIR}/ (README.md). What their maker reported: ${JSON.stringify(sets)}
The harness: ${E}/ (code/README.md; protocol.md sections 6, 9.3, 9.4 and 11; the bar on the development parts in results_dev.md). The command for one set:
  OCTA_EVAL_THREADS=1 OMP_NUM_THREADS=1 ${E}/venv/bin/python -I ${E}/code/evaluate_simulated.py --set /absolute/path/to/SET --tag NAME --nets unet --dev --seeds 0 --tests octa500_3m     (an inner set; --tests rose1_svc,giarratano,octa500_3m for a superficial set; --tests rose1_dvc for a deep set)
Rules: development mode only (no test part, no few-label run); one training process at a time, one thread, never beside another training; a tag names one set (use tags that begin with ${TAG}_); do not change the harness or the sets; a training takes four to six minutes. After any --dev run the harness's check_protocol.py fails until fill_protocol.py is run: run it at the end. The harness's threshold grid ends early for networks whose outputs are low: do not read a row at the end of the grid without saying so.
Write under ${TRANSFER_DIR}/.
THE QUESTIONS, in the order of their weight. Order the queue so that an early stop still answers the first ones.
 Q1. The slab. Does a network trained on the slab of both read real OCTA-500 images better than one trained on the superficial slab (the pilot's mismatch)? Same eyes, same label rule: the inner sets against the superficial sets, both scored on octa500_3m.
 Q2. The pattern. Do the four sources (lobules, sprouts, fitted, round 1 units) differ: inner sets on octa500_3m, superficial sets on rose1_svc and giarratano, form "loss"?
 Q3. The form. Every capillary against the stand-in loss: units and sprouts, the inner set on octa500_3m and the superficial set on rose1_svc and giarratano.
 Q4. The label. The second large-vessel rule against the pilot's: units and sprouts, the sets ..._loss_inner_large2 against ..._loss_inner on octa500_3m.
 Q5. The renderer. Round 1 units through this renderer against the same design through the pilot's two instruments (${P}/results.md, its records under ${E}/runs_dev/dev__sim__pilot_*): what did the renderer change?
 Q6. The deep slab: the four deep sets, form "loss", on rose1_dvc, one seed; the pilot's deep row was made by its ring rule and the threshold grid, so say what this row can and cannot be read as.
Two seeds (0 and 1) for everything of Q1 to Q4, since one training does not order sets; seed 0 first for all, then seed 1.
HOW TO READ A ROW. The verification of the pilot showed that a difference between two sets at each network's own threshold is mostly a difference of how much each network marks on real images. So report for every network, from histograms of its output over the pixels of each development image (the verifier's scripts ${P}/verify/v4_rescore.py and v6_effects.py do this from the saved weights; copy and adapt them): the Dice at its own threshold; the fraction it marks on its own validation pictures, the fraction its label marks there, and the fraction it marks on the real images beside what the graders mark; the Dice at the graders' mean fraction (one threshold for all images) and that threshold; the best single threshold. Compare sets at the graders' fraction first and at their own threshold second. Two trainings of one set are the yardstick for every difference; under a point (two against the null row) is nothing.
REPORT ${TRANSFER_DIR}/results.md and results.json: per test a table with every set beside the bar (best filter, null set, earlier simulator, the earlier simulator's pictures with stroke labels), then the six questions, each with its answer, its size, the spread between seeds beside it and whether the evidence carries it; then what the networks get wrong on real images, looked at for the best and the worst inner set (sheets under ${TRANSFER_DIR}/sheets/ may show OCTA-500 and Giarratano images, never ROSE). Say what was not run and why.`

const transferVerifyPrompt = (sets, runs) => `${CONTEXT}

YOUR TASK: verify the pre-training test of the round 2 designs before conclusions are drawn from it.
A colleague made training sets (${SETS_DIR}/README.md) and another ran the test: ${TRANSFER_DIR}/results.md, results.json, the log beside them, the records under ${E}/runs_dev/ with tags that begin with ${TAG}_. The runner's summary, for orientation only: ${JSON.stringify(runs)}
The set maker's summary: ${JSON.stringify(sets)}
Assume there are faults. Write your scripts under ${TRANSFER_DIR}/verify/ and your report to ${TRANSFER_DIR}/verify.md. The verification of the pilot (${P}/verify.md, scripts under ${P}/verify/) shows the kind of check that found faults before; write code of your own where a number matters.
1. Recompute every table of results.md from the run records and the saved weights with code of your own.
2. For every record: what was trained on (the fingerprint of the set as it is now), where the threshold came from, what was scored. Is any test image scored, any real label used in training a simulated-only network, any few-label run made, any ROSE-trained weight kept?
3. Train one run again from scratch (an inner set of your choice on octa500_3m, never beside another training) and compare per image.
4. The sets: do the labels lie on their pictures; is the second large-vessel rule set on the OCTA-500 training part only and on nothing of a test part; do the inner, superficial and deep pictures hold the slabs they say; are the eyes of the validation tenth whole eyes that the training nine tenths do not hold?
5. For each of the six questions: does the answer follow from the tables; is the difference larger than what two trainings of one set differ by, at the graders' fraction and at the networks' own thresholds; does it hold for both sources where two were run; what else differs between the two sets compared besides the thing in question (label fraction, picture brightness, the number of pictures)?
6. What does the report claim that the evidence does not carry?
Deliver a verdict and, for each question, one of: stands, stands in sign only, does not stand, not run.`

// ---------------------------------------------------------------- the renderer

const RENDERER_UPDATE_PROMPT = `${CONTEXT}

YOUR TASK: bring the renderer of this stage up to date.
A colleague built the one renderer through which every design is judged: ${J}/render/ (README.md, LOG.md from 11:31 on, tests, out/, sheets/; the colleague's summary: ${J}/part1_renderer.json).
What has changed since: ${args.renderer_update || ''}
Change the renderer accordingly and keep its earlier forms callable under their names ("all", "loss", mode "experiment"), so that results made with them can be made again pixel for pixel; a new form gets a new name. Every number you set is set on what the instrument alone decides, on development parts only, and never on anything a network under judgement decides (density, skeleton length, zone size); say for each number what it was set on. The renderer must not look at which design a network comes from.
Then show what the change did, by measurement with code that is not the renderer's own (${D}/judging_instrument/measure_code/measures.py and the measures of ${N}/octa/continuity/real/code): for each target named above the real value, the renderer before and after, on round 1 "units" (four eyes) and on one eye of each round 2 design; and by eye: one sheet per device with a real picture beside a render of each design's eye 6001 in the new form, both slabs (no ROSE image). Run the tests and the checks of trust again (the experiments' tables on round 1 networks in mode "experiment", registration of labels, cost). Bring README.md and the sheets up to date and write ${J}/render/update.md: what changed, on what evidence, what a caller has to change, what is still missed.`

const rendererCheckPrompt = update => `${CONTEXT}

YOUR TASK: check a renderer before a round of judging is spent on it.
Every round 2 design will be judged through ${J}/render/ (README.md, update.md, tests, out/, sheets/). It was built by one colleague and brought up to date by another, whose summary is, for orientation only: ${JSON.stringify(update)}
Nobody has read it independently yet. Assume it has faults. Write under ${J}/render_check/.
1. Run its tests; render one network twice in fresh processes and compare bytes; check that the earlier forms ("all", "loss", mode "experiment") still give their stored pictures.
2. Measure again, with code that is not the renderer's own (${D}/judging_instrument/measure_code/measures.py, ${N}/octa/continuity/real/code, or your own, tested on synthetic pictures whose answer you know), every target the update claims to meet: real pictures of the development parts beside renders in the new form. Say for each whether your number agrees with the claimed one.
3. Does anything treat the designs unequally: a number set on one design's networks that another design's networks answer differently, a rule that reads a column only some designs write, a loss or a display that depends on how full a network is?
4. Labels: registration of each label on its picture for each design and device; do "visible" and "traced" labels follow the picture in the new form?
5. Look. For each device put real pictures and renders of the new form side by side (your own sheets, no ROSE image) and say, most telling first, what still separates a render from a real picture by the instrument alone (floor, grain, line look, brightness, sharpness, artifacts), each with a number or a crop. Keep apart what the networks cause (the pattern of the beds, straight vessels toward the fovea).
6. Was anything set on a test part (Giarratano regions 31 to 55, the ROSE-1 test folder, OCTA-500) or on a quantity that belongs to the networks?
Deliver ${J}/render_check/report.md with a verdict: fit to judge the designs through, fit with the faults named, or not fit.`

// ---------------------------------------------------------------- measurements and panels

const RENDER_NOTE = `THE RENDERER
Every design is looked at through one renderer: ${J}/render/ (README.md first; update.md and ${J}/render_check/report.md, where they exist, say what it can and cannot be trusted with). Use the form named in the notes above for each device; where no form is named, use "loss" for angiovue_3mm and triton_3mm and "all" for plex_3mm. Use it as it is and do not tune it. Where you find it wrong, say so in your report and work around it in a copy.`

const MEASURE_PROMPT = `${CONTEXT}

${RENDER_NOTE}

YOUR TASK: matched measurements. Measure real pictures and rendered pictures of each design with one code and say, quantity by quantity, which design is nearest to real and what still separates each from real.
Write under ${J}/measure/. Render the eight eyes of each design (their networks/ folders) and of round 1 "units" (the same eight seeds; build missing networks with ${D}/units/proto) for triton_3mm, plex_3mm and angiovue_3mm, superficial and deep, in the form named for the device and in the form with every capillary. Real: OCTAGON healthy eyes (Triton), AROMA scans graded good (PLEX Elite), and for AngioVue the ROSE-1 training pictures (numbers only) and Giarratano regions 1 to 30.
1. The measures of ${D}/judging_instrument/measure_code/measures.py that depend on the network: skeleton length per area, vessel density by its fixed rule, median grey, the size and shape of the avascular zone in the picture, and their spread between eyes (real eyes differ; do simulated ones differ as much?).
2. What raters named, turned into numbers on real and rendered pictures alike. Code for several of these exists and was tested: ${N}/octa/continuity/real/code (closed cells against the cut, free ends, a tracer, pairs of acquisitions) and ${N}/octa/twigs/code (vessels that stand out and straight vessels aimed at the fovea, counted on circles about the fovea); use it where it does the job, test what you add on synthetic pictures whose answer you know, and put the tests beside the code. The quantities: the share of the dark ground that lies in closed cells, as a curve against the cut and not at one threshold, and the distribution of cell areas and shapes; free ends per mm2; the length and bending of a capillary piece between junctions; how strongly capillaries run toward the fovea near the zone; vessels that stand out from the bed and straight ones aimed at the fovea, per circle, by apparent width; a capillary-free margin along arterioles; in the deep slab the fans that converge on a venule (a measure of convergence or of star-shaped centres per mm2, how density varies over the field, and the haze between the vessels); the raggedness of the zone's border and whether a ring of loops bounds it; the look of a line (beading along a capillary, width, how often it breaks).
3. On two-valued drawings: Giarratano's tracings of regions 1 to 30 against the renderer's "every visible vessel" drawings of the same size cut from the simulated superficial slabs at matching distances from the fovea: vessel fraction, skeleton length, cell areas and shapes, piece lengths, junction angles, and the spread between regions.
4. For each quantity the real distribution (median, spread between eyes), each design's, and a plain statement: inside the real spread, near, or outside, and on which side. One table per device and slab. No sum over rows.
5. Sort what separates real from rendered by where it lies: in the trees that every design shares (the drawn vessels of the eye), in the beds (the pattern under judgement), or in the instrument. A row in which all four sources miss alike says nothing about a pattern: mark it so.
6. Look as well as measure: for each design the two things that would give it away first to a rater who knows real pictures, with a crop that shows it beside a real crop at the same scale (sheets under ${J}/measure/sheets/; no ROSE image).
Deliver ${J}/measure/report.md and report.json.`

const TILES_PROMPT = `${CONTEXT}

${RENDER_NOTE}

YOUR TASK: prepare three blind panels. You make the tiles and keep the key; you do not rate.
Write under ${J}/panel_work/, the tiles to ${J}/panel_a/, ${J}/panel_b/ and ${J}/panel_c/, and the key to ${J}/key/key.json (that directory holds nothing else; nothing in the panel directories may reveal the key, and nothing of ${J}/panel_work/ may lie inside a panel directory).
New eyes for every panel: seeds from 6201 up, grown with the pinned engine and built with the prototype of the design a tile is for (round 1 "units" from ${D}/units/proto as the control that should be recognised). In the first panels two simulated eyes were reused across tiles and the raters recognised the wide vessels. Real tiles: every one from a different person.
Panel A, single images (about 52): real 3 mm slabs at their native grids, superficial and deep, from OCTAGON healthy eyes (Triton) and AROMA scans graded good (PLEX Elite), five of each kind; simulated: for each of the four sources (lobules, sprouts, fitted, units of round 1) two superficial and two deep tiles per device, every tile an eye of its own that no other tile of panel A or B uses, with different noise seeds. manifest.json gives for each file only its name and whether it is a superficial or a deep slab.
Panel B, drawings (about 32): 12 of Giarratano's tracings from regions 1 to 30 (two-valued, 91 x 91 px) and, for each of the four sources, five drawings of "every visible vessel" from the renderer, cut at 91 x 91 px from AngioVue superficial slabs at distances from the fovea like those of the real regions, each from an eye of its own. One format for all: the same size, the same two grey values, the same stroke look (measure stroke width and vessel fraction per group and say what remains).
Panel C, pairs (about 88 pictures): each picture shows two tiles side by side at the same size, marked L and R. (i) Design against design, on the same eye: three eyes per device (Triton, PLEX Elite), each built with all four sources; for every pair of sources, each eye and each slab one picture with the two sources' renders of that eye and slab, same device, same noise seed (left and right by a fixed random draw): 72 pictures. The wide vessels of the two tiles are then the same and only the capillaries differ, which is what this stage has to judge. (ii) Twelve pictures that pair a real tile with a simulated one of the same device and slab (three per source), and four that pair two real tiles; eyes of their own.
For all panels: one image per file, no text but the marks L and R, no border, no file name that tells the source, one resampling method for real and simulated; where real exports carry marks (logos, scale bars), crop real and simulated alike. Measure per group what could separate the groups trivially (image size, bit depth, file size, mean grey, grey histogram ends, a border, JPEG traces) and equalise or report it. Shuffle with a fixed seed. Look at a sample of each panel before you deliver. No ROSE image anywhere.`

const raterA = i => `You are a rater in a blind panel on medical images. You have experience looking at optical coherence tomography angiography (OCTA) of the human retina.
The directory ${J}/panel_a/ holds en face OCTA images of the central 3 x 3 mm of the retina, one per file, and manifest.json, which says for each file whether it is a superficial or a deep slab. Some images are real exports of clinical instruments (two different instruments), some are simulated. You are not told how many of each. The directory ${J}/panel_b/ holds small two-valued drawings of the vessels of a 0.9 x 0.9 mm region of a superficial slab, one per file: some were traced by a person from a real image, some were drawn from a simulated eye.
Read nothing outside these two directories: no other file or folder may be opened, listed or searched, and do not look for a key.
Look at every image (open each file and view it). For each image of panel_a give: a score from 0 to 100 for how likely it is a real export; a score from 1 to 10 for how natural the vessels and capillaries look as anatomy; a score from 1 to 10 for how natural it looks as a picture from an instrument (noise, sharpness, artifacts); and in a few words what decided it. For each drawing of panel_b give a score from 0 to 100 for how likely it was traced from a real image, and in a few words what decided it. Judge each image on its own; do not assume any share of real images.
Write ${J}/ratings/rater_${i}.json: {"panel_a": [{"tile": file name, "p_real": 0-100, "anatomy": 1-10, "instrument": 1-10, "why": "..."}], "panel_b": [{"tile": file name, "p_real": 0-100, "why": "..."}]} for every file. Then list the things that, in your eyes, give simulated images away, most telling first, separately for superficial slabs, deep slabs and drawings, and say for each whether it lies in the large vessels, in the capillaries or in the picture (noise, sharpness, brightness).`

const raterC = i => `You are a rater in a blind panel on medical images. You have experience looking at optical coherence tomography angiography (OCTA) of the human retina.
The directory ${J}/panel_c/ holds pictures that each show two en face OCTA images of the central 3 x 3 mm of the retina side by side, marked L and R, and manifest.json, which says for each file whether the two are superficial or deep slabs. In each picture either image may be a real export of a clinical instrument or a simulated one; both may be simulated, and two simulated images of one picture may show the same large vessels with different capillaries.
Read nothing outside that directory: no other file or folder may be opened, listed or searched, and do not look for a key.
Look at every picture (open each file and view it). For each say which of the two images looks more like a real export of a clinical instrument, L or R, how sure you are from 50 (a coin toss) to 100, and in a few words what decided it; judge by the capillaries and their pattern before the noise. Where the large vessels of L and R are the same, judge the capillaries alone.
Write ${J}/ratings/rater_${i}.json: a list of {"pair": file name, "more_real": "L" or "R", "sure": 50-100, "why": "..."} for every file. Then list what decided most of your choices, most telling first, separately for superficial and deep slabs.`

const scorePrompt = (tiles, ratings) => `${CONTEXT}

YOUR TASK: score three blind panels and say what they support.
Tiles: ${J}/panel_a (single images), panel_b (drawings), panel_c (pairs); the key: ${J}/key/key.json; ratings: ${J}/ratings/ (raters 1 to 3: single images and drawings; raters 4 to 6: pairs). What the tile maker and the raters returned: ${JSON.stringify({ tiles, ratings })}
Write your code under ${J}/panel_score/ and the report to ${J}/panel.md.
1. Panel A by source, slab, device and rater: mean probability of being real, share above 50, anatomy and instrument scores. Panel B by source. Panel C: wins and losses between every two sources per slab and device, with the raters' sureness, whether the three raters agree, and whether the same eye gives the same order on both devices; the real-against-simulated pairs and the real-against-real pairs as the check that the raters can tell at all.
2. The reasons, sorted into faults of the large vessels (which every source shares), faults of the capillaries (the pattern under judgement) and faults of the picture (the renderer), with counts per source.
3. Look for a tell of the tiles that is not the pattern and favours one source: image format, file size, brightness, the place of a tile in a pair (does L win more often than R?), a source whose tiles the key lets you tell by a trivial statistic. Measure it.
4. Compare with the panels of round 1 (${D}/judging/panel.md, ${D}/judging_instrument/panel.md) only where the comparison is fair, and say where it is not (another renderer, other eyes).
5. Say what the panels support and what they do not. Three AI vision models per panel are weak evidence; an order between two sources that rests on one rater, one eye or one device is not an order.`

// ---------------------------------------------------------------- modes

if (MODE === 'transfer') {
  phase('Sets')
  const sets = await agent(SETS_PROMPT, { label: 'sets:make', phase: 'Sets', schema: SETS_SCHEMA })
  phase('Transfer')
  const runs = await agent(transferPrompt(sets) + (args.resume_runs ? '\n\n' + args.resume_runs : ''), { label: 'transfer:runs', phase: 'Transfer', schema: TRANSFER_SCHEMA })
  const verified = await agent(transferVerifyPrompt(sets, runs) + (args.resume_verify ? '\n\n' + args.resume_verify : ''), { label: 'transfer:verify', phase: 'Transfer', schema: VERIFY_SCHEMA })
  return { sets, runs, verified }
}

if (MODE === 'renderer') {
  phase('Renderer')
  const update = await agent(RENDERER_UPDATE_PROMPT, { label: 'tool:renderer-update', phase: 'Renderer', schema: RENDERER_SCHEMA })
  const check = await agent(rendererCheckPrompt(update), { label: 'tool:renderer-check', phase: 'Renderer', schema: RENDERER_CHECK_SCHEMA })
  return { update, check }
}

if (MODE === 'panels') {
  phase('Judge')
  const parts = await parallel([
    () => agent(TILES_PROMPT, { label: 'panel:tiles', phase: 'Judge', schema: TILES_SCHEMA }).then(tiles => {
      phase('Panel')
      return parallel([
        ...[1, 2, 3].map(i => () => agent(raterA(i), { label: 'panel:rater' + i, phase: 'Panel', schema: RATING_SCHEMA })),
        ...[4, 5, 6].map(i => () => agent(raterC(i), { label: 'panel:rater' + i, phase: 'Panel', schema: RATING_SCHEMA })),
      ]).then(ratings => agent(scorePrompt(tiles, ratings), { label: 'panel:score', phase: 'Panel', schema: SCORE_SCHEMA }).then(score => ({ tiles, ratings, score })))
    }),
    () => agent(MEASURE_PROMPT, { label: 'judge:measure', phase: 'Judge', schema: MEASURE_SCHEMA }),
  ])
  return { panel: parts[0], measure: parts[1] }
}

return { error: 'args.only must be transfer, renderer or panels' }
