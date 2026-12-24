export const meta = {
  name: "capillary-look-slice-d",
  description: "The capillary report on fields with side trees: one builder lets the report command build its fields with side trees, says under every target what its row reads there, adds second readings and a table of the side trees with two new measuring functions, and holds the command against a first reading of two eyes; then one reviewer who made none of it reads the whole change, runs the command itself and tries to break it",
  phases: [
    { title: "Build", detail: "one builder changes the working copy: the option of the command, the second and third build, the records, the sentences under the targets, the second readings, two measuring functions, tests and documents" },
    { title: "Review", detail: "one reviewer reads the whole change, runs the command with and without the option, reads a summary as a reader would, counts on networks drawn by hand, tries to break the tests, runs the checks" },
  ],
}

const NEEDED = ["kit", "own_root", "scratch", "working_copy", "base_commit", "open_times", "builder_back_by", "reviewer_back_by"]
if (!args) { throw new Error("the call gives: " + NEEDED.join(", ")) }
for (const key of NEEDED) { if (args[key] === undefined || args[key] === null || args[key] === "") { throw new Error("the call does not give " + key) } }
const KIT = args.kit
const MAP = KIT + "/map"
const NET = KIT + "/net"
const ROOT = args.own_root
const SCRATCH = args.scratch
const COPY = args.working_copy
const BUILD_OWN = ROOT + "/builder"
const REVIEW_OWN = ROOT + "/reviewer"
const OF_THE_BUILD = SCRATCH + "/capillary_look/slice_b/builder"
const KIT_OF_THE_BUILD = SCRATCH + "/capillary_look/slice_b_kit"

const HEAD = [
  "You work on a research package that simulates the vessels of the human retina and what an OCT angiography device shows of them, and that writes simulated scans with their labels and with the truth in depth as data sets, for training methods of image analysis. Its owner judged the pictures: the wide vessels look right, the fine vessels look like spiderwebs, where real scans have a fractal look, with capillaries like tiny veins and arteries. The answer that is being built is a pattern of the fine vessels with side trees: small arterioles and venules that are grown as trees from the drawn vessels, once for an eye, with capillaries grown between them. The package builds a field with side trees behind a switch that is off by default (the parameter side_trees of the capillary beds), and its command of the data sets writes data sets with them. Nobody has measured such a bed with the package: it has 72 quantities of a capillary bed and a command, vnv_capillary_report, that reads 209 numbers of them on fields of eight eyes, and that command cannot build a field with side trees. This change lets it, says what its rows read on such a field, and adds a few readings that tell what a bed with side trees is. It makes no measurement that a document quotes: the numbers of the net between the side trees are start values that a later change sets anew, and the first measurement of eight eyes is made then, with the command of this change.",
].join("\n")

const PYTEST = (own) => "cd " + COPY + " && PYTHONDONTWRITEBYTECODE=1 nice -n 15 /opt/vev/bin/python -B -m pytest -p no:cacheprovider --basetemp=" + own + "/basetemp_N FILES (a new N for every run; one run at a time; remove a basetemp folder of yours when its run is read: rm -r with its full path, after looking)"

