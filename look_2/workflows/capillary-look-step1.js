export const meta = {
  name: "capillary-look-step1",
  description: "Step 1 of the new pattern of the fine vessels: one worker makes the generator of side trees final outside the package; then, side by side, one worker builds the whole mixture outside the package as the reference of the build, with the pictures for the owner, and a builder puts the generator into the working copy with its tests; then a checker of the mixture and a reviewer of the package change, who made neither",
  phases: [
    { title: "Generator", detail: "the module as the package will have it, and the forest of eye 6001" },
    { title: "Build", detail: "side by side: the mixture outside the package; the generator into the working copy" },
    { title: "Check", detail: "side by side: a checker of the mixture; a reviewer of the package change" },
  ],
}

const NEEDED = ["kit", "kit0", "step0", "own_root", "package_src", "working_copy", "open_times", "generator_back_by", "mixture_back_by", "builder_back_by", "check_back_by"]
if (!args) { throw new Error("the call gives: " + NEEDED.join(", ")) }
for (const key of NEEDED) { if (args[key] === undefined || args[key] === null || args[key] === "") { throw new Error("the call does not give " + key) } }
const KIT = args.kit
const KIT0 = args.kit0
const STEP0 = args.step0
const ROOT = args.own_root
const SRC = args.package_src
const COPY = args.working_copy
const GEN_OWN = ROOT + "/generator"
const MIX_OWN = ROOT + "/mixture"
const BUILD_OWN = ROOT + "/package_builder"
const MIXCHECK_OWN = ROOT + "/mixture_checker"
const REVIEW_OWN = ROOT + "/package_reviewer"

const HEAD = [
  "You work on a research package that simulates the vessels of the human retina and what an OCT angiography device shows of them. Its owner judged the pictures: the wide vessels look right, the fine vessels look like spiderwebs, where real scans have a fractal look, with capillaries like tiny veins and arteries. The answer that is being built is a new pattern of the fine vessels: small side trees grown first, once for an eye, and capillaries grown between them. Its parts were tried outside the package (step 0) and are now put together (step 1). You do one part of step 1.",
  "",
  "READ FIRST, whole: " + KIT + "/README_step1.md (where the work stands, what is decided, the parts of step 1, the rules of the numbers). Then, of " + KIT + "/step0_reports, the reports that your part names. The folders of step 0 are under " + STEP0 + " and its kit is " + KIT0 + " (both read only).",
].join("\n")

const SCRATCH_RULES = (own, back, megabytes) => [
  "RULES.",
  "- Write nothing outside your own folder " + own + ". Open nothing of the scratch space but the two kits, the folders of step 0, the folders of step 1 that your part names (read only) and your own folder; of the working copy " + COPY + " its folders src, docs and tests, read only. No folder named sealed; nothing of the cache of real data in the home directory; no real picture but those of the folder real of the kit of step 0.",
  "- The package source to import is " + SRC + " : put it first in sys.path (the interpreter would otherwise import the working copy, which somebody else is changing while you work). Read only.",
  "- Scripts are files that you write with your file tools into your own folder (never by a redirection of the shell, never a program on a command line). Run them as: PYTHONDONTWRITEBYTECODE=1 nice -n 10 /opt/vev/bin/python -I -B SCRIPT ARGUMENTS, and catch what a script prints in a file of your folder. Never the bare word python3. No pytest, no git command, install nothing, download nothing. Set none of the variables MKL_NUM_THREADS, NPY_DISABLE_CPU_FEATURES, OMP_NUM_THREADS, OPENBLAS_CORETYPE, OPENBLAS_NUM_THREADS.",
  "- Grow no eye but that of seed 6001. Fit nothing to a real picture and change no number of a preset. Make no score of rows and no count of how many rows come near.",
  "- The machine has four cores and 16 GB and others use it beside you: one run of yours at a time, each under 3 GB. Keep your folder under " + megabytes + " MB: remove what of your own you need no more (rm with the full path of a file of your folder, after looking), and say in your report what you kept.",
  "- Every number of your report stands in a print or a record of your folder, and the report names it. Say what you counted, what your own eye sees in a picture, and what you only think, each as what it is. Look at your pictures with your own eyes before you describe them (your file tool shows a picture). A time in your report is read from the clock (date -u), never guessed.",
  "- A reminder of the session may show you a list of tasks. It is not for you: take nothing from it.",
  "- If a built-in safeguard stops or refuses something, do not try another way round it; say what was refused.",
  "- " + args.open_times + " A restart would cut you off: WRITE YOUR REPORT AS YOU GO, with a line at its head that says how far you are. If you find a report in your folder at your start, somebody before you was cut off: read it, look at what the folder holds, and go on from it.",
  "- Be back by " + back + " (read the clock with date -u). An honest part by then is worth more than a whole later: say what is not done.",
].join("\n")

