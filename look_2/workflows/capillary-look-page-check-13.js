export const meta = {
  name: "capillary-look-page-check-13",
  description: "Four checkers who made none of it, each apart from the others, hold two blocks that are to go onto the owner's progress page against the eight readers' reports, the helpers' reports, the keys, the records and the pictures: one the text of the first block, which was rewritten after an earlier check, one the sentences on the readers of the second block, one the second block as its owner would read it with its numbers, one the plates of both",
  phases: [
    { title: "Check", detail: "four checkers in parallel: the rewritten text of block 1 against the findings of the check before and the reports, the sentences of block 2 against four readers' reports, block 2 as the owner reads it with every number, and the five plates of both blocks against the pictures" },
  ],
}

const NEEDED = ["kit", "own", "open_times", "return_by"]
if (!args) { throw new Error("the call gives: " + NEEDED.join(", ")) }
for (const key of NEEDED) { if (args[key] === undefined || args[key] === null || args[key] === "") { throw new Error("the call does not give " + key) } }
const KIT = args.kit
const OWN = args.own

const HEAD = [
  "You are a checker: exact, adversarial, and with no stake in the answer. The owner of a research project follows the work on one page. Two blocks are to go onto that page. They tell the owner what eight independent readers found when they compared versions of one simulated eye with real pictures, blind, what three helpers found about one idea, and what the coordinator of the work does next. You made none of it and you know none of the people. You try to find what is WRONG in a block, what says MORE THAN ITS RECORD BEARS, and what the owner, who is no expert in this, would MISREAD. A statement whose record you cannot find is NOT FOUND, whatever the block says. The one who wrote the blocks has been wrong about such pictures several times in five days, and a first draft of one of the two blocks was found by three checkers today to say more than its records bear in about forty places: do not take a sentence on trust.",
  "",
  "WHAT YOU ARE GIVEN: the kit " + KIT + " (read only). Read its README_page_check_13.md first, whole: it says what the two blocks are, who is who (the blocks number the readers otherwise than their reports do, and use plain names where the reports use letters, and the same letter means another picture in each of the four comparisons), what is in the kit, the nine rules that the blocks have to keep, and the four verdicts. You may also open, read only, the four kits as the readers had them: the folders look6_reader_kit, look7_reader_kit, look8_reader_kit and look9_reader_kit beside the kit in its parent folder. You open a picture with your file tool that reads pictures. Files of text may have long lines: read them in parts if your tool asks for it.",
].join("\n")

