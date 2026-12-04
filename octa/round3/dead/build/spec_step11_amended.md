# Capillary specification, version 3: the amended step 11 of section 3.2, and what changes with it

Written from the frozen code of the mended copy (`octa/round3/dead/build/proto/`: `wire.tree_of_blocks`,
`wire._decide`, `wire.prune_dead` with `dead_wide` "remove"; `field.build`; `beds.PARAMS`, last block), 4 December.
Every number says on which eyes it was set. "The shaping eyes" are 6001 to 6008 and 6901 to 6916; the fields are 3 mm
at the fovea, 4 mm about (0.5, 0), 6 mm at the fovea and 4.5 mm about the nerve head, 96 in all, built WITHOUT the bed
of the nerve fibre layer. Names: the specification's `prune_reach` is the copy's `dead_wide_reach` (the bound, 1.0 mm);
the specification's new `prune_small` is the copy's `prune_reach` (0.5 mm, read by the record only).

What changes, in one sentence: **the bound of the removal is 1.0 mm instead of 0.5 mm, and the bed of the nerve fibre
layer is no longer part of the graph of the removal, because it is laid after it.** The function is the one that the
port carries (`places.dead_branches`); its rule is word for word the old one.

**Read this first: the two changes are not of the same size.** The bound is the mend of this stage and costs little.
The order (the bed after the removal) was given to this stage, and it is what changes the networks: without a bed of
the nerve fibre layer in its graph the removal takes 3.0 / 6.3 / 10.0 mm more of the superficial bed per field of 3 /
4 / 6 mm, under the OLD bound already (what lay on a way only through that bed), and the superficial bed gets holes of
up to 0.28 mm across where the parts went ("What else changes", 3.0 and risk 1). The step below is written for the
order as given. With the other order it is the same step with `stays` = the pieces of the bed; the bound stands in
both.

## 3.2, step 11 (replaces the step)