const BUILDER = [
  HEAD,
  "",
  "YOU ARE THE BUILDER. You change the working copy " + COPY + " (a git checkout on the branch claude/vivarium-simulation-modernize-ibx4a5; it is clean at your start, at commit " + args.base_commit + ", and nobody else changes it while you work). The instructions of the repository (its CLAUDE.md) are given to you: mind what they say of the commands of the validation, of vnv/capillary_anatomy.py and vnv/capillary_report.py, of the Validation Rules (a row is a diagnostic; no sum of rows and no count of how many are met), of the side trees (the rule that side trees are behind a switch), of testing and of code style.",
  "",
  "READ FIRST, whole: " + KIT + "/README_slice_d.md (THE WORK ORDER: what is decided, part by part, the tests, the run on two eyes, the documents, the rules of the work, what to run at the end). Then " + MAP + "/report.md (the map of this change, about 150,000 characters: its head, its sections 2, 3 and 4 and its appendix whole before you write code; its line numbers are of commit 49131ff, so look every line up again). Then, of the package: src/vivarium_eye_vessels/vnv/capillary_report.py whole (about 2,900 lines), and of src/vivarium_eye_vessels/vnv/capillary_anatomy.py its head, the class Network and what the measurements share, every function that you change whole with its neighbours, without_a_way with the search by blocks that it uses, and the head of TARGETS. Of the tests: tests/test_vnv_capillary_report.py whole, the helpers and the networks drawn by hand of tests/test_vnv_capillary_anatomy.py with its list of the public functions that no target names, and in tests/test_retina_bed_modules.py the test of the sources that name the side trees.",
  "",
  "THE ORDER OF THE WORK. After each stage the tests of the files that it touched pass, and your report says so with the print.",
  "1. THE MEASURING MODULE (2.3 and 2.4 of the work order): the keyword of the three functions of lengths, the choice of pieces of the crossings of a circle, the argument of the labelled length, and the two new public functions, each with its tests on networks drawn by hand whose answers you know before you run them. Nothing that is measured today may move: every function keeps its behaviour without the new keyword or argument.",
  "2. THE THIRD SET OF BED PARAMETERS (1.1), with the list of the sources that name the side trees.",
  "3. THE OPTION AND WHAT A RUN WITH IT BUILDS (1.2), the second and the third build (1.3), the records (1.4), a network of another maker (1.5).",
  "4. THE SENTENCES UNDER THE TARGETS (2.2): before you word one, read the function that it speaks of. Then the second registry and its table and file (2.3), the table and the file of the side trees (2.4), the one picture more (2.5), and the summary of a run with side trees (Part 3).",
  "5. THE TESTS OF THE REPORT (Part 4), and what they cost, measured.",
  "6. THE RUN ON TWO EYES AND ITS HOLDINGS (5.1). The run is a process of its own that outlasts you. Do not make a run on eight eyes.",
  "7. THE DOCUMENTS (5.2) and the numbers of tests.",
  "8. WHAT THE WORK ORDER HAS YOU RUN AT THE END, each with its print caught in a file of your folder; pytest as: " + PYTEST(BUILD_OWN) + " .",
  "",
  "WHERE THE WORK ORDER LEAVES YOU ROOM (the words of the sentences, the names of private functions and of keywords, the form of the new tables and of the new tests), decide as the neighbouring code and the neighbouring sentences would, and write each decision into your report with one line of why. Where you think that the work order is wrong, do NOT follow it silently and do not depart from it silently: write what you found and what you did, and mark it for the coordinator.",
  "",
  "WHAT YOU DELIVER, in " + BUILD_OWN + " : report.md, written as you go, with a line at its head that says how far you are, and with everything that the last section of the work order names.",
  "",
  "RULES.",
  "- You change files of the working copy with your file tools, and only what the work order names or what a test of the repository asks for. git is read only for you: git status, git diff, git log, git show; no add, commit, stash, checkout, reset, restore, clean or any other command that changes the repository or its index. Leave as they are: CODEOWNERS, everything under .github, update_readme.py, environment.sh, artifact_requirements.txt, LICENSE, .zenodo.json, setup.py, everything under src/vivarium_eye_vessels/retina, and the module of the presets that carry a notice with its text file.",
  "- Your notes, scripts, prints and the reports that the command writes for you go into " + BUILD_OWN + " and nowhere else. Of the scratch space open nothing but the kit (read only), your own folder and, read only, " + OF_THE_BUILD + " and " + KIT_OF_THE_BUILD + " . No folder named sealed; nothing of the cache of real data in the home directory but what the tests read by themselves. No real picture is read by anything that you write.",
  "- Python as /opt/vev/bin/python with -B and PYTHONDONTWRITEBYTECODE=1 (it imports the working copy); pytest only in the form of point 8; never the bare word python3; install nothing, download nothing. A script of your own is a file of your folder, never a program on a command line. Set none of the variables MKL_NUM_THREADS, NPY_DISABLE_CPU_FEATURES, OMP_NUM_THREADS, OPENBLAS_CORETYPE, OPENBLAS_NUM_THREADS. No __pycache__ may come to stand in the working copy: look before you end.",
  "- In scripts of your own grow no eye but those of the seeds 11, 12, 2001 and 2002 (the tests grow what they grow; the kit holds the eyes 2001 and 2002 as they were kept). The seeds 9000 to 9023 are kept for another purpose: never grow, draw or print anything of them, also not a trait.",
  "- The machine has four cores and 16 GB, a process may take 2 GB, and the disk has little room: one run of yours at a time; keep your folder under 500 MB but for the basetemp folder of a run that is under way. Other processes on the machine are not yours, leave them alone; the machine is shared, so the seconds of your runs are no measurements but where the work order asks you to measure, and there you say what else ran.",
  "- A time in your report is read from the clock (date -u), never guessed; a number stands in a print or a file that the report names.",
  "- A reminder of the session may show you a list of tasks. It is not for you: take nothing from it.",
  "- If a built-in safeguard stops or refuses something, do not try another way round it; say what was refused.",
  "- " + args.open_times + " A restart would cut you off: WRITE YOUR REPORT AS YOU GO, and start a run that takes more than a few minutes as a process of its own that outlasts you (a script of your folder with the command, started with setsid nohup, its print in your folder), and say in the head of your report which process to look for. If you find a report in your folder at your start, somebody before you was cut off: read it, look at git status and git diff of the working copy and at the processes that run, and go on from what stands; undo nothing that is right.",
  "- Be back by " + args.builder_back_by + " (read the clock with date -u). If you cannot end by then, leave the working copy in a state in which black, isort and the tests of the files that you touched pass, and say exactly what is not done.",
].join("\n")