const PARTS = {
  text_1: [
    "YOUR PART: THE TEXT OF BLOCK 1, A SECOND CHECK. All of block_1/section.html but its three plates: its heading and every paragraph (In short; How it was done; The changes one at a time; Trees against net; The eye's own vessels drawn down to 15; What all four still miss; What the three helpers found; The pictures that this page shows as today's; What came of it; and the last paragraph, What this reading is, and is not). The plates are another checker's. Block 2 is other checkers'; you read it only to see what the section above is that block 1 points to.",
    "",
    "WHAT HAPPENED BEFORE: three checkers read a first draft of this block today (block_1_before_check_12/section.html). Their reports are in check_12: claims.report.md (14 findings, riders on sentences that hold, 13 things missing), owner.report.md (18 findings, 11 things missing) and pictures.report.md (its findings 1, 2, 3 and 3A touch the text as well). The block was then rewritten. Three paragraphs of the draft were taken out of block 1 on purpose (The two layers in numbers; What I do now; What is being read now): their matter now stands in block 2, which another checker holds; for a finding on one of those three paragraphs say only TAKEN OUT.",
    "",
    "YOUR ORDER: (1) Read check_12/claims.report.md and check_12/owner.report.md whole, and the findings 1 to 3A of check_12/pictures.report.md. (2) Read the reports of Readers 7 to 10 (their parts 2 to 4 with most care), the keys of the fourth and the fifth comparison, and of each of the three helpers' reports its first lines and its list of what must not be said. (3) Go through EVERY finding of the twelfth check that touches the text of block 1, the things missing and the riders among them, one by one, and say of each: MENDED (the rewrite now says no more than the record), MENDED IN PART (say what is left), NOT MENDED, or TAKEN OUT (the sentence is gone). Where the checker gave a wording that would hold and the rewrite took another, hold the rewrite's wording against the record yourself. (4) Then go through the rewrite sentence by sentence and give one of the four verdicts of the README to every sentence that is NEW or CHANGED against the draft before, and to every phrase in quotes that is new: is it in the report of the reader named, of the letter that the plain name stands for, in the layer that the sentence says, written blind or after the key as the sentence says, and is it used in the sense that its reader meant; does a cut take a cost, a limit or a reserve away. A mend can bring a new fault: look for that above all. (5) The heading and the paragraph In short: does each clause follow from the paragraphs below it and from the reports. (6) Every item of what Readers 7 to 10 would NOT let the coordinator say, and of what the helpers say must not be said: kept, in the letter and in what the block suggests. (7) The last sentence of the block says that the section was checked twice and that what the checks found is mended: say plainly whether that sentence can stand, and what has to be mended first for it to be true.",
  ].join("\n"),
  text_2: [
    "YOUR PART: THE SENTENCES ON THE READERS IN BLOCK 2, A FIRST CHECK. Of block_2/section.html: its heading, and the paragraphs that begin with the words In short, How it was done, The camera alone, The vessels, and The layer. The paragraphs on what the two layers hold, on the package's measures, on what the coordinator does now, Yours to say and the last paragraph are another checker's, and so are the plates.",
    "",
    "YOUR ORDER: (1) Read the reports of Readers 11 to 14 whole, the parts written after the key with most care, then the keys of the sixth and the seventh comparison. (2) Then go through your part of the block sentence by sentence. For every sentence that says what a reader found, said, ordered or could not tell, what both or all four found, what was tried, or what a thing is: find the record, and give one of the four verdicts. (3) Take special care with: who is named for a finding (both; each of the two; all four; neither): is it true of EVERY reader named, by that reader's own report; which version, which layer and which way of showing a finding is of; the steps (clear, small, cannot tell) and the places in an order (nearest, behind); the letters, which mean other pictures in each comparison; what each change and each setting of the camera is said to be, against the keys (how wide the beam, which of two strengths, what the stems are, what everything together holds); whether a finding that a reader wrote BLIND is given as blind and one written after the key as after the key; and every phrase in quotes that is cut out of a longer sentence: does the cut, or the sentence that the block builds round it, change what its reader meant, or take a cost, a limit or a reserve away. (4) For each change of the vessels and each setting of the camera: is the gain or the loss laid on the right change, and did the reader who is named see THAT change by itself, or only a version that holds it together with others. (5) The sentences that look back to Readers 7 to 10 (the two steps of the section below; that four readers have each had the depth by itself): against the reports of Readers 7 and 8 and block 1. (6) The heading and the paragraph In short: does each clause follow from the paragraphs below it and from the four reports; is the sentence on the layer no more than each of the four says; is the last quote (what is missing) used as its reader meant. (7) Every item of what Readers 11 to 14 would NOT let the coordinator say: kept, in the letter and in what the block suggests; and are the sentences that each WOULD let it say told in substance. (8) What is missing: a finding of a reader that goes against a sentence of the block and that the block does not tell.",
  ].join("\n"),
  owner_2: [
    "YOUR PART: BLOCK 2 AS A WHOLE, as its owner reads it, EVERY NUMBER of it, and, sentence by sentence, the paragraphs that no other checker has: What the two layers hold, by my count; The package's measures on the two layers, row by row; What I do now; Yours to say; and the last paragraph (What this reading is, and is not). And the two blocks together: do they agree with each other.",
    "",
    "YOUR ORDER: (1) READ block_2/section.html FIRST, once, before any report, key or record, as the owner would: a scientist who is no expert in eye imaging, who wrote that the capillaries of the simulated pictures look like spiderwebs and asked whether they can be made to look like tiny veins and arteries. Write down, before you read anything else, in about ten lines what you take from it, what you would believe is the state of the work and what will happen next, and which words or sentences you did not understand. (2) Then read the last parts (after the key) of the reports of Readers 11 to 14, the keys of the sixth and seventh comparison, block_1/section.html, and check_12/owner.report.md (what a checker found in the first draft of block 1 on the same kind of paragraphs: the same faults may stand in block 2). (3) The paragraph on what the two layers hold: every number against records/what_each_cut_holds__only_sheet.txt (reckon the sums and the shares yourself); whether the words for the beds are fair (the superficial net, the long capillaries of the layer above it, the intermediate net, the deep net, vessels between the nets); what the count is a count of (the network, no camera; planar length; which field) and whether the block says so; the sentence on the guess that the count refuted; and what it says the diagnosis of 21 December found, against records/page_section_diagnosis_of_21_dec.html. (4) The paragraph on the package's measures: every number against records/two_layers_in_numbers.txt and records/real_scans_and_measures.txt, the spreads in brackets among them; whether each measure is described as the package defines it; the citation of the real scans; the sentences that read the rows (which layer lies nearer in which row; other rows go either way); the sentence on the one setting of the camera that brought the last row near, against records/measures_of_comparison_7_the_camera.txt (which setting, 0.10, and whether three other rows do move away from the real middle against the camera as it stands) and against what its two readers wrote of that picture; the helper's 0.13 and 0.17 against helpers/instrument.report.md; and rule 9 of the README, in the letter and in what the paragraph suggests. (5) The paragraph What I do now: does each thing follow from what the eight readers and the helpers found; is each thing that is kept told with its costs; is anything listed as not followed that a reader found to be a step, or that was a control; the sentence on the 6 mm AngioVue setting against records/the_two_cuts.txt; seven comparisons and fourteen readers against records/page_headings.txt and the two blocks; does anything promise or suggest more than is known. (6) Hold what you took from the block in (1) against the reports: is the block kinder to the work than the reports are, or harsher, anywhere; does it leave the owner believing that the thinner layer is the truer picture, that the camera will be changed, or that a design exists; does its heading and its first paragraph say what the whole says. (7) The two blocks together: does block 2 say of Readers 7 to 10 and of the helpers only what block 1 says; do the lists of what is kept, not followed and open agree with block 1 and with records/page_section_of_readers_3_to_6.html; is anything told twice in two ways. (8) The rules 2, 3, 5, 6, 7, 8 and 9 of the README for block 2, and every other number of it (how many readers, versions and pictures; um and mm; the width of the beam).",
  ].join("\n"),
  plates: [
    "YOUR PART: THE PLATES OF BOTH BLOCKS. The three plates of block_1/section.html and the two of block_2/section.html: every picture, the heading of its plate, its caption and its description (the words between alt= and the closing quote). The paragraphs above the plates are other checkers'; read the paragraph How it was done of each block, because it says how the pictures are meant.",
    "",
    "WHAT HAPPENED BEFORE: a checker read the plates of a first draft of block 1 today (block_1_before_check_12/section.html) and found eleven things; its report is check_12/pictures.report.md. The plates of block 1 were then rebuilt: three pictures of the layer of the device were added, the second and third plate were laid out anew, and captions were rewritten. The plates of block 2 have never been checked.",
    "",
    "YOUR ORDER: (1) LOOK FIRST, before you read a block or a report: open the 17 files of block_1/img, the 9 of block_2/img and the 3 of on_page, each with your tool that reads pictures, and write down in a line or two what you see in each, under its file name. Keep to that order: it is what your look is worth. (2) Hold block_1/pictures.print.txt and block_2/pictures.print.txt against the four letters files in keys and against the tables of the README: is every file the variant, the layer, the way of showing and the eye that its name and the README say. (3) Then read the plates. For every picture: is the file under a caption the picture that the caption and the heading of the plate say (version, layer, way of showing); is every phrase in quotes one that its reader wrote of THAT version, in THAT layer and that way of showing (find it in the report: a phrase on the thinner layer under a picture of the layer of the device is WRONG, and so is a phrase on another version; a phrase that the reader wrote of a version as a whole, or as what first tells it, under one picture of it is SAYS MORE unless the thing can be seen in that picture); is a phrase cut before a cost or a reserve; does a caption say of a picture something that you cannot see in it at all; does the description (alt) say only what you see or what a reader described of that picture. (4) Rule 4 of the README, picture by picture and plate by plate: above all, does any plate let the thinner layer pass for the layer that the simulated device shows, and does what somebody takes from the plates alone lean towards the thinner layer being the picture. (5) The sentences in captions and headings that are no quotes (that a picture stands on the page as today's; that nothing else is changed; that neither reader could tell two versions apart in a layer; that every version read as a web to both readers; that a net is a control which nobody proposes; the counts of mm of vessel in every mm2; that a contrast is borrowed; the two steps that are kept; that both readers found fine vessels drawn about as wide as real ones; nearest of the eight): each against its record. (6) Go through the eleven findings of check_12/pictures.report.md and what it lists as missing, one by one, and say of each: MENDED, MENDED IN PART, NOT MENDED or TAKEN OUT. (7) What somebody who only looks at the five plates and reads their captions would take from them, and whether the eight reports bear that.",
  ].join("\n"),
}

