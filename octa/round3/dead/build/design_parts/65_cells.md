### 6.5 The root: what such a cell would need to carry blood at the speed of its bed (for the plan of the solve; nothing of this is built)

The coordinator's note of 10:35, point 3. What is measured, then what follows from it.

**Measured.**
1. The nine dead parts are pieces of the superficial bed in a cell that sleeves of arteries bound on all sides but a
   mouth; no feeding pathway enters the cell and no drawn vein is in it (section 2). Built without sleeves they are
   live.
2. In the delivered pattern the two beds below such a cell are slow as well: 0.16 and 0.11 mm/s under the second part
   of eye 6911 (their beds: 0.83 and 0.75), 0.22 and 0.20 under eye 6003 (section 3 (b); the second judge's solve).
3. Joined by capillaries to their own bed or to a bed below, three of the four large parts all but stand: every place
   that a capillary can lead to has nearly the pressure of the place where the part hangs (section 3 (b)).
4. Fed from the artery beside them, they race: 5.5 to 11.8 mm/s, 3 to 12 times their bed's speed, 770 pL/s through one
   new vessel in eye 6911 (section 3 (d)). The solve as the judges run it (specification 5.4, item 3) gives an arterial
   root the demand of all tissue nearer to it than to any other arterial root.
5. **What the growth engine's own tree says** (`code/cell_feed.py`, read from the cached eyes; `work/cell_feed.json`).
   For the tissue sites in the box of each case: the drawn vessel at which the site's path towards the root first
   meets the node table, in the arterial and in the venous tree.

@@cell_feed@@

   In all nine cases **the engine feeds the cell from the arteries that bound it**: 62 to 100 % of the demand of the
   sites in the box hangs on drawn arteries of 18 um and more (lumens 19 to 120 um), by 0 to 2 steps below vessel
   level, at most 0.39 mm along the tree. The rest hangs on twigs of about 10 um. The sites drain into drawn veins of 9
   to 26 um (in three cases also wider ones, 55 to 153 um) at most 0.40 mm away, inside the box in five cases, just outside in the others.
   The demand of the sites in a box is 226 to 480 pL/s for all beds (0.12 to 0.25 mm2; 1,200 to 2,600 pL/s per mm2),
   with the blood flow of the eye as the network's trait has it. (The box of a branch holds 5 to 14 sites, some of
   them nodes of the bounding arteries themselves; this is a reading of the engine's tree, not a solve.)

**What follows.** The pattern makes a pathway only at the end of a drawn twig (5.1: the rows of a twig within 0.3 mm
of its terminal), and no place inside a sleeve (5.1, item 4 of the superficial bed). The engine's feed of such a cell
is neither: it is a channel below vessel level that leaves an artery of 20 to 40 um through its side. So the demand of
the cell is in the `flow` of the artery beside it, and the pattern has no vessel by which to deliver it. That is the
root of the dead parts (the superficial bed of the cell joins nothing that is fed) and of the quiet beds below.

For such a cell to carry blood at the speed of its bed, three things are needed, in this order:

1. **A feeding pathway where the engine has one**: at the drawn node of the bounding artery on which the engine's
   tree hangs sites below vessel level (the nodes of the table above), a vessel that leaves the artery
   through its sleeve and ends in places of the beds of the cell, as a terminal twig does. This needs an exception to
   "no place inside a sleeve" for the side of an artery from which the engine's tree itself leaves, or a drawn table
   that keeps the first step below vessel level as a twig.
2. **Its share of the demand: that of the sites that hang on it, and not the tissue nearest to it.** By the engine's
   tree that is the sum of `site_demand` over the sites that reach the node without passing another drawn node:
   226 to 480 pL/s per case for all beds, where the judges' reading gave one such vessel 770 pL/s in eye 6911 (the
   two boxes of that eye ask for 345 and 246). The specification's own rule (5.4: "hands the demand of a feeding cell
   to its roots through its plan of places and ties") would do this; the reading by the nearest root, which both
   judges use for want of a plan, cannot, because the roots round such a cell are far away by construction. An
   estimate, not a solve: 250 pL/s through a part of 3.3 mm of capillary with paths of about 0.5 mm (six or seven in
   parallel, red-cell column 17 um2) is about 2 mm/s if all of it passed the superficial bed and about 0.7 mm/s for a
   third of it; the bed there has 1.6 to 2.1 mm/s.
3. **A way out at the other end**: the venules that the engine drains these sites into (9 to 26 um, 0.1 to 0.4 mm
   from the site). Where they lie outside the cell the blood has to leave through the mouth of the cell or through
   the beds below; the joins of candidate (b) (to the own bed under the artery, or a capillary to the bed below) are
   that way out, and they carried blood wherever the far end had another pressure.

Not measured here, and the first thing to measure there: how many cells of an eye are fed this way (the nine cases are
the ones whose superficial part happens to be dead; the quiet places of the two deeper beds were looked at under two
of them only), and whether the speed comes out as the estimate says.
