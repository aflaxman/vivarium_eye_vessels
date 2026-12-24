export const meta = {
  name: "capillary-look-step0",
  description: "Step 0 before the package is changed: three workers try, outside the package and on one eye, the forest of side trees of a whole eye and its cut by a field, the geometry of the trees, and the capillaries between them, each with pictures under the two published cuts; then one checker who made none of it holds their main claims",
  phases: [
    { title: "Try", detail: "three workers side by side: the forest of the eye; the trees; between the trees" },
    { title: "Check", detail: "one checker holds the main claims of the three against their files and looks at their pictures" },
  ],
}

const NEEDED = ["kit", "own_root", "package_src", "working_copy", "open_times", "workers_back_by", "checker_back_by"]
if (!args) { throw new Error("the call gives: " + NEEDED.join(", ")) }
for (const key of NEEDED) { if (args[key] === undefined || args[key] === null || args[key] === "") { throw new Error("the call does not give " + key) } }
const KIT = args.kit
const ROOT = args.own_root
const SRC = args.package_src
const COPY = args.working_copy

const HEAD = [
  "You work on a research package that simulates the vessels of the human retina and what an OCT angiography device shows of them. Its owner judged the pictures: the wide vessels look right, the fine vessels look like spiderwebs, where real scans have a fractal look, with capillaries like tiny veins and arteries. A way to mend the vessels is decided; before the package is changed, it is tried outside the package, on one eye. You do one part of that trying.",
  "",
  "READ FIRST, whole: " + KIT + "/README_step0.md (what is decided, what the kit holds, the rules of the numbers). Then of " + KIT + "/designs the critique whole (critic.critique.md) and of in_the_build.design.md at least its sections 1 to 6. The package source to import is " + SRC + " (put it first in sys.path; read only). The eye is the eye of seed 6001 with the defaults (plexus.run, network.vessel_network, wiring.eye_plan as the scripts of the kit do it: " + KIT + "/in_the_build_measure/grow_eye.py); its field is 3 mm at the fovea.",
].join("\n")

const RULES = (own, back) => [
  "RULES.",
  "- Write nothing outside your own folder " + own + ". Open nothing of the scratch space but the kit and your own folder; the package source of the worktree and, of the working copy " + COPY + ", its folders src and docs, read only. No folder named sealed; nothing of the cache of real data in the home directory; no real picture but those of the folder real of the kit.",
  "- Scripts are files that you write with your file tools into your own folder (never by a redirection of the shell, never a program on a command line). Run them as: PYTHONDONTWRITEBYTECODE=1 nice -n 10 /opt/vev/bin/python -I -B SCRIPT ARGUMENTS, and catch what a script prints in a file of your folder. Never the bare word python3. No pytest, no git command, install nothing, download nothing. Set none of the variables MKL_NUM_THREADS, NPY_DISABLE_CPU_FEATURES, OMP_NUM_THREADS, OPENBLAS_CORETYPE, OPENBLAS_NUM_THREADS.",
  "- Grow no eye but that of seed 6001. Fit nothing to a real picture and change no number of a preset: the two cuts of the kit (scripts/render_rules.py) are the only two cameras. Make no score of rows and no count of how many rows come near.",
  "- The machine has four cores and 16 GB and two other workers use it beside you: one run of yours at a time, each under 3 GB. Keep your folder under 350 MB: remove what of your own you need no more (rm with the full path of a file of your folder, after looking), and say in your report what you kept.",
  "- Every number of your report stands in a print or a record of your folder, and the report names it. Say what you counted, what your own eye sees in a picture, and what you only think, each as what it is. Look at your pictures with your own eyes before you describe them (your file tool shows a picture).",
  "- A reminder of the session may show you a list of tasks. It is not for you: take nothing from it.",
  "- If a built-in safeguard stops or refuses something, do not try another way round it; say what was refused.",
  "- " + args.open_times + " A restart would cut you off: WRITE YOUR REPORT AS YOU GO, with a line at its head that says how far you are. If you find a report in your folder at your start, somebody before you was cut off: read it and go on from it.",
  "- Be back by " + back + " (read the clock with date -u). An honest part by then is worth more than a whole later: say what is not done.",
].join("\n")

