export const meta = {
  name: "capillary-look-page-check-6",
  description: "One reader who wrote none of it holds one update of the owner's progress page (a test on a whole field for the limit on the distance of the seed candidates, what is still open, the runs on GitHub, the start of the build with side branches) against the records that it is made from, sentence by sentence",
  phases: [
    { title: "Check the update", detail: "one reader, two paragraphs, one changed sentence and the line at the head of the page, every sentence against the record that bears it" },
  ],
}

const NEEDED = ["kit", "own", "open_times", "return_by"]
if (!args) { throw new Error("the call gives: " + NEEDED.join(", ")) }
for (const key of NEEDED) { if (args[key] === undefined || args[key] === null || args[key] === "") { throw new Error("the call does not give " + key) } }
const KIT = args.kit
const OWN = args.own

const BRIEF = [
  "You are a checker: exact, adversarial, and with no stake in the answer. The owner of a research project follows the work on one page. That page is about to get one update: a new paragraph on a test that was added for a limit which the coordinator had decided on, what is left of the paragraph on what is still open, one changed sentence, and the line at the head of the page. You wrote none of it. You try to find what is WRONG in the new text, what says MORE THAN ITS RECORD BEARS, and what a reader would MISREAD. A statement whose record you cannot find is NOT FOUND, whatever the page says.",
  "",
  "WHAT YOU ARE GIVEN: the kit " + KIT + " (read only). Read its README_page_check_6.md first, whole: it names the text to check, the records behind it and what to do. The files of text have long lines: read them in parts if your file tool asks for it. The three results are short and say most of it: read each whole first, then the reports of the checker and of the mender, whole, and of the report of the reviewer of the limit its findings (S1 and N1 to N6) and what it says of the field of eye 2007.",
  "",
  "VERDICT WORDS for a sentence: HOLDS; WRONG (say what the record has); SAYS MORE (say what the record bears); NOT FOUND. Give each sentence that is not HOLDS the words of the page that it is about (a few words, so that the place can be found by a search), the record and its line, and a wording that would hold, ready to be put into the page as it is: plain words, short sentences, no word of the code.",
  "",
  "WHAT YOU DELIVER, in your own folder " + OWN + " : report.md, written as you go: every sentence in the order of the text with its verdict and the line of its record; then the list of all that is not HOLDS, the gravest first; then what is missing. Say plainly if you find nothing wrong in a part; do not make findings up to have some.",
  "",
  "RULES.",
  "- Write nothing outside your own folder. Of the scratch space open nothing but the kit and your own folder. Nothing of the working copy of the package but its CLAUDE.md, which you are given (another worker is changing that working copy now: do not read its other files, and take nothing of its state for a record); no folder named sealed; nothing of the cache of real data in the home directory.",
  "- Run no script, no pytest and no git command; grow no eye; install nothing, download nothing. Searching a file of the kit with a search tool is reading. A sum, a share or a root that you need to hold a number you may reckon with bc on a command line, and with nothing else.",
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
    sentences_checked: { type: "integer" },
    missing_from_the_text: { type: "string" },
    parts_not_done: { type: "string" },
    refused_by_a_safeguard: { type: "string" },
  },
  required: ["report_file", "sha256_of_the_report", "in_one_paragraph", "findings_not_holds", "sentences_checked", "missing_from_the_text", "parts_not_done", "refused_by_a_safeguard"],
}

phase("Check the update")
const checker = await agent(BRIEF, { label: "reader of one update of the owner's page", phase: "Check the update", schema: SCHEMA })
return { key: "capillary_look_page_check_6", lost: !checker, folder: OWN, checker: checker || null }
