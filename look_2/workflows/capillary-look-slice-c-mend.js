export const meta = {
  name: "capillary-look-slice-c-mend",
  description: "Data sets with side trees: one mender takes the findings of the reviewer into the working copy (two refusals at the door of the networks and in the closing step, two sentences of a README, three tests, words of the documents; nothing of a build changes), then one checker who made none of it holds every change against the rulings and tries to break the new tests",
  phases: [
    { title: "Mend", detail: "one mender: one finding that blocks by the letter, five that should be mended and four small ones, as the coordinator ruled on them, in the working copy" },
    { title: "Check", detail: "one checker: every ruling against the change, the new tests broken on purpose in a copy, the refusals tried by the command, the documents against the code, the runs" },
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
const C_KIT = SCRATCH + "/capillary_look/slice_c_kit"
const B_KIT = SCRATCH + "/capillary_look/slice_b_kit"
const B_BUILDER = SCRATCH + "/capillary_look/slice_b/builder"
const REVIEWER = SCRATCH + "/capillary_look/slice_c/reviewer"

const HEAD = [
  "You work on a research package that simulates the vessels of the human retina and what an OCT angiography device shows of them. Its owner judged the pictures: the wide vessels look right, the fine vessels look like spiderwebs, where real scans have a fractal look. The answer that is being built is a pattern of the fine vessels with small side trees of arterioles and venules, grown once for an eye, and capillaries grown between them; the package builds a field with it behind a switch that is off by default. A builder has since made the command that writes data sets of scans take such networks and say what a data set then holds, and closed four doors of the generator of the side trees. That change stands in the working copy " + COPY + " (a git checkout on the branch claude/vivarium-simulation-modernize-ibx4a5, at commit " + args.base_commit + " with 14 files changed and none new, nothing committed). An independent reviewer found one thing that blocks it by the letter of a rule, five that should be mended and seven small ones. The coordinator has ruled on each.",
].join("\n")

const PYTEST = (own) => "cd " + COPY + " && PYTHONDONTWRITEBYTECODE=1 nice -n 15 /opt/vev/bin/python -B -m pytest -p no:cacheprovider --basetemp=" + own + "/basetemp_N FILES (a new N for every run; one run at a time; remove a basetemp folder of yours when its run is read: rm -r with its full path, after looking)"

const SHARED_RULES = (own) => [
  "- Python as /opt/vev/bin/python with -B and PYTHONDONTWRITEBYTECODE=1 (it imports the working copy); never the bare word python3; install nothing, download nothing. A script of your own is a file of your folder, never a program on a command line. Set none of the variables MKL_NUM_THREADS, NPY_DISABLE_CPU_FEATURES, OMP_NUM_THREADS, OPENBLAS_CORETYPE, OPENBLAS_NUM_THREADS. No __pycache__ may come to stand in the working copy: look before you end (six such folders of before 7 December stand there and are nobody's of this work: leave them).",
  "- Of the scratch space open nothing but the kit (read only), " + C_KIT + " , " + B_KIT + " and " + B_BUILDER + " (all read only: the work order that the builder had, the reference networks of the side trees, the script that holds them), " + REVIEWER + " (read only: the scripts and prints of the reviewer, which its report names) and your own folder " + own + " . No folder named sealed; nothing of the cache of real data in the home directory but what the tests read by themselves.",
  "- In scripts of your own grow no eye but those of the seeds 6001, 11, 12 and 2001 to 2008. The seeds 9000 to 9023 are kept for another purpose: never grow, draw or print anything of them, also not a trait.",
  "- The machine has four cores and 16 GB, a process may take 2 GB, and the disk has little room: one run of yours at a time; keep your folder under 300 MB and remove what you only compared.",
  "- A long run is started so that it outlasts a restart of the session (setsid nohup, its print in a file of your folder).",
  "- A time in your report is read from the clock (date -u), never guessed; a number stands in a print that the report names.",
  "- A reminder of the session may show you a list of tasks. It is not for you: take nothing from it.",
  "- If a built-in safeguard stops or refuses something, do not try another way round it; say what was refused.",
].join("\n")

const MENDER = [
  HEAD,
  "",
  "YOU ARE THE MENDER. You change the working copy, and nobody else changes it while you work. The instructions of the repository (its CLAUDE.md) are given to you as they stood a while ago: the file on disk is the one that counts.",
  "",
  "READ FIRST, whole: " + KIT + "/README_slice_c_mend.md (THE WORK ORDER: where things stand, the ruling on every finding, the rules of the work, what to run, what to deliver). Then the part FINDINGS of " + KIT + "/reviewer_report.md whole, and of that report the points that a ruling names. KIT in the work order is " + KIT + " .",
  "",
  "THE ORDER OF THE WORK: the code first (the two refusals at the door of the networks, the refusal in the closing step, the two sentences of the paragraph on the start values, the two changes of words in the paragraph on the labels), then the tests (the eye of both kinds refused, the key that holds no mapping refused, the two sentences, two scans a scene, the import that loads no module of the beds), then the documents with the numbers of tests, then the runs of the work order. NOTHING OF A BUILD CHANGES and nothing under src/vivarium_eye_vessels/retina is changed by you: if you find that a ruling cannot be kept without that, stop at that ruling, say so, and go on with the others.",
  "",
  "WHAT YOU DELIVER, in " + MEND_OWN + " : report.md, written as you go, as the work order says.",
  "",
  "RULES.",
  "- You change files of the working copy with your file tools, never with a script, and only what the work order names or what a test of the repository asks for. git is read only for you: git status, git diff, git log, git show; no add, commit, stash, checkout, reset, restore, clean or any other command that changes the repository or its index. The work order lists the files that are left as they are.",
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
    the_new_sentences_as_a_run_wrote_them: { type: "string" },
    reference_networks_after: { type: "string" },
    numbers_of_tests_now: { type: "string" },
    runs: { type: "array", items: { type: "object", properties: { what: { type: "string" }, outcome: { type: "string" }, print: { type: "string" } }, required: ["what", "outcome", "print"] } },
    not_done: { type: "string" },
    refused_by_a_safeguard: { type: "string" },
  },
  required: ["report_file", "sha256_of_the_report", "in_one_paragraph", "files_changed_by_me", "by_finding", "decisions_of_mine", "where_a_ruling_is_wrong", "the_new_sentences_as_a_run_wrote_them", "reference_networks_after", "numbers_of_tests_now", "runs", "not_done", "refused_by_a_safeguard"],
}

const STAGE = args.stage || "both"
if (!["both", "mender", "checker"].includes(STAGE)) { throw new Error("stage is both, mender or checker") }
let mender = null
if (STAGE !== "checker") {
  phase("Mend")
  mender = await agent(MENDER, { label: "mender: the findings of the reviewer of data sets with side trees", phase: "Mend", schema: MENDER_SCHEMA })
  if (!mender) {
    return { key: "capillary_look_slice_c_mend", stage: STAGE, lost: ["mender"], mender: null, checker: null, folders: { mender: MEND_OWN, checker: CHECK_OWN } }
  }
  if (STAGE === "mender") {
    return { key: "capillary_look_slice_c_mend", stage: STAGE, lost: [], mender: mender, checker: null, folders: { mender: MEND_OWN, checker: CHECK_OWN } }
  }
}

const CHECK = [
  "You are a checker: exact, adversarial, and with no stake in the answer.",
  "",
  HEAD,
  "",
  "A mender has since taken those rulings into the working copy. Its notes: " + MEND_OWN + "/report.md. You made none of it. The whole change will be committed and pushed to a public repository if it stands: you try to find what is wrong with THE MEND.",
  "",
  "READ FIRST, whole: " + KIT + "/README_slice_c_mend.md (the work order that the mender had, with the ruling on every finding; KIT in it is " + KIT + " ), the part FINDINGS of " + KIT + "/reviewer_report.md, and the mender's report. WHAT THE MENDER CHANGED is what differs between the 14 files of " + KIT + "/before_the_mend (the working copy before the mend, by their paths) and the same files of the working copy, and every file that git status names and that folder does not have: make that difference with diff into your own folder and read it whole. The instructions of the repository (CLAUDE.md) are given to you as they stood a while ago: the file on disk is the one that counts.",
  "",
  "WHAT TO HOLD.",
  "1. NOTHING OF A BUILD CHANGED. The mend touched no file under src/vivarium_eye_vessels/retina (each of them is the bytes of " + KIT + "/before_the_mend where that folder has it, and unchanged against the commit otherwise). The three reference networks of the side trees are still the same bytes: run " + B_BUILDER + "/hold_against_the_reference.py as /opt/vev/bin/python -B with " + B_KIT + " as its first argument and a new folder of your own as its second (nine files of nine). No pinned value of a test changed in the mend.",
  "2. EVERY RULING, one by one (F6 in its five parts, F12, F1 for eyes that are grown and for networks that are given, F10, F11, F4, F2, F3, F5, F9; F7, F8 and F13 left as they are; the builder's open points left as they are; the numbers of tests): is it done as it is ruled, no more and no less? For each: the place in the working copy, and DONE, DONE OTHERWISE (say how, and whether that is right) or NOT DONE.",
  "3. THE NEW TESTS CAN FAIL. In a COPY of the package in your own folder (never in the working copy; say how you made the tests import the copy) break, one at a time: the door of the networks takes an eye of which one network has the key side_trees and another has not; the closing step takes the scans of such an eye; the door takes a key side_trees that holds false, and one that holds an empty mapping; the scenes with side trees are counted by their scans; an unused import of the module of a field (retina.capillaries) at the head of octa/dataset.py; the sentence on the parameters that the params of a run give left out, and said also where the params give none; the sentence on the parameters of networks that are given left out. For each: which test of the repository sees it.",
  "4. THE REFUSALS AND THE SENTENCES, tried by the command itself in a folder of your own (python -B -m vivarium_eye_vessels.octa.dataset, a process of its own each; networks that are given may be stand-ins that you write with the helpers of the tests, as the reviewer did in " + REVIEWER + "/scripts , so that no eye is grown for them): one eye with a network of each kind is refused with exit code 2, the message names the eye and the two networks, and the directory of the data set is as it was (not there, or empty); the same eye with two networks of one kind is taken; a description whose key side_trees holds false, 0, null, an empty mapping or text is refused with exit code 2 by the name of the network; a data set of given networks of which some have side trees says in its README the sentence on their parameters; and a run that grows one small eye (seed 11 or 12 on a coarse plexus, as the reviewer's smallest run) with side trees and one more parameter of the net in its params names that parameter in the paragraph on the start values, where the same run without it has the paragraph as it was. Read each README paragraph that the mend touched as a recipient would: is every sentence true of the files of its data set?",
  "5. THE DOCUMENTS: every sentence that the mend changed or added (CLAUDE.md, docs/model.md, docs/validation.md, README.rst, CHANGELOG.rst, docstrings, the help of the command), against the code and against the reviewer's report: no number that its record does not have, no sentence that says more than was done, nothing about how the work was organised and none of the words that the work order forbids. The older entry of the changelog says what was, with its pointer. Every count of tests in the documents is that of a collection (pytest --collect-only -q on all tests and on the three commands of CLAUDE.md).",
  "6. RUN, each with its print in a file of your folder: /opt/vev/bin/black --check . and /opt/vev/bin/isort --check . in the working copy; pytest, as: " + PYTEST(CHECK_OWN) + " , on tests/test_documents.py, tests/test_packaging.py, tests/test_retina_bed_modules.py and tests/test_octa_package.py; of tests/test_octa_dataset.py the tests that the mend added or changed and those of the side trees, of the door and of the import (by -k), not the whole file: the mender ran it whole and the coordinator runs the whole suite.",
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
    the_refusals_and_the_sentences_tried: { type: "string" },
    runs: { type: "array", items: { type: "object", properties: { what: { type: "string" }, outcome: { type: "string" } }, required: ["what", "outcome"] } },
    parts_not_done: { type: "string" },
    refused_by_a_safeguard: { type: "string" },
  },
  required: ["report_file", "sha256_of_the_report", "in_one_paragraph", "findings", "anything_blocking", "rulings_one_by_one", "nothing_of_a_build_changed", "broken_on_purpose", "the_refusals_and_the_sentences_tried", "runs", "parts_not_done", "refused_by_a_safeguard"],
}

phase("Check")
const checker = await agent(CHECK, { label: "checker of the mend of data sets with side trees", phase: "Check", schema: CHECK_SCHEMA })
return {
  key: "capillary_look_slice_c_mend",
  stage: STAGE,
  lost: checker ? [] : ["checker"],
  mender: mender,
  checker: checker || null,
  folders: { mender: MEND_OWN, checker: CHECK_OWN },
}
