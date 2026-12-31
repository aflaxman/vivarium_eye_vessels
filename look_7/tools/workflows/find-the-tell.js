export const meta = {
  name: "find-the-tell",
  description: "Eight measurers, each with a part of the question, look for numbers that tell simulated pictures of a capillary layer from real scans, find them on one half of the pictures and check them on the other half",
  phases: [
    { title: "Hunt", detail: "one agent for each part of the question, with labelled pictures and a held-back half" },
  ],
}

const NEEDED = ["root", "real_first", "real_second", "made_first", "made_second", "known", "back_by"]
if (!args) { throw new Error("the call gives: " + NEEDED.join(", ")) }
for (const key of NEEDED) { if (args[key] === undefined || args[key] === null || args[key] === "") { throw new Error("the call does not give " + key) } }

const LENSES = [
  ["middle", "THE DARK MIDDLE AND ITS RIM: the ground of the dark middle, how it passes into the first vessels, the first ring of vessels, how sharp the outline is, what lies loose near it, how the greys and the grain change over the first 0.5 mm outside the outline."],
  ["single", "SINGLE VESSELS: how one fine vessel looks from its beginning to its end: how its brightness, width and sharpness change along it and over what lengths, how it bends (small kinks, curves, hooks, loops), how it begins and ends, how long it can be followed."],
  ["joints", "HOW VESSELS HANG TOGETHER: joints and their angles, side branches, whether a wider vessel takes in finer ones, closed cells and their sizes and forms, vessels that pass beside each other, free ends, how long a piece is between two joints, trees against nets."],
  ["large", "THE LARGE SCALE: how brightness, sharpness, density of the vessels, their direction and the size of the gaps change over 0.3 to 3 mm; the gathering places (how many, how strong, how alike, how they lie to each other); whether one picture has parts of different kinds; gradients from side to side and from the middle outwards; the four corners and the borders."],
  ["ground", "THE GROUND BETWEEN THE VESSELS: the greys and the grain of the gaps, single bright or dark dots, haze, how black the black is and where, whether the grain is alike in rows and in columns, how it goes with the vessels beside it."],
  ["power", "SPECTRA AND TEXTURE: power by wavelength and by direction, how unlike the rows are from the columns, joint statistics of filters at several scales (for example how the strength of one filter goes with that of another scale or direction at the same or the next place), the greys as a whole (histogram, skewness by scale), anything that a texture model would hold."],
  ["layers", "THE TWO LAYERS TOGETHER: every deep picture has its superficial one (the same scan). What the deep picture shows under the larger and under the small superficial vessels (dark or bright traces, blur, missing vessels), how the two are alike or unlike where nothing lies above, whether a trace is aside of its vessel, how the two dark middles lie to each other, how rows of one go with rows of the other."],
  ["free", "ANYTHING: you have no part of your own. Begin by looking at many pictures side by side, enlarged, and by building a small machine that tells the two kinds apart (for example many random or simple filters with a linear rule on patches of 0.3 to 1 mm, numpy, scipy and scikit-learn; no ready trained network). Then find out WHAT it uses: at which places of a picture, at which size, in which greys; and turn that into plain numbers."],
]

const FACTS = [
  "THE PICTURES. In " + args.root + " there are the folders real and made. Every scan has two PNG files, 300 by 300 pixels, 10 micrometres a pixel, 3 mm by 3 mm about the fovea, 8-bit grey: NN_deep.png (the DEEP capillary layer: the one that this is about) and NN_upper.png (the superficial layer of the same scan). Row 0 is on top; the device scans along the rows (the fast direction is x), one row after the other. real: scans of eyes without a disease of the macula as the device (ZEISS PLEX Elite 9000) saved them, each of another eye. made: a simulation of the vessels and of the device.",
  "TWO HALVES. First half, to look at and to find numbers on: real " + args.real_first + ", made " + args.made_first + ". Second half, held back: real " + args.real_second + ", made " + args.made_second + ". You may look at and measure the first half as much as you like. The second half is opened by a program only, once for each number that you have settled on, to check it; you never look at its pictures and never change a number after you saw its result there (if you do change one, say so).",
]

