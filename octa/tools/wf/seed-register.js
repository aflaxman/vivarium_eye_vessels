export const meta = {
  name: 'seed-register',
  description: 'Sweep the repository, the notes and the fixed texts for every seed that was used, shown, reserved or proposed, by two readers who search in different ways, then merge, check against the sources and hunt for misses; the result is one register of seeds for the next experiment',
  phases: [
    { title: 'Sweep', detail: 'two readers, one by the texts and one by the code, each blind to the other' },
    { title: 'Register', detail: 'merge, check entries against their sources, hunt for misses, propose free ranges' },
  ],
}

const N = '/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad'
const OUT = N + '/three_d/seeds'
const REPO = '/home/user/vivarium_eye_vessels'

const COMMON = `
WHAT THIS IS FOR. This project simulates the vessels of the human retina. One seed (a whole number from 0 up) is one eye; the OCTA instrument model takes scans of an eye, and every scan has a seed of its own; experiments train small networks, and every training has a seed too. A first 3D experiment (called 3D-1) has ended, and a second one is being prepared. Its protocol will have to name TEST EYES THAT NOBODY HAS GROWN, LOOKED AT OR SCORED. Nobody has kept a register of seeds so far. You help to make one: every seed, or range of seeds, that was used, shown, reserved or proposed anywhere in this project, with what was done with it and where that is written.

KINDS OF SEED (keep them apart, a number can be an eye seed and something else's seed too):
- eye: the seed of a grown eye (plexus.run, network.generate, the capillary generator, 'eye 6001', 'seed 2001', '--seeds', '--eyes');
- scan: the seed of an acquisition of the instrument (acquire(scene, seed), randomise.draw(preset, seed), 'scan seed');
- tube field: the seed of a field of random tubes (3D-1 used them as a control);
- training: the seed of a network's initialisation or of its draws of windows ('seed 0', 's0' to 's4' in the names of runs);
- draw: the seed of a random choice of labelled images, of a split, of a panel's order, of a sample;
- other: stream numbers, keys and hashes are NOT seeds (the instrument's streams 7001 to 7009 and 7101 to 7103 are stream numbers; list them once under 'not seeds, but numbers that look like them', because 3D-1 also has tube fields 7001 to 7006).

WHAT WAS DONE WITH A SEED (one or more of): grown; looked at (by the coordinator, an agent, the owner, a panel); trained on; used for development or validation; scored as a test eye; held in a test of the package as a fixed example; published (in the repository, a document, a figure, the deck, a data set's defaults); reserved (set aside in writing for a later use); proposed (named by a design that was not run).

KNOWN STARTING POINTS (verify each against a source; they are from the coordinator's memory and may be wrong or incomplete): eyes 6001 to 6008 of 3D-1 (6007 and 6008 were its test eyes and are spent); tube fields 7001 to 7006; scan seeds 600100 to 600805 and 700100 to 700605; 9000 to 9023 reserved for the fit of the instrument; the defaults of the command vessel_dataset (2001 to 2012); the seed held in tests of the engine (11) and of the randomiser (779); eyes looked at during design, among them 57, 5, 7, 3, 12, 31337, 123456, 6103, 6104; the anatomy of the seeds 0 to 1999 drawn for a statistic; the seeds of the four blind panels of fundus drawings; the eyes of the 2D training sets of the experiments E27 to E35; designs for the second 3D experiment that proposed 6201 to 6208 and 8101 to 8452.

WHERE THINGS ARE.
- The repository: ${REPO} (the development branch; read only). Two more trees hold newer package code: ${N}/wt/merge_port and ${N}/wt/truth_volume. OTHER PEOPLE ARE WORKING IN THOSE TWO TREES RIGHT NOW: read files there, change nothing, run no git command there except with 'git --no-optional-locks' and never one that writes (no checkout, no stash, no add).
- The run notes of the whole project: ${N}/octa/tools/wf/RUNS.md (about 5,400 lines; grep it, do not read it whole).
- The first 3D experiment: ${N}/three_d/exp1 (COORDINATOR.md, DISCLOSURES.md, protocol/, truth/, volumes/, harness/*.py, gate/, report/report.md).
- The options for the second 3D experiment: ${N}/three_d/exp2_options (design_smallest/design.md, design_package/design.md, design_question/design.md, memo/judgement.md).
- Specifications and designs: ${N}/three_d/spec_truth, ${N}/octa/design (capillary and instrument specifications), ${N}/octa/pilot, ${N}/octa/grader, ${N}/octa/macula, ${N}/octa/twigs, ${N}/octa/continuity, ${N}/octa/forms, ${N}/octa/round2 (scripts and notes of earlier experiments).
- The deck's sources: ${N}/deck_brief/project/slides/*.html and ${N}/deck_brief/pics/code/*.py.
- Validation of the fundus eyes: the repository's docs/validation.md and docs/model.md name the seeds of panels and of statistics.

CLOSED, DO NOT OPEN, LIST OR SEARCH INSIDE (not even file names): ${N}/octa/round3, ${N}/octa/eval, ${N}/octa/data, ${N}/three_d/exp1_kept, ${N}/three_d/depth_forms, and inside ${N}/three_d/exp1/harness the folders cache, cache_few, runs_trial, kept_for_the_record, every folder named answers_own or test_answers_own, and the file rules_trial.log. If a search tool would descend into one of them, exclude it in the command (for ripgrep: --glob '!**/round3/**' and the like; for find: -prune). Nothing in ${N}/three_d/exp1/reading is run or changed (reading its texts is allowed).

RULES. Read only: you change no file outside ${OUT}. You run no experiment, grow no eye, render nothing, train nothing, score nothing. Names and numbers only: you do not need the content of any picture, array or score, and you open none. Python is /opt/vev/bin/python; run scans with -I -B. The machine is shared with two other runs: keep searches narrow (file types .py .md .json .txt .sh .js .html .yaml .rst; skip files above 5 MB; skip folders named venv, venvs, node_modules, .git, tmp, site-packages, __pycache__).
Every entry of your list has: the numbers (one number, or a range 'a to b', or a formula such as '100 e + q for e in 6001..6008, q in 0..5' with the range it spans), the kind, what was done with it, the experiment or use in a few words, and AT LEAST ONE SOURCE as path:line with the words of that line that show it. An entry without a source that you opened is not an entry: put it under 'heard of, not found'.
Say what you could not determine. Do not guess a range from one example: if a text says 'seeds 1 to 40', that is a source; if you saw seeds 1, 2 and 3 in three scripts, list those three.
If the tool that writes files refuses a file name, write the file with a small Python script instead, and say so in your result; never leave a result out silently. Write every time you put into a file with the clock read in the same command (date -u), never typed.
`