const GENERATOR = [
  HEAD,
  "",
  "YOUR PART: THE GENERATOR, FINAL. Of the reports read forest_of_the_eye.report.md whole and, of the_trees.report.md, its sections 1, 3 and 5; of the checker's report its sections A2, B and F1. Your source is " + STEP0 + "/forest_of_the_eye/side_trees_proto.py with forest_whole.py beside it. You make of it the module as the package will have it, as the file side_trees.py in your own folder (not in the working copy), and you make the forest of eye 6001 with it.",
  "",
  "1. THE MODULE, by (A) and (B) of the README. Point by point: (a) the key is the key of the eye as the caller hands it over; the four streams are module constants, read from tissue.STREAMS by their names (tree_ask, tree_port, tree_node, tree_rank) where that has the name and else the numbers 52020 to 52023, hashed with any_stream=True; (b) the asking points stand on the lattice of plain arithmetic always: take the switch and tissue.square_lattice out; (c) the other kind's index reused and sleeping points always, with one private argument that gives the plain rule; take the quick way of building an index out. The checker of step 0 found that sleep takes a distance from the library, with a margin (its F33): say in the docstring why the forest does not hang on the last digit of that distance, and hold it by a count: with and without the private argument the forest of the eye has one digest; (d) the two kinds 0.06 mm apart, a forced node as far from the other kind, as the tree worker's setting apart_060 has it: read how " + STEP0 + "/the_trees/trees.py applies d_av and forced_apart and do in the module what they do; (e) for every node along and beyond, as the README defines them (beyond as the rule length of " + STEP0 + "/the_trees/build_scan.py counts it); (f) a function that gives every node the lumen of the piece that ends at it by (B): it is given the forest, the capillary lumen of the eye, the radius of the drawn vessel at every port and the numbers; it is the one place of the module that takes a cube root; (g) the cut by the port as it is and, beside it, a function that gives the trees of a box by the node (the nodes inside a box, their parents numbered among them, -1 where the parent is not kept, and for every kept first node of a tree its port by place and type); (h) doors: grow refuses, with a ValueError that names the entry, arrays of other lengths than they must have, a place that is not finite, a radius that is not above 0, a vessel type that is neither 1 nor 2, a piece that names a node which is not there, two drawn nodes of one kind at one place, a box that is not four finite numbers with x0 <= x1 and y0 <= y1, and a number of the rule with which no forest can be grown; (i) the numbers of the rule as one frozen record with the defaults of the decision; (j) type hints on every function; a docstring for the module and for every public function, in plain words that say what the thing is and nothing about how the work was organised, about tools or about agents; comments only where an operation is hard to follow; the file formatted as the repository is: /opt/vev/bin/black --line-length 94 FILE and /opt/vev/bin/isort --profile black --line-length 94 FILE, on your own file only; (k) it imports numpy, scipy.spatial.cKDTree, dataclasses, typing and tissue, and nothing else.",
  "2. THE FOREST OF EYE 6001. A script of your own (start from forest_whole.py) grows the eye, makes the plan (wiring.eye_plan with stems 1), takes fields.drawn of the box about the fine mesh and the mask of the forest worker, and makes sends from the pathways of the plan: no tree leaves a drawn node whose twig belongs to a terminal with a pathway whose kind does not hold S (read section 2 of " + KIT0 + "/designs/in_the_build.design.md for the exclusion and wiring.py of the package for twig and pathways). It grows the forest, computes the lumens (the capillary lumen of the eye is what the scripts of the kit print as 7.115 um for this eye: find where they take it) and saves everything in one file forest_6001.npz: the arrays of the forest with along, beyond and lumen, the ports, and the numbers of the rule. The same once more for the other rule for what a network draws (stems 0): forest_6001_stems_0.npz.",
  "3. COUNTED, each in a print: nodes, trees, rounds, points still asking; the digest (SHA-256 of places, parents, kinds and names, as forest_whole.py makes it) from two processes and from a third with the drawn pieces in another order; with and without the private argument; crossings in the plane (a tree piece with a tree piece of its kind and of the other kind, a tree piece with a drawn piece of its kind and of the other kind: none is asked); the candidates refused for a crossing and those barred by sends; the farthest that a tree node lies from its port; the least distance from an arterial to a venous tree node; in the field of 3 mm at the fovea the trees per mm2 and the mm of tree per mm2 by kind; the lumens by kind at 5, 25, 50, 75 and 95 % and the widest, and the mm per mm2 of tree that is 15 um and wider; seconds and the peak of the process.",
  "",
  "WHAT YOU DELIVER, in " + GEN_OWN + " : report.md (in one paragraph first, with the digest of the forest of the eye; then what you changed in the module, point by point, with its lines; the counts with their prints; the interface of the module in a few lines; what you do not know), side_trees.py, your scripts and prints, the two forest files.",
  "",
  SCRATCH_RULES(GEN_OWN, args.generator_back_by, "150"),
].join("\n")

