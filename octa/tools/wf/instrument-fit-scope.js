export const meta = {
  name: 'instrument-fit-scope',
  description: 'Scope package 9 of the OCTA instrument (the fit of the device presets and the calibration of the labels) on the merged package before anything is built or fitted: one reader holds the specification against the tree, one inventories the real pictures and the earlier fits by part, then an adversary says what would make such a fit wrong or worthless. Read only: nothing is rendered, no real picture is opened, no tree is changed.',
  phases: [
    { title: 'Read', detail: 'two readers side by side: the specification against the merged tree; the real sets, their parts and the earlier fits' },
    { title: 'Attack', detail: 'one adversary on both results and the specification: threats, rulings needed, verdict' },
  ],
}

const N = '/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad'
const REPO = '/home/user/vivarium_eye_vessels'
const SPEC = N + '/octa/design/instrument_v3/instrument_spec_v3.md'
const OUT = N + '/octa/fit9/scope'
const RESTRICTED = N + '/octa/restricted/fit9'

const COMMON = `CONTEXT
A Python package simulates the vessels of the human retina and, since this week, an OCT angiography (OCTA) instrument on top of them: ${REPO} (the development branch, commit c761c9f; its file CLAUDE.md describes every module, and you were given it). The instrument (src/vivarium_eye_vessels/octa/) is whole as a chain, but NOTHING IN IT IS FITTED: every number of its six device presets is published, derived, assumed or a start value, and no rule of a label is calibrated. The specification of the instrument, version 3, is ${SPEC} (5,970 lines; sections by line: 3.14 cost 2089, 3.15 forms 2155, 4 presets 2207 to 2637 with 4.3 'On which pictures a number is fitted, and how the fit is run' from 2295 and 4.4 'Restricted pictures' from 2559, 6 labels 2786 to 3353, 8 targets 3696 to 4182, 9 tests 4183 to 4622, 10 work packages 4623 to 5667 with package 9 at 5556 and 11b at 5632, 11 risks and questions 5668, 12 what the instrument requires of the network 5882). Its work package 9 is 'Fit of the presets, calibration of the labels', and it has not been started. The owner of the project wants simulated healthy eyes that are realistic enough to pre-train machine-learning methods, with weight on three-dimensional tasks; the fit is what stands between the pictures and any claim about how real they are. Before anybody builds or fits, the coordinator wants this package SCOPED on the tree as it is today. That is this run. It is READ ONLY.

WHAT HAS CHANGED SINCE THE SPECIFICATION WAS WRITTEN (5 December), which the specification could not know:
(1) The capillary model is in the package and merged with the instrument. The command octa_dataset grows its eyes (plexus.run, network.vessel_network, wiring.eye_plan, capillaries.network) and scans them WITHOUT A SOLVED FLOW: the flow solve of the capillary model is a diagnostic of a build and not the blood of an eye, no picture is made with its speeds, and the command refuses --flow for eyes that it grows (CLAUDE.md, 'Capillary Bed Rules'). So every vessel of a grown eye is rendered with its full signal. The specification's package 9 waited for networks 'with the solve of flow'.
(2) Three presets (angiovue_3mm, triton_3mm, triton_6mm) carry a notice of their own, because numbers of theirs rest on two public data sets with non-commercial terms (CLAUDE.md, 'Data Use Rules', last rule). Their numbers live in src/vivarium_eye_vessels/octa/presets_noncommercial.py and a second time in tests/octa_presets_noncommercial.py, and nowhere else: no other file of the repository writes out a value of one of the three as that preset's. A fit of one of them changes numbers there.
(3) A network draws the arterioles and venules of its eye by one of two rules ('stems' 1 is the default); the exchange format has twelve roles; dataset.scene_of(eye, field, preset, seed, networks, flow, fixation, params) gives a scene in memory.
(4) A register of every seed of the project exists (${N}/three_d/seeds/register.json with seeds_register.md beside it). The seeds 9000 to 9023 are reserved for the fit and the calibration of the instrument and are not entered as used; a text that fixes seeds enters them on the day it is fixed.
(5) A first three-dimensional experiment ran on a frozen copy of the instrument with depth physics of its own; it decided nothing, and its folders are closed to you (below). Two forms of a preset that matter for a volume, speckle_depth_um and tail_by_calibre_um, are 0 in every preset, and a form is switched only by a fit.

HARD RULES
- READ ONLY. You change no file of ${REPO} and of no git worktree, run no git command that writes, install nothing, and RENDER NOTHING: no scene is built, no scan is taken, no eye is grown, no test suite is run. You may run short Python that imports the package to read constants and docstrings (PYTHONPATH=${REPO}/src /opt/vev/bin/python -I -B; the package installed in /opt/vev is an old state: always set PYTHONPATH). Times of rendering are read from records that exist: ${N}/deck_brief/pics/merged/ds_2001/times (the seconds of every step of four scans of one grown eye with plex_3mm and plex_6mm) and ${N}/merge_truth/contact.json.
- NO REAL PICTURE AND NO LABEL OF A REAL PICTURE IS OPENED IN THIS RUN, of any set and any part: you work from file names, inventories, split files, row files of numbers and code. The real sets lie under ${N}/octa/data (public sets, each in a folder; inventory.md, inventory_checked.md, sources.json at its top) and under ${N}/octa/restricted (everything of ROSE and what was derived from it).
- TEST PARTS STAY UNSEEN, also as numbers: the test folder of ROSE-1 (9 scans), the Edinburgh regions 31 to 55 (Giarratano et al. 2020) and the OCTA-500 3 mm eyes 10451 to 10500. ${N}/octa/eval/splits.json and ${N}/octa/eval/protocol.md define the parts and may be read; NOTHING ELSE under ${N}/octa/eval is opened (its folders of runs and its result files hold scores on test parts) and nothing there is run.
- CLOSED TO YOU, never opened or listed inside: ${N}/octa/round3, ${N}/three_d/exp1 and exp1_kept and exp1_moved_out, ${N}/three_d/depth_forms, ${N}/three_d/exp2, ${N}/three_d/exp2_options, and every folder named sealed, cache, cache_few, answers_own or test_answers_own. A command that walks folders leaves them out by name.
- ROSE AND ROSE-O are held 'for academic research use only'. A number of a single ROSE picture, or anything else derived from one picture or label of it, is written only under ${RESTRICTED} (make it if you need it; it is never published); what you write elsewhere and what you return holds of ROSE only counts, file names as the specification already gives them, and statistics over a part with the citation (Ma et al. 2021, doi:10.5281/zenodo.12775880).
- NUMBERS UNDER THE NOTICE: in what you write and return, do not write out a value of angiovue_3mm, triton_3mm or triton_6mm as that preset's; name the field and say where it stands.
- The machine is shared with three long jobs (4 processors): one short process of your own at a time, at nice 15; nothing that takes more than two minutes of processor time.
- A hard limit, not to be worked past: if a built-in safeguard of the service stops or refuses something, do not try another way round it; say in your result what was refused.
- Write only under ${OUT} (make it) and ${RESTRICTED}. The file tool may refuse a file that is named like a report or a summary: your findings go back in your result, whole, and a script of yours saves the same as JSON to the result file named in your task. Every time that you write into a file is read from the clock by the command that writes it. Plain words; the person the project belongs to is 'the owner', who decides is 'the coordinator'.`

