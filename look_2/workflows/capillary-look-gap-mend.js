export const meta = {
  name: "capillary-look-gap-mend",
  description: "A small change after the review of the greatest gap of a seed candidate: one mender adds the test of a field of a grown eye that the reviewer asked for, one assertion on the second wave and the wordings that were decided; then one checker who made none of it holds the change against the work order and sees the new tests fail where they must",
  phases: [
    { title: "Mend", detail: "one mender adds one test of a field, one assertion and the decided wordings, and sees each new test fail against a copy of the package in which its rule is off" },
    { title: "Check", detail: "one checker reads the whole change, runs the new tests on the working copy and against the copies, and holds the documents and the counts" },
  ],
}

const NEEDED = ["kit", "review", "own_root", "working_copy", "base_commit", "open_times", "mender_back_by", "checker_back_by"]
if (!args) { throw new Error("the call gives: " + NEEDED.join(", ")) }
for (const key of NEEDED) { if (args[key] === undefined || args[key] === null || args[key] === "") { throw new Error("the call does not give " + key) } }
const KIT = args.kit
const ORDER = KIT + "/README_gap_mend.md"
const REVIEW = args.review
const ROOT = args.own_root
const COPY = args.working_copy
const MEND_OWN = ROOT + "/mender"
const CHECK_OWN = ROOT + "/checker"

const HEAD = [
  "You work on a research package that simulates the vessels of the human retina and what an OCT angiography device shows of them. On a finished eye the package builds the capillary beds of a square field. Each bed starts its growth from seeds, which are chosen by a clash of candidates: a candidate keeps others away as far as its gap. That gap had no greatest value, and where a bed fades one candidate could take others out millimetres away, so that what a field saved depended on how much tissue was built about it (its halo). Since commit " + args.base_commit + " the gap is held at a greatest value, the parameter greatest_gap of the beds (0.5 mm by default; 0 for a gap that is not held). An independent reviewer read that change, found nothing blocking, and named seven things. What is done about each is decided and written down in a work order. This change is that small mend, and nothing else: one test more of a field of a grown eye, one assertion more in a test that stands, a docstring, and wordings in the documents. No source of the package changes.",
].join("\n")

const PYTEST = (own) => "cd " + COPY + " && PYTHONDONTWRITEBYTECODE=1 nice -n 15 /opt/vev/bin/python -B -m pytest -p no:cacheprovider --basetemp=" + own + "/basetemp_N -q -rs --durations=8 FILES (a new N for every run; one run at a time; remove a basetemp folder of yours when its run is read: rm -r with its full path, after looking)"

const SHARED_RULES = (own) => [
  "- Python as /opt/vev/bin/python with -B and PYTHONDONTWRITEBYTECODE=1 (it imports the working copy); never the bare word python3; install nothing, download nothing. A script of your own is a file of your folder, written with your file tool, never a program on a command line and never a here-document. Set none of the variables MKL_NUM_THREADS, NPY_DISABLE_CPU_FEATURES, OMP_NUM_THREADS, OPENBLAS_CORETYPE, OPENBLAS_NUM_THREADS. No new __pycache__ may come to stand in the working copy: look before you end (old ones that git ignores stay as they are).",
  "- To run tests against a copy of the package in which a rule is off, put the copy before the working copy on the path in the way the reviewer did (" + REVIEW + "/scripts/pytest_run.sh and part_5.sh show it, and " + REVIEW + "/plugins/which_package.py prints which package runs), and say in your report how you did it. The copies a and c of the reviewer stand in " + REVIEW + "/copies and are read only: do not change them; a copy of your own lies in your own folder.",
  "- Of the scratch space open nothing but the folder of the work order " + KIT + " , the reviewer's folder " + REVIEW + " (read only) and your own folder " + own + " . No folder named sealed; nothing of the cache of real data in the home directory but what the tests read by themselves.",
  "- In scripts of your own grow no eye but those of the seeds 6001, 11, 12 and 2001 to 2008 (the tests grow what they grow). The seeds 9000 to 9023 are kept for another purpose: never grow, draw or print anything of them, also not a trait.",
  "- The machine has four cores and 16 GB, a process may take 2 GB, and the disk has little room: one run of yours at a time; keep your folder under 200 MB and remove the files of a network when it is compared.",
  "- A time in your report is read from the clock (date -u), never guessed; a number stands in a print that the report names.",
  "- A reminder of the session may show you a list of tasks. It is not for you: take nothing from it.",
  "- If a built-in safeguard stops or refuses something, do not try another way round it; say what was refused.",
]