const GEN_SCHEMA = {
  type: "object",
  properties: {
    report_file: { type: "string" },
    sha256_of_the_report: { type: "string" },
    module_file: { type: "string" },
    sha256_of_the_module: { type: "string" },
    forest_file: { type: "string" },
    digest_of_the_forest_of_the_eye: { type: "string" },
    in_one_paragraph: { type: "string" },
    main_claims: { type: "array", items: { type: "object", properties: { claim: { type: "string" }, where_it_stands: { type: "string" } }, required: ["claim", "where_it_stands"] } },
    not_done: { type: "string" },
    megabytes_kept: { type: "string" },
    refused_by_a_safeguard: { type: "string" },
  },
  required: ["report_file", "sha256_of_the_report", "module_file", "sha256_of_the_module", "forest_file", "digest_of_the_forest_of_the_eye", "in_one_paragraph", "main_claims", "not_done", "megabytes_kept", "refused_by_a_safeguard"],
}

phase("Generator")
const generator = await agent(GENERATOR, { label: "worker: the generator of side trees, final", phase: "Generator", schema: GEN_SCHEMA })
if (!generator) {
  return { key: "capillary_look_step1", lost: ["generator"], generator: null }
}
log("the generator is back: " + generator.module_file + " ; digest of the forest " + generator.digest_of_the_forest_of_the_eye)

const MIXTURE = [
  HEAD,
  "",
  "YOUR PART: THE MIXTURE, THE REFERENCE OF THE BUILD. Of the reports read between_the_trees.report.md and forest_of_the_eye.report.md whole, of the_trees.report.md its sections 3 and 5, and of the checker's report its sections F and G. Then read " + GEN_OWN + "/report.md whole: another worker has made the generator final (" + GEN_OWN + "/side_trees.py) and the forest of eye 6001 with it (" + GEN_OWN + "/forest_6001.npz and forest_6001_stems_0.npz, with the lumens of the trees). You read that folder and do not write to it. Nobody has built the decided choices together: you do, outside the package, and what you build is the reference against which the package will be held piece for piece.",
  "",
  "YOUR START: " + STEP0 + "/between_the_trees/scripts/between.py (the levers of the bed), " + STEP0 + "/forest_of_the_eye/bed_between_forest.py (the trees taken from a forest file; a centre, a side and a halo as arguments; the saved pieces of a build for a comparison) with compare_saved.py, and for counts the scripts of the checker of step 0 (" + STEP0 + "/checker: check_networks.py, my_counts.py, none_counted.py, run_ways.py, compare_pieces.py). Copy what you need into your folder and change your copies.",
  "",
  "1. ONE BUILD SCRIPT, mixture.py, that builds a field under the pattern as (C), (D) and (E) of the README say, with the forest of the generator's folder (its lumens as they are saved; side_trees.py loaded by its path). Arguments: the centre, the side and the halo of the field; the rule for what a network draws (stems, with the forest of that rule); the trees of a box (by the port, or by the node); the tips of the sides of the trees (none by default); the life of a tip of bed 1; seeds and second wave of bed 1; rpc_more; where to save. Everything else is the package as it is, by its private steps, as between.py uses them. The take-off is plain arithmetic as (D) says, from all pieces of the forest near the box and not from the kept trees alone. By the node, a part of a tree without its foot has the depth of the sheet, and a node nearer to its port along the tree than the blend finds that port among the drawn nodes of the box (hold that with an assertion and say if it ever fails). WRITE RULES.md: the rules and the numbers of the pattern as your script applies them, in the order of the build, each with the line of the script that has it; a builder will carry them into the package from that list, so leave no rule out and name every number.",
  "2. THE DEFAULT (no tips from the sides, the life of today, the bed of the nerve fibre layer as today), the field of 3 mm at the fovea, by both ways of (C). For each: interchange.validate; capillary_anatomy.without_a_way; mm per mm2 by role and bed in the field proper; the lumens of the trees in the network; what the removal took and what it left standing, in the built box and in what is saved; bare terminals found, tied and left; the critic's three counts of the ways from arteriole to venule; crossings in the plane (a capillary with a tree piece, a tree piece with a drawn piece, a tree piece with a tree piece); lumens through lumens by the package's own measure, by class, beside the network of today (none_counted.py of the checker of step 0 has the calls); closed loops per mm2; the mm per mm2 of trees of 15 um and more. Made twice in two processes: the same bytes in all four files.",
  "3. DOES A FIELD READ ITS BOX? For both ways of (C): the field of 3 mm at the fovea with halos of 1.0, 1.5 and 2.0 mm; the fields of 3 mm at (-4.24, 4.24) and on the nerve head at (4.38, 0.52) with halos of 1.5 and 2.0 mm; the field of 1.5 mm at (0.6137, -0.4051) against the field at the fovea, where both save; the field at the fovea with every row drawn (stems 0) at 1.5 and 2.0 mm; and the state without a net in the plane (life 0,0, no seeds, no second wave) at the fovea at 1.5 and 2.0 mm. Pieces are compared by the places of their two ends in space, role, label and kind, and then by lumen and strand as well. Count what differs and how far inside the edge of what is saved it lies. THEN SAY WHICH WAY OF (C) YOU WOULD TAKE, and why: by these counts, and by what the removal does with parts of trees that stand without a foot.",
  "4. THE PICTURES FOR THE OWNER, by the way of (C) that you take. Six networks of the field at the fovea: the net of the default; a middle (life 2,6); no net in the plane (life 0,0, no seeds, no second wave); each with the bed of the nerve fibre layer and without it (rpc_more 0: say whether the generator of that bed takes the number). Each is scanned under both cuts (" + KIT0 + "/scripts/render_rules.py as it lies: three scans, the rows of the superficial and of the deep picture), and the drawn vessels with the trees alone are scanned once (as build_scan.py of the tree worker scans a part). Sheets beside the two real pictures of " + KIT0 + "/real, whole and as the square of 1 mm at (left 185, upper 150) of the picture of 300 pixels enlarged four times (scripts/tile.py and scripts/sheet.py of that kit): one sheet with the three amounts of net under the cut segmented without the bed of the nerve fibre layer, one with that bed, the same two under as_stands, one of the trees alone, and one that shows the network of today, the default and the state without a net side by side with the two real crops. A drawing of the centre lines of the default (1 mm at 2.5 um a pixel; draw_lines.py of the worker between the trees). Say what your own eye sees, tile by tile, and give the rows that move towards the real medians and those that move away, row by row and without a score.",
  "5. KEEP FOR THE BUILDER: the four files of the default network at the fovea (by the way that you take), of the field of 1.5 mm, and of the state without a net, each with the SHA-256 of its four files in a print; the grown eye as a pickle. The networks of everything else may go once they are counted and scanned.",
  "",
  "First things first: points 1 to 3 are the reference and come before the pictures; if time runs short, say which builds of point 3 are not made.",
  "",
  "WHAT YOU DELIVER, in " + MIX_OWN + " : report.md (in one paragraph first; the default counted, by both ways; the table of point 3 and your choice between the two ways; the pictures and what your eye sees; the rows; what you do not know), RULES.md, mixture.py and your other scripts, prints, sheets, the kept networks.",
  "",
  SCRATCH_RULES(MIX_OWN, args.mixture_back_by, "350"),
].join("\n")

