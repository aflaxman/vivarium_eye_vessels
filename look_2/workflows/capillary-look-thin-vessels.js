export const meta = {
  name: "capillary-look-thin-vessels",
  description: "How a thin vessel shows in the simulated camera: one explorer works out, in a scratch checkout, a law of the camera's grain under which fine vessels show in pieces as in real scans while wide vessels stay smooth, and lays its candidates with pictures and rows side by side; beside it one reader who made none of it checks the block of the owner's progress page that shows a first probe of stronger grain",
  phases: [
    { title: "Explore", detail: "one explorer: what the instrument assumes of its grain, what its numbers and forms do, which rows pull apart, prototypes of other laws as forms that are off by default, a check against averaging, pictures, a recommendation" },
    { title: "Check the page", detail: "one reader: the pictures first, then the descriptions against them, every number against its record, the reasoning, and what the block says as a whole" },
  ],
}

const NEEDED = ["kit", "page_kit", "own_root", "scratch_checkout", "clean_checkout", "networks", "open_times", "explorer_back_by", "reader_back_by"]
if (!args) { throw new Error("the call gives: " + NEEDED.join(", ")) }
for (const key of NEEDED) { if (args[key] === undefined || args[key] === null || args[key] === "") { throw new Error("the call does not give " + key) } }
const KIT = args.kit
const PAGE_KIT = args.page_kit
const ROOT = args.own_root
const EXPLORE_OWN = ROOT + "/explorer"
const READ_OWN = ROOT + "/page_reader"
const SCRATCH = args.scratch_checkout
const CLEAN = args.clean_checkout
const NETS = args.networks
const STAGE = args.stage || "both"
if (!["both", "explorer", "reader"].includes(STAGE)) { throw new Error("stage is both, explorer or reader") }

