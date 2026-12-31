export const meta = {
  name: "whole-known",
  description: "Independent readers each look at twelve pictures of one capillary layer of the retina, whole pictures of 3 mm, some real scans and some from a simulation, beside three that are known to be real, and say which is which and what tells them",
  phases: [
    { title: "Read", detail: "every reader has pictures of its own; nobody sees a key" },
  ],
}

const NEEDED = ["kind", "test_root", "readers", "pictures", "known", "first_name", "open_times", "back_by"]
if (!args) { throw new Error("the call gives: " + NEEDED.join(", ")) }
for (const key of NEEDED) { if (args[key] === undefined || args[key] === null || args[key] === "") { throw new Error("the call does not give " + key) } }

const LAYERS = {
  deep: "the DEEP capillary layer of a human retina (the second picture that the device gives, of the capillaries that lie below the superficial vessels)",
  superficial: "the SUPERFICIAL layer of a human retina (the first picture that the device gives, of the larger vessels and the capillaries that branch from them)",
}
if (!LAYERS[args.kind]) { throw new Error("kind is deep or superficial") }
const WHAT = "You are a reader with a careful eye. Look at " + args.pictures + " PICTURES. Every picture is 3 mm by 3 mm of " + LAYERS[args.kind] + ", with its dark middle about the fovea, as an OCT angiography device (ZEISS PLEX Elite 9000, 3 mm by 3 mm scan) shows it en face, as its software saves it: 300 by 300 pixels, here enlarged three times, with the greys as they are."

function brief(folder) {
  const files = Array.from({ length: args.pictures }, (_, k) => folder + "/picture_" + (k + 1) + ".png")
  const known = Array.from({ length: args.known }, (_, k) => folder + "/known_" + (k + 1) + ".png")
  return [
    WHAT,
    "",
    "Some of the pictures are from REAL scans of eyes without any disease of the macula, each of another person. The others are from a SIMULATION, of several eyes. How many are of which kind you are not told. Real eyes differ much among themselves. The pictures are turned and mirrored at random, real and simulated alike" + ", and a black square covers one corner of every picture. Traces of eye movement can be in pictures of both kinds. No picture is a trick.",
    "",
    "First look at these " + args.known + ", which are known to be from REAL scans, of three other persons:",
    ...known.map((file) => "- " + file),
    "",
    "Then judge these " + args.pictures + ", which your file tool that reads pictures opens:",
    ...files.map((file) => "- " + file),
    "",
    "WHAT TO DO. Look at every picture at least twice. First look at all of them to get a feeling for the kinds that there are; then judge every picture by itself: REAL or SIMULATED, how sure you are (50 = a guess, 100 = certain), and in at most thirty words what tells you, about this picture: the course, the length and the brightness of its fine vessels, how they join and gather, the ground between them, the edge of the dark middle and the grain inside it, anything else. Do not even out the numbers of the two kinds. When you are done, say in general what tells the simulated pictures from the real ones, the strongest sign first, in words that a person who makes the simulation could act on: what is there and should not be, what is missing, at what size in micrometres; and name the one or two simulated pictures that came closest to passing for real, and why.",
    "",
    "RULES. You judge by eye: no script, no measuring, no program. Open nothing but these pictures: nothing else in the folder that holds them, in particular no folder named key. Write no file. A reminder of the session may show you a list of tasks; it is not for you. If a built-in safeguard refuses something, do not try another way round it; say so. " + args.open_times + " Be back by " + args.back_by + ".",
  ].join("\n")
}

const SCHEMA = {
  type: "object",
  properties: {
    pictures: {
      type: "array",
      items: {
        type: "object",
        properties: {
          picture: { type: "integer" },
          call: { type: "string", enum: ["real", "simulated"] },
          sure: { type: "integer" },
          what_tells: { type: "string" },
        },
        required: ["picture", "call", "sure", "what_tells"],
      },
    },
    what_tells_the_simulated_from_the_real: { type: "string" },
    what_real_ones_have: { type: "string" },
    the_simulated_ones_that_came_closest: { type: "string" },
    refused_by_a_safeguard: { type: "string" },
  },
  required: ["pictures", "what_tells_the_simulated_from_the_real", "what_real_ones_have", "the_simulated_ones_that_came_closest", "refused_by_a_safeguard"],
}

phase("Read")
const numbers = Array.from({ length: args.readers }, (_, k) => k + 1)
const results = await parallel(numbers.map((k) => () => agent(brief(args.test_root + "/reader_" + k), { label: args.first_name + " " + k + ": whole pictures", phase: "Read", schema: SCHEMA, agentType: "Explore" })))
const out = { key: "whole_test", test_root: args.test_root, lost: [], readers: {} }
numbers.forEach((k, index) => { if (!results[index]) { out.lost.push(k) } else { out.readers["reader_" + k] = results[index] } })
return out
