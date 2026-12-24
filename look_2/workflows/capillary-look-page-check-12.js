export const meta = {
  name: "capillary-look-page-check-12",
  description: "Three checkers who made none of it, each apart from the others, hold a block that is to go onto the owner's progress page (what four more blind readers found on versions of one simulated eye, what three helpers found about small trees in place of a net, and four numbers on two layers, with three plates of pictures) against the readers' reports, the helpers' reports, the keys, the records and the pictures: one the sentences, one the plates and their captions, one the block as its owner would read it with its numbers",
  phases: [
    { title: "Check", detail: "three checkers in parallel: the sentences against the reports, the plates against the pictures and the reports, the whole as the owner reads it against what the readers and the helpers forbade, with every number" },
  ],
}

const NEEDED = ["kit", "own", "open_times", "return_by"]
if (!args) { throw new Error("the call gives: " + NEEDED.join(", ")) }
for (const key of NEEDED) { if (args[key] === undefined || args[key] === null || args[key] === "") { throw new Error("the call does not give " + key) } }
const KIT = args.kit
const OWN = args.own

const HEAD = [
  "You are a checker: exact, adversarial, and with no stake in the answer. The owner of a research project follows the work on one page. A block is to go onto that page which tells the owner what four independent readers found when they compared versions of one simulated eye with real pictures, blind, and what three helpers found about one idea. You made none of it and you know none of the people. You try to find what is WRONG in the block, what says MORE THAN ITS RECORD BEARS, and what the owner, who is no expert in this, would MISREAD. A statement whose record you cannot find is NOT FOUND, whatever the block says. The one who wrote the block has been wrong about such pictures four times in four days: do not take a sentence on trust.",
  "",
  "WHAT YOU ARE GIVEN: the kit " + KIT + " (read only). Read its README_page_check_12.md first, whole: it says what the block is, who is who (the block numbers the readers otherwise than their reports do, and uses plain names where the reports use letters, and the same letter means another picture in the two comparisons), what is in the kit, the nine rules that the block has to keep, and the four verdicts. You may also open, read only, the two kits as the readers had them: the folders look6_reader_kit and look7_reader_kit beside the kit in its parent folder. You open a picture with your file tool that reads pictures. Files of text may have long lines: read them in parts if your tool asks for it.",
].join("\n")