11. **What lies on no way goes, by a rule with a bound** (`places.dead_branches`; after step 8 of 3.0 as amended
    below, BEFORE the bed of the nerve fibre layer is laid). The graph is every piece that is not drawn, at the
    places of growth (before the waviness): the pieces of the three beds, the vessels between a terminal and its
    places, the capillaries between beds. No piece of the bed of the nerve fibre layer is in it: that bed is laid
    afterwards (3.6) and lands only on what this step leaves. Every piece of the graph may go (`may_go`); `stays`,
    the pieces that are part of the graph and never go, is empty (the argument stays in the function: a caller that
    lays a bed before the removal passes it, as the prototype did). A node of a drawn vessel is a junction.
    - Every strand with two different junctions is an edge between them. One more node, the *source*, is joined to
      every junction that is a node of a drawn artery, and one, the *sink*, to every junction on a drawn vein; an
      edge joins source and sink.
    - A strand lies on a way without a repeated node from a drawn artery to a drawn vein exactly when it is in the
      block (the biconnected part) of that graph that holds the edge between source and sink: the *live* block.
      Everything else hangs on the live block like the branches of a tree, the tree of blocks and cut nodes: a
      branch is joined to the rest at one node, or at nodes of arteries only, or of veins only, or at nothing.
    - The box of a block is the smallest rectangle along the axes that holds the nodes of its strands. The box of
      the *branch* of a block is that of the block and of every block that hangs on it, seen from the live block.
      Blocks that the live block does not reach at all form islands; the branch of each of them is the whole
      island. A strand that is a loop on one node, a ring without a junction, or a strand with a free end is a
      branch by itself, with the box of its own nodes.
    - A strand that is not in the live block goes when the diagonal of the box of its branch is at most
      `prune_reach` = **1.0 mm**. A wider branch stays where it is and is counted.
    The decision on a strand is a function of the tissue within 1.0 mm of it: the branch, the node it hangs on and
    the fact that nothing else joins it all lie that near. The result does not depend on any order: blocks are a
    property of the graph.
    **The bound is the halo, and may not be above it.** A part of a bed that is dead in a field only because the
    built box ends holds a place where the box ends; with a bound b it lies within b of the edge of the built box.
    What is saved begins `halo` = 1.0 mm inside that edge. So with `prune_reach` <= `halo` the removal cannot take
    out of what is saved a part that a larger field would keep, as far as the grown graph of the box is the tissue
    (the reach of growth is another matter: 6.2). A dead branch wider than the bound that reaches what is saved is
    left standing, as before, and counted; a field built with a halo below `prune_reach` (a test of the reach) may
    differ from the default build inside what is saved, which is what such a test is for.
    **Why 1.0 mm and not 0.5.** With 0.5 mm the removal left a dead part of the superficial bed standing in what is
    saved in 8 of the 24 shaping eyes (9 parts, 0.54 to 0.71 mm across, all of them a piece of that bed which the
    sleeves of arteries cut off from the rest: built without sleeves every one of them is gone), and by the second
    judge's rows the field proper held vessels on no way in 5 of the 96 fields; the judges found the same in three
    of ten eyes that no rule was shaped on (0.69 and 0.76 mm across in two of them, by their report, which the
    builder of this step did not check). From 0.75 mm on nothing is left in any of the 96 fields. 1.0 mm is the
    halo, and a third above the widest part seen.
    **What the bound costs.** The parts go: in the five larger cases 2.0 to 3.3 mm of the superficial bed in a place
    between arteries, a hole in that bed (risk 1 has its size), where the network without a bed of the nerve fibre
    layer has vessels on no way. (In the delivered network round 1's bed carried the two parts of eye 6911, and
    blood ran in them like in their bed: "What else changes", 3.0.) Making them live instead was built and measured and is not the rule: joined by capillaries to their own
    bed or to another, three of the four large parts lie on a way and their blood all but stands (0.004 to 0.2 mm/s
    by the solve of 5.4 as the judges run it, where their bed has 1.6 to 2.3), because such a part lies in tissue
    that no feeding pathway enters and in which the two deeper beds are slow as well; fed from the artery beside
    them, their blood runs 3 to 12 times faster than their bed's (`octa/round3/dead/build/design.md`, section 3).
    `meta["removed"]` holds, under the keys of 1.3: the bound; the strands taken out, their length in all and by
    bed, and the widest branch among them; of these, the strands on a branch wider than `prune_small` = 0.5 mm, in
    all and in what is saved, with their length by bed (what the bound of 1.0 mm takes that 0.5 mm left); the
    pieces of the ring among those taken out; what was left standing on no way, in the built box and in what is
    saved (pieces, mm, by bed, and for what is saved the place and the width of every branch); the length taken
    out of what is saved and its share of the length not drawn there; and the result of the rule run again on the
    graph of a box that is `prune_check_shrink` = 0.3 mm smaller on every side (the pieces both of whose ends lie in
    that box): the pieces of what is saved that it decides otherwise. `dead_branches` itself returns the pieces that
    go and a record of its own (the strands taken out, the widest branch among them, a mask of what is left standing
    and its length); `capillaries` makes the record of the description of it, counts the part beyond `prune_small`
    from the widths that the function returns, and calls the function a second time for the smaller box.
    Measured (the mended copy, the shaping eyes, without the bed of the nerve fibre layer): nothing left standing on no way in what is saved in 62 fields of 24 eyes built with the copy (12 of 3 mm, 12 of 4 mm, 24 of 6 mm, 10 odd, 4 at the nerve head), and by the census scan in none of the 96 fields of the 24 eyes (in the built box, outside what is saved, one field of the 96 holds a dead part wider than the bound: eye 6916 at 6 mm, 1.9 mm, cut by the box in the corner of the halo); by the second judge's rows 0 vessels on no way, 0 blind ends and 0 islands in every field proper. Taken out of what is saved: 0.85 % of the length not drawn in a 3 mm field (0.56 to 1.21), 0.87 % in a 4 mm field, 0.85 % in a 6 mm field; of it on a branch wider than 0.5 mm: 4.1 mm in 3 of 12 fields of 3 mm, 7.5 mm in 4 of 12 of 4 mm, 10.4 mm in 7 of 24 of 6 mm, all but 0.1 mm of it superficial bed. No piece of what is saved is decided otherwise on the smaller box in any field.

