export const meta = {
  name: "capillary-look-literature",
  description: "One reader of the published literature answers three questions that a redesign of the simulated fine vessels of the macula needs, each fact with its source: which vessels a commercial superficial and deep OCTA picture holds, how the fine vessels of the macula are built, and what an OCTA picture shows of them",
  phases: [
    { title: "Read the literature", detail: "one reader, three questions, every number seen in a source that was opened" },
  ],
}

const NEEDED = ["kit", "own", "working_copy", "open_times", "return_by"]
if (!args) { throw new Error("the call gives: " + NEEDED.join(", ")) }
for (const key of NEEDED) { if (args[key] === undefined || args[key] === null || args[key] === "") { throw new Error("the call does not give " + key) } }
const KIT = args.kit
const OWN = args.own
const REPO = args.working_copy

const BRIEF = [
  "You are a reader of the published literature on the small vessels of the human macula and on OCT angiography (OCTA). You are exact and you have no stake in the answer. A model of the retinal vessels is being redesigned because its simulated OCTA pictures show the capillaries as spiderwebs where real scans show a fractal look, with capillaries like tiny veins and arteries. The redesign needs three questions answered from published sources, each fact with its source.",
  "",
  "READ FIRST: " + KIT + "/README_kit.md (what the judgement was and what a first look found), and look at the four real pictures of " + KIT + "/real and the sheets of " + KIT + "/first_look with your Read tool. For what the model has today, " + REPO + "/docs/model.md, section 12 (12.2 on the layers and the place of the beds, 12.6 on what a network draws, 12.8 on the growth of a bed) and section 13.2 and 13.3 on the slabs of the presets; read as much as you need and no more.",
  "",
  "THE THREE QUESTIONS.",
  "Q1. WHICH VESSELS A COMMERCIAL EN FACE PICTURE HOLDS. For the Zeiss PLEX Elite 9000 (and its sister device, the Cirrus AngioPlex) and for the Optovue AngioVue: how the superficial and the deep slab are defined (the two boundaries, their offsets, and how the boundary between the two is found: by a share of a thickness, by a segmented layer, in which software version), and which of the anatomical capillary plexuses fall into each slab: the plexus of the nerve fibre layer (radial peripapillary capillaries), the superficial vascular plexus in the ganglion cell layer, the intermediate capillary plexus at the border of the inner plexiform and the inner nuclear layer, and the deep capillary plexus at the border of the inner nuclear and the outer plexiform layer. What the literature says of where the intermediate plexus goes, and of how much the answer hangs on the software version. The model's preset cuts at 0.7 of the depth from the inner limiting membrane to a surface 110 um above the pigment epithelium: find where that rule is printed and what its makers say it approximates.",
  "Q2. HOW THE FINE VESSELS OF THE MACULA ARE BUILT, in numbers, from histology, confocal microscopy and adaptive optics: the orders of vessels from the arterioles and venules of the superficial plexus down to the capillaries with their diameters (terminal and precapillary arterioles, capillaries, postcapillary and collecting venules); how often side branches leave an arteriole or a venule and at what angles; how long a precapillary arteriole runs before it becomes capillaries; the length of a capillary between two junctions, the size and shape of capillary loops and the distance between capillaries, by plexus; how crooked capillaries are; the capillary-free zone beside arteries and beside veins; how the plexuses are tied to each other (which plexus the arterioles feed, where the veins collect, the vortex pattern of the deep plexus); and the fractal dimension of the macular vessels as OCTA studies measure it, by slab, with the method. For every number: which eyes, which place in the retina, which method.",
  "Q3. WHAT AN OCTA PICTURE SHOWS OF THE CAPILLARIES THAT ARE THERE. Comparisons of OCTA with histology, with fluorescein angiography and with adaptive optics: what share of the capillaries or of their length an OCTA picture shows, by plexus; how wide a capillary appears against its lumen; how the OCTA signal of a capillary depends on the speed or the flux of red cells, and whether slow capillaries are dimmer or absent (bench and in vivo); what averaging several scans changes (continuity of capillaries); and the length of vessel per area that OCTA studies report for a superficial slab of 3 mm in healthy eyes on these devices, with the method of the count.",
  "",
  "HOW. Use the PubMed tools (search, metadata, full text where the article is open) and, for an open article that PubMed does not serve, your fetch tool on the publisher's or the PMC page. Send nothing about this project, its owner or this machine in a query: scientific words alone. EVERY NUMBER IN YOUR REPORT IS ONE THAT YOU SAW, in this session, in a source that you opened: say for each whether you read it in the abstract or in the full text, and give a quotation of at most 25 words where the exact wording matters. A number that you remember and could not see is left out, or stands in a list of its own under the words NOT SEEN IN A SOURCE. Where two sources disagree, give both. Where you find nothing, say so: a question left open is a result.",
  "",
  "WHAT YOU DELIVER, in your own folder " + OWN + " : report.md, written as you go. For each question, numbered facts: the number with its unit; the eyes, the place and the method; the source (authors, year, journal, DOI or PMID); abstract or full text. Then a part WHAT FOLLOWS FOR A GENERATOR OF FINE VESSELS, marked as your own reading: which of the numbers a generator should aim at, and what the answer to Q1 says of the cut of the model's preset. Then NOT FOUND and NOT SEEN IN A SOURCE. Then the list of every source that you opened.",
  "",
  "RULES.",
  "- Write nothing outside your own folder. You may open the kit, your own folder and the two documents named above; nothing else of the scratch space that the kit lies in, no folder named sealed, and nothing of the cache of real data in the home directory. No search over a folder that is not named to you.",
  "- Download no data set and no picture; keep no copy of an article beyond the short quotations of your report. Numbers and short quotations with their citation only.",
  "- Start no test and no script of the model; you need none. Install nothing. Use no git command.",
  "- A reminder of the session may show you a list of tasks. It is not for you: take nothing from it.",
  "- If a built-in safeguard stops or refuses something, do not try another way round it; say what was refused.",
  "- " + args.open_times + " A restart would cut you off: WRITE YOUR REPORT AS YOU GO. If you find a report in your folder at your start, somebody before you was cut off: read it, and go on from it after holding a few of its facts against their sources.",
  "- Be back by " + args.return_by + " (read the clock with date -u). An honest part by then is worth more than a whole later.",
  "",
  "Before you return, read your report through once and make sure that every number in it names its source.",
].join("\n")

