async function __wf(agent, parallel, pipeline, phase, log, args, budget, workflow) {
const meta = {
  name: 'three-d-2-step-0-build',
  description: 'Build the first step of the second 3D test from its fixed text, without growing an eye: copies held by digest, runner and guard, grower, cache, checks, counts, the two trainings with looks, the sealed scores and the program of the moves, the gate; then two readers who built none of it, a mend and a last check',
  phases: [
    { title: 'Build', detail: 'two builders one after the other: the ground (copies, runner, guard, grower, cache, checks, counts, gate), then the trainings (training with kept weights, looks, sealed scores, moves, result)' },
    { title: 'Read', detail: 'two readers apart: line by line against the text; and by planted faults and a run on made-up input' },
    { title: 'Mend', detail: 'mend what the readers found, then a last check before any eye is grown' },
  ],
}

// No args. The digest of the fixed text is written in before launch.
const N = '/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad'
const E = N + '/three_d/exp1'
const X = N + '/three_d/exp2_options'
const S = N + '/three_d/exp2/step0'
const SEEDS = N + '/three_d/seeds'
const TEXT = S + '/text_of_step_0.md'
const TEXT_SHA256 = '<SET AT LAUNCH: the SHA-256 of the fixed text>'
const GROWER = N + '/wt/eyes_8afc4d2'
const TORCH_PYTHON = N + '/octa/eval/venv/bin/python'

if (TEXT_SHA256.startsWith('<')) {
  return { lost: 'TEXT_SHA256 is not set: put the digest of the fixed text into the script before it is launched' }
}

const COMMON = `
WHERE THIS STANDS. This project simulates the vessels of the human retina and an OCTA instrument that pictures them. A first 3D experiment, 3D-1, ended on 6 December 2026 and decided nothing. Of a second experiment only a FIRST STEP is taken for now: eyes that the package grows are counted, the checks of the volume maker are run on them, and one arm (R: depth physics drawn at random for every scan) is trained twice on eyes that never test. The step fixes no protocol and reads no test eye. Its text is FIXED BY ITS DIGEST and is the law of this build: ${TEXT}, SHA-256 ${TEXT_SHA256} (take it again before you begin and stop if it differs; the digest file is ${S}/text_of_step_0.sha256). Read the text whole before you write a line: every sentence of it is one that a builder carries out or a reader checks. Its section 11 lists what is built, the gate and the order; its sections 2 to 6 and 9 say what each program reads, writes and must never write; its section 0.4 and the two files ${S}/RULINGS_OF_THE_COORDINATOR_0959.md and ${S}/RULINGS_OF_THE_COORDINATOR_1045.md hold the rulings that the text carries.

THIS RUN BUILDS AND TESTS. IT GROWS NO EYE, MAKES NO VOLUME OF AN EYE, RUNS NO CHECK ON AN EYE, COUNTS NOTHING ON AN EYE AND TRAINS NOTHING ON AN EYE. Every test runs on made-up input: arrays that are no eye, a planted field whose counts are known by construction, a tiny made-up volume. The first eye of the step is grown after the first call of the gate, by the operator, after this run. The gate's first call itself (which writes gate/design_in_writing.md) is NOT made in this run. A doubt about the text is raised NOW, in your result, while an addendum can still be written: once the first eye is grown the text cannot be changed.

WHAT MUST NEVER HAPPEN (each is in the text; a build that lets one of them happen is wrong whatever its tests say): a level of R's U or L on a development eye in any file, print or log outside the folder sealed/ (ruling 1; spreads at the two ends are shown, ruling 17); a rule without learning scored on an eye of the package; check C4 computed on a scan of a development eye, or the L of a threshold of C4 in any file (ruling 4); a seed of 444001 to 444999 touched in any way; a write anywhere under ${E} (3D-1 is frozen: its files are copied into the step's folder and held by digest; its folders are on no path of any process of the step); a file opened under ${N}/octa other than the interpreter with PyTorch and its own libraries; the package installed anew into /opt/vev.

PLACES. The step's folder is ${S}; build inside it as the text's 0.1 and 9.1 lay it out. The grower is the worktree ${GROWER} at commit 8afc4d2 of the package (read only; never moved to another commit; no compiled file is left in it: run Python with -B). The code of 3D-1 to copy from: ${E}/truth, ${E}/volumes, ${E}/src_octa, ${E}/harness/*.py (read; change nothing; run nothing in place). The register of seeds: ${SEEDS}/register.json and seeds_register.md (the coordinator enters the step's seeds; you do not write there). Two Pythons (the text's 2.4): /opt/vev/bin/python for growing, volumes, checks and counts, and ${TORCH_PYTHON} for everything that loads PyTorch (it is run; nothing else under ${N}/octa/eval is opened, listed or searched).

CLOSED, DO NOT OPEN, LIST OR SEARCH INSIDE: ${N}/octa/round3, ${N}/octa/eval (but for running the interpreter above), ${N}/octa/data, ${N}/three_d/exp1_kept, ${N}/three_d/depth_forms; inside ${E}/harness the folders cache, cache_few, runs_trial, kept_for_the_record, every folder named answers_own or test_answers_own, and the file rules_trial.log; in ${E}/harness/runs everything but trained_out.json, queue.log and the log.jsonl of a run; and the three files ${X}/package/contact_b.json, ${X}/package/contact_b.log and ${X}/package.json (ruling 3). A command that walks folders (find, grep -r, ls -R, du) leaves these out by name.

MACHINE. Four cores and 15 GB of memory, shared with other long jobs. Everything of this run at nice 15, one process at a time, each under about 2 GB. Check df -m ${N} before anything large: below 9,000 MB free, write nothing large and say so. The step's folder stays below the bound that the text gives.

RULES OF WORK. Every time written into a file is read from the clock in the command that writes it. Type hints on every function you write; black with line length 94 and isort with the black profile (/opt/vev/bin/black, /opt/vev/bin/python -m isort) on your new files; a changed copy keeps the formatting of its original, so that its diff shows only the change. No sentence in code or in a document of the step says how the work was organised or names a development tool or an AI product. If a tool or a safeguard refuses something, do not work around it: say what was refused, in your result. If the tool that writes files refuses a file name, write the file with a small script and say so; never leave a result out silently. What you could not do, you say; you do not leave a stub that passes its test.
`

const WP_SCHEMA = {
  type: 'object',
  properties: {
    result_file: { type: 'string' },
    in_three_sentences: { type: 'string' },
    built: { type: 'array', items: { type: 'string' }, description: 'every file made or changed, with one clause on what it is' },
    tests: { type: 'string', description: 'the commands that were run and what they gave' },
    doubts_about_the_text: { type: 'array', items: { type: 'string' }, description: 'sentences of the fixed text that cannot be carried out as written, contradict each other or the code, or leave a builder to guess; each with the section' },
    departures: { type: 'array', items: { type: 'string' } },
    not_done: { type: 'array', items: { type: 'string' } },
    for_the_coordinator: { type: 'array', items: { type: 'string' } },
    refused_by_a_safeguard: { type: 'string' },
  },
  required: ['result_file', 'in_three_sentences', 'built', 'tests', 'doubts_about_the_text', 'not_done', 'for_the_coordinator', 'refused_by_a_safeguard'],
}

const READ_SCHEMA = {
  type: 'object',
  properties: {
    result_file: { type: 'string' },
    verdict: { type: 'string', enum: ['ready for the first call of the gate', 'ready after the mends I list', 'not ready'] },
    in_three_sentences: { type: 'string' },
    findings: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          title: { type: 'string' },
          severity: { type: 'string' },
          where: { type: 'string' },
          what: { type: 'string' },
          mend: { type: 'string' },
        },
        required: ['title', 'severity', 'where', 'what', 'mend'],
      },
    },
    doubts_about_the_text: { type: 'array', items: { type: 'string' } },
    checked: { type: 'array', items: { type: 'string' } },
    not_checked: { type: 'array', items: { type: 'string' } },
    refused_by_a_safeguard: { type: 'string' },
  },
  required: ['result_file', 'verdict', 'in_three_sentences', 'findings', 'doubts_about_the_text', 'checked', 'not_checked'],
}