const BUILDER = [
  HEAD,
  "",
  "YOUR PART: THE GENERATOR INTO THE PACKAGE. You change the working copy " + COPY + " (a git checkout on the branch claude/vivarium-simulation-modernize-ibx4a5; it is clean at your start, and nobody else changes it while you work). The change: the generator of side trees becomes a module of the package, with its tests. NO BUILD OF THE PACKAGE READS IT YET: nothing that the package makes today may change, and no parameter of the beds is added. Read " + GEN_OWN + "/report.md whole and " + GEN_OWN + "/side_trees.py: another worker has made the module final outside the package and grown the forest of eye 6001 with it. The instructions of the repository (its CLAUDE.md) are given to you: mind what they say of testing, of the modules of retina, of the capillary bed rules, of packaging and of code style.",
  "",
  "WHAT TO DO.",
  "1. src/vivarium_eye_vessels/retina/side_trees.py: the module of the generator's folder as it is, with these changes only: the four streams are read from tissue.STREAMS by their names and no hash is asked with any_stream; and whatever the style of the repository asks (black and isort as the repository sets them). The forest of eye 6001 that the module of the package grows has the digest that the generator's report gives: hold that with a script of your own in your own folder (the script of the generator's folder shows how the forest of the eye is made), after your last change of the module.",
  "2. src/vivarium_eye_vessels/retina/tissue.py: four names more in STREAMS (tree_ask 52020, tree_port 52021, tree_node 52022, tree_rank 52023), with what its docstring and its tests say of the streams. No hash of a name that was there before may change (the tests of tissue pin them).",
  "3. tests/test_retina_bed_modules.py: side_trees stands between beds and wiring in the order of the modules, imports tissue alone of the package and makes no random generator.",
  "4. tests/test_retina_side_trees.py, new, on tissue that the test makes up (drawn vessels by hand; no eye is grown where a small case shows the thing): the same forest from the drawn pieces handed over in another order; the same digest from a process of its own; no crossing of a tree piece with a tree piece or with a drawn piece; a candidate whose forced step crosses a drawn piece is refused (a case by hand); the two kinds keep their distance; the private argument for the plain rule gives the same forest; along and beyond on a small tree by hand; orders on trees by hand; the lumens by hand (the bounds lo and hi, the bound at the port, the whole lumen at the end of a drawn vessel, never wider than the piece before); the cut by the port and the trees of a box by the node on a forest by hand; every door, each refusal by the name in its message; the syntax tree of the module (the names of numpy that it uses as an exact set, no power operator, no matrix product, no hypot, no sine, no cosine, and of the package tissue alone); and one small forest held as it is, by its digest and its counts, with a comment that says what is measured again when the rule is meant to change. Read tests/conftest.py first: if the eye that it keeps for the session lets you grow the forest of a grown eye once at little cost in memory, hold on it that the forest stands on the fine mesh, crosses nothing and is the same from a process of its own; if that would raise what the tests hold, leave it and say so. Type hints on every function of the test file; the file passes when it is run alone and in a run of all tests.",
  "5. The documents: CLAUDE.md (the modules of retina and their order, what it says of STREAMS, a paragraph for side_trees.py in the style of its neighbours, the numbers of tests in the three commands and wherever else the file gives them: tests/test_documents.py holds them; where a sentence gives megabytes or minutes of a run that was made with the old number of tests, keep it true: say of which number of tests the run was), docs/model.md (a short part in section 12 that says what the module is and that no build reads it yet), the changelog (its unreleased part), and README.rst only if a test holds a number there. The documents describe the package as it is after your change: nothing about how the work was organised, about tools or about agents, and nothing about a decision that is not built.",
  "6. RUN, each with its print caught in a file of your folder: /opt/vev/bin/black --check . and /opt/vev/bin/isort --check . in the working copy; then pytest on tests/test_retina_side_trees.py, tests/test_retina_tissue.py, tests/test_retina_bed_modules.py, tests/test_documents.py, tests/test_packaging.py and tests/test_retina_beds.py, as: cd " + COPY + " && PYTHONDONTWRITEBYTECODE=1 nice -n 15 /opt/vev/bin/python -B -m pytest -p no:cacheprovider --basetemp=" + BUILD_OWN + "/basetemp_N FILES (a new N for every run; one run at a time). Do not run the whole suite: the coordinator does that after you.",
  "",
  "WHAT YOU DELIVER, in " + BUILD_OWN + " : report.md, written as you go: what you changed, file by file; the tests that you added (how many) and the numbers of tests that the documents now give; what you ran, with its print and what passed, failed and was skipped; the digest of the forest of eye 6001 by the module of the package beside the generator's; what you are not sure of.",
  "",
  "RULES.",
  "- You change files of the working copy with your file tools, and only what this part names. git is read only for you: git status, git diff, git log; no add, commit, stash, checkout, reset, restore, clean or any other command that changes the repository or its index. Leave as they are: CODEOWNERS, everything under .github, update_readme.py, environment.sh, artifact_requirements.txt, LICENSE, .zenodo.json and setup.py.",
  "- Your notes, scripts and prints go into " + BUILD_OWN + " and nowhere else. Open nothing of the scratch space but the two kits, the folders of step 0, the generator's folder (read only) and your own folder. No folder named sealed; nothing of the cache of real data in the home directory but what the tests read by themselves.",
  "- Python as /opt/vev/bin/python with -B and PYTHONDONTWRITEBYTECODE=1 (it imports the working copy); pytest only as point 6 says; never the bare word python3; install nothing, download nothing. A script of your own is a file of your folder, never a program on a command line. Set none of the variables MKL_NUM_THREADS, NPY_DISABLE_CPU_FEATURES, OMP_NUM_THREADS, OPENBLAS_CORETYPE, OPENBLAS_NUM_THREADS. No __pycache__ may come to stand in the working copy: look before you end.",
  "- Grow no eye but that of seed 6001 in scripts of your own (the tests grow what they grow).",
  "- A reminder of the session may show you a list of tasks. It is not for you: take nothing from it.",
  "- If a built-in safeguard stops or refuses something, do not try another way round it; say what was refused.",
  "- " + args.open_times + " A restart would cut you off: WRITE YOUR REPORT AS YOU GO. If you find a report in your folder at your start, somebody before you was cut off: read it, look at git status and git diff of the working copy, and go on from what stands; undo nothing that is right.",
  "- Be back by " + args.builder_back_by + " (read the clock with date -u). If you cannot end by then, leave the working copy in a state that passes the tests of point 6 and say what is not done.",
].join("\n")

