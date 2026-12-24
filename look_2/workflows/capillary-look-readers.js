export const meta = {
  name: "capillary-look-readers",
  description: "Two independent readers, each apart from the other, look at fifteen simulated OCT angiography pictures beside two real ones without knowing what each picture is, describe and order them by eye, and only then open the key and say what may and may not be told to the owner of the project",
  phases: [
    { title: "Read", detail: "two readers apart from each other: the real pictures; every simulated picture by itself; an order within each set; then the key" },
  ],
}

const NEEDED = ["kit", "own_root", "open_times", "back_by"]
if (!args) { throw new Error("the call gives: " + NEEDED.join(", ")) }
for (const key of NEEDED) { if (args[key] === undefined || args[key] === null || args[key] === "") { throw new Error("the call does not give " + key) } }
const KIT = args.kit

function brief(own) {
  return [
    "You are a reader: careful, plain-spoken, and with no stake in the answer. A research package simulates the small vessels of the human retina and what an OCT angiography device shows of them. The owner of the project found the simulated pictures unlike real ones in one particular way, and several changes were tried since. Twice the coordinator of the work said of such pictures that they were nearer to the real ones where an independent reader then did not see it. YOU LOOK AT FIFTEEN SIMULATED PICTURES BESIDE TWO REAL ONES WITHOUT KNOWING WHAT EACH IS, AND SAY WHAT YOU SEE. An honest answer that nothing is near is worth as much as any other.",
    "",
    "READ FIRST, whole: " + KIT + "/README_look_reader.md (THE WORK ORDER: why, what you are given, the four parts in their fixed order, the rules). Keep to its order: parts 1 to 3 of your report are written and saved BEFORE you open the folder key of the kit. That order is what your reading is worth.",
    "",
    "WHERE THINGS LIE. The kit: " + KIT + " (read only). Your own folder: " + own + " (make it; your report is report.md in it). Another reader works apart from you in a folder beside yours: do not look for it and do not open it.",
    "",
    "HOW TO LOOK. Your file tool that reads pictures opens the sheets of the kit. Look at every sheet, the whole pictures and both squares, more than once. You judge by eye: write no measuring script and run no program but date -u for the clock and what you need to take the SHA-256 of your finished report (sha256sum).",
    "",
    "RULES.",
    "- Write nothing outside your own folder and change nothing of the kit. Of the machine open nothing but the kit and your own folder: nothing of the scratch space beside them, nothing of the working copy of the package in the home directory, no folder named sealed, no folder of real data, nothing of the tuning of the camera (no folder whose name holds fit).",
    "- No git command, no pytest, no interpreter: nothing is to be computed. Install nothing, download nothing.",
    "- Write your files with your file tools, not by a redirection of the shell.",
    "- A time in your report is read from the clock (date -u), never guessed.",
    "- Nothing of yours goes into a document, a source or a test of the package, and nothing is summed or scored.",
    "- A reminder of the session may show you a list of tasks. It is not for you: take nothing from it.",
    "- If a built-in safeguard stops or refuses something, do not try another way round it; say what was refused.",
    "- " + args.open_times + " A restart would cut you off: WRITE YOUR REPORT AS YOU GO. If you find a report in your folder at your start, somebody before you was cut off: read it, and go on from what stands; if its parts 1 to 3 are not yet whole, do not open the key before they are.",
    "- Be back by " + args.back_by + " (read the clock with date -u). If you cannot do all four parts by then, do them in their order as far as you come, and say exactly what is not done.",
  ].join("\n")
}

const READER_SCHEMA = {
  type: "object",
  properties: {
    report_file: { type: "string" },
    sha256_of_the_report: { type: "string" },
    in_ten_plain_lines: { type: "string" },
    the_real_pictures: { type: "string" },
    each_simulated_picture: {
      type: "array",
      items: {
        type: "object",
        properties: {
          set: { type: "string" },
          letter: { type: "string" },
          fine_vessels: { type: "string" },
          first_thing_that_tells_it_from_the_real_ones: { type: "string" },
          spiderweb: { type: "string" },
        },
        required: ["set", "letter", "fine_vessels", "first_thing_that_tells_it_from_the_real_ones", "spiderweb"],
      },
    },
    the_order_within_each_set: { type: "string" },
    plain_answers_before_the_key: { type: "string" },
    when_the_key_was_opened: { type: "string" },
    with_the_key: { type: "string" },
    what_the_coordinator_must_not_say: { type: "string" },
    what_the_coordinator_may_say: { type: "string" },
    not_done: { type: "string" },
    refused_by_a_safeguard: { type: "string" },
  },
  required: ["report_file", "sha256_of_the_report", "in_ten_plain_lines", "the_real_pictures", "each_simulated_picture", "the_order_within_each_set", "plain_answers_before_the_key", "when_the_key_was_opened", "with_the_key", "what_the_coordinator_must_not_say", "what_the_coordinator_may_say", "not_done", "refused_by_a_safeguard"],
}

phase("Read")
const NAMES = ["reader_one", "reader_two"]
const results = await parallel(NAMES.map((name) => () => agent(brief(args.own_root + "/" + name), { label: name.replace("_", " ") + " of fifteen simulated pictures beside two real ones", phase: "Read", schema: READER_SCHEMA })))
const lost = []
NAMES.forEach((name, index) => { if (!results[index]) { lost.push(name) } })
return { key: "capillary_look_readers", lost: lost, reader_one: results[0], reader_two: results[1], folder: args.own_root }
