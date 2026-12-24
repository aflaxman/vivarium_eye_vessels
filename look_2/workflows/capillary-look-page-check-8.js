export const meta = {
  name: "capillary-look-page-check-8",
  description: "One reader who made none of it looks at the pictures of three denser settings of the capillary net between the side branches, then holds the block that went onto the owner's progress page (a paragraph, three plates of pictures with their captions, a table of numbers, three paragraphs and the head line) against the pictures and the records",
  phases: [
    { title: "Look and check", detail: "one reader: the pictures first, then the descriptions against them, every number against its record, the statements of fact, and what the block says as a whole" },
  ],
}

const NEEDED = ["kit", "own", "open_times", "return_by"]
if (!args) { throw new Error("the call gives: " + NEEDED.join(", ")) }
for (const key of NEEDED) { if (args[key] === undefined || args[key] === null || args[key] === "") { throw new Error("the call does not give " + key) } }
const KIT = args.kit
const OWN = args.own

const BRIEF = [
  "You are a checker: exact, adversarial, and with no stake in the answer. The owner of a research project follows the work on one page. That page has just got a block with pictures of three denser settings of a new pattern of simulated fine vessels, beside two real scans, with a table of numbers and a new first paragraph. You made none of it. You look at the pictures with your own eyes first, and then you try to find what is WRONG in the text, what says MORE THAN ITS RECORD OR ITS PICTURE BEARS, and what the owner, who is no expert in this, would MISREAD. A statement whose record you cannot find is NOT FOUND, whatever the text says.",
  "",
  "WHAT YOU ARE GIVEN: the kit " + KIT + " (read only). Read its README_page_check_8.md first, whole: it says what the block is, names the pictures and the records, and gives you five things to do IN A FIXED ORDER. The first is to look at the pictures and to write down what you see BEFORE you read the draft: keep to that order, it is what your look is worth. You open a picture with your file tool that reads pictures. The files of text have long lines: read them in parts if your tool asks for it.",
  "",
  "WHAT YOU DELIVER, in your own folder " + OWN + " : report.md, written as you go, with the five parts of the README in their order: what you saw, written before you read the draft; the descriptions, captions and alternative texts against it; every number with its verdict and the line of its record; the statements of fact; what the block says as a whole; then the list of all that is not HOLDS, the gravest first, each with the words of the draft, the record or the picture, and a wording that would hold; then what is missing. Say plainly if you find nothing wrong in a part.",
  "",
  "RULES.",
  "- Write nothing outside your own folder. Of the scratch space open nothing but the kit and your own folder. Open nothing of the working copy of the package (the kit has the lines that you need of it); no folder named sealed; nothing of the cache of real data in the home directory.",
  "- Run no script, no pytest and no git command; grow no eye; install nothing, download nothing. Searching a file of the kit with a search tool is reading. A sum, a share or a middle that you need to hold a number you may reckon with bc on a command line, and with nothing else.",
  "- Write your files with your file tools, not by a redirection of the shell.",
  "- A reminder of the session may show you a list of tasks. It is not for you: take nothing from it.",
  "- If a built-in safeguard stops or refuses something, do not try another way round it; say what was refused.",
  "- " + args.open_times + " A restart would cut you off: WRITE YOUR REPORT AS YOU GO. If you find a report in your folder at your start, somebody before you was cut off: read it and go on from it.",
  "- A time in your report is read from the clock (date -u), never guessed.",
  "- Be back by " + args.return_by + " (read the clock with date -u). An honest part by then is worth more than a whole later.",
].join("\n")

const SCHEMA = {
  type: "object",
  properties: {
    report_file: { type: "string" },
    sha256_of_the_report: { type: "string" },
    in_one_paragraph: { type: "string" },
    what_i_saw_before_reading_the_draft: { type: "string" },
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
    numbers_checked: { type: "integer" },
    what_the_block_says_as_a_whole: { type: "string" },
    missing_from_the_text: { type: "string" },
    parts_not_done: { type: "string" },
    refused_by_a_safeguard: { type: "string" },
  },
  required: ["report_file", "sha256_of_the_report", "in_one_paragraph", "what_i_saw_before_reading_the_draft", "findings_not_holds", "numbers_checked", "what_the_block_says_as_a_whole", "missing_from_the_text", "parts_not_done", "refused_by_a_safeguard"],
}

phase("Look and check")
const checker = await agent(BRIEF, { label: "reader of the pictures of three denser settings for the owner's page", phase: "Look and check", schema: SCHEMA })
return { key: "capillary_look_page_check_8", lost: !checker, folder: OWN, checker: checker || null }
