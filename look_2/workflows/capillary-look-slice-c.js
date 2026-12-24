export const meta = {
  name: "capillary-look-slice-c",
  description: "Data sets with side trees: one builder lets the data set command take networks with side trees and makes a data set say what it then holds (a column, the sentences of its README, the door of its arguments), and closes four doors of the generator of the side trees; then one reviewer who made none of it reads the whole change, writes such data sets itself and tries to break it",
  phases: [
    { title: "Build", detail: "one builder changes the working copy: the door of the command, a column, the sentences of a README with side trees, four doors of the generator, tests and documents" },
    { title: "Review", detail: "one reviewer reads the whole change, writes data sets with and without side trees, reads their READMEs as a recipient, tries to break the tests, runs the checks" },
  ],
}

const NEEDED = ["kit", "own_root", "scratch", "working_copy", "base_commit", "open_times", "builder_back_by", "reviewer_back_by"]
if (!args) { throw new Error("the call gives: " + NEEDED.join(", ")) }
for (const key of NEEDED) { if (args[key] === undefined || args[key] === null || args[key] === "") { throw new Error("the call does not give " + key) } }
const KIT = args.kit
const ROOT = args.own_root
const SCRATCH = args.scratch
const COPY = args.working_copy
const BUILD_OWN = ROOT + "/builder"
const REVIEW_OWN = ROOT + "/reviewer"
const OF_THE_BUILD = SCRATCH + "/capillary_look/slice_b/builder"
const KIT_OF_THE_BUILD = SCRATCH + "/capillary_look/slice_b_kit"

const HEAD = [
  "You work on a research package that simulates the vessels of the human retina and what an OCT angiography device shows of them, and that writes simulated scans with their labels and with the truth in depth as data sets, for training methods of image analysis. Its owner judged the pictures: the wide vessels look right, the fine vessels look like spiderwebs, where real scans have a fractal look, with capillaries like tiny veins and arteries. The answer that is being built is a pattern of the fine vessels with side trees: small arterioles and venules that are grown as trees from the drawn vessels, once for an eye, with capillaries grown between them. The package builds a field with side trees behind a switch that is off by default (the parameter side_trees of the capillary beds). Its command that writes data sets refuses them, because the README of a data set says what its networks are and no sentence of it knows the side trees. This change lets a data set take side trees and makes it say what it then holds. A second, small part of the change closes four doors of the generator of the side trees.",
].join("\n")

const PYTEST = (own) => "cd " + COPY + " && PYTHONDONTWRITEBYTECODE=1 nice -n 15 /opt/vev/bin/python -B -m pytest -p no:cacheprovider --basetemp=" + own + "/basetemp_N FILES (a new N for every run; one run at a time; remove a basetemp folder of yours when its run is read: rm -r with its full path, after looking)"