const PARTS = {
  claims: [
    "YOUR PART: THE SENTENCES ON THE READERS. Of draft/section.html: its heading, and the paragraphs that begin with the words In short, How it was done, The changes one at a time, Trees against net, The eye's own vessels drawn down to 15, What stands in front of your point, and The pictures that this page shows as today's. The paragraphs on the helpers, on the two layers in numbers, on what the coordinator does now and on what is being read now are another checker's, and so are the plates.",
    "",
    "YOUR ORDER: (1) Read the four reports whole, parts 2 to 4 of each with most care, then the two keys. (2) Then go through your part of the block sentence by sentence. For every sentence that says what a reader found, said, ordered or could not tell, what all four or both found, what was tried, or what a thing is: find the record, and give one of the four verdicts. (3) Take special care with: who is named for a finding (all four; both; neither; Readers 9 and 10): is it true of EVERY reader named, by that reader's own report; which version, which layer and which way of showing a finding is of; the steps (clear, small, cannot tell) and the places in an order (first, last); the letters, which mean other pictures in the two comparisons; what each change is said to be, against the keys; whether a finding that a reader wrote BLIND is given as blind and one written after the key as after the key; and every phrase in quotes that is cut out of a longer sentence: does the cut, or the sentence that the block builds round it, change what its reader meant. (4) The paragraph on the changes one at a time and the paragraph on trees against net: for each change, is the gain or the loss laid on the right change, and did the reader who is named see THAT change by itself, or only a version that holds it together with others. (5) The heading and the paragraph In short: does each clause follow from the paragraphs below it and from the reports, and is the clause on what may lie in the device's picture and in the camera no more than the readers say. (6) What is missing: a finding of a reader that goes against a sentence of the block and that the block does not tell.",
  ].join("\n"),
  pictures: [
    "YOUR PART: THE PLATES. The three plates of draft/section.html: every picture, the heading of its plate, its caption and its description (the words between alt= and the closing quote). The paragraphs above the plates are other checkers'; read the paragraph How it was done, because it says how the pictures are meant.",
    "",
    "YOUR ORDER: (1) LOOK FIRST, before you read the draft or a report: open the 14 files of draft/img and the two of draft/real_on_page, each with your tool that reads pictures, and write down in a line or two what you see in each, under its file name. Keep to that order: it is what your look is worth. (2) Hold draft/pictures.print.txt against the two letters files in keys/ and against the table of the README: is every file of draft/img the variant, the layer, the way of showing and the eye that its name says. (3) Then read the plates. For every picture: is the file under a caption the picture that the caption and the heading of the plate say (version, layer, way of showing); is every phrase in quotes one that its reader wrote of THAT version, in THAT layer and that way of showing (find it in the report: a phrase on the thinner layer under a picture of the layer of the device is WRONG, and so is a phrase on another version; a phrase that the reader wrote of a version as a whole, or as its first tell, under one picture of it is SAYS MORE unless the thing can be seen in that picture); does a caption say of a picture something that you cannot see in it at all; does the description (alt) say only what you see or what a reader described of that picture. (4) Rule 4 of the README, picture by picture. (5) The sentences in captions that are no quotes (that a picture stands on the page as today's; that nothing else is changed; that neither reader took a picture for trees; that the wave is the wriggle of the base; the count of mm of capillary in every mm2; that a contrast is borrowed): each against its record. (6) The two real pictures at the head of the first plate and their captions: is each phrase one that its reader wrote of the real pictures, and is it fair to set two printed real pictures of the device's own layer beside simulated pictures of the thinner layer under that heading. (7) What somebody who only looks at the plates and reads their captions would take from them, and whether the four reports bear that.",
  ].join("\n"),
  owner: [
    "YOUR PART: THE BLOCK AS A WHOLE, as its owner reads it, against what the readers and the helpers forbade, and EVERY NUMBER; and, sentence by sentence, the four paragraphs that no other checker has: What the three helpers found, The two layers in numbers, What I do now, and What is being read now, with the last paragraph of the block (What this reading is, and is not).",
    "",
    "YOUR ORDER: (1) READ THE DRAFT FIRST, once, before any report or key, as the owner would: a scientist who is no expert in eye imaging, who wrote that the capillaries of the simulated pictures look like spiderwebs and asked whether they can be made to look like tiny veins and arteries. Write down, before you read anything else, in about ten lines what you take from it, what you would believe is the state of the work, and which words or sentences you did not understand. (2) Then read the four reports (part 4 of each first), the first ten lines or so of each of the three helpers' reports and their lists of what must not be said, and the two keys. (3) Hold the block against EVERY item of the lists of what a reader would NOT let the coordinator say to the owner, and of what a helper says must not be said on the strength of its work: is the item kept, in the letter and in what the block suggests as a whole; and are the sentences that each reader WOULD let it say told in substance. (4) The paragraph on the helpers, sentence by sentence against the three helpers' reports: every finding and every number (what triples, what the loops of the bed below enclose and where, twice the area and half of it twigs and where, a sixth to a third, 1.3 to 1.6 times, three eyes, three settings), and whether the paragraph says of the third helper only what its report says. (5) The paragraph on the two layers in numbers: every number against records/two_layers_in_numbers.txt and records/real_scans_and_measures.txt; whether each measure is described as the package defines it; whether the sentences that read the numbers (as dark, as much line, a little too narrow, far more closed, the nearest measure of a spiderweb, none of the versions and settings moves it near) are borne by the records as far as the kit holds them; and rule 9 of the README. (6) The paragraphs What I do now and What is being read now: do they follow from what the readers and the helpers found; is each thing that is kept called a candidate with its costs; is what is being read now told as records/next_comparison.txt and records/next_comparison_started.txt have it; does anything promise or suggest more than is known. (7) Hold what you took from the block in (1) against the reports: is the block kinder to the work than the reports are, or harsher, anywhere; does it leave out something that changes the picture (a cost that a key names, a reserve of a reader, a limit of the reading); does its heading and its first paragraph say what the whole says. (8) The rules 2, 3, 5, 6, 7, 8 and 9 of the README, and every other number of the block (how many readers, versions and pictures; um and mm; times of day).",
  ].join("\n"),
}

