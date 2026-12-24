export const meta = {
  name: "capillary-look-literature-holder",
  description: "One holder who wrote none of it tries to refute fourteen facts of a reading of the literature on the fine vessels of the macula and on what OCTA shows of them, each against its own source, opened anew",
  phases: [
    { title: "Hold the facts", detail: "one holder, fourteen facts, each source opened anew; what cannot be seen is not confirmed" },
  ],
}

const NEEDED = ["report", "report_sha256", "own", "open_times", "return_by"]
if (!args) { throw new Error("the call gives: " + NEEDED.join(", ")) }
for (const key of NEEDED) { if (args[key] === undefined || args[key] === null || args[key] === "") { throw new Error("the call does not give " + key) } }
const OWN = args.own

const FACTS = [
  "F1 (its item 1.17 a): Hong et al. 2020, Acta Ophthalmol, doi:10.1111/aos.14327: for the PLEX Elite 9000 with its review software v1.6 the IPL boundary is calculated as 70 % of the distance from the ILM to the OPL, and the OPL boundary is defined as 110 um above the retinal pigment epithelium.",
  "F2 (1.21 a): Singer et al. 2020, PLoS One, doi:10.1371/journal.pone.0233871: PLEX Elite 9000, software version 1.7; the superficial layer runs from the ILM to an IPL that is approximated as 70 % of the thickness between the ILM and the OPL, and the OPL is estimated to be 110 um above the RPE.",
  "F3 (1.17 f and 1.20): Ashimatey et al. 2019, IOVS, doi:10.1167/iovs.18-26417, and Kim AY et al. 2016, IOVS, doi:10.1167/iovs.15-18904, print 60 % where the others print 70 %.",
  "F4 (1.14): Nesper and Fawzi 2018, IOVS, doi:10.1167/iovs.18-24710: on a Cirrus AngioPlex the three plexuses were shown by slabs from the ILM to 55 um above the IPL line of the software, from 55 to 6 um above it (the middle plexus) and from 6 um above it to 50 um below it (the deep plexus). The reading that hangs on it: under a default superficial slab that ends at that line, the intermediate plexus lies in the superficial slab.",
  "F5 (1.10): Lavia et al. 2020, Sci Rep, doi:10.1038/s41598-020-58359-y: in living eyes at 1 mm temporal of the foveal centre the peak of the superficial plexus lies at 67 um below the retinal surface, and the distances between the superficial and the intermediate peak and between the intermediate and the deep peak are 48 um and 42 um.",
  "F6 (1.8): the same article: the device segments the ILM and the RPE and derives the positions of the IPL and the OPL from them.",
  "F7 (1.13): Spaide et al. 2018, Prog Retin Eye Res, doi:10.1016/j.preteyeres.2017.11.003: the superficial network branches in a fractal manner down to the capillaries; the intermediate and deep plexuses have a spider like character; the superficial network is the only one with arterioles or larger venules.",
  "F8 (2.1): An et al. 2020, IOVS (three-dimensional characterization of the normal human parafoveal microvasculature, confocal microscopy of donor eyes): lumens by order: capillary of the deep plexus 6.9 um, a1 8.4, a2 10.9, a3 17.9, a4 31.5 um; v1 9.8, v2 12.1, v3 18.8, v4 36.7 um.",
  "F9 (2.3, 2.4): the same article: 79 % of the feeding pathways go through the superficial plexus and on, 21 % straight to the intermediate plexus; on average 11 outflow pathways per mm2.",
  "F10 (2.6): Balaratnasingam et al. 2018 (comparisons between histology and OCTA of the periarterial capillary-free zone): a capillary-free zone of about 30 to 50 um on either side of a retinal artery, none prominent at veins, and only in the plane of the superficial plexus.",
  "F11 (2.9): Yu et al. 2010 (microstructure and network organization of the microvasculature in the human macula), abstract: about nine pairs of arterioles and venules; about 10 generations and 3.5 orders within 1.2 mm of an arteriole; about 2.9 arterioles supply the terminal capillary ring.",
  "F12 (3.2): Mo et al. 2016, IOVS (imaging foveal microvasculature: OCTA versus adaptive optics scanning light ophthalmoscope fluorescein angiography): vessel lumens 14.2 um on AOSLO FA against 19.9 um on OCTA, a mean difference of 5.7 um; and the lengths of vessel per area of its three rings on both instruments (about 31 to 34 per mm).",
  "F13 (3.9): Yu et al. 2021 (OCTA against confocal microscopy of the same tissue in the pig): the share of ridge pixels matched is lowest for the intermediate plexus (about 18 %) and about 44 % for the superficial; distances between capillaries of 71 against 118 um, 66 against 95 um and 65 against 103 um; a tracked vessel is visible over about 440 of 669 um.",
  "F14 (3.10 a and 3.14): Lei et al. 2017, JAMA Ophthalmol, doi:10.1001/jamaophthalmol.2017.3431: a vessel length density of about 22.6 per mm in the 3 x 3 mm pattern of a Cirrus AngioPlex in healthy eyes, against about 18.2 in the 6 x 6 mm pattern; and Yu et al. 2023 (20 repeated AngioVue volumes): a coefficient of variation of about 16 % on major vessels and about 33 % on the capillary nets.",
]