// ---------------------------------------------------------------------------------------------
phase('Build')

const ground = await agent(
  `${COMMON}
YOUR TASK: the ground of the step. You are the first of two builders; the second builds the trainings on what you leave (the training with kept weights, the looks, the sealed scores, the program of the moves, the result). Build, by the text's 11.1, its points 1 to 8, 13 and 16, each with its tests (point 15, as far as they are yours):
1. frozen/ with COPIES.json (2.6): the byte copies of 3D-1's truth, volumes, frozen instrument and of the harness files that 2.3 names, each held by its digest on both sides; the maker's digest as 2.2 writes it out.
2. run_step0.py, the runner (11.1, point 2): what 3D-1's queue set for each of its jobs, the path of 2.4, the niceness by the kind of job, the working folder, the file for the list of opened files; every record holds these settings.
3. places_step0.py (2.3; 11.1, point 3): the lists of eyes, the roles, sealed/ open to two roles alone, the refusals of the guard (the closed range, every write under 3D-1 or the grower, every closed place); bound under the name 'places' in memory before nets.py or data.py is imported, as the text says. The names that the byte copies ask of a module called places stay as names.
4. grow_step0.py (3.3 to 3.5): one eye a process from the grower's source, its entry in eyes.json, the second growth with its comparison, and the networks of the second count (5.2 and ruling 16: twelve networks, two ways) in a scratch place.
5. make_cache_step0.py (2.3; 4.1; 4.2), with the mark of 9.4 before the first volume.
6. checks_step0.py (4.3; 4.4; ruling 4): the maker's checks on a scan of a threshold or training eye with only what 4.4 names kept of C4; C1 to C3 alone on a scan of a development eye; the three calls beside the maker's checks on every asked scan; the control; checks.json.
7. count_step0.py (5.1; 5.2).
8. stops_step0.py (section 7): the fixed sentences; a failed check stops the step and does not end the plan (ruling 5).
13. gate_step0.py (11.2): every point that does not belong to the trainings (the second builder adds point 11 and what the rehearsal needs), with the search of point 12 written out as the text says.
16. harness/CHANGES.md (the diff of every changed copy with its reason), LOG.md, DISCLOSURES.md.
The tests run on made-up input only (see above). Run them, and the self-tests that the copies bring, as far as they do not need an eye. Leave for the second builder a note of what you built and how its parts are called: ${S}/build/ground.json (your whole result) with, under "for_the_second_builder", the roles, the paths, the functions and the records that the trainings and the looks will use.`,
  { label: 'build:ground', phase: 'Build', schema: WP_SCHEMA },
)
if (!ground) return { lost: 'build:ground' }