const DECISION = { type: 'object', properties: { question: { type: 'string' }, why_it_matters: { type: 'string' }, options: { type: 'array', items: { type: 'string' } }, recommendation: { type: 'string' } }, required: ['question', 'why_it_matters', 'options', 'recommendation'] }

const TEXT_SCHEMA = {
  type: 'object',
  properties: {
    in_three_sentences: { type: 'string' },
    result_file: { type: 'string' },
    what_package_9_is: { type: 'string', description: 'the package as the specification has it, in a page: its modules, its commands, the steps 0 to 7, the joint fit with its rules 1 to 9, the calibration of the labels, the tests T-F1, T-F2, T-G1, T-L10' },
    assumptions_that_no_longer_hold: { type: 'array', items: { type: 'object', properties: { where_in_the_specification: { type: 'string' }, what_it_assumes: { type: 'string' }, what_the_tree_has: { type: 'string' }, consequence_for_the_fit: { type: 'string' }, options: { type: 'array', items: { type: 'string' } }, recommendation: { type: 'string' } }, required: ['where_in_the_specification', 'what_it_assumes', 'what_the_tree_has', 'consequence_for_the_fit', 'options', 'recommendation'] } },
    silences_and_contradictions: { type: 'array', items: { type: 'object', properties: { where: { type: 'string' }, what: { type: 'string' }, proposed_reading: { type: 'string' } }, required: ['where', 'what', 'proposed_reading'] } },
    work_packages: { type: 'array', items: { type: 'object', properties: { name: { type: 'string' }, builds: { type: 'string' }, files_it_owns: { type: 'array', items: { type: 'string' } }, files_it_must_not_touch: { type: 'array', items: { type: 'string' } }, tests: { type: 'string' }, waits_for: { type: 'string' }, needs_real_pictures: { type: 'string' }, size: { type: 'string' } }, required: ['name', 'builds', 'files_it_owns', 'files_it_must_not_touch', 'tests', 'waits_for', 'needs_real_pictures', 'size'] } },
    order_of_the_fits: { type: 'string', description: 'which preset first and why, what one preset teaches the next, what cannot be done in parallel' },
    cost: { type: 'array', items: { type: 'object', properties: { step: { type: 'string' }, renderings: { type: 'string' }, seconds_each_and_source: { type: 'string' }, machine_hours: { type: 'string' }, memory: { type: 'string' }, how_to_cut_it_without_changing_the_answer: { type: 'string' } }, required: ['step', 'renderings', 'seconds_each_and_source', 'machine_hours', 'memory', 'how_to_cut_it_without_changing_the_answer'] } },
    what_changes_in_the_repository_when_a_number_is_entered: { type: 'array', items: { type: 'string' }, description: 'every place that holds a number of a preset or says that nothing is fitted: sources, the second copies in the tests, digests, pinned scans, documents, the README of a data set; by file and name' },
    what_matters_for_three_dimensions: { type: 'string', description: 'which numbers and forms of the fit decide what a volume along depth looks like, and which statistics of en face pictures can and cannot decide them' },
    decisions_for_the_coordinator: { type: 'array', items: DECISION },
    not_read: { type: 'array', items: { type: 'string' } },
    refused_by_a_safeguard: { type: 'string' },
    for_the_coordinator: { type: 'string' },
  },
  required: ['in_three_sentences', 'result_file', 'what_package_9_is', 'assumptions_that_no_longer_hold', 'silences_and_contradictions', 'work_packages', 'order_of_the_fits', 'cost', 'what_changes_in_the_repository_when_a_number_is_entered', 'what_matters_for_three_dimensions', 'decisions_for_the_coordinator', 'not_read', 'refused_by_a_safeguard', 'for_the_coordinator'],
}

