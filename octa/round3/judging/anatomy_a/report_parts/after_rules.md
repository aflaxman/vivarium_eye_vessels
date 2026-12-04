## 3. The rules, with the numbers behind them

Every number here is from a field that I built with an unchanged copy of the prototype
(`build/combined/proto`), one process at a time, each in a fresh process under its own PYTHONHASHSEED, and
compared piece by piece with the round 2 judge's `same_tissue.py`. "Field proper" is the field without its
margin; "what is saved" is field and margin (0.4 mm); the halo (1.0 mm by default) is built and not saved.

**The same tissue in two fields** (`work/rules/same_*`, `shift_*`, `odd_*`, `box_*`, `far_*`; `work/rules3.json`).

| Comparison | Eyes | Pieces without the same piece, other lumens, other labels (both ways; field proper / what is saved) |
|---|---|---|
| 3 mm at the fovea in 6 mm at the fovea | 6001 to 6008, 6101 to 6104, 6201, 6202 | 0, 0, 0 / 0, 0, 0 in 14 of 14 |
| 3 mm at the fovea against 4 mm about (0.5, 0) | the same fourteen | 0, 0, 0 / 0, 0, 0 in 14 of 14 |
| 3 mm about (0.137, -0.291) in 6 mm at the fovea | the same fourteen | 0, 0, 0 / 0, 0, 0 in 14 of 14 |
| Nine fields of 1 mm, centres (-0.937, 0.041, 0.913) x (-0.889, 0.067, 0.951), against the 3 mm field | 6001, 6102, 6104 | 0, 0, 0 / 0, 0, 0 in 27 of 27 |
| 3 mm about (2.4, 0.3) in 4 mm about (2.7, 0): towards the nerve head, where the nerve fibre bed is thick | 6001, 6101 | 0, 0, 0 / 0, 0, 0 but for one piece of the nerve fibre bed of the larger field of eye 6001, 5 um inside the saved edge |
| 3 mm about (-4.24, 4.24) in 4 mm about (-4.0, 4.5): the specification's temporal field | 6001, 6101 | 0, 0, 0 / 0, 0, 0 |

The builder had the shifted comparison for fourteen eyes, the concentric one for one and the odd one for
three; the small fields and the fields away from the fovea are new. The small fields are there because of
the removal: the four edges of their built boxes fall on 36 other lines per eye, inside and round its 3 mm field, and a rule
that hangs on where the box ends would show there. It does not.

**Reach** (`work/rules/reach_*`, `work/reach/`, `work/q3_reach.out`, `work/q3_reach0.out`).

