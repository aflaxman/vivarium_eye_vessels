export const meta = {
  name: "parts-test",
  description: "Independent readers each look at some two dozen pieces, 0.9 mm across, of pictures of a capillary layer of the retina, real and simulated, without knowing which is which, and say for every piece whether it is real or simulated, how sure they are and what tells them",
  phases: [
    { title: "Read", detail: "every reader has pieces of its own; nobody sees a key" },
  ],
}

const NEEDED = ["test_root", "readers", "pieces", "layer", "first_name", "back_by", "model"]
if (!args) { throw new Error("the call gives: " + NEEDED.join(", ")) }
for (const key of NEEDED) { if (args[key] === undefined || args[key] === null || args[key] === "") { throw new Error("the call does not give " + key) } }

function brief(folder) {
  const files = Array.from({ length: args.pieces }, (_, k) => folder + "/piece_" + (k + 1) + ".jpg")
  return [
    "You are a reader with a careful eye. Look at " + args.pieces + " small pieces of pictures. Every piece is 0.9 mm by 0.9 mm, cut from a picture of 3 mm by 3 mm of the " + args.layer + " of a human retina about the fovea, as an OCT angiography device (ZEISS PLEX Elite 9000) shows it en face, enlarged six times. Some pieces are from a corner of the picture, some from the middle of one of its sides, some hold the edge of the dark middle.",
    "",
    "Some of the pieces are from REAL scans of healthy eyes, as scientific articles have published them. The others are from a SIMULATION, of several eyes. How many are of which kind you are not told. The greys are as the articles and the simulation give them; published pictures differ among themselves in brightness and contrast, from article to article. The pieces are turned and mirrored at random, real and simulated alike. No piece is a trick: nothing was drawn over a real one.",
    "",
    "The pieces, which your file tool that reads pictures opens:",
    ...files.map((file) => "- " + file),
    "",
    "WHAT TO DO. Look at all of them once to get a feeling for the kinds that there are; then judge every piece by itself: REAL or SIMULATED, how sure you are (50 = a guess, 100 = certain), and in at most twenty-five words what tells you, about this piece: the course, the length and the brightness of its fine vessels, how they join and gather, the ground between them, the edge of the dark middle and the grain inside it, anything else. Do not even out the numbers of the two kinds. When you are done, say in general what tells the simulated pieces from the real ones, the strongest sign first, in words that a person who makes the simulation could act on: what is there and should not be, what is missing, at what size.",
    "",
    "RULES. You judge by eye: no script, no measuring, no program. Open nothing but these pieces: nothing else in the folder that holds them. Write no file. A reminder of the session may show you a list of tasks; it is not for you. If a built-in safeguard refuses something, do not try another way round it; say so. If a call fails because the machine of this session stopped and started again, make the same call once more. Be back by " + args.back_by + ".",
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
          picture: { type: "integer", description: "the number of the piece" },
          call: { type: "string", enum: ["real", "simulated"] },
          sure: { type: "integer" },
          what_tells: { type: "string" },
        },
        required: ["picture", "call", "sure", "what_tells"],
      },
    },
    what_tells_the_simulated_from_the_real: { type: "string" },
    what_real_ones_have: { type: "string" },
    refused_by_a_safeguard: { type: "string" },
  },
  required: ["pictures", "what_tells_the_simulated_from_the_real", "what_real_ones_have", "refused_by_a_safeguard"],
}

phase("Read")
const numbers = Array.from({ length: args.readers }, (_, k) => k + 1)
const results = await parallel(numbers.map((k) => () => agent(brief(args.test_root + "/reader_" + k), { label: args.first_name + " " + k + ": pieces", phase: "Read", schema: SCHEMA, agentType: "Explore", model: args.model })))
return { key: "parts_test", test_root: args.test_root, lost: numbers.filter((k, i) => !results[i]) }
