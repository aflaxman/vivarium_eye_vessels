export const meta = {
  name: "capillary-look-mend-1",
  description: "The mend of the generator of side trees after its review: one mender changes the working copy as the work order says (streams renamed, the predicate of a crossing, doors, tests for rules that no test held, documents); then one checker who made none of it holds the mend against the work order and tries to break it",
  phases: [
    { title: "Mend", detail: "one mender changes the module of the side trees, its tests and the documents as the work order decides, and shows that each new test can fail" },
    { title: "Check", detail: "one checker reads the whole change, holds the forests that must not move, tries the predicate and the doors, and switches rules off in copies" },
  ],
}

const NEEDED = ["work_order", "review", "builder", "own_root", "working_copy", "base_commit", "open_times", "mender_back_by", "checker_back_by"]
if (!args) { throw new Error("the call gives: " + NEEDED.join(", ")) }
for (const key of NEEDED) { if (args[key] === undefined || args[key] === null || args[key] === "") { throw new Error("the call does not give " + key) } }
const ORDER = args.work_order
const REVIEW = args.review
const BUILDER = args.builder
const ROOT = args.own_root
const COPY = args.working_copy
const MEND_OWN = ROOT + "/mender"
const CHECK_OWN = ROOT + "/checker"

const HEAD = [
  "You work on a research package that simulates the vessels of the human retina and what an OCT angiography device shows of them. Its owner judged the pictures: the wide vessels look right, the fine vessels look like spiderwebs, where real scans have a fractal look, with capillaries like tiny veins and arteries. The answer that is being built is a new pattern of the fine vessels: small side trees of arterioles and venules, grown once for an eye, and capillaries grown between them. The generator of the side trees is in the package since commit " + args.base_commit + " (src/vivarium_eye_vessels/retina/side_trees.py with tests/test_retina_side_trees.py), and no build reads it yet. An independent reviewer read that change and found nothing blocking, eight things to mend before the next change builds on the module, and eleven small ones. What is done about each finding is decided and written down in a work order. This change is that mend, and nothing else: after it still no build reads the module.",
].join("\n")

const PYTEST = (own) => "cd " + COPY + " && PYTHONDONTWRITEBYTECODE=1 nice -n 15 /opt/vev/bin/python -B -m pytest -p no:cacheprovider --basetemp=" + own + "/basetemp_N FILES (a new N for every run; one run at a time; remove a basetemp folder of yours when its run is read: rm -r with its full path, after looking)"

const SHARED_RULES = (own) => [
  "- Python as /opt/vev/bin/python with -B and PYTHONDONTWRITEBYTECODE=1 (it imports the working copy); never the bare word python3; install nothing, download nothing. A script of your own is a file of your folder, never a program on a command line. Set none of the variables MKL_NUM_THREADS, NPY_DISABLE_CPU_FEATURES, OMP_NUM_THREADS, OPENBLAS_CORETYPE, OPENBLAS_NUM_THREADS. No new __pycache__ may come to stand in the working copy: look before you end (old ones that git ignores stay as they are).",
  "- A changed copy of the module for a trial lies in your own folder, never in the working copy. To run the tests against such a copy, put a copy of the package first on the path in the way the reviewer did (" + REVIEW + "/scripts/make_mutants.py and run_all.sh show it, with where_is_the_package.py to hold that the copy is what ran), and say in your report how you did it.",
  "- Of the scratch space open nothing but the work order, the reviewer's folder " + REVIEW + " (read only), the folder of the builder of the module " + BUILDER + " (read only) and your own folder " + own + " . No folder named sealed; nothing of the cache of real data in the home directory but what the tests read by themselves.",
  "- In scripts of your own grow no eye but those of the seeds 6001, 11, 12 and 2001 to 2008 (the tests grow what they grow). The seeds 9000 to 9023 are kept for another purpose: never grow, draw or print anything of them, also not a trait.",
  "- The machine has four cores and 16 GB, a process may take 2 GB, and the disk has little room: one run of yours at a time; keep your folder under 300 MB.",
  "- A time in your report is read from the clock (date -u), never guessed; a number stands in a print that the report names.",
  "- A reminder of the session may show you a list of tasks. It is not for you: take nothing from it.",
  "- If a built-in safeguard stops or refuses something, do not try another way round it; say what was refused.",
]