const trainings = await agent(
  `${COMMON}
YOUR TASK: the trainings of the step. You are the second of two builders. The first built the ground: ${S}/build/ground.json (read it whole, and what it told the coordinator: ${JSON.stringify({ for_the_coordinator: ground.for_the_coordinator, doubts_about_the_text: ground.doubts_about_the_text, not_done: ground.not_done })}). Build on it, without rewriting what stands unless the text requires it (then say so), by the text's 11.1, its points 9 to 12 and 14, each with its tests (point 15, as far as they are yours), and the gate's point 11:
9. train_step0.py (2.3; 6.1; 6.3; 6.4): the copy of 3D-1's training with the one option that keeps weights after every N-th step (1,000 in the two runs, 100 in the rehearsal) and changes nothing else of the training: the digest of the weights is the one over the tensors that 6.4 defines; the loss on the fixed windows is untouched; both runs have training seed 90 and the generators that the text names; the three rehearsal runs have seed 91.
10. looks_step0.py (6.2; 6.5), with the call of the second scorer: thresholds as the text says, nothing of the threshold search written; every score and every mark into sealed/ and nowhere else; looks.json outside sealed/ holds the loss on the fixed windows, the thresholds, the digest of the weights and the SHA-256 of every sealed file, and no score.
11. moves_step0.py (6.5; section 8; rulings 1, 6, 7 and 17): the one program that reads sealed/. It holds the two scorers against each other, writes the moves (every look of the long run less the end of the short run; the end of the long run less the end of the short run is the m of the rule), the spreads between eyes and between scans at the two ends and no mean, the rule of section 8 with the three fixed sentences word for word, and the digests of the sealed files. It prints no level.
12. start_run.sh and the watcher that writes beside.log (10.3), so that the operator can start the rehearsal and then the two runs detached from a shell, the short run first, at the niceness that the text gives, and a restart of the session does not stop them.
14. result_step0.py (9.2; 9.3): reads the files of the step outside sealed/ and nothing else; writes the result with the fixed sentences.
And the gate's point 11 (the rehearsal) in gate_step0.py.
The tests run on made-up input only: tiny made-up volumes and truths that are no eye, a training of a few hundred steps on them with ${TORCH_PYTHON} at nice 15 (seconds), made-up scores for the three cases of 8.2. Among them the tests that the text's point 15 names for your part: the list of what a look and the program of the moves may write outside sealed/ (no name of a score that a scorer gives stands in a file outside it); every role but the two is refused a path under sealed/; a run with N = 100 keeps weights after the steps 100 and 200; one set of weights saved under two names has one digest; a run with looks trains to the same weights as a run without, and a run that is cut and started again as well. Show, on your made-up input, one whole pass from a training with kept weights through two looks to the moves and the result, and say what each file held.
Your whole result: ${S}/build/trainings.json.`,
  { label: 'build:trainings', phase: 'Build', schema: WP_SCHEMA },
)
if (!trainings) return { lost: 'build:trainings', ground }