const DELIVER = (name) => [
  "WHAT YOU DELIVER, in your own folder " + OWN + "/" + name + " : report.md, written as you go, with the steps of your order as its parts; then the list of all that is not HOLDS, the gravest first, each with the words of the draft, the record (file and line) or the picture, what the record bears, and a wording that would hold; then what is missing from the block. Say plainly where you found nothing wrong.",
  "",
  "RULES.",
  "- Write nothing outside your own folder. Of the scratch space open nothing but the kit, the two readers' kits named above and your own folder. Open nothing of the working copy of the package; no folder named sealed; nothing of the cache of real data in the home directory. Write nothing into octa/fit9, for_the_owner or /opt/vev.",
  "- Run no script, no interpreter (no Python, no node), no pytest and no git command; grow no eye; install nothing, download nothing. Searching a file of the kit with a search tool is reading. A sum or a share that you need to hold a number you may reckon with bc on a command line, and with nothing else. The clock is date -u; the digest of your report is sha256sum. Set none of the variables MKL_NUM_THREADS, NPY_DISABLE_CPU_FEATURES, OMP_NUM_THREADS, OPENBLAS_CORETYPE, OPENBLAS_NUM_THREADS.",
  "- Write your files with your file tools, not by a redirection of the shell. Keep your folder small: the disk of this machine is nearly full, so copy no picture and no report into it.",
  "- You work apart from two other checkers who have other parts of the same block. Do not look for their folders.",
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
          words_of_the_draft: { type: "string" },
          verdict: { type: "string" },
          record_or_picture: { type: "string" },
          what_it_bears: { type: "string" },
          a_wording_that_would_hold: { type: "string" },
        },
        required: ["words_of_the_draft", "verdict", "record_or_picture", "what_it_bears", "a_wording_that_would_hold"],
      },
    },
    statements_checked: { type: "integer" },
    what_the_block_says_as_a_whole: { type: "string" },
    missing_from_the_block: { type: "string" },
    parts_not_done: { type: "string" },
    refused_by_a_safeguard: { type: "string" },
  },
  required: ["report_file", "sha256_of_the_report", "in_one_paragraph", "first_notes_before_reading_further", "findings_not_holds", "statements_checked", "what_the_block_says_as_a_whole", "missing_from_the_block", "parts_not_done", "refused_by_a_safeguard"],
}

const LABELS = {
  claims: "checker of the sentences of a block for the owner's page, against four readers' reports",
  pictures: "checker of the plates of a block for the owner's page: pictures, captions and descriptions",
  owner: "checker of a block for the owner's page as its owner reads it, with its numbers, against what the readers and the helpers forbade",
}

phase("Check")
const names = ["claims", "pictures", "owner"]
const results = await parallel(names.map((name) => () =>
  agent([HEAD, "", PARTS[name], "", DELIVER(name)].join("\n"), { label: LABELS[name], phase: "Check", schema: SCHEMA })))
const out = { key: "capillary_look_page_check_12", folder: OWN, lost: false }
names.forEach((name, i) => { out[name] = results[i] || null; if (!results[i]) { out.lost = true } })
return out