const FOREST_OWN = ROOT + "/forest_of_the_eye"
const FOREST = [
  HEAD,
  "",
  "YOUR PART: THE FOREST OF THE EYE. The trees are to be made once for an eye and a field is to cut them by its box. Nobody has built that. You build it as a prototype and say what it costs and whether it holds.",
  "",
  "1. THE GENERATOR, as the package will have it. A module of your own, side_trees_proto.py, that knows nothing of the retina: it is given plain arrays (the drawn vessels in pieces as fields.drawn of a box gives them: the places of their nodes, radius, vessel type, the two nodes of every piece), a key of the eye, a function of places that says where a tree may stand, and the numbers of the rule; it returns the forest as arrays (place, parent, vessel type, name of every tree node; for the first node of a tree the drawn node that it leaves, named so that every box finds it). Of the package it imports tissue alone. The rule is that of in_the_build.design.md, section 2 (the script in_the_build_measure/side_trees_measure.py has it, with its numbers: a port in 0.14 mm of drawn vessel of 10 um and more, a pull of 0.15 mm, 60 rounds), changed as the critique asks: (i) plain arithmetic: sums, differences, products, quotients, square roots and comparisons; no hypot, no sine, no cosine (the direction of a port is the normal plus a hashed lean times the tangent, made a unit vector); (ii) a candidate one of whose forced first steps crosses the axis of a drawn piece is refused, judged for each candidate alone; (iii) no rule reads an order of rows: every order is an order of names or of the lattice.",
  "2. THE FOREST OF THE WHOLE FINE MESH of eye 6001, with the mask that the plan design gives (in_the_plan.design.md, section 2: on the fine mesh less an inset, outside the outline of the avascular zone, off the nerve head). Count: seconds by part, the peak of the process, tree nodes, trees, rounds, points still asking. Grow it twice in two processes (one digest of places, parents, kinds and names); once more with the drawn pieces handed over in another order (the same forest by names); count the crossings in the plane (tree pieces of one kind, of two kinds, a tree piece and a drawn piece of its own and of the other kind: none is asked) and the candidates that rule (ii) refused.",
  "3. THE CUT. Of the forest, the trees whose port is a drawn node of the built box of a field (the field, its margin of 0.4 mm and its halo of 1.5 mm). For two fields that overlap (3 mm at the fovea; 1.5 mm at (0.6137, -0.4051)): the same tree pieces in both, where both save. And against the trees that the build design grows on a box (its script, with its tree halo of 1.0 mm): how many tree nodes in what is saved are others.",
  "4. THROUGH A BUILD. Carry the cut of the 3 mm field through the build as in_the_build_measure/bed_between_trees.py does with whole=1 (your own copy of that script, changed to take the trees from your forest): interchange.validate, capillary_anatomy.without_a_way, lengths by role in the field proper, the seconds of every step. Save that one network (its four files) in your folder and scan it under both cuts (scripts/render_rules.py of the kit takes NAME=PREFIX).",
  "5. IF TIME IS LEFT: where the seconds of the growth go, and one try at making it faster without changing the forest (an index that is added to in place of one that is built anew every round).",
  "",
  "WHAT YOU DELIVER, in " + FOREST_OWN + " : report.md (in one paragraph first; then the five points with their numbers and prints; the interface that you propose for the module of the package, with the names of numpy and scipy that the generator uses; what you do not know), side_trees_proto.py, your scripts and prints, the one network, its scans.",
  "",
  RULES(FOREST_OWN, args.workers_back_by),
].join("\n")