## What else changes

- **3.0, the order of a field.** Steps 8 to 10 become: "8. of two vessels between the same two nodes the one made
  first stays; a vessel from a node to itself goes; 9. the removal of dead branches (3.2, step 11), then the ties of
  bare terminals (5.2, item 4); 10. the bed of the nerve fibre layer (3.6)." And in "What a bed reads of the bed built
  before it": "The bed of the nerve fibre layer reads the nodes of the superficial bed on which a piece still stands
  after the removal."
  **What this order costs** (the shaping eyes, 24 fields of each kind, from one tree of blocks per field; round 1's
  bed stands for "a bed in the graph"): superficial bed taken out of what is saved per field: 3.1 mm with the bed in
  the graph and the bound 0.5 mm (the delivered pattern), 6.1 mm without the bed and the bound 0.5, 6.3 mm without
  the bed and the bound 1.0, in a 3 mm field; 4.1 / 10.3 / 10.6 mm in a 4 mm field; 8.8 / 18.8 / 19.2 mm in a 6 mm
  field; 1.0 / 5.9 / 6.2 mm at the nerve head. In the delivered network the parts that the order takes ran at 0.2
  to 0.8 of their bed's mean speed, 45 % of their length below a tenth of it (the second judge's solve, the 4 mm
  field of six eyes). With the bed in the graph and the bound 1.0 mm nothing is left on no way in any of the 96
  fields, and 1.1 mm more goes than in the delivered pattern in all of them together. **Which order the package
  takes is the owner's decision and is not made here**; it also depends on the mended bed, with which none of this
  was built.
- **3.2, step 14** (blind ends once more): unchanged. With the bound of 1.0 mm it no longer has the stalks of wide
  dead branches to take (three of the 24 shaping eyes had one, 0.14 to 0.30 mm).
- **5.2, item 4** (bare terminals): unchanged in its rule ("the nearest node on which a piece still stands"). Its
  reading changes: with 0.5 mm such a tie could land on a dead part that was left standing and so put it on a way
  (eye 6912); now nothing dead of at most 1.0 mm stands when the ties are made. Tips of drawn vessels left bare in
  the built box: mended 16 / 127 / 570 in 12 / 12 / 24 fields of 3 / 4 / 6 mm; delivered 13 / 97 / 386; with the order alone 14 / 123 / 558. Nearly all of the increase is the order: a tip that only round 1's bed 0 touched is bare when the ties are made, and is tied to a node of the three beds within 0.08 mm or left bare. None is in a field proper of the macula by the judge's row. The bed of the nerve fibre layer, laid afterwards, has to take the tips that are its own
  (at the nerve head 39 to 44 bare tips in the field proper of four fields, 18 to 25 in the delivered networks of the
  same fields).
- **0.1 (table) and 0.4, decision D17**: "at most 1.0 mm across" for "at most 0.5 mm across"; the measured line as
  above.
- **1.3, `meta["removed"]`**: one more entry, `wide`: `strands`, `length_mm`, `by_bed`, and the same for what is
  saved (what goes on a branch wider than `prune_small`). `reach_mm` is 1.0.
- **6.2, the table of reaches**: "the removal of dead branches | 1.0 mm | the rule (`prune_reach`); 0.81 mm of it seen by its own check on graphs cut inside the built box (96 fields of the shaping eyes)". And
  under "Three things that the halo does not bound": "a dead branch wider than 1.0 mm, which stays" (in the built
  box, outside what is saved, one field of the 96 holds one: eye 6916 at 6 mm, 1.9 mm of vessel in the corner of
  the halo, cut by the box).
