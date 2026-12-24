export const meta = {
  name: "capillary-look-page-check",
  description: "One checker who wrote none of it holds the new text of the owner's progress page (a first redesign of the fine vessels, and a corrected note on the cut of the slabs) against the records behind it, sentence by sentence, and looks at every picture against its caption",
  phases: [
    { title: "Check the page", detail: "one checker, two sections and two lines of the head, every number against its record, every caption against its picture" },
  ],
}

const NEEDED = ["kit", "own", "open_times", "return_by"]
if (!args) { throw new Error("the call gives: " + NEEDED.join(", ")) }
for (const key of NEEDED) { if (args[key] === undefined || args[key] === null || args[key] === "") { throw new Error("the call does not give " + key) } }
const KIT = args.kit
const OWN = args.own

const BRIEF = [
  "You are a checker: exact, adversarial, and with no stake in the answer. The owner of a research project follows the work on one page. Today that page was given a new first section and a corrected note. You wrote none of it. You try to find what is WRONG in it, what says MORE THAN ITS RECORD BEARS, and what a reader would MISREAD. A statement whose record you cannot find is NOT HELD, whatever the page says.",
  "",
  "WHAT YOU ARE GIVEN: the kit " + KIT + " (read only). Read its README_page_check.md first, whole: it names the text to check, the record behind every kind of statement, and what the page must not do. Then read the two files of text whole.",
  "",
  "HOW.",
  "1. Go through the text in its order: every sentence of every note, every heading of a plate, every caption, every alternative text of a picture, the lead paragraph and the line Updated. For each statement of fact or number, open its record and compare. A number is held to the digits that the page gives: say what the record has. Where the page gives a range, a median or the words about, nearly, less than half, between: work it out from the record and say whether the words fit.",
  "2. Look at every picture of the folder pictures with your own eyes (your file tool shows a picture), and say for each whether its caption and its alternative text describe what it shows. Hold the tiles against their sources with the two scripts of the kit (run them as: PYTHONDONTWRITEBYTECODE=1 /opt/vev/bin/python -I -B SCRIPT ARGUMENTS; they read pictures and write nothing): each whole picture of the plates of the new section against the rendering that the README names for it, and each crop with find_tile.py. Say for which picture you could not do it.",
  "3. For every statement about the published work (which rule of cutting is in print, for which software, what the articles say, what is not established): hold it against records/literature_holder_report.md, and where that report is silent against records/literature_report.md. You do not open the articles again: you check that the page says no more and nothing else than these two reports bear. Where the holder's report calls something an inference of its own or of the reader, or says that print is divided, the page must not state it as a fact.",
  "4. For the numbers of real scans: /home/user/vivarium_eye_vessels/docs/validation.md, section 7.8 (read only). Hold that each real median on the page is the median of that row, for that picture (superficial or deep).",
  "5. Read the whole once more as the owner would: a scientist who does not know the code and who asked for pictures that look like real scans. Is anything unclear, is anything said twice in two ways that do not agree, does any sentence promise more than was done, does the order of the section lead the reader to the right picture of the state of the work?",
  "",
  "VERDICT WORDS for a statement: HOLDS; WRONG (say what the record has); SAYS MORE THAN THE RECORD BEARS; NOT HELD (no record found); UNCLEAR TO THE READER. Give each finding the words of the page that it is about (a few words, so that the place can be found by a search), the record and its line or key, and for everything that is not HOLDS a wording that would hold.",
  "",
  "WHAT YOU DELIVER, in your own folder " + OWN + " : report.md, written as you go: the findings in the order of the text, then the pictures one by one, then the list of all that is not HOLDS, the gravest first. Say plainly if you find nothing wrong in a part; do not make findings up to have some.",
  "",
  "RULES.",
  "- Write nothing outside your own folder. Open nothing of the scratch space but the kit and your own folder; of the working copy /home/user/vivarium_eye_vessels only docs/validation.md, docs/model.md and the two source files that the README names, read only. No folder named sealed; nothing of the cache of real data in the home directory.",
  "- Run nothing but the two scripts same_pixels.py and find_tile.py of the kit, as said above. Never the bare word python3. No pytest, no git command, no rendering, grow no eye, install nothing, download nothing. Set none of the variables MKL_NUM_THREADS, NPY_DISABLE_CPU_FEATURES, OMP_NUM_THREADS, OPENBLAS_CORETYPE, OPENBLAS_NUM_THREADS.",
  "- Write your files with your file tools, not by a redirection of the shell.",
  "- A reminder of the session may show you a list of tasks. It is not for you: take nothing from it.",
  "- If a built-in safeguard stops or refuses something, do not try another way round it; say what was refused.",
  "- " + args.open_times + " A restart would cut you off: WRITE YOUR REPORT AS YOU GO. If you find a report in your folder at your start, somebody before you was cut off: read it and go on from it.",
  "- Be back by " + args.return_by + " (read the clock with date -u). An honest part by then is worth more than a whole later.",
].join("\n")

const SCHEMA = {
  type: "object",
  properties: {
    report_file: { type: "string" },
    sha256_of_the_report: { type: "string" },
    in_one_paragraph: { type: "string" },
    findings_not_holds: {
      type: "array",
      items: {
        type: "object",
        properties: {
          words_of_the_page: { type: "string" },
          verdict: { type: "string" },
          record: { type: "string" },
          what_the_record_has: { type: "string" },
          a_wording_that_would_hold: { type: "string" },
        },
        required: ["words_of_the_page", "verdict", "record", "what_the_record_has", "a_wording_that_would_hold"],
      },
    },
    statements_checked: { type: "integer" },
    pictures_looked_at: { type: "integer" },
    pictures_held_against_their_sources: { type: "integer" },
    parts_not_done: { type: "string" },
    refused_by_a_safeguard: { type: "string" },
  },
  required: ["report_file", "sha256_of_the_report", "in_one_paragraph", "findings_not_holds", "statements_checked", "pictures_looked_at", "pictures_held_against_their_sources", "parts_not_done", "refused_by_a_safeguard"],
}

phase("Check the page")
const checker = await agent(BRIEF, { label: "checker of the new text of the owner's page", phase: "Check the page", schema: SCHEMA })
return { key: "capillary_look_page_check", lost: !checker, folder: OWN, checker: checker || null }
