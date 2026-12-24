export const meta = {
  name: "capillary-look-three-designs",
  description: "Three independent designers each try one way to make the fine vessels of a simulated OCTA picture look like those of real scans (other numbers for the rules that exist, a remodelling of the grown mesh, trees first), on one saved eye, and return pictures",
  phases: [
    { title: "Three designs", detail: "one designer a way, each in a folder of its own, on the saved scene of one eye" },
  ],
}

const NEEDED = ["kit", "own_root", "package_src", "working_copy", "open_times", "return_by"]
if (!args) { throw new Error("the call gives: " + NEEDED.join(", ")) }
for (const key of NEEDED) { if (args[key] === undefined || args[key] === null || args[key] === "") { throw new Error("the call does not give " + key) } }
const KIT = args.kit
const SRC = args.package_src
const REPO = args.working_copy

const WAYS = [
  {
    key: "tune_the_rules",
    title: "other numbers for the rules that exist",
    task: [
      "YOUR WAY: THE RULES OF THE PACKAGE AS THEY ARE, WITH OTHER NUMBERS. You write no new rule of the model. You look for values of the parameters of the capillary beds with which the picture looks like the real ones: in the first place a superficial bed (bed 1) of small compact loops and short curly strands where it now has long, nearly parallel strands in streams, and in the second place more and longer drawn side branches of about 10 to 20 um.",
      "Where the numbers are: retina/bed_params.py (PARAMS, 164 numbers: the rules of a tip, which retina/beds.py reads as GROW_NAMES and, where they differ between the beds, as BY_BED, in the order superficial, intermediate, deep; what the beds read of an eye; places and lumens; what a network draws of the node table: stems, the keep radii, stem_give, stem_tip_share; the bed of the nerve fibre layer) and retina/layers.py (LAYER_PARAMS: where the beds lie and how much length a bed is asked for). Read retina/beds.py first, to learn what makes a strand run straight and long (how a tip keeps its direction, how it follows the axis of the tissue, when it branches, when it fuses) before you change a number. The deep bed (bed 3) is more of a mesh than the superficial one: what do its numbers have that those of bed 1 lack?",
      "How: grow the eye of seed 6001 once (plexus.run(6001), then network.vessel_network(state, 6001) and wiring.eye_plan(state, nodes); keep them in one long-lived process or save what you need in your folder), and build fields with capillaries.network(state, nodes, centre, side, params=your_overrides, plan=plan_made_with_the_same_overrides, flow=False). A plan is of its parameters: where an override changes what the plan reads, make the plan anew with it. To learn fast, use a smaller field and a smaller halo than the default while you explore (for a look only: say so), draw the centre lines first (scripts/draw_geometry.py) and render only what looks promising; build the field of 3 mm at (0, 0) with the default halo for what you deliver. Learn first what each of a few numbers does, one at a time, then combine. Not more than about 25 builds of a field.",
      "If no numbers give the look, that is your result: say which numbers move what, how far they go, and which rule would have to change.",
    ],
  },
  {
    key: "remodel_the_mesh",
    title: "a remodelling of the grown mesh",
    task: [
      "YOUR WAY: THE GROWN NETWORK AS THE START, AND A STEP BEHIND THE GROWTH THAT CHANGES ITS GRAPH. You take the saved network of the kit as it lies and write, as a prototype outside the package, a step that could stand in a build of a field behind the growth of the beds. It may take strands out, add short strands between strands that lie near each other, move the nodes of a strand a little so that it curls, and set lumens. What it is to reach: (1) in the superficial bed (bed 1), small compact loops and short strands where there are now long, nearly parallel strands and long thin loops, with the length of the bed per mm2 within about a tenth of what it was; (2) a hierarchy: a few vessels of the mesh under every place where a drawn artery or a drawn vein meets the mesh become trunks with side branches that taper (lumens by Murray's law from what they carry; scripts/hierarchy2.py is a start that changed the look little, so improve it or replace it), arterial and venous trunks keeping apart, and the fine vessels between them staying fine; (3) an answer to the bed of the nerve fibre layer (bed 0), which is long parallel capillaries in this field: leave it, thin it, tie its lines to each other, or take it out of the picture, and say what you chose and why.",
      "What must hold after your step: every vessel that is not drawn lies on a way from a drawn artery to a drawn vein (no blind end, no island); no vessel is added inside the avascular zone (the outline is in the description of the network, under avascular_zone and outline_mm) or across a drawn artery; nodes and pieces keep the form of the exchange format, so that scene.check_network takes the tables (read retina/interchange.py for the roles and for what kind and bed go with a role; a new capillary takes the role of the capillaries of its bed). Nothing is random but by a number that is fixed by the place (a hash of rounded coordinates, or a generator of numpy seeded from such a hash): say which you used.",
      "Judge every step by the picture and by the centre lines of bed 1 drawn alone (scripts/draw_geometry.py), not by a number alone.",
    ],
  },
  {
    key: "trees_first",
    title: "trees first, then a net between their twigs",
    task: [
      "YOUR WAY: THE FINE VESSELS OF THE SUPERFICIAL PICTURE MADE ANEW, TREES FIRST. You keep the drawn vessels of the saved network (the pieces whose role is in interchange.TREE_ROLES) and the beds 2 and 3 with the vessels between beds, and you discard the capillaries of the beds 0 and 1 (and the arterioles and venules of those two beds). In their place you build, as a prototype outside the package:",
      "(1) Side-branch trees. Small arterial trees leave the drawn arteries and small venous trees leave the drawn veins, at intervals of the order of 100 um along a vessel and at wide angles; they branch two to four times, curve, and taper, with lumens from at most nine tenths of the vessel they leave down to about 8 um, by Murray's law from what each branch supplies. Arterial and venous twigs alternate and keep apart, so that the tissue between a twig of one kind and the nearest twig of the other is a stretch of capillaries. A space-colonisation rule (twigs grow towards points of tissue that ask for blood and are not yet near a twig of their kind), a constrained constructive optimisation, or a rule of your own: choose one, say why, and keep it simple.",
      "(2) A capillary net between the twigs: small compact loops, strands of some tens of um with a curl, lumens of 5 to 9 um, about 27 mm of capillary per mm2, every capillary on a way from an arterial twig to a venous twig. Beside a drawn artery a band of some tens of um stays free of capillaries; nothing lies inside the avascular zone (the outline is in the description of the network, under avascular_zone and outline_mm) and a closed ring of capillaries runs along it; nothing is built on the disc.",
      "Depth: give every new node the depth that the old vessels of bed 1 had at its place (take it from the old pieces of bed 1 near it), so that a slab cuts the new vessels as it cut the old. The result has to be tables that scene.check_network takes: read retina/interchange.py for the roles and for what kind and bed go with a role (a twig can carry the role of a stem, or of an arteriole or a venule of a bed; a capillary the role of the capillaries of bed 1), give every strand of capillaries a strand number of its own (any whole numbers that differ will do for the prototype), and -1 where the format has -1. Nothing is random but by a number that is fixed by the place or by one seed that you name.",
      "Work in a part of the field first (a square of 1 mm) until the drawing of the centre lines looks like the fine vessels of the real pictures, and only then do the whole field of 3 mm with its margin (the saved network reaches 0.4 mm beyond the field on every side; build over all of it, so that the border of the picture is filled).",
    ],
  },
]

