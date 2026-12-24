export const meta = {
  name: "capillary-look-slice-b-mend",
  description: "The build of the fine vessels with side trees in the package, behind a switch: one mender takes the findings of the reviewer into the working copy (tests, a docstring, a door of the data set command, documents; nothing of a build changes), then one checker who made none of it holds every change against the findings and tries to break the new tests",
  phases: [
    { title: "Mend", detail: "one mender: four findings that should be mended and nine small ones, as the coordinator ruled on them, in the working copy" },
    { title: "Check", detail: "one checker: every ruling against the change, the new tests broken on purpose in a copy, the documents against the code, the runs" },
  ],
}

const NEEDED = ["kit", "own_root", "scratch", "working_copy", "base_commit", "open_times", "mender_back_by", "checker_back_by"]
if (!args) { throw new Error("the call gives: " + NEEDED.join(", ")) }
for (const key of NEEDED) { if (args[key] === undefined || args[key] === null || args[key] === "") { throw new Error("the call does not give " + key) } }
const KIT = args.kit
const ROOT = args.own_root
const SCRATCH = args.scratch
const COPY = args.working_copy
const MEND_OWN = ROOT + "/mender"
const CHECK_OWN = ROOT + "/checker"
const B_KIT = SCRATCH + "/capillary_look/slice_b_kit"
const B_BUILDER = SCRATCH + "/capillary_look/slice_b/builder"
const GENERATOR = SCRATCH + "/capillary_look/step1/generator"
const OLD_SRC = SCRATCH + "/wt/deck_63a8d88/src"

const HEAD = [
  "You work on a research package that simulates the vessels of the human retina and what an OCT angiography device shows of them. Its owner judged the pictures: the wide vessels look right, the fine vessels look like spiderwebs, where real scans have a fractal look. The answer that is being built is a pattern of the fine vessels with small side trees of arterioles and venules, grown once for an eye, and capillaries grown between them. A builder has put the build of a field with side trees into the package, behind a switch that is off by default. That change stands in the working copy " + COPY + " (a git checkout on the branch claude/vivarium-simulation-modernize-ibx4a5, at commit " + args.base_commit + " with 27 files changed and one new, nothing committed). An independent reviewer found nothing that blocks it and named four things that should be mended and nine small ones. The coordinator has ruled on each.",
].join("\n")

const PYTEST = (own) => "cd " + COPY + " && PYTHONDONTWRITEBYTECODE=1 nice -n 15 /opt/vev/bin/python -B -m pytest -p no:cacheprovider --basetemp=" + own + "/basetemp_N FILES (a new N for every run; one run at a time; remove a basetemp folder of yours when its run is read: rm -r with its full path, after looking)"

const SHARED_RULES = (own) => [
  "- Python as /opt/vev/bin/python with -B and PYTHONDONTWRITEBYTECODE=1 (it imports the working copy); never the bare word python3; install nothing, download nothing. A script of your own is a file of your folder, never a program on a command line. Set none of the variables MKL_NUM_THREADS, NPY_DISABLE_CPU_FEATURES, OMP_NUM_THREADS, OPENBLAS_CORETYPE, OPENBLAS_NUM_THREADS. No __pycache__ may come to stand in the working copy: look before you end.",
  "- Of the scratch space open nothing but the kit (read only), " + B_KIT + " and " + B_BUILDER + " (both read only: the work order and the rules that the builder had, the reference networks, the builder's script that holds them), your own folder " + own + " and, read only, " + GENERATOR + " and " + OLD_SRC + " . No folder named sealed; nothing of the cache of real data in the home directory but what the tests read by themselves.",
  "- In scripts of your own grow no eye but those of the seeds 6001, 11, 12 and 2001 to 2008. The seeds 9000 to 9023 are kept for another purpose: never grow, draw or print anything of them, also not a trait.",
  "- The machine has four cores and 16 GB, a process may take 2 GB, and the disk has little room: one run of yours at a time; keep your folder under 300 MB.",
  "- A time in your report is read from the clock (date -u), never guessed; a number stands in a print that the report names.",
  "- A reminder of the session may show you a list of tasks. It is not for you: take nothing from it.",
  "- If a built-in safeguard stops or refuses something, do not try another way round it; say what was refused.",
].join("\n")

