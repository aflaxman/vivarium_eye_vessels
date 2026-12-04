export const meta = {
  name: 'instrument-forms-on-real-layouts',
  description: 'Decide the open forms and numbers of the OCTA instrument model on pictures of real layouts: a tool that renders a traced real layout through candidate forms, a joint fit per device, an independent check, and what a real superficial slab holds',
  phases: [
    { title: 'Tool', detail: 'layouts of real pictures, the chain with candidate forms, statistics, planted tests of what the statistics can tell apart' },
    { title: 'Fit', detail: 'joint fit of each candidate form per device on the fit parts; choice on the parts held out' },
    { title: 'Check', detail: 'an independent check of the choice, and what a real superficial slab holds' },
  ],
}

const N = args.scratch
const O = N + '/octa/forms'
const D = N + '/octa/design'
const RV = N + '/octa/round2/judging/render'
const CM = N + '/octa/continuity'
const RAW = N + '/octa/rawlaw'
const NOTES = args.notes ? '\nNOTES FROM THE COORDINATOR AT LAUNCH (newer than everything above; where they differ, the notes hold)\n' + args.notes + '\n' : ''

const CONTEXT = `You work on a research code base that simulates OCT angiography (OCTA) pictures of the healthy human macula from simulated vessel networks, to pre-train image-analysis networks. Its instrument model turns a network of lumens into a picture. Several forms and numbers of that model are open, and so far every attempt to fit them used the project's own simulated networks, whose content is itself in doubt (they hold more thin drawn vessels and more nerve-fibre capillaries than a real slab). This experiment takes the networks out of the question: it renders REAL layouts (vessels as a person or a tested tracer drew them on a real picture) through the instrument and holds each rendering against the real picture the layout was drawn on.

WHAT IS KNOWN AND WHAT IS OPEN (read ${D}/NOTE_instrument_amendment_1905.md first: one page; then what it cites)
- The instrument specification: ${D}/instrument_spec.md. Section 0 lists the decisions: D1 depth cells of 5 um; D3 the overlap law s = m / (B (1 - o) + o) with the overlap constant B per device (published: 0.32 AngioVue at 3 mm, 0.50 Triton, 0.55 PLEX Elite); D4 speckle per cell and A-scan, multiplying the flow signal before the maximum over the cells of a slab, log-normal; D5 beam 8.6 um FWHM; D8 the tail under a vessel (tail_weight 0.61, own speckle); D17 a lumen has one look and one more per 5 um of its height, and an A-scan sees the first looks_max = 8 looks. Section 3 is the chain; section 4 the presets.
- An experiment on why real beds look open (${CM}/model/model_answer.md, section 7; reference chain ${CM}/model/code/chainm.py with LookLaw and project_law) proposed I1 (a lumen has max(1, h / 5 um) looks) and I2 (one look is the mean of P Weibull variates at a CV c). Its verification: ${CM}/verify/verify_answer.md.
- An experiment on a raw complex OCT volume and its independent check (${RAW}/raw_answer.md, ${RAW}/verify/raw_verify.md) settled: the LAW of one look is I2's (three derivations), with a CV that belongs to the estimator (one pair with a split spectrum 0.37 to 0.77 by the bands the split is worth; a ratio with four repeats 0.25 to 0.39; a complex difference with four repeats 0.41 to 0.46); a look of a split-spectrum device is correlated along depth over about 19 um (4 um without a split); the tail under a vessel has its own grain and a weight that rises with calibre (0.47, 0.48, 0.61, 0.71 over the whole vessel at 19, 29, 37.5, 47 um); there is no limit of eight looks in the light: under a vessel of 19 um and more the estimate stays at the lumen's level down the slab, so the number of independent draws a wide vessel gives a projection is set by the depth of the slab under its top and by the band.
- OPEN, and yours to decide on pictures: (1) the count of looks of a thin lumen, D17 or I1, or a form that follows the light (the stretch over which a lumen's signal stands, which is its height widened by the axial response of the band, over a length per look that is the band's; and for a wide vessel the looks along lumen and tail down to the lower border of the slab); (2) the numbers that can only be fitted TOGETHER: speckle_cv, looks_max, overlap_b, speckle_depth_um (with the Weibull law at 0.60 and 8 looks the plateau gain is 1.96 where the specification has 1.74; with 11 um of correlation along depth 1.72; with 18 um 1.56; capillary over plateau 0.71 to 0.79 with D17's looks and 0.58 to 0.62 with I1's); (3) the tail's weight by calibre; (4) what makes the floor between capillaries (the renderer update's scale_per_um: by the raw data a mask on weak signal or a black point makes it, static tissue alone does not).
- A renderer that the project's judging uses and its update of today: ${RV}/ (octa_render.py is version 1; ${RV}/update/ holds version 2 with the forms "vl" (I1 + I2) and "vlb" (with red-cell trains), README_final.md and update_final.md if they exist when you read this, LOG.md in ${RV}; its fits of the overlap constant and the CV on PROBE networks are in ${RV}/update/out/fit_core_*.json: AngioVue CV 0.60 with the constant falling from 0.32 toward 0.14, Triton 0.41 or more with 0.40, PLEX Elite 0.30 at best; on every device the grain of wide vessels and the beading of capillaries asked for different CVs: real capillaries bead 2.55 times the grain of wide vessels on Triton and the model's 1.9 to 2.1 times, AngioVue 1.78 against 1.58).
- The strongest single test of the instrument so far was a real layout through the chain: ${CM}/model/code/build_tracing_net.py and run_tracing.py (experiment (17) of model_answer.md: Giarratano's hand tracings of the development regions as networks of one depth, rendered pixel on pixel over the real region). Start from it.

REAL LAYOUTS AND THEIR PICTURES (the lists of ${CM}/real/code/pictures.py say where the files are and assert the allowed parts)
- AngioVue, hand layouts: Giarratano et al., 55 regions of 91 x 91 px with hand tracings (${N}/octa/data/giarratano_edinburgh). Regions 1 to 21 are for fitting, 22 to 30 for checking; regions 31 to 55 are a test part of the project's main test and are NEVER opened (${N}/octa/eval/splits.json).
- AngioVue, hand layouts with wide vessels: ROSE-1, TRAINING FOLDER ONLY (30 scans; superficial labels with thick vessels marked by area and thin ones by centre line, deep labels by centre line; ${N}/octa/restricted/rose). Decide before any fit, by the sorted scan number, which 20 are for fitting and which 10 for checking. The test folder is never opened.
- Triton: OCTAGON healthy eyes (${N}/octa/data/octagon; superficial and deep slab). PLEX Elite: AROMA scans graded Good (${N}/octa/data/aroma; pictures.aroma_pairs). Neither has tracings: their layouts come from the tested tracer (${CM}/real/code/tracer.py: against the hand tracings of regions 1 to 30 precision 0.944 and recall 0.864 at one pixel). Split each by eye, two thirds for fitting.
- Measures that were tested on planted answers and are the same code for real and rendered pictures: ${CM}/real/code/cont_measures.py and run_measure.py (length of line against the cut, closed share at equal length, free ends, runs and gaps, beading along a line, links, alignment, floor), the measuring judge's ${D}/judging_instrument/measure_code/measures.py (ridges over V, grain of wide vessels, widths; V is the plateau of wide vessels), real reference values ${RV}/out/real_reference.json (ROSE-1: training folders only; a file of the judge that holds all 39 scans must be filtered to "train_").

RULES
- ROSE-1 is released for academic research only and under the project's data-use rules: measurement and calibration are allowed; NO ROSE image or label, whole or in part, may appear in any sheet, figure or file outside ${N}/octa/restricted/; numbers measured on it may be reported. Anything you derive from ROSE that is an image or a per-pixel array is written under ${N}/octa/restricted/forms/ only. Sheets for people may show Giarratano development regions, OCTAGON and AROMA pictures.
- No number may be fitted on, or chosen by looking at, a test part: Giarratano 31 to 55, the ROSE-1 test folder, OCTA-500 (do not open OCTA-500 at all).
- Your folder is ${O}/ (code/, out/, sheets/, log.md). Keep a running log: for every experiment the question, the run, the result in numbers, your reading; stamp entries with the clock (date -u +%H:%M). If you are restarted, read log.md and go on from it.
- The machine has four processors and is shared with six other experiments, one of which (a queue of network trainings) has priority. One computation at a time, always with nice -n 15, one thread (OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1), under 3 GB; never start anything that loads PyTorch. Python: PYTHONPATH=${N}/wt/engine_pin/src:${D}/kit /opt/vev/bin/python. Write at most 1.5 GB and delete intermediates you no longer need.
- A measure or a fit is worth nothing until it has returned a planted answer. Before you believe a fitted form or number, render layouts with KNOWN forms and numbers, fit them blind with the same code, and show what comes back: which numbers the statistics can tell apart and which they cannot (D17 against I1 at a refitted overlap constant is the case that matters most).
- A layout is not the truth: a hand does not draw every capillary, the tracer misses dim ones (recall 0.86), and nobody knows the lumen of a traced line. Say what you assumed (the lumen of a traced capillary, the depth of a line, what a stroke's width says of its lumen), vary each assumption, and report what depends on it.
- Look for ${O}/NOTE_FROM_THE_COORDINATOR_<time>.md when you start, before every fit, and before you write your answer.
- Plain words. Say what you did not do. A reading you could not test is a hypothesis; call it one. No composite score: every statistic stands by itself.
${NOTES}`