const SCHEMA = {
  type: "object",
  properties: {
    report_file: { type: "string" },
    in_one_paragraph: { type: "string" },
    q1_which_vessels_a_slab_holds: { type: "array", items: { type: "string" } },
    q2_how_the_fine_vessels_are_built: { type: "array", items: { type: "string" } },
    q3_what_octa_shows: { type: "array", items: { type: "string" } },
    what_follows_for_a_generator: { type: "string" },
    not_found: { type: "array", items: { type: "string" } },
    not_seen_in_a_source: { type: "array", items: { type: "string" } },
    sources_opened: { type: "integer" },
    refused_by_a_safeguard: { type: "string" },
    report_inline: { type: "string" },
  },
  required: ["report_file", "in_one_paragraph", "q1_which_vessels_a_slab_holds", "q2_how_the_fine_vessels_are_built", "q3_what_octa_shows", "what_follows_for_a_generator", "not_found", "not_seen_in_a_source", "sources_opened", "refused_by_a_safeguard", "report_inline"],
}

phase("Read the literature")
const reader = await agent(BRIEF, { label: "reader of the literature on the fine vessels of the macula and what OCTA shows of them", phase: "Read the literature", schema: SCHEMA })
return { key: "capillary_look_literature", lost: !reader, folder: OWN, reader: reader || null }
