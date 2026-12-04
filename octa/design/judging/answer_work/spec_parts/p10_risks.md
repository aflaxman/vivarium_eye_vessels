## 10. Open risks, and questions for the owner

### Risks

1. **The lattice of places is the centre of the flow design and no prototype has it.** It was
   tested on a synthetic single bed with ideal ties (E10) and, in the rig, on the superficial
   bed of four real eyes alone (SD over mean 0.86 to 0.92 against a bound of 0.90, and 5.7 to
   6.4 % slow against a bound of 6 %, before cross vessels are out). On real trees, in three
   beds at once, with ties of real length and a superficial bed that is open along its
   arteries, nobody has solved a flow. Work package 7 is the gate and names the fallback.
2. **Even at its best the flow stays more uneven than measured** (expected 0.8 to 0.9 against
   0.50), and the instrument dims slow capillaries. An isotropic mesh cannot go below 0.53. If
   the pictures still show gaps, the next step is a mesh whose cells are long along the way of
   the blood (the direction field of 3.1 exists for it), not a lumen rule.
3. **The rule for cross vessels in its local form is untested**, and its effect on loop areas
   and closedness is unknown (A3, A4). The targets F4 and F5 lean on it for their last 0.06.
4. **The look.** The panel names "regular polygons" for every simulated bed, the stand-in's
   even honeycomb worst. A honeycomb of hard-core cells is regular; what works against it here
   (density noise, removed cross vessels, stretch, courses) is set by assumption. The courses
   now have twice the swing and half as much warp again as in units, to reach the measured
   length over chord on a mesh of short vessels: nobody has seen them. No panel has seen any
   of it, nor the arterioles and venules inside the deep bed, nor one deep bed alone.
5. **The bed of the nerve fibre layer** as a closed mesh (A4, bed 0): no design has one; the
   joins of 3.6 are a guess from one loop area. Its links to the superficial bed, its places
   and ties on the nerve head and the end of a capillary before a drawn vessel are untested in
   any prototype and in the rig.
6. **The superficial bed by label is 10 um shallow in all three designs** (57 to 58 against
   67); by the source's method units is on target. If slabs are cut at fixed offsets this
   matters.
7. **The pit of units** varies too little in slope, and its zone depends on the critical
   thickness more than measured (2.4).
8. **Drawn vessels above the inner surface.** Where the inner retina is thinner than a wide
   vessel (arcade vessels of 95 um in 100 um of inner retina at 6 mm), the vessel rises above
   the ILM of the layer model (3.4, rule 5): 18 to 24 % of the kept vessel length of the
   temporal field in the rig. `z_ilm` gives the instrument a surface for it, of a minimal
   shape that nobody has rendered; the instrument prototype starts its slabs at depth 0 and
   would cut such vessels off.
9. **Rows and memory.** Kept vessels in pieces of 12 um and capillaries in pieces of 10 um give
   about 170,000 pieces for a 3 mm field (units) and about 1.9 million for the built region of
   a 12 mm field; expected under 1.5 GB with the solve on junctions, not measured.
10. **Determinism across versions of scipy** (Delaunay, SuperLU) was not tried by anyone; test
    49 is there to catch it, not to prevent it.
11. **The engine has moved under the prototypes once already** (3 December). Only public
    functions are used; work package 0 has to be merged before 4.