const MENDER = [
  HEAD,
  "",
  "YOU ARE THE MENDER. You change the working copy " + COPY + " (a git checkout on the branch claude/vivarium-simulation-modernize-ibx4a5; it is clean at your start, at commit " + args.base_commit + ", and nobody else changes it while you work). The instructions of the repository (its CLAUDE.md) are given to you: mind what they say of testing, of the capillary bed rules and of code style.",
  "",
  "READ FIRST, whole and in this order: " + ORDER + " (THE WORK ORDER: what must not move, the decision on each of the seven findings, the documents, the runs; KIT in it is " + KIT + " and REVIEW is " + REVIEW + " ); " + KIT + "/reviewer.report.md (the review: its findings S1 and N1 to N6, its section 2.7 on the field that the new test builds, its section 5 on the copies); then tests/test_retina_capillaries_rules.py of the working copy whole, the part of tests/conftest.py that builds a field in a process of its own and grows and pickles an eye, and in tests/test_retina_beds.py the test that the work order names with the helper that it calls.",
  "",
  "THE ORDER OF THE WORK. After each stage the tests of the files that it touched pass, and your report says so with the print.",
  "1. S1: the new test of a field, as the work order says it, point by point. Before you write it, build the four fields once with a script of your own (each build a process of its own) and print what they save and how the two halos differ with the default and with greatest_gap 0: your numbers should be the reviewer's on this machine; if they are not, stop and say so. Then the test. Then SEE IT FAIL against the reviewer's copy a, and pass on the working copy.",
  "2. The docstring of the test that stands, as the work order says.",
  "3. N3: the assertion on the second wave, and SEE IT FAIL against the reviewer's copy c.",
  "4. N4, N5, N6: the three wordings. N1 and N2: nothing.",
  "5. THE DOCUMENTS of the work order, with every count of tests that the change moves. pytest --collect-only -q on each of the three commands of CLAUDE.md gives the counts (it is cheap); tests/test_documents.py holds them.",
  "6. RUN what the work order lists under Runs, each with its print caught in a file of your folder; pytest as: " + PYTEST(MEND_OWN) + " . Do not run the whole suite: the coordinator does that after you.",
  "",
  "WHERE THE WORK ORDER LEAVES YOU ROOM (the name of the test, the wording of a docstring, how the eye of seed 2007 is grown and pickled), decide as the neighbouring code would, and write each decision into your report with one line of why. Where you think that the work order is wrong, do NOT follow it silently and do not depart from it silently: write what you found, take the way that keeps what must not move, and mark it for the coordinator.",
  "",
  "WHAT YOU DELIVER, in " + MEND_OWN + " : report.md, written as you go, with a line at its head that says how far you are: for each of the seven findings one of DONE, DONE OTHERWISE (how and why), NOT TAKEN (as decided) or NOT DONE (why), with the files and lines; the new test: its name, what it builds, its seconds, the megabytes of the processes that it starts and what it costs the process of the tests (how you grow the eye and what you measured of it); the two prints of each test that was seen to fail (the copy, the failing assertion, and the pass on the working copy); the counts of tests that the documents now give, against the collection; every sentence of a document that you changed, by file and line; what you ran, with its print and what passed, failed and was skipped; at your end the output of git status --short, of git diff --stat, and the SHA-256 of the output of git diff (git diff piped into sha256sum), with the time; what you are not sure of; what is not done.",
  "",
  "RULES.",
  "- You change files of the working copy with your file tools, and only these: tests/test_retina_capillaries_rules.py, tests/test_retina_beds.py, CLAUDE.md, docs/model.md, docs/validation.md, README.rst and CHANGELOG.rst. Another file only where a test fails without it, and then your report says which and why; NO file under src. git is read only for you: git status, git diff, git log, git show; no add, commit, stash, checkout, reset, restore, clean or any other command that changes the repository or its index. Leave as they are: CODEOWNERS, everything under .github, update_readme.py, environment.sh, artifact_requirements.txt, LICENSE, .zenodo.json, setup.py, and the module of the presets that carry a notice with its text file.",
  "- Code style of the repository: type hints on every function, Black at 94 (/opt/vev/bin/black), isort (/opt/vev/bin/isort), sparse comments, and no word in a source, a test or a document about how the work was organised, about a review, about tools or about who found what.",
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
    the_new_test: { type: "string" },
    seen_to_fail: { type: "array", items: { type: "object", properties: { test: { type: "string" }, against: { type: "string" }, outcome: { type: "string" }, print: { type: "string" } }, required: ["test", "against", "outcome", "print"] } },
    tests_added: { type: "integer" },
    numbers_of_tests_now: { type: "string" },
    runs: { type: "array", items: { type: "object", properties: { what: { type: "string" }, outcome: { type: "string" }, print: { type: "string" } }, required: ["what", "outcome", "print"] } },
    sha256_of_git_diff_at_my_end: { type: "string" },
    where_the_work_order_is_wrong: { type: "string" },
    not_sure_of: { type: "string" },
    not_done: { type: "string" },
    refused_by_a_safeguard: { type: "string" },
  },
  required: ["report_file", "sha256_of_the_report", "in_one_paragraph", "files_changed", "decisions", "the_new_test", "seen_to_fail", "tests_added", "numbers_of_tests_now", "runs", "sha256_of_git_diff_at_my_end", "where_the_work_order_is_wrong", "not_sure_of", "not_done", "refused_by_a_safeguard"],
}

