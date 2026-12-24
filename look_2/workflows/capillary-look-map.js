export const meta = {
  name: "capillary-look-map",
  description: "Before a builder is briefed to make a field of the package read the side trees: three readers map, side by side and without changing anything, the build of a field, the rules and parameters of the bed, and everything that counts or reads what the change touches",
  phases: [
    { title: "Map", detail: "three readers side by side: the build; the rules of the bed and the parameters; the books and the readers of a network" },
  ],
}

const NEEDED = ["kit", "kit0", "step0", "generator", "own_root", "working_copy", "open_times", "back_by"]
if (!args) { throw new Error("the call gives: " + NEEDED.join(", ")) }
for (const key of NEEDED) { if (args[key] === undefined || args[key] === null || args[key] === "") { throw new Error("the call does not give " + key) } }
const KIT = args.kit
const KIT0 = args.kit0
const GEN = args.generator
const STEP0 = args.step0
const ROOT = args.own_root
const COPY = args.working_copy

const HEAD = [
  "You work on a research package that simulates the vessels of the human retina and what an OCT angiography device shows of them (the working copy " + COPY + "; its instructions, CLAUDE.md, are given to you). Its owner judged the pictures: the wide vessels look right, the fine vessels look like spiderwebs, where real scans have a fractal look. The answer that is being built is a new pattern of the superficial capillary bed: small side trees grown first, once for an eye, and capillaries grown between them, behind a switch that is off unless it is asked for. The generator of the trees is going into the package now as retina/side_trees.py (another worker is doing that at this moment: of the working copy only that new module, retina/tissue.py, a few test files and the documents are being changed; the files that you map are not). THE NEXT CHANGE makes the build of a field read the trees: parameters, the forest kept with the plan of the eye, the build under the pattern. Before a builder is briefed for it, the package is mapped. You map one part. YOU CHANGE NOTHING.",
  "",
  "READ FIRST, whole: " + KIT + "/README_step1.md (what is decided: its parts (A) to (G) are what the next change builds). Then " + GEN + "/report.md, the part on the interface of the module and what it carries (the forest of an eye: along, beyond, lumens, the two cuts). Of " + KIT0 + "/designs read in_the_build.design.md (the design that the decision took its steps from) and of critic.critique.md the findings B1 to B9 and O1 to O9. The scripts that built the pattern outside the package so far are " + KIT0 + "/in_the_build_measure/bed_between_trees.py and, with more levers, " + STEP0 + "/between_the_trees/scripts/between.py : they use the private steps of the package and show where the pattern touches it.",
].join("\n")

const RULES = (own) => [
  "RULES.",
  "- You change nothing in the working copy and run no test, no pytest and no git command but git status, git diff and git log. Write nothing outside your own folder " + own + ". Open nothing of the scratch space but the two kits, the folders of step 0 under " + STEP0 + ", the generator's folder (read only) and your own folder. No folder named sealed; nothing of the cache of real data in the home directory.",
  "- You may run small scripts of your own that only read and print (files that you write with your file tools into your own folder, run as PYTHONDONTWRITEBYTECODE=1 nice -n 10 /opt/vev/bin/python -I -B SCRIPT; never a program on a command line, never the bare word python3); grow no eye and build no field. Install nothing, download nothing. Set none of the variables MKL_NUM_THREADS, NPY_DISABLE_CPU_FEATURES, OMP_NUM_THREADS, OPENBLAS_CORETYPE, OPENBLAS_NUM_THREADS.",
  "- Say of everything where it stands: the file, the function and the line. Say what you read and what you only infer. Where the decision of the README leaves something open that the code forces to be decided, name it as a decision for the coordinator, with the choices and what each costs.",
  "- A reminder of the session may show you a list of tasks. It is not for you: take nothing from it.",
  "- If a built-in safeguard stops or refuses something, do not try another way round it; say what was refused.",
  "- " + args.open_times + " A restart would cut you off: WRITE YOUR REPORT AS YOU GO. If you find a report in your folder at your start, somebody before you was cut off: read it and go on from it.",
  "- Be back by " + args.back_by + " (read the clock with date -u). An honest part by then is worth more than a whole later: say what you did not read.",
].join("\n")

