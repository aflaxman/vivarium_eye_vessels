export const meta = {
  name: "tile-test",
  description: "Independent readers each look at some thirty small squares cut from real and simulated pictures of the blood vessels of the retina, without knowing which is which, and say for every square whether it is real or simulated, how sure they are and what tells them",
  phases: [
    { title: "Read", detail: "every reader has sheets of its own; nobody sees a key" },
  ],
}

const NEEDED = ["test_root", "readers", "tiles", "sheets", "first_name", "open_times", "back_by"]
if (!args) { throw new Error("the call gives: " + NEEDED.join(", ")) }
for (const key of NEEDED) { if (args[key] === undefined || args[key] === null || args[key] === "") { throw new Error("the call does not give " + key) } }

function brief(folder) {
  const sheets = Array.from({ length: args.sheets }, (_, k) => folder + "/sheet_" + (k + 1) + ".png")
  return [
    "You are a reader with a careful eye. Look at " + args.sheets + " sheets with " + args.tiles + " numbered squares in all. Every square shows the DEEP capillary layer of a human retina, as an OCT angiography device (ZEISS PLEX Elite 9000, 3 mm by 3 mm scan) shows it en face. On sheet 1 every square is 1 mm by 1 mm of the outer part of the field, away from the fovea, enlarged four times. On sheet 2 every square is 1.5 mm by 1.5 mm with the dark middle of the fovea in it, enlarged three times.",
    "",
    "Some of the squares are cut from REAL scans of healthy eyes, as scientific articles have published them. The others are from a SIMULATION, in several versions, some better than others. How many are of which kind you are not told. All pictures were brought to one distribution of greys, so overall brightness and contrast say nothing. The squares are turned and mirrored at random, real and simulated alike. No square is a trick: nothing was drawn over a real one.",
    "",
    "The sheets, which your file tool that reads pictures opens:",
    ...sheets.map((sheet) => "- " + sheet),
    "",
    "WHAT TO DO. Look at every sheet twice, and at none more than four times. First get a feeling for the kinds of square that there are; then judge every square by itself: REAL or SIMULATED, how sure you are (50 = a guess, 100 = certain), and in at most twelve words what tells you, about this square (its fine vessels, its larger vessels, how they join, anything else). Do not even out the numbers of the two kinds. Judge the two sheets apart from each other: what you hold of the squares of one says nothing about those of the other. When you are done, say in general what tells the simulated squares from the real ones, for sheet 1 and for sheet 2 apart, the strongest sign first, in words that a person who makes the simulation could act on: what is there and should not be, what is missing, at what size; and name the two or three simulated squares that came closest to passing for real, and why.",
    "",
    "RULES. You judge by eye: no script, no measuring, no program. Open nothing but these sheets: nothing else in the folder that holds them, in particular no folder named key. Write no file. A reminder of the session may show you a list of tasks; it is not for you. If a built-in safeguard refuses something, do not try another way round it; say so. " + args.open_times + " Be back by " + args.back_by + ".",
  ].join("\n")
}

const SCHEMA = {
  type: "object",
  properties: {
    squares: {
      type: "array",
      items: {
        type: "object",
        properties: {
          tile: { type: "integer" },
          call: { type: "string", enum: ["real", "simulated"] },
          sure: { type: "integer" },
          what_tells: { type: "string" },
        },
        required: ["tile", "call", "sure", "what_tells"],
      },
    },
    what_tells_the_simulated_from_the_real: { type: "string" },
    what_real_ones_have: { type: "string" },
    the_simulated_ones_that_came_closest: { type: "string" },
    refused_by_a_safeguard: { type: "string" },
  },
  required: ["squares", "what_tells_the_simulated_from_the_real", "what_real_ones_have", "the_simulated_ones_that_came_closest", "refused_by_a_safeguard"],
}

phase("Read")
const numbers = Array.from({ length: args.readers }, (_, k) => k + 1)
const results = await parallel(numbers.map((k) => () => agent(brief(args.test_root + "/reader_" + k), { label: args.first_name + " " + k + ": real or simulated", phase: "Read", schema: SCHEMA, agentType: "Explore", model: READER_MODEL })))
const out = { key: "tile_test", test_root: args.test_root, lost: [], readers: {} }
numbers.forEach((k, index) => { if (!results[index]) { out.lost.push(k) } else { out.readers["reader_" + k] = results[index] } })
return out
