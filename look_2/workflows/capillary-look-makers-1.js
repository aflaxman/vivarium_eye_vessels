export const meta = {
  name: "capillary-look-makers-1",
  description: "Six independent makers, each with an approach of its own, build prototypes of the fine vessels of a simulated retina, look at the simulated pictures beside real ones again and again, and bring one script, the networks of two eyes and their pictures, which blind readers will judge afterwards",
  phases: [
    { title: "Make", detail: "six makers apart from each other: threads that join; small trees; from the pictures; one rule at every size; the eye's own vessels; the dark middle and the neighbourhoods" },
  ],
}

const NEEDED = ["kit", "own_root", "open_times", "back_by"]
if (!args) { throw new Error("the call gives: " + NEEDED.join(", ")) }
for (const key of NEEDED) { if (args[key] === undefined || args[key] === null || args[key] === "") { throw new Error("the call does not give " + key) } }

const MAKERS = [
  {
    name: "maker_joins",
    label: "maker: threads that join on their way to a vessel",
    approach: [
      "YOUR APPROACH: THREADS THAT JOIN. Begin with the lines of the best trials (comb_v16.py with cands/aax_c.json or cands/q5x_p.json): evenly spaced threads that follow a direction. They run side by side to a wall and never meet. Make them meet: on the way to a vessel two neighbours come together in a Y at an acute angle, the stem behind the join is a little wider and brighter, it meets another, and after two or three such joins there is a twig that stands on the wall. So few stems reach a wall, about one every 0.08 to 0.15 mm on each side, and many threads lie at the far end. gather.py is a first draft of this and has faults (ladders of parallel links, a ground of crumbs, a gain in width that cannot be seen); keep of it what helps, or make the joins in another way (for instance in the pattern itself: a distance between lines that is wide at a wall and narrow far from it, so that lines have to fork; or by moving the lines towards each other instead of linking them). The ground between has to stay as full and as even as it is in the trials.",
    ],
  },
  {
    name: "maker_trees",
    label: "maker: small trees down to the last capillary",
    approach: [
      "YOUR APPROACH: SMALL TREES DOWN TO THE LAST CAPILLARY. No pattern of lines: the superficial bed IS trees. From the walls of the eye's own vessels grow small arterioles and venules that fork again and again, each time thinner, shorter and dimmer, until the last threads lie 30 to 45 um from each other and fill the tissue; arterial and venous trees share the tissue between them (each place belongs to one tree), and their last threads meet end to end, which is the capillary from artery to vein. rivulets.py is a first draft by the cheapest way (branched transport on a graph of irregular points) and is far too sparse with trees that are mostly single threads; other ways are a coarse-to-fine tree (a long twig into the middle of every gap first, then side twigs, then side twigs of those) or space colonisation in stages. Watch for three known failures of earlier trials: trees of both kinds that each cover ALL of the tissue read as one even net of closed cells; coarse trees that end in black read as twigs in emptiness; courses that zigzag from point to point look like cracked glass.",
    ],
  },
  {
    name: "maker_from_the_pictures",
    label: "maker: from the pictures, a generator of its own",
    approach: [
      "YOUR APPROACH: FROM THE PICTURES. Do not begin with any script of the trials for the superficial sheet. Look at real_1 and real_2 (and then at the other six) for a long time, whole and in squares enlarged six to eight times (close.py and beside.sh help), and write down in your report what a fine vessel does there: where it begins, how long it runs before it forks or is lost, how it bends, how it lies to its neighbours, how the greys step from a trunk to the ground, what differs from one neighbourhood to the next, with places (picture, column, row). Then invent the generator that makes exactly these things and write it from nothing, in whatever way seems best to you; you may use what comb_v16.py has for loading the base network, for depth and for writing files. You are the one maker who is asked to forget how it was done so far.",
    ],
  },
  {
    name: "maker_one_rule",
    label: "maker: one rule at every size",
    approach: [
      "YOUR APPROACH: ONE RULE AT EVERY SIZE. The owner says fractal. So one rule makes every generation from the wide vessels down to the last thread: a vessel of a given lumen gives off side branches at uneven distances that go with its own size, on both sides, at acute angles towards its tip, each a share of its own lumen (many small ones, few large ones), each of a length that goes with its lumen, bending gently, keeping clear of what stands there already; it thins as it goes and ends by dividing; and its branches do the same, down to threads of about 5 um that lie 30 to 45 um apart and fill the tissue. The larger generations are laid first and the smaller fill what is left, so that no place stays empty and nothing crosses. The eye's own arteries and veins of the base network are the first generations and stay where they are. Threads of an arterial and of a venous branch that come towards each other join end to end, or end by going down to the bed below. The picture at one size should look like the picture at the next.",
    ],
  },
  {
    name: "maker_own_vessels",
    label: "maker: the eye's own arteries and veins in the picture",
    approach: [
      "YOUR APPROACH: THE EYE'S OWN ARTERIES AND VEINS. The other makers make the ground; you make what stands above it. In the base network the eye's own vessels (roles 0 and 1) are drawn to their last branch. In the trials their courses are knotty (comb_v16.py moves them with kink_um and bend_um), some thin twigs run from one trunk to another and close loops that look like hammocks (an arterial and a venous twig that meet or cross end to end), and there are more vessels of a middling width, wider and whiter, than the real pictures show, while the real ones have long smooth vessels that thin steadily, let off side twigs of unequal length at uneven distances, and end by dividing into a fork, a fan or a brush. Write a script own_vessels.py that is called as the work order says and that turns a base network into a base network whose own vessels run, thin, branch and end as in the real pictures: their places and lumens may change (within about 30 um and by up to a third), thin twigs may be cut back so that they end in the tissue instead of closing a loop, short side twigs and end brushes may be added (as pieces of role 2 or 3 of bed 1 with the kind of the vessel they stand on), and no vessel may lose its connection to its trunk. Trees stay trees, a vessel is never wider than the one it comes from. For the ground beneath, run comb_v16.py with cands/aax_c.json on your base network with its own changes of the vessels switched off (kink_um 0, bend_um 0, steep_knee_um 0, end_taper_mm 0): your final networks are what comes out of that.",
    ],
  },
  {
    name: "maker_neighbourhoods",
    label: "maker: the dark middle and neighbourhoods that differ",
    approach: [
      "YOUR APPROACH: THE DARK MIDDLE, AND NEIGHBOURHOODS THAT DIFFER. The other makers work on how threads join; you work on how the ground differs from place to place. Begin with comb_v16.py and cands/aax_c.json. Three things give its ground away. (1) About the dark middle its lines lie densest, while the real pictures have there a belt of 0.2 to 0.3 mm with longer, looser, clearer lines, two to four of them one behind the other along the rim on some sides, a comb that stands towards the rim on others, dark gaps between, and a rim that is one thin beaded line, open in places. (2) Between two vessels its lines make nested arcs, whorls and fingerprints; in the real pictures the streams that come from two sides meet raggedly, break off, or cross over in short crooked bits. (3) One width, one length, one distance and one sharpness of direction everywhere; in the real pictures no two neighbourhoods look alike: here a comb of long parallel lines, there short curled worms without a direction, there a fan from the end of a twig, here a darker patch. Make these three as real ones have them, by local rules, without losing what the trial has (threads that stand on vessels at a slant, no closed cells, an even fill). Lines may be shorter, more curled and less in step with each other than they are.",
    ],
  },
]