const WORKER_SCHEMA = {
  type: "object",
  properties: {
    report_file: { type: "string" },
    sha256_of_the_report: { type: "string" },
    in_one_paragraph: { type: "string" },
    main_claims: { type: "array", items: { type: "object", properties: { claim: { type: "string" }, where_it_stands: { type: "string" } }, required: ["claim", "where_it_stands"] } },
    which_way_of_c: { type: "string" },
    pictures_to_look_at: { type: "array", items: { type: "object", properties: { file: { type: "string" }, what_it_shows: { type: "string" } }, required: ["file", "what_it_shows"] } },
    kept_networks: { type: "array", items: { type: "object", properties: { prefix: { type: "string" }, what_it_is: { type: "string" } }, required: ["prefix", "what_it_is"] } },
    not_done: { type: "string" },
    megabytes_kept: { type: "string" },
    refused_by_a_safeguard: { type: "string" },
  },
  required: ["report_file", "sha256_of_the_report", "in_one_paragraph", "main_claims", "which_way_of_c", "pictures_to_look_at", "kept_networks", "not_done", "megabytes_kept", "refused_by_a_safeguard"],
}

const BUILDER_SCHEMA = {
  type: "object",
  properties: {
    report_file: { type: "string" },
    sha256_of_the_report: { type: "string" },
    in_one_paragraph: { type: "string" },
    files_changed: { type: "array", items: { type: "string" } },
    tests_added: { type: "integer" },
    numbers_of_tests_now: { type: "string" },
    runs: { type: "array", items: { type: "object", properties: { what: { type: "string" }, outcome: { type: "string" }, print: { type: "string" } }, required: ["what", "outcome", "print"] } },
    digest_of_the_forest_by_the_package: { type: "string" },
    not_sure_of: { type: "string" },
    not_done: { type: "string" },
    refused_by_a_safeguard: { type: "string" },
  },
  required: ["report_file", "sha256_of_the_report", "in_one_paragraph", "files_changed", "tests_added", "numbers_of_tests_now", "runs", "digest_of_the_forest_by_the_package", "not_sure_of", "not_done", "refused_by_a_safeguard"],
}