const DATA_SCHEMA = {
  type: 'object',
  properties: {
    in_three_sentences: { type: 'string' },
    result_file: { type: 'string' },
    sets: { type: 'array', items: { type: 'object', properties: { set: { type: 'string' }, presets_it_serves: { type: 'string' }, where_it_lies: { type: 'string' }, layout_of_its_files: { type: 'string' }, counts_by_part: { type: 'string' }, terms_and_citation: { type: 'string' }, complete: { type: 'string', description: 'what the specification expects of the set and what is there; what is missing' }, under_the_notice: { type: 'string' } }, required: ['set', 'presets_it_serves', 'where_it_lies', 'layout_of_its_files', 'counts_by_part', 'terms_and_citation', 'complete', 'under_the_notice'] } },
    check_parts: { type: 'array', items: { type: 'object', properties: { preset: { type: 'string' }, check_part_of_the_specification: { type: 'string' }, files_found: { type: 'string' }, still_unread: { type: 'string', description: 'yes or no, with the evidence: the search of the row files run again, and what has run since' }, power: { type: 'string', description: 'what a part of this size can and cannot decide by rule 8' } }, required: ['preset', 'check_part_of_the_specification', 'files_found', 'still_unread', 'power'] } },
    the_search_run_again: { type: 'string', description: 'the kept script of the lists (design/instrument_v3/rework/rendered.py), run again or read: what it searched, what it found, and which folders made since it has not seen' },
    earlier_code: { type: 'array', items: { type: 'object', properties: { file: { type: 'string' }, what_it_does: { type: 'string' }, carries_into: { type: 'string' }, breaks_against_the_merged_package: { type: 'string' } }, required: ['file', 'what_it_does', 'carries_into', 'breaks_against_the_merged_package'] } },
    earlier_results: { type: 'string', description: 'what the forms experiment and its check, the renderer update and the continuity and grader experiments returned that a fit of package 9 starts from: which numbers were undecided, which candidates lost, what a planted truth returned; with the files' },
    measures_by_step: { type: 'array', items: { type: 'object', properties: { step: { type: 'string' }, statistic: { type: 'string' }, function_in_the_package: { type: 'string' }, missing: { type: 'string' } }, required: ['step', 'statistic', 'function_in_the_package', 'missing'] } },
    numbers_by_evidence: { type: 'array', items: { type: 'object', properties: { preset: { type: 'string' }, published: { type: 'number' }, derived: { type: 'number' }, fitted_or_read: { type: 'number' }, start_values: { type: 'number' }, assumed: { type: 'number' }, rest_on_all_scans_of_rose: { type: 'number' }, which_steps_would_replace_which: { type: 'string' } }, required: ['preset', 'published', 'derived', 'fitted_or_read', 'start_values', 'assumed', 'rest_on_all_scans_of_rose', 'which_steps_would_replace_which'] } },
    where_the_package_would_find_the_sets: { type: 'string', description: 'the cache directory as the package reads it today, what layout vnv/octa_fit.py could expect there, and how the sets under octa/data and octa/restricted could be offered to it without copying restricted files into anything public' },
    decisions_for_the_coordinator: { type: 'array', items: DECISION },
    not_read: { type: 'array', items: { type: 'string' } },
    refused_by_a_safeguard: { type: 'string' },
    for_the_coordinator: { type: 'string' },
  },
  required: ['in_three_sentences', 'result_file', 'sets', 'check_parts', 'the_search_run_again', 'earlier_code', 'earlier_results', 'measures_by_step', 'numbers_by_evidence', 'where_the_package_would_find_the_sets', 'decisions_for_the_coordinator', 'not_read', 'refused_by_a_safeguard', 'for_the_coordinator'],
}

