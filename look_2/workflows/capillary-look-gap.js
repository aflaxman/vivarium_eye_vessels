export const meta = {
  name: "capillary-look-gap",
  description: "One rule of the capillary beds gets a bound: the gap of a seed candidate is held at a greatest value, so that a field is the field of its eye and not of its box. One builder changes the working copy as the work order says and holds the change on the fields that showed the fault; then one reviewer who made none of it reads the whole change and tries to break it",
  phases: [
    { title: "Build", detail: "one builder: the parameter, the one line of the seeds, counts before a pin is touched, tests, the hold on the far fields, documents" },
    { title: "Review", detail: "one reviewer reads the whole change, holds that nothing changes without the bound and that the bound does what it is for, and switches it off in a copy" },
  ],
}

const NEEDED = ["kit", "found_folder", "pieces", "eye_6001", "own_root", "working_copy", "base_commit", "open_times", "builder_back_by", "reviewer_back_by"]
if (!args) { throw new Error("the call gives: " + NEEDED.join(", ")) }
for (const key of NEEDED) { if (args[key] === undefined || args[key] === null || args[key] === "") { throw new Error("the call does not give " + key) } }
const KIT = args.kit
const FOUND_FOLDER = args.found_folder
const PIECES = args.pieces
const EYE = args.eye_6001
const ROOT = args.own_root
const COPY = args.working_copy
const BUILD_OWN = ROOT + "/builder"
const REVIEW_OWN = ROOT + "/reviewer"

const HEAD = [
  "You work on a research package that simulates the vessels of the human retina. One of its parts builds the capillary beds of a square field of a grown eye. A field is meant to be a part of its eye: the same network whatever box it is built in, as long as the box holds it with room to spare. An investigator found a rule of the beds for which that does not hold, wherever a bed fades: the gap that a seed candidate keeps free has no upper bound. What is done about it is decided and written down in a work order: the gap gets a greatest value, a new parameter. This change is that, and nothing else.",
].join("\n")

const PYTEST = (own) => "cd " + COPY + " && PYTHONDONTWRITEBYTECODE=1 nice -n 15 /opt/vev/bin/python -B -m pytest -p no:cacheprovider --basetemp=" + own + "/basetemp_N FILES (a new N for every run; one run at a time; remove a basetemp folder of yours when its run is read: rm -r with its full path, after looking)"

const PLACES = "KIT in the work order is " + KIT + " ; FOUND is its folder FOUND; FOUND_FOLDER is " + FOUND_FOLDER + " (the investigator's own folder with its scripts, its prints and the pieces that its builds saved; read only); PIECES is " + PIECES + " (read only); EYE_6001 is the file " + EYE + " (read only)."

const SHARED_RULES = (own) => [
  "- Python as /opt/vev/bin/python with -B and PYTHONDONTWRITEBYTECODE=1 (it imports the working copy); never the bare word python3; install nothing, download nothing. A script of your own is a file of your folder, never a program on a command line. Set none of the variables MKL_NUM_THREADS, NPY_DISABLE_CPU_FEATURES, OMP_NUM_THREADS, OPENBLAS_CORETYPE, OPENBLAS_NUM_THREADS. No new __pycache__ may come to stand in the working copy: look before you end (old ones that git ignores stay as they are).",
  "- Of the scratch space open nothing but the kit (read only), the three places that the work order names (read only) and your own folder " + own + " . No folder named sealed. Of the cache of data in the home directory nothing but what the tests and the harness of the tests (tests/reference) read by themselves; a script of your own may ask that harness for the eyes of the reference, and reads no other file of the cache.",
  "- In scripts of your own grow no eye but those of the seeds 6001, 11, 12 and 2001 to 2008 (the tests grow what they grow; eye 6001 lies cached in the file named above). The seeds 9000 to 9023 are kept for another purpose: never grow, draw or print anything of them, also not a trait.",
  "- The machine has four cores and 16 GB, a process may take 2 GB, and the disk has little room: one run of yours at a time, each build of a field as a process of its own; keep your folder under 400 MB and remove the networks and pieces of a build when you have compared them (rm with full paths, after looking).",
  "- A time in your report is read from the clock (date -u), never guessed; a number stands in a print that the report names.",
  "- A reminder of the session may show you a list of tasks. It is not for you: take nothing from it.",
  "- If a built-in safeguard stops or refuses something, do not try another way round it; say what was refused.",
]