phase("Build")
const built = await parallel([
  () => agent(MIXTURE, { label: "worker: the mixture, the reference of the build", phase: "Build", schema: WORKER_SCHEMA }),
  () => agent(BUILDER, { label: "builder: the generator into the working copy", phase: "Build", schema: BUILDER_SCHEMA }),
])
const mixture = built[0] || null
const builder = built[1] || null
const lost = []
if (!mixture) { lost.push("mixture") }
if (!builder) { lost.push("package_builder") }
log("back of the build: " + (mixture ? "the mixture" : "the mixture LOST") + "; " + (builder ? "the builder" : "the builder LOST"))

const MIXCHECK = [
  "You are a checker: exact, adversarial, and with no stake in the answer. A research package that simulates the vessels of the human retina is given a new pattern of its fine vessels: small side trees grown first, once for an eye, and capillaries between them. A worker has built the whole pattern outside the package, on one simulated eye, as the reference against which the package will be held piece for piece, and has made the pictures that the owner of the package will be shown (" + MIX_OWN + ": report.md, RULES.md, mixture.py, prints, networks, sheets). It stands on a generator and a forest that another worker made (" + GEN_OWN + "). You made none of it. A builder will carry the rules into the package from RULES.md, and the owner will judge the pictures: you try to REFUTE the main claims of the report. A claim that you cannot find in a print, a record or a file with your own eyes is NOT HELD, whatever the report says.",
  "",
  "READ FIRST: " + KIT + "/README_step1.md, whole (what is decided: the report is held against it). Then " + MIX_OWN + "/report.md and RULES.md, whole, and " + GEN_OWN + "/report.md.",
  "",
  "HOW.",
  "1. THE RULES. Hold RULES.md against mixture.py line by line, and both against (A) to (E) of the README: a rule of the README that the script does not apply, a rule of the script that RULES.md leaves out, a number that differs. This list is what a builder builds from: a gap here is the gravest finding.",
  "2. THE REFERENCE. Make the default network at the fovea again with the worker's script as it lies, into your own folder: the same bytes as the kept files. For every kept network: interchange.validate and capillary_anatomy.without_a_way by a script of your own, and the mm per mm2 by role and bed in the field proper.",
  "3. DOES A FIELD READ ITS BOX. Hold the table of the report against its prints; make one of its comparisons again yourself; then TRY TO BREAK the claim with one pair of fields of your own choosing that the worker did not build (another centre, another side), by the way of (C) that the worker takes. Compare pieces by the places of their two ends in space, role, label, kind, lumen and strand, with a script of your own.",
  "4. THE CHOICE between the two ways of (C): what it rests on, what speaks against it in the worker's own counts, and what was not counted.",
  "5. THE PICTURES. Look at every sheet that the report names for the owner with your own eyes, beside the two real pictures of " + KIT0 + "/real: is each tile of the network and of the cut that its label says (hold four tiles against a rendering of your own or against their source, with scripts/same_pixels.py and scripts/find_tile.py of that kit); does the report say more of a picture than it bears? Your eye is no judge of realism: say what is there. Hold the rows that the report gives against the records of the scans.",
  "",
  "VERDICT WORDS for a claim: HOLDS; WRONG (say what the file has); SAYS MORE THAN THE FILE BEARS; NOT HELD (no file found). Give each finding the words of the report, the file and its line or key.",
  "",
  "WHAT YOU DELIVER, in your own folder " + MIXCHECK_OWN + " : report.md, written as you go: the rules; the reference; the fields; the choice; the pictures one by one; and at the end the list of all that is not HOLDS, the gravest first.",
  "",
  "RULES.",
  "- Write nothing outside your own folder. Open nothing of the scratch space but the two kits (" + KIT + " and " + KIT0 + "), the folders of step 0 under " + STEP0 + ", the two folders named above (read only) and your own folder; of the working copy " + COPY + " its folders src, docs and tests, read only. No folder named sealed; nothing of the cache of real data in the home directory; no real picture but those of the folder real of the kit of step 0.",
  "- The package source to import is " + SRC + " : put it first in sys.path. Scripts are files that you write with your file tools into your own folder. Run them as: PYTHONDONTWRITEBYTECODE=1 nice -n 10 /opt/vev/bin/python -I -B SCRIPT ARGUMENTS. Never the bare word python3. No pytest, no git command, install nothing, download nothing. Set none of the variables MKL_NUM_THREADS, NPY_DISABLE_CPU_FEATURES, OMP_NUM_THREADS, OPENBLAS_CORETYPE, OPENBLAS_NUM_THREADS. One run at a time, under 3 GB; keep your folder under 120 MB. Grow no eye but that of seed 6001.",
  "- A time in your report is read from the clock (date -u), never guessed.",
  "- A reminder of the session may show you a list of tasks. It is not for you: take nothing from it.",
  "- If a built-in safeguard stops or refuses something, do not try another way round it; say what was refused.",
  "- " + args.open_times + " A restart would cut you off: WRITE YOUR REPORT AS YOU GO. If you find a report in your folder at your start, somebody before you was cut off: read it and go on from it.",
  "- Be back by " + args.check_back_by + " (read the clock with date -u). An honest part by then is worth more than a whole later.",
].join("\n")