| Tissue built beyond what is saved | Eyes | Field proper | What is saved: grown beds and vessels between beds | What is saved: nerve fibre bed (round 1's) |
|---|---|---|---|---|
| 0.6 mm | 6001 to 6008, 6101 to 6104, 6201 | unchanged in 13 of 13 | pieces change in 5 eyes (6003: 24 / 44 both ways, 6007: 39 / 77, 6008: 0 / 6, 6102: 21 / 0, 6201: 12 / 9; deep bed and vessels between beds), lumens in 9 eyes (1 to 26, by up to 1.5 um), one label (6104); farthest 0.198 mm inside the saved edge (eye 6001): 0.80 mm | pieces change in 5 eyes (6003, 6007, 6101, 6103, 6201); farthest 0.327 mm inside (6101): 0.93 mm |
| 0.3 mm | 6001, 6101, 6102, 6104, 6201 | unchanged in 4; eye 6201: 17 pieces of the nerve fibre bed, up to 0.14 mm inside the field proper | 228 to 872 pieces and 149 to 308 lumens per eye; farthest 0.31 mm inside: 0.61 mm | farthest 0.54 mm inside (6201): 0.84 mm |
| none | 6001 to 6008, 6101 to 6104 | changed in every eye | pieces without a partner by distance from the edge of the built box, twelve eyes together, in steps of 0.1 mm: 67,345 / 34,807 / 15,550 / 5,925 / 1,626 / 258 / 32 / 0 beyond 0.7 mm; farthest 0.69 mm; lumens to 0.67 mm, labels to 0.45 mm | 9,675 / 4,510 / 1,720 / 626 / 266 / 100 / 55 / 25 / 0 beyond 0.8 mm; farthest 0.78 mm |

So the farthest change found is 0.80 mm from the edge of a built box for the grown beds and 0.93 mm for the
nerve fibre bed, with 1.0 mm built. Most of the far changes lie at the nasal edge of the field, towards the nerve
head (eyes 6003, 6101, 6102, and the nerve fibre bed of 6201), and they are longer in the builds with a halo of 0.6 mm (edge of the
box 2.5 mm from the fovea) than in those with none (1.9 mm): how far a rule reaches depends on what lies at
the edge, not only on the distance. No drawn piece changes in any build. The prototype states no bound
("the strict bound of the growth rules is far above what is built"), as sprouts did not; what stands is the
measurement and the comparisons above, in which the default build was right in what it saves every time.

**The removal of vessels on no way** (`wire.prune_dead`; `work/prune_reach.json`, `work/removal_share.json`). It
takes blind ends and every vessel between junctions that is not in the biconnected part that ties all
arterial places to all venous places, on the whole built graph; the nerve fibre bed is part of the graph
and is never taken out. An end at the edge of the built box is a blind end like any other, so near that
edge the rule decides what a larger box would not. The prototype's own check runs the rule again on the built
graph cut 0.3 mm smaller (0.7 mm outside the saved edge) and counts the pieces of what is saved that are
then decided otherwise: 0 in all 74 default builds of mine. The check cuts a graph; it does not grow the beds
again in the smaller box, so it is weaker than a comparison of two builds, and the comparisons above are
builds. To see how much room the rule has I ran the same check with nearer cuts on the default 3 mm field
of twelve eyes:

| Cut outside the saved edge (mm) | 0.7 | 0.6 | 0.5 | 0.4 | 0.3 | 0.2 | 0.1 | 0.05 |
|---|---|---|---|---|---|---|---|---|
| Eyes of twelve in which a piece of what is saved is decided otherwise | 0 | 0 | 1 | 3 | 7 | 12 | 12 | 12 |
| Pieces decided otherwise, least to most over the eyes | 0 | 0 | 0 to 10 | 0 to 26 | 0 to 55 | 18 to 147 | 287 to 619 | 1,251 to 1,696 |

By itself the removal reaches 0.5 to 0.6 mm in the worst of twelve eyes (6102, the smallest zone), half of
what is built. What it takes out: 1.07 % of the length that is not drawn in what is saved (0.53 to 1.63 % in
twelve 3 mm fields), 1.9 to 4.2 % of the built box (the halo holds what the box itself cut off), 4.2 to 7.1 %
in the temporal field; about half of it is intermediate bed; the widest part taken out that touches what is
saved is 0.18 to 0.63 mm across in 32 default fields. The specification's H3 allows 0.5 % for small parts and
parts without a way together. In the files no tip of a drawn vessel is bare (my count on three networks);
the description's "tips left bare" (0 to 28 per build) are in the halo.

**Joined to both sides, by the solve** (`work/flow/combined_*_dead_against_flow.out`, `code/r3still.py`). In
eye 6001 four vessels between junctions in the field proper carry no blood in the judge's solve, 4.3 mm
together. All four are capillaries of the nerve fibre bed, 0.9 to 1.3 mm long, that run out of what is saved;
the solve lets nothing through a cut. In eye 6006 none. No vessel of a grown bed is without flow.

**What shaped the generator** (design.md sections 4 and 5, log.md, and every script under `combined/` that
names a data set). The tracings are opened by one script, `measure/ringdir.py`, through a tuple that names
regions 1 to 30 one by one; `measure/sheet_lines.py` shows regions 1 and 2; `work/scan_rim.py` set the pull
along the edge of the zone with it on eye 6001. `work/look.py` and `work/probe_look.py` open OCTAGON and the
training folders of AROMA, which are in no test. No script of the builder opens ROSE or OCTA-500; nothing
was written under `octa/restricted/_sheets/` after 09:33. The numbers from the training folder of ROSE-1 in
the coordinator's note of 13:45 shaped the variant with longer strands only, which is not delivered. Round
2's reservation about sprouts (the pull to the fovea and the band along the zone were first set with test
regions in view) no longer applies: both were set again on regions 1 to 30. One thing to clear away: the copy
of sprouts brought round 1's `proto/rose_sheet.py` with it, which reads the TEST folder of ROSE-1; it is
unchanged, called by nothing and was not run.
