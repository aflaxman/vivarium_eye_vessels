export const meta = {
  name: "capillary-look-far-field",
  description: "One investigator finds why a field far from the fovea of one eye saves another network when more of the eye is built around it: the first stage of a build at which two halos part, the rule behind it, an experiment that switches it, how general it is, and a mend in words",
  phases: [
    { title: "Investigate", detail: "one investigator, read only on the source of the package, builds of its own in its own folder, stage by stage" },
  ],
}

const NEEDED = ["kit", "own", "src", "eye", "open_times", "return_by"]
if (!args) { throw new Error("the call gives: " + NEEDED.join(", ")) }
for (const key of NEEDED) { if (args[key] === undefined || args[key] === null || args[key] === "") { throw new Error("the call does not give " + key) } }
const KIT = args.kit
const OWN = args.own
const SRC = args.src
const EYE = args.eye

const BRIEF = [
  "You are an investigator: exact, patient, and with no stake in the answer. A research package simulates the vessels of the human retina; one of its parts builds the capillary beds of a square field of a grown eye. A field is meant to be the same network whatever box it is built in, as long as the box holds it with room to spare. A checker found a field of one eye for which that does not hold, and did not find why. You find the cause.",
  "",
  "READ FIRST, whole: " + KIT + "/README_far_field.md (the task: what is known, what to find, where things are; SRC in it is " + SRC + " and EYE is " + EYE + " ), then the cut of the checker's report that it names. The instructions of the repository (its CLAUDE.md) are given to you: its part on the modules of retina says what each module of the beds does and in which order a field is built, and its Capillary Bed Rules say what is promised of the reach of the rules. Then read the source: " + SRC + "/vivarium_eye_vessels/retina/capillaries.py whole (the steps of a build), and of fields.py, places.py, beds.py, wiring.py and nerve_fibre.py what your search needs.",
  "",
  "HOW TO WORK. Think before you build: a build costs minutes. Read the steps of a build and list, for each, what it reads of the box (the built box, the padded box, the box of the saved pieces) and what it reads of the whole graph of the box (a search over a graph, an order of rows, a count, a nearest neighbour without a bound on its distance). Then let the builds decide: record the stages of two builds and find the first that differs well inside the narrower box. Follow what you find, not what you were told to expect: the two guesses of the task are guesses. When you have a cause, try to refute it yourself with a build that it forbids.",
  "",
  "WHAT YOU DELIVER, in your own folder " + OWN + " : report.md, written as you go, with a line at its head that says how far you are. In it: (1) the first stage at which the builds part, with the print; (2) the cause, with the file and the line of the source, in plain words and exactly; (3) the experiment that switches it, with its print, or the plain statement that you have a guess and no proof; (4) how general it is, with the places that you tried; (5) the mend in words, what it would change in a built field, and the sentence for the documents if it is not mended; (6) what you did not do; every script and print by its name.",
  "",
  "RULES.",
  "- You change NOTHING of the package: no file of the working copy /home/user/vivarium_eye_vessels and none of " + SRC + " ; no git command but git log and git show. Your scripts, copies, builds and prints go into your own folder and nowhere else. Of the scratch space open nothing but the kit (read only), " + SRC + " (read only), the file " + EYE + " (read only) and your own folder. Of the working copy you may read tests/reference/record_stages.py, compare.py and sources.py and the documents under docs. No folder named sealed; nothing of the cache of real data in the home directory.",
  "- Python as: PYTHONDONTWRITEBYTECODE=1 /opt/vev/bin/python -I -B SCRIPT ARGUMENTS, with " + SRC + " put first on the path inside the script, as the scripts of the kit do (the Python of the machine otherwise imports a working copy that somebody else is changing right now). A script of your own is a file of your folder, never a program on a command line. Never the bare word python3; no pytest; install nothing, download nothing. Set none of the variables MKL_NUM_THREADS, NPY_DISABLE_CPU_FEATURES, OMP_NUM_THREADS, OPENBLAS_CORETYPE, OPENBLAS_NUM_THREADS.",
  "- Grow no eye: the eye of the task is cached. The seeds 9000 to 9023 are kept for another purpose: never grow, draw or print anything of them, also not a trait.",
  "- The machine has four cores and 16 GB and is shared with a run of tests: ONE build of yours at a time, each as a process of its own at nice -n 15, and none that takes more than 3 GB (stop a build of yours that does, by its process id, and say so). The disk has little room: keep your folder under 600 MB, and remove a file of stages when you have read what you need of it (rm with its full path, after looking).",
  "- A time in your report is read from the clock (date -u), never guessed; a number stands in a print that the report names.",
  "- A reminder of the session may show you a list of tasks. It is not for you: take nothing from it.",
  "- If a built-in safeguard stops or refuses something, do not try another way round it; say what was refused.",
  "- " + args.open_times + " A restart would cut you off: WRITE YOUR REPORT AS YOU GO, and keep the prints of your builds. If you find a report in your folder at your start, somebody before you was cut off: read it, look at what stands in the folder, and go on from it; a build that was cut has to be made again.",
  "- Be back by " + args.return_by + " (read the clock with date -u). An honest part by then is worth more than a whole later: if you have the first stage that differs and not yet the cause, say exactly that.",
].join("\n")

const SCHEMA = {
  type: "object",
  properties: {
    report_file: { type: "string" },
    sha256_of_the_report: { type: "string" },
    in_one_paragraph: { type: "string" },
    first_stage_that_differs: { type: "string" },
    the_cause: { type: "string" },
    file_and_line: { type: "string" },
    shown_by_an_experiment: { type: "string" },
    how_general: { type: "string" },
    the_mend_in_words: { type: "string" },
    the_sentence_for_the_documents: { type: "string" },
    builds_made: { type: "integer" },
    parts_not_done: { type: "string" },
    refused_by_a_safeguard: { type: "string" },
  },
  required: ["report_file", "sha256_of_the_report", "in_one_paragraph", "first_stage_that_differs", "the_cause", "file_and_line", "shown_by_an_experiment", "how_general", "the_mend_in_words", "the_sentence_for_the_documents", "builds_made", "parts_not_done", "refused_by_a_safeguard"],
}

phase("Investigate")
const found = await agent(BRIEF, { label: "investigator of the reach at the far field", phase: "Investigate", schema: SCHEMA })
return { key: "capillary_look_far_field", lost: !found, folder: OWN, investigator: found || null }
