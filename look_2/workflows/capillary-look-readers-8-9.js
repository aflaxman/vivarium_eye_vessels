export const meta = {
  name: "capillary-look-readers-8-9",
  description: "Four independent readers, two for each of two kits and each apart from the others, look at eight simulated OCT angiography pictures of one eye and three of another beside eight real ones without knowing what each picture is, describe them for three things apart, order them by eye, and only then open the key and say what may and may not be told to the owner of the project",
  phases: [
    { title: "Read", detail: "four readers apart from each other, two a kit: the eight real pictures; every simulated variant by itself; four orders; a second eye; then the key" },
  ],
}

const NEEDED = ["kit_a", "own_root_a", "kit_b", "own_root_b", "open_times", "back_by"]
if (!args) { throw new Error("the call gives: " + NEEDED.join(", ")) }
for (const key of NEEDED) { if (args[key] === undefined || args[key] === null || args[key] === "") { throw new Error("the call does not give " + key) } }

function brief(kit, own) {
  return [
    "You are a reader: careful, plain-spoken, and with no stake in the answer. A research package simulates the vessels of the human retina and what an OCT angiography device shows of them. The owner of the project found the simulated pictures unlike real ones in one particular way, and several changes were tried since. More than once the coordinator of the work took such a picture for nearer to the real ones where an independent reader then did not see it. So nothing is told to the owner before readers who made none of the pictures have looked at them WITHOUT knowing what each one is. You are one of two such readers of this kit.",
    "",
    "READ FIRST, whole: " + kit + "/README_look_reader.md (THE WORK ORDER: why, what you are given, the four parts in their fixed order, the rules). Keep to its order: parts 1 to 3 of your report are written and saved BEFORE you open the folder key of the kit. That order is what your reading is worth.",
    "",
    "WHERE THINGS LIE. The kit: " + kit + " (read only). Your own folder: " + own + " (make it; your report is report.md in it). Another reader works apart from you in a folder beside yours: do not look for it and do not open it. Other kits and other readers' folders lie beside this kit: they are not yours, and you do not open them.",
    "",
    "HOW TO LOOK. Your file tool that reads pictures opens the sheets of the kit (the folder sheets: twenty-two files, four for the real pictures, four for each of the four sets and two for the other eye). Look at every sheet, the whole pictures and the three squares, more than once, and go back to the real pictures while you read the simulated ones. Some of the eight variants may differ from each other in little or in one place only: lay their squares side by side in your mind before you say that two are the same. You judge by eye: write no measuring script and run no program but date -u for the clock and what you need to take the SHA-256 of your finished report (sha256sum).",
    "",
    "RULES.",
    "- Write nothing outside your own folder and change nothing of the kit. Of the machine open nothing but the kit and your own folder: nothing of the scratch space beside them, nothing of the working copy of the package in the home directory, no folder named sealed, no folder of real data, nothing of the tuning of the camera (no folder whose name holds fit).",
    "- No git command, no pytest, no interpreter: nothing is to be computed. Install nothing, download nothing.",
    "- Read files with your file tool. On a command line no program of sed or awk and no loop of the shell.",
    "- Write your files with your file tools, not by a redirection of the shell.",
    "- A time in your report is read from the clock (date -u), never guessed.",
    "- Nothing of yours goes into a document, a source or a test of the package, and nothing is summed or scored: an order is an order, not a number.",
    "- No picture of the kit and no part of one is copied anywhere.",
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
    each_variant: {
      type: "array",
      items: {
        type: "object",
        properties: {
          letter: { type: "string" },
          larger_vessels: { type: "string" },
          dark_middle: { type: "string" },
          fine_vessels: { type: "string" },
          first_thing_that_tells_it_from_the_real_ones: { type: "string" },
          spiderweb: { type: "string" },
          tiny_veins_and_arteries: { type: "string" },
          how_thick_the_fine_vessels_look: { type: "string" },
          how_much_fine_vessel_there_is: { type: "string" },
          form_of_the_fine_vessels: { type: "string" },
        },
        required: ["letter", "larger_vessels", "dark_middle", "fine_vessels", "first_thing_that_tells_it_from_the_real_ones", "spiderweb", "tiny_veins_and_arteries", "how_thick_the_fine_vessels_look", "how_much_fine_vessel_there_is", "form_of_the_fine_vessels"],
      },
    },
    order_for_the_larger_vessels: { type: "string" },
    order_for_the_dark_middle: { type: "string" },
    order_for_the_fine_vessels: { type: "string" },
    order_for_the_picture_as_a_whole: { type: "string" },
    the_other_eye: { type: "string" },
    pairs_that_cannot_be_told_apart: { type: "string" },
    pairs_that_differ_in_one_respect_only: { type: "string" },
    plain_answers_before_the_key: { type: "string" },
    when_the_key_was_opened: { type: "string" },
    with_the_key: { type: "string" },
    the_earlier_readers_list_point_by_point: { type: "string" },
    what_is_still_missing_for_the_owners_point: { type: "string" },
    what_the_coordinator_must_not_say: { type: "string" },
    what_the_coordinator_may_say: { type: "string" },
    not_done: { type: "string" },
    refused_by_a_safeguard: { type: "string" },
  },
  required: ["report_file", "sha256_of_the_report", "in_ten_plain_lines", "the_real_pictures", "each_variant", "order_for_the_larger_vessels", "order_for_the_dark_middle", "order_for_the_fine_vessels", "order_for_the_picture_as_a_whole", "the_other_eye", "pairs_that_cannot_be_told_apart", "pairs_that_differ_in_one_respect_only", "plain_answers_before_the_key", "when_the_key_was_opened", "with_the_key", "the_earlier_readers_list_point_by_point", "what_is_still_missing_for_the_owners_point", "what_the_coordinator_must_not_say", "what_the_coordinator_may_say", "not_done", "refused_by_a_safeguard"],
}

phase("Read")
const READERS = [
  { name: "reader_eleven", kit: args.kit_a, own: args.own_root_a },
  { name: "reader_twelve", kit: args.kit_a, own: args.own_root_a },
  { name: "reader_thirteen", kit: args.kit_b, own: args.own_root_b },
  { name: "reader_fourteen", kit: args.kit_b, own: args.own_root_b },
]
const results = await parallel(READERS.map((reader) => () => agent(brief(reader.kit, reader.own + "/" + reader.name), { label: reader.name.replace("_", " ") + " of eleven simulated pictures beside eight real ones", phase: "Read", schema: READER_SCHEMA })))
const lost = []
READERS.forEach((reader, index) => { if (!results[index]) { lost.push(reader.name) } })
return { key: "capillary_look_readers_8_9", lost: lost, reader_eleven: results[0], reader_twelve: results[1], reader_thirteen: results[2], reader_fourteen: results[3], folders: [args.own_root_a, args.own_root_b] }
