export const meta = {
  name: 'capillary-base-small-fixes',
  description: 'The small fixes that the last check of the capillary base asked for, on a side branch of the development branch, then an independent check',
  phases: [
    { title: 'Fix', detail: 'one defect of a measurement and three missing tests' },
    { title: 'Check', detail: 'independent: the fixes hold, nothing else changed, tests and formatting' },
  ],
}

const N = args.scratch
const REPO = '/home/user/vivarium_eye_vessels'
const WT = N + '/wt/cap_fix'
const FINAL = N + '/final_cap'

const TRAILERS = `Commit messages are in the imperative, say what changed and why, and end with exactly these two lines:
[Left out of this copy: the line that names the co-author of a commit.]
Claude-Session: https://claude.ai/code/session_01U4Qk2Zw65JYjTrDCWeGrpE`

const CONTEXT = `THE SITUATION
The package vivarium_eye_vessels (repository ${REPO}; read its CLAUDE.md first) has just taken in the base for depth and capillary beds: the development branch claude/vivarium-simulation-modernize-ibx4a5 stands at commit 6acab4b and is pushed. The last independent check of that base (its scripts and logs: ${FINAL}/scripts, ${FINAL}/out) found the merge sound (1,362 tests pass, no existing output changes) and asked for four small things, all in src/vivarium_eye_vessels/vnv/capillary_anatomy.py and tests/test_vnv_capillary_anatomy.py, none touching an existing output:

1. A DEFECT. capillary_anatomy.lengths_about_the_zone divides what it finds in a band by the area of the whole band on the 2 mm picture about the fovea, also where the network holds only part of that picture, and says no word. On a field of 1.0 mm at the fovea with a margin of 0.1 mm (it holds x and y from -0.6 to 0.6), with a closed ring at 0.3 mm and a circle of capillaries at 0.55 mm, the band 200 to 600 um is given 1.757 mm2 and 1.97 mm per mm2; the network holds 0.657 mm2 of that band, where the density is 5.26. The standard fields are not affected (any field whose side plus margins is 2 mm or more holds the picture). It is the same kind of wrong number without a word that an earlier finding was about, which the fix before this one settled for the other functions by REFUSING with a ValueError that names place and field (see how bed_lengths, pathways, circle_crossings and avascular_zone do it now, and the decorator that guards them). Remedy: count the area of a band only where the picture lies in field and margin, or refuse a band that reaches beyond what the network holds; choose the one that is consistent with how the neighbouring functions answer, say which in the docstring, and add a test with a hand-drawn network on a field of 1 mm that fails on the code as it is. If targets read this function (B1, B2), their texts must still say what is measured.
2. THREE RULES OF THE NEW CODE THAT NO TEST HOLDS (the code is right in all three; one small hand-drawn network each): (a) flow_balance leaves out a root of the node table also where TWO pieces leave it (the central artery on a field at the nerve head); the check's mutant left a root out only where one piece ends and no test noticed. (b) collecting_venules gives per_mm2 as NaN for a ring that lies in field and margin but not in the field; a mutant that gave a number there passed. (c) the avascular zone needs the fovea WITH 0.1 mm about it in the field, not the foveal point alone; a mutant that asked for the point alone passed. The log of those mutants: ${FINAL}/out/mutants_new.log.
Also, a sentence for a docstring: flow_balance finds a root as a node of the node table at which no drawn piece arrives, which relies on the format's rule that a drawn piece runs from the side of its parent (interchange.validate enforces it): say so.

RULES
- Work only in the git worktree ${WT} (branch wip/cap-small-fixes, made from 6acab4b). Never touch the checkout at ${REPO}, never push, never create a pull request.
- Change only src/vivarium_eye_vessels/vnv/capillary_anatomy.py and tests/test_vnv_capillary_anatomy.py, and a document only where a count or a statement in it becomes wrong by your change (CLAUDE.md and README.rst state the number of tests; docs/validation.md and docs/model.md describe the measurements; CHANGELOG.rst): search for the numbers you change.
- No existing output of the package may change. Type hints on every function; black with line length 94 and isort with the black profile (/opt/vev/bin/black, /opt/vev/bin/python -m isort); sparse comments; plain words; nothing about how the work was organised, no name of a development tool or an AI product in code, tests or documents.
- ${TRAILERS}
- Python: cd ${WT} && PYTHONPATH=${WT}/src SDL_VIDEODRIVER=dummy MPLBACKEND=Agg nice -n 15 /opt/vev/bin/python -m pytest ... The machine has four cores shared by about ten jobs, network trainings among them that have priority: one process at a time, always at nice 15, nothing that loads PyTorch.
- Put nothing that identifies a person or this project into any web request; you should need none.`