function brief(maker, kit, own) {
  return [
    "You are a maker: you build a prototype that draws the fine blood vessels of a simulated human retina, look at the simulated pictures beside real ones with your own eyes, and change it until it looks as real as you can make it. Five other makers work at the same time, each on another approach; you do not look for them.",
    "",
    "READ FIRST, whole: " + kit + "/WORK_ORDER.md (why, what is missing, what you are given, what you bring, how to work, the rules). It is short and everything in it matters. Then parts 1 and 4 of the two readers' reports in " + kit + "/reports/.",
    "",
    ...maker.approach,
    "",
    "YOUR OWN FOLDER: " + own + " (make it). Everything you write lies in it: your script, nets/, runs/, pictures/, sheets/, report.md.",
    "",
    "WHAT COUNTS. Blind readers will lay your two pictures of eye 6001 and the two of eye 2001 beside real ones, whole and in squares of 1 mm enlarged several times, and say whether they are near, whether they still look like a spiderweb and whether the fine vessels look like tiny veins and arteries. So look the way they will: at both sizes, at several places, at the dark middle, and at what repeats. A bold step that the eye sees at once is worth more than a careful one that it does not. Begin with something simple that runs, look at it within your first fifteen minutes, and go on from what you see.",
    "",
    "- " + args.open_times + " A restart would cut you off: keep report.md current as you go, and keep your best script and its networks under their final names as soon as you have something good, so that nothing is lost. If you find a report in your folder at your start, somebody before you was cut off: read it and go on from what stands.",
    "- Be back by " + args.back_by + " (read the clock with date -u). Stop improving ten minutes before that: build the final networks of both eyes with the same settings, make their pictures with look.sh under the names final_6001 and final_2001, finish the report, take its SHA-256 (sha256sum), delete trial networks that are not final by their names, and answer.",
    "- Say in your answer what you SEE, not what you hoped for: your own judgement of your own pictures is a guess until the blind readers have looked.",
  ].join("\n")
}

const MAKER_SCHEMA = {
  type: "object",
  properties: {
    report_file: { type: "string" },
    sha256_of_the_report: { type: "string" },
    script: { type: "string" },
    settings_file_or_none: { type: "string" },
    how_it_is_called: { type: "string" },
    networks: { type: "array", items: { type: "string" } },
    pictures: { type: "array", items: { type: "string" } },
    what_i_saw_in_the_real_pictures: { type: "string" },
    the_rule_step_by_step: { type: "string" },
    rounds_of_looking: { type: "string" },
    tried_and_dropped: { type: "string" },
    what_is_better_than_the_trials_before: { type: "string" },
    what_my_pictures_still_lack: { type: "string" },
    how_far_the_rules_read: { type: "string" },
    amount_and_lumens: { type: "string" },
    seconds_a_build: { type: "string" },
    what_i_would_do_next: { type: "string" },
    not_done: { type: "string" },
    refused_by_a_safeguard: { type: "string" },
  },
  required: ["report_file", "sha256_of_the_report", "script", "settings_file_or_none", "how_it_is_called", "networks", "pictures", "what_i_saw_in_the_real_pictures", "the_rule_step_by_step", "rounds_of_looking", "tried_and_dropped", "what_is_better_than_the_trials_before", "what_my_pictures_still_lack", "how_far_the_rules_read", "amount_and_lumens", "seconds_a_build", "what_i_would_do_next", "not_done", "refused_by_a_safeguard"],
}

phase("Make")
const results = await parallel(MAKERS.map((maker) => () => agent(brief(maker, args.kit, args.own_root + "/" + maker.name), { label: maker.label, phase: "Make", schema: MAKER_SCHEMA })))
const out = { key: "capillary_look_makers_1", lost: [], folders: [args.own_root] }
MAKERS.forEach((maker, index) => { if (!results[index]) { out.lost.push(maker.name) } else { out[maker.name] = results[index] } })
return out