const SWEEP_SCHEMA = {
  type: 'object',
  properties: {
    result_file: { type: 'string', description: 'absolute path of the JSON file with the full list' },
    entries: { type: 'integer', description: 'number of entries with a source' },
    heard_of_not_found: { type: 'array', items: { type: 'string' } },
    in_three_sentences: { type: 'string' },
    widest_ranges: { type: 'array', items: { type: 'string' }, description: 'the ranges that take the most numbers, each with its kind and use' },
    for_the_coordinator: { type: 'array', items: { type: 'string' } },
    refused_by_a_safeguard: { type: 'string', description: 'what a tool or safeguard refused, or "nothing"' },
  },
  required: ['result_file', 'entries', 'in_three_sentences', 'for_the_coordinator', 'refused_by_a_safeguard'],
}

phase('Sweep')
const sweeps = await parallel([
  () => agent(`You are one of two readers who make the list for a register of seeds, each in a way of your own and blind to the other. YOUR WAY: BY THE TEXTS. You start from what people wrote: the run notes, the fixed texts of the experiments, the specifications, the documents of the repository, the designs, the deck. You find every sentence that names a seed or a range of seeds and what it says was done with it. Where a text says that eyes were grown or looked at without saying which, follow it to the script or the record that it names and take the numbers from there.
${COMMON}
YOUR OUTPUT: ${OUT}/by_texts.json with {"written_utc", "entries": [{"numbers", "from", "to", "kind", "done", "use", "sources": [{"path", "line", "words"}], "note"}], "heard_of_not_found": [...], "not_seeds_but_look_like_them": [...], "what_i_searched": [...], "what_i_did_not_search": [...]} ('from' and 'to' are whole numbers that span the entry, equal for a single seed). Make the folder ${OUT} if it is not there; another reader writes ${OUT}/by_code.json beside you: do not open it.`, { label: 'sweep:texts', phase: 'Sweep', schema: SWEEP_SCHEMA }),
  () => agent(`You are one of two readers who make the list for a register of seeds, each in a way of your own and blind to the other. YOUR WAY: BY THE CODE AND THE RECORDS. You start from what programs did: constants and defaults of seeds in the package (src/, tests/, the model specification, the commands' defaults), in the scripts of the experiments (the 3D experiment's truth/, volumes/, harness/*.py and its queue plan; the scripts of the earlier experiments under ${N}/octa/pilot, grader, macula, twigs, continuity, forms, round2 and under ${N}/octa/design), in the names of files and folders that carry a seed (e<eye>_f<field>, seed<seed>, eye6001, s0 to s4), and in small JSON records that list the eyes or seeds of a run. For names of files and folders, list directories (never the closed ones) and read the names; do not open pictures or arrays. Where a script takes its seeds from the command line, find the command that was run in the run notes (${N}/octa/tools/wf/RUNS.md) or in a log beside the script.
${COMMON}
YOUR OUTPUT: ${OUT}/by_code.json with {"written_utc", "entries": [{"numbers", "from", "to", "kind", "done", "use", "sources": [{"path", "line", "words"}], "note"}], "heard_of_not_found": [...], "not_seeds_but_look_like_them": [...], "what_i_searched": [...], "what_i_did_not_search": [...]} ('from' and 'to' are whole numbers that span the entry, equal for a single seed; for a source that is a file name, 'line' is 0 and 'words' the name). Make the folder ${OUT} if it is not there; another reader writes ${OUT}/by_texts.json beside you: do not open it.`, { label: 'sweep:code', phase: 'Sweep', schema: SWEEP_SCHEMA }),
])

