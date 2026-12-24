export const meta = {
  name: "capillary-look-page-check-2",
  description: "One checker who wrote none of it holds the new first section of the owner's progress page (the chosen pattern of the fine vessels, built whole on one eye) against the records behind it, sentence by sentence, and looks at every picture against its caption",
  phases: [
    { title: "Check the page", detail: "one checker, one new section and two lines of the head, every number against its record, every caption against its picture" },
  ],
}

const NEEDED = ["kit", "own", "scratch", "open_times", "return_by"]
if (!args) { throw new Error("the call gives: " + NEEDED.join(", ")) }
for (const key of NEEDED) { if (args[key] === undefined || args[key] === null || args[key] === "") { throw new Error("the call does not give " + key) } }
const KIT = args.kit
const OWN = args.own
const SCRATCH = args.scratch

const BRIEF = [
  "You are a checker: exact, adversarial, and with no stake in the answer. The owner of a research project follows the work on one page. That page is about to get a new first section. You wrote none of it. You try to find what is WRONG in it, what says MORE THAN ITS RECORD BEARS, and what a reader would MISREAD. A statement whose record you cannot find is NOT HELD, whatever the page says.",
  "",
  "WHAT YOU ARE GIVEN: the kit " + KIT + " (read only). Read its README_page_check_2.md first, whole: it names the text to check, the record behind every kind of statement, and what the page must not do. Then read the two files of text whole (their lines are long: read them in parts if your file tool asks for it).",
  "",
  "HOW.",
  "1. Go through the text in its order: every sentence of every note, every heading of a plate, every caption, every alternative text of a picture, the lead paragraph and the line Updated. For each statement of fact or number, open its record and compare. A number is held to the digits that the page gives: say what the record has. Where the page rounds, or gives a range, or the words about, at most, half, a fifth, under, nearly: work it out from the record and say whether the words fit. Where the record of a number is a table of the report of the trial, go to the print that the report names for it in the folder prints of the trial, and say when the report and its print differ.",
  "2. Look at every picture of the folder pictures with your own eyes (your file tool shows a picture), and say for each whether its caption and its alternative text describe what it shows, and whether the heading of its plate puts it in the right place (left and right, the order of the rows). Hold the files against their sources with the two scripts of the kit (run them as: PYTHONDONTWRITEBYTECODE=1 /opt/vev/bin/python -I -B SCRIPT ARGUMENTS; they read pictures and write nothing): each whole picture against the source that scripts/make_page_100.py names for it with same_pixels.py, and each crop against its whole picture with find_tile.py (factor 4; the square is to lie at left 185, upper 150). Say for which picture you could not do it.",
  "3. The change of display. Read scripts/match_display.py and hold every sentence of the note How to read the pictures against what the script does and against records/matched.print.txt. Say whether a reader could take a picture at the real contrast for what the simulated camera exports, or for a change of the simulated camera, anywhere in the section.",
  "4. For the numbers of real scans: " + SCRATCH + "/wt/deck_63a8d88/docs/validation.md, section 7.8 (read only). Hold that each real median on the page is the median of that row, for the superficial picture.",
  "5. Read the whole once more as the owner would: a scientist who does not know the code and who asked for fine vessels that look like those of real scans. Is anything unclear, is anything said twice in two ways that do not agree, does any sentence promise more than was done, does the bold sentence of the first note say the state of the work as the pictures and the numbers show it, neither better nor worse?",
  "",
  "VERDICT WORDS for a statement: HOLDS; WRONG (say what the record has); SAYS MORE THAN THE RECORD BEARS; NOT HELD (no record found); UNCLEAR TO THE READER. Give each finding the words of the page that it is about (a few words, so that the place can be found by a search), the record and its line or key, and for everything that is not HOLDS a wording that would hold, ready to be put into the page as it is.",
  "",
  "WHAT YOU DELIVER, in your own folder " + OWN + " : report.md, written as you go: the findings in the order of the text, then the pictures one by one, then the list of all that is not HOLDS, the gravest first. Say plainly if you find nothing wrong in a part; do not make findings up to have some.",
  "",
  "RULES.",
  "- Write nothing outside your own folder. Of the scratch space open nothing but the kit, your own folder and, read only, these places that the README names: " + SCRATCH + "/capillary_look/step1/mixture , " + SCRATCH + "/capillary_look/step1/generator , " + SCRATCH + "/capillary_look/out/page_100/matched , and the two documents docs/validation.md and docs/model.md of " + SCRATCH + "/wt/deck_63a8d88 . Nothing of the working copy of the package, no folder named sealed, nothing of the cache of real data in the home directory.",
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
const checker = await agent(BRIEF, { label: "checker of the new first section of the owner's page", phase: "Check the page", schema: SCHEMA })
return { key: "capillary_look_page_check_2", lost: !checker, folder: OWN, checker: checker || null }
