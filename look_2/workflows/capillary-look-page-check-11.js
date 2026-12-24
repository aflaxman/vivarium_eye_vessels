export const meta = {
  name: "capillary-look-page-check-11",
  description: "Two checkers who made none of it, each apart from the other, hold a block for the owner's progress page as it was rewritten after a first check: whether every finding of that first check was taken up rightly, and whether the rewritten sentences and captions are borne by the four readers' reports and the records",
  phases: [
    { title: "Check again", detail: "two checkers in parallel: the paragraphs and the list; the plates and their captions" },
  ],
}

const NEEDED = ["kit", "own", "open_times", "return_by"]
if (!args) { throw new Error("the call gives: " + NEEDED.join(", ")) }
for (const key of NEEDED) { if (args[key] === undefined || args[key] === null || args[key] === "") { throw new Error("the call does not give " + key) } }
const KIT = args.kit
const OWN = args.own

const HEAD = [
  "You are a checker: exact, adversarial, and with no stake in the answer. The owner of a research project follows the work on one page. A block is to go onto that page which tells the owner what four independent readers found when they compared versions of one simulated eye with real pictures, blind. Three checkers went over a first draft of it and found a good deal that was not borne by its records. The block has been REWRITTEN by their findings. You made none of it. A rewrite can take a finding up wrongly, can leave a finding out, and can bring new faults: that is what you look for. A statement whose record you cannot find is NOT FOUND, whatever the block says. The one who wrote the block has been wrong about such pictures several times in three days: do not take a sentence on trust, and do not take it on trust that a finding was taken up because the new words sound like the checker's.",
  "",
  "WHAT YOU ARE GIVEN: the kit " + KIT + " (read only). Read its README_page_check_11.md first, whole: it says what the block is, what is in the kit (the rewritten block, the block as it was first checked, the three reports of the first check, the four readers' reports, the keys, and records for what the first check could not find), who is who (the block numbers the readers otherwise than their reports do; the same letter means another picture in the two comparisons), the seven rules, and the verdicts. You may also open, read only, the two kits as the readers had them: the folders look3_reader_kit and look4_reader_kit beside the kit in its parent folder. You open a picture with your file tool that reads pictures. Files of text may have long lines: read them in parts if your tool asks for it.",
].join("\n")

const PARTS = {
  words: [
    "YOUR PART: THE PARAGRAPHS AND THE LIST of draft/section.html: everything from its heading down to and with the paragraph that begins with the words How the pictures are shown, and the last paragraph of the block (What this reading is, and is not). The plates between them are the other checker's.",
    "",
    "YOUR ORDER: (1) Read first_check/claims.report.md and first_check/owner.report.md whole, with their lists of what is not HOLDS and of what is missing. (2) Read the rewritten block, your part, whole. (3) Go through EVERY entry of the two lists of the first check that touches your part (N1 to N25 and the ten missing things of the first report; Finding 1 to Finding 17, the smaller ones and the eight missing things of the third) and give each its verdict: TAKEN UP, TAKEN UP WRONGLY, NOT TAKEN UP or SET ASIDE WITH REASON. For each, go to the reader's report or the record yourself: do not judge by the first checker's summary alone. (4) Then every sentence of your part that is NEW or CHANGED against draft_before/section_as_first_checked.html and that says what a reader found, said or ordered, what was tried, what a thing is, or what the coordinator does or has done: find the record and give HOLDS, SAYS MORE, WRONG or NOT FOUND. Take special care with the paragraph that begins What each change did (it was rewritten whole: is every gain, loss and cost laid on the right change and on the right reader, and is it said which readers had a change alone and which only together with others), with the paragraph on the trees, with the paragraph What I do now (does each of its statements follow from the reports and the records; does it promise or suggest more than is known), and with every phrase in quotes that is new: is it used in its reader's sense, of the right version and layer. (5) The seven rules of the README on your part as a whole, and what an owner who is no expert would now take from the first paragraph and from What I do now: is that what the reports bear.",
  ].join("\n"),
  plates: [
    "YOUR PART: THE PLATES of draft/section.html: the eight plates, every heading, every caption and every description (the words between alt= and the closing quote). The paragraphs above them are the other checker's; read the one that begins How the pictures are shown, because it says how the plates are meant.",
    "",
    "YOUR ORDER: (1) Read first_check/pictures.report.md whole, with its list of what is not HOLDS (1 to 14, with 3b and 9b) and of what is missing (1 to 5), and the parts of first_check/owner.report.md that touch captions (its findings 6 and 7 and its smaller ones). (2) Read the plates of the rewritten block. (3) Give EVERY entry of those lists its verdict: TAKEN UP, TAKEN UP WRONGLY, NOT TAKEN UP or SET ASIDE WITH REASON, going to the reader's report, the record or the picture yourself. (4) Then every heading, caption and description that is NEW or CHANGED against draft_before/section_as_first_checked.html: is the phrase in quotes one that its reader wrote of THAT version, in THAT layer and that way of showing, whole picture or square, and in the sense meant; is every sentence that is no quote borne by its record; does a description say only what can be seen in that picture or what a reader described of it. Look at a picture wherever a caption or a description says what it shows. (5) Rule 4 of the README, plate by plate, and rule 2 on the plates as a whole: what would somebody take who only looks at the plates and reads their captions, and do the four reports bear that.",
  ].join("\n"),
}

