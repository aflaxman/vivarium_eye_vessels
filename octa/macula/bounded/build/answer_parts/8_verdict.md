## 8. Is any variant fit to go into the engine as an option that is off by default?

The decision is the owner's. This is what the experiment gives them, variant by variant, and my reading.

**S, the studied stage: no.** Its faults are not a draw of the check's fourteen eyes. On twenty-two eyes
that neither the study nor this experiment shaped anything on: a row of 40 um and more within 0.6 mm of the
fovea in 4 eyes (the unchanged engine: 1), within 0.85 mm in 8 (4); five eyes two tolerances too near on the
package's own card (2); 27 % of the photographed channels near the macula no longer photograph-wide and 7 %
without a row; the thin rows turned round the fovea in 22 of 22 eyes; label crossings below the
specification's tolerance in 3; rows on the nerve head that move.

**S0, the studied stage with `refine_template` 0: no, and less than S.** It takes the rings out of the thin
rows (0.25 / 0.42 where S has 0.11 / 0.62) and is worse where S is worst: a row of 40 um within 0.6 mm in
5 eyes and within 0.85 mm in 11, eight eyes two tolerances too near, four eyes below 10 label crossings. The
turn of the thin template is not what puts the wide vessel at the zone. Why the stage gathers more onto
the trunks beside the zone without the turn, I did not study.

**B- and B0, the bounded rule: fit to go in, and not worth going in.** Fit: with the option off the copy is
the pinned engine to the last bit (three eyes, and by the code: one `if` on a label array that is None);
with it on, every invariant of the package holds on 30 eyes, the eye is the same in two processes and
through Vivarium, every photographed channel keeps its parent and its flow, none is added or lost, the tail
is the unchanged eye's in every one of 22 eyes, and no row of the node table moves by a micrometre beyond
3.2 mm from the fovea. Not worth it: of the four things the stage was built for it delivers none (more supplying vessels, fewer side branches, 6 to 8 % fewer
rows on the outer circle, the same straight rows), and at OCTA scale, on four eyes, it takes four of
thirty-eight bright lines from the outer circle where S takes twelve, and no spoke (section 5.10). What it
still does wrong, small as it is: it moves the two rows that name the trunks the wrong way (25.8 and 25.0
vessels of 20 um and more into the 3 mm field for 24.1, because thin twigs gather to 20 um inside their
territories; 2.6 and 2.8 side branches per mm for 3.1); it draws 5 % less length between 0.8 and 1.5 mm; and
in the node table two or three photographed rows in a hundred have another lumen, because the geometry
lets the foot of a branch slide (section 5.3). An option that changes about 300 thin channels an eye for
that is thirteen parameters and a second node table per eye for nothing.

**B\*, the bound with a slack: the only form that is safe in the tail by construction and does a part of
the work; fit to go in as an option that is off, for trials at OCTA scale; not fit as anybody's working
default.** With these numbers: `refine_bound` 2, `refine_slack` 0.3, `refine_rounds` 40, `fine_gain` 1.5,
`refine_template` -1, `refine_touch` 0 (`refine_hold` is implied by the bound; `fine_q` 0.25, `fine_power`
2, `fine_reach` (1.5, 2.4), `refine_below` 0.485, `refine_carry` (0.1, 0.2, 0.4) and `template_q` 0.485 at
the study's defaults, never varied). What it does: half of S's fall of the rows across the 1.2 mm circle
(48.6 -> 38.9; S 29.0), a quarter of its fall of the straight rows (15.7 -> 13.3; S 7.1), and at OCTA scale,
on four eyes, most of S's fall of the bright lines at half of the plateau on the outer circle (38.5 -> 28.8;
S 26.8; real 20.0 +- 4.1), in each of the four eyes, and none of its fall of the spokes (11.8 -> 12.0; S 6.5;
real 4.0 +- 2.0; section 5.10). What it keeps by construction, tested on 30 eyes: every photographed channel on its parent, photograph-wide, none added;
no flow of a held channel more than 30 % off, so no channel more than 8.4 % wider by its flow (of the ROWS
of the node table some are further off, point 4).