const BUILDER = [
  HEAD,
  "",
  "YOU ARE THE BUILDER. You change the working copy " + COPY + " (a git checkout on the branch claude/vivarium-simulation-modernize-ibx4a5; it is clean at your start, at commit " + args.base_commit + ", and nobody else changes it while you work). The instructions of the repository (its CLAUDE.md) are given to you: mind what they say of the data sets (the section Datasets, the entry of octa/dataset.py, the Dataset Rules), of doors, of the side trees (the entries of retina/side_trees.py and retina/capillaries.py and the rule that side trees are behind a switch), of testing, of packaging and of code style.",
  "",
  "READ FIRST, whole: " + KIT + "/README_slice_c.md (THE WORK ORDER: what is decided, point by point, the tests, the documents, the rules of the work, what to run at the end). Then, of the package: src/vivarium_eye_vessels/octa/dataset.py (about 7,400 lines: its docstring and the constants at its head; the functions that ask the arguments of a run; the class of the source of the scenes; the functions that make the row of a scan and of a scene; and every function that writes a part of the README or of the data dictionary: read each part that you change whole, with its neighbours), src/vivarium_eye_vessels/retina/side_trees.py whole, and of src/vivarium_eye_vessels/retina/capillaries.py the door of the parameters of a field and check_field. Of the tests: the helpers at the head of tests/test_octa_dataset.py, its tests that grow an eye, its two tests of the refusals of side trees and its tests that read a README; and the tests of what the generator of the side trees refuses in tests/test_retina_side_trees.py.",
  "",
  "THE ORDER OF THE WORK. After each stage the tests of the files that it touched pass, and your report says so with the print.",
  "1. PART 2 of the work order (the four doors, the bound, the one test): the module of the side trees and its test file. It is small: do it first and run its test file.",
  "2. THE PUBLIC DOOR of the capillary model, with its test.",
  "3. THE DOOR OF THE COMMAND (1.1 and 1.2 of the work order): the two refusals go, the public door is asked, and the tests and sentences that the change moves are brought up to date.",
  "4. THE COLUMN AND THE ENTRY (1.3), with the data dictionary.",
  "5. THE SENTENCES OF A README (1.4). Before you word one: write a small data set with side trees with the working copy as it then stands and READ ITS README AND ITS DATA DICTIONARY WHOLE, as someone would who is handed the data set and nothing else. List every sentence that side trees make untrue or that leaves the reader with a wrong picture of what the networks are. Then write the sentences, write the data set again, and read it again.",
  "6. THE TRUTH IN DEPTH on one scene with side trees and the same scene without (1.5).",
  "7. THE TESTS (1.6), and the old ones that the change moves.",
  "8. THE DOCUMENTS and the numbers of tests (1.7).",
  "9. WHAT THE WORK ORDER HAS YOU RUN AT THE END, each with its print caught in a file of your folder; pytest as: " + PYTEST(BUILD_OWN) + " . The script that holds the three reference networks of the side trees is " + OF_THE_BUILD + "/hold_against_the_reference.py (run it with " + KIT_OF_THE_BUILD + " as its first argument and a folder of your own as its second).",
  "",
  "WHERE THE WORK ORDER LEAVES YOU ROOM (the words of the sentences, the names of private functions and of the entry of dataset.json, where a constant lives, the form of the new tests), decide as the neighbouring code and the neighbouring sentences would, and write each decision into your report with one line of why. Where you think that the work order is wrong, do NOT follow it silently and do not depart from it silently: write what you found and what you did, and mark it for the coordinator.",
  "",
  "WHAT YOU DELIVER, in " + BUILD_OWN + " : report.md, written as you go, with a line at its head that says how far you are, and with everything that the last section of the work order names.",
  "",
  "RULES.",
  "- You change files of the working copy with your file tools, and only what the work order names or what a test of the repository asks for. git is read only for you: git status, git diff, git log, git show; no add, commit, stash, checkout, reset, restore, clean or any other command that changes the repository or its index. Leave as they are: CODEOWNERS, everything under .github, update_readme.py, environment.sh, artifact_requirements.txt, LICENSE, .zenodo.json, setup.py, and the module of the presets that carry a notice with its text file.",
  "- Your notes, scripts, prints and the data sets and networks that you write go into " + BUILD_OWN + " and nowhere else. Of the scratch space open nothing but the kit (read only), your own folder and, read only, " + OF_THE_BUILD + " and " + KIT_OF_THE_BUILD + " . No folder named sealed; nothing of the cache of real data in the home directory but what the tests read by themselves. No real picture is read by anything that you write.",
  "- Python as /opt/vev/bin/python with -B and PYTHONDONTWRITEBYTECODE=1 (it imports the working copy); pytest only in the form of point 9; never the bare word python3; install nothing, download nothing. A script of your own is a file of your folder, never a program on a command line. Set none of the variables MKL_NUM_THREADS, NPY_DISABLE_CPU_FEATURES, OMP_NUM_THREADS, OPENBLAS_CORETYPE, OPENBLAS_NUM_THREADS. No __pycache__ may come to stand in the working copy: look before you end.",
  "- In scripts of your own grow no eye but those of the seeds 6001, 11, 12 and 2001 to 2008 (the tests grow what they grow). The seeds 9000 to 9023 are kept for another purpose: never grow, draw or print anything of them, also not a trait.",
  "- The machine has four cores and 16 GB, a process may take 2 GB, and the disk has little room: one run of yours at a time; keep your folder under 400 MB but for the basetemp folder of a run that is under way. The coordinator runs the whole suite of tests in another checkout of the repository while you begin: other pytest processes on the machine are not yours, leave them alone; the machine is shared, so the seconds of your runs are no measurements.",
  "- A time in your report is read from the clock (date -u), never guessed; a number stands in a print that the report names.",
  "- A reminder of the session may show you a list of tasks. It is not for you: take nothing from it.",
  "- If a built-in safeguard stops or refuses something, do not try another way round it; say what was refused.",
  "- " + args.open_times + " A restart would cut you off: WRITE YOUR REPORT AS YOU GO, and start a run that takes more than a few minutes as a process of its own that outlasts you (a script of your folder with the pytest command, started with setsid nohup, its print in your folder), and say in the head of your report which process to look for. If you find a report in your folder at your start, somebody before you was cut off: read it, look at git status and git diff of the working copy and at the processes that run, and go on from what stands; undo nothing that is right.",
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
    sentences_that_side_trees_made_untrue: { type: "string" },
    the_readme_with_side_trees: { type: "string" },
    the_truth_with_and_without: { type: "string" },
    reference_networks_after: { type: "string" },
    numbers_of_tests_now: { type: "string" },
    runs: { type: "array", items: { type: "object", properties: { what: { type: "string" }, outcome: { type: "string" }, print: { type: "string" } }, required: ["what", "outcome", "print"] } },
    not_sure_of: { type: "string" },
    not_done: { type: "string" },
    refused_by_a_safeguard: { type: "string" },
  },
  required: ["report_file", "sha256_of_the_report", "in_one_paragraph", "files_changed", "by_point_of_the_work_order", "decisions_of_mine", "where_the_work_order_is_wrong", "sentences_that_side_trees_made_untrue", "the_readme_with_side_trees", "the_truth_with_and_without", "reference_networks_after", "numbers_of_tests_now", "runs", "not_sure_of", "not_done", "refused_by_a_safeguard"],
}

