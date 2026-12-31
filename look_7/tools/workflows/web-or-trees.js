export const meta = {
  name: "web-or-trees",
  description: "Independent readers mark, for twelve pictures each of one capillary layer, how the finest vessels look to them, from a spider's web to tiny arteries and veins; they are not told where the pictures come from",
  phases: [
    { title: "Read", detail: "every reader has pictures of its own; nobody sees a key" },
  ],
}

const NEEDED = ["test_root", "readers", "pictures", "layer", "first_name", "open_times", "back_by"]
if (!args) { throw new Error("the call gives: " + NEEDED.join(", ")) }
for (const key of NEEDED) { if (args[key] === undefined || args[key] === null || args[key] === "") { throw new Error("the call does not give " + key) } }

function brief(folder) {
  const files = Array.from({ length: args.pictures }, (_, k) => folder + "/picture_" + (k + 1) + ".png")
  return [
    "You are a reader with a careful eye. Look at " + args.pictures + " pictures. Every picture is 3 mm by 3 mm of the " + args.layer + " of a human retina, seen en face, with the vessel-free middle about the fovea: 300 by 300 pixels, here enlarged three times. They come from several sources, which differ in brightness, sharpness and grain; that is not what you are asked. They are turned and mirrored at random, and a black square covers one corner of each.",
    "",
    "The pictures, which your file tool that reads pictures opens:",
    ...files.map((file) => "- " + file),
    "",
    "THE QUESTION. Look only at the FINEST vessels, the net that fills the space between the larger ones. How do they look to you? Mark every picture from 1 to 7:",
    "1 = like a spider's web: threads of one width that close into cells or run from knot to knot, much the same everywhere, with no beginning and no end;",
    "7 = like tiny arteries and veins: fine vessels that leave larger ones, fork, grow thinner and feed or drain the space about them, so that a small part of the net looks like a small copy of the large vessels (the look of a fractal);",
    "4 = as much the one as the other. Use the whole scale if the pictures call for it, and halves if you want to.",
    "",
    "WHAT TO DO. First look at all pictures to get a feeling for the range that there is. Then look at every picture again and mark it by itself, with at most twenty-five words on what in this picture makes the mark: where fine vessels begin and end, whether they fork, whether their widths differ, whether they close into cells. At the end say in at most eighty words what parts the pictures with your highest marks from those with your lowest.",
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
          mark: { type: "number" },
          what_makes_the_mark: { type: "string" },
        },
        required: ["picture", "mark", "what_makes_the_mark"],
      },
    },
    what_parts_the_highest_from_the_lowest: { type: "string" },
    refused_by_a_safeguard: { type: "string" },
  },
  required: ["pictures", "what_parts_the_highest_from_the_lowest", "refused_by_a_safeguard"],
}

phase("Read")
const numbers = Array.from({ length: args.readers }, (_, k) => k + 1)
const results = await parallel(numbers.map((k) => () => agent(brief(args.test_root + "/reader_" + k), { label: args.first_name + " " + k + ": marks", phase: "Read", schema: SCHEMA, agentType: "Explore" })))
const out = { key: "web_or_trees", test_root: args.test_root, lost: [], readers: {} }
numbers.forEach((k, index) => { if (!results[index]) { out.lost.push(k) } else { out.readers["reader_" + k] = results[index] } })
return out
