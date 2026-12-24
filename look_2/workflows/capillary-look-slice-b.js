export const meta = {
  name: "capillary-look-slice-b",
  description: "The pattern of the fine vessels in the package: one builder puts the build under the switch side_trees into the working copy (parameters, the forest of an eye kept on its plan, the step of a field, tests, documents) and holds it piece for piece against the reference networks; then one reviewer who made none of it reads the whole change and tries to break it",
  phases: [
    { title: "Build", detail: "one builder changes the working copy: parameters, the forest of an eye, the build of a field under the switch, tests and documents; held against three reference networks" },
    { title: "Review", detail: "one reviewer reads the whole change, holds the reference networks with a script of its own, tries to break the tests, runs the checks" },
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
const GENERATOR = SCRATCH + "/capillary_look/step1/generator"
const OLD_SRC = SCRATCH + "/wt/deck_63a8d88/src"

const HEAD = [
  "You work on a research package that simulates the vessels of the human retina and what an OCT angiography device shows of them. Its owner judged the pictures: the wide vessels look right, the fine vessels look like spiderwebs, where real scans have a fractal look, with capillaries like tiny veins and arteries. The answer that is being built is a new pattern of the fine vessels: small side trees of arterioles and venules, grown once for an eye, and capillaries grown between them. The generator of the side trees is in the package already and no build reads it yet. The whole pattern was built outside the package on one eye, and its rules and its networks are kept. This change puts the build into the package, behind a switch that is off by default.",
].join("\n")

const PYTEST = (own) => "cd " + COPY + " && PYTHONDONTWRITEBYTECODE=1 nice -n 15 /opt/vev/bin/python -B -m pytest -p no:cacheprovider --basetemp=" + own + "/basetemp_N FILES (a new N for every run; one run at a time; remove a basetemp folder of yours when its run is read: rm -r with its full path, after looking)"

const BUILDER = [
  HEAD,
  "",
  "YOU ARE THE BUILDER. You change the working copy " + COPY + " (a git checkout on the branch claude/vivarium-simulation-modernize-ibx4a5; it is clean at your start, at commit " + args.base_commit + ", and nobody else changes it while you work). The instructions of the repository (its CLAUDE.md) are given to you: mind what they say of testing, of the modules of retina, of the capillary bed rules, of the data sets, of packaging and of code style.",
  "",
  "READ FIRST, whole and in this order: " + KIT + "/README_slice_b.md (THE WORK ORDER: what is decided, the 19 parameters, the forest of an eye, the build under the switch point by point, the tests, the documents, the rules of the work); " + KIT + "/mixture/RULES.md (the rules of the pattern in the order of the build); " + KIT + "/mixture/mixture_mended.py (the script that builds the reference networks; 574 lines); of " + KIT + "/mixture/make_forest.py the functions eye_mask and sends_of and the part of main that grows the forest and its lumens; then the three reports of " + KIT + "/maps (they are long, and they are your map of every function, test and document that this change touches; read each whole before you change the files that it covers). KIT in the work order is " + KIT + " .",
  "",
  "THE ORDER OF THE WORK. After each stage the tests of the files that it touched pass, and your report says so with the print.",
  "1. THE PARAMETERS AND THE STREAM, with every table and count of the tests and of the documents that they move (the map of the books has them by file and line). Nothing is built differently yet: with the switch off the nodes, the segments and the layer file of every field are the bytes that they were.",
  "2. THE FOREST OF AN EYE: the method of the plan that keeps, the maker in capillaries, the count of the ten eyes for the door of the generator, and the digest of the forest of eye 6001 with its lumens (the work order says against what).",
  "3. THE STEP OF A BUILD UNDER THE SWITCH, point by point as the work order has it: the refusals (side trees with every row drawn, a small halo, drawn pieces that are too long), the trees of the box by the node, depth and waviness, the pieces, the take-off, the places and the tips, the growth of the superficial bed with the rules of the net, the description.",
  "4. HELD AGAINST THE REFERENCE: the three networks, the same bytes in the node table, the segment table and the layer file. Where a byte differs, find the first stage at which the package and the script part, and mend the package (or show that the script is wrong). This is the judge of stage 3: do not go on to the tests while it fails.",
  "5. THE REFUSAL OF octa_dataset.",
  "6. THE NEW TESTS of the work order, and the old ones that the change moves. Look at a field before you write that nothing is left standing in it.",
  "7. THE DOCUMENTS of the work order. They describe the package as it is after your change.",
  "8. RUN, each with its print caught in a file of your folder: /opt/vev/bin/black --check . and /opt/vev/bin/isort --check . in the working copy; then pytest, as: " + PYTEST(BUILD_OWN) + " , on every test file that you changed or added and on tests/test_documents.py, tests/test_packaging.py, tests/test_retina_bed_modules.py, tests/test_retina_bed_params.py, tests/test_retina_tissue.py, tests/test_retina_wiring.py, tests/test_retina_fields.py, tests/test_retina_places.py, tests/test_retina_drawn_table.py, tests/test_retina_beds.py, tests/test_retina_capillaries.py, tests/test_retina_capillaries_rules.py, tests/test_retina_capillaries_flow.py, tests/test_retina_side_trees.py, tests/test_vasculature_component.py, tests/test_reference_prototype.py and tests/test_octa_dataset.py (the last takes long; run it once, at the end). Do not run the whole suite: the coordinator does that after you.",
  "",
  "WHERE THE WORK ORDER LEAVES YOU ROOM (the names of private functions, how the fields are told the take-off, how the places are told the trees, where a constant lives, the form of the new tests), decide as the neighbouring code would, and write each decision into your report with one line of why. Where you think that the work order is wrong, do NOT follow it silently and do not depart from it silently: write what you found, take the way that keeps the reference networks, and mark it for the coordinator.",
  "",
  "WHAT YOU DELIVER, in " + BUILD_OWN + " : report.md, written as you go, with a line at its head that says how far you are: what you changed, file by file; the decisions that you made; the count of the ten eyes; the holds against the reference with their prints (the digest of the forest; for each of the three networks the SHA-256 of the three files beside those of the reference); the tests that you added (how many) and the numbers of tests that the documents now give; what you ran, with its print and what passed, failed and was skipped; what the solve of the blood does with parts of trees without their foot; the widest gap of a seed candidate of the superficial bed in the fields that you built under the switch, and how many candidates had theirs held at the bound, and for the field of your test of two halos how many candidates of the superficial bed have a gap above 0.5 mm under the switch and how many of them the held gap decides otherwise (the work order says why); what you are not sure of; what is not done.",
  "",
  "RULES.",
  "- You change files of the working copy with your file tools, and only what the work order names or what a test of the repository asks for. git is read only for you: git status, git diff, git log, git show; no add, commit, stash, checkout, reset, restore, clean or any other command that changes the repository or its index. Leave as they are: CODEOWNERS, everything under .github, update_readme.py, environment.sh, artifact_requirements.txt, LICENSE, .zenodo.json, setup.py, and the module of the presets that carry a notice with its text file.",
  "- Your notes, scripts, prints and the networks that you hold against the reference go into " + BUILD_OWN + " and nowhere else. Of the scratch space open nothing but the kit (read only), your own folder and, read only, " + GENERATOR + " and " + OLD_SRC + " (the script of the reference loads the generator outside the package and the package of an older commit from there; you may run it as the work order says, with your own folder as its second argument). No folder named sealed; nothing of the cache of real data in the home directory but what the tests read by themselves.",
  "- Python as /opt/vev/bin/python with -B and PYTHONDONTWRITEBYTECODE=1 (it imports the working copy); pytest only as point 8 says; never the bare word python3; install nothing, download nothing. A script of your own is a file of your folder, never a program on a command line. Set none of the variables MKL_NUM_THREADS, NPY_DISABLE_CPU_FEATURES, OMP_NUM_THREADS, OPENBLAS_CORETYPE, OPENBLAS_NUM_THREADS. No __pycache__ may come to stand in the working copy: look before you end.",
  "- In scripts of your own grow no eye but those of the seeds 6001, 11, 12 and 2001 to 2008 (the tests grow what they grow). The seeds 9000 to 9023 are kept for another purpose: never grow, draw or print anything of them, also not a trait.",
  "- The machine has four cores and 16 GB, a process may take 2 GB, and the disk has little room: one run of yours at a time; keep your folder under 400 MB.",
  "- A time in your report is read from the clock (date -u), never guessed; a number stands in a print that the report names.",
  "- A reminder of the session may show you a list of tasks. It is not for you: take nothing from it.",
  "- If a built-in safeguard stops or refuses something, do not try another way round it; say what was refused.",
  "- " + args.open_times + " A restart would cut you off: WRITE YOUR REPORT AS YOU GO. If you find a report in your folder at your start, somebody before you was cut off: read it, look at git status and git diff of the working copy, and go on from what stands; undo nothing that is right.",
  "- Be back by " + args.builder_back_by + " (read the clock with date -u). If you cannot end by then, leave the working copy in a state in which black, isort and the tests of the files that you touched pass, and say exactly what is not done.",
].join("\n")

const BUILDER_SCHEMA = {
  type: "object",
  properties: {
    report_file: { type: "string" },
    sha256_of_the_report: { type: "string" },
    in_one_paragraph: { type: "string" },
    files_changed: { type: "array", items: { type: "string" } },
    decisions_of_mine: { type: "array", items: { type: "object", properties: { what: { type: "string" }, why: { type: "string" } }, required: ["what", "why"] } },
    where_the_work_order_is_wrong: { type: "string" },
    digest_of_the_forest_by_the_package: { type: "string" },
    reference_networks: { type: "array", items: { type: "object", properties: { name: { type: "string" }, same_bytes_in_the_three_files: { type: "string" }, print: { type: "string" } }, required: ["name", "same_bytes_in_the_three_files", "print"] } },
    eyes_counted_for_the_door: { type: "string" },
    tests_added: { type: "integer" },
    numbers_of_tests_now: { type: "string" },
    runs: { type: "array", items: { type: "object", properties: { what: { type: "string" }, outcome: { type: "string" }, print: { type: "string" } }, required: ["what", "outcome", "print"] } },
    not_sure_of: { type: "string" },
    not_done: { type: "string" },
    refused_by_a_safeguard: { type: "string" },
  },
  required: ["report_file", "sha256_of_the_report", "in_one_paragraph", "files_changed", "decisions_of_mine", "where_the_work_order_is_wrong", "digest_of_the_forest_by_the_package", "reference_networks", "eyes_counted_for_the_door", "tests_added", "numbers_of_tests_now", "runs", "not_sure_of", "not_done", "refused_by_a_safeguard"],
}

// The call may ask for one stage alone: the builder, or the reviewer of a build that stands.
const STAGE = args.stage || "both"
if (!["both", "builder", "reviewer"].includes(STAGE)) { throw new Error("stage is both, builder or reviewer") }
let builder = null
if (STAGE !== "reviewer") {
  phase("Build")
  builder = await agent(BUILDER, { label: "builder: the build under the switch side_trees", phase: "Build", schema: BUILDER_SCHEMA })
  if (!builder) {
    return { key: "capillary_look_slice_b", stage: STAGE, lost: ["builder"], builder: null, reviewer: null, folders: { builder: BUILD_OWN, reviewer: REVIEW_OWN } }
  }
  if (STAGE === "builder") {
    return { key: "capillary_look_slice_b", stage: STAGE, lost: [], builder: builder, reviewer: null, folders: { builder: BUILD_OWN, reviewer: REVIEW_OWN } }
  }
}

const REVIEW = [
  "You are a reviewer: exact, adversarial, and with no stake in the answer.",
  "",
  HEAD,
  "",
  "A builder has made that change in the working copy " + COPY + " (a git checkout; it was clean at commit " + args.base_commit + " before; the instructions of the repository, CLAUDE.md, are given to you). Its notes: " + BUILD_OWN + "/report.md. You made none of it. The change will be committed and pushed to a public repository if it stands: you try to find what is wrong with it.",
  "",
  "READ FIRST, whole: " + KIT + "/README_slice_b.md (the work order that the builder had; KIT in it is " + KIT + " ), " + KIT + "/mixture/RULES.md and " + KIT + "/mixture/mixture_mended.py. Then git status and git diff of the working copy (read only), every changed and every new file of src whole, the changed parts of the tests and of the documents, and the builder's report. The three reports of " + KIT + "/maps say where things stood before the change.",
  "",
  "WHAT TO HOLD.",
  "1. WITH THE SWITCH OFF NOTHING IS BUILT DIFFERENTLY. Read every changed line of src for a way in which a build with side_trees 0 could differ (an order of nodes, a default of a new argument, a dictionary that is changed in place, a lattice that is read once more). The pins of the beds and of the fields and the reference test pass unchanged: say which tests you ran for it and that the builder changed none of their pinned values (git diff of the tests).",
  "2. WHO READS THE SWITCH AND THE NEW NAMES: capillaries alone; places.py and fields.py are told and read none of the 19 names; beds.py, nerve_fibre.py, interchange.py, hemo.py, layers.py, side_trees.py are unchanged; tissue.py has one stream more; wiring.py has one method more.",
  "3. THE RULES, one by one, against the work order and RULES.md: the refusal of side_trees 1 with stems 0 (where a field is begun, at check_field, at the setup of the observer; and that bed_params.parameters does not refuse it); the refusal of a small halo and of a tree_piece above 0.017 mm; by the node on the padded box; the two errors of the build; depth (a node at or beyond the blend has the depth of the sheet with no arithmetic); the share of the waviness times that of the place; the order of nodes and pieces; the roles, kinds, lumens and names; the take-off (all pieces of the forest, the order of the sum, 18 passes along x and then y, 0 beyond the array, not below 0); the places (rows of twigs send no tip; which tree nodes are places; a leaf is a leaf of the eye; the heading from the forest; the draws and the order of the tips); the growth (the dictionary of the one call; build.params not touched); the description (the key under the switch alone). For each: the line of the package, and HOLDS or what is wrong.",
  "4. THE REFERENCE, with a script of your own in your own folder: the forest of the eye of " + KIT + "/reference/eye_6001.pkl by the package has the digest of the work order; the three networks have the same bytes in the node table, the segment table and the layer file as the files of " + KIT + "/reference/net . Build each in a process of its own. And hold the reference itself, which nobody but the coordinator has looked at since one statement of its script was changed: each of the three reference networks loads, is taken by interchange.validate, and has no blind end and nothing on no way in its field proper by capillary_anatomy.without_a_way; say what you find.",
  "5. THE TESTS: does each new test hold what its name says, and can it fail? Try to break them: in a COPY of the package in your own folder (never in the working copy) change, one at a time, seven things (the share of the waviness of a tree node; the take-off left out; the rows of twigs sending their tips; widest_venous read as the parameter; the refusal of a small halo left out; the refusal of side trees with every row drawn left out; a tree place in a sleeve let through) and say for each whether a test of the repository sees it, by running the tests against your copy in a way that leaves the working copy as it is (say how you did it), or, where you cannot, by reading. A rule that no test sees is a finding.",
  "6. THE INVARIANTS OF A FIELD under the switch, by a script of your own on one field that the tests do not build (your choice of an eye among 11, 12 and 2001 to 2008 and of a place): a valid network; what capillary_anatomy.without_a_way finds; the same pieces from a halo of 2.0 mm; the field with its blood is the field without. Say what you found, also what is left standing. And for that field: how many seed candidates of the superficial bed have a gap above 0.5 mm under the switch (the take-off lowers what that bed is asked wherever trees are dense), and what the two halos save when the field is built with greatest_gap 0 under the switch: if they differ there and not under the default, the greatest gap is what holds the field under side trees, and your report says whether a test of the change would see it.",
  "7. DOORS, TYPE HINTS, STYLE: every refusal names its entry; type hints on every new function; docstrings and comments in the plain manner of the neighbouring code; nothing in any file about how the work was organised, about tools or about agents, and none of the words that the work order forbids.",
  "8. THE DOCUMENTS: every number that the change touched against the code and against a collection of the tests (pytest --collect-only -q on the three commands of CLAUDE.md is cheap); every sentence about side trees says no more than was done (one eye, one field, outside the package, nothing fitted, no panel; start values); what is not built is named; the changelog says the one change of an output with the switch off.",
  "9. RUN, each with its print in a file of your folder: /opt/vev/bin/black --check . and /opt/vev/bin/isort --check . in the working copy; pytest, as: " + PYTEST(REVIEW_OWN) + " , on the new test file or files alone, then on tests/test_documents.py, tests/test_packaging.py, tests/test_retina_bed_modules.py, tests/test_retina_bed_params.py, tests/test_retina_places.py, tests/test_retina_fields.py, tests/test_retina_drawn_table.py and tests/test_retina_capillaries.py. Say how many megabytes the process of the new test file took at its peak (the builder's print, or /usr/bin/time -v where it is there).",
  "10. WHAT THE BUILDER MARKED ITSELF. Its report has a part on where it thinks the work order is wrong or leaves something open, a part on what it is not sure of, and a part on slips of its own (changes of the working copy that were made with sed, by a script of its folder and by a run of black; test files that the work order does not name). Say of each mark whether you agree and what should be done, above all of these two: networks that are GIVEN to octa_dataset and were built with side trees are read without a word (does a README, a data dictionary or a document then say something of such a data set that is not true, and where should a refusal or a sentence stand?), and the docstring of interchange.py on the roles 2 and 3 (give the sentence that should stand there; the builder was not to change that module). And hold that the slips left nothing behind: git status and git diff name every changed file, and no file that was to be left as it is has changed.",
  "",
  "FINDINGS: each with the file and the line, what is wrong, how it would show, and the mend in words; each marked BLOCKING (the change must not be committed with it), SHOULD (to be mended before anything builds on this change) or NIT. Say plainly if you find nothing blocking.",
  "",
  "WHAT YOU DELIVER, in your own folder " + REVIEW_OWN + " : report.md, written as you go.",
  "",
  "RULES.",
  "- You change NOTHING in the working copy: no file, no git command but git status, git diff, git log and git show. Your scripts, copies and prints go into your own folder and nowhere else. Of the scratch space open nothing but the kit (read only), the builder's folder (read only), your own folder and, read only, " + GENERATOR + " and " + OLD_SRC + " . No folder named sealed; nothing of the cache of real data in the home directory but what the tests read by themselves.",
  "- Python as /opt/vev/bin/python with -B and PYTHONDONTWRITEBYTECODE=1; a script of your own is a file of your folder, never a program on a command line; never the bare word python3; install nothing, download nothing. Set none of the variables MKL_NUM_THREADS, NPY_DISABLE_CPU_FEATURES, OMP_NUM_THREADS, OPENBLAS_CORETYPE, OPENBLAS_NUM_THREADS. No __pycache__ may come to stand in the working copy: look before you end.",
  "- In scripts of your own grow no eye but those of the seeds 6001, 11, 12 and 2001 to 2008. The seeds 9000 to 9023 are kept for another purpose: never grow, draw or print anything of them, also not a trait.",
  "- The machine has four cores and 16 GB, a process may take 2 GB, and the disk has little room: one run of yours at a time; keep your folder under 400 MB. The coordinator runs the whole suite of tests on the working copy while you work: other pytest processes on the machine are not yours, leave them alone; the machine is shared, so the seconds of your runs are no measurements.",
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
    rules_held: { type: "string" },
    reference_networks: { type: "string" },
    broken_on_purpose: { type: "array", items: { type: "object", properties: { what: { type: "string" }, seen_by_a_test: { type: "string" } }, required: ["what", "seen_by_a_test"] } },
    the_field_of_my_own: { type: "string" },
    the_marks_of_the_builder: { type: "string" },
    runs: { type: "array", items: { type: "object", properties: { what: { type: "string" }, outcome: { type: "string" } }, required: ["what", "outcome"] } },
    parts_not_done: { type: "string" },
    refused_by_a_safeguard: { type: "string" },
  },
  required: ["report_file", "sha256_of_the_report", "in_one_paragraph", "findings", "anything_blocking", "rules_held", "reference_networks", "broken_on_purpose", "the_field_of_my_own", "the_marks_of_the_builder", "runs", "parts_not_done", "refused_by_a_safeguard"],
}

phase("Review")
const reviewer = await agent(REVIEW, { label: "reviewer of the build under the switch side_trees", phase: "Review", schema: REVIEW_SCHEMA })
return {
  key: "capillary_look_slice_b",
  stage: STAGE,
  lost: reviewer ? [] : ["reviewer"],
  builder: builder,
  reviewer: reviewer || null,
  folders: { builder: BUILD_OWN, reviewer: REVIEW_OWN },
}
