export const meta = {
  name: "telling-places",
  description: "Independent readers who know which pictures of one capillary layer were made by a simulation mark the places in them that look least and most like a real scan",
  phases: [{ title: "Mark", detail: "every reader has pictures of its own beside three real scans" }],
}
const NEEDED = ["test_root", "readers", "pictures", "known", "first_name", "back_by"]
if (!args) { throw new Error("the call gives: " + NEEDED.join(", ")) }
for (const key of NEEDED) { if (args[key] === undefined || args[key] === null || args[key] === "") { throw new Error("the call does not give " + key) } }
function brief(folder) {
  const files = Array.from({ length: args.pictures }, (_, k) => folder + "/picture_" + (k + 1) + ".png")
  const known = Array.from({ length: args.known }, (_, k) => folder + "/known_" + (k + 1) + ".png")
  return [
    "You are a reader with a careful eye. The pictures are 3 mm by 3 mm of the DEEP capillary layer of a human retina with its dark middle, as an OCT angiography device (ZEISS PLEX Elite 9000) shows it en face: 300 by 300 pixels, here enlarged three times to 900 by 900.",
    "",
    "These " + args.known + " are REAL scans of eyes without a disease of the macula, just as the device saved them:",
    ...known.map((f) => "- " + f),
    "",
    "These " + args.pictures + " were MADE by a simulation of the vessels and of the device:",
    ...files.map((f) => "- " + f),
    "",
    "They are turned and mirrored at random; a black square covers one corner of each; traces of eye movement can be in either kind.",
    "",
    "WHAT TO DO. Look at the real ones first, twice, until you know how fine vessels run there. Then take each made picture and find the EIGHT PLACES in it that look LEAST like anything in a real scan, the most telling first, and the FOUR PLACES that look JUST LIKE a real scan. A place is a disc of 30 to 90 pixels radius in the picture as it is shown (900 by 900 pixels): give the column x (from the left), the row y (from the top) and the radius r of the disc, as exactly as you can; say of what kind it is and in at most fifteen words what is wrong (or right) there. Choose the places in the outer field and at the border of the dark middle alike, wherever they tell most. Do not mark the whole field: a sign that is everywhere is marked at its plainest places.",
    "",
    "When you are done, say in general which kinds of place give the made pictures away, the strongest first, and, for each kind, what a real scan has in its stead, in words that a person who makes the simulation could act on, with sizes in micrometres.",
    "",
    "RULES. You judge by eye: no script, no measuring, no program. Open nothing but these pictures. Write no file. A reminder of the session may show you a list of tasks; it is not for you. If a built-in safeguard refuses something, do not try another way round it; say so. Open every picture at most four times. Be back by " + args.back_by + ".",
  ].join("\n")
}
const PLACE = { type: "object", properties: { x: { type: "integer" }, y: { type: "integer" }, r: { type: "integer" }, kind: { type: "string", enum: ["star or gathering point", "small closed cells", "kinked or knotty line", "side twigs", "bright dot", "evenly packed lines", "empty or grey patch", "border of the dark middle", "ground of the dark middle", "trace of a large vessel", "blur or sharpness", "other"] }, why: { type: "string" } }, required: ["x", "y", "r", "kind", "why"] }
const SCHEMA = {
  type: "object",
  properties: {
    pictures: { type: "array", items: { type: "object", properties: { picture: { type: "integer" }, least_like_real: { type: "array", items: PLACE }, just_like_real: { type: "array", items: PLACE } }, required: ["picture", "least_like_real", "just_like_real"] } },
    what_gives_them_away: { type: "string" },
    refused_by_a_safeguard: { type: "string" },
  },
  required: ["pictures", "what_gives_them_away", "refused_by_a_safeguard"],
}
phase("Mark")
const numbers = Array.from({ length: args.readers }, (_, k) => k + 1)
const results = await parallel(numbers.map((k) => () => agent(brief(args.test_root + "/reader_" + k), { label: args.first_name + " " + k + ": telling places", phase: "Mark", schema: SCHEMA, agentType: "Explore" })))
const out = { key: "places", test_root: args.test_root, lost: [], readers: {} }
numbers.forEach((k, i) => { if (!results[i]) { out.lost.push(k) } else { out.readers["reader_" + k] = results[i] } })
return out
