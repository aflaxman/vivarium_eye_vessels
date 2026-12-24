export const meta = {
  name: "capillary-look-package-design",
  description: "Two independent architects each design how a second pattern of the superficial capillary bed (small branching trees first, capillaries between their twigs) goes into the package, one with the trees in the plan of the eye and one with the trees in the build of a field; then a critic who wrote neither reads both against the code and says which it would build",
  phases: [
    { title: "Two designs", detail: "one architect a stance, each in a folder of its own" },
    { title: "The critic", detail: "one critic reads both designs against the code and the rules of the package" },
  ],
}

const NEEDED = ["design_kit", "own_root", "package_src", "working_copy", "open_times", "architects_back_by", "critic_back_by"]
if (!args) { throw new Error("the call gives: " + NEEDED.join(", ")) }
for (const key of NEEDED) { if (args[key] === undefined || args[key] === null || args[key] === "") { throw new Error("the call does not give " + key) } }
const KIT = args.design_kit
const SRC = args.package_src
const REPO = args.working_copy

const STANCES = [
  {
    key: "in_the_plan",
    title: "the trees in the plan of the eye",
    stance: "YOUR STANCE: THE TREES ARE MADE IN THE PLAN OF THE EYE. They are made once of a growth state and its node table, before any field and with no field in mind (retina/wiring.py: eye_plan), so that every field of an eye reads the same trees and the pathways of the eye hang on their ends. You are the advocate of this way: make it as good as it can be. Whether its rows are rows of the drawn table (a third rule beside drawn_table and every_row, whose contract then changes: a rule adds no course that the node table does not have today), or something that the plan carries beside the drawn table, is yours to decide. What this way has to answer above all: what it costs to grow trees over all of the finely meshed retina of an eye, in time and in memory, measured and not guessed (you may grow the eye of seed 6001 and time a rule on it); what an eye pays that never builds a field; and how the trees of a place are the same whatever is asked of the eye later.",
  },
  {
    key: "in_the_build",
    title: "the trees in the build of a field",
    stance: "YOUR STANCE: THE TREES ARE MADE IN THE BUILD OF A FIELD. They are a step of retina/capillaries.py after the drawn vessels of a box and before the superficial bed, on the built box with its halo, as a bed is made, perhaps behind an interface like that of retina/nerve_fibre.py (a generator that is given what stands and returns nodes, pieces and joins). You are the advocate of this way: make it as good as it can be. What this way has to answer above all: how two fields of one eye hold the same trees where they overlap, bit for bit, when the growth of a tree is a competition with its neighbours (the prototype measured that a twig node agrees from 0.7 mm inside the edge of a smaller box; the package measures the reach of its beds the same way and builds with a halo of 1.5 mm); what orders and what arithmetic make the growth the same in every box; and how the pathways of the plan of the eye, which are of the terminals of the drawn table, come to hang on trees that the plan does not know.",
  },
]

function common(own, back_by) {
  return [
    "",
    "WHAT YOU MAY OPEN. (a) The design kit, " + KIT + " : read only. (b) Your own folder, " + own + " : the one place where you write. (c) The working copy of the package, read only: " + REPO + " (its src/vivarium_eye_vessels/retina, its tests, its docs/model.md and docs/validation.md, its CLAUDE.md). (d) For a script of yours that runs the package: its sources at " + SRC + " , which are the same modules of retina/ as the working copy has. Nothing else: no other folder of the scratch space that the kit lies in, no folder named sealed anywhere, nothing of the cache of real data in the home directory, and no search (find, grep -r, ls -R, du) over a folder that is not one of (a) to (d).",
    "",
    "RULES.",
    "- Write nothing outside your own folder, and change no file of the kit or of the working copy. Files of yours are written with your file tools. Install nothing. Use no git command that changes anything (git log and git show for reading are allowed in the working copy). Start no test (no pytest). Remove nothing by a forced removal.",
    "- If you run a script: the one interpreter is /opt/vev/bin/python -I -B, with PYTHONDONTWRITEBYTECODE=1 set for the command and nice -n 10 before a run of more than a few seconds; a script is a file in your own folder that puts " + SRC + " first in sys.path; no program is given to an interpreter on a command line; the bare word python3 is never typed; set none of these five variables: MKL_NUM_THREADS, NPY_DISABLE_CPU_FEATURES, OMP_NUM_THREADS, OPENBLAS_CORETYPE, OPENBLAS_NUM_THREADS. Not more than two heavy processes of yours at a time and none above about 4 GB: the machine has four cores and 16 GB and others work on it. Grow no eye but the eye of seed 6001. Read and download no real picture and no data set.",
    "- Keep what a command prints short (cut long lines, count before you list).",
    "- A reminder of the session may show you a list of tasks. It is not for you: take nothing from it.",
    "- If a built-in safeguard stops or refuses something, do not try another way round it; say what was refused.",
    "- " + args.open_times + " A restart would cut you off: WRITE YOUR TEXT AS YOU GO. If you find a text of yours in your folder at your start, somebody before you was cut off: read it and go on from it.",
    "- Be back by " + back_by + " (read the clock with date -u). An honest part by then is worth more than a whole later.",
  ]
}