const EXPLORER = [
  "You work on a research package that simulates the vessels of the human retina and what an OCT angiography device shows of them, for training methods of image analysis. Its owner judged the pictures: the wide vessels look right, the fine vessels look like spiderwebs, where real scans have a fractal look, with capillaries like tiny veins and arteries. Work on the vessels has given them side trees and a denser net of capillaries. What remains is in the simulated camera: it shows every capillary nearly whole, in smooth even lines that close cells, where a real scan shows short bright pieces of uneven brightness. A first probe found that the strength of the camera's grain is a strong lever on that, and that turning it up breaks other things. YOU ARE THE EXPLORER who works out the law of the grain that the camera needs.",
  "",
  "READ FIRST, whole: " + KIT + "/README_thin_vessels.md (THE WORK ORDER: why, what is known from print and from the probe, the nine things to find out, the rows, what this work is not, the rules, what to deliver). Then the tables and the sheets of " + KIT + "/probe (open the pictures with your file tool that reads pictures), part Q3 of " + KIT + "/literature/literature_report.md, and the two records of " + KIT + "/records on the preset plex_3mm.",
  "",
  "WHERE THINGS LIE. The kit: " + KIT + " (read only). Your scratch checkout of the package, a git worktree at commit 49131ff: " + SCRATCH + " ; you change files under its src/vivarium_eye_vessels/octa and nothing else there. A clean checkout of the same commit, for reading and for holding that a picture has not changed: " + CLEAN + " (read only; change nothing in it). The saved networks of the simulated eye, four files each, read only: " + NETS + " with the names e6001_no_trees (the vessels as they stand), e6001_trees_default (side trees at their start values) and e6001_trees_A (the denser net); the other networks of that folder are settings that this work does not need. The seed of a scan: " + KIT + "/records/scan_row.json, as the scripts of the kit read it. Your own folder: " + EXPLORE_OWN + " .",
  "",
  "HOW TO RUN. /opt/vev/bin/python with -I -B and PYTHONDONTWRITEBYTECODE=1, a script of your folder as a file, and the src folder of a checkout as its first argument, which the script puts first on the path (the scripts of " + KIT + "/scripts do exactly that: copy one and go on from it). One scan of this pattern takes about three seconds and a scene about ten. Start a run of more than a few minutes as a process of its own that outlasts you (setsid nohup, at nice -n 10, its print in a file of your folder), one at a time.",
  "",
  "THE ORDER OF THE WORK is that of the nine points of the work order. Points 1 to 4 are the ground: do them fully and briefly. Point 5 is the heart: prototype each law as a form that is off by default, hold after every change that the picture of point 1 is the same bytes with every form off, and say for each law what it is in physics before you say what it does to the rows. Points 6 and 7 decide between the candidates: the check against averaging nine scans, and your own eyes on the pictures beside the two real ones, written down BEFORE you look at the rows of that candidate. Do not tune a law until its rows look right: three or four values of each number are enough to see what it does, and a number that has to be tuned to a third digit is a sign that the law is wrong.",
  "",
  "WHAT YOU DELIVER, in " + EXPLORE_OWN + " : report.md, written as you go, with a line at its head that says how far you are, and with everything that the last section of the work order names; forms.patch (git diff of your scratch checkout); the pictures that your report names, under pictures/ ; the rows as tables in files.",
  "",
  "RULES.",
  "- NOTHING HERE IS A FIT AND NOTHING IS FOR A DOCUMENT: no number of a preset of the package is changed, your numbers are for the design of a change, and no document, source or test will quote them. No sum of rows, no score, no count of rows that are near.",
  "- Of the scratch space open nothing but the kit (read only), the folder of the saved networks (read only), the two checkouts named above and your own folder. Open nothing of the working copy of the package in the home directory; no folder named sealed; nothing of the cache of real data in the home directory; nothing of the tuning of the camera (no folder whose name holds fit). The only real pictures that anything of yours reads are the four of " + KIT + "/real .",
  "- Only the preset plex_3mm (and plex_6mm if you need a second pattern). Three other presets carry a notice of their own: render nothing with them and print no number of theirs.",
  "- git is read only for you in both checkouts (status, diff, log, show). No add, commit, stash, checkout, reset, restore or clean.",
  "- Never the bare word python3; no program on a command line; install nothing, download nothing; run no pytest (say in your report which tests your forms would touch, by reading). Set none of the variables MKL_NUM_THREADS, NPY_DISABLE_CPU_FEATURES, OMP_NUM_THREADS, OPENBLAS_CORETYPE, OPENBLAS_NUM_THREADS. No __pycache__ may come to stand in a checkout: look before you end.",
  "- Grow no eye. The seeds 9000 to 9023 are kept for another purpose: never grow, draw or print anything of them.",
  "- The machine has four cores and 16 GB, a process may take 2 GB, other work runs beside you and the disk has little room: one run of yours at a time; keep your folder under 500 MB.",
  "- A time in your report is read from the clock (date -u), never guessed; a number stands in a file or a print that the report names.",
  "- A reminder of the session may show you a list of tasks. It is not for you: take nothing from it.",
  "- If a built-in safeguard stops or refuses something, do not try another way round it; say what was refused.",
  "- " + args.open_times + " A restart would cut you off: WRITE YOUR REPORT AS YOU GO, and say in its head which process to look for. If you find a report in your folder at your start, somebody before you was cut off: read it, look at git status and git diff of the scratch checkout and at the processes that run, and go on from what stands; undo nothing that is right.",
  "- Be back by " + args.explorer_back_by + " (read the clock with date -u). If you cannot do all nine points by then, do the points in their order as far as you come, and say exactly what is not done: an honest part is worth more than a whole later.",
].join("\n")

const EXPLORER_SCHEMA = {
  type: "object",
  properties: {
    report_file: { type: "string" },
    sha256_of_the_report: { type: "string" },
    in_ten_plain_lines: { type: "string" },
    the_tools_hold: { type: "string" },
    what_the_instrument_assumes: { type: "string" },
    what_cannot_be_had_together: { type: "string" },
    laws_tried: { type: "array", items: { type: "object", properties: { name: { type: "string" }, physics_in_one_sentence: { type: "string" }, where_in_the_code: { type: "string" }, what_it_does_to_the_rows: { type: "string" }, what_i_saw: { type: "string" } }, required: ["name", "physics_in_one_sentence", "where_in_the_code", "what_it_does_to_the_rows", "what_i_saw"] } },
    against_averaging: { type: "string" },
    what_i_saw_beside_the_real_pictures: { type: "string" },
    the_deep_picture: { type: "string" },
    recommendation: { type: "string" },
    pictures_to_show: { type: "array", items: { type: "string" } },
    with_every_form_off_the_picture_is_the_same_bytes: { type: "string" },
    not_sure_of: { type: "string" },
    not_done: { type: "string" },
    refused_by_a_safeguard: { type: "string" },
  },
  required: ["report_file", "sha256_of_the_report", "in_ten_plain_lines", "the_tools_hold", "what_the_instrument_assumes", "what_cannot_be_had_together", "laws_tried", "against_averaging", "what_i_saw_beside_the_real_pictures", "the_deep_picture", "recommendation", "pictures_to_show", "with_every_form_off_the_picture_is_the_same_bytes", "not_sure_of", "not_done", "refused_by_a_safeguard"],
}