const BUILDER = [
  HEAD,
  "",
  "YOU ARE THE BUILDER. You change the working copy " + COPY + " (a git checkout on the branch claude/vivarium-simulation-modernize-ibx4a5; it is clean at your start, at commit " + args.base_commit + ", and nobody else changes it while you work). The instructions of the repository (its CLAUDE.md) are given to you: mind what they say of testing, of the modules of retina, of the capillary bed rules and of code style.",
  "",
  "READ FIRST, whole and in this order: " + KIT + "/README_gap.md (THE WORK ORDER: what was found, what is decided, the counts before a pin is touched, the tests, what is held once outside the tests, the documents); then the report that it names, whole; then of the working copy src/vivarium_eye_vessels/retina/beds.py from its head to the end of _unclashed, the record of the rules of a bed and its check, and the function that asks for the seeds before the first round; bed_params.py whole. " + PLACES,
  "",
  "THE ORDER OF THE WORK. After each stage the tests of the files that it touched pass, and your report says so with the print.",
  "1. THE COUNTS of the work order, before anything is changed: for every build that a test pins or holds to a reference, the seed candidates of each bed with a gap above 0.5 mm and the largest gap. Write them into your report as a table. They decide which pins stand and which are measured again.",
  "2. THE PARAMETER AND THE RULE: bed_params.PARAMS, the rules of a bed with their check, beds.seeds with its docstring, the one call; tests/reference/params.json; every table and count of the tests that a new parameter moves.",
  "3. THE TESTS of the work order: seeds by itself; the field far from the fovea of the eye of the tests, with the search that found it kept as a script and a print of your folder.",
  "4. HELD ONCE OUTSIDE THE TESTS, as the work order lists it, each with its print.",
  "5. THE DOCUMENTS of the work order, with every number that the change moves.",
  "6. RUN, each with its print caught in a file of your folder: /opt/vev/bin/black --check . and /opt/vev/bin/isort --check . in the working copy; then pytest, as: " + PYTEST(BUILD_OWN) + " , on every test file that you changed or added and on tests/test_documents.py, tests/test_packaging.py, tests/test_retina_bed_modules.py, tests/test_retina_bed_params.py, tests/test_retina_beds.py, tests/test_retina_wiring.py, tests/test_retina_fields.py, tests/test_retina_places.py, tests/test_retina_drawn_table.py, tests/test_retina_capillaries.py, tests/test_retina_capillaries_rules.py, tests/test_retina_capillaries_flow.py, tests/test_vasculature_component.py and the files tests/test_reference_*.py. Do not run the whole suite: the coordinator does that after you.",
  "",
  "WHERE THE WORK ORDER LEAVES YOU ROOM (the wording of a refusal, the form of a test, where a sentence stands in a document), decide as the neighbouring code would, and write each decision into your report with one line of why. Where you think that the work order is wrong, do NOT follow it silently and do not depart from it silently: write what you found, take the way that leaves every field as it was with the bound off, and mark it for the coordinator.",
  "",
  "WHAT YOU DELIVER, in " + BUILD_OWN + " : report.md, written as you go, with a line at its head that says how far you are: the table of the counts; what you changed, file by file; which pins stand and which were measured again, with how many pieces differ; the decisions that you made; the field of the eye of the tests that you found, with its count; what was held outside the tests, with the prints; the tests that you added (how many, by file) and the numbers of tests that the documents now give; what you ran, with its print and what passed, failed and was skipped; at your end the output of git status --short, of git diff --stat, and the SHA-256 of the output of git diff, with the time; what you are not sure of; what is not done.",
  "",
  "RULES.",
  "- You change files of the working copy with your file tools, and only what the work order names or what a test of the repository asks for. git is read only for you: git status, git diff, git log, git show; no add, commit, stash, checkout, reset, restore, clean or any other command that changes the repository or its index. Leave as they are: CODEOWNERS, everything under .github, update_readme.py, environment.sh, artifact_requirements.txt, LICENSE, .zenodo.json, setup.py, the module of the presets that carry a notice with its text file, and src/vivarium_eye_vessels/retina/side_trees.py with its tests.",
  "- Your notes, scripts, builds and prints go into " + BUILD_OWN + " and nowhere else.",
  ...SHARED_RULES(BUILD_OWN),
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
    counts_before_a_pin: { type: "string" },
    pins_that_stand: { type: "string" },
    pins_measured_again: { type: "string" },
    the_far_field_of_the_eye_of_the_tests: { type: "string" },
    held_outside_the_tests: { type: "array", items: { type: "object", properties: { what: { type: "string" }, outcome: { type: "string" }, print: { type: "string" } }, required: ["what", "outcome", "print"] } },
    decisions_of_mine: { type: "array", items: { type: "object", properties: { what: { type: "string" }, why: { type: "string" } }, required: ["what", "why"] } },
    tests_added: { type: "integer" },
    numbers_of_tests_now: { type: "string" },
    runs: { type: "array", items: { type: "object", properties: { what: { type: "string" }, outcome: { type: "string" }, print: { type: "string" } }, required: ["what", "outcome", "print"] } },
    sha256_of_git_diff_at_my_end: { type: "string" },
    where_the_work_order_is_wrong: { type: "string" },
    not_sure_of: { type: "string" },
    not_done: { type: "string" },
    refused_by_a_safeguard: { type: "string" },
  },
  required: ["report_file", "sha256_of_the_report", "in_one_paragraph", "files_changed", "counts_before_a_pin", "pins_that_stand", "pins_measured_again", "the_far_field_of_the_eye_of_the_tests", "held_outside_the_tests", "decisions_of_mine", "tests_added", "numbers_of_tests_now", "runs", "sha256_of_git_diff_at_my_end", "where_the_work_order_is_wrong", "not_sure_of", "not_done", "refused_by_a_safeguard"],
}