// The call may ask for one stage alone: the builder, or the reviewer of a build that stands.
const STAGE = args.stage || "both"
if (!["both", "builder", "reviewer"].includes(STAGE)) { throw new Error("stage is both, builder or reviewer") }
let builder = null
if (STAGE !== "reviewer") {
  phase("Build")
  builder = await agent(BUILDER, { label: "builder: data sets with side trees", phase: "Build", schema: BUILDER_SCHEMA })
  if (!builder) {
    return { key: "capillary_look_slice_c", stage: STAGE, lost: ["builder"], builder: null, reviewer: null, folders: { builder: BUILD_OWN, reviewer: REVIEW_OWN } }
  }
  if (STAGE === "builder") {
    return { key: "capillary_look_slice_c", stage: STAGE, lost: [], builder: builder, reviewer: null, folders: { builder: BUILD_OWN, reviewer: REVIEW_OWN } }
  }
}

const REVIEW = [
  "You are a reviewer: exact, adversarial, and with no stake in the answer.",
  "",
  HEAD,
  "",
  "A builder has made that change in the working copy " + COPY + " (a git checkout; it was clean at commit " + args.base_commit + " before; the instructions of the repository, CLAUDE.md, are given to you). Its notes: " + BUILD_OWN + "/report.md. You made none of it. The change will be committed and pushed to a public repository if it stands, and data sets that are written with it will be handed to people who train methods on them and who read nothing but the README and the data dictionary of a data set: you try to find what is wrong with the change, and above all what a data set would say that is not true.",
  "",
  "READ FIRST, whole: " + KIT + "/README_slice_c.md (the work order that the builder had). Then git status and git diff of the working copy (read only), every changed function of src whole with its neighbours, the changed parts of the tests and of the documents, and the builder's report.",
  "",
  "WHAT TO HOLD.",
  "1. NOTHING OF A BUILD CHANGES. The diff of retina/capillaries.py is the public door alone, and what the door of the parameters refuses is what it refused; the diff of retina/side_trees.py is Part 2 of the work order alone and touches no decision of the growth; no other module of retina has changed but where it documents the interface. Hold the three reference networks of the side trees by a run of " + OF_THE_BUILD + "/hold_against_the_reference.py with " + KIT_OF_THE_BUILD + " as its first argument and a folder of your own as its second: nine files of nine the same bytes, and the forest by its digest. Say that the builder changed no pinned value of a test (git diff of the tests).",
  "2. A DATA SET WITHOUT SIDE TREES IS WHAT IT WAS, but for the new column, the new entry and the sentences of the data dictionary on them. Write one small data set twice, with the same arguments: once with the working copy and once with the package as it was at commit " + args.base_commit + " (put a copy of its sources into your own folder with git show or git archive, which change nothing of the repository, and run the command of the data sets against that copy in a way that leaves the working copy as it is: say how you did it). Compare the two trees file by file and say exactly which files differ and in what. Do it for networks that are given (the helpers of the tests make such networks) and, if the time allows, for one eye that the command grows.",
  "3. THE README OF A DATA SET WITH SIDE TREES. Write two with the working copy: one of an eye that the command grows with side trees (the smallest build that takes them; the builder's report says what it used), and one of given networks of which some have side trees and some have none. Read each README and each data dictionary WHOLE, as someone would who is handed the data set and nothing else. For every sentence ask: is it true of these files? Are the facts that the work order asks for (its 1.4, points 1 to 4) all there, each with the right number of the run? And HUNT for a sentence that the builder did not change and that side trees make untrue or misleading: on what the capillaries of a bed are, on which vessels are arteries and veins, on the roles of the pieces, on what was measured on the beds or on pictures of eyes of the model, on what the known misses are findings of, on the counts of the section on the truth in depth, on the harness folders. Each such sentence is a finding, with the sentence quoted.",
  "4. THE DOOR OF THE COMMAND. By the function and by the command, each with its exit code and with the directory looked at afterwards: side_trees 1 with stems 0; a tree_piece above 0.017 mm with side trees; a halo below 0; a number of the side trees with which no forest can be grown. Say which refusals moved from the first build of a field to the door and whether the tests and the documents say so. A network that is given and has side trees is taken. Importing the module of the data sets still loads no module of the beds (which test holds it), and the stand-ins that the tests put in the place of the generator have the new door.",
  "5. THE COLUMN: it is in scans.parquet, in the row of a scan and in the data dictionary, with the right value for every scan of a mixed data set and of a run of networks of before the format; the closing step refuses a data set whose table lacks it (try it on a copy of a data set in your own folder).",
  "6. THE LABELS AND THE TRUTH on one scene with side trees of your own (an eye among 11, 12 and 2001 to 2008 and a field of your choice, the small pattern of the tests or a preset without a notice): the labels are made and the truth is of one mind; count for yourself what kind the pieces of side trees have in the labels and in the truth, and hold the sentence of the README on the labels (the work order, 1.4, point 4) and its number against your count. Compare the counts of the faults of depth with and without side trees on that scene with what the builder reports for its scene: does a count read a side tree in a way that makes a sentence untrue?",
  "7. PART 2. Each of the four doors refuses by the name of its entry: try the values of the work order and their neighbours (a box 1e17, 1e18, 1e19 and 1e300 mm from zero, in the lattice and in the growth; a capillary lumen and a port radius of 10**400, of infinity, of a fraction, of a numpy number, of text and of a truth value; the numbers of the rule as whole numbers of 400 digits, as fractions and as numpy numbers; an array without an axis where one number for every node or for every tree is asked). The bound on the forced nodes of a tree at an end: what is the largest value taken and the least refused, and is the refusal by name? The new case of the mask: in a COPY of the module in your own folder, make the growth hold the answer of the mask at its first asking only, and show that the new case then fails and that it passes with the module as it is. No pinned forest and no pinned number of the rule has changed.",
  "8. THE TESTS: does each new test hold what its name says, and can it fail? Try to break them, in a COPY of the package in your own folder and never in the working copy, one thing at a time: the column always false; the sentences of side trees left out of a README; the count of the scenes with side trees wrong for a mixed data set; the public door not asked by the command; the public door taking side trees with every row drawn. Say for each whether a test of the repository sees it, by running the tests against your copy in a way that leaves the working copy as it is (say how), or, where you cannot, by reading. A rule that no test sees is a finding.",
  "9. DOORS, TYPE HINTS, STYLE: every refusal names its entry; type hints on every new function; docstrings and comments in the plain manner of the neighbouring code; nothing in any file about how the work was organised, about tools or about agents, and none of the words that the work order forbids.",
  "10. THE DOCUMENTS: every number that the change touched against the code and against a collection of the tests (pytest --collect-only -q on the three commands of CLAUDE.md is cheap); every sentence about data sets with side trees says no more than was done (a data set can be written with them; nothing was measured on one, no picture of one was judged, no label was read on one); every place that said that no data set is written with side trees says what is so now; the changelog has an entry for each of the two parts.",
  "11. RUN, each with its print in a file of your folder: /opt/vev/bin/black --check . and /opt/vev/bin/isort --check . in the working copy; pytest, as: " + PYTEST(REVIEW_OWN) + " , on tests/test_retina_side_trees.py, on tests/test_documents.py, tests/test_packaging.py, tests/test_retina_bed_modules.py, tests/test_octa_package.py and tests/test_retina_capillaries_side_trees.py, and on the tests of tests/test_octa_dataset.py that the change added or moved (choose them with -k; the builder ran that file whole, and the coordinator runs the whole suite).",
  "12. WHAT THE BUILDER MARKED ITSELF: where it thinks the work order is wrong, what it is not sure of, what it did not do, and its own slips. Say of each mark whether you agree and what should be done. And hold that nothing was left behind: git status and git diff name every changed file, no file that was to be left as it is has changed, and no cache file stands in the working copy that was not there before.",
  "",
  "FINDINGS: each with the file and the line, what is wrong, how it would show, and the mend in words; each marked BLOCKING (the change must not be committed with it), SHOULD (to be mended before anything builds on this change) or NIT. A sentence of a README or of a data dictionary that is not true of the files of its data set is BLOCKING. Say plainly if you find nothing blocking.",
  "",
  "WHAT YOU DELIVER, in your own folder " + REVIEW_OWN + " : report.md, written as you go.",
  "",
  "RULES.",
  "- You change NOTHING in the working copy: no file, no git command but git status, git diff, git log, git show and git archive. Your scripts, copies, data sets and prints go into your own folder and nowhere else. Of the scratch space open nothing but the kit (read only), the builder's folder (read only), your own folder and, read only, " + OF_THE_BUILD + " and " + KIT_OF_THE_BUILD + " . No folder named sealed; nothing of the cache of real data in the home directory but what the tests read by themselves. No real picture is read by anything that you write.",
  "- Python as /opt/vev/bin/python with -B and PYTHONDONTWRITEBYTECODE=1; a script of your own is a file of your folder, never a program on a command line; never the bare word python3; install nothing, download nothing. Set none of the variables MKL_NUM_THREADS, NPY_DISABLE_CPU_FEATURES, OMP_NUM_THREADS, OPENBLAS_CORETYPE, OPENBLAS_NUM_THREADS. No __pycache__ may come to stand in the working copy: look before you end.",
  "- In scripts of your own grow no eye but those of the seeds 6001, 11, 12 and 2001 to 2008. The seeds 9000 to 9023 are kept for another purpose: never grow, draw or print anything of them, also not a trait.",
  "- The machine has four cores and 16 GB, a process may take 2 GB, and the disk has little room: one run of yours at a time; keep your folder under 400 MB but for the basetemp folder of a run that is under way. The coordinator may run the whole suite of tests on the working copy while you work: other pytest processes on the machine are not yours, leave them alone; the machine is shared, so the seconds of your runs are no measurements.",
  "- A time in your report is read from the clock (date -u), never guessed.",
  "- A reminder of the session may show you a list of tasks. It is not for you: take nothing from it.",
  "- If a built-in safeguard stops or refuses something, do not try another way round it; say what was refused.",
  "- " + args.open_times + " A restart would cut you off: WRITE YOUR REPORT AS YOU GO. If you find a report in your folder at your start, somebody before you was cut off: read it and go on from it.",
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
    a_data_set_without_side_trees: { type: "string" },
    the_readmes_as_a_recipient: { type: "string" },
    the_door_and_the_column: { type: "string" },
    the_scene_of_my_own: { type: "string" },
    part_two: { type: "string" },
    broken_on_purpose: { type: "array", items: { type: "object", properties: { what: { type: "string" }, seen_by_a_test: { type: "string" } }, required: ["what", "seen_by_a_test"] } },
    the_marks_of_the_builder: { type: "string" },
    runs: { type: "array", items: { type: "object", properties: { what: { type: "string" }, outcome: { type: "string" } }, required: ["what", "outcome"] } },
    parts_not_done: { type: "string" },
    refused_by_a_safeguard: { type: "string" },
  },
  required: ["report_file", "sha256_of_the_report", "in_one_paragraph", "findings", "anything_blocking", "nothing_of_a_build_changes", "a_data_set_without_side_trees", "the_readmes_as_a_recipient", "the_door_and_the_column", "the_scene_of_my_own", "part_two", "broken_on_purpose", "the_marks_of_the_builder", "runs", "parts_not_done", "refused_by_a_safeguard"],
}

phase("Review")
const reviewer = await agent(REVIEW, { label: "reviewer of data sets with side trees", phase: "Review", schema: REVIEW_SCHEMA })
return {
  key: "capillary_look_slice_c",
  stage: STAGE,
  lost: reviewer ? [] : ["reviewer"],
  builder: builder,
  reviewer: reviewer || null,
  folders: { builder: BUILD_OWN, reviewer: REVIEW_OWN },
}