const TREES_OWN = ROOT + "/the_trees"
const TREES = [
  HEAD,
  "",
  "YOUR PART: THE TREES THEMSELVES, AND HOW THEY LOOK. The rule that grows the side trees has numbers that were set on one prototype; the look that the owner saw was made with 61 trees per mm2, the designs propose 17 and 24, and nobody has seen a scan at those. The critique leaves open (its O1, O2, B3): how far apart an arteriole and a venule of the first order keep (25 um in the rule: in a scan two twigs 25 um apart are one line, and capillaries of 25 to 50 um join them), whether three orders of branch come of the rule, and whether the lumen of a tree goes by its order or by what hangs on it.",
  "",
  "WHAT YOU DO, with the scripts of the build design as your start (in_the_build_measure/side_trees_measure.py grows the trees on fields.drawn of a box; bed_between_trees.py carries trees through a build to a whole network; copy what you need into your folder and change your copies). Grow the trees on the built box of the 3 mm field widened by 1.5 mm, so that what is saved does not hang on the edge of the box.",
  "1. A SMALL SET OF TREE SETTINGS, each named: the design's (a port in 0.14 mm of drawn vessel, apart 0.025 mm, served 0.055 mm, pull 0.15 mm); the prototype's density (a port in 0.06 mm); fewer ports (0.20 mm); and, at the design's density, the two kinds kept farther apart (0.06 and 0.10 mm between a tree and the vessels and trees of the other kind, with the distance served raised so that the tissue is still covered: say which you took and what was left asking). Add one or two of your own if the pictures ask for it (three children at a node, a longer or a shorter pull), not more than eight settings in all.",
  "2. FOR EVERY SETTING, COUNTED in the field proper: trees per mm2 by kind, mm of tree per mm2 by kind, the ends of a tree (5, 50, 95 %), the share of the trees that reach the orders 1, 2 and 3 (Horton-Strahler) and the mm per mm2 of each order, the distance from an arterial tree node to the nearest venous one (5, 25, 50, 75, 95 %), the points of the lattice left asking, and the crossings in the plane (none is asked).",
  "3. FOR EVERY SETTING, PICTURES: (a) a drawing of centre lines over the drawn vessels, 1 mm at 2.5 um a pixel, arterial and venous trees told apart; (b) the trees carried into a network of the exchange format with the lumens of the design (by order: 8.4, 10.9, 17.9 um for arterioles and 9.8, 12.1, 18.8 um for venules, in the units of the eye, never wider than the piece before) and, for two of the settings, also by what hangs on a piece (the prototype's rule: 8 um times the cube root of the ends beyond it, at most 0.9 of the drawn vessel that it leaves); (c) scans of the DRAWN VESSELS WITH THE TREES ALONE under both cuts, whole and the square of 1 mm at (left 185, upper 150) of the picture of 300 pixels, enlarged four times (scripts/tile.py and scripts/sheet.py of the kit), in sheets beside the two real pictures of the folder real. A network of drawn vessels and trees alone is a part of a whole network: build the whole one as bed_between_trees.py does with whole=1 and scan the part, as prototype/render.py scans a part.",
  "4. SAY WHAT YOUR EYE SEES, setting by setting, beside the two real crops: do the trees read as small arteries and veins that leave the wide vessels, fork and taper; are two twigs of two kinds that run side by side seen as one line; which setting is nearest, and what every setting still lacks. Then name the two or three settings that you would show the owner, and the one that you would take as the start of the package, with what it costs in anatomy (the numbers of the literature that it leaves: a side branch every 0.1 to 0.12 mm, about 11 pathways per mm2, three orders of 8.4 to 17.9 um).",
  "",
  "WHAT YOU DELIVER, in " + TREES_OWN + " : report.md (in one paragraph first; a table of the settings with their counts; what your eye sees; your choice and its price; what you do not know), your scripts and prints, the drawings, the sheets (named so that a reader finds the setting), and the four files of the whole network of at most three settings.",
  "",
  RULES(TREES_OWN, args.workers_back_by),
].join("\n")