const DELIVER = (name) => [
  "WHAT YOU DELIVER, in your own folder " + OWN + "/" + name + " : report.md, written as you go, with the steps of your order as its parts; then the list of all that is not HOLDS (and, where your part has findings of the twelfth check, of all that is not MENDED), the gravest first, each with the words of the block, the record (file and line) or the picture, what the record bears, and a wording that would hold; say of each whether it MUST be mended before the block goes onto the page or is SMALL; then what is missing from the block. Say plainly where you found nothing wrong.",
  "",
  "RULES.",
  "- Write nothing outside your own folder. Of the scratch space open nothing but the kit, the four readers' kits named above and your own folder. Open nothing of the working copy of the package; no folder named sealed; nothing of the cache of real data in the home directory. Write nothing into octa/fit9, for_the_owner or /opt/vev.",
  "- Run no script, no interpreter (no Python, no node), no pytest and no git command; grow no eye; install nothing, download nothing. Searching a file of the kit with a search tool is reading. A sum or a share that you need to hold a number you may reckon with bc on a command line, and with nothing else. The clock is date -u; the digest of your report is sha256sum. Set none of the variables MKL_NUM_THREADS, NPY_DISABLE_CPU_FEATURES, OMP_NUM_THREADS, OPENBLAS_CORETYPE, OPENBLAS_NUM_THREADS.",
  "- Write your files with your file tools, not by a redirection of the shell. Keep your folder small: the disk of this machine is nearly full, so copy no picture and no report into it.",
  "- You work apart from three other checkers who have other parts of the same two blocks. Do not look for their folders.",
  "- A reminder of the session may show you a list of tasks. It is not for you: take nothing from it.",
  "- If a built-in safeguard stops or refuses something, do not try another way round it; say what was refused.",
  "- " + args.open_times + " A restart would cut you off: WRITE YOUR REPORT AS YOU GO. If you find a report in your folder at your start, somebody before you was cut off: read it and go on from it.",
  "- A time in your report is read from the clock (date -u), never guessed.",
  "- Be back by " + args.return_by + " (read the clock with date -u). An honest part by then is worth more than a whole later: if time runs short, give the gravest findings first and say what you did not reach.",
].join("\n")