const FIX_SCHEMA = {
  type: 'object',
  properties: {
    branch: { type: 'string' },
    commit: { type: 'string' },
    files_changed: { type: 'array', items: { type: 'string' } },
    what_was_done: { type: 'array', items: { type: 'object', properties: { item: { type: 'string' }, change: { type: 'string' }, test: { type: 'string' }, fails_on_the_old_code: { type: 'boolean' } }, required: ['item', 'change', 'test', 'fails_on_the_old_code'] } },
    counts: { type: 'string', description: 'tests in the changed file and in the whole suite before and after; every document number that was changed' },
    tests_run: { type: 'string' },
    departures: { type: 'array', items: { type: 'string' } },
  },
  required: ['branch', 'commit', 'files_changed', 'what_was_done', 'counts', 'tests_run', 'departures'],
}

const CHECK_SCHEMA = {
  type: 'object',
  properties: {
    head: { type: 'string' },
    items: { type: 'array', items: { type: 'object', properties: { item: { type: 'string' }, how_checked: { type: 'string' }, holds: { type: 'boolean' }, remark: { type: 'string' } }, required: ['item', 'how_checked', 'holds', 'remark'] } },
    nothing_else_changed: { type: 'string' },
    existing_outputs_unchanged: { type: 'string' },
    whole_suite: { type: 'string' },
    formatting: { type: 'string' },
    documents: { type: 'string', description: 'every count and statement of the documents that the change touches, held against the code' },
    new_findings: { type: 'array', items: { type: 'string' } },
    verdict: { type: 'string', enum: ['ready to merge', 'ready with small fixes', 'not ready'] },
    reasons: { type: 'string' },
  },
  required: ['head', 'items', 'nothing_else_changed', 'existing_outputs_unchanged', 'whole_suite', 'formatting', 'documents', 'new_findings', 'verdict', 'reasons'],
}

phase('Fix')
const fixed = await agent(
  `${CONTEXT}

YOUR TASK: make the four small fixes. First make the worktree: cd ${REPO} && git worktree add -b wip/cap-small-fixes ${WT} 6acab4b (if it exists already, a colleague was cut off: read git log and git status there and continue).
For each item: read the function and its neighbours, write the test first on a hand-drawn network (the test file has helpers for such networks: use them), see it fail on the code as it is where the item says the code is wrong (item 1) or see a mutant of the code pass without your test and fail with it (items 2a to 2c: make the mutant in a scratch copy under ${N}/cap_fix_work/, never in the worktree), then change the code (item 1 only) and see the test pass. Run the whole test file (about 3 minutes), black and isort on the two files, and the test of the documents' counts (tests/test_packaging.py and whatever test holds the number of tests stated in CLAUDE.md and README.rst: find it). Commit once on wip/cap-small-fixes.
Return the structured summary.`,
  { label: 'fix:small', phase: 'Fix', schema: FIX_SCHEMA },
)

phase('Check')
const checked = await agent(
  `${CONTEXT}

YOUR TASK: check, independently, the small fixes a colleague made on the branch wip/cap-small-fixes (worktree ${WT}). The colleague's summary, for orientation only and not to be trusted: ${JSON.stringify(fixed)}

Work on a clone of the branch under ${N}/cap_fix_check/ (git clone --no-hardlinks ${REPO} then check out the branch's head; do not run anything inside ${WT} or ${REPO}).
1. Each of the four items: read the change; make the old behaviour again in a scratch copy and see the new test fail on it (item 1: the old code; items 2a to 2c: the mutants of ${FINAL}/out/mutants_new.log and one more of your own per item); try two or three inputs near the edge that the colleague's test does not have (item 1: a field that holds the picture exactly, one that holds all but a sliver, a field far from the fovea; a band wholly outside).
2. Nothing else changed: git diff 6acab4b..HEAD lists only the allowed files; the diff of each is what the items need and no more; the commit message ends with the two required lines.
3. No existing output changes: the functions touched are measurements that nothing else in the package imports (check that with git grep); grow one eye (seed 11 on the coarse plexus of the test file) and write one small dataset (vessel_dataset for seed 2001, one field) from the clone and from a clone of 6acab4b, and compare the bytes.
4. The whole suite once on the head (nice -n 15; 25 to 35 minutes on this machine as it is): count passed, failed, skipped; the count must be what the documents state after the change. black --check and isort --check on the repository; the reStructuredText check of README.rst and CHANGELOG.rst if they changed (docutils is in /opt/vev).
5. The documents: every number and sentence that the change touches (count of tests in CLAUDE.md, README.rst, CHANGELOG.rst, docs/validation.md; the description of the measurement in docs/model.md or docs/validation.md) held against the code.
Verdict: ready to merge, ready with small fixes, or not ready, with reasons. If you find a fault, describe the fix exactly; do not commit anything.`,
  { label: 'check:small', phase: 'Check', schema: CHECK_SCHEMA },
)

return { fixed, checked }