const got = sweeps.filter(Boolean)
if (got.length < 2) {
  log('a sweep returned nothing: ' + got.length + ' of 2 lists exist; the register is made from what there is and says so')
}

phase('Register')
const register = await agent(`Two readers have swept this project for seeds, one by its texts and one by its code and records, each blind to the other. ${got.length < 2 ? 'ONLY ' + got.length + ' OF THE 2 LISTS CAME BACK: say so at the head of the register, and search the missing way yourself as far as you can.' : 'Both lists came back.'} You make the register from their lists, and you do three things that neither of them did: you hold entries against their sources, you hunt for what both missed, and you say which numbers are free.
${COMMON}
THE LISTS: ${OUT}/by_texts.json and ${OUT}/by_code.json (what the readers told the coordinator: ${JSON.stringify(got.map(g => ({ file: g.result_file, entries: g.entries, in_three_sentences: g.in_three_sentences, heard_of_not_found: g.heard_of_not_found || [], for_the_coordinator: g.for_the_coordinator })))}).

DO THIS, IN ORDER.
1. MERGE. One entry for each (numbers, kind, use); where the two lists agree, keep both sources; where they disagree (another range, another use for the same numbers), open the sources and decide, and keep the disagreement in a note.
2. CHECK. Open the source of every entry that is a range of more than 20 numbers, of every entry that only one list has, and of at least 30 others picked without regard to how plausible they look (take every k-th). An entry whose source does not say what the entry says is corrected or struck, and counted.
3. HUNT. Search in at least three ways that the readers' own lists of 'what_i_searched' do not show, for seeds that both missed: for example every whole number that follows the words seed, seeds, eye, eyes, --seeds, --eyes, random_seed or default_rng in the files that are open to you; the names of result folders; the tests of the package that hold an eye or a scan as it is. Add what you find, with sources, and count it.
4. THE REGISTER. Write ${OUT}/register.json: {"written_utc", "lists_used", "entries": [... as above, each with "status_for_a_new_test": one of "spent: scored as a test eye", "seen: grown or looked at, cannot be a test eye", "reserved", "proposed only", "a training or draw seed: may be used again, say so in the new text", "held in a test of the package"], "by_kind": {kind: sorted list of [from, to, use]}, "not_seeds_but_look_like_them": [...], "heard_of_not_found": [...], "corrected_or_struck": [...], "found_by_the_hunt": [...]}. Then write a small script ${OUT}/build_register.py that reads register.json and writes ${OUT}/seeds_register.md: a page that a person reads in five minutes, with one table per kind sorted by number (numbers, what was done, use, one source), a first paragraph that says what the register is and what it is not (it lists what was found in files that were open to the sweep; closed folders were not searched, and a seed typed at a prompt and written nowhere is not in it), and a last section 'Free for a new experiment'. Run the script.
5. FREE RANGES. Propose ranges for the second 3D experiment that no entry of any kind touches and that lie well away from every range in use, so that a typing slip of one digit does not land in a used range: one for test eyes (at least 100 numbers), one for development eyes (100), one for training eyes (200), one for tube fields (50), and a rule for scan seeds that cannot collide with the scan seeds of 3D-1 (its rule was 100 e + q). For each proposed range run one more search for any number of the range written as a seed anywhere in the files open to you, and give the command and its (empty) result in the register. Say plainly that an eye of a seed is another eye under another version of the generator, and what follows for the register: a seed that was only ever grown by the prototype code is still listed as seen, because the anatomy and the wide vessels of an eye do not depend on the capillary code.
6. Say what the register cannot know.

Your answer to the coordinator: the path of the register, how many entries, how many you corrected, how many the hunt found, the proposed ranges, and everything the coordinator has to decide or look at.`, {
  label: 'register',
  phase: 'Register',
  schema: {
    type: 'object',
    properties: {
      register_json: { type: 'string' },
      register_page: { type: 'string' },
      entries: { type: 'integer' },
      corrected_or_struck: { type: 'integer' },
      found_by_the_hunt: { type: 'integer' },
      proposed_ranges: { type: 'array', items: { type: 'string' } },
      what_the_register_cannot_know: { type: 'array', items: { type: 'string' } },
      in_three_sentences: { type: 'string' },
      for_the_coordinator: { type: 'array', items: { type: 'string' } },
      refused_by_a_safeguard: { type: 'string' },
    },
    required: ['register_json', 'entries', 'proposed_ranges', 'in_three_sentences', 'for_the_coordinator', 'refused_by_a_safeguard'],
  },
})

if (!register) {
  return { lost: 'the register stage returned nothing', sweeps: got }
}
return { sweeps: got, register }
