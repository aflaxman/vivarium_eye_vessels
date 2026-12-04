"""assemble_design.py : design.md = work/design_head.md + section 6 (work/design_tables2.py on measured.json; the flow diagnosis) + work/design_tail.md (with the table of measures on pictures)"""
import json, subprocess, sys
R = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/combined/"
run = lambda script: subprocess.run([sys.executable, R + "work/" + script], capture_output=True, text=True, check=True).stdout
table = run("design_tables2.py")
pictures = run("pictures_table.py")
M = json.load(open(R + "measured.json"))
fd = json.load(open(R + "measured/flow_diagnosis.json"))["means_of_the_eyes (mean, SD)"]
f = lambda key: "n/a" if fd.get(key) is None else f"{fd[key][0]:.1f} +- {fd[key][1]:.1f}"
f2 = lambda key: "n/a" if fd.get(key) is None else f"{fd[key][0]:.2f}"
sec6 = f'''
## 6. Where the prototype stands

Every number is by the round 3 anatomy judge's code (`octa/round3/judging/anatomy_a/code`, read only, called through
`work/ja.sh`) on the nine delivered networks and on the fields of the rule tests (`work/final2.sh`), unless a row
says otherwise. `measured.json` has every number, eye by eye, and `measured/judge/` the judge's own records;
`rules/` the comparisons piece by piece. The column "v1" quotes the judge's report on the first version
(`octa/round3/judging/anatomy_a/report.md`). The last column is for that one quantity; no sum is made.

{table}
Notes to single rows.

- **B1.** The dip of the superficial length round the zone (section 0, item 3) costs the bed some of its wholeness:
  eye 6004 has 0.919 with it and 0.964 without (log, 17:50). `params={{"foveal_dip": {{"svp": (0.0, 0.03, 0.27, 0.75)}}}}`
  builds the bed without the dip (v1's 0.956 +- 0.019 on the eight eyes), at the cost of the fuller band at 400 to 800 um.
  The difference is less than half the SD of the eight eyes.
- **The profile from the fovea out** (judge's rings about the centre, eight eyes, mm/mm2 at 300-400 / 400-500 / 500-600 /
  600-800 / 800-1000 / 1000-1200 / 1200-1400 um): superficial {{PROFILE_S}} (v1: 24 / 29 / 31.4 / 29.3 / 26.6 / 25.7 / 25.7: the hump
  is gone; published: flat from about 400 um outside the margin); intermediate {{PROFILE_I}} (v1: 6.1 / 19.1 / 26.1 / 27.1 / 23.9 /
  24.6 / 22.9); deep {{PROFILE_D}} (v1: 2.9 / 11.8 / 19.4 / 22.5 / 22.4 / 22.5 / 22.6); nerve fibre bed {{PROFILE_N}}.
- **The zones of the bed labels** (judge's part zone: the largest circle that fits the zone of a label, eight eyes):
  superficial 497 +- 76 um, intermediate 590 +- 69, deep 729 +- 93 (published 515 / 522 / 740 +- 120, to be weighed lightly;
  v1: 497 / 657 / 726). The intermediate zone is nearer to the published one; its price is in section 8, item 7.
- **B3, the wider arteries and the fence** (the 3 mm fields hold arteries of 30 um and more in one eye only; judge's part
  free on the 6 mm field of eye 6001, `measured/judge/6001_fovea6.json`): arteries of 20-30 / 30-45 / 45-70 um have 0.048 /
  0.040 / 0.017 of the plateau within 20 um of the wall and a zone of 28.8 / 31.7 / 33.3 um a side; veins of the same
  calibres 0.94 / 1.02 / 0.90 and no zone. No fence: out to 90 um from the wall the profile beside arteries of 20 to 30 um
  is at most 1.09 of the plateau (eight 3 mm fields; 0.94 in the 6 mm field), and its highest ring lies 70 um and more from
  the wall, not at the edge of the zone. One eye of the eight (6004) has 0.102 within 20 um.
- **B4, first 200 um.** Not repaired: the superficial bed is thinner there now, the intermediate bed begins nearer and fills
  what the dip took.
- **B5.** The intermediate loop is over the published area as in sprouts (8,001 um2): section 8, item 3.
- **A3.** The reach is measured, not stated as one bound for all rules; single rules have stated bounds (section 3).

**Flow, diagnosed and not tuned** (coordinator's note of 16:39; `work/flow_diag.py` on the judge's solve of the eight
delivered eyes, case A; `measured/flow_diagnosis.json`). Means and SD of the eight eyes, weighted by the inflow of the
roots:

- The arterial roots need {f("needed at the arterial roots, mmHg")} mmHg; the blood reaches the veins at
  {f("at which the blood reaches the veins, mmHg")} mmHg. Of the difference, {f("spent in the three beds, mmHg")} mmHg are spent
  in the three beds (nearly all of it in capillaries), {f("spent in the vessels between beds, mmHg")} in the vessels between beds
  and {f("spent in the bed of the nerve fibre layer, mmHg")} in the bed of the nerve fibre layer.
- Drawn vessels are not part of that solve. The arterial tree itself (the judge's Poiseuille along the node table from
  62 mmHg at the disc) has {f("tree pressure at the roots, mmHg")} mmHg at the roots: on the way to them it loses
  {f("fall of the arterial tree before the roots in drawn vessels under 15 um, mmHg")} mmHg in drawn vessels under 15 um,
  {f("the same in drawn vessels of 15 to 20 um")} in those of 15 to 20 um and {f("the same in drawn vessels of 20 um and more")}
  in those of 20 um and more.
- The roots that need more than 100 mmHg are {100 * fd["roots that need more than 100 mmHg: share of roots"][0]:.1f} % of the roots and
  carry {100 * fd["their share of the inflow"][0]:.1f} % of the inflow. What they have in common: an inflow of
  {f2("their inflow, pL/s (median of an eye)")} pL/s where a root has {f2("inflow of all roots, pL/s")} (the tissue that is
  nearer to them than to any other arterial root is large), and one vessel that leaves the root ({f2("vessels that leave such a root")};
  any root: {f2("vessels that leave a root")}), a capillary of the superficial bed. They do not differ from the other roots in the drawn
  vessel they sit on (lumen {f2("lumen of the drawn vessel at such a root, um")} um against {f2("at any root")}), in the drawn way under 15 um
  that leads to them ({f2("drawn way under 15 um to such a root, mm")} mm against {f2("to any root")}) or in how many roots share their thin
  arterial part ({f2("roots on the same thin arterial part, such a root")} against {f2("any root")}). About
  {100 * fd["share of their pressure above the veins spent in the first 100 um of way"][0]:.0f} % of their pressure above the veins is
  spent in the first 100 um of way from the root.
- In words: the pressure is spent in the capillaries of the beds, not in the vessels between beds and not in the thin drawn
  vessels; the high roots are single capillaries that the judge's reading of the boundary condition asks to carry the demand
  of a wide territory. A plan of places by demand (the specification's 5.1, 5.2) is what would change that; it depends on
  where the trees end, which the experiment in `octa/macula/` is deciding.
'''
prof = M["length_against_distance_from_the_foveal_centre_eight_eyes_mm_per_mm2"]
for key, name in (("{PROFILE_S}", "superficial"), ("{PROFILE_I}", "intermediate"), ("{PROFILE_D}", "deep"), ("{PROFILE_N}", "nerve fibre layer")):
    sec6 = sec6.replace(key, " / ".join(str(v) for v in prof.get(name, [])))
tail = open(R + "work/design_tail.md").read().replace("{PICTURES_TABLE}", pictures)
open(R + "design.md", "w").write(open(R + "work/design_head.md").read() + sec6 + tail)
print("design.md written:", len(open(R + "design.md").read()), "characters")
