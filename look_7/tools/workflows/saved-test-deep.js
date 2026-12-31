export const meta = {
  name: "saved-test-deep",
  description: "Independent readers each look at some ten whole pictures, 3 mm across, of the deep capillary layer of the retina, real and simulated, without knowing which is which, and say for every picture whether it is real or simulated, how sure they are and what tells them",
  phases: [
    { title: "Read", detail: "every reader has pictures of its own; nobody sees a key" },
  ],
}

const NEEDED = ["test_root", "readers", "pictures", "first_name", "open_times", "back_by"]
if (!args) { throw new Error("the call gives: " + NEEDED.join(", ")) }
for (const key of NEEDED) { if (args[key] === undefined || args[key] === null || args[key] === "") { throw new Error("the call does not give " + key) } }

function brief(folder) {
  const files = Array.from({ length: args.pictures }, (_, k) => folder + "/picture_" + (k + 1) + ".png")
  return [
    "You are a reader with a careful eye. Look at " + args.pictures + " pictures. Every picture is 3 mm by 3 mm of the DEEP capillary layer of a human retina (the second picture that the device gives, of the capillaries that lie below the superficial vessels), with its dark middle about the fovea, as an OCT angiography device (ZEISS PLEX Elite 9000, 3 mm by 3 mm scan) shows it en face, as its software saves it: 300 by 300 pixels, here enlarged three times.",
    "",
    "Some of the pictures are REAL scans of eyes without any disease of the macula, each of another person, as the software of the device saves them. The others are from a SIMULATION, of several eyes, some better than others. How many are of which kind you are not told; it may also be that nearly all are of one kind. The greys are as the device and the simulation give them; real eyes differ much among themselves, in their vessels, in the size of the dark middle, in brightness and sharpness, and some scans show traces of eye movement. The pictures are turned and mirrored at random, real and simulated alike, and a black square covers one corner of every picture. No picture is a trick: nothing else was drawn over a real one.",
    "",
    "The pictures, which your file tool that reads pictures opens:",
    ...files.map((file) => "- " + file),
    "",
    "WHAT TO DO. Look at every picture at least twice. First look at all of them to get a feeling for the kinds that there are; then judge every picture by itself: REAL or SIMULATED, how sure you are (50 = a guess, 100 = certain), and in at most thirty words what tells you, about this picture: the course, the length and the brightness of its fine vessels, how they join and gather, the ground between them, the edge of the dark middle and the grain inside it, anything else. Do not even out the numbers of the two kinds. When you are done, say in general what tells the simulated pictures from the real ones, the strongest sign first, in words that a person who makes the simulation could act on: what is there and should not be, what is missing, at what size; and name the one or two simulated pictures that came closest to passing for real, and why.",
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