phase('Tool')
const tool = await agent(
  `${CONTEXT}

YOUR TASK (stage 1 of 3): build the tool and show what it can tell apart. About two and a half hours.
1. The chain with exchangeable forms. One function that renders a layout (centre lines with a lumen each, at one depth or a depth per line, in a slab of given thickness) as a superficial-slab picture of a device preset, with these choices as arguments: the law of a look (log-normal of D4, or the mean of P Weibull variates of I2) and its CV; the count of looks of a lumen (D17; I1; and a form "light" as described under OPEN, whose two lengths, the axial response and the length per look, are arguments); looks_max (a number, or none for the form that follows the tail down the slab); the overlap constant; the correlation of looks along depth (speckle_depth_um); the tail's weight (one number, or a function of calibre). Build it on the reference chain (chainm.py) or on the renderer (version 2), whichever you can make exact, and prove the build: with D4 and D17 it must give version 1's form "all" on a network, and with I1 and I2 the form "vl", pixel for pixel or to a stated tolerance.
2. Layouts. (a) Hand layouts of Giarratano's regions 1 to 30 with their own pictures (start from build_tracing_net.py; say how a stroke's width becomes a lumen and how the lumen of a capillary is drawn). (b) Hand layouts of the 30 ROSE-1 training scans, superficial and deep, with their pictures (under ${N}/octa/restricted/forms/). (c) Self-layouts by the tracer for the same AngioVue pictures, so that the two kinds of layout can be held against each other where both exist; and for OCTAGON and AROMA Good. Record the fit and check parts in out/splits.json BEFORE any fit.
3. Statistics, one code for the real picture and for the rendering of its layout, at equal length of visible line wherever a statistic depends on the display: beading along a line and its correlation at one pixel, brightness of capillary ridges over the plateau of wide vessels (where the picture has wide vessels) and over the picture's own white, the dimmest tenth of ridges, grain of wide vessels, width of ridges and of wide vessels, runs and gaps, free ends per mm, closed share, the floor between lines (level and grain). Use the tested code named above; test what you add.
4. What can be told apart. Render the fit layouts with planted forms and numbers (at least: D17 and I1, each with the overlap constant that gives the same mean brightness of a capillary; CV 0.45 and 0.60; looks_max 6 and 8; speckle_depth_um 0, 11 and 18; the tail by one number and by calibre) and show, statistic by statistic, the difference between planted cases against the spread between acquisitions and between regions. State which choices these pictures can decide, which only together, and which not at all; and how much a wrong assumption about the lumen of a traced capillary (one micrometre either way) or about missing capillaries (a tenth of the lines removed at random, or the dimmest tenth) moves each statistic.
5. A first look, no fit: the three candidate forms at their start values beside the real pictures, AngioVue and Triton, as a table and as one sheet (Giarratano regions and OCTAGON only).
DELIVER ${O}/: code/ with a README line per script and the tests, out/, sheets/, log.md, and tool_answer.md (not named report.md): how to call the tool, the proof of the build, the layouts and their assumptions, the table of what can be told apart, the first look, what is not done. Return the same in short.`,
  {
    label: 'forms:tool', phase: 'Tool',
    schema: {
      type: 'object',
      properties: {
        summary: { type: 'string' },
        how_to_call: { type: 'string' },
        proof_of_the_build: { type: 'string' },
        layouts: { type: 'array', items: { type: 'object', properties: { set: { type: 'string' }, device: { type: 'string' }, kind: { type: 'string' }, fit_part: { type: 'string' }, check_part: { type: 'string' }, assumptions: { type: 'string' } }, required: ['set', 'device', 'kind', 'fit_part', 'check_part', 'assumptions'] } },
        can_tell_apart: { type: 'array', items: { type: 'object', properties: { choice: { type: 'string' }, by_which_statistics: { type: 'string' }, verdict: { type: 'string', description: 'decidable alone, only together with ..., or not decidable on these pictures' } }, required: ['choice', 'by_which_statistics', 'verdict'] } },
        first_look: { type: 'string' },
        files: { type: 'array', items: { type: 'string' } },
        not_done: { type: 'array', items: { type: 'string' } },
      },
      required: ['summary', 'how_to_call', 'proof_of_the_build', 'layouts', 'can_tell_apart', 'first_look', 'files', 'not_done'],
    },
  })