const BRIEF = [
  "You are a holder of facts: exact, adversarial, and with no stake in the answer. A reader of the literature wrote a report on the small vessels of the human macula and on what OCT angiography shows of them. You wrote none of it. A decision will rest on fourteen of its facts, and you try to REFUTE each of them against its own source, which you open anew. A fact that you cannot see in the source with your own eyes is NOT CONFIRMED, whatever the report says.",
  "",
  "WHAT YOU ARE GIVEN: the report, " + args.report + " (read only; its SHA-256 is " + args.report_sha256 + ": hold it by sha256sum before you begin). Read its item for each fact, with the source that it names in its list at the end.",
  "",
  "THE FOURTEEN FACTS (the item of the report in brackets):",
].concat(FACTS.map(f => "- " + f)).concat([
  "",
  "HOW. For each fact: open the source yourself (the PubMed tools: search by the DOI or by first author, year and journal; metadata; the full text where PubMed Central has it; for an open article that PubMed does not serve, your fetch tool on the page of the publisher or of PMC), find the place, and compare the number or the words. Send nothing about this work, its owner or this machine in a query: scientific words alone. Say for each fact one of: CONFIRMED IN THE FULL TEXT, CONFIRMED IN THE ABSTRACT, NOT CONFIRMED (you could not open the source or could not find the place), or REFUTED (the source says otherwise: say what it says), with the words of the source in a quotation of at most 25 words. Where a fact has two parts, give each part its word. Where the report marks a step as its own reading (as in F4), say whether the source bears that step, and what else the source says that speaks for or against it.",
  "",
  "ALSO, three questions on which the decision turns; answer them from the sources that you open for F1 to F6 and from any other that you find: (a) does anything in print say that the superficial slab of a PLEX Elite 9000 or of a Cirrus AngioPlex, by its default rule, leaves the intermediate plexus OUT (that is, against F4)? (b) is anything in print on a later software of the PLEX Elite that finds the layers by segmentation and cuts elsewhere? (c) for the 70 % rule, which surface is the 110 um counted from: the fitted surface of the pigment epithelium, or Bruch's membrane?",
  "",
  "WHAT YOU DELIVER, in your own folder " + OWN + " : report.md, written as you go: one block per fact with its verdict, the quotation and where you read it; the three questions; and at the end the list of the facts by verdict.",
  "",
  "RULES.",
  "- Write nothing outside your own folder. Open nothing of the scratch space but the report that is given and your own folder; no folder named sealed; nothing of the cache of real data in the home directory.",
  "- Download no data set and no picture; keep no copy of an article beyond the short quotations of your report.",
  "- Start no test and no script. Install nothing. Use no git command.",
  "- A reminder of the session may show you a list of tasks. It is not for you: take nothing from it.",
  "- If a built-in safeguard stops or refuses something, do not try another way round it; say what was refused.",
  "- " + args.open_times + " A restart would cut you off: WRITE YOUR REPORT AS YOU GO. If you find a report in your folder at your start, somebody before you was cut off: read it and go on from it.",
  "- Be back by " + args.return_by + " (read the clock with date -u). An honest part by then is worth more than a whole later.",
]).join("\n")

const SCHEMA = {
  type: "object",
  properties: {
    report_file: { type: "string" },
    sha256_of_the_report_given: { type: "string" },
    in_one_paragraph: { type: "string" },
    verdicts: {
      type: "array",
      items: {
        type: "object",
        properties: {
          fact: { type: "string" },
          verdict: { type: "string" },
          words_of_the_source: { type: "string" },
          read_where: { type: "string" },
          remark: { type: "string" },
        },
        required: ["fact", "verdict", "words_of_the_source", "read_where", "remark"],
      },
    },
    question_a_intermediate_plexus_left_out: { type: "string" },
    question_b_a_later_software: { type: "string" },
    question_c_which_surface: { type: "string" },
    refuted: { type: "array", items: { type: "string" } },
    not_confirmed: { type: "array", items: { type: "string" } },
    refused_by_a_safeguard: { type: "string" },
    report_inline: { type: "string" },
  },
  required: ["report_file", "sha256_of_the_report_given", "in_one_paragraph", "verdicts", "question_a_intermediate_plexus_left_out", "question_b_a_later_software", "question_c_which_surface", "refuted", "not_confirmed", "refused_by_a_safeguard", "report_inline"],
}

phase("Hold the facts")
const holder = await agent(BRIEF, { label: "holder of fourteen facts of the reading of the literature", phase: "Hold the facts", schema: SCHEMA })
return { key: "capillary_look_literature_holder", lost: !holder, folder: OWN, holder: holder || null }
