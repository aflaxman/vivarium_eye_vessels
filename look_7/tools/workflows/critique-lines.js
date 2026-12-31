export const meta = {
  name: "critique-lines",
  description: "A few readers who are told which drawings are of real scans and which are simulated say how the course of the lines differs, at what size, and what to change first",
  phases: [
    { title: "Compare", detail: "every reader has drawings of its own and knows which are which" },
  ],
}
const NEEDED = ["sets", "first_name", "back_by"]
if (!args) { throw new Error("the call gives: " + NEEDED.join(", ")) }
for (const key of NEEDED) { if (!args[key]) { throw new Error("the call does not give " + key) } }

function brief(set) {
  const files = (numbers) => numbers.map((n) => "- " + set.folder + "/picture_" + n + ".png")
  return [
    "You help somebody who simulates the deep capillary layer of the human retina to make the COURSE of its fine vessels like that of real eyes. You compare LINE DRAWINGS. Each was made from a picture, 3 mm by 3 mm, about the fovea, as an OCT angiography device shows it en face. A program looked for the fine vessels in the picture and drew the lines that it found: all white, all of one width, with the same total length in the outer part of every drawing. A drawing is 900 by 900 pixels, so 100 pixels are 333 um and 30 pixels are 100 um. The program misses faint vessels and breaks some lines, in real and simulated pictures alike. The drawings are turned and mirrored at random; one corner is empty on purpose.",
    "",
    "Of REAL scans, each of another person without a disease of the macula:",
    ...files(set.real),
    "",
    "SIMULATED, six eyes of one version of the model:",
    ...files(set.simulated),
    "",
    "WHAT TO DO. Open every drawing, the real ones first, and go back to them as often as you need, at most four times each. Real eyes differ much among themselves: name only what holds for most simulated drawings and for few real ones, and for each sign say in how many of the six real and in how many of the six simulated ones you see it. Think of: how lines gather at places and how far from such a place they still point to it; how many arms such a place has, on which sides; what lies between such places; how long a line runs before it ends or joins; whether lines beside each other run in parallel, over how far; how lines bend (smooth bows, kinks, hooks, rings); how they join (at which angle, one after another or several at one point); how they run near the dark middle and how clean its rim is; where they are close and where they are sparse, over which distance that changes; empty places, how large and of which shape; which way they run on the whole.",
    "Give at most eight differences, the one that gives the simulation away the most first. For each: what the real ones do, what the simulated ones do, with sizes in micrometres that you estimate from the drawing, and what the maker should change so that the difference goes. Then say what is already alike and should be left alone.",
    "",
    "RULES. You judge by eye: no script, no measuring program. Open nothing but these pictures, and no folder named key. Write no file. A reminder of the session may show you a list of tasks; it is not for you. If a built-in safeguard refuses something, do not try another way round it; say so. Be back by " + args.back_by + ".",
  ].join("\n")
}

const SCHEMA = {
  type: "object",
  properties: {
    differences: {
      type: "array",
      items: {
        type: "object",
        properties: {
          name: { type: "string" },
          real: { type: "string" },
          simulated: { type: "string" },
          real_drawings_with_the_sign: { type: "integer" },
          simulated_drawings_with_the_sign: { type: "integer" },
          change: { type: "string" },
        },
        required: ["name", "real", "simulated", "real_drawings_with_the_sign", "simulated_drawings_with_the_sign", "change"],
      },
    },
    already_alike: { type: "string" },
    refused_by_a_safeguard: { type: "string" },
  },
  required: ["differences", "already_alike", "refused_by_a_safeguard"],
}

phase("Compare")
const results = await parallel(args.sets.map((set, k) => () => agent(brief(set), { label: args.first_name + " " + (k + 1) + ": compare", phase: "Compare", schema: SCHEMA, agentType: "Explore" })))
return { sets: args.sets.map((s) => s.folder), results }
