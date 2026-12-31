export const meta = {
  name: "whole-quiet",
  description: "Independent readers each look at whole pictures of 3 mm of one capillary layer of the retina, some real scans and some made by one simulation, beside three that are known to be real, and say which is which, how real the fine vessels look and what tells them",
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
    "Some of the pictures are REAL scans of eyes without any disease of the macula, just as the device saved them, each, as far as is known, of another eye. The others were MADE by a simulation of the vessels and of the device. How many are of which kind you are not told; it can be few or many. Real eyes differ much among themselves. The pictures are turned and mirrored at random, all alike, and a black square covers one corner of every picture. Traces of eye movement can be in pictures of any kind.",
    "",
    "First look at these " + args.known + ", which are known to be REAL scans, of other eyes:",
    ...known.map((file) => "- " + file),
    "",
    "Then judge these " + args.pictures + ", which your file tool that reads pictures opens:",
    ...files.map((file) => "- " + file),
    "",
    "WHAT TO DO. Look at every picture at least twice. First look at all of them to get a feeling for the kinds that there are; then judge every picture by itself: REAL (a real scan just as it is) or MADE, how sure you are (50 = a guess, 100 = certain), and in at most thirty words what tells you, about this picture: the course, the length, the width and the brightness of its fine vessels, how they join and gather, the ground between them, anything else. Then give for the same picture a mark from 0 to 100 for how real the FINE VESSELS OF ITS OUTER FIELD (more than half a millimetre away from the dark middle) look to you, whatever the rest looks like: 0 = plainly drawn by a program, 100 = just as in the known real scans. Do not even out the numbers of the kinds. When you are done, say in general what tells the simulated vessels from the real ones, the strongest sign first, in words that a person who makes the simulation could act on: what is there and should not be, what is missing, at what size in micrometres; and name the one or two made pictures that came closest to passing for real, and why.",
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
const results = await parallel(numbers.map((k) => () => agent(brief(args.test_root + "/reader_" + k), { label: args.first_name + " " + k + ": whole pictures", phase: "Read", schema: SCHEMA, agentType: "Explore" })))
// short: of every reader the call, the sureness and the mark of every picture in the order of their numbers (all words are in the journal of the run)
const out = { key: "whole_quiet", kit: args.first_name, lost: [], answers: {} }
numbers.forEach((k, index) => {
  if (!results[index]) { out.lost.push(k); return }
  const by = {}
  results[index].pictures.forEach((p) => { by[p.picture] = (p.call === "real" ? "R" : "M") + p.sure + "/" + p.how_real_the_fine_vessels })
  out.answers[k] = Array.from({ length: args.pictures }, (_, q) => by[q + 1] || "-").join(" ")
})
return out
