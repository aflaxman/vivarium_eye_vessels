export const meta = {
  name: "capillary-look-page-check-14",
  description: "Two checkers who made none of it, each apart from the other, hold the mends of two blocks that are to go onto the owner's progress page against the findings of the check before, the readers' reports, the keys and the records: one the first block, one the second",
  phases: [
    { title: "Check", detail: "two checkers in parallel: the mends of block 1 and the mends of block 2, finding by finding of the check before, and every sentence that is new or changed" },
  ],
}

const NEEDED = ["kit", "own", "open_times", "return_by"]
if (!args) { throw new Error("the call gives: " + NEEDED.join(", ")) }
for (const key of NEEDED) { if (args[key] === undefined || args[key] === null || args[key] === "") { throw new Error("the call does not give " + key) } }
const KIT = args.kit
const OWN = args.own

const HEAD = [
  "You are a checker: exact, adversarial, and with no stake in the answer. The owner of a research project follows the work on one page. Two blocks are to go onto that page. They tell the owner what eight independent readers found when they compared versions of one simulated eye with real pictures, blind, what three helpers found about one idea, and what the coordinator of the work does next. You made none of it and you know none of the people. Both blocks were checked today, findings were made, and the coordinator has mended them. You hold the MENDS: was every finding mended, and did a mend bring a new fault. You try to find what is WRONG, what says MORE THAN ITS RECORD BEARS, and what the owner, who is no expert in this, would MISREAD. A statement whose record you cannot find is NOT FOUND, whatever the block says. The one who wrote the blocks has been wrong about such pictures several times in five days, and at the check before eleven of fifteen findings on one block had come in with a mend: do not take a mended sentence on trust.",
  "",
  "WHAT YOU ARE GIVEN: the kit " + KIT + " (read only). Read its README_page_check_14.md first, then its README_page_check_13.md, both whole: they say what the two blocks are, who is who (the blocks number the readers otherwise than their reports do, and use plain names where the reports use letters, and the same letter means another picture in each of the four comparisons), what is in the kit, the nine rules that the blocks have to keep, the four verdicts for a statement and the verdicts for a finding of the check before. You may also open, read only, the four kits as the readers had them: the folders look6_reader_kit, look7_reader_kit, look8_reader_kit and look9_reader_kit beside the kit in its parent folder. You open a picture with your file tool that reads pictures. Files of text may have long lines: read them in parts if your tool asks for it.",
].join("\n")

const PARTS = {
  block_1: [
    "YOUR PART: BLOCK 1 AS IT STANDS (block_1/section.html), text and plates, against the block that the check before read (block_1_before_check_13/section.html) and that check's findings on it: check_13/text_1.report.md (fifteen findings, A to O, and seven things missing) and the findings of check_13/plates.report.md that are of block 1 (its small findings S1 and S7 to S12, and what it lists as missing for block 1).",
    "",
    "YOUR ORDER: (1) Read check_13/text_1.report.md whole and the parts of check_13/plates.report.md on block 1. (2) Find every place where block 1 as it stands differs from the block before (go through both files paragraph by paragraph; the paragraphs are long lines). (3) For every finding of the check before on block 1: MENDED, MENDED IN PART, NOT MENDED or TAKEN OUT; and where the block's wording is not the one that the checker gave, hold it against the record yourself (the report of the reader named, at the lines that the checker cites, and round them). (4) For every changed or new sentence and every new phrase in quotes: one of the four verdicts. Is the phrase in the report of the reader named, of the letter that the plain name stands for, in the layer that the sentence says, written blind or after the key as the sentence says, in the sense that its reader meant; does a cut take a cost, a limit or a reserve away. (5) Was anything changed that no finding asked for, and does it hold. (6) The last sentence of the block says: what they found was mended, and the sentences changed after the second check are those that the checkers gave. Say plainly whether it can stand: is every finding that the check before said MUST be mended now mended, and is every changed sentence a checker's wording, or so near one that nothing is added (a reader's name in the place of a pronoun does not count against it). List every changed sentence that is NOT a checker's wording. (7) Say which of your findings, if any, MUST be mended before the block goes onto the page, and which are small.",
  ].join("\n"),
  block_2: [
    "YOUR PART: BLOCK 2 AS IT STANDS (block_2/section.html), text and plates, against the block that the check before read (block_2_before_check_13/section.html) and that check's findings on it: check_13/text_2.report.md (nineteen findings, seven of which must be mended, and eight things missing), check_13/owner_2.report.md (twenty-two findings, eight of which must be mended, and ten things missing) and the findings of check_13/plates.report.md that are of block 2 (two that must be mended, and its small ones S2 to S6).",
    "",
    "YOUR ORDER: (1) Read the lists of findings of check_13/text_2.report.md and check_13/owner_2.report.md whole, and the parts of check_13/plates.report.md on block 2. (2) Find every place where block 2 as it stands differs from the block before (go through both files paragraph by paragraph; the paragraphs are long lines). (3) For every finding of the check before on block 2, those that MUST be mended first: MENDED, MENDED IN PART, NOT MENDED or TAKEN OUT; and where the block's wording is not the one that the checker gave, hold it against the record yourself (the report of the reader named, at the lines that the checker cites and round them; the keys; the records). (4) For every changed or new sentence and every new phrase in quotes: one of the four verdicts. Take special care with the sentences that are in new words of the coordinator's: in the paragraph on what the two layers hold, the sentences on a second eye (against records/what_each_cut_holds__e2001_as_it_stands.txt and records/what_each_cut_holds__e2001_m_depth.txt; reckon yourself) and what the diagnosis of 21 December found (against records/page_section_diagnosis_of_21_dec.html); in the paragraph on the measures, that the diagnosis gave the last row as the one number that says the owner's sentence and that it jumps by up to 0.13 between two scans (the same record), the numbers 0.166 to 0.213 and 22.9 to 24.9 (records/measures_of_comparison_7_the_camera.txt) and 0.38 and 0.27 to 0.13 and 0.17 (helpers/instrument.report.md); in What I do now, the passage on what is kept as candidates for the package, what is a setting already and what needs code (keys/comparison_4_KEY.md, keys/comparison_5_KEY.md, keys/comparison_6_KEY.md), what the default would change, the sentence on the 6 mm AngioVue setting (records/the_two_cuts.txt), the list of what is not followed further, the list for the fit, and the passage Next; Yours to say; the heading; and the last sentence of In short. (5) Does block 2 as it stands, read as its owner reads it (a scientist who is no expert in eye imaging, who wrote that the capillaries of the simulated pictures look like spiderwebs), still leave the owner believing something that the reports do not bear: that the thinner layer is the truer picture, that the camera will be changed, that a design exists, that a version is near. (6) Rules 2, 3, 5, 6, 8 and 9 of the README of the thirteenth check, for the changed sentences. (7) The last sentence of the block says that it was checked twice and that what the checks found is mended. Say plainly whether it can stand, and list what has to be mended first for it to be true. (8) Say which of your findings MUST be mended before the block goes onto the page, and which are small; for each give a wording that would hold.",
  ].join("\n"),
}