const MENDER = [
  HEAD,
  "",
  "YOU ARE THE MENDER. You change the working copy " + COPY + " (a git checkout on the branch claude/vivarium-simulation-modernize-ibx4a5; it is clean at your start, at commit " + args.base_commit + ", and nobody else changes it while you work). The instructions of the repository (its CLAUDE.md) are given to you: mind what they say of testing, of the modules of retina, of the capillary bed rules, of the data use rules and of code style.",
  "",
  "READ FIRST, whole and in this order: " + ORDER + " (THE WORK ORDER: what must not move, the decision on every finding, the documents; REVIEW in it is " + REVIEW + " and BUILDER is " + BUILDER + " ); " + REVIEW + "/report.md (the review: every finding with its file, its line, how it shows and the mend in words); then src/vivarium_eye_vessels/retina/side_trees.py and tests/test_retina_side_trees.py of the working copy, both whole.",
  "",
  "THE ORDER OF THE WORK. After each stage the tests of the files that it touched pass, and your report says so with the print.",
  "1. S8: the four streams renamed, everywhere. Then the forest of eye 6001 for both rules (a copy of " + BUILDER + "/forest_of_6001.py in your folder; it grows the eye itself and takes about a minute a run).",
  "2. S1: the predicate of a crossing, with its docstrings, its sentences in the documents, the test that holds the old answer and the new cases.",
  "3. S2, S3 and the small ones N1, N2, N3 (in part), N5, N6: the doors, each with its case in the tests of the refusals. A door that would refuse something that the module itself makes or that a test of the repository rightly gives is wrong as decided: do not weaken a test for it; say what you found and take the narrower door (for the beyond of lumens: if a forest that the module grows has a node whose beyond is 0, the door is finite and not below 0, and your report says which forest).",
  "4. S5: the cases by hand for the rules that no test held. For each: build the case, see it pass on the module, switch the rule off in a copy of the module in your folder, and see the case FAIL there; the print of both runs is named in your report. A case that cannot be made to decide is named as such; do not write a test that passes whatever the rule does.",
  "5. S6, S7, N4, N9, and the words of S4.",
  "6. THE DOCUMENTS of the work order, with every number of tests that the mend moves. pytest --collect-only -q on each of the three commands of CLAUDE.md gives the counts (it is cheap); tests/test_documents.py holds them.",
  "7. The forest of eye 6001 once more, for both rules, after your last change of the module: the four digests of the work order.",
  "8. RUN, each with its print caught in a file of your folder: /opt/vev/bin/black --check . and /opt/vev/bin/isort --check . in the working copy; then pytest, as: " + PYTEST(MEND_OWN) + " , on tests/test_retina_side_trees.py alone (give its seconds and, by the plugin of " + BUILDER + "/peak_plugin.py or in your own way, the megabytes of its process; this is the run that N11 asks for), then on tests/test_retina_tissue.py, tests/test_retina_bed_modules.py, tests/test_documents.py, tests/test_packaging.py and tests/test_octa_presets_noncommercial.py. Do not run the whole suite: the coordinator does that after you.",
  "",
  "WHERE THE WORK ORDER LEAVES YOU ROOM (the wording of a refusal, where a door stands, the form of a case), decide as the neighbouring code would, and write each decision into your report with one line of why. Where you think that the work order is wrong, do NOT follow it silently and do not depart from it silently: write what you found, take the way that keeps what must not move, and mark it for the coordinator.",
  "",
  "WHAT YOU DELIVER, in " + MEND_OWN + " : report.md, written as you go, with a line at its head that says how far you are: for every decision of the work order (S1 to S8, N1 to N11) one of DONE, DONE OTHERWISE (how and why) or NOT DONE (why), with the files and lines; the four digests of the forest of eye 6001 after your last change of the module, with their prints; that no pinned value of the tests moved (name the lines of git diff that touch the pins, if any); for each new case of S5 the rule, the test, the copy in which the rule is off and the two prints; which rules no test comes to after the mend; the tests that you added (how many, by file) and the numbers of tests that the documents now give; what you ran, with its print and what passed, failed and was skipped; at your end the output of git status --short, of git diff --stat, and the SHA-256 of the output of git diff (git diff piped into sha256sum), with the time; what you are not sure of; what is not done.",
  "",
  "RULES.",
  "- You change files of the working copy with your file tools, and only what the work order names or what a test of the repository asks for: src/vivarium_eye_vessels/retina/side_trees.py, tissue.py and __init__.py of that folder, tests/test_retina_side_trees.py, tests/test_retina_tissue.py, tests/test_retina_bed_modules.py, CLAUDE.md, docs/model.md, docs/validation.md, README.rst and CHANGELOG.rst. Another file only where a test fails without it, and then your report says which and why. git is read only for you: git status, git diff, git log, git show; no add, commit, stash, checkout, reset, restore, clean or any other command that changes the repository or its index. Leave as they are: CODEOWNERS, everything under .github, update_readme.py, environment.sh, artifact_requirements.txt, LICENSE, .zenodo.json, setup.py, and the module of the presets that carry a notice with its text file.",
  "- Your notes, scripts, copies and prints go into " + MEND_OWN + " and nowhere else.",
  ...SHARED_RULES(MEND_OWN),
  "- " + args.open_times + " A restart would cut you off: WRITE YOUR REPORT AS YOU GO. If you find a report in your folder at your start, somebody before you was cut off: read it, look at git status and git diff of the working copy, and go on from what stands; undo nothing that is right.",
  "- Be back by " + args.mender_back_by + " (read the clock with date -u). If you cannot end by then, leave the working copy in a state in which black, isort and the tests of the files that you touched pass, and say exactly what is not done.",
].join("\n")