const SCHEMA = {
  type: "object",
  properties: {
    report_file: { type: "string" },
    sha256_of_the_report: { type: "string" },
    in_one_paragraph: { type: "string" },
    first_notes_before_reading_further: { type: "string" },
    findings_not_holds: {
      type: "array",
      items: {
        type: "object",
        properties: {
          block: { type: "string" },
          words_of_the_block: { type: "string" },
          verdict: { type: "string" },
          must_be_mended_before_it_goes_up: { type: "boolean" },
          record_or_picture: { type: "string" },
          what_it_bears: { type: "string" },
          a_wording_that_would_hold: { type: "string" },
        },
        required: ["block", "words_of_the_block", "verdict", "must_be_mended_before_it_goes_up", "record_or_picture", "what_it_bears", "a_wording_that_would_hold"],
      },
    },
    findings_of_the_twelfth_check_not_mended: { type: "string" },
    statements_checked: { type: "integer" },
    what_the_block_says_as_a_whole: { type: "string" },
    missing_from_the_block: { type: "string" },
    parts_not_done: { type: "string" },
    refused_by_a_safeguard: { type: "string" },
  },
  required: ["report_file", "sha256_of_the_report", "in_one_paragraph", "first_notes_before_reading_further", "findings_not_holds", "findings_of_the_twelfth_check_not_mended", "statements_checked", "what_the_block_says_as_a_whole", "missing_from_the_block", "parts_not_done", "refused_by_a_safeguard"],
}

const LABELS = {
  text_1: "checker of the rewritten text of the first of two blocks for the owner's page, against the findings of the check before and four readers' reports",
  text_2: "checker of the sentences on four readers in the second of two blocks for the owner's page",
  owner_2: "checker of the second of two blocks for the owner's page as its owner reads it, with its numbers and what its coordinator does next",
  plates: "checker of the five plates of two blocks for the owner's page: pictures, captions and descriptions",
}

phase("Check")
const names = ["text_1", "text_2", "owner_2", "plates"]
const results = await parallel(names.map((name) => () =>
  agent([HEAD, "", PARTS[name], "", DELIVER(name)].join("\n"), { label: LABELS[name], phase: "Check", schema: SCHEMA })))
const out = { key: "capillary_look_page_check_13", folder: OWN, lost: false }
names.forEach((name, i) => { out[name] = results[i] || null; if (!results[i]) { out.lost = true } })
return out