phase('Fit')
const fit = await agent(
  `${CONTEXT}

YOUR TASK (stage 2 of 3): fit the candidate forms and choose. About three hours.
A colleague built the tool: ${O}/ (tool_answer.md, code/, out/, log.md). The colleague's summary, to be checked as you use it and not trusted: ${JSON.stringify(tool)}
Work in ${O}/fit/ (code/, out/, sheets/, log.md); you may call the colleague's code and must not change it (copy what you need to change, and say why).
1. Before anything else, run the colleague's tests and two planted cases of your own through the fit you are going to use: a fit that does not return what was planted is not used.
2. Per device and per candidate form (D17 with I2; I1 with I2; the form that follows the light with I2; and D17 with the log-normal law as the specification stands, for reference), fit the free numbers TOGETHER on the fit parts only: speckle_cv (within the range the raw data give the device's estimator, and say when the fit wants to leave it), looks_max where the form has one, overlap_b, speckle_depth_um, the tail's weight where the layouts have wide vessels (ROSE-1 training, OCTAGON, AROMA), P. State the cost before you fit (each statistic's miss in SDs between real pictures; no weights chosen after the fact) and keep statistics out of the cost that you want to test with.
3. Choose between the forms on the check parts, by statistics that were not in the cost, and say plainly if the pictures do not decide (stage 1's table says what they can decide). Give every fitted number with an interval (bootstrap over regions or scans) and with what it depends on (the lumen assumed for a traced capillary, the kind of layout). Hold the result against: the published overlap constants; the raw-data ranges of the CV; the renderer update's fit on probe networks (fit_core_*.json); and, for the AngioVue, hand layouts against self-layouts: only if the two agree there may the self-layout fit of Triton and PLEX Elite be believed, and by how much it is biased is to be said.
4. The floor between the lines, last: with the chosen form, what the real floor needs in the ring between capillaries of a real layout (level and grain against the thickness of the slab), and whether the model's own black point or a mask on weak signal makes the growth of grain that the renderer update put into scale_per_um.
5. Write the result as it would enter the specification: per device and export the form and its numbers with intervals, each marked as fitted on which data; what is still open; what a preset must not claim.
DELIVER ${O}/fit/fit_answer.md (not named report.md) with the tables, and out/presets_fitted.json. Return the same in short.`,
  {
    label: 'forms:fit', phase: 'Fit',
    schema: {
      type: 'object',
      properties: {
        summary: { type: 'string' },
        per_device: { type: 'array', items: { type: 'object', properties: { device: { type: 'string' }, layouts_used: { type: 'string' }, chosen_form: { type: 'string' }, decided_by: { type: 'string' }, numbers: { type: 'string', description: 'each fitted number with its interval' }, against_published_and_raw: { type: 'string' }, misses_left: { type: 'string' } }, required: ['device', 'layouts_used', 'chosen_form', 'decided_by', 'numbers', 'against_published_and_raw', 'misses_left'] } },
        hand_against_self_layout: { type: 'string' },
        floor: { type: 'string' },
        for_the_specification: { type: 'array', items: { type: 'string' } },
        open: { type: 'array', items: { type: 'string' } },
        files: { type: 'array', items: { type: 'string' } },
        not_done: { type: 'array', items: { type: 'string' } },
      },
      required: ['summary', 'per_device', 'hand_against_self_layout', 'floor', 'for_the_specification', 'open', 'files', 'not_done'],
    },
  })