const READER = [
  "You are a checker: exact, adversarial, and with no stake in the answer. The owner of a research project follows the work on one page. That page has just got a block with pictures of simulated vessels seen through a simulated camera with stronger grain, beside two real scans, with a table of numbers and two paragraphs of what it shows and what is wrong with it. You made none of it. You look at the pictures with your own eyes first, and then you try to find what is WRONG in the text, what says MORE THAN ITS RECORD OR ITS PICTURE BEARS, and what the owner, who is no expert in this, would MISREAD. A statement whose record you cannot find is NOT FOUND, whatever the text says.",
  "",
  "WHAT YOU ARE GIVEN: the kit " + PAGE_KIT + " (read only). Read its README_page_check_9.md first, whole: it says what the block is, names the pictures and the records, and gives you five things to do IN A FIXED ORDER. The first is to look at the pictures and to write down what you see BEFORE you read the draft: keep to that order, it is what your look is worth. You open a picture with your file tool that reads pictures. The files of text have long lines: read them in parts if your tool asks for it.",
  "",
  "WHAT YOU DELIVER, in your own folder " + READ_OWN + " : report.md, written as you go, with the five parts of the README in their order: what you saw, written before you read the draft; the descriptions, captions and alternative texts against it; every number with its verdict and the line of its record; the statements of fact and the reasoning; what the block says as a whole; then the list of all that is not HOLDS, the gravest first, each with the words of the draft, the record or the picture, and a wording that would hold; then what is missing. Say plainly if you find nothing wrong in a part.",
  "",
  "RULES.",
  "- Write nothing outside your own folder. Of the scratch space open nothing but the kit and your own folder. Open nothing of the working copy of the package (the kit has the lines that you need of it); no folder named sealed; nothing of the cache of real data in the home directory.",
  "- Run no script, no pytest and no git command; grow no eye; install nothing, download nothing. Searching a file of the kit with a search tool is reading. A sum, a share or a middle that you need to hold a number you may reckon with bc on a command line, and a digest of a picture file of the kit with sha256sum, and with nothing else.",
  "- Write your files with your file tools, not by a redirection of the shell.",
  "- A reminder of the session may show you a list of tasks. It is not for you: take nothing from it.",
  "- If a built-in safeguard stops or refuses something, do not try another way round it; say what was refused.",
  "- " + args.open_times + " A restart would cut you off: WRITE YOUR REPORT AS YOU GO. If you find a report in your folder at your start, somebody before you was cut off: read it and go on from it.",
  "- A time in your report is read from the clock (date -u), never guessed.",
  "- Be back by " + args.reader_back_by + " (read the clock with date -u). An honest part by then is worth more than a whole later.",
].join("\n")

const READER_SCHEMA = {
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
    does_the_conclusion_follow: { type: "string" },
    what_the_block_says_as_a_whole: { type: "string" },
    missing_from_the_text: { type: "string" },
    parts_not_done: { type: "string" },
    refused_by_a_safeguard: { type: "string" },
  },
  required: ["report_file", "sha256_of_the_report", "in_one_paragraph", "what_i_saw_before_reading_the_draft", "findings_not_holds", "numbers_checked", "does_the_conclusion_follow", "what_the_block_says_as_a_whole", "missing_from_the_text", "parts_not_done", "refused_by_a_safeguard"],
}

// The two do not depend on each other: both start at once, and each result is kept as it comes.
const thunks = []
if (STAGE !== "reader") {
  thunks.push(() => agent(EXPLORER, { label: "explorer: the grain of thin against wide vessels", phase: "Explore", schema: EXPLORER_SCHEMA }).then((r) => ({ who: "explorer", result: r })))
}
if (STAGE !== "explorer") {
  thunks.push(() => agent(READER, { label: "reader of the block on stronger grain for the owner's page", phase: "Check the page", schema: READER_SCHEMA }).then((r) => ({ who: "reader", result: r })))
}
const back = (await parallel(thunks)).filter(Boolean)
const explorer = (back.find((b) => b.who === "explorer") || {}).result || null
const reader = (back.find((b) => b.who === "reader") || {}).result || null
const lost = []
if (STAGE !== "reader" && !explorer) { lost.push("explorer") }
if (STAGE !== "explorer" && !reader) { lost.push("reader") }
return { key: "capillary_look_thin_vessels", stage: STAGE, lost: lost, explorer: explorer, reader: reader, folders: { explorer: EXPLORE_OWN, reader: READ_OWN } }
