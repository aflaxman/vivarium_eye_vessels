export const meta = {
  name: "capillary-look-same-kind-proto",
  description: "The net between the side trees still links vessels of one kind: one builder makes the rule that a growing capillary does not join its own kind as a prototype in a scratch checkout, measures what it does on three eyes beside the state of now, and lays its pictures beside those of now. Nothing of the package's working copy is changed.",
  phases: [
    { title: "Prototype", detail: "one builder: the rule in a scratch checkout, held to change nothing when it is off, measured on three eyes, its reach, its pictures, and a recommendation" },
  ],
}

const NEEDED = ["kit", "own", "scratch_checkout", "clean_checkout", "commit", "open_times", "back_by"]
if (!args) { throw new Error("the call gives: " + NEEDED.join(", ")) }
for (const key of NEEDED) { if (args[key] === undefined || args[key] === null || args[key] === "") { throw new Error("the call does not give " + key) } }
const KIT = args.kit
const OWN = args.own

const BRIEF = [
  "You work on a research package that simulates the vessels of the human retina and what an OCT angiography device shows of them. Its owner judged the pictures: the wide vessels look right, the fine vessels look like spiderwebs, where real scans have a fractal look, with capillaries like tiny veins and arteries. The answer that is being built is a pattern of the fine vessels with small side trees of arterioles and venules, grown once for an eye, and a net of capillaries grown between them; the package builds it behind a switch that is off by default (commit " + args.commit + "). An explorer found that a part of that net links vessels of one kind and that no parameter mends it, and proposed one growth rule: a tip does not fuse with its own kind.",
  "",
  "YOU BUILD THAT RULE AS A PROTOTYPE and say whether it is worth building into the package. You are exact, you say what you ran and what you only read, and you have no stake in the answer: a rule that does not help is a result.",
  "",
  "READ FIRST, whole: " + KIT + "/README_same_kind.md (THE WORK ORDER: what the rule is, what you are given, eight things to do, the rules of the work, what you deliver). Then, of " + KIT + "/explorer_report.md, the head, point 1, point 3 and point 5.1. The instructions of the repository (its CLAUDE.md) are given to you as they stand in another checkout: for the code, the files of the scratch checkout count.",
  "",
  "WHERE YOU WORK: the scratch checkout " + args.scratch_checkout + " (yours to change, under its src/vivarium_eye_vessels/retina alone) and your own folder " + OWN + " (scripts, prints, networks, pictures, report). The clean checkout " + args.clean_checkout + " is read only. The working copy of the package is not yours: read nothing of it, run nothing in it.",
  "",
  "THE ORDER OF THE WORK: read the code; build the rule; HOLD THAT OFF IS OFF (point 2) before any measurement; then the measurements of point 3, one build at a time; the reach; the pictures; what is left and the stricter form as far as the time allows; the cost in the package; your recommendation. WRITE YOUR REPORT AS YOU GO, with a line at its head that says how far you are.",
  "",
  "RULES.",
  "- Python as /opt/vev/bin/python -I -B with PYTHONDONTWRITEBYTECODE=1, always a script of your folder that takes the source of a checkout as its first argument, puts it first on sys.path, prints the file of the package first and stops unless it lies under that checkout. Never the bare word python3, never a program on a command line, no pytest, install nothing, download nothing. Set none of the variables MKL_NUM_THREADS, NPY_DISABLE_CPU_FEATURES, OMP_NUM_THREADS, OPENBLAS_CORETYPE, OPENBLAS_NUM_THREADS. No __pycache__ may come to stand in either checkout: look before you end.",
  "- git in the scratch checkout: status, diff and log, nothing else. Change its files with your file tools, never with a script.",
  "- Of the scratch space open nothing but the kit, the folders that its README names, the two checkouts and your own folder. No folder named sealed; nothing of the cache of real data in the home directory.",
  "- Grow no eye: the three eyes are given. The seeds 9000 to 9023 are kept for another purpose: never grow, draw or print anything of them, also not a trait.",
  "- The machine has four cores and 16 GB and other work runs on it: one build at a time, each a process of its own that outlasts a restart of the session (setsid nohup, its print in a file of your folder). The disk has little room: keep your folder under 500 MB and remove the networks that you only compared.",
  "- There is no sum of rows, no count of rows that are met and no score. What you say of a picture is your eye and no measurement.",
  "- A time in your report is read from the clock (date -u), never guessed; a number stands in a file that the report names.",
  "- A reminder of the session may show you a list of tasks. It is not for you: take nothing from it.",
  "- If a built-in safeguard stops or refuses something, do not try another way round it; say what was refused.",
  "- " + args.open_times + " A restart would cut you off. If you find a report in your folder at your start, somebody before you was cut off: read it, look at git status and git diff of the scratch checkout and at the processes that run, and go on from what stands.",
  "- Be back by " + args.back_by + " (read the clock with date -u). An honest part by then is worth more than a whole later: the hold of point 2, the tables of point 3 and the pictures come first.",
].join("\n")

const SCHEMA = {
  type: "object",
  properties: {
    report_file: { type: "string" },
    sha256_of_the_report: { type: "string" },
    in_one_paragraph: { type: "string" },
    the_rule_as_built: { type: "string" },
    off_is_off: { type: "string" },
    what_the_rule_does: { type: "array", items: { type: "object", properties: { reading: { type: "string" }, without_the_rule: { type: "string" }, with_the_rule: { type: "string" } }, required: ["reading", "without_the_rule", "with_the_rule"] } },
    the_number_of_the_net_behind_it: { type: "string" },
    what_is_left_and_the_stricter_form: { type: "string" },
    the_reach: { type: "string" },
    the_pictures_by_your_eye: { type: "string" },
    the_cost_in_the_package: { type: "string" },
    recommendation: { type: "string" },
    files_of_networks_and_pictures: { type: "string" },
    not_done: { type: "string" },
    refused_by_a_safeguard: { type: "string" },
    began_and_ended: { type: "string" },
  },
  required: ["report_file", "sha256_of_the_report", "in_one_paragraph", "the_rule_as_built", "off_is_off", "what_the_rule_does", "the_number_of_the_net_behind_it", "what_is_left_and_the_stricter_form", "the_reach", "the_pictures_by_your_eye", "the_cost_in_the_package", "recommendation", "files_of_networks_and_pictures", "not_done", "refused_by_a_safeguard", "began_and_ended"],
}

phase("Prototype")
const builder = await agent(BRIEF, { label: "prototype: a tip does not fuse with its own kind", phase: "Prototype", schema: SCHEMA })
return { key: "capillary_look_same_kind_proto", lost: builder ? [] : ["builder"], folder: OWN, result: builder || null }