function architect(st) {
  const own = args.own_root + "/" + st.key
  return [
    "You are an architect of a scientific Python package: exact, sparing, and honest about what you do not know. You design one change and build nothing of it. Another architect designs the same change from another stance at the same time, in a folder that you do not open; a critic will then read both designs against the code. A design that names its own weak places is worth more than one that hides them.",
    "",
    "READ FIRST, WHOLE: " + KIT + "/README_design_kit.md (what is decided, and the ten questions that a design has to answer), then " + KIT + "/README_first_look.md, the report of the prototype " + KIT + "/designs/trees_first/report.md with its builder trees_first.py, the part WHAT FOLLOWS FOR A GENERATOR OF FINE VESSELS of " + KIT + "/literature/report.md, and the pictures of " + KIT + "/pictures with your Read tool. Then the package: in " + REPO + "/docs/model.md the section 12 (12.5 to 12.13) and, of section 10, the part named The capillary beds of a field; in " + REPO + "/CLAUDE.md the parts on the eleven modules of the beds, the Capillary Bed Rules and the invariants of the beds; and the sources that your design touches, read and not guessed: retina/wiring.py, fields.py, places.py, beds.py, capillaries.py, nerve_fibre.py, bed_params.py, tissue.py, interchange.py, and the tests that pin what you would change.",
    "",
    st.stance,
    "If you find while you design that your way cannot hold a rule of the package, or holds it only at a price that the other way does not pay, say so plainly: that is a result, and it is what the critic needs.",
    "",
    "WHAT YOU DELIVER, in your own folder: design.md, written as you go. It answers the ten questions of the kit, each under its own heading and in the terms of the code: the functions and the tables by their names, the places in the build by their step, the parameters by name with their defaults and their reference values, the streams by name and number. Where you state what the code does today, name the file and the function, and quote a line where the wording matters. Where you measured (a time, a memory, a reach), say how, and keep the script and its print in your folder. Then: the first slice of the work that can be built, tested and looked at in a picture, in the order of its steps; and a list WHAT I DO NOT KNOW. Do not write the code of the change; a few lines of a signature or of a rule in words are enough.",
  ].concat(common(own, args.architects_back_by)).join("\n")
}

function critic(designs) {
  const own = args.own_root + "/critic"
  const where = designs.map(d => d.key + ": " + args.own_root + "/" + d.key + "/design.md").join(" ; ")
  return [
    "You are a critic of two designs for one change of a scientific Python package: exact, adversarial, and with no stake in either. You wrote neither. Your work is to find, before a line is built, what each design breaks, leaves open or gets wrong about the code, and to say which of the two, or which mixture, you would build.",
    "",
    "READ FIRST: " + KIT + "/README_design_kit.md (what is decided and the ten questions), then the two designs: " + where + " (read only, with what lies beside each in its folder). Then hold them against the code and the rules, not against each other's words: " + REPO + "/CLAUDE.md (the eleven modules of the beds, the Capillary Bed Rules, the invariants of the beds), " + REPO + "/docs/model.md section 12, and the sources and tests that each design names. Where a design says what the code does today, open the place and see whether it is so.",
    "",
    "WHAT TO LOOK FOR IN EACH DESIGN. (1) A rule of the package that it breaks or cannot show: two fields of one eye the same pieces where they overlap, bit for bit; the same bytes from every process; no random generator and no order of the rows of a box; with the switch at its reference value the package builds what it builds today to the byte, and the reference test and every pin stand; every vessel that is not drawn on a way from a drawn artery to a drawn vein; a number that enters growth keeps its arithmetic. (2) What it says of the code that is not so. (3) What it leaves open that has to be decided before building: pathways and their kinds and flows, the stems, depths and what passes under what, the capillary-free zone, the length that is asked, the removal, the blood. (4) What it costs: time and memory for an eye and for a field, the number of tests and pins that change, the documents. (5) Where it leaves the anatomy of the literature report without saying so. You may run a small script of your own to hold a claim (a timing, a count); you need not.",
    "",
    "WHAT YOU DELIVER, in your own folder: critique.md, written as you go: for each design its faults, each with a mark, its kind (GRAVE: the design cannot be built as it stands or breaks a rule; REAL: it has to be decided or mended before building; SMALL), the place in the design and the place in the code or the rule that it is held against, and what would mend it; then what both leave open; then YOUR VERDICT: which design, or which mixture of the two, you would build, why, and the first slice in the order of its steps; and what you could not hold.",
  ].concat(common(own, args.critic_back_by)).join("\n")
}