const BUILD_OWN = ROOT + "/the_build"
const BUILD = [
  HEAD,
  "",
  "YOUR PART: THE BUILD OF A FIELD. Read src/vivarium_eye_vessels/retina/capillaries.py whole, and of wiring.py the class of the plan of an eye. Map, step by step through the build (the steps of _STEPS, with _begin before them):",
  "1. WHERE THE FOREST OF AN EYE CAN BE KEPT with the plan, so that it is made when the first field under the pattern asks for it and every later field of that eye and those parameters reads it: what a plan is (a plain class or a frozen record, what it keeps today), that _begin refuses a plan made with other parameters, who may import whom (the forest is made of fields.drawn of the box about the fine mesh, of a mask of the eye, of the pathways: which module can make it), what making it reads (so what it is kept by), and what it costs a process that keeps several plans.",
  "2. WHERE THE TREES ENTER THE GRAPH: after which step; how nodes and vessels are added (the arguments of add_nodes and add_vessels, what the fourth argument of add_nodes means, how names and pathways of vessels are given); what the drawn vessels of a box give for a port (its node in the graph, its depth); what a part of a tree without its port needs.",
  "3. EVERY LATER STEP, one by one: what it does today with a vessel of the roles 2 and 3 of the superficial bed (the package has such vessels today: where do they come from, how many, and are they told from trees by anything), and what it would do with trees: the growth of the bed (what it is given of the standing vessels), the deeper beds, the vessels of the pathways and between the beds, the bed of the nerve fibre layer, the first of two, the removal of dead branches (which pieces can it take, which are marked as staying, what it does with a part of a tree that stands on no drawn vessel), the ties of bare terminals, the courses (does a tree piece get a new course of its own, strand by strand, and can two branches that run side by side so come to cross), the network (strands, what is saved, the description: which keys the pattern has to add so that a network says how it was made), and the blood (how a piece of the roles 2 and 3 is solved today, and whether a field with its blood stays the field without).",
  "4. WHAT MUST NOT MOVE: with the switch off, every byte that a field has today. Name every place where the change could move it (an order of nodes, a default, a description key) and how a builder keeps it.",
  "5. THE TESTS OF A FIELD (tests/test_retina_capillaries.py, test_retina_capillaries_rules.py, test_retina_capillaries_flow.py, test_retina_drawn_table.py): which invariants they hold (the list, each with its test), which of them have to hold under the pattern as well, and what holding them costs in time and memory as the tests are built (the eye and the fields of tests/conftest.py).",
  "",
  "WHAT YOU DELIVER, in " + BUILD_OWN + " : report.md, in the order of the five points, with a last part: what a builder is to do, as a list of changes by function, and the decisions that are the coordinator's.",
  "",
  RULES(BUILD_OWN),
].join("\n")

const BED_OWN = ROOT + "/the_rules_of_the_bed"
const BED = [
  HEAD,
  "",
  "YOUR PART: THE RULES OF THE BED AND THE PARAMETERS. Read src/vivarium_eye_vessels/retina/bed_params.py whole, places.py (the superficial places) whole, of beds.py what reads the rules of a tip and the places, of fields.py the class of the fields of a box, and nerve_fibre.py where it reads its numbers. Map:",
  "1. THE PLACES OF THE SUPERFICIAL BED today: what superficial_places returns (every array and table, with its columns and what the growth makes of each), which places are on twigs and send two tips (the scripts outside the package take their tips away under the pattern: find the rule in the scripts and say what it is in the terms of the package), and how tree nodes become places with tips of their own (feeding and draining, a port or not, the node in the graph, free steps, angles): what a function of the package would be given and return.",
  "2. THE RULES OF A TIP BY BED: how beds.rules gives a bed its rules, which names differ by bed, how life, dive, seed_c, far, branch_mean and the others enter the growth, where widest_venous and widest_arterial act, and how the superficial bed can be given other values under the pattern alone, with the other beds as they are, without changing a default and without swapping the parameters of a build for one call. Say which way is the least change.",
  "3. WHAT A BED IS ASKED: how the fields of a box read the length that a bed is asked (the lattice, its pitch, its coordinates, how a place between lattice points is read), where a take-off of the length of the trees can be laid (there is a precedent of something that is set on the fields after they are made: find it), and what makes the take-off the same number in every box that holds a cell.",
  "4. THE PARAMETERS: how bed_params.PARAMS is laid out (sections, comments, kinds, tuples by bed, switches), what parameters() refuses, and A PROPOSAL of the parameters of the pattern in that manner: for each a name in the style of its neighbours, its default, its kind, its unit, its comment in the words of the file, and where it is read. Take the numbers from (A), (B), (D) and (E) of the README and from the record of the generator (its Rule has 28 numbers: say which become parameters of the beds and which stay constants of the module, and why). Keep the list as short as the decision allows.",
  "5. THE BED OF THE NERVE FIBRE LAYER with rpc_more 0: read the generator of that bed and say whether it takes the number and returns a bed of nothing, or what it does.",
  "",
  "WHAT YOU DELIVER, in " + BED_OWN + " : report.md, in the order of the five points, with a last part: what a builder is to do, as a list of changes by function, and the decisions that are the coordinator's.",
  "",
  RULES(BED_OWN),
].join("\n")