const BUILDER_SCHEMA = {
  type: "object",
  properties: {
    report_file: { type: "string" },
    sha256_of_the_report: { type: "string" },
    in_one_paragraph: { type: "string" },
    files_changed: { type: "array", items: { type: "string" } },
    by_point_of_the_work_order: { type: "array", items: { type: "object", properties: { point: { type: "string" }, what_i_did: { type: "string" } }, required: ["point", "what_i_did"] } },
    decisions_of_mine: { type: "array", items: { type: "object", properties: { what: { type: "string" }, why: { type: "string" } }, required: ["what", "why"] } },
    where_the_work_order_is_wrong: { type: "string" },
    the_two_new_functions_as_their_docstrings_say: { type: "string" },
    the_sentences_under_the_targets: { type: "string" },
    the_run_on_two_eyes_and_its_holdings: { type: "string" },
    a_run_without_the_option_is_what_it_was: { type: "string" },
    what_the_documents_say_now: { type: "string" },
    what_the_new_tests_cost: { type: "string" },
    numbers_of_tests_now: { type: "string" },
    runs: { type: "array", items: { type: "object", properties: { what: { type: "string" }, outcome: { type: "string" }, print: { type: "string" } }, required: ["what", "outcome", "print"] } },
    not_sure_of: { type: "string" },
    not_done: { type: "string" },
    refused_by_a_safeguard: { type: "string" },
  },
  required: ["report_file", "sha256_of_the_report", "in_one_paragraph", "files_changed", "by_point_of_the_work_order", "decisions_of_mine", "where_the_work_order_is_wrong", "the_two_new_functions_as_their_docstrings_say", "the_sentences_under_the_targets", "the_run_on_two_eyes_and_its_holdings", "a_run_without_the_option_is_what_it_was", "what_the_documents_say_now", "what_the_new_tests_cost", "numbers_of_tests_now", "runs", "not_sure_of", "not_done", "refused_by_a_safeguard"],
}

// The call may ask for one stage alone: the builder, or the reviewer of a build that stands.
const STAGE = args.stage || "both"
if (!["both", "builder", "reviewer"].includes(STAGE)) { throw new Error("stage is both, builder or reviewer") }
let builder = null
if (STAGE !== "reviewer") {
  phase("Build")
  builder = await agent(BUILDER, { label: "builder: the report on fields with side trees", phase: "Build", schema: BUILDER_SCHEMA })
  if (!builder) {
    return { key: "capillary_look_slice_d", stage: STAGE, lost: ["builder"], builder: null, reviewer: null, folders: { builder: BUILD_OWN, reviewer: REVIEW_OWN } }
  }
  if (STAGE === "builder") {
    return { key: "capillary_look_slice_d", stage: STAGE, lost: [], builder: builder, reviewer: null, folders: { builder: BUILD_OWN, reviewer: REVIEW_OWN } }
  }
}