12. **Veins are labelled with a nominal flow** that the beds deliver only in sum (F2).
13. **Which fields.** On the nerve head there is bed 0 only. No field outside the fine part of
    the retina: a 12 mm field at the fovea is accepted, one centred between fovea and disc is
    not (the engine's `fine_axes`). In the part of a halo that lies outside the fine part the
    beds have no places; what is saved lies at least 0.2 mm inside.
14. **The evidence itself.** Eight eyes per design; raters that are AI models; two of the three
    judges did not look through an instrument. The anatomy numbers quoted for a part hold for
    the design it comes from, not for the combination specified here. The rig that tested the
    combination (the reader's and its extension) is not the package: it stops before the cross
    vessels, the courses, bed 0 and the solve in three beds; its flows are of single beds with
    ideal ties; its eyes are eight (24 for one count, four for the plan).
15. **Counts that stay wrong**: 14 pairs of kept vessels across the 1.2 mm circle against 9
    (G3); the calibre hierarchy of the node table (smooth tubes of few calibres, named by all
    raters) is the engine's and is not touched here.
16. **The capillary-free zone.** It is made in a new way, shown in the rig beside arteries
    (I1 to I3 met on eight eyes). Three things follow from it that nobody has judged: the
    superficial bed is open along every kept artery, so an artery that crosses a field cuts
    the bed in two (largest part 0.24 to 0.98 of the bed in disc and temporal fields); the
    sleeves take 13 to 24 % of the bed, which the calibration has to give back; and the
    capillary that borders the zone runs beside the artery as an unbroken line, where a real
    border is made of the ends of loops. Opening that line was tried and makes the zone two to
    three times too wide (X10). The picture `judging/answer_work/x10_4242_chains.png` goes to
    the next panel.
17. **A collecting venule (18.8 um) is wider than the twig it enters** (10 to 17 um), because
    the thin venules of the node table follow flow and histology's are wider than their flow
    asks. The trunk is a dot in a slab, so it may never show; if it does, the choices are a
    limit on the trunk (units has one in effect and misses the lumen: 14.3 um) or letting it
    enter the nearest kept vein.
18. **The thin end of the intermediate bed is not drawn.** The bed ends where its target falls
    to 5 mm/mm2, about 7.0 mm on the temporal-superior diagonal, because the generator cannot
    make a mesh thinner than that; measured, it fades to a tenth of its plateau at 8.2 mm
    (target C3, a declared miss of about 0.4 mm beyond its tolerance). What is missing is 2.4
    to 5 mm/mm2 of single capillaries on a ring about 1.2 mm wide. No rater has looked at a
    field there.
19. **The trees leave less pressure than the beds need in some eyes.** Flows are given where
    beds meet arteries, so the pressure of an arterial root in the table (from the tree) and
    the pressure the solve needs there differ; in one eye of four the tree had less than the
    venous side at 7 % of the places. Reported per field (`roots_below`), not cured; whoever
    uses pressures has to know it (question 11).
20. **The lattice shows.** With a jitter of 0.2 the feeding places as drawn keep 0.45 to 0.59
    of the first peak of a perfect lattice (rig X3b), after sleeves and junctions have moved
    them. A network trained on the pictures could learn the period from the ends of the ties
    and from the dots of the diving arterioles. More jitter costs evenness (0.3: + 0.03 in SD
    over mean, peak 0.29 to 0.47).
21. **Tips first, and the take-over, are new.** Shown in the rig on the plan of four eyes, with
    no flow solved. The share of arterioles that dive straight is now an outcome (16 to 19 %
    against 21 %); the take-over draws 1.8 to 2.1 diving arterioles per mm2 that run 0.2 mm at
    the level of the twig before they dive; ties to tips are 0.11 to 0.13 mm long in the
    median. Nobody has seen them in a slab.
22. **Where the Zeiss rule cuts depends on 20 um that are assumed** (the distance of the
    surface a device fits from Bruch's membrane): with 20 um the deep bed lies 12 um below the
    cut and wholly in the deep slab, with 0 um the cut passes through the bed (K1; question 4).
23. **The deep bed is fed at about 6 places per mm2**, with arterioles along its mesh: on a
    synthetic mesh SD over mean 0.90 against a bound of 0.95, and 7.2 % slow against a bound
    of 6 %, before cross vessels are out; untested on a bed whose places follow real feeding
    cells.
24. **The instrument prototype cannot read what this specification writes**: it has flat
    layers of its own, a fixed volume and slabs from depth 0 (1.3). Until it reads the layer
    file, no picture is a picture of this specification's depths.

### Questions that only the owner can answer

1. **The cut for thin twigs.** 15 um meets the crossings graders mark, the length of wide
   vessel and the pathways; 20 um would meet the 9 pairs round the fovea instead and leave 4
   crossings. Is 15 um the right trade, and may the labels of "large vessels" exclude pathway
   vessels?
2. **What is the flow for?** For pre-training on segmentation, artery/vein, zone and bed labels
   only the brightness of capillaries depends on it. If uneven flow keeps dimming capillaries
   in the pictures, should the instrument be given the solved speed as it is (physically
   consistent, patchy) or a compressed one (even, no longer the flow of the network)? This
   specification delivers the first and labels it.
3. **May the geometry go first and the flow later** (`flow=False`), if the gate of work package
   7 fails or takes long?
4. **What a "deep slab" is, and which surface a Zeiss device fits.** The panel's deep tiles
   held the intermediate and the deep bed; by the presets' own depth rules the intermediate
   bed lies in the superficial slab of Topcon and Zeiss and in the deep complex of Optovue.
   Which labels and slabs should the dataset carry: beds, device slabs, or both? And the Zeiss
   rule counts 110 um up from a fitted surface: this specification assumes that surface 20 um
   above Bruch's membrane, which puts the deep bed in the deep slab; if it is Bruch's membrane
   itself, the rule cuts through the deep bed, and either the layer model or the preset's rule
   has to give before deep slabs are rendered for Zeiss.
5. **The lumen.** 6.5 um is chosen for the speed of red cells; histology has 6.9 to 8.3, and
   Chan's area fractions are met only with 8.3. Is the living lumen the right one for the
   images?
6. **Two functions added to the engine's public interface, and one entry of the state named
   in it** (`site_demand`, `eye_anatomy`; `state["seed"]`: work package 0), with their place in
   `CLAUDE.md` and `docs/model.md`: agreed?
7. **A cut on flow changes what "drawn" means** in the 3D network while the node table and the
   fundus validation stay as they are. Is one eye with two readings of its thin twigs
   acceptable in the documentation?
8. **The next panel**: one tile per simulated eye, slabs cut by depth with the network's layer
   file, the deep bed alone beside the deep complex, a rendering at full signal beside the one
   with speeds, the same for the control, and a superficial slab that shows the border of the
   capillary-free zone. Human graders, or AI raters again?
9. **Variation not modelled**: age, sex, axial length, left eyes, fellow eyes. Needed for the
   first dataset?
10. **The ROSE-O counts** (17.2 crossings, 80.5 bifurcations, 4.4 mm/mm2 of vessel drawn wide)
    are used here as targets: numbers measured on ROSE (Ma et al. 2021, Hao et al. 2022,
    doi:10.5281/zenodo.12775880), which may be published with that citation. No image or label
    of ROSE is in this document or in anything it asks to be built.
11. **Pressures.** Where the trees leave less pressure than the beds need (risk 19), should the
    total flow of the eye give, or the calibres of the pathway vessels in the network (the node
    table staying as it is), or is a table whose arterial pressures are the trees' and whose
    flows are the beds' acceptable as long as it says so?
12. **The thin end of the intermediate bed** (risk 18): is a bed that ends at 7 mm acceptable
    for the first dataset, whose fields are 3 and 6 mm at the fovea, or should single
    capillaries between the superficial and the deep bed be designed for it?
13. **Evenness or no visible lattice** (risk 20): this specification puts the evenness of
    flow first: the jitter of the places stays at 0.2 and goes to 0.3 only if F4 and F5 still
    hold in every bed. Is that the right order, or does a period that a network could learn
    from the pictures weigh more than 0.03 in SD over mean?
14. **Widefield placement.** A 12 mm field centred between fovea and disc, as some devices
    place it, needs a larger fine part of the engine's mesh (another `fine_axes`, which is
    another eye for every seed). Is it needed?

