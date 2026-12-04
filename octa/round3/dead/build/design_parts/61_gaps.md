### 6.3 What it costs as a picture would show it: the gaps (the coordinator's note of 10:35)

**One definition** (`code/gaps.py`; it is written into every record, `gaps/e<eye>.json`). The gap at a place is the
radius of the largest circle about it that holds no vessel and no place where the pattern lets no capillary be. The
largest gap of a field is the largest such circle whose centre lies in the field proper; it is given by its diameter.
Measured in the plane on a grid of 4 um over what the field saves.
- *View "superficial"*: the vessels are the pieces of bed 1 that are not drawn, and the lumens of the drawn arteries
  and veins. Barred are the places where the prototype's own barrier of the superficial bed is whole: its avascular
  zone, the nerve head, and the sleeves of arteries. The barrier is not rebuilt: the tool reads the function that the
  build hands the removal.
- *View "all beds"*: the vessels are the pieces of beds 1 to 3 and the capillaries between beds and to the drawn
  vessels (bed 4), and the drawn lumens; barred are the places that the barriers of all three beds bar. Bed 0 is left
  out of every network of this view (the mended copy lays none), so that the views compare the same beds.
- *The loop about a gap*: the pixels free of vessels and barred places that are joined to its centre, as an area.
- A gap is *one that the mend made* when its circle holds a place where the delivered network had a piece of the view
  and the mended network has none. It is *the order's* when the network "order alone" has none there either, and *the
  bound's* otherwise.
- The three networks (delivered, order alone, mended) are built for the 6 mm field at the fovea of every eye; the 4 mm
  and the 3 mm field are read as windows of it (the same tissue by rule A1, section 5). @@G_N@@ shaping eyes.

No number for healthy eyes is named here: I read no source for one in this stage.

@@gaps_summary@@

By eye, the 6 mm field:

@@gaps_by_eye@@

**What the numbers say.**
1. **The delivered pattern has such gaps already.** Its largest gap of the superficial bed is @@S6_BEFORE@@ um across
   in a 6 mm field. Whether the delivered removal made them (it takes 3.1 mm of the superficial bed per 3 mm field)
   or growth left them was not measured.
2. **After the mend the largest gap is @@S6_AFTER@@ um across** (6 mm), @@S4_AFTER@@ (4 mm), @@S3_AFTER@@ (3 mm). In
   @@S6_GREW@@ of @@G_N@@ eyes the largest gap of the 6 mm field grew by more than 20 um.
3. **In how many eyes the largest gap is one that the mend made**: 6 mm field: the pattern's own in @@S6_OWN@@ eyes,
   the ORDER's in @@S6_BYORDER@@, the BOUND's in @@S6_BYBOUND@@. 4 mm: @@S4_OWN@@ / @@S4_BYORDER@@ / @@S4_BYBOUND@@.
   3 mm: @@S3_OWN@@ / @@S3_BYORDER@@ / @@S3_BYBOUND@@. So where the largest gap of an eye is new, it is nearly always
   the order that made it: the bed of the nerve fibre layer is no longer there to carry the part. The bound's own
   gaps in these fields are three of the nine cases (the others lie outside the 6 mm field or leave only a stalk):
   @@BOUND_GAPS@@.