const BOOKS_OWN = ROOT + "/the_books"
const BOOKS = [
  HEAD,
  "",
  "YOUR PART: THE BOOKS, AND THE READERS OF A NETWORK. The next change adds parameters to bed_params.PARAMS, a step or two to the build, a module to the readers of the plan, and vessels of a new sort to a network (arterioles and venules of the superficial bed that are trees: up to about 19 um wide, no drawn pieces, with the roles 2 and 3). Map everything that counts, lists or reads what this touches:",
  "1. WHAT COUNTS: every test and every sentence of a document that holds a number or a list which the change moves: the number of parameters of the beds and of the component (tests/test_retina_bed_params.py, tests/test_vasculature_component.py, tests/reference/params.json and the test that holds it, CLAUDE.md, docs/model.md, README.rst), the steps of a build and the stages of the reference (tests/reference/record_stages.py, compare.py, the tests that name steps), the streams, the modules and their order, the numbers of tests (tests/test_documents.py). For each: the file, the line, the number as it stands, and the rule by which it changes.",
  "2. WHO IS GIVEN PARAMETERS OF THE BEDS and would be given the new ones: components/vasculature.py (how its defaults are made, what it refuses at setup), vnv/capillary_report.py (its options, its records and their hashes of code, what a row would read under the pattern), octa/dataset.py (the section capillaries of its params, what its README says of how a network was made, its tables of a network), retina/dataset.py. For each: what has to change so that the pattern can be asked for, and what a text that is written for recipients would then have to say.",
  "3. WHO READS A NETWORK and takes a drawn piece for something: vnv/capillary_anatomy.py (which of its functions read pieces by role and which by lumen and label; which of the 72 targets change what they measure when about 8 mm per mm2 of the superficial bed are arterioles and venules of up to 19 um that are not drawn: name the targets), octa/labels.py (the policies: drawn_only, whole vessels, what a large-vessel label does with a tree of 18 um), octa/truth.py (what it counts by drawn pieces), octa/scene.py and vnv/octa_measures.py (anything by role), retina/interchange.py (what the format allows for the roles 2 and 3: beds, kinds, a pathway of -1, strands). For each: what it does today with the few such vessels that a network has, what it would do with trees, and whether that is right, wrong or a matter to decide.",
  "4. WHAT A RECIPIENT IS TOLD: the sentences of README.rst, docs/model.md (sections 10 and 12), docs/validation.md (3.9) and of the texts that data sets print which say what the capillary beds are and are not: which would be untrue of a network under the pattern, and which the pattern leaves true.",
  "",
  "WHAT YOU DELIVER, in " + BOOKS_OWN + " : report.md, in the order of the four points, each as a list that a builder can work off line by line, with a last part: the decisions that are the coordinator's.",
  "",
  RULES(BOOKS_OWN),
].join("\n")

const SCHEMA = {
  type: "object",
  properties: {
    report_file: { type: "string" },
    sha256_of_the_report: { type: "string" },
    in_one_paragraph: { type: "string" },
    decisions_for_the_coordinator: { type: "array", items: { type: "object", properties: { decision: { type: "string" }, choices_and_costs: { type: "string" } }, required: ["decision", "choices_and_costs"] } },
    what_must_not_move: { type: "string" },
    not_read: { type: "string" },
    refused_by_a_safeguard: { type: "string" },
  },
  required: ["report_file", "sha256_of_the_report", "in_one_paragraph", "decisions_for_the_coordinator", "what_must_not_move", "not_read", "refused_by_a_safeguard"],
}

phase("Map")
const READERS = [
  { key: "the_build", own: BUILD_OWN, brief: BUILD, label: "reader: the build of a field" },
  { key: "the_rules_of_the_bed", own: BED_OWN, brief: BED, label: "reader: the rules of the bed and the parameters" },
  { key: "the_books", own: BOOKS_OWN, brief: BOOKS, label: "reader: the books and the readers of a network" },
]
const read = await parallel(READERS.map(r => () => agent(r.brief, { label: r.label, phase: "Map", schema: SCHEMA })))
const back = READERS.map((r, i) => ({ key: r.key, folder: r.own, result: read[i] || null }))
const lost = back.filter(b => !b.result).map(b => b.key)
return { key: "capillary_look_map", lost: lost, readers: back }