phase("Build")
const builder = await agent(BUILDER, { label: "builder of the greatest gap of a seed candidate", phase: "Build", schema: BUILDER_SCHEMA })
if (!builder) {
  return { key: "capillary_look_gap", lost: ["builder"], builder: null, reviewer: null, folders: { builder: BUILD_OWN, reviewer: REVIEW_OWN } }
}

const REVIEW = [
  "You are a reviewer: exact, adversarial, and with no stake in the answer.",
  "",
  HEAD,
  "",
  "A builder has made that change in the working copy " + COPY + " (a git checkout; it was clean at commit " + args.base_commit + " before; the instructions of the repository, CLAUDE.md, are given to you). Its notes are the file report.md of its folder " + BUILD_OWN + " . You made none of it. The change will be committed and pushed to a public repository if it stands: you try to find what is wrong with it. Take no sentence of the builder's report on trust: where it says that something holds, hold it yourself or say that you did not.",
  "",
  "READ FIRST, whole: " + KIT + "/README_gap.md (the work order that the builder had) and the report that it names; then git status and git diff of the working copy (read only; note the SHA-256 of the output of git diff at your start and at your end, and stop and say so if the two differ), every changed line of src, the changed parts of the tests and of the documents, and the builder's report. " + PLACES,
  "",
  "WHAT TO HOLD.",
  "1. WITH THE BOUND OFF NOTHING IS BUILT DIFFERENTLY. Read every changed line of src for a way in which a build with greatest_gap 0 could differ from the package as it was (the order of an operation on the gap, a number that enters growth with another arithmetic, a default). Then, with a script of your own and the eye of EYE_6001: the far field (3 mm at (-4.24, 4.24)) with greatest_gap 0 at the halos 2.0 and 2.5 mm saves the pieces of PIECES/today_far_h20.npz and today_far_h25.npz, 0 and 0 to lumen and strand, by the comparison of FOUND_FOLDER/scripts/my_compare.py (read it before you use it). The reference tests pass, and tests/reference/params.json has the name with 0.",
  "2. THE BOUND DOES WHAT IT IS FOR. Under the default that field saves one network at the halos 1.5, 2.0, 2.5 and 3.0 mm, and so does one other field of your own choice among those that the report shows to differ today (its section 4). Then one field that nobody has built: choose a place of eye 6001 where the report predicts a difference between the default halo and a wider one (its map of the 138 fields), build it at both halos with greatest_gap 0 and under the default, and say what you find. A pair of halos that still differs under the default is a finding: say how many pieces, in which beds and where, and whether a seed candidate decides it (the growth of a bed, the ways of a grown bed, the removal of dead branches and the bed of the nerve fibre layer have reaches of their own, which are measured and not proven).",
  "3. WHO READS THE NAME: beds.seeds alone holds a gap at it; bed_params has it after hard; the rules of a bed check it; no other module reads it; _unclashed and the second wave are unchanged. The radius that _unclashed asks of its KD tree: say what it is with the bound and without.",
  "4. THE PINS. For every pinned value of a test that git diff shows as changed: is it a pin of a build in which the bound acts (the builder's table of counts; make the count again for two of them with a script of your own)? A pin that moved where no gap is above 0.5 mm is BLOCKING. A build that is held to the prototype and was given greatest_gap 0: is it one that is held to the prototype?",
  "5. THE TESTS CAN FAIL. In a COPY of the package in your own folder (never in the working copy) make the bound do nothing (the gap is not held), and run the new tests against the copy in a way that leaves the working copy as it is (say how): the tests of seeds and the test of the field far from the fovea must fail there. Then make the bound act in the second wave as well, and say whether a test sees it. A rule that no test sees is a finding.",
  "6. THE DOORS: greatest_gap below 0, not finite, text, a truth value, a numpy number, in beds.seeds, in the rules of a bed and in bed_params.parameters; each refusal names its entry.",
  "7. THE DOCUMENTS: every number that the change touched against the code and against a collection of the tests (pytest --collect-only -q on the three commands of CLAUDE.md is cheap); every sentence about the bound says no more than was done (what was counted is one eye, outside the package; what was built and what was counted on candidates alone are told apart; what stays measured and not proven is said); the changelog says the change of an output and how the fields of before are made; nothing in any changed file about how the work was organised, about a review, about tools or about who found what, and none of the words that the work order forbids.",
  "8. RUN, each with its print in a file of your folder: /opt/vev/bin/black --check . and /opt/vev/bin/isort --check . in the working copy; pytest, as: " + PYTEST(REVIEW_OWN) + " , on the test files that the change added or changed, then on tests/test_documents.py, tests/test_retina_bed_params.py, tests/test_retina_beds.py and tests/test_retina_capillaries_rules.py.",
  "",
  "FINDINGS: each with the file and the line, what is wrong, how it would show, and the mend in words; each marked BLOCKING (the change must not be committed with it), SHOULD (to be mended before anything builds on this change) or NIT. Say plainly if you find nothing blocking.",
  "",
  "WHAT YOU DELIVER, in your own folder " + REVIEW_OWN + " : report.md, written as you go.",
  "",
  "RULES.",
  "- You change NOTHING in the working copy: no file, no git command but git status, git diff, git log and git show. Your scripts, copies, builds and prints go into your own folder and nowhere else. The builder's folder " + BUILD_OWN + " is open to you, read only.",
  ...SHARED_RULES(REVIEW_OWN),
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
    sha256_of_git_diff_at_my_start: { type: "string" },
    sha256_of_git_diff_at_my_end: { type: "string" },
    with_the_bound_off: { type: "string" },
    under_the_default: { type: "string" },
    the_field_of_my_own: { type: "string" },
    the_pins: { type: "string" },
    broken_on_purpose: { type: "array", items: { type: "object", properties: { what: { type: "string" }, seen_by_a_test: { type: "string" } }, required: ["what", "seen_by_a_test"] } },
    runs: { type: "array", items: { type: "object", properties: { what: { type: "string" }, outcome: { type: "string" } }, required: ["what", "outcome"] } },
    parts_not_done: { type: "string" },
    refused_by_a_safeguard: { type: "string" },
  },
  required: ["report_file", "sha256_of_the_report", "in_one_paragraph", "findings", "anything_blocking", "sha256_of_git_diff_at_my_start", "sha256_of_git_diff_at_my_end", "with_the_bound_off", "under_the_default", "the_field_of_my_own", "the_pins", "broken_on_purpose", "runs", "parts_not_done", "refused_by_a_safeguard"],
}

phase("Review")
const reviewer = await agent(REVIEW, { label: "reviewer of the greatest gap of a seed candidate", phase: "Review", schema: REVIEW_SCHEMA })
return {
  key: "capillary_look_gap",
  lost: reviewer ? [] : ["reviewer"],
  builder: builder,
  reviewer: reviewer || null,
  folders: { builder: BUILD_OWN, reviewer: REVIEW_OWN },
}