const BETWEEN_OWN = ROOT + "/between_the_trees"
const BETWEEN = [
  HEAD,
  "",
  "YOUR PART: THE CAPILLARIES BETWEEN THE TREES. The one whole network of the pattern that exists (in_the_build_measure/out/network) has a superficial bed that is a third too long, every tree node a port for capillaries on both kinds, and, by the critic's counts (critic_scripts/prints.txt), capillaries of which a fifth join vessels of one kind and of which one in twenty lies on a way of 40 um or less from an arteriole to a venule. The experiment before it had a second state, without a capillary net in the plane, whose pictures its maker found nearest to the real ones and which has no capillary loops in the superficial bed (page/sheet_dive.png). What the bed between the trees should be is open, and you try it.",
  "",
  "WHAT YOU DO, with in_the_build_measure/bed_between_trees.py as your start (copy it into your folder and change your copy; it writes trees into the graph of a build, takes the tree nodes as places of places.superficial_places and lets beds.grow_bed and every later step of the package run as they are). Trees: those of the design (a port in 0.14 mm, apart 0.025 mm), grown on the built box widened by 1.5 mm; for your last two variants also trees whose two kinds keep 0.06 mm apart (with the distance served raised so that the tissue is covered).",
  "1. VARIANTS OF THE BED, each named, each a whole network that interchange.validate takes (not more than ten): (a) the network of the kit as it stands, made again by your copy (your base: the same lengths as its print); (b) THE LENGTH TAKEN OFF: what the superficial bed is asked at a place less the length of the trees near it, so that trees and capillaries together are what the bed is asked today (26.9 mm per mm2 on its plateau); (c) WHICH KIND TAKES CAPILLARIES: ports on the nodes of venous trees alone, and on both; (d) HOW MUCH NET: the tips that the sides of the trees send (one in 0.05 mm of tree in the design) at 0.10 and 0.20 mm and none, and the seeds of the bed fewer and none; (e) NO NET IN THE PLANE: the leaves of the trees send their tips down to the intermediate bed and the superficial bed has no capillary of its own but its terminal ring (the second state of the experiment; say with which levers of the package you reach it, dive and life among them, or what you had to do beside them); (f) THE BED OF THE NERVE FIBRE LAYER left out (nerve_fibre.NerveFibreBed() of nothing in the place of the generator) for your best two.",
  "2. FOR EVERY VARIANT, COUNTED in the field proper: mm per mm2 by role and bed (drawn; arterioles and venules of bed 1; capillaries of bed 1 with the ring; bed 0, 2, 3; between beds); what the removal took and left; without_a_way; the three counts of the critic (the way from a drawn artery to a drawn vein through bed 1 at 5, 25, 50, 75, 95 % of the capillary length; its capillary part alone; the share of the capillary length of bed 1 that lies on no way of capillaries of bed 1 from an arterial to a venous node: critic_scripts/ways_a_to_v.py); capillaries that cross a tree piece without a node (critic_scripts/count_crossings.py).",
  "3. FOR EVERY VARIANT, PICTURES under both cuts (scripts/render_rules.py of the kit: three scans, the rows of the superficial and of the deep picture): the whole picture and the square of 1 mm at (left 185, upper 150) enlarged four times, in sheets beside the two real pictures of the folder real; and a drawing of the centre lines of bed 1 with its trees, 1 mm at 2.5 um a pixel.",
  "4. SAY WHAT YOUR EYE SEES, variant by variant, beside the two real crops (the real fine vessels are short, thick, bright pieces, many with free ends, between side branches that taper), and give the rows that move towards the real medians and those that move away (free ends per mm, runs, the floor, the contrast, the length of line, the share of black, the two dark middles), row by row and without a score. Then name the two or three variants that you would show the owner and the one that you would take as the start of the package, with what it costs in anatomy.",
  "",
  "WHAT YOU DELIVER, in " + BETWEEN_OWN + " : report.md (in one paragraph first; a table of the variants with their counts; what your eye sees; the rows; your choice and its price; what you do not know), your scripts and prints, the sheets and drawings (named so that a reader finds the variant), and the four files of the network of at most four variants.",
  "",
  RULES(BETWEEN_OWN, args.workers_back_by),
].join("\n")