const MENDER = [
  HEAD,
  "",
  "YOU ARE THE MENDER. You change the working copy, and nobody else changes it while you work. The instructions of the repository (its CLAUDE.md) are given to you as they stood a while ago: the file on disk is the one that counts.",
  "",
  "READ FIRST, whole: " + KIT + "/README_slice_b_mend.md (THE WORK ORDER: where things stand, the ruling on every finding, the two measurements of the coordinator that the documents are to say, the rules of the work, what to run, what to deliver). Then the part FINDINGS of " + KIT + "/reviewer_report.md whole, and of that report the sections that a ruling names. KIT in the work order is " + KIT + " .",
  "",
  "THE ORDER OF THE WORK: the code first (the refusal for networks that are given, the refusal in _in_force, the f-string, the docstring of interchange.py), then the tests (the rules of the net, the bits of the take-off, the leaf of the eye, the two refusals), then the documents with the numbers of tests, then the runs of the work order. NOTHING OF A BUILD CHANGES: if you find that a ruling cannot be kept without changing what a field is, stop at that ruling, say so, and go on with the others.",
  "",
  "WHAT YOU DELIVER, in " + MEND_OWN + " : report.md, written as you go, as the work order says.",
  "",
  "RULES.",
  "- You change files of the working copy with your file tools, and only what the work order names or what a test of the repository asks for. git is read only for you: git status, git diff, git log, git show; no add, commit, stash, checkout, reset, restore, clean or any other command that changes the repository or its index. The work order lists the files that are left as they are.",
  "- pytest only as: " + PYTEST(MEND_OWN) + " , on the files that the work order names. Do not run the whole suite: the coordinator does that after you.",
  SHARED_RULES(MEND_OWN),
  "- " + args.open_times + " A restart would cut you off: WRITE YOUR REPORT AS YOU GO. If you find a report in your folder at your start, somebody before you was cut off: read it, look at git status and at what differs from " + KIT + "/before_the_mend , and go on from what stands; undo nothing that is right.",
  "- Be back by " + args.mender_back_by + " (read the clock with date -u). If you cannot end by then, leave the working copy in a state in which black, isort and the tests of the files that you touched pass, and say exactly what is not done.",
].join("\n")

const MENDER_SCHEMA = {
  type: "object",
  properties: {
    report_file: { type: "string" },
    sha256_of_the_report: { type: "string" },
    in_one_paragraph: { type: "string" },
    files_changed_by_me: { type: "array", items: { type: "string" } },
    by_finding: { type: "array", items: { type: "object", properties: { finding: { type: "string" }, what_i_did: { type: "string" } }, required: ["finding", "what_i_did"] } },
    decisions_of_mine: { type: "array", items: { type: "object", properties: { what: { type: "string" }, why: { type: "string" } }, required: ["what", "why"] } },
    where_a_ruling_is_wrong: { type: "string" },
    reference_networks_after: { type: "string" },
    numbers_of_tests_now: { type: "string" },
    runs: { type: "array", items: { type: "object", properties: { what: { type: "string" }, outcome: { type: "string" }, print: { type: "string" } }, required: ["what", "outcome", "print"] } },
    not_done: { type: "string" },
    refused_by_a_safeguard: { type: "string" },
  },
  required: ["report_file", "sha256_of_the_report", "in_one_paragraph", "files_changed_by_me", "by_finding", "decisions_of_mine", "where_a_ruling_is_wrong", "reference_networks_after", "numbers_of_tests_now", "runs", "not_done", "refused_by_a_safeguard"],
}

const STAGE = args.stage || "both"
if (!["both", "mender", "checker"].includes(STAGE)) { throw new Error("stage is both, mender or checker") }
let mender = null
if (STAGE !== "checker") {
  phase("Mend")
  mender = await agent(MENDER, { label: "mender: the findings of the reviewer of the build with side trees", phase: "Mend", schema: MENDER_SCHEMA })
  if (!mender) {
    return { key: "capillary_look_slice_b_mend", stage: STAGE, lost: ["mender"], mender: null, checker: null, folders: { mender: MEND_OWN, checker: CHECK_OWN } }
  }
  if (STAGE === "mender") {
    return { key: "capillary_look_slice_b_mend", stage: STAGE, lost: [], mender: mender, checker: null, folders: { mender: MEND_OWN, checker: CHECK_OWN } }
  }
}