const DELIVER = (name) => [
  "WHAT YOU DELIVER, in your own folder " + OWN + "/" + name + " : report.md, written as you go, with the steps of your order as its parts; a table of the findings of the check before with your verdict on each; then the list of all that is not HOLDS or not MENDED, the gravest first, each with the words of the block, the record (file and line) or the picture, what the record bears, and a wording that would hold; say of each whether it MUST be mended before the block goes onto the page or is SMALL. Say plainly where you found nothing wrong.",
  "",
  "RULES.",
  "- Write nothing outside your own folder. Of the scratch space open nothing but the kit, the four readers' kits named above and your own folder. Open nothing of the working copy of the package; no folder named sealed; nothing of the cache of real data in the home directory. Write nothing into octa/fit9, for_the_owner or /opt/vev.",
  "- Run no script, no interpreter (no Python, no node), no pytest and no git command; grow no eye; install nothing, download nothing. Searching a file of the kit with a search tool is reading, and so is comparing two files of the kit with diff or cmp. A sum or a share that you need to hold a number you may reckon with bc on a command line, and with nothing else. The clock is date -u; the digest of your report is sha256sum. Set none of the variables MKL_NUM_THREADS, NPY_DISABLE_CPU_FEATURES, OMP_NUM_THREADS, OPENBLAS_CORETYPE, OPENBLAS_NUM_THREADS.",
  "- Write your files with your file tools, not by a redirection of the shell. Keep your folder small: the disk of this machine is nearly full, so copy no picture and no report into it.",
  "- You work apart from one other checker who has the other block. Do not look for its folder.",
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
    can_the_last_sentence_of_the_block_stand: { type: "string" },
    findings: {
      type: "array",
      items: {
        type: "object",
        properties: {
          words_of_the_block: { type: "string" },
          verdict: { type: "string" },
          must_be_mended_before_it_goes_up: { type: "boolean" },
          record_or_picture: { type: "string" },
          what_it_bears: { type: "string" },
          a_wording_that_would_hold: { type: "string" },
        },
        required: ["words_of_the_block", "verdict", "must_be_mended_before_it_goes_up", "record_or_picture", "what_it_bears", "a_wording_that_would_hold"],
      },
    },
    findings_of_the_check_before_not_mended: { type: "string" },
    changed_sentences_that_are_not_a_checkers_wording: { type: "string" },
    statements_checked: { type: "integer" },
    parts_not_done: { type: "string" },
    refused_by_a_safeguard: { type: "string" },
  },
  required: ["report_file", "sha256_of_the_report", "in_one_paragraph", "can_the_last_sentence_of_the_block_stand", "findings", "findings_of_the_check_before_not_mended", "changed_sentences_that_are_not_a_checkers_wording", "statements_checked", "parts_not_done", "refused_by_a_safeguard"],
}

const LABELS = {
  block_1: "checker of the mends of the first of two blocks for the owner's page",
  block_2: "checker of the mends of the second of two blocks for the owner's page",
}

phase("Check")
const names = ["block_1", "block_2"]
const results = await parallel(names.map((name) => () =>
  agent([HEAD, "", PARTS[name], "", DELIVER(name)].join("\n"), { label: LABELS[name], phase: "Check", schema: SCHEMA })))
const out = { key: "capillary_look_page_check_14", folder: OWN, lost: false }
names.forEach((name, i) => { out[name] = results[i] || null; if (!results[i]) { out.lost = true } })
return out
