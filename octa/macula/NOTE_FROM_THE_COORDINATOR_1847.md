# Note from the coordinator, 3 December, 18:47 UTC: the bed generator has a second version

The refinement of the combined pattern was delivered at 18:34: `octa/round3/combined/` (proto/, design.md;
the version your snapshot holds is kept there as v1/). An independent judge is measuring it now. You stay on
the snapshot for this stage; this is so that you know what you will be moved onto, and what not to spend
time on.

- **For a caller nothing changed in the entry points**: assemble.make, field.build, field.drawn_pieces,
  proto/make_networks.py and py.sh keep their names, arguments and defaults; design.md section 0.1 lists
  every changed signature and default, and work/params_diff.py prints them. field.drawn_pieces is still the
  identity. So a design that is a layer on top (what it does to the drawn pieces, where the beds are fed
  and drained) should move without change. Say in your design.md which functions of the generator your
  layer calls or replaces.
- **What the second version mended, which you therefore need not work around**: the removal of vessels on no
  way has a bound of 0.5 mm; the intermediate bed is one net on two levels inside its layer again (no
  longer two planes); vessels leave the ring round the zone obliquely and less often; the length of the
  superficial bed is flat from 400 um out.
- **What it did not mend, so do not read it as your design's fault**: flow (the solve needs 67.8 mmHg where
  the tree has 46.8; speeds as uneven as before); the bed of the nerve fibre layer is still round 1's
  parallel capillaries (not the specification's rule 3.6: it stripes the superficial slab and its lumens
  pass through others 142 times per field); the strands of the superficial bed lie across each other
  (alignment -0.15 against +0.09 real through the probe); the superficial bed is thin in a margin of about
  40 um beside every artery's sleeve and between two arteries that run side by side.
- **One thing of the second version that bears on your flow rows**: the superficial bed is grown by tips
  "from places on the thin twigs and from the ring". If your design removes or shortens thin twigs, those
  places go with them: this is the dependence my launch note named (point 4), now in the generator's own
  words.