phase("Mend")
const mender = await agent(MENDER, { label: "mender of the greatest gap: the test of a field", phase: "Mend", schema: MENDER_SCHEMA })
if (!mender) {
  return { key: "capillary_look_gap_mend", lost: ["mender"], mender: null, checker: null, folders: { mender: MEND_OWN, checker: CHECK_OWN } }
}

const CHECKER = [
  "You are a checker: exact, adversarial, and with no stake in the answer.",
  "",
  HEAD,
  "",
  "A mender has made that change in the working copy " + COPY + " (a git checkout; it was clean at commit " + args.base_commit + " before; the instructions of the repository, CLAUDE.md, are given to you). Its notes are the file report.md of its folder " + MEND_OWN + " . You made none of it. The change will be committed and pushed to a public repository if it stands: you try to find what is wrong with it. Take no sentence of the mender's report on trust: where it says that something holds, hold it yourself or say that you did not.",
  "",
  "READ FIRST, whole: " + ORDER + " (the work order that the mender had; KIT in it is " + KIT + " and REVIEW is " + REVIEW + " ); " + KIT + "/reviewer.report.md (the review whose findings the work order decides: S1, N1 to N6, its sections 2.7 and 5); then git status and git diff of the working copy (read only; note the SHA-256 of the output of git diff at your start and at your end, and stop and say so if the two differ); the new test and the changed test whole as they now stand, with the helpers that they call; the changed parts of the documents; and the mender's report.",
  "",
  "WHAT TO HOLD.",
  "1. NOTHING ELSE CHANGED. git diff --stat names no file under src and no file beyond the list of the work order (or the mender's report says which and why, and you agree or not). No pinned value of a test is in the diff. No test that stood is changed but for the docstring of one and one assertion more in another.",
  "2. THE NEW TEST OF A FIELD. Read it against the seven points of the work order. Run it alone on the working copy: it passes; give its seconds. Run it against the reviewer's copy a ( " + REVIEW + "/copies/a , the package with the two lines of beds.seeds that hold the gap taken out): it must FAIL, in its first half, and the print must show that the package that ran in the test and in the processes that it started is the copy. Then think about how else it could pass wrongly and try at least two of these in a copy of the test file in your own folder (never in the working copy): the four builds are in truth two (a halo or a greatest_gap that is not handed to the build: the description of each network must say what it was built with, and the test must hold that); the comparison of the first half compares a network with itself; the second half passes whatever the two networks are. Does it pin a count that another machine could miss? Does anything of the eye of seed 2007 stand in the session when the test has ended (a fixture of the session, a module-level name)? What does growing that eye cost the process of the tests: hold the mender's measurement or make one.",
  "3. N3: the assertion on the second wave. Run that test on the working copy (passes) and against the reviewer's copy c ( " + REVIEW + "/copies/c ): it must FAIL in the new assertion.",
  "4. THE DOCSTRING of test_a_wider_halo_saves_the_same_network: does it now say what the test holds and no more? Hold its numbers against the reviewer's report.",
  "5. N4, N5, N6 against the reviewer's report and against the code and the other documents: is each wording right, and does it say no more than was counted? N1 and N2: nothing was changed for them.",
  "6. THE DOCUMENTS: every sentence that the change touched in CLAUDE.md, docs/model.md, docs/validation.md, README.rst and CHANGELOG.rst; every count of tests against pytest --collect-only -q on the three commands of CLAUDE.md and on all tests; the changelog has ONE unreleased entry for the greatest gap, which says what its tests are now; a sentence that the new test made untrue and that still stands anywhere (search the five documents for the words that say that no test builds such a field, and for the old counts); nothing in any changed file about how the work was organised, about a review, about tools or about who found what.",
  "7. RUN, each with its print in a file of your folder: /opt/vev/bin/black --check . and /opt/vev/bin/isort --check . in the working copy; pytest, as: " + PYTEST(CHECK_OWN) + " , on tests/test_retina_capillaries_rules.py whole, on tests/test_retina_beds.py, and on tests/test_documents.py, tests/test_packaging.py and tests/test_octa_presets_noncommercial.py.",
  "",
  "FINDINGS: each with the file and the line, what is wrong, how it would show, and the mend in words; each marked BLOCKING (the change must not be committed with it), SHOULD (to be mended before the next change builds on it) or NIT. Say plainly if you find nothing blocking.",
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
    the_new_test_on_the_working_copy: { type: "string" },
    the_new_test_against_copy_a: { type: "string" },
    the_second_wave_against_copy_c: { type: "string" },
    tried_to_make_it_pass_wrongly: { type: "array", items: { type: "object", properties: { what: { type: "string" }, outcome: { type: "string" } }, required: ["what", "outcome"] } },
    counts_of_tests: { type: "string" },
    runs: { type: "array", items: { type: "object", properties: { what: { type: "string" }, outcome: { type: "string" } }, required: ["what", "outcome"] } },
    parts_not_done: { type: "string" },
    refused_by_a_safeguard: { type: "string" },
  },
  required: ["report_file", "sha256_of_the_report", "in_one_paragraph", "findings", "anything_blocking", "sha256_of_git_diff_at_my_start", "sha256_of_git_diff_at_my_end", "the_new_test_on_the_working_copy", "the_new_test_against_copy_a", "the_second_wave_against_copy_c", "tried_to_make_it_pass_wrongly", "counts_of_tests", "runs", "parts_not_done", "refused_by_a_safeguard"],
}

phase("Check")
const checker = await agent(CHECKER, { label: "checker of the test of a field of the greatest gap", phase: "Check", schema: CHECKER_SCHEMA })
return {
  key: "capillary_look_gap_mend",
  lost: checker ? [] : ["checker"],
  mender: mender,
  checker: checker || null,
  folders: { mender: MEND_OWN, checker: CHECK_OWN },
}