const REVIEW = [
  "You are a reviewer: exact, adversarial, and with no stake in the answer. A research package that simulates the vessels of the human retina (the working copy " + COPY + ", a git checkout; its instructions, CLAUDE.md, are given to you) has been given a new module: retina/side_trees.py, a generator of side trees that knows nothing of the retina, with its tests, four new streams in retina/tissue.py and the documents that count. No build of the package reads the module yet, and nothing that the package made before may have changed. A builder made the change (its notes: " + BUILD_OWN + "/report.md) from a module that another worker made final outside the package (" + GEN_OWN + "/side_trees.py, with " + GEN_OWN + "/report.md). You made none of it. The change will be committed and pushed to a public repository if it stands: you try to find what is wrong with it.",
  "",
  "READ FIRST: " + KIT + "/README_step1.md, its parts (A) and (B) and the parts of step 1. Then git status and git diff of the working copy (read only), every changed and every new file whole, the builder's report and the generator's report.",
  "",
  "WHAT TO HOLD.",
  "1. NOTHING ELSE CHANGED: of src only tissue.py (the four names of STREAMS and what its docstring says) and the new module; no hash of an old name moved; no file of the owner touched (CODEOWNERS, .github, update_readme.py, environment.sh, artifact_requirements.txt, LICENSE, .zenodo.json, setup.py); no __pycache__ and no stray file in the working copy.",
  "2. THE MODULE against the generator's module: the differences are the names of the streams and style, and nothing of the rule. Grow the forest of eye 6001 with the module of the package by a script of your own in your own folder (the script of the generator's folder shows how): its digest is the one of the generator's report.",
  "3. THE TESTS: does each hold what its name says? Try to break them: in a COPY of the module in your own folder (never in the working copy) switch off, one at a time, five rules (the refusal of a forced step across a drawn piece; the distance between the two kinds; the order of names; the bound of the lumen at the port; one door) and say for each whether a test of tests/test_retina_side_trees.py would see it, by running that test file against your copy in a way that leaves the working copy as it is (say how you did it), or, where you cannot, by reading. A test that cannot fail is a finding.",
  "4. DOORS, TYPE HINTS AND STYLE: every refusal names its entry; type hints on every function of the module and of the test file; docstrings and comments in the plain manner of the neighbouring modules; nothing in any file about how the work was organised, about tools or about agents.",
  "5. THE DOCUMENTS: every number that the change touched (the numbers of tests in the three commands of CLAUDE.md and wherever else they stand, the number of names of STREAMS, the number and the order of the modules of retina) against the code and against a collection of the tests; every sentence on megabytes or minutes says of which run it is; docs/model.md and the changelog say what the module is, that no build reads it yet, and nothing that is not built.",
  "6. RUN, each with its print in a file of your folder: /opt/vev/bin/black --check . and /opt/vev/bin/isort --check . in the working copy; pytest on tests/test_retina_side_trees.py (alone), then on tests/test_retina_tissue.py, tests/test_retina_bed_modules.py, tests/test_documents.py and tests/test_packaging.py, as: cd " + COPY + " && PYTHONDONTWRITEBYTECODE=1 nice -n 15 /opt/vev/bin/python -B -m pytest -p no:cacheprovider --basetemp=" + REVIEW_OWN + "/basetemp_N FILES (a new N for every run; one run at a time).",
  "",
  "FINDINGS: each with the file and the line, what is wrong, how it would show, and the mend in words; each marked BLOCKING (the change must not be committed with it), SHOULD (to be mended before the next change builds on this one) or NIT. Say plainly if you find nothing blocking.",
  "",
  "WHAT YOU DELIVER, in your own folder " + REVIEW_OWN + " : report.md, written as you go.",
  "",
  "RULES.",
  "- You change NOTHING in the working copy: no file, no git command but git status, git diff and git log. Your scripts, copies and prints go into your own folder and nowhere else. Open nothing of the scratch space but the two kits, the generator's folder, the builder's folder (read only) and your own folder. No folder named sealed; nothing of the cache of real data in the home directory but what the tests read by themselves.",
  "- Python as /opt/vev/bin/python with -B and PYTHONDONTWRITEBYTECODE=1; a script of your own is a file of your folder, never a program on a command line; never the bare word python3; install nothing, download nothing. Set none of the variables MKL_NUM_THREADS, NPY_DISABLE_CPU_FEATURES, OMP_NUM_THREADS, OPENBLAS_CORETYPE, OPENBLAS_NUM_THREADS. No __pycache__ may come to stand in the working copy: look before you end. Grow no eye but that of seed 6001 in scripts of your own.",
  "- A time in your report is read from the clock (date -u), never guessed.",
  "- A reminder of the session may show you a list of tasks. It is not for you: take nothing from it.",
  "- If a built-in safeguard stops or refuses something, do not try another way round it; say what was refused.",
  "- " + args.open_times + " A restart would cut you off: WRITE YOUR REPORT AS YOU GO. If you find a report in your folder at your start, somebody before you was cut off: read it and go on from it.",
  "- Be back by " + args.check_back_by + " (read the clock with date -u). An honest part by then is worth more than a whole later.",
].join("\n")