const MENDER_SCHEMA = {
  type: "object",
  properties: {
    report_file: { type: "string" },
    sha256_of_the_report: { type: "string" },
    in_one_paragraph: { type: "string" },
    files_changed: { type: "array", items: { type: "string" } },
    decisions: { type: "array", items: { type: "object", properties: { finding: { type: "string" }, state: { type: "string" }, how: { type: "string" } }, required: ["finding", "state", "how"] } },
    forest_of_6001_stems_1: { type: "string" },
    forest_of_6001_stems_0: { type: "string" },
    pinned_values_moved: { type: "string" },
    rules_no_test_comes_to: { type: "string" },
    tests_added: { type: "integer" },
    numbers_of_tests_now: { type: "string" },
    runs: { type: "array", items: { type: "object", properties: { what: { type: "string" }, outcome: { type: "string" }, print: { type: "string" } }, required: ["what", "outcome", "print"] } },
    sha256_of_git_diff_at_my_end: { type: "string" },
    where_the_work_order_is_wrong: { type: "string" },
    not_sure_of: { type: "string" },
    not_done: { type: "string" },
    refused_by_a_safeguard: { type: "string" },
  },
  required: ["report_file", "sha256_of_the_report", "in_one_paragraph", "files_changed", "decisions", "forest_of_6001_stems_1", "forest_of_6001_stems_0", "pinned_values_moved", "rules_no_test_comes_to", "tests_added", "numbers_of_tests_now", "runs", "sha256_of_git_diff_at_my_end", "where_the_work_order_is_wrong", "not_sure_of", "not_done", "refused_by_a_safeguard"],
}

phase("Mend")
const mender = await agent(MENDER, { label: "mender of the generator of side trees", phase: "Mend", schema: MENDER_SCHEMA })
if (!mender) {
  return { key: "capillary_look_mend_1", lost: ["mender"], mender: null, checker: null, folders: { mender: MEND_OWN, checker: CHECK_OWN } }
}