- **6.2, the reach of growth** (seen on the way; not this step's doing, and the same with the old bound): with a
  halo of 0.8 mm in place of 1.0 mm two 3 mm fields near the nerve head (about (3.9, -0.9) of eye 6003 and (3.3,
  -0.8) of eye 6904) keep every piece and move 10 and 13 lumens of the deep bed, the farthest 0.13 mm inside what is
  saved: 0.93 mm from the edge of the built box, where the section has 0.87 mm as the largest and names 0.9 mm as
  the reason to raise `halo`. With 1.5 mm in place of 1.0 mm the saved network is the same in all seven fields
  tried. The room to spare is 0.07 mm by this one field.
- **7.1, target H3**: "pieces left standing on no way in what is saved: 0" is now measured as above; "at most 0.5 %
  of the length not drawn taken out of what is saved" is NOT met by the pattern without the bed of the nerve fibre
  layer in its graph: 0.79 % in a 3 mm field, 0.84 % in a 4 mm field, 0.85 % in a 6 mm field and 0.76 % at the nerve head (24 shaping eyes each), where the delivered pattern has 0.49, 0.45, 0.53 and 0.42 %. Nearly all of that is not the bound but the order: without round 1's bed in the graph,
  what lay on a way only through that bed is dead. The target needs a new number, or the order needs the owner's
  eye.
- **7, a count to avoid**: "vessels on no way over what is saved less a rim of 50 um" has a few vessels in the margin
  of most fields, delivered and mended alike: 3 mm at the fovea: 29 vessels (2.8 mm) in 8 of 12 fields, where the delivered networks of the same fields have 24 (2.4 mm) in 6; 4 mm about (0.5, 0): 11 vessels (1.2 mm) in 5 of 12 fields, where the delivered networks of the same fields have 14 (2.0 mm) in 5; 6 mm at the fovea: 34 vessels (3.8 mm) in 16 of 24 fields, where the delivered networks of the same fields have 32 (4.7 mm) in 16. They are the cut of the save box: a junction near the edge
  loses an arm whose middle lies outside and no end is left to read as cut. Rule A4 is tested on the field proper
  (the judges' rows) and, for what is saved, on the graph of the built box before the cut (`meta["removed"]`: left
  standing in what is saved).
- **8.3, test 31** (`dead_branches` on hand-made graphs): two graphs more: a net of 0.8 mm that hangs on one node
  goes whole; a net of 1.2 mm that hangs on one node stays, less the parts of at most 1.0 mm that hang on it.
  **8.2, test 51** (the default halo against 1.5 mm) guards the bound as it guards growth.
- **A.2**: `prune_reach` 1.0 (was 0.5); `prune_small` 0.5 (new; record only); `prune_check_shrink` 0.3 (unchanged).
  A rule of the parameters: `prune_reach` <= `halo`.
- **10, risks** (new): (1) **holes in the superficial bed.** A place between drawn vessels whose part of the
  superficial bed went has no superficial capillaries. Measured as the largest circle that holds no superficial capillary, no
  drawn lumen and no place barred to the bed (zone, nerve head, sleeves), centre in the field proper, 24 shaping
  eyes: the largest gap of a 6 mm field is 201 (165 to 273) um across in the delivered pattern and 231 (186 to 283) um
  after; where it is new the order made it in 19 eyes and the bound in 0; the loop about it
  has 0.101 (0.060 to 0.212) mm2. Through all beds of the inner retina the largest gap is unchanged (96 (80 to 136) um).
  A slab of the superficial plexus alone would show the hole. (2) such a place is quiet in the two deeper beds too,
  in the delivered pattern as well (0.11 to 0.22 mm/s where the beds have 0.75 to 0.83, eyes 6911 and 6003). In the
  growth engine's own tree the tissue sites of the nine places hang on the arteries that bound them (62 to 100 % of
  their demand on drawn arteries of 18 um and more, 0 to 2 steps below vessel level), and the pattern makes a
  pathway only at the end of a drawn twig and none inside a sleeve: the feed that the engine has is not in the
  pattern. A feed from the artery beside the place brings blood, and with the judges' reading of 5.4 (the demand of
  the nearest tissue to every root) three to twelve times too much: 770 pL/s through one vessel in eye 6911, where the
  sites of its two places ask for 246 and 345. What the plan of the solve would need is in `octa/round3/dead/build/design.md`,
  section 6.5; it is not decided here.