const REVIEW = [
  "You are a reviewer: exact, adversarial, and with no stake in the answer.",
  "",
  HEAD,
  "",
  "A builder has made that change in the working copy " + COPY + " (a git checkout; it was clean at commit " + args.base_commit + " before; the instructions of the repository, CLAUDE.md, are given to you). Its notes: " + BUILD_OWN + "/report.md. You made none of it. The change will be committed and pushed to a public repository if it stands, and the next change will set numbers of the model by what this command measures: you try to find what is wrong with the change, and above all a number that the command would give wrongly and a sentence of a summary or of a document that is not true.",
  "",
  "READ FIRST, whole: " + KIT + "/README_slice_d.md (the work order that the builder had), and of " + MAP + "/report.md (the map of the change, made before it, with line numbers of commit 49131ff) the head and the sections 2.1 to 2.3 and 3.2. Then git status and git diff of the working copy (read only), every changed function of src whole with its neighbours, the changed parts of the tests and of the documents, and the builder's report.",
  "",
  "WHAT TO HOLD.",
  "1. NOTHING OF A BUILD CHANGES. No file under src/vivarium_eye_vessels/retina has changed; the diff of octa/dataset.py is the constants that the work order names (5.2) and nothing else; no pinned value of a test has changed (git diff of the tests). Hold the three reference networks of the side trees by a run of " + OF_THE_BUILD + "/hold_against_the_reference.py with " + KIT_OF_THE_BUILD + " as its first argument and a folder of your own as its second: nine files of nine the same bytes, and the forest by its digest.",
  "2. A RUN WITHOUT THE OPTION IS WHAT IT WAS. Run the command on a small case of your own choice that is not the builder's (two eyes among 11, 12, 2001 and 2002, one field, without the far fields), once with the working copy and once with the two modules of vnv as they were at commit " + args.base_commit + " (put a copy of the sources of that commit into your own folder with git show or git archive, which change nothing of the repository, and run the command against that copy in a way that leaves the working copy as it is: say how you did it). rows.csv, values.csv, refused.json, the keys of report.json and the records of the networks folder are the same, and summary.md is the same but for its seconds and megabytes: say exactly which lines differ. And the tests that stood before in tests/test_vnv_capillary_report.py and tests/test_vnv_capillary_anatomy.py stand as they were, test for test (git diff): a changed line of an old test is a finding unless the work order asks for it.",
  "3. A RUN WITH THE OPTION, READ AS A READER WOULD. Run the command with the option on a case of your own (one or two eyes among 11, 12, 2001 and 2002, the two fields at the fovea or one field, without the far fields) and read summary.md WHOLE, as someone would who is handed the report and nothing else. For every sentence ask: is it true of this run? Hold every sentence that begins With side trees against the function that it speaks of, by reading the function. HUNT for a sentence that the builder did not change and that a run with side trees makes untrue or misleading (the map, 3.2 j, lists the ones that its reader saw; look for more): on the tables of a run, on what was built with every row drawn, on the halo and the reach, on the cost that is required of a field, on the pictures, on what is not carried and what was set on a target. Each is a finding, with the sentence quoted. Then the files: rows.csv and values.csv have the same keys for both sets; second_readings.csv and side_trees.csv have what the summary prints; report.json holds both; the pictures are there, the one more among them.",
  "4. THE TWO NEW FUNCTIONS. Read each against its docstring and against the work order (2.4). Then count by hand: draw small networks of your own, in a script of your folder, whose answers you know before you run them, and that are not the builder's: a capillary between two arterial trees, also where one tree leads on to a vein elsewhere; a net that touches an arteriole and a venule through one node; a net that touches venules alone; a ring of capillaries that touches nothing; a capillary that leaves the bed for another bed, for the second count; a vessel between junctions whose two ends stand on one kind; a node 24 and 26 um from the edge of what the network holds; pieces of exactly 10 and exactly 15 um lumen, for the shares of the arterioles and venules; a fork of a tree and the end of a capillary on a tree. Say for each what you expected and what the function gave. Then the refusals: a place that the network does not hold, a bed label outside 0 to 4, what is no Network.",
  "5. THE SECOND READINGS. The default of every function that got a keyword or an argument is what the function did before (point 2 holds the numbers; read the code as well). By label against by role on one network with a vessel of every role. The choice of pieces of the crossings of a circle and of the labelled length: which pieces are in, at exactly 15 um, and is a side tree taken by its lumen as it stands, as the work order rules, and does the sentence say so?",
  "6. THE SECOND BUILD. The halo of the set with side trees is in the row of the field, in the settings and in the summary. A second build that the package refuses for its halo is kept in the words of the package and the run goes on: try it in a script of your own that sets the halo of the second build of that set below the longest tree in the memory of its process (the constant of the module, not a stand-in for the build) and runs the command function on one eye; then show that another error of a second build, raised in the memory of your process, ends the run as it did before. Say what the summary and the row then say.",
  "7. THE RECORDS. In a folder of your own: a run without the option, then a run with the option and --resume in the same directory, and the other way round in another; then a run with the option and --resume after a change of one setting. Say for each which records were taken, which were built again, and whether the run said so. The record of a set without side trees in a run without the option is key for key what it was at commit " + args.base_commit + " (point 2).",
  "8. THE HOLDINGS OF THE BUILDER, DONE AGAIN IN PART. With the kept eye 2001 of the kit (" + MAP + "/eye_2001.pkl, as capillary_report.grown gives an eye): build one of the two fields at the fovea for both sets through the working copy and measure it, and hold every number against " + MAP + "/values.json to the last bit. Then three numbers of the table of the side trees and three second readings against what the scripts of the kit counted (" + MAP + "/second.md, " + MAP + "/trees.md, " + MAP + "/more.md, " + NET + "/point3_rows.csv): the same, or other by a difference of definition that you can name. Read what the builder says of its four holdings and say whether its prints bear it.",
  "9. THE TESTS: does each new test hold what its name says, and can it fail? Try to break them, in a COPY of the package in your own folder and never in the working copy, one thing at a time: the keyword for the reading by label ignored; the function of the ways counting a way through a tree; the second count of the ways equal to the first; the sentences With side trees left out of a summary; a sentence With side trees printed for the set without; the halo of the second build of the set with side trees 0.6 mm; the option building a set with every row drawn; a record that does not carry its set; the second readings measured in a run without the option. Say for each whether a test of the repository sees it, by running the tests against your copy in a way that leaves the working copy as it is (say how), or, where you cannot, by reading. A rule that no test sees is a finding.",
  "10. NO NUMBER OF A FIELD WITH SIDE TREES IN A DOCUMENT, A SOURCE OR A TEST, but what a test computes or holds of a network drawn by hand and the constants of the module: search the diff. No sum of rows and no count of rows that are met, anywhere. No sentence that calls a bed with side trees better, worse, realistic or validated.",
  "11. DOORS, TYPE HINTS, STYLE: every refusal names its entry; type hints on every new function; docstrings and comments in the plain manner of the neighbouring code; no identifier side_trees outside retina/capillaries.py and the list of the sources that hold the name in a string as the test of the modules of the beds has it; nothing in any file about how the work was organised, about tools or about agents, and none of the words that the work order forbids.",
  "12. THE DOCUMENTS: every sentence about what was measured on fields with side trees says what is true now and no more (the command builds and measures such fields; its rows were run on four fields of two eyes while that was built and no number of them is reported; no measurement over eight eyes has been made; no label was read; nobody has judged a picture; the numbers are start values); the constants of octa/dataset.py and their test say the same; the count of the public functions of the measuring module and of those that the targets name; every number of tests that the change touched against a collection (pytest --collect-only -q on the three commands of CLAUDE.md is cheap); the changelog has its entry.",
  "13. RUN, each with its print in a file of your folder: /opt/vev/bin/black --check . and /opt/vev/bin/isort --check . in the working copy; pytest, as: " + PYTEST(REVIEW_OWN) + " , on tests/test_vnv_capillary_anatomy.py, tests/test_vnv_capillary_report.py, tests/test_documents.py, tests/test_packaging.py, tests/test_retina_bed_modules.py, and on the tests of tests/test_octa_dataset.py that the change moved (choose them with -k; the builder ran that file whole, and the coordinator runs the whole suite). Say what the new tests of the report cost in seconds and in megabytes in your run, beside what the builder measured.",
  "14. WHAT THE BUILDER MARKED ITSELF: where it thinks the work order is wrong, what it is not sure of, what it did not do, and its own slips. Say of each mark whether you agree and what should be done. And hold that nothing was left behind: git status and git diff name every changed file, no file that was to be left as it is has changed, and no cache file stands in the working copy that was not there before.",
  "",
  "FINDINGS: each with the file and the line, what is wrong, how it would show, and the mend in words; each marked BLOCKING (the change must not be committed with it), SHOULD (to be mended before anything builds on this change) or NIT. A number that the command gives wrongly, and a sentence of a summary or of a document that is not true, are BLOCKING. Say plainly if you find nothing blocking.",
  "",
  "WHAT YOU DELIVER, in your own folder " + REVIEW_OWN + " : report.md, written as you go.",
  "",
  "RULES.",
  "- You change NOTHING in the working copy: no file, no git command but git status, git diff, git log, git show and git archive. Your scripts, copies, reports and prints go into your own folder and nowhere else. Of the scratch space open nothing but the kit (read only), the builder's folder (read only), your own folder and, read only, " + OF_THE_BUILD + " and " + KIT_OF_THE_BUILD + " . No folder named sealed; nothing of the cache of real data in the home directory but what the tests read by themselves. No real picture is read by anything that you write.",
  "- Python as /opt/vev/bin/python with -B and PYTHONDONTWRITEBYTECODE=1; a script of your own is a file of your folder, never a program on a command line; never the bare word python3; install nothing, download nothing. Set none of the variables MKL_NUM_THREADS, NPY_DISABLE_CPU_FEATURES, OMP_NUM_THREADS, OPENBLAS_CORETYPE, OPENBLAS_NUM_THREADS. No __pycache__ may come to stand in the working copy: look before you end.",
  "- In scripts of your own grow no eye but those of the seeds 11, 12, 2001 and 2002. The seeds 9000 to 9023 are kept for another purpose: never grow, draw or print anything of them, also not a trait.",
  "- The machine has four cores and 16 GB, a process may take 2 GB, and the disk has little room: one run of yours at a time; keep your folder under 500 MB but for the basetemp folder of a run that is under way. The coordinator may run the whole suite of tests on the working copy while you work: other pytest processes on the machine are not yours, leave them alone; the machine is shared, so the seconds of your runs are no measurements but where you say what else ran.",
  "- A time in your report is read from the clock (date -u), never guessed.",
  "- A reminder of the session may show you a list of tasks. It is not for you: take nothing from it.",
  "- If a built-in safeguard stops or refuses something, do not try another way round it; say what was refused.",
  "- " + args.open_times + " A restart would cut you off: WRITE YOUR REPORT AS YOU GO, and start a run that takes more than a few minutes as a process of its own that outlasts you. If you find a report in your folder at your start, somebody before you was cut off: read it and go on from it.",
  "- Be back by " + args.reviewer_back_by + " (read the clock with date -u). An honest part by then is worth more than a whole later.",
].join("\n")