const WORKER_SCHEMA = {
  type: "object",
  properties: {
    report_file: { type: "string" },
    sha256_of_the_report: { type: "string" },
    in_one_paragraph: { type: "string" },
    main_claims: { type: "array", items: { type: "object", properties: { claim: { type: "string" }, where_it_stands: { type: "string" } }, required: ["claim", "where_it_stands"] } },
    pictures_to_look_at: { type: "array", items: { type: "object", properties: { file: { type: "string" }, what_it_shows: { type: "string" } }, required: ["file", "what_it_shows"] } },
    what_i_would_take: { type: "string" },
    not_done: { type: "string" },
    megabytes_kept: { type: "string" },
    refused_by_a_safeguard: { type: "string" },
  },
  required: ["report_file", "sha256_of_the_report", "in_one_paragraph", "main_claims", "pictures_to_look_at", "what_i_would_take", "not_done", "megabytes_kept", "refused_by_a_safeguard"],
}

phase("Try")
const WORKERS = [
  { key: "forest_of_the_eye", own: FOREST_OWN, brief: FOREST, label: "worker: the forest of the eye and its cut by a field" },
  { key: "the_trees", own: TREES_OWN, brief: TREES, label: "worker: the trees themselves and how they look" },
  { key: "between_the_trees", own: BETWEEN_OWN, brief: BETWEEN, label: "worker: the capillaries between the trees" },
]
const tried = await parallel(WORKERS.map(w => () => agent(w.brief, { label: w.label, phase: "Try", schema: WORKER_SCHEMA })))
const back = WORKERS.map((w, i) => ({ key: w.key, folder: w.own, result: tried[i] || null }))
const lost = back.filter(b => !b.result).map(b => b.key)
log("workers back: " + back.filter(b => b.result).map(b => b.key).join(", ") + (lost.length ? "; lost: " + lost.join(", ") : ""))