// ---------------------------------------------------------------------------------------------
phase('Read')

const readers = await parallel([
  () => agent(
    `${COMMON}
YOUR TASK: the reading that the text's 11.1 asks for before the first call of the gate: every changed copy and every new script, read by someone who did not write it, against the table of 2.3 and against the text, LINE BY LINE for the changed copies. You built none of it and you change nothing: you write under ${S}/read_lines only. The builders' results: ${S}/build/ground.json and ${S}/build/trainings.json.
1. The byte copies: every digest of COPIES.json taken again on both sides; no file of 3D-1 changed (hold the digests of the originals against what the text states).
2. The changed copies: for each, the diff against its original (make it yourself; do not trust CHANGES.md) read line by line: is every changed line asked by the text, and is anything changed that the text does not ask? The arguments of the three calls of checks_step0.py against lines 474 to 499 of the maker's checks.py, as the text asks.
3. The new scripts, each against its sections of the text, sentence by sentence: what it reads, what it writes, what it must never write. Follow every write: can a level of R on a development eye, a score of the threshold search, the L of a threshold of C4, or a score of a rule reach a file, a print or a log outside sealed/, by any path of the code (an exception message, a debug print, a record of arguments, a progress line)? Follow every open: can a file under 3D-1 be written, a closed place be opened, a field of the closed range be made into a path?
4. The gate, point by point against 11.2: could it pass while the thing it holds is wrong? The search of point 12 against the register's own pattern.
5. The fixed sentences (3.5, 5.2, 7.1, 7.2, 8.2, 9.3) word for word against the text.
6. Doubts about the text itself: a sentence that the code could not follow, and what the builders did instead. These go to the coordinator while an addendum is still possible.
Your whole result: ${S}/read_lines/read.json.`,
    { label: 'read:lines', phase: 'Read', schema: READ_SCHEMA },
  ),
  () => agent(
    `${COMMON}
YOUR TASK: to find out by trying whether the build holds what its text asks. You built none of it and you change nothing in the step's folder: you work on a COPY of the build under ${S}/read_faults (copy harness/, frozen/ and the scripts there; never run the step's own scripts in place, and never let a path of your copy point into the step's real folders), on made-up input only. The builders' results: ${S}/build/ground.json and ${S}/build/trainings.json.
1. Run every test of the build in your copy, with both Pythons as the text's 2.4 says, and the self-tests of the two scorers with the copies. Say what passed and how long it took.
2. One whole pass on made-up input of your own making (not the builders'): two or three made-up 'eyes' as tiny planted fields with known counts, their volumes as made-up arrays, the checks as far as they run on such input, the counts, stops.json, a rehearsal of three trainings of 200 steps, a 'short' and a 'long' run of a few hundred steps with looks, the moves and the result. Does every file that the text's 9.1 lists appear, and no other? Does the result hold what 9.2 says and nothing else?
3. PLANT FAULTS, one at a time, in your copy, and see whether a test or the gate notices each. At least these twenty: a look writes a score into looks.json; the program of the moves writes a mean beside a spread; a debug print of a score in the second scorer's call; a score of the threshold search kept in a file; C4 computed on a development scan; the L of a threshold of C4 kept; a field of 444001 to 444999 in the lists; a scan seed that is not 100 e + q; a training that reads a file of a development eye; a look that reads a held volume of a threshold eye; the option that keeps weights changes the order of the random draws of the training; the digest of the weights taken over the file and not over the tensors; a run that is cut and started again ends with other weights; the short run trained with another seed than the long run; the rule of section 8 reading a look inside the long run and not the end of the short run; a fixed sentence of 8.2 with a word changed; stops.json ending the plan on a failed check; the count of section 5 taking a voxel that the scan could not show; a write of a line into a log under 3D-1's folder; the gate passing without the design in writing. For each: what you changed, which test or gate point noticed it, or that nothing did.
4. Time and memory, measured on your made-up input and scaled with what the text says of the real sizes: seconds a step of training at nice 15, the memory of a training that would hold the 96 volumes and 16 truths of the text (make arrays of that size out of noise and hold them as the training does; one process; say the peak), the seconds of a look.
Remove your copy's large files when you are done (keep the scripts and the records). Your whole result: ${S}/read_faults/read.json.`,
    { label: 'read:faults', phase: 'Read', schema: READ_SCHEMA },
  ),
])
const lines = readers[0]
const faultsRead = readers[1]
if (!lines || !faultsRead) return { lost: 'a reader returned nothing', ground, trainings, lines, faultsRead }