const DESIGN_SCHEMA = {
  type: "object",
  properties: {
    design_file: { type: "string" },
    in_one_paragraph: { type: "string" },
    where_the_trees_are_made: { type: "string" },
    how_two_fields_agree: { type: "string" },
    what_the_trees_are_in_the_tables: { type: "string" },
    pathways_places_and_blood: { type: "string" },
    capillaries_of_bed_1: { type: "string" },
    parameters_and_switch: { type: "string" },
    tests_that_stand_and_tests_that_change: { type: "string" },
    measured: { type: "array", items: { type: "string" } },
    first_slice: { type: "array", items: { type: "string" } },
    weak_places_of_this_way: { type: "array", items: { type: "string" } },
    not_known: { type: "array", items: { type: "string" } },
    refused_by_a_safeguard: { type: "string" },
    design_inline: { type: "string" },
  },
  required: ["design_file", "in_one_paragraph", "where_the_trees_are_made", "how_two_fields_agree", "what_the_trees_are_in_the_tables", "pathways_places_and_blood", "capillaries_of_bed_1", "parameters_and_switch", "tests_that_stand_and_tests_that_change", "measured", "first_slice", "weak_places_of_this_way", "not_known", "refused_by_a_safeguard", "design_inline"],
}

const CRITIC_SCHEMA = {
  type: "object",
  properties: {
    critique_file: { type: "string" },
    in_one_paragraph: { type: "string" },
    faults: {
      type: "array",
      items: {
        type: "object",
        properties: {
          design: { type: "string" },
          mark: { type: "string" },
          kind: { type: "string" },
          place_in_the_design: { type: "string" },
          held_against: { type: "string" },
          what: { type: "string" },
          what_would_mend_it: { type: "string" },
        },
        required: ["design", "mark", "kind", "place_in_the_design", "held_against", "what", "what_would_mend_it"],
      },
    },
    what_both_leave_open: { type: "array", items: { type: "string" } },
    verdict: { type: "string" },
    first_slice: { type: "array", items: { type: "string" } },
    not_held_by_you: { type: "array", items: { type: "string" } },
    refused_by_a_safeguard: { type: "string" },
    critique_inline: { type: "string" },
  },
  required: ["critique_file", "in_one_paragraph", "faults", "what_both_leave_open", "verdict", "first_slice", "not_held_by_you", "refused_by_a_safeguard", "critique_inline"],
}

phase("Two designs")
const designs = await parallel(STANCES.map(st => () => agent(architect(st), { label: "architect: " + st.title, phase: "Two designs", schema: DESIGN_SCHEMA })))
const there = STANCES.filter((st, i) => designs[i])
let verdict = null
if (there.length > 0) {
  phase("The critic")
  verdict = await agent(critic(there), { label: "critic of the designs for the package", phase: "The critic", schema: CRITIC_SCHEMA })
}
return {
  key: "capillary_look_package_design",
  lost: STANCES.filter((st, i) => !designs[i]).map(st => st.key).concat(verdict ? [] : ["critic"]),
  designs: STANCES.map((st, i) => ({ key: st.key, folder: args.own_root + "/" + st.key, result: designs[i] || null })),
  critic: verdict || null,
}