phase('Check')
const checks = await parallel([
  () => agent(
    `${CONTEXT}

YOUR TASK (stage 3 of 3, the check): verify, independently, the choice of forms and the fitted numbers. About ninety minutes.
Two colleagues did the work: the tool in ${O}/ (tool_answer.md) and the fit in ${O}/fit/ (fit_answer.md, out/presets_fitted.json). Their summaries, for orientation only and not to be trusted: tool: ${JSON.stringify(tool)} fit: ${JSON.stringify(fit)}
Work in ${O}/verify/ (code/, out/, log.md); do not change their files.
1. With code of your own that imports nothing of theirs: for one device with hand layouts (AngioVue) and one without (Triton), compute three of the statistics the choice rests on, on the real pictures of the CHECK parts and on renderings made with their tool at their fitted numbers, and say whether the choice of form comes out again. Your code has to return a planted answer first.
2. Try to refute. (a) Does the choice survive another lumen for traced capillaries (one micrometre either way), another depth for the lines, a tenth of the lines removed? (b) Is the self-layout circular: lines found by the tracer are the bright ones; render a hand layout, trace the rendering, fit on that self-layout, and see whether the hand layout's numbers come back. (c) Do the fitted numbers lie where the raw data and the published constants allow, and where they do not, is the reason given? (d) Was any statistic of the cost also used to choose? Was a check part looked at before the fit (file times, the log)? (e) Does the chosen form make pictures of a NETWORK better or worse than the forms before it, at equal length of line: round 3's refined networks (${N}/octa/round3/combined/networks, eyes 6001 to 6004) through version 1's form "all", version 2's "vl" and the chosen form with its numbers, against the real reference values; say what moves and whether anything that fitted before is spoiled. (f) PLEX Elite: is what is said of it carried by more than one eye?
3. Say for each line of "for the specification": stands, stands with a narrower wording (give it), or does not stand, each with the evidence.
DELIVER ${O}/verify/verify_answer.md: the verdict in brief, what stands, what does not, a table of faults (severity A the conclusion does not follow, B wrong number, C weak evidence, D minor; evidence; remedy), what has to be done before the specification is changed, and the limits of your own check. Return the same in short.`,
    {
      label: 'forms:verify', phase: 'Check',
      schema: {
        type: 'object',
        properties: {
          summary: { type: 'string' },
          stands: { type: 'array', items: { type: 'string' } },
          does_not_stand: { type: 'array', items: { type: 'string' } },
          faults: { type: 'array', items: { type: 'object', properties: { severity: { type: 'string' }, fault: { type: 'string' }, evidence: { type: 'string' }, remedy: { type: 'string' } }, required: ['severity', 'fault', 'evidence', 'remedy'] } },
          before_the_specification_changes: { type: 'array', items: { type: 'string' } },
          limits: { type: 'array', items: { type: 'string' } },
        },
        required: ['summary', 'stands', 'does_not_stand', 'faults', 'before_the_specification_changes', 'limits'],
      },
    }),
  () => agent(
    `${CONTEXT}

YOUR TASK (stage 3 of 3, beside the check): find out what a real superficial slab holds. About ninety minutes.
The question behind it: the project's capillary pattern puts 33 to 40 mm of capillary per mm2 into the superficial slab near the fovea (plus 9 of nerve-fibre capillaries and 8 of drawn vessels), and hand tracings of real AngioVue regions hold 24 to 25 mm/mm2 of centre line. Is the pattern too dense, is the hand too sparse, or is the slab another slab? Nobody has measured it; one earlier probe at 10 mm/mm2 said only that that is too little.
Two colleagues built a tool that renders a real layout through the instrument and fitted the instrument on real layouts: ${O}/ (tool_answer.md) and ${O}/fit/ (fit_answer.md, out/presets_fitted.json). Summaries, not to be trusted: tool: ${JSON.stringify(tool)} fit: ${JSON.stringify(fit)}
Work in ${O}/content/ (code/, out/, sheets/, log.md).
1. The curve of visible line against the cut (mm/mm2 of centre line whose brightness is at least c times the picture's white, for c from 0.2 to 0.7), for: the real Giarratano development regions; their hand layouts rendered with the fitted instrument; the same layouts with lines added at random places and directions at capillary lumen (a tenth, a quarter, a half more length), to find how much line a real region could hold beyond what the hand drew before its curve leaves the real one; and with lines removed.
2. The same curve for networks: round 3's refined pattern (${N}/octa/round3/combined/networks, eyes 6001 to 6004, the regions beside the zone that correspond to where Giarratano's regions lie: say how you placed them), as it is, without its nerve-fibre bed, and with the superficial bed thinned to 30, 25 and 20 mm/mm2 by taking out whole vessels between junctions so that no blind end is left (say how); all through the same fitted instrument.
3. What the tracer finds on real pictures and on the renderings (recall of the hand layout; length found), so that "what a hand draws" and "what is there" can be told apart as far as they can.
4. The answer: the range of length per area of a real superficial slab near the fovea that these pictures allow, how sure that is, what it depends on (the instrument's numbers, the slab's borders, the lumen of a capillary), and what the capillary specification's target for the superficial slab should say. If the pictures do not decide, say what would.
DELIVER ${O}/content/content_answer.md with the curves as one chart (Giarratano regions may be shown; no ROSE image) and the table. Return the same in short.`,
    {
      label: 'forms:content', phase: 'Check',
      schema: {
        type: 'object',
        properties: {
          summary: { type: 'string' },
          real_slab_holds: { type: 'string', description: 'the range of length per area the pictures allow, with what it depends on' },
          hand_against_truth: { type: 'string' },
          networks: { type: 'array', items: { type: 'object', properties: { case: { type: 'string' }, length_mm_per_mm2: { type: 'string' }, against_real_curve: { type: 'string' } }, required: ['case', 'length_mm_per_mm2', 'against_real_curve'] } },
          for_the_capillary_specification: { type: 'string' },
          files: { type: 'array', items: { type: 'string' } },
          not_done: { type: 'array', items: { type: 'string' } },
        },
        required: ['summary', 'real_slab_holds', 'hand_against_truth', 'networks', 'for_the_capillary_specification', 'files', 'not_done'],
      },
    }),
])

return { tool, fit, verify: checks[0], content: checks[1] }
