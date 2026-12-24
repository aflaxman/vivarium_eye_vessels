export const meta = {
  name: "web-or-tree",
  description: "Independent readers rate the finest vessels of some twelve pictures of the retina from spider web to tiny trees, without knowing where a picture is from",
  phases: [{ title: "Read", detail: "every reader has pictures of its own; nobody sees a key" }],
}
const NEEDED = ["test_root", "readers", "pictures", "what", "open_times", "back_by"]
if (!args) { throw new Error("the call gives: " + NEEDED.join(", ")) }
for (const key of NEEDED) { if (args[key] === undefined || args[key] === null || args[key] === "") { throw new Error("the call does not give " + key) } }
function brief(folder) {
  const files = Array.from({ length: args.pictures }, (_, k) => folder + "/picture_" + (k + 1) + ".png")
  return [
    "You are a reader with a careful eye. Look at " + args.pictures + " pictures. Every picture is 3 mm by 3 mm of the blood vessels of a retina about the vessel-free fovea, " + args.what + ", enlarged three times. They come from several sources; which picture is from where does not matter here, and you are not asked to guess it. All were brought to one distribution of greys, turned and mirrored at random, and a black square covers one corner of each.",
    "",
    "The pictures, which your file tool that reads pictures opens:",
    ...files.map((file) => "- " + file),
    "",
    "WHAT TO DO. Look at all of them once to see how they differ, then judge every picture by itself, by its FINEST vessels alone: the thin lines between the larger vessels. Give two marks from 1 to 7.",
    "(a) web_or_tree. 1: the fine vessels look like a spider web or a net: closed meshes of about one size on all sides, every thread like the next, with no beginning and no end and nothing to do with the larger vessels. 7: they look like tiny arteries and veins: they leave a larger vessel, run on with a direction, divide into finer ones, and end among others that come from another vessel. 4: as much the one as the other.",
    "(b) alive. 1: laid out by a rule, every part like the next. 7: grown, no two parts alike.",
    "Beside the marks, in at most twenty-five words, what you see in the fine vessels of this picture that made you give them. Use the whole scale where the pictures ask for it; do not even out the marks. When you are done, name the two pictures whose fine vessels look most like a web and the two whose fine vessels look most like tiny trees, and say in a few sentences what the difference is, in sizes and shapes.",
    "",
    "RULES. You judge by eye: no script, no measuring, no program. Open nothing but these pictures: nothing else in the folder that holds them, in particular no folder named key. Write no file. A reminder of the session may show you a list of tasks; it is not for you. If a built-in safeguard refuses something, do not try another way round it; say so. " + args.open_times + " Be back by " + args.back_by + ".",
  ].join("\n")
}
const SCHEMA = {
  type: "object",
  properties: {
    pictures: { type: "array", items: { type: "object", properties: { picture: { type: "integer" }, web_or_tree: { type: "integer" }, alive: { type: "integer" }, what_tells: { type: "string" } }, required: ["picture", "web_or_tree", "alive", "what_tells"] } },
    most_like_a_web: { type: "array", items: { type: "integer" } },
    most_like_trees: { type: "array", items: { type: "integer" } },
    what_the_difference_is: { type: "string" },
    refused_by_a_safeguard: { type: "string" },
  },
  required: ["pictures", "most_like_a_web", "most_like_trees", "what_the_difference_is", "refused_by_a_safeguard"],
}
phase("Read")
const numbers = Array.from({ length: args.readers }, (_, k) => k + 1)
const results = await parallel(numbers.map((k) => () => agent(brief(args.test_root + "/reader_" + k), { label: "reader " + k + ": web or tree", phase: "Read", schema: SCHEMA, agentType: "Explore", model: READER_MODEL })))
const out = { key: "web_or_tree", test_root: args.test_root, lost: [], readers: {} }
numbers.forEach((k, index) => { if (!results[index]) { out.lost.push(k) } else { out.readers["reader_" + k] = results[index] } })
return out