What B* still does wrong:

1. **It does not do what the stage was built for in the rows that name the trunks**: 24.2 vessels of
   20 um and more still run into the 3 mm field (described: 14 to 18; S: 16.8), a supplying vessel has 3.2
   side branches per mm (S: 5.3), and the spokes of an OCTA picture stay (12.0 on the outer circle; real
   4.0). Those gains ARE photographed vessels that lose their blood to their neighbours.
2. **The counts of the tail have a threshold, and vessels cross it**: two eyes more than the unchanged
   engine with a row of 40 um within 0.85 mm (6 against 4 of 22), two more one tolerance too near on the
   card (6 against 4); in eye 2004 the nearest row of 40 um lies at 0.79 mm instead of 1.17 mm, because a
   vein of 38.8 um is 40.8 um. The widest row within 0.8 mm is nowhere more than 8.4 % wider; no eye more is
   two tolerances too near.
3. **The unchanged engine's own fault stays**: eyes 2011 and 2001 are two tolerances too near before any
   stage, and in five of the nine eyes I looked at a vessel of 25 to 45 um runs along the rim of the zone in
   the unchanged eye. No closing stage that holds the photographed vessels can mend that; it is the
   development's.
4. **The node table is another table near the macula**: 78 % of the photographed rows within 2.4 mm have
   another lumen by more than 1 % (26 % by more than 5 %, 1.6 % by more than 10 %), 24 % lie more than
   10 um from where they lay; and it is not local: rows beyond 4 mm move by more than 10 um in 5 of 22 eyes.
5. **The drawn macula thins** by 11 % (0.8 to 1.5 mm) and 17 % (1.5 to 2 mm), and the tissue farther than
   150 um from a drawn vessel doubles (1.6 % and 2.5 %; 8 eyes above 3 % in the outer ring, the unchanged
   engine 1).
6. **Labels**: 3.5 artery-vein crossings fewer in the mean (18.3; least eye 11; none below 10) and 7 % less
   kept length at the 15 um cut.
7. **The thin rows have no direction** (0.30 of their length within 30 degrees of the radius, 0.41 more than
   60 degrees off). Whether real thin vessels lie so, nobody has measured here; it is not the sunburst and
   not the rings.
8. **It ends by being stopped, not by coming to rest**: in 7 of 22 eyes a channel still moves in the
   fortieth round, and about 17,000 moves an eye are proposed and taken back. The eye is determined by its
   seed (two processes, Vivarium); it is not the fixed point of a rule.
9. **Its one new number is not calibrated**: 0.3 is the largest of four slacks tried at which eight eyes
   passed two limits of the tail. Nobody looked at an OCTA picture of a B* eye, and the picture rows of
   section 5.10 are four eyes, one acquisition, the instrument at its start values.

**My reading, for the owner.** The experiment answers the question it was set: the bound can be built as
stated, it takes away the wide vessel at the zone, the vanishing vessels, the rings, the lost crossings, the
moves on the nerve head and all but a twentieth of the thinning, by construction and by test; and with them
it takes away the gain. The two were never separate: what the studied stage gains near the macula is blood that changes its
photographed vessel (more than half of the thin tissue within 2.4 mm does), and a rule that keeps every
lumen a photograph shows keeps the sunburst. There is a dial between (the slack), on which gain and fault
rise together; there is no setting of it that has the one without the other.

So I would not take the studied stage into the engine, and I would not take the strict bound either, because
it does nothing. If a hook in the engine is wanted for the OCTA work, the form to take is the bounded one
with its slack as the one new dial (off by default: `refine_rounds` 0; at no setting does it lose a
photographed vessel, and a vessel beside the zone gathers no more than the slack says), and the slack is then
to be decided on OCTA pictures of more than four eyes, with the instrument fitted, not on counts of node
tables. The sunburst of the
photographed vessels themselves (24 supplying vessels where 14 to 18 are described, straight trunks) is the
development's, and only a rule of development or another demand near the zone can change it; that changes
every eye and is the question this stage was meant to avoid.
