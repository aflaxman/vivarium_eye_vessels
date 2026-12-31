export const meta = {
  name: "lines-or-pieces",
  description: "Independent readers each look at twelve pictures of the deep capillary layer of the retina, either drawings of its lines alone or small enlarged pieces, some from real scans and some from a simulation, beside three that are known to be real, and say which is which and what tells them",
  phases: [
    { title: "Read", detail: "every reader has pictures of its own; nobody sees a key" },
  ],
}

const NEEDED = ["kind", "test_root", "readers", "pictures", "known", "first_name", "open_times", "back_by"]
if (!args) { throw new Error("the call gives: " + NEEDED.join(", ")) }
for (const key of NEEDED) { if (args[key] === undefined || args[key] === null || args[key] === "") { throw new Error("the call does not give " + key) } }
if (args.kind !== "lines" && args.kind !== "pieces") { throw new Error("kind is lines or pieces") }

const WHAT = args.kind === "lines"
  ? "You are a reader with a careful eye. Look at " + args.pictures + " LINE DRAWINGS. Each was made from a picture, 3 mm by 3 mm, of the DEEP capillary layer of a human retina about the fovea, as an OCT angiography device (ZEISS PLEX Elite 9000) shows it en face. A program looked for the fine vessels in the picture and drew the lines that it found: all white, all of one width, and in every drawing the same total length of line in the outer part of the picture. So brightness, width, sharpness, grain and background are gone from all of them, and only the COURSE of the lines is left: how long they run, how they bend, join, gather and spread, and where there are few or many of them. The program misses some faint vessels and breaks some lines, in real and simulated pictures alike."
  : "You are a reader with a careful eye. Look at " + args.pictures + " SMALL PIECES of pictures. Each is 0.9 mm by 0.9 mm out of the outer part of a picture of the DEEP capillary layer of a human retina, about 1 mm away from the fovea, as an OCT angiography device (ZEISS PLEX Elite 9000, 3 mm by 3 mm scan) shows it en face, as its software saves it: 90 by 90 pixels, here enlarged eight times, with the greys as they are."

function brief(folder) {
  const files = Array.from({ length: args.pictures }, (_, k) => folder + "/picture_" + (k + 1) + ".png")
  const known = Array.from({ length: args.known }, (_, k) => folder + "/known_" + (k + 1) + ".png")
  return [
    WHAT,
    "",
    "Some of the pictures are from REAL scans of eyes without any disease of the macula, each of another person. The others are from a SIMULATION, of several eyes. How many are of which kind you are not told. Real eyes differ much among themselves. The pictures are turned and mirrored at random, real and simulated alike" + (args.kind === "lines" ? ", and one corner of every drawing is empty on purpose" : "") + ". No picture is a trick.",
    "",
    "First look at these " + args.known + ", which are known to be from REAL scans, of three other persons:",
    ...known.map((file) => "- " + file),
    "",
    "Then judge these " + args.pictures + ", which your file tool that reads pictures opens:",
    ...files.map((file) => "- " + file),
    "",
    "WHAT TO DO. Look at every picture at least twice. First look at all of them to get a feeling for the kinds that there are; then judge every picture by itself: REAL or SIMULATED, how sure you are (50 = a guess, 100 = certain), and in at most thirty words what tells you, about this picture. Do not even out the numbers of the two kinds. When you are done, say in general what tells the simulated pictures from the real ones, the strongest sign first, in words that a person who makes the simulation could act on: what is there and should not be, what is missing, at what size in micrometres; and name the one or two simulated pictures that came closest to passing for real, and why.",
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
const results = await parallel(numbers.map((k) => () => agent(brief(args.test_root + "/reader_" + k), { label: args.first_name + " " + k + ": " + args.kind, phase: "Read", schema: SCHEMA, agentType: "Explore" })))
const out = { key: "whole_test", test_root: args.test_root, lost: [], readers: {} }
numbers.forEach((k, index) => { if (!results[index]) { out.lost.push(k) } else { out.readers["reader_" + k] = results[index] } })
return out