const ATTACK_SCHEMA = {
  type: 'object',
  properties: {
    verdict: { type: 'string', enum: ['start the build as the readers plan it', 'start the build after the rulings listed', 'do not start: the plan has to change first'] },
    in_three_sentences: { type: 'string' },
    result_file: { type: 'string' },
    threats: { type: 'array', items: { type: 'object', properties: { threat: { type: 'string' }, how_it_would_show: { type: 'string' }, how_bad: { type: 'string', enum: ['a fit that enters wrong numbers', 'a fit that cannot decide and costs days', 'a leak of a test or check part', 'a breach of a data rule', 'a smaller harm'] }, evidence: { type: 'string' }, handling: { type: 'string' } }, required: ['threat', 'how_it_would_show', 'how_bad', 'evidence', 'handling'] } },
    where_the_readers_are_wrong: { type: 'array', items: { type: 'object', properties: { reader: { type: 'string' }, claim: { type: 'string' }, what_i_found: { type: 'string' } }, required: ['reader', 'claim', 'what_i_found'] } },
    what_a_fit_can_and_cannot_buy: { type: 'string', description: 'for the owner\'s goal: what will be true of the pictures after a fit that passes, after one that fails, and what no fit of this kind can show' },
    the_smallest_first_step: { type: 'string', description: 'the smallest piece that returns a real answer and spends no check part' },
    rulings_needed: { type: 'array', items: DECISION },
    not_checked: { type: 'array', items: { type: 'string' } },
    refused_by_a_safeguard: { type: 'string' },
    for_the_coordinator: { type: 'string' },
  },
  required: ['verdict', 'in_three_sentences', 'result_file', 'threats', 'where_the_readers_are_wrong', 'what_a_fit_can_and_cannot_buy', 'the_smallest_first_step', 'rulings_needed', 'not_checked', 'refused_by_a_safeguard', 'for_the_coordinator'],
}

