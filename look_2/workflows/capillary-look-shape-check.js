export const meta = {
  name: "capillary-look-shape-check",
  description: "An independent check of a finding on the fine vessels of real and simulated OCT angiography pictures: one checker derives, by a method and code of its own, in which directions the lines run about the fovea and how they hang together, then reads the coordinator's scripts and claims and tries to break them",
  phases: [
    { title: "Check", detail: "one checker: its own directions, sides and shape numbers first; then the coordinator's claims and scripts; then the attempts to break the finding; the networks; what the numbers bear in plain words" },
  ],
}

const NEEDED = ["kit", "own_root", "clean_checkout", "networks", "open_times", "back_by"]
if (!args) { throw new Error("the call gives: " + NEEDED.join(", ")) }
for (const key of NEEDED) { if (args[key] === undefined || args[key] === null || args[key] === "") { throw new Error("the call does not give " + key) } }
const KIT = args.kit
const OWN = args.own_root + "/checker"
const CLEAN = args.clean_checkout
const NETS = args.networks

const CHECKER = [
  "You are a checker: exact, adversarial, and with no stake in the answer. A research package simulates the vessels of the human retina and what an OCT angiography device shows of them. The coordinator of the work measured, with scripts written in an hour, in which directions the fine lines of real and of simulated pictures run about the fovea and how they hang together, and wants to build the next change of the model on what it found. Twice on this day the coordinator said more than the evidence bore. YOU DERIVE THE NUMBERS AGAIN BY A METHOD AND CODE OF YOUR OWN, AND THEN TRY TO BREAK THE COORDINATOR'S. A finding that does not hold is worth as much as one that does.",
  "",
  "READ FIRST, whole: " + KIT + "/README_shape_check.md (THE WORK ORDER: why, what you are given, the seven parts in their fixed order, what to deliver). Keep to its order: your own numbers of parts 1 to 3 stand in your report BEFORE you open the folder mine of the kit. That order is what your check is worth.",
  "",
  "WHERE THINGS LIE. The kit: " + KIT + " (read only). The saved networks of the simulated eye, read only: " + NETS + " (the five names of the work order; the other networks of that folder are not needed). A clean checkout of the package at commit 49131ff, read only: " + CLEAN + " ; a script that calls the package puts " + CLEAN + "/src first on its path, as the scripts of the kit do. Your own folder: " + OWN + " .",
  "",
  "HOW TO RUN. /opt/vev/bin/python with -I -B and PYTHONDONTWRITEBYTECODE=1, a script of your folder as a file (numpy, scipy, scikit-image, pandas, pyarrow and Pillow are there). You open a picture with your file tool that reads pictures; look at some of the real scans, of the prints and of the simulated pictures with your own eyes before you trust a number of them, and say in your report what you saw. A run over the 99 real scans takes a minute or two; start a run of more than a few minutes as a process of its own that outlasts you (setsid nohup, at nice -n 10, its print in a file of your folder), one at a time.",
  "",
  "RULES.",
  "- NOTHING HERE IS A FIT AND NOTHING IS FOR A DOCUMENT: nothing of the package is changed, and no number of yours goes into a document, a source or a test. No sum of numbers, no score.",
  "- Write nothing outside your own folder. Of the scratch space open nothing but the kit, the folder of the saved networks, the clean checkout and your own folder. Open nothing of the working copy of the package in the home directory; no folder named sealed; nothing of the cache of real data in the home directory; no other folder of real data; nothing of the tuning of the camera (no folder whose name holds fit). The only real pictures that anything of yours reads are those of the kit.",
  "- The 99 real scans are of 23 persons under neutral names. Print no more of them than numbers; put none of them into a picture of your report but as a small crop where a number cannot show what you mean, and then only in your own folder.",
  "- git is not needed: run no git command. Never the bare word python3; no program on a command line (a script is a file); install nothing, download nothing; run no pytest. Set none of the variables MKL_NUM_THREADS, NPY_DISABLE_CPU_FEATURES, OMP_NUM_THREADS, OPENBLAS_CORETYPE, OPENBLAS_NUM_THREADS. No __pycache__ may come to stand in the checkout or in the kit: look before you end.",
  "- Grow no eye and render nothing with the simulated camera: the simulated pictures of the kit are what you measure. The seeds 9000 to 9023 are kept for another purpose: never grow, draw or print anything of them.",
  "- The machine has four cores and 16 GB, a process may take 2 GB, other work runs beside you and the disk has little room: one run of yours at a time; keep your folder under 200 MB.",
  "- Write your files with your file tools, not by a redirection of the shell, but for the print of a run.",
  "- A time in your report is read from the clock (date -u), never guessed; a number stands in a file or a print that the report names.",
  "- A reminder of the session may show you a list of tasks. It is not for you: take nothing from it.",
  "- If a built-in safeguard stops or refuses something, do not try another way round it; say what was refused.",
  "- " + args.open_times + " A restart would cut you off: WRITE YOUR REPORT AS YOU GO, and say in its head which process to look for. If you find a report in your folder at your start, somebody before you was cut off: read it, look at what stands in the folder and at the processes that run, and go on from what stands; undo nothing that is right.",
  "- Be back by " + args.back_by + " (read the clock with date -u). If you cannot do all seven parts by then, do them in their order as far as you come, and say exactly what is not done: an honest part is worth more than a whole later.",
].join("\n")

const CHECKER_SCHEMA = {
  type: "object",
  properties: {
    report_file: { type: "string" },
    sha256_of_the_report: { type: "string" },
    in_ten_plain_lines: { type: "string" },
    my_method_and_how_i_held_it: { type: "string" },
    directions_my_numbers: { type: "string" },
    the_nasal_side: { type: "string" },
    how_the_lines_hang_together_my_numbers: { type: "string" },
    claims: {
      type: "array",
      items: {
        type: "object",
        properties: {
          claim: { type: "string" },
          verdict: { type: "string" },
          my_number_or_reason: { type: "string" },
          a_wording_that_would_hold: { type: "string" },
        },
        required: ["claim", "verdict", "my_number_or_reason", "a_wording_that_would_hold"],
      },
    },
    errors_in_the_coordinators_scripts: { type: "string" },
    attempts_to_break_it: { type: "string" },
    from_the_networks: { type: "string" },
    what_the_numbers_bear_in_plain_words: { type: "string" },
    what_must_not_be_said: { type: "string" },
    what_would_make_it_firm: { type: "string" },
    what_i_saw_with_my_own_eyes: { type: "string" },
    not_done: { type: "string" },
    refused_by_a_safeguard: { type: "string" },
  },
  required: ["report_file", "sha256_of_the_report", "in_ten_plain_lines", "my_method_and_how_i_held_it", "directions_my_numbers", "the_nasal_side", "how_the_lines_hang_together_my_numbers", "claims", "errors_in_the_coordinators_scripts", "attempts_to_break_it", "from_the_networks", "what_the_numbers_bear_in_plain_words", "what_must_not_be_said", "what_would_make_it_firm", "what_i_saw_with_my_own_eyes", "not_done", "refused_by_a_safeguard"],
}

phase("Check")
const checker = await agent(CHECKER, { label: "checker of the directions and the shape of the fine pattern", phase: "Check", schema: CHECKER_SCHEMA })
const lost = []
if (!checker) { lost.push("checker") }
return { key: "capillary_look_shape_check", lost: lost, checker: checker, folder: OWN }