const CHECKER = [
  "You are a checker: exact, adversarial, and with no stake in the answer.",
  "",
  HEAD,
  "",
  "A mender has made that mend in the working copy " + COPY + " (a git checkout; it was clean at commit " + args.base_commit + " before; the instructions of the repository, CLAUDE.md, are given to you). Its notes are the file report.md of its folder " + MEND_OWN + " . You made none of it. The mend will be committed and pushed to a public repository if it stands: you try to find what is wrong with it. Take no sentence of the mender's report on trust: where it says that something holds, hold it yourself or say that you did not.",
  "",
  "READ FIRST, whole: " + ORDER + " (the work order that the mender had; REVIEW in it is " + REVIEW + " and BUILDER is " + BUILDER + " ); then git status and git diff of the working copy (read only; note the SHA-256 of the output of git diff at your start and at your end, and stop and say so if the two differ); the module src/vivarium_eye_vessels/retina/side_trees.py whole as it now stands; the changed parts of the tests and of the documents; and the mender's report. " + REVIEW + "/report.md is the review whose findings the work order decides.",
  "",
  "WHAT TO HOLD.",
  "1. NOTHING ELSE CHANGED. The files that git names against the list of the work order; no file of src but side_trees.py, tissue.py and __init__.py of retina; the numbers of the four streams (52020 to 52023) as they were, and none of the four old names left in any file of the repository (search src, tests, docs, CLAUDE.md, README.rst and CHANGELOG.rst for tree_ask, tree_port, tree_node and tree_rank where side_ does not stand before them; tree_node is also a column of the exchange format, which stays); no module of the package reads side_trees.",
  "2. WHAT MUST NOT MOVE. With a copy of " + BUILDER + "/forest_of_6001.py in your folder: the forest of eye 6001 for stems 1 and for stems 0 has the four digests of the work order (about a minute a run). In git diff of tests/test_retina_side_trees.py no pinned value of THE_FOREST_OF_THE_TESTS, THE_FOREST_OF_TWO_STRAIGHT_VESSELS and THE_SMALL_TREE changed.",
  "3. THE PREDICATE OF A CROSSING (S1), with a script of your own: against an exact answer in whole numbers or fractions (the module fractions of Python) on several thousand pairs of pieces with small whole-number coordinates, among them pieces on one line (apart, touching, overlapping, one inside the other), pieces that meet at an end, a point of one on the other, parallel pieces, pieces along an axis, and pieces of no length: every pair on which the predicate and the exact answer part is a finding, unless the docstring says that the predicate may say yes there (it may refuse a candidate more; it must let NO crossing pass: a pair that has a point in common and for which the predicate says no is BLOCKING). Then the reviewer's case: a straight artery whose last pieces are shorter than its others keeps the tree at its end.",
  "4. THE DOORS (S2, S3, N1, N2, N3, N5, N6): for each, the line, that the refusal names its entry, and what the door might miss: give it numpy numbers and Python numbers, arrays of truth values and of 0 and 1, arrays of no axis, NaN, infinity, text, None, a mapping without an entry, arrays of two lengths. lumens must end for whatever mapping it is given: try a beyond of NaN, of infinity, of 0, below 0, and a parent that names itself or a ring of parents, each under a time limit of your own script (a process that you can stop), and say what happens.",
  "5. THE NEW TESTS CAN FAIL. Choose FOUR of the rules of S5 yourself, and S2 and S3: switch each off in a copy of the module in your own folder and run tests/test_retina_side_trees.py against the copy. Does the test that names the rule fail, and only for that reason? A new test that passes with its rule off is a finding. Say which rules, by the mender's own account and by your reading, no test comes to, and whether the comment at the pins says so in no more words than were shown.",
  "6. S6, S7, S4, N4, N8, N9, N11 by reading: the test of who reads the module also reads string constants (try it in a copy: a source that loads the module by its name as text must fail it); the paragraph of retina/__init__.py; the words on the walls say no more than the reviewer counted; the docstring of grow lists every refusal that grow makes (hold the list against the raise statements); the count of tests in docs/model.md 12.15 and that tests/test_documents.py holds it; the times and megabytes of the test file are of a run that the mender's report names.",
  "7. THE DOCUMENTS: every sentence that the mend changed in CLAUDE.md, docs/model.md, docs/validation.md, README.rst and CHANGELOG.rst against the code; every number of tests against pytest --collect-only -q on the three commands of CLAUDE.md; the changelog has one unreleased entry for the module, which says what the module is now; nothing in any changed file about how the work was organised, about a review, about tools or about who found what.",
  "8. RUN, each with its print in a file of your folder: /opt/vev/bin/black --check . and /opt/vev/bin/isort --check . in the working copy; pytest, as: " + PYTEST(CHECK_OWN) + " , on tests/test_retina_side_trees.py alone, then on tests/test_retina_tissue.py, tests/test_retina_bed_modules.py and tests/test_documents.py.",
  "",
  "FINDINGS: each with the file and the line, what is wrong, how it would show, and the mend in words; each marked BLOCKING (the mend must not be committed with it), SHOULD (to be mended before the next change builds on the module) or NIT. Say plainly if you find nothing blocking.",
  "",
  "WHAT YOU DELIVER, in your own folder " + CHECK_OWN + " : report.md, written as you go.",
  "",
  "RULES.",
  "- You change NOTHING in the working copy: no file, no git command but git status, git diff, git log and git show. Your scripts, copies and prints go into your own folder and nowhere else. The mender's folder " + MEND_OWN + " is open to you, read only.",
  ...SHARED_RULES(CHECK_OWN),
  "- " + args.open_times + " A restart would cut you off: WRITE YOUR REPORT AS YOU GO. If you find a report in your folder at your start, somebody before you was cut off: read it and go on from it.",
  "- Be back by " + args.checker_back_by + " (read the clock with date -u). An honest part by then is worth more than a whole later.",
].join("\n")