phase('Read')
const readers = await parallel([
  () => agent(`${COMMON}

YOUR TASK: THE SPECIFICATION AGAINST THE TREE. Result file: ${OUT}/reader_text.json.
Read of the specification, whole and slowly: 3.14 and 3.15; all of section 4 (4.3 above all: the development parts, the rule of a fit, the check parts, how a fit is run, the steps 0 to 7, the joint fit with its rules 1 to 9, the two rules for every fit); 6.5 to 6.10 (the policies of the labels, the calibration of the large-vessel label, the measuring instruments, what is read again when the renderer changes, what stays a start value); section 8 (the targets, what is not met, the measures at equal length of line); 9.3 (the tests that package 9 brings); 10.2 from 'C. The core amended' to the end, with package 9 and 11b; 11; 12. Then read the tree: src/vivarium_eye_vessels/octa/ (presets.py, presets_noncommercial.py without copying a number out of it, randomise.py, acquire.py, compose.py, motion.py, labels.py, dataset.py), vnv/octa_measures.py and vnv/octa_continuity.py, the tests that hold the numbers a second time (tests/test_octa_presets.py, tests/octa_presets_noncommercial.py, tests/test_octa_presets_noncommercial.py, tests/test_octa_randomise.py, tests/test_octa_acquire.py, tests/test_octa_labels.py, tests/test_octa_package.py), and the sentences of CLAUDE.md, docs/model.md (section 13) and docs/validation.md (section 7) that say what is fitted and what is not.
Then say:
1. What package 9 is, in a page that a builder could start from.
2. Every assumption of the specification that the tree no longer bears, each with its consequence for a fit and what to do about it. Take the five changes above first and then look for more: does dataset.scene_of give what 4.3 asks of 'the scene of a fit eye'? Are the names of 1.1 and 10.2 for vnv/octa_fit.py and vnv/octa_graders.py still free and still right? Do the labels that the calibration of 6.7 reads exist under those names (centreline_all, centreline_kind)? Does every statistic that a step matches have its function in the measures? What does rule 8 (c), 'networks before presets', mean when every vessel of a grown eye is rendered with its full signal, and which of its statistics move with that? Where does a fit of a preset under the notice write its report, its numbers and its evidence, and which sentences of the specification's procedure ('a person then changes the preset in presets.py, its line in EVIDENCE and its row of SPECIFIED') name the wrong place now?
3. Silences and contradictions inside the specification's own text of the fit that a builder would have to guess at, each with a proposed reading.
4. A split into work packages that can be built by builders who touch no file of each other, in the order that the specification's 'what of it does not wait' suggests, each with its files, its tests, what it waits for and whether it needs real pictures at all (code on planted truths does not).
5. The order of the fits and what one preset teaches the next.
6. The cost of each step in renderings and machine hours on this machine (4 processors, 15 GB, shared), from the recorded seconds of a scene and a scan; where a bootstrap or a response surface decides the cost, say what the specification allows.
7. Every place of the repository that changes when one number of a preset is entered, by file and name (the constants that hold a number a second time, the digests, the pinned scans and shots, the sentences of the documents and of a data set's README that say that nothing is fitted or count places).
8. What of all this matters for a volume along depth, which the owner cares about most: which free numbers and forms decide how a vessel, its tail and the noise look along depth, and whether statistics of en face pictures of slabs can decide them at all.
9. The decisions that are the coordinator's, each with options and your recommendation.
About an hour. Return the result asked for, and save the same to the result file by a script.`, { label: 'scope:text', phase: 'Read', schema: TEXT_SCHEMA }),
  () => agent(`${COMMON}

YOUR TASK: THE REAL SETS, THEIR PARTS, AND THE EARLIER FITS. Result file: ${OUT}/reader_data.json.
Read of the specification: 4.3 (above all the table of fit parts and check parts and the paragraph 'The lists are made from the row files'), 4.4, 4.6 and 4.7, and package 9 in 10.2 (line 5556). Then, without opening a picture or a label:
1. THE SETS. For every real set that a fit or a calibration of package 9 reads (the ROSE-1 training folder; the Edinburgh regions with their hand tracings; OCTAGON 3 mm and 6 mm; AROMA 3 mm and 6 mm with its grades; the control eyes of the study on Edmond; OCTA-500 for the labels only; UT-FSOCTA where the noise zones of a preset rest on it): where it lies under ${N}/octa/data or ${N}/octa/restricted, how its files are laid out and named, how many pictures each part has by the split file and by the specification's table (count files by their names; a mismatch is a finding), its terms and citation as ${N}/octa/data/sources.json, inventory_checked.md and ${N}/octa/licences give them, whether a number fitted on it would stand under the notice of the three presets, and what is missing (OCTA-500 was not complete when the specification was written: say what is there).
2. THE CHECK PARTS. For every preset: the check part that 4.3 names, whether its files are there under those names, and whether it is STILL UNREAD. The specification keeps a script with the lists (${N}/octa/design/instrument_v3/rework/rendered.py, its output beside it) and asks that 'the report of a fit carries the search again for whatever has run since'. Read the script; run it again if it only reads row files of numbers and finishes in two minutes, otherwise say what it would need; and search by names of files for anything made since 5 December that could have rendered a layout of a real picture or held a rendering against one: folders under ${N}/octa that are newer than the script, with the closed places left out. Say for each part what a part of its size can decide by rule 8 of the joint fit, in the specification's own arithmetic.
3. THE EARLIER CODE AND RESULTS. The forms experiment (${N}/octa/forms, with ${N}/octa/restricted/forms for what touches ROSE) is the reference for the layouts and for the joint fit; the renderer update, the continuity experiment (${N}/octa/continuity) and the grader experiment (${N}/octa/grader) are the others. For each file of code that package 9 is told to carry over (octa/forms/code/layouts.py, forms.py and what they import): what it does, what it would become in vnv/octa_fit.py or vnv/octa_graders.py, and what of it breaks against the merged package (read the import lines and the calls against ${REPO}/src; run nothing that renders). And what those experiments returned that a new fit starts from: which numbers came back undecided, which candidates lost on which part, what the planted truths returned, by their own result files.
4. THE MEASURES. For every statistic that a step of 4.3 matches or keeps out of its cost: the function of vnv/octa_measures.py or vnv/octa_continuity.py that measures it, by name, or that none does.
5. THE NUMBERS. From presets.EVIDENCE (read it by importing the package; count, do not print values of the three presets under the notice): for each preset how many of its places are published, derived, fitted or read, start values from an experiment, and assumed; how many rest on all 39 scans of ROSE-1 (presets.rests_on_all_scans); and which step of the fit would replace which group.
6. WHERE THE PACKAGE WOULD FIND THE SETS. The package never downloads these sets and reads them from its cache directory (~/.cache/vivarium_eye_vessels or VEV_DATA_DIR; vnv/reference_data.py shows how the HRF data are found). Propose the layout that vnv/octa_fit.py should expect there and how the sets as they lie today could be offered to it for a fit on this machine (an environment variable to a folder of links, never a copy of a restricted file into anything that is published or staged).
7. The decisions that are the coordinator's, each with options and your recommendation.
About an hour. Return the result asked for, and save the same to the result file by a script; whatever holds a number of a single ROSE picture goes under ${RESTRICTED} and is named in your result by its path only.`, { label: 'scope:data', phase: 'Read', schema: DATA_SCHEMA }),
])