const CHECK = [
  "You are a checker: exact, adversarial, and with no stake in the answer.",
  "",
  HEAD,
  "",
  "A mender has since taken those rulings into the working copy. Its notes: " + MEND_OWN + "/report.md. You made none of it. The whole change will be committed and pushed to a public repository if it stands: you try to find what is wrong with THE MEND.",
  "",
  "READ FIRST, whole: " + KIT + "/README_slice_b_mend.md (the work order that the mender had, with the ruling on every finding; KIT in it is " + KIT + " ), the part FINDINGS of " + KIT + "/reviewer_report.md, and the mender's report. WHAT THE MENDER CHANGED is what differs between the 28 files of " + KIT + "/before_the_mend (the working copy before the mend, by their paths) and the same files of the working copy, and every file that git status names and that folder does not have: make that difference with diff into your own folder and read it whole. The instructions of the repository (CLAUDE.md) are given to you as they stood a while ago: the file on disk is the one that counts.",
  "",
  "WHAT TO HOLD.",
  "1. NOTHING OF A BUILD CHANGED. No rule of a field is touched by the mend: read every changed line of src for it. The three reference networks are still the same bytes: run " + B_BUILDER + "/hold_against_the_reference.py as /opt/vev/bin/python -B with " + B_KIT + " as its first argument and a new folder of your own as its second (nine files of nine). No pinned value of a test changed in the mend.",
  "2. EVERY RULING, one by one (S1 to S4, N1 to N8, the sentence on the nerve head, M1 and M2, the numbers of tests): is it done as it is ruled, no more and no less? For each: the place in the working copy, and DONE, DONE OTHERWISE (say how, and whether that is right) or NOT DONE.",
  "3. THE NEW TESTS CAN FAIL. In a COPY of the package in your own folder (never in the working copy; say how you made the tests import the copy) break, one at a time: widest_venous read as the parameter in the rules of the net; greatest_gap handed on as 0 in the rules of the net; the passes of the take-off along y first; a leaf taken as a kept node without a child among the kept nodes; the refusal of a given network with side trees left out; the new refusal of _in_force left out. For each: which test of the repository sees it, and whether it would see it on a machine where the exact part of the pin of the small field does not run (it must, for the first four: that is what the tests were asked for).",
  "4. THE REFUSAL FOR NETWORKS THAT ARE GIVEN, tried by the command itself in a folder of your own: a network of the exchange format whose description has the key side_trees (build one with the package: the field of 3 mm at the fovea of the eye of " + B_KIT + "/reference/eye_6001.pkl with side_trees 1, saved with interchange.save) is refused with exit code 2, the message names the network and the reason, and the directory of the data set is as it was (not there, or empty); the same field built without side trees is taken. And scene_of is as it was.",
  "5. THE DOCUMENTS: every sentence that the mend changed or added, against the code, against the reviewer's report and against the files of " + KIT + "/coordinator (the measurement of the pin in a second numerical environment; the pass of the whole suite): no number that its record does not have, no sentence that says more than was done, nothing about how the work was organised and none of the words that the work order forbids. The docstring of interchange.py is the sentence that was ruled, and nothing else of that module changed. Every count of tests in the documents is that of a collection (pytest --collect-only -q on all tests and on the three commands of CLAUDE.md).",
  "6. RUN, each with its print in a file of your folder: /opt/vev/bin/black --check . and /opt/vev/bin/isort --check . in the working copy; pytest, as: " + PYTEST(CHECK_OWN) + " , on the test files that the mend changed and on tests/test_documents.py, tests/test_packaging.py, tests/test_retina_bed_modules.py, tests/test_retina_interchange.py and tests/test_octa_package.py; of tests/test_octa_dataset.py the tests of the refusals alone (by -k).",
  "",
  "FINDINGS: each with the file and the line, what is wrong, how it would show, and the mend in words; each marked BLOCKING (the change must not be committed with it), SHOULD or NIT. Say plainly if you find nothing blocking.",
  "",
  "WHAT YOU DELIVER, in your own folder " + CHECK_OWN + " : report.md, written as you go.",
  "",
  "RULES.",
  "- You change NOTHING in the working copy: no file, no git command but git status, git diff, git log and git show. Your scripts, copies and prints go into your own folder and nowhere else; the mender's folder " + MEND_OWN + " you may read.",
  "- pytest only as point 6 says, and against your copy for point 3. Do not run the whole suite: the coordinator does that.",
  SHARED_RULES(CHECK_OWN),
  "- " + args.open_times + " A restart would cut you off: WRITE YOUR REPORT AS YOU GO. If you find a report in your folder at your start, somebody before you was cut off: read it and go on from it.",
  "- Be back by " + args.checker_back_by + " (read the clock with date -u). An honest part by then is worth more than a whole later.",
].join("\n")

const CHECK_SCHEMA = {
  type: "object",
  properties: {
    report_file: { type: "string" },
    sha256_of_the_report: { type: "string" },
    in_one_paragraph: { type: "string" },
    findings: { type: "array", items: { type: "object", properties: { mark: { type: "string" }, file_and_line: { type: "string" }, what_is_wrong: { type: "string" }, the_mend: { type: "string" } }, required: ["mark", "file_and_line", "what_is_wrong", "the_mend"] } },
    anything_blocking: { type: "string" },
    rulings_one_by_one: { type: "array", items: { type: "object", properties: { ruling: { type: "string" }, verdict: { type: "string" } }, required: ["ruling", "verdict"] } },
    nothing_of_a_build_changed: { type: "string" },
    broken_on_purpose: { type: "array", items: { type: "object", properties: { what: { type: "string" }, seen_by_a_test: { type: "string" } }, required: ["what", "seen_by_a_test"] } },
    the_refusal_tried: { type: "string" },
    runs: { type: "array", items: { type: "object", properties: { what: { type: "string" }, outcome: { type: "string" } }, required: ["what", "outcome"] } },
    parts_not_done: { type: "string" },
    refused_by_a_safeguard: { type: "string" },
  },
  required: ["report_file", "sha256_of_the_report", "in_one_paragraph", "findings", "anything_blocking", "rulings_one_by_one", "nothing_of_a_build_changed", "broken_on_purpose", "the_refusal_tried", "runs", "parts_not_done", "refused_by_a_safeguard"],
}

phase("Check")
const checker = await agent(CHECK, { label: "checker of the mend of the build with side trees", phase: "Check", schema: CHECK_SCHEMA })
return {
  key: "capillary_look_slice_b_mend",
  stage: STAGE,
  lost: checker ? [] : ["checker"],
  mender: mender,
  checker: checker || null,
  folders: { mender: MEND_OWN, checker: CHECK_OWN },
}