const REVIEW_SCHEMA = {
  type: "object",
  properties: {
    report_file: { type: "string" },
    sha256_of_the_report: { type: "string" },
    in_one_paragraph: { type: "string" },
    findings: { type: "array", items: { type: "object", properties: { mark: { type: "string" }, file_and_line: { type: "string" }, what_is_wrong: { type: "string" }, the_mend: { type: "string" } }, required: ["mark", "file_and_line", "what_is_wrong", "the_mend"] } },
    anything_blocking: { type: "string" },
    nothing_of_a_build_changes: { type: "string" },
    a_run_without_the_option: { type: "string" },
    a_summary_as_a_reader: { type: "string" },
    the_two_new_functions_by_hand: { type: "string" },
    the_second_readings: { type: "string" },
    the_second_build_and_the_records: { type: "string" },
    the_holdings_done_again: { type: "string" },
    broken_on_purpose: { type: "array", items: { type: "object", properties: { what: { type: "string" }, seen_by_a_test: { type: "string" } }, required: ["what", "seen_by_a_test"] } },
    the_documents: { type: "string" },
    the_marks_of_the_builder: { type: "string" },
    runs: { type: "array", items: { type: "object", properties: { what: { type: "string" }, outcome: { type: "string" } }, required: ["what", "outcome"] } },
    parts_not_done: { type: "string" },
    refused_by_a_safeguard: { type: "string" },
  },
  required: ["report_file", "sha256_of_the_report", "in_one_paragraph", "findings", "anything_blocking", "nothing_of_a_build_changes", "a_run_without_the_option", "a_summary_as_a_reader", "the_two_new_functions_by_hand", "the_second_readings", "the_second_build_and_the_records", "the_holdings_done_again", "broken_on_purpose", "the_documents", "the_marks_of_the_builder", "runs", "parts_not_done", "refused_by_a_safeguard"],
}

phase("Review")
const reviewer = await agent(REVIEW, { label: "reviewer of the report on fields with side trees", phase: "Review", schema: REVIEW_SCHEMA })
return {
  key: "capillary_look_slice_d",
  stage: STAGE,
  lost: reviewer ? [] : ["reviewer"],
  builder: builder,
  reviewer: reviewer || null,
  folders: { builder: BUILD_OWN, reviewer: REVIEW_OWN },
}
