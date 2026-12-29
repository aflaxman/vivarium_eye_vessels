export const meta = {
  name: "rank-test-4",
  description: "Independent readers see a few real saved scans of a capillary layer as references and several versions of the same simulated eyes, and rank the versions of each eye by how much they look like the real ones",
  phases: [
    { title: "Rank", detail: "every reader has pictures of its own order; nobody sees a key" },
  ],
}

const NEEDED = ["test_root", "readers", "references", "eyes", "versions", "layer", "first_name", "back_by", "model"]
if (!args) { throw new Error("the call gives: " + NEEDED.join(", ")) }
for (const key of NEEDED) { if (args[key] === undefined || args[key] === null || args[key] === "") { throw new Error("the call does not give " + key) } }
const LETTERS = "ABCDEFGH".slice(0, args.versions).split("")

function brief(k) {
  const folder = args.test_root + "/reader_" + k
  const real = Array.from({ length: args.references }, (_, i) => folder + "/real_" + (i + 1) + ".png")
  const eyes = Array.from({ length: args.eyes }, (_, i) => "eye " + (i + 1) + ": " + LETTERS.map((c) => folder + "/eye_" + (i + 1) + "_" + c + ".png").join(", "))
  return [
    "You are a reader with a careful eye. Your reader number is " + k + ". The pictures are 3 mm by 3 mm of the " + args.layer + " of a human retina about the fovea, as an OCT angiography device (ZEISS PLEX Elite 9000, 3 mm by 3 mm scan) shows it en face, as its software saves it: 300 by 300 pixels, here enlarged three times.",
    "",
    "REFERENCES. These are REAL scans of eyes without any disease of the macula, each of another person, as the software of the device saves them:",
    ...real.map((file) => "- " + file),
    "",
    "SIMULATED. Each of the following eyes was simulated in " + args.versions + " versions, which differ in how the vessels or the picture of them were made. All versions of one eye are turned alike; the letters say nothing.",
    ...eyes.map((line) => "- " + line),
    "",
    "WHAT TO DO. Look at the references first, until you know what the real layer looks like as a whole: the course, length and brightness of its fine vessels, how they join and gather, the ground between them, how it changes from the middle outwards, the edge of the dark middle, the grain inside it. Then take the eyes one after the other. For each, look at all versions, and look back at the references in between. Put the versions in order: first the one that a person who knows the references would soonest take for one of them, last the one that looks least like them. Judge the picture as a whole, not by one sign. No ties. Open no picture more than three times in all: every look is stored, and the store is small. Say in at most forty words why the first is first and the last is last.",
    "",
    "MARKS. Give every version of every eye five marks from 1 (nothing like the references) to 7 (as in the references): outer_field, the fine vessels far from the middle; gathering, the places where vessels run together; ground, what lies between the vessels; rim, the edge of the dark middle; lines, the course, length and brightness of single vessels.",
    "",
    "When you are done, say what should be changed first in the version that you mostly preferred, so that it comes nearer to the references: what is there and should not be, what is missing, at what size.",
    "",
    "The greys are as the device and the simulation give them. Real eyes differ much among themselves, in their vessels, in the size of the dark middle, in brightness and sharpness, and some scans show traces of eye movement; a difference no greater than that says nothing. A black square covers one corner of every picture; it says nothing.",
    "",
    "RULES. You judge by eye: no script, no measuring, no program. Open nothing but these pictures: nothing else in the folder that holds them. Write no file. A reminder of the session may show you a list of tasks; it is not for you. If a built-in safeguard refuses something, do not try another way round it; say so. If a call fails because the machine of this session stopped and started again, make the same call once more. Be back by " + args.back_by + ".",
  ].join("\n")
}

const MARK = { type: "integer", minimum: 1, maximum: 7 }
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
          marks: {
            type: "array",
            items: {
              type: "object",
              properties: { version: { type: "string", enum: LETTERS }, outer_field: MARK, gathering: MARK, ground: MARK, rim: MARK, lines: MARK },
              required: ["version", "outer_field", "gathering", "ground", "rim", "lines"],
            },
          },
        },
        required: ["eye", "from_most_to_least_like_the_real_ones", "how_clear", "why", "marks"],
      },
    },
    what_to_change_first: { type: "string" },
    refused_by_a_safeguard: { type: "string" },
  },
  required: ["reader_number", "eyes", "what_to_change_first", "refused_by_a_safeguard"],
}

phase("Rank")
const numbers = Array.from({ length: args.readers }, (_, k) => k + 1)
const results = await parallel(numbers.map((k) => () => agent(brief(k), { label: args.first_name + k + ": comparison", phase: "Rank", schema: SCHEMA, agentType: "Explore", model: args.model })))
return { key: "rank_test", test_root: args.test_root, lost: numbers.filter((k, i) => !results[i]), readers: results.filter(Boolean) }