4. **The loop about the largest gap** (the superficial bed's hole as an area): @@S6_LOOP_BEFORE@@ mm2 at that place
   before, @@S6_LOOP_AFTER@@ mm2 after (6 mm field; median, least to most).
5. **The bulk of the bed does not move**: the tissue that lies farther than 75 um from every superficial vessel and
   barred place is @@S6_FAR@@ of the field (median; most).
6. **Seen through all beds the mend does not show**: the largest gap of a 6 mm field is @@A6_BEFORE@@ um before and
   @@A6_AFTER@@ um after; it is one that the mend made in @@A6_MADE@@ of @@G_N@@ eyes (4 mm: @@A4_MADE@@; 3 mm:
   @@A3_MADE@@), and the largest gap about any emptied place is @@A6_EMPTIED@@ um. The intermediate and the deep bed
   run under the place where the superficial part went. A slab from the inner limiting membrane to the outer
   plexiform layer would show no hole; a slab of the superficial plexus alone would show one of up to 0.28 mm across
   where the delivered network drew a small net or strand.

**The three worst gaps that the mend made** (6 mm field; drawings with the beds in colours, four panels each: before
and after, the superficial bed alone and all beds; `gaps/`): @@WORST@@. My reading of the drawings is an AI vision
model's: in each the delivered network holds a small net or strand of the superficial bed in a place bounded by
drawn vessels (two arteries in eyes 6908 and 6910, with a vein in the second; an artery and a vein in eye 6903),
with capillaries of round 1's bed 0 running over it; after the mend the place is empty of superficial capillaries and
the two deeper beds cross it. The drawings of eye 6911 show the gap that the bound made (`gaps/e6911_bound.png`: the
wedge between two arteries where its two wide parts stood) and that eye's largest (`gaps/e6911_largest.png`).

**A second measure, from the coordinator's note of 11:16: tissue far from every centre line.** The note names a
published yardstick (Chen, Moult and others 2021: the share of the parafoveal ring that lies more than 30 um from the
nearest vessel skeleton on pictures of an instrument: superficial slab 3.8 +- 1.1 %, 6 x 6 mm scans 8.1 +- 1.9 %; these
are the coordinator's reading of the paper, I did not read it). The same share **on the graph** (`code/gaps.py --far30`,
`far30/`): the centre lines are those of the pieces of the view that are not drawn and of every drawn vessel; the
tissue is the region less the places barred to all three beds and less the lumens of drawn vessels of 25 um and more.
@@F30_N@@ eyes (@@F30_EYES@@), 6 mm field. A graph is not a picture (no blur, no threshold, no skeleton of a
picture), so the numbers stand beside the paper's as what they are and are not held against them here:

@@far30@@

In the ring of 0.5 to 1.5 mm the superficial bed has @@F30_SRING_BEFORE@@ before and @@F30_SRING_AFTER@@ after (most
of what goes lies farther out); in the ring of 1.5 to 3.0 mm @@F30_SOUTER_BEFORE@@ and @@F30_SOUTER_AFTER@@; in the
whole 6 mm field @@F30_SFIELD_BEFORE@@ and @@F30_SFIELD_AFTER@@. The column "with the order alone" says how much of
the change is the order's. Through all beds next to no tissue lies 30 um from every centre line, before or after. The closed spaces between capillaries by distance from the zone (the note's measure (b)) were not measured by
me: that is left to the judge.

### 6.4 The order: did blood run in what the bed of the nerve fibre layer carried, and what the other order gives

**Blood in what the order takes.** The delivered 4 mm field of six eyes, the second judge's solve, the pieces of the
superficial bed that are gone when bed 0 is out of the graph, by themselves (`code/q_order.sh`, `order/`; `cand.py
--mark-missing-in`):

@@order_blood@@

In the delivered network these parts run at 0.2 to 0.8 of their bed's mean speed, and 45 % of their length (14 to 65 %
by eye) runs below a tenth of it, where the bed around them has 12 to 17 %. So round 1's bed carried them in the
graph, and in the solve half of their length all but stood. Eye 6911, all that the mended copy lacks (what the order
takes and the two wide parts): 147 vessels, 10.3 mm, 0.94 mm/s (median 0.47), 39 % below a tenth; by difference the
two wide parts (3.9 mm in that field proper) ran at about 1.2 mm/s with about 5 % below a tenth: **with round 1's
bed in the network the two wide parts of eye 6911 carried blood like their bed** (1.77 mm/s), where capillary joins
left the second of them standing (section 3 (b)). A bed of long capillaries that is fed elsewhere brings a pressure
that a short join to the neighbourhood does not.

**The other order** (the bed laid before the removal and staying in its graph, as the prototype had it; the bound 1.0
mm). From the census, with round 1's bed: nothing left on no way in any of the 96 fields, and 1.1 mm more taken than in
the delivered pattern in all 96 fields together. Built with the frozen copy and one switch (`{"bed0": "before"}`):
@@BEDFIRST@@

**What this means for the decision that is not mine.** The bound of 1.0 mm keeps rule A4 in either order. The order
decides what the superficial bed loses: with the bed laid AFTER the removal (the task's order, and the frozen copy)
3 / 6 / 10 mm per field of 3 / 4 / 6 mm and the gaps of 6.3; with a bed in the graph next to nothing, and parts that
are on a way through that bed with blood that runs slowly or not at all in half of their length. Which is the lesser
fault for pictures and labels is the owner's and the coordinator's call. It also depends on the mended bed, which I did
not build with: every number here is of round 1's bed.