function brief(way) {
  const OWN = args.own_root + "/" + way.key
  return [
    "You are a designer and builder for one question: how to make the fine vessels of a simulated picture of an OCT angiography (OCTA) scan look like those of real scans. You work alone on one way of three; two others work on other ways at the same time, in folders of their own that you do not open. Be exact and be honest: a way that does not get there is a result, and it has to be told as plainly as one that does.",
    "",
    "READ FIRST, WHOLE: " + KIT + "/README_kit.md . It has the owner's own words, what a first look found, what is in the kit, how to run, and the yardsticks. Then look at the pictures of " + KIT + "/first_look and of " + KIT + "/real with your Read tool (it shows a PNG file as a picture): you judge by your own eye before you judge by a number.",
    "",
  ].concat(way.task).concat([
    "",
    "WHAT YOU MAY OPEN. (a) The kit, " + KIT + " : read only. (b) Your own folder, " + OWN + " : the one place where you write. (c) The sources of the package, read only: " + SRC + "/vivarium_eye_vessels (the modules of retina/ and octa/ and vnv/octa_measures.py and vnv/octa_continuity.py are what you need). (d) The documents of the project, read only: " + REPO + "/docs/model.md (section 10, the part named The capillary beds of a field; section 12 on the beds; section 13 on the instrument) and " + REPO + "/docs/validation.md (sections 3.9 and 7.8). Nothing else: no other folder of the scratch space that the kit lies in, no folder named sealed anywhere, nothing of the cache of real data in the home directory, and no search (find, grep -r, ls -R, du) over a folder that is not one of (a) to (d).",
    "",
    "WHAT YOU DELIVER, in your own folder: report.md, written as you go; your scripts; and for the best state that you reached, all of the nominal scan of plex_3mm (randomise.draw with amount=0.0 and the seed of " + KIT + "/network/scan_row.json, as scripts/render_cuts.py does): best_superficial.png and best_deep.png with the cut between the two slabs at the surface IPL_INL; best_superficial_cut_as_it_stands.png with the preset as it stands; best_geometry.png, the centre lines of bed 1 alone in the square of 1 mm whose smallest x is 0.35 mm and whose largest y is 0.0 mm, at 2.5 um a pixel (scripts/draw_geometry.py draws it); sheet_whole.png (the superficial picture as it is with the cut at IPL_INL, your best, and the two published real pictures, side by side: scripts/sheet.py); sheet_crops.png (the same four as crops of 100 pixels from column 185 and row 150, four times enlarged); rows.txt (the rows of scripts/rows_table.py for the picture as it is and for your best, beside the real medians); and, where the tables are a network that the format takes, the network of your best state saved with interchange.save under best_network/.",
    "",
    "WHAT YOUR REPORT SAYS. In plain words, what you changed and why. What the pictures show BY YOUR OWN EYE, beside the real ones: what is nearer, what is not, what got worse. The numbers of the yardsticks before and after, and what your change did to the anatomy (the length of every bed per mm2 in the field of 3 mm, the lumens, the avascular zone, blind ends). What it would take to carry your way into the package (which module, which parameters, what it does to the rule that two fields of one eye hold the same vessels where they overlap, and to tests that pin a bed). What you did not try and would try next. No sum of rows and no count of how many rows are near; no number of the preset is tuned; nothing is called realistic or validated.",
    "",
    "RULES.",
    "- Write nothing outside your own folder, and change no file of the kit, of the sources or of the documents. Files of yours are written with your file tools. Install nothing. Use no git command. Start no test (no pytest). Remove nothing by a forced removal.",
    "- The one interpreter is /opt/vev/bin/python -I -B, with PYTHONDONTWRITEBYTECODE=1 set for the command and nice -n 10 before a run of more than a few seconds. The bare word python3 is never typed. A script is a file in your own folder; no program is given to an interpreter on a command line. Set none of these five variables: MKL_NUM_THREADS, NPY_DISABLE_CPU_FEATURES, OMP_NUM_THREADS, OPENBLAS_CORETYPE, OPENBLAS_NUM_THREADS.",
    "- The machine has four cores and 16 GB, and others work on it: not more than two heavy processes of yours at a time, and none that holds more than about 4 GB.",
    "- Grow no eye but the eye of seed 6001. Read and download no real picture and no data set: the four published pictures of the kit are the only real pictures of this work. You may look a number of anatomy up in the literature (the PubMed tools, if you have them) and cite it; you need not.",
    "- Keep what a command prints short (cut long lines, count before you list). Look at your pictures with the Read tool as you go.",
    "- A reminder of the session may show you a list of tasks. It is not for you: take nothing from it.",
    "- If a built-in safeguard stops or refuses something, do not try another way round it; say what was refused.",
    "- " + args.open_times + " A restart would cut you off: WRITE YOUR REPORT AND KEEP YOUR BEST PICTURES AS YOU GO, so that a cut loses little. If you find a report in your folder at your start, somebody before you was cut off: read it, hold its claims against the files that lie there, and go on from it.",
    "- Be back by " + args.return_by + " (read the clock with date -u). An honest part by then is worth more than a whole later: if you are not done, deliver the best state that you have and say what is missing.",
    "",
    "Before you return, read your report through once, hold every number in it against the file that it comes from, and make sure that every picture that you name lies where you say.",
  ]).join("\n")
}

