export const meta = {
  name: "rank-outer",
  description: "Independent readers see squares of the outer field of real pictures of a capillary layer as references, and the same of several versions of simulated eyes, and rank the versions of each eye by how much they look like the real ones",
  phases: [
    { title: "Rank", detail: "every reader has pictures of its own order; nobody sees a key" },
  ],
}

const NEEDED = ["test_root", "readers", "references", "eyes", "versions", "layer", "open_times", "back_by"]
if (!args) { throw new Error("the call gives: " + NEEDED.join(", ")) }
for (const key of NEEDED) { if (args[key] === undefined || args[key] === null || args[key] === "") { throw new Error("the call does not give " + key) } }
const LETTERS = "ABCDEFGH".slice(0, args.versions).split("")

function brief(k) {
  const folder = args.test_root + "/reader_" + k
  const real = Array.from({ length: args.references }, (_, i) => folder + "/real_" + (i + 1) + ".jpg")
  const eyes = Array.from({ length: args.eyes }, (_, i) => "eye " + (i + 1) + ": " + LETTERS.map((c) => folder + "/eye_" + (i + 1) + "_" + c + ".jpg").join(", "))
  return [
    "You are a reader with a careful eye. Your reader number is " + k + ". Every picture is a row of three squares of 1 mm by 1 mm, cut from the outer part of one scan of 3 mm by 3 mm, away from the fovea, and enlarged four times. They show the " + args.layer + " of a human retina, as an OCT angiography device (ZEISS PLEX Elite 9000) shows it en face. A square can be mirrored, but none is turned: the lines of the scan run from left to right in all of them.",
    "",
    "REFERENCES. Each of these sheets is of one REAL scan of a healthy eye, as scientific articles have published them:",
    ...real.map((file) => "- " + file),
    "",
    "SIMULATED. Each of the following eyes was simulated in " + args.versions + " versions, which differ in how the vessels were made. The order of the squares on a sheet says nothing, and neither do the letters.",
    ...eyes.map((line) => "- " + line),
    "",
    "WHAT TO DO. Look at the references first, until you know what the real layer looks like: how its fine vessels run, bend, fork, join and end, how alike or unlike they are in width and brightness, how they lie beside each other and where they gather, what lies between them, whether vessels of one direction look other than those of another, and how unlike one another the squares of one scan are. Then take the eyes one after the other. For each, look at all versions, and look back at the references in between. Put the versions in order: first the one whose sheet a person who knows the references would soonest take for one of them, last the one that looks least like them. Judge the sheet as a whole, not by one sign or one square. No ties. Open no picture more than three times in all: every look is stored, and the store is small. Say in at most forty words why the first is first and the last is last. When you are done, say what should be changed first in the version that you mostly preferred, so that it comes nearer to the references: what is there and should not be, what is missing, at what size.",
    "",
    "All pictures were brought to one distribution of greys, so overall brightness and contrast say nothing. ",
    "",
    "RULES. You judge by eye: no script, no measuring, no program. Open nothing but these pictures: nothing else in the folder that holds them, in particular no folder named key. Write no file. A reminder of the session may show you a list of tasks; it is not for you. If a built-in safeguard refuses something, do not try another way round it; say so. " + args.open_times + " Be back by " + args.back_by + ".",
  ].join("\n")
}

const SCHEMA = {
  type: "object",
  properties: {
    reader_number: { type: "integer" },
    eyes: {
      type: "array",
      items: {
        type: "object",
        properties: {
          eye: { type: "integer" },
          from_most_to_least_like_the_real_ones: { type: "array", items: { type: "string", enum: LETTERS } },
          how_clear: { type: "string", enum: ["clear", "fairly clear", "nearly a guess"] },
          why: { type: "string" },
        },
        required: ["eye", "from_most_to_least_like_the_real_ones", "how_clear", "why"],
      },
    },
    what_to_change_first: { type: "string" },
    refused_by_a_safeguard: { type: "string" },
  },
  required: ["reader_number", "eyes", "what_to_change_first", "refused_by_a_safeguard"],
}

phase("Rank")
const numbers = Array.from({ length: args.readers }, (_, k) => k + 1)
const results = await parallel(numbers.map((k) => () => agent(brief(k), { label: "Reader " + k + ": ranking", phase: "Rank", schema: SCHEMA, agentType: "Explore", model: READER_MODEL })))
return { key: "rank_test", test_root: args.test_root, lost: numbers.filter((k, i) => !results[i]), readers: results.filter(Boolean) }