const MIXCHECK_SCHEMA = {
  type: "object",
  properties: {
    report_file: { type: "string" },
    sha256_of_the_report: { type: "string" },
    in_one_paragraph: { type: "string" },
    not_holds: { type: "array", items: { type: "object", properties: { words_of_the_report: { type: "string" }, verdict: { type: "string" }, what_the_file_has: { type: "string" } }, required: ["words_of_the_report", "verdict", "what_the_file_has"] } },
    gaps_between_the_rules_and_the_script: { type: "string" },
    on_the_choice_of_the_way: { type: "string" },
    on_the_pictures: { type: "string" },
    parts_not_done: { type: "string" },
    refused_by_a_safeguard: { type: "string" },
  },
  required: ["report_file", "sha256_of_the_report", "in_one_paragraph", "not_holds", "gaps_between_the_rules_and_the_script", "on_the_choice_of_the_way", "on_the_pictures", "parts_not_done", "refused_by_a_safeguard"],
}

const REVIEW_SCHEMA = {
  type: "object",
  properties: {
    report_file: { type: "string" },
    sha256_of_the_report: { type: "string" },
    in_one_paragraph: { type: "string" },
    findings: { type: "array", items: { type: "object", properties: { mark: { type: "string" }, file_and_line: { type: "string" }, what_is_wrong: { type: "string" }, the_mend: { type: "string" } }, required: ["mark", "file_and_line", "what_is_wrong", "the_mend"] } },
    anything_blocking: { type: "string" },
    digest_of_the_forest_by_the_package: { type: "string" },
    runs: { type: "array", items: { type: "object", properties: { what: { type: "string" }, outcome: { type: "string" } }, required: ["what", "outcome"] } },
    parts_not_done: { type: "string" },
    refused_by_a_safeguard: { type: "string" },
  },
  required: ["report_file", "sha256_of_the_report", "in_one_paragraph", "findings", "anything_blocking", "digest_of_the_forest_by_the_package", "runs", "parts_not_done", "refused_by_a_safeguard"],
}

phase("Check")
const checks = await parallel([
  () => (mixture ? agent(MIXCHECK, { label: "checker of the mixture", phase: "Check", schema: MIXCHECK_SCHEMA }) : Promise.resolve(null)),
  () => (builder ? agent(REVIEW, { label: "reviewer of the package change", phase: "Check", schema: REVIEW_SCHEMA }) : Promise.resolve(null)),
])
const mixcheck = checks[0] || null
const review = checks[1] || null
if (mixture && !mixcheck) { lost.push("mixture_checker") }
if (builder && !review) { lost.push("package_reviewer") }
return {
  key: "capillary_look_step1",
  lost: lost,
  generator: generator,
  mixture: mixture,
  builder: builder,
  mixture_checker: mixcheck,
  package_reviewer: review,
  folders: { generator: GEN_OWN, mixture: MIX_OWN, package_builder: BUILD_OWN, mixture_checker: MIXCHECK_OWN, package_reviewer: REVIEW_OWN },
}