const text = readers[0]
const data = readers[1]
const lost = []
if (!text) lost.push('scope:text')
if (!data) lost.push('scope:data')
if (lost.length) {
  log('NO RESULT from: ' + lost.join(', ') + '; the adversary is not started on half a scope')
  return { lost, text, data, attack: null }
}
log(`text: ${text.assumptions_that_no_longer_hold.length} assumptions that no longer hold, ${text.work_packages.length} work packages, ${text.decisions_for_the_coordinator.length} decisions; data: ${data.sets.length} sets, ${data.check_parts.length} check parts, ${data.decisions_for_the_coordinator.length} decisions`)

phase('Attack')
const attack = await agent(`${COMMON}

TWO READERS HAVE SCOPED THE PACKAGE. Their results lie whole in ${OUT}/reader_text.json and ${OUT}/reader_data.json; read both files. In brief, the reader of the text: ${text.in_three_sentences} To the coordinator: ${text.for_the_coordinator} The reader of the data: ${data.in_three_sentences} To the coordinator: ${data.for_the_coordinator}

YOUR TASK: THE ADVERSARY. Result file: ${OUT}/adversary.json. You are a colleague who expects this fit to go wrong and wants to know how, before a week of machine time and the only check parts there are have been spent. Read 4.3 of the specification yourself (lines 2295 to 2559), and package 9 (5556), and whatever else of it and of the tree you need; do not take the readers' word for what the text says. Then:
1. THREATS. What would make a fit run by this plan enter wrong numbers, fail to decide after days, leak a test part or a check part, or break a rule on data? Look at least at these: (a) the check parts are read once and are small (five scans; eight eyes; none for the regions): what in the plan could spend one by accident, and is every reading of one behind a refusal in code? (b) Rule 8 (c) holds a candidate against grown eyes whose vessels are all rendered with their full signal, and whose capillary beds no panel has judged: can that guard refuse a right candidate or pass a wrong one, and what would a fit be worth that is entered on it? (c) The fit eyes show network and instrument together: which numbers of steps 3 to 7 would soak up a fault of the network (too much vessel in a slab; lumens through lumens in the nerve fibre layer; beds without their dim vessels) and carry it into a preset? (d) The numbers of three presets may be written in one module and one test file only: where would a fit report, a log, a table of a document or a test of the fit write one out? (e) The label rules rest on training parts proper and four start values on all pictures of a set: does the calibration of the labels as planned read anything it must not? (f) The cost: is a bootstrap of 200 draws with the fit made again in every draw payable on four processors, and does the allowed response surface change the answer? (g) What of the earlier experiments' code would be carried over with a fault that their own checks already named? (h) Seeds: do the fit eyes 9000 to 9007 and the calibration eyes 9000 to 9023 collide with anything in the register, and what has to be entered when? (i) The order: is anything fitted before something it depends on?
2. WHERE THE READERS ARE WRONG: check at least five of the claims that matter most in each result against the specification and the tree yourself, and every count of pictures by part against the split file and the names of the files.
3. WHAT A FIT CAN AND CANNOT BUY for the owner's goal, pre-training on simulated healthy eyes with weight on three-dimensional tasks: what will be true of the pictures after a fit that passes, after one in which no candidate passes (the specification calls that the likely end for one preset), and what no fit of en face statistics can show about a volume along depth.
4. THE SMALLEST FIRST STEP that returns a real answer and spends no check part.
5. THE RULINGS that the coordinator has to make before a builder starts, each with options and your recommendation, and your verdict.
About fifty minutes. Return the result asked for, and save the same to the result file by a script.`, { label: 'scope:adversary', phase: 'Attack', schema: ATTACK_SCHEMA })

if (!attack) log('NO RESULT from scope:adversary; the two readers stand unattacked')
return { lost: attack ? [] : ['scope:adversary'], text, data, attack }