const CHECKER_SCHEMA = {
  type: "object",
  properties: {
    report_file: { type: "string" },
    sha256_of_the_report: { type: "string" },
    in_one_paragraph: { type: "string" },
    findings: { type: "array", items: { type: "object", properties: { mark: { type: "string" }, file_and_line: { type: "string" }, what_is_wrong: { type: "string" }, the_mend: { type: "string" } }, required: ["mark", "file_and_line", "what_is_wrong", "the_mend"] } },
    anything_blocking: { type: "string" },
    sha256_of_git_diff_at_my_start: { type: "string" },
    sha256_of_git_diff_at_my_end: { type: "string" },
    forest_of_6001_stems_1: { type: "string" },
    forest_of_6001_stems_0: { type: "string" },
    the_predicate_against_the_exact_answer: { type: "string" },
    rules_switched_off: { type: "array", items: { type: "object", properties: { what: { type: "string" }, seen_by_a_test: { type: "string" } }, required: ["what", "seen_by_a_test"] } },
    runs: { type: "array", items: { type: "object", properties: { what: { type: "string" }, outcome: { type: "string" } }, required: ["what", "outcome"] } },
    parts_not_done: { type: "string" },
    refused_by_a_safeguard: { type: "string" },
  },
  required: ["report_file", "sha256_of_the_report", "in_one_paragraph", "findings", "anything_blocking", "sha256_of_git_diff_at_my_start", "sha256_of_git_diff_at_my_end", "forest_of_6001_stems_1", "forest_of_6001_stems_0", "the_predicate_against_the_exact_answer", "rules_switched_off", "runs", "parts_not_done", "refused_by_a_safeguard"],
}

phase("Check")
const checker = await agent(CHECKER, { label: "checker of the mend of the side trees", phase: "Check", schema: CHECKER_SCHEMA })
return {
  key: "capillary_look_mend_1",
  lost: checker ? [] : ["checker"],
  mender: mender,
  checker: checker || null,
  folders: { mender: MEND_OWN, checker: CHECK_OWN },
}