function brief(lens, text) {
  return [
    "A program makes pictures of the capillaries of the retina as an OCT angiography device shows them. Careful readers still tell its pictures of the deep capillary layer from real scans, but what they name as the reason often turns out to be no difference when it is measured. Your work: FIND WHAT IS REALLY DIFFERENT, as plain numbers that can be computed from a picture and that hold on pictures which you did not use to find them.",
    "",
    "YOUR PART: " + text,
    "",
    ...FACTS,
    "",
    "HOW. (1) Look at pictures of the first half with your file tool that reads pictures: make sheets with several real ones beside several made ones, enlarged 3 to 5 times (whole pictures, and crops of 0.6 to 1 mm), and write down what you think differs in your part. (2) Turn each thought into a number that a person understands (for example: millimetres of bright line a square millimetre within 0.1 mm of the outline of the dark middle), compute it for every picture of the first half, and compare the two kinds: mean and spread of each, and the area under the curve (AUC: the chance that a made picture has the larger number than a real one; 0.5 = no difference). Test your program first on a drawing or on a case whose answer you know: a swapped axis or a wrong unit has misled this work before. (3) Follow what differs: by size, by place, by brightness, by direction, until you know as exactly as you can what is wrong in the made pictures. Numbers that go with one another say the same thing: keep the one that says it best. (4) Check the best numbers, at most eight, on the second half, and report what comes out, also when a number fails there.",
    "What is worth most: a number with an AUC on the second half near 0 or 1, about something that one can SEE at normal enlargement, that is not one of the known ones below, and with a clear statement of what the made picture has too much or too little of, where and at what size, so that the person who writes the simulation can mend it. A list of things that you measured and found ALIKE is worth something too.",
    "",
    "KNOWN ALREADY, do not spend time on these: " + args.known,
    "",
    "RULES. Python is /opt/vml/bin/python (numpy, scipy, scikit-image, scikit-learn, PIL; no pandas), called with -B; set OMP_NUM_THREADS=1 and run one program at a time, each under 100 seconds (the machine has four processors for nine users: cut a long program into parts). Write only into " + args.root + "/work_" + lens + " (make it), your programs, sheets and numbers alike; leave the programs of your best numbers there, each as one file that takes paths of deep pictures and prints one row a picture. Open nothing outside " + args.root + ". The pictures are not for passing on: nothing leaves this machine, no network, and your report has words and numbers only. A reminder of the session may show you a list of tasks; it is not for you. If a built-in safeguard refuses something, do not try another way round it; say so. Be back by " + args.back_by + ".",
  ].join("\n")
}

const NUMBER = {
  type: "object",
  properties: {
    name: { type: "string" },
    what_it_is: { type: "string", description: "the definition, exact enough to write it again" },
    program: { type: "string", description: "path of the program and how it is called" },
    real_mean: { type: "number" }, real_sd: { type: "number" }, made_mean: { type: "number" }, made_sd: { type: "number" },
    auc_first_half: { type: "number" }, auc_second_half: { type: "number" },
    can_be_seen: { type: "string", description: "whether and how one sees it in a picture, with one place of a real and one of a made picture as an example (file, x, y)" },
    what_to_change: { type: "string", description: "what the made pictures have too much or too little of, where, at what size, by what factor" },
  },
  required: ["name", "what_it_is", "program", "real_mean", "real_sd", "made_mean", "made_sd", "auc_first_half", "auc_second_half", "can_be_seen", "what_to_change"],
}
const SCHEMA = {
  type: "object",
  properties: {
    numbers: { type: "array", items: NUMBER, description: "at most eight, the most telling first" },
    failed_on_the_second_half: { type: "string" },
    found_alike: { type: "string", description: "what was measured and is alike, with the numbers" },
    the_main_thing: { type: "string", description: "in at most 120 words: what is really different in your part" },
    refused_by_a_safeguard: { type: "string" },
  },
  required: ["numbers", "failed_on_the_second_half", "found_alike", "the_main_thing", "refused_by_a_safeguard"],
}

phase("Hunt")
const chosen = LENSES.filter(([name]) => !args.only || args.only.includes(name))
const results = await parallel(chosen.map(([name, text]) => () => agent(brief(name, text), { label: "tell: " + name, phase: "Hunt", schema: SCHEMA })))
const out = { lost: [], parts: {} }
chosen.forEach(([name], i) => { if (!results[i]) { out.lost.push(name) } else { out.parts[name] = results[i] } })
return out
