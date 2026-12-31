export const meta = {
  name: "part-alone",
  description: "Independent readers each look at parts of pictures of one capillary layer of the retina, some cut out of real scans and some out of pictures made by one simulation, beside four that are known to be real, and say which is which, how real the fine vessels look and what tells them",
  phases: [
    { title: "Read", detail: "every reader has parts of its own; nobody sees a key" },
  ],
}

const NEEDED = ["place", "test_root", "readers", "pictures", "known", "first_name", "open_times", "back_by"]
if (!args) { throw new Error("the call gives: " + NEEDED.join(", ")) }
for (const key of NEEDED) { if (args[key] === undefined || args[key] === null || args[key] === "") { throw new Error("the call does not give " + key) } }

const PLACES = {
  outer: "a square of 1 mm by 1 mm out of a corner of a picture of 3 mm by 3 mm, 100 by 100 pixels, here enlarged eight times: the outer field, far from the dark middle about the fovea",
  outer_small: "a square of 1 mm by 1 mm out of a corner of a picture of 3 mm by 3 mm, 100 by 100 pixels, here enlarged three times: the outer field, far from the dark middle about the fovea",
  middle: "a square of 1.5 mm by 1.5 mm out of the middle of a picture of 3 mm by 3 mm, 150 by 150 pixels, here enlarged six times: the dark middle about the fovea and the vessels round it",
  quarter: "a square of 1.5 mm by 1.5 mm at a corner of a picture of 3 mm by 3 mm, 150 by 150 pixels, here enlarged six times: a quarter of the picture, with a part of the dark middle about the fovea at one corner",
}
if (!PLACES[args.place]) { throw new Error("place is outer, outer_small, middle or quarter") }
const WHAT = "You are a reader with a careful eye. Look at " + args.pictures + " PICTURES. Every one is " + PLACES[args.place] + ". The pictures are of the DEEP capillary layer of a human retina (the capillaries that lie below the superficial vessels), as an OCT angiography device (ZEISS PLEX Elite 9000, 3 mm by 3 mm scan) shows it en face and as its software saves it, with the greys as they are."

function brief(folder) {
  const files = Array.from({ length: args.pictures }, (_, k) => folder + "/picture_" + (k + 1) + ".png")
  const known = Array.from({ length: args.known }, (_, k) => folder + "/known_" + (k + 1) + ".png")
  return [
    WHAT,
    "",
    "Some of the pictures are cut out of REAL scans of eyes without any disease of the macula, just as the device saved them. The others are cut out of pictures that were MADE by a simulation of the vessels and of the device. How many are of which kind you are not told; it can be few or many. Real eyes differ much among themselves. The pictures are turned and mirrored at random, all alike. Traces of eye movement can be in pictures of any kind.",
    "",
    "First look at these " + args.known + ", which are known to be cut out of REAL scans, of other eyes:",
    ...known.map((file) => "- " + file),
    "",
    "Then judge these " + args.pictures + ", which your file tool that reads pictures opens:",
    ...files.map((file) => "- " + file),
    "",
    "WHAT TO DO. First look at all of them to get a feeling for the kinds that there are; then judge every picture by itself: REAL (cut out of a real scan) or MADE, how sure you are (50 = a guess, 100 = certain), and in at most twenty-five words what tells you, about this picture: the course, the length, the width and the brightness of its fine vessels, how they join and gather, the ground between them, anything else. Then give for the same picture a mark from 0 to 100 for how real its FINE VESSELS look to you, whatever the rest looks like: 0 = plainly drawn by a program, 100 = just as in the known real ones. Do not even out the numbers of the kinds. When you are done, say in general what tells the simulated pictures from the real ones, the strongest sign first, in words that a person who makes the simulation could act on: what is there and should not be, what is missing, at what size in micrometres; and name the one or two made pictures that came closest to passing for real, and why.",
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
          call: { type: "string", enum: ["real", "made"] },
          sure: { type: "integer" },
          what_tells: { type: "string" },
          how_real_the_fine_vessels: { type: "integer" },
        },
        required: ["picture", "call", "sure", "what_tells", "how_real_the_fine_vessels"],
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
const results = await parallel(numbers.map((k) => () => agent(brief(args.test_root + "/reader_" + k), { label: args.first_name + " " + k + ": parts", phase: "Read", schema: SCHEMA, agentType: "Explore" })))
const out = { key: "part_test", test_root: args.test_root, lost: [], readers: {} }
numbers.forEach((k, index) => { if (!results[index]) { out.lost.push(k) } else { out.readers["reader_" + k] = results[index] } })
return out