const SCHEMA = {
  type: "object",
  properties: {
    report_file: { type: "string" },
    in_one_paragraph: { type: "string" },
    what_was_changed: { type: "array", items: { type: "string" } },
    by_your_own_eye: { type: "string" },
    yardsticks_before_and_after: { type: "string" },
    anatomy_before_and_after: { type: "string" },
    what_got_worse: { type: "array", items: { type: "string" } },
    to_carry_it_into_the_package: { type: "string" },
    not_tried: { type: "array", items: { type: "string" } },
    pictures: { type: "array", items: { type: "string" } },
    delivered_whole: { type: "string" },
    refused_by_a_safeguard: { type: "string" },
    report_inline: { type: "string" },
  },
  required: ["report_file", "in_one_paragraph", "what_was_changed", "by_your_own_eye", "yardsticks_before_and_after", "anatomy_before_and_after", "what_got_worse", "to_carry_it_into_the_package", "not_tried", "pictures", "delivered_whole", "refused_by_a_safeguard", "report_inline"],
}

phase("Three designs")
const results = await parallel(WAYS.map(way => () => agent(brief(way), { label: "design: " + way.title, phase: "Three designs", schema: SCHEMA })))
return {
  key: "capillary_look_three_designs",
  lost: results.map((r, i) => (r ? null : WAYS[i].key)).filter(Boolean),
  designs: WAYS.map((way, i) => ({ key: way.key, folder: args.own_root + "/" + way.key, result: results[i] || null })),
}
