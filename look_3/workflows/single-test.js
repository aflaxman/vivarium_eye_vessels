export const meta = {
  name: "single-test",
  description: "Independent readers each look at one whole picture, 3 mm across, of the blood vessels of the retina, real or simulated, without knowing which, and say which it is, how sure they are and what tells them",
  phases: [
    { title: "Read", detail: "every reader sees one picture only; nobody sees a key" },
  ],
}

const NEEDED = ["test_root", "readers", "first_name", "open_times", "back_by"]
if (!args) { throw new Error("the call gives: " + NEEDED.join(", ")) }
for (const key of NEEDED) { if (args[key] === undefined || args[key] === null || args[key] === "") { throw new Error("the call does not give " + key) } }

function brief(folder) {
  return [
    "You are a reader with a careful eye. Look at one picture: " + folder + "/picture_1.png (your file tool that reads pictures opens it). It shows 3 mm by 3 mm of the superficial blood vessels of a human retina, with the vessel-free fovea near the middle, as an OCT angiography device (ZEISS PLEX Elite 9000, 3 mm by 3 mm scan) shows them en face, enlarged three times.",
    "",
    "The picture is either a REAL scan of a healthy eye, as a scientific article has published it, or the product of a computer SIMULATION of the vessels and of the device. Other readers have other pictures, of both kinds; you see this one only, and nobody tells you how often either kind occurs. Every picture was brought to one distribution of greys, was turned and mirrored at random, and has a black square over one corner, real and simulated alike: none of that says anything.",
    "",
    "WHAT TO DO. Look at the picture at least twice. Then say whether it is REAL or SIMULATED, how sure you are (50 = a guess, 100 = certain), what decided it (at most sixty words), what in it looks most like a real scan, and what in it looks least like one, each with its place in the picture and its size, in words that a person who makes such a simulation could act on.",
    "",
    "RULES. You judge by eye: no script, no measuring, no program. Open nothing but this picture: nothing else in the folder that holds it, in particular no folder named key. Write no file. A reminder of the session may show you a list of tasks; it is not for you. If a built-in safeguard refuses something, do not try another way round it; say so. " + args.open_times + " Be back by " + args.back_by + ".",
  ].join("\n")
}

const SCHEMA = {
  type: "object",
  properties: {
    call: { type: "string", enum: ["real", "simulated"] },
    sure: { type: "integer" },
    what_decided: { type: "string" },
    most_like_a_real_scan: { type: "string" },
    least_like_a_real_scan: { type: "string" },
    refused_by_a_safeguard: { type: "string" },
  },
  required: ["call", "sure", "what_decided", "most_like_a_real_scan", "least_like_a_real_scan", "refused_by_a_safeguard"],
}

phase("Read")
const numbers = Array.from({ length: args.readers }, (_, k) => k + 1)
const results = await parallel(numbers.map((k) => () => agent(brief(args.test_root + "/reader_" + k), { label: args.first_name + " " + k + ": one picture", phase: "Read", schema: SCHEMA, agentType: "Explore", model: READER_MODEL })))
const out = { key: "single_test", test_root: args.test_root, lost: [], readers: {} }
numbers.forEach((k, index) => { if (!results[index]) { out.lost.push(k) } else { out.readers["reader_" + k] = results[index] } })
return out
