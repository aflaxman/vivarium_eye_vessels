# Note from the coordinator, 3 December, 16:39 UTC (for the refiner)

Three things the task and the judge's findings do not tell you.

## 1. Which of the judge's faults weigh most for what the pattern is for

The pattern is for pictures of slabs that train networks, and for a dataset in which every field is cut
out of the same tissue. By that, within the judge's list:

1. Anything that touches a rule first, as the task says: a bound for the removal of vessels on no way
   (fault 4) and the reach of all rules (fault 5). A stated bound that the tests then hold is worth more
   than a smaller reach that is only measured.
2. The intermediate bed (faults 1 and 2). A quarter of it beyond a slab border of two instrument presets
   means capillaries in the wrong picture; half the density in sparse eyes means holes. If two planes cannot
   be kept inside the thickness the layer model gives, one plane with steep links (sprouts' form) that keeps
   its density is the better delivery; say which you chose and what it cost.
3. Round the zone (fault 7). The zone is the centre of every 3 mm picture, so spokes on the ring and a full
   edge are seen in every picture the dataset will hold.
4. The bed of the nerve fibre layer by section 3.6 of the specification (my note of 13:45; the judge's
   fault 5 names it). It was not done in the build.
5. The deep bed (fault 9, and the look: the prompt's first question for the deep slab). Numbers from the
   model experiment, one agent's work, not verified yet (octa/continuity/model/model_answer.md, N6):
   alignment between strands of a rendered deep slab -0.17 to -0.19 in the designs against +0.06 to +0.21 in
   real deep slabs under every instrument model; share of closed cells by the rater's rule 0.59 to 0.70
   against 0.05 to 0.19. In words: a real deep slab is not a net of polygons at any brightness.
6. Then the judge's faults 6, 8, 10.

Flow (fault 3): diagnose, do not tune. The trees near the macula are being studied in an experiment of their
own (below), which will change where and at what pressure a bed is fed, so a pattern tuned to today's twigs
would be tuned to the wrong boundary. What is wanted from you at the end (step 4 of your task) besides the
judge's rows: of the pressure the arterial roots need, how much is spent in drawn vessels under 15 um, how
much in the vessels between beds and how much in the beds; and for the roots that need more than 100 mmHg,
what they have in common (length and lumen of the drawn way to them, number of places they feed).

## 2. An experiment that builds on your prototype (octa/macula/)

It decides what becomes of the trees' vessels of 8 to 25 um near the macula (candidates: thin drawn vessels
dissolved into the bed; few trunks with many short branches, after Yu et al. 2010; a copy of the growth
engine changed). It runs on a byte copy of the prototype as delivered at 15:14
(octa/macula/bed_proto_snapshot) and will move to yours when you deliver. So: keep the entry points of
proto/ that build a field from an eye and from a table of drawn pieces (the hook field.drawn_pieces
included) as they are, or list every change of a signature or of a default in design.md under "what
changed since v1", with one line on how a caller of v1 gets the old behaviour.

## 3. The machine

Seven experiments run on four processors. Run every computation with nice -n 15, at most two processes at
a time, and delete networks you no longer need (the disk has 9.7 GB free; the stale folders work/t, work/n,
work/tx, work/ty of the build are gone already).