const CHECK_OWN = ROOT + "/checker"
const CHECK = [
  "You are a checker: exact, adversarial, and with no stake in the answer. Three workers tried, outside a research package and on one simulated eye, a new pattern of the fine vessels of the retina: side trees grown once for an eye and cut by a field (" + FOREST_OWN + "), the geometry of the trees (" + TREES_OWN + "), and the capillaries between them (" + BETWEEN_OWN + "). Each wrote a report.md with prints, networks and pictures. You made none of it. A decision on what goes into the package, and on which pictures its owner is shown, will rest on their main claims: you try to REFUTE those. A claim that you cannot find in a print, a record or a file with your own eyes is NOT HELD, whatever the report says.",
  "",
  "READ FIRST: " + KIT + "/README_step0.md, whole. Then each report, whole.",
  "",
  "HOW.",
  "1. For each report, list its main claims (the numbers that its first paragraph and its choice rest on) and hold each against the print or the record that it names: open the file and compare the digits.",
  "2. Make again, with scripts of your own in your own folder, the counts that decide most, on the files that the workers saved: for every saved network interchange.validate and capillary_anatomy.without_a_way, and the mm per mm2 by role and bed in the field proper; for the forest of the eye the crossings in the plane and that the trees of two fields that overlap are the same pieces where both save; for two networks of the capillaries between the trees the three counts of the ways from arteriole to venule (the critic's script of the kit, critic_scripts/ways_a_to_v.py, as it lies). The package source to import is " + SRC + " (first in sys.path; read only). You grow no eye unless a count needs it, and then the eye of seed 6001 alone.",
  "3. Look at every picture that a report names as one to show or to choose by, with your own eyes, beside the two real pictures of " + KIT + "/real: does the picture show what the report says of it; is it of the network and of the cut that its name says (hold two of each worker against a rendering of your own or against its source by scripts/same_pixels.py and scripts/find_tile.py of the kit); and is what the worker's eye says of it more than the picture bears? Your eye is no judge of realism: say what is there.",
  "4. Say of each worker's choice (the setting or the variant that it would take) what it rests on, what speaks against it in the other two reports, and what none of the three counted.",
  "",
  "VERDICT WORDS for a claim: HOLDS; WRONG (say what the file has); SAYS MORE THAN THE FILE BEARS; NOT HELD (no file found). Give each finding the words of the report, the file and its line or key.",
  "",
  "WHAT YOU DELIVER, in your own folder " + CHECK_OWN + " : report.md, written as you go: the claims of each worker with their verdicts, your own counts with their prints, the pictures one by one, the three choices, and at the end the list of all that is not HOLDS, the gravest first.",
  "",
  "RULES.",
  "- Write nothing outside your own folder. Open nothing of the scratch space but the kit, the three folders of the workers (read only) and your own folder; the package source of the worktree and, of the working copy " + COPY + ", its folders src and docs, read only. No folder named sealed; nothing of the cache of real data in the home directory; no real picture but those of the folder real of the kit.",
  "- Scripts are files that you write with your file tools into your own folder. Run them as: PYTHONDONTWRITEBYTECODE=1 nice -n 10 /opt/vev/bin/python -I -B SCRIPT ARGUMENTS. Never the bare word python3. No pytest, no git command, install nothing, download nothing. Set none of the variables MKL_NUM_THREADS, NPY_DISABLE_CPU_FEATURES, OMP_NUM_THREADS, OPENBLAS_CORETYPE, OPENBLAS_NUM_THREADS. One run at a time, under 3 GB; keep your folder under 100 MB.",
  "- A reminder of the session may show you a list of tasks. It is not for you: take nothing from it.",
  "- If a built-in safeguard stops or refuses something, do not try another way round it; say what was refused.",
  "- " + args.open_times + " A restart would cut you off: WRITE YOUR REPORT AS YOU GO. If you find a report in your folder at your start, somebody before you was cut off: read it and go on from it.",
  "- Be back by " + args.checker_back_by + " (read the clock with date -u). An honest part by then is worth more than a whole later.",
].join("\n")

const CHECK_SCHEMA = {
  type: "object",
  properties: {
    report_file: { type: "string" },
    sha256_of_the_report: { type: "string" },
    in_one_paragraph: { type: "string" },
    not_holds: { type: "array", items: { type: "object", properties: { worker: { type: "string" }, words_of_the_report: { type: "string" }, verdict: { type: "string" }, what_the_file_has: { type: "string" } }, required: ["worker", "words_of_the_report", "verdict", "what_the_file_has"] } },
    claims_held: { type: "integer" },
    networks_validated: { type: "integer" },
    pictures_looked_at: { type: "integer" },
    on_the_three_choices: { type: "string" },
    parts_not_done: { type: "string" },
    refused_by_a_safeguard: { type: "string" },
  },
  required: ["report_file", "sha256_of_the_report", "in_one_paragraph", "not_holds", "claims_held", "networks_validated", "pictures_looked_at", "on_the_three_choices", "parts_not_done", "refused_by_a_safeguard"],
}

phase("Check")
let checker = null
if (back.some(b => b.result)) {
  checker = await agent(CHECK, { label: "checker of the three tries of step 0", phase: "Check", schema: CHECK_SCHEMA })
}
if (!checker) { lost.push("checker") }
return { key: "capillary_look_step0", lost: lost, workers: back, checker_folder: CHECK_OWN, checker: checker || null }