// ---------------------------------------------------------------------------------------------
phase('Mend')

const mended = await agent(
  `${COMMON}
YOUR TASK: mend what two readers found in the build of the step. The builders' results: ${S}/build/ground.json and ${S}/build/trainings.json. The readers' results, in full: ${S}/read_lines/read.json (${lines.findings.length} findings, verdict '${lines.verdict}') and ${S}/read_faults/read.json (${faultsRead.findings.length} findings, verdict '${faultsRead.verdict}'). If a file ${S}/NOTE_FROM_THE_COORDINATOR_*.md exists, read it first: it holds the coordinator's word on doubts about the text and on findings that ask for it.
For every finding: make it again yourself first. If it is real, mend it in the smallest way that the text allows, and add or sharpen the test that would have noticed it (a planted fault that nothing noticed gets a test that notices it); if it is not real, say why in a sentence that the reader could check. A finding that can only be mended by changing the text is NOT mended by you: it goes to the coordinator as a doubt about the text, with the sentence and the words you would put. Then run every test of the build with both Pythons, and the one whole pass on made-up input.
Your whole result: ${S}/build/mend.json, finding by finding.`,
  { label: 'mend', phase: 'Mend', schema: WP_SCHEMA },
)
if (!mended) return { lost: 'mend', ground, trainings, lines, faultsRead }

const checked = await agent(
  `${COMMON}
YOUR TASK: the last look before the operator makes the first call of the gate and grows the first eye. You built and mended none of it and you change nothing; you write under ${S}/build_check only. The readers' findings: ${S}/read_lines/read.json and ${S}/read_faults/read.json. What the mender says it did: ${S}/build/mend.json.
1. Finding by finding: is it closed? Make it again. A finding that the mender called not real: is the reason right? A planted fault that nothing had noticed: plant it again in a copy of your own under ${S}/build_check and see that a test notices it now.
2. Every test of the build with both Pythons, and one whole pass on made-up input in a copy.
3. The state of the step's folder: no eye, no volume of an eye, no check or count of an eye, no training of an eye; sealed/ empty or absent; no file under 3D-1 changed (the digests of the text's section 2 on both sides); the grower clean at its commit with no compiled file; the digest of the text unchanged; nothing of the closed range in any name.
4. What the operator will do next, written as a list of exact commands in order (the first call of the gate; the 22 eyes each grown twice and the twelve networks of the second count; the cache; the checks with the control; the counts; stops.json; the second call of the gate; the rehearsal; the two runs; the looks; the moves; the result), each with what it writes, how long it takes by the text, and what to look at before going on. Do not run them.
5. The doubts about the text that the builders, the readers and the mender raised, in one list with the section of each: which need an addendum before the first eye is grown, and which can stand as said in the step's DISCLOSURES.md.
Your whole result: ${S}/build_check/check.json. Verdict: 'ready for the first call of the gate' or 'not ready', with the reasons.`,
  {
    label: 'check',
    phase: 'Mend',
    schema: {
      type: 'object',
      properties: {
        result_file: { type: 'string' },
        verdict: { type: 'string', enum: ['ready for the first call of the gate', 'not ready'] },
        reasons: { type: 'array', items: { type: 'string' } },
        in_three_sentences: { type: 'string' },
        findings_open: { type: 'array', items: { type: 'string' } },
        the_commands_of_the_operator: { type: 'array', items: { type: 'string' } },
        doubts_about_the_text: { type: 'array', items: { type: 'string' } },
        for_the_coordinator: { type: 'array', items: { type: 'string' } },
        not_checked: { type: 'array', items: { type: 'string' } },
        refused_by_a_safeguard: { type: 'string' },
      },
      required: ['result_file', 'verdict', 'reasons', 'in_three_sentences', 'findings_open', 'the_commands_of_the_operator', 'doubts_about_the_text', 'for_the_coordinator'],
    },
  },
)
if (!checked) return { lost: 'check', ground, trainings, lines, faultsRead, mended }

return { ground, trainings, lines, faultsRead, mended, checked }
}