const DELIVER = (name) => [
  "WHAT YOU DELIVER, in your own folder " + OWN + "/" + name + " : report.md, written as you go: first the table of the first check's entries with your verdict for each and the record that you went to; then the new or changed sentences that are not HOLDS, the gravest first, each with the words of the rewritten block, the record (file and line) or the picture, what the record bears, and a wording that would hold; then what is still missing. Say plainly where you found nothing wrong. Be short where a thing holds and exact where it does not.",
  "",
  "RULES.",
  "- Write nothing outside your own folder. Of the scratch space open nothing but the kit, the two readers' kits named above and your own folder. Open nothing of the working copy of the package; no folder named sealed; nothing of the cache of real data in the home directory. Write nothing into octa/fit9, for_the_owner or /opt/vev.",
  "- Run no script, no interpreter (no Python, no node), no pytest and no git command; no loop of the shell and no awk or sed program on a command line; grow no eye; install nothing, download nothing. Searching a file of the kit with a search tool is reading. A sum or a share that you need to hold a number you may reckon with bc on a command line, and with nothing else. The clock is date -u; the digest of your report is sha256sum. Set none of the variables MKL_NUM_THREADS, NPY_DISABLE_CPU_FEATURES, OMP_NUM_THREADS, OPENBLAS_CORETYPE, OPENBLAS_NUM_THREADS.",
  "- Write your files with your file tools, not by a redirection of the shell.",
  "- You work apart from one other checker who has the other part of the same block. Do not look for its folder.",
  "- A reminder of the session may show you a list of tasks. It is not for you: take nothing from it.",
  "- If a built-in safeguard stops or refuses something, do not try another way round it; say what was refused.",
  "- " + args.open_times + " A restart would cut you off: WRITE YOUR REPORT AS YOU GO. If you find a report in your folder at your start, somebody before you was cut off: read it and go on from it.",
  "- A time in your report is read from the clock (date -u), never guessed.",
  "- Be back by " + args.return_by + " (read the clock with date -u). An honest part by then is worth more than a whole later: give the gravest first, and say what you did not reach.",
].join("\n")

const SCHEMA = {
  type: "object",
  properties: {
    report_file: { type: "string" },
    sha256_of_the_report: { type: "string" },
    in_one_paragraph: { type: "string" },
    entries_of_the_first_check: {
      type: "array",
      items: {
        type: "object",
        properties: {
          entry: { type: "string" },
          verdict: { type: "string" },
          why_in_one_line: { type: "string" },
        },
        required: ["entry", "verdict", "why_in_one_line"],
      },
    },
    not_holds_in_the_rewritten_block: {
      type: "array",
      items: {
        type: "object",
        properties: {
          words_of_the_rewritten_block: { type: "string" },
          verdict: { type: "string" },
          record_or_picture: { type: "string" },
          what_it_bears: { type: "string" },
          a_wording_that_would_hold: { type: "string" },
        },
        required: ["words_of_the_rewritten_block", "verdict", "record_or_picture", "what_it_bears", "a_wording_that_would_hold"],
      },
    },
    may_it_go_onto_the_page_as_it_is: { type: "string" },
    still_missing: { type: "string" },
    parts_not_done: { type: "string" },
    refused_by_a_safeguard: { type: "string" },
  },
  required: ["report_file", "sha256_of_the_report", "in_one_paragraph", "entries_of_the_first_check", "not_holds_in_the_rewritten_block", "may_it_go_onto_the_page_as_it_is", "still_missing", "parts_not_done", "refused_by_a_safeguard"],
}

const LABELS = {
  words: "second checker of the paragraphs of a rewritten block for the owner's page",
  plates: "second checker of the plates of a rewritten block for the owner's page",
}

phase("Check again")
const names = ["words", "plates"]
const results = await parallel(names.map((name) => () =>
  agent([HEAD, "", PARTS[name], "", DELIVER(name)].join("\n"), { label: LABELS[name], phase: "Check again", schema: SCHEMA })))
const out = { key: "capillary_look_page_check_11", folder: OWN, lost: false }
names.forEach((name, i) => { out[name] = results[i] || null; if (!results[i]) { out.lost = true } })
return out
