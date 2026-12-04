# Round 3, third stage: the bed of the nerve fibre layer by rule 3.6. Running log

Times are UTC by the clock (date -u), 3 December 2026 unless a date is written.

## 22:09 start
- Task read. Folder made: octa/round3/nfl/build/. No NOTE_FROM_THE_COORDINATOR file in octa/round3/nfl/ at the start
  (the notes of the task text itself, written 22:06, are read: how much of the bed a macular field holds comes first;
  the drawn vessels will change, so the bed reads them through an interface; the harness octa/macula/harness for picture
  rows; one computation at a time at nice 15, no torch).
- Machine at the start: load 5.1 on 4 processors, 11 GB of disk free, 12 GB of memory available.
- Read so far: specification 2.2, 3.1, 3.2 (steps 6, 8), 3.4, 3.6, 5.1, 5.2, 6.1, 6.2, the appendix rows of rpc_*, risk 5,
  tests 21 and 41; combined/design.md whole; proto/field.py (the bed is field._radial_capillaries, called once from
  field.build after the grown beds and before wire.prune_dead), beds.py, wire.py, assemble.py, hashing.py, tissue.py;
  judge B's report sections 0, 2, E, G, 4, 6, 7, 8.

## 22:23 experiment 1: the unchanged copy, and the same build without round 1's bed
- Copied combined/proto to build/proto (byte copy), the judge B's code to build/judge/code (unchanged; read only), py.sh
  (pinned engine, kit, one thread, nice 15). build/cache holds links to the grown eyes of combined/cache (grown there by the
  pinned engine at 12:46; nothing is written through the links).
- Hypothesis: beds 1 to 3 of the delivered networks do not depend on the old bed. Run: work/exp_nobed.py 6001
  (a) unchanged copy, 3 mm at the fovea of eye 6001: nodes, segments and layer file have the md5 sums of the delivered
      files; 17.3 s at a load of 5.
  (b) the same with field._radial_capillaries switched off: 15.0 s (the old bed costs about 2.3 s of a build).
      Every piece of that build is in the delivered network (137,809 pieces, 0 without a partner, 0 lumens, 0 labels).
      The delivered network holds 17,038 pieces of the old bed AND 428 pieces of the superficial bed (of 46,267) that
      the build without the old bed does not have: they stood only because a capillary of the old bed joined them
      (wire.prune_dead keeps the old bed as part of the graph, "stays").
- So the hypothesis is false in one direction: 0.9 % of the superficial bed of eye 6001 as delivered hangs on the old bed.
  Decision: beds 1 to 3 are decided WITHOUT bed 0 (the removal of vessels on no way and the ties of bare tips run before
  the new bed is laid), and the new bed hangs on what stands. Reason: a bed 1 whose pieces depend on bed 0, whose links
  depend on bed 1, has no order in which it can be built, and its reach would add bed 0's. The price is listed for all
  eight eyes in the comparison (requirement 4): the pieces of bed 1 that only the old bed held are gone.
  (I ran the script twice by mistake: 37 s of machine time wasted.)

## 22:27 experiment 2: a field about the disc with the unchanged prototype
- Run: work/exp_disc.py 6001 (assemble.make(6001, disc centre (4.380, 0.517), 4.5 mm), unchanged copy).
- Out: it builds. 26.9 s, 542 MB, 261,170 pieces (bed 0: 58,715; beds 1 to 3: 79,381 / 53,551 / 61,280; between beds 8,243).
  Tips of drawn vessels in the built box 471, bare after the removal 83, tied 63, LEFT BARE 20 (on the nerve head there is no
  bed 1 to 3 to tie them to). wire.prune_dead took 3.05 s of it. Nothing stops the prototype from building a field there.
- Design decisions taken while reading the code (each goes into design.md):
  * the new bed is a module of its own (proto/nfl.py) that reads three things: the layer model with the traits, the drawn
    vessels as pieces (two ends with depth, lumen, artery or vein, whether the vessel ends at an end), and the superficial
    bed as it stands after the prototype's own removal (nodes on its capillaries, with how far each lies from the
    junctions of its vessel);
  * the starting places, lengths, gaps and the clash rule need the layer model only, so they are computed on the built box
    padded by (2 x passes - 1) x clash distance + half the longest capillary = 2.1 mm: the thinning then costs none of the
    halo (the specification's 6.2 counts "three passes of half the longest capillary" = 1.1 mm against the halo; the strict
    reach of three passes is five clash distances, 1.75 mm);
  * a link lands on the nearest NODE of a capillary of bed 1 (its pieces are 10 um long), so no piece of bed 1 is cut and
    bed 1 stays piece for piece; the landing node becomes a junction of three in the graph.

## 22:37 the bed by rule 3.6, first build (proto/nfl.py)
- Written: proto/nfl.py (the bed), and in the copy of the prototype: field.py (round 1's _radial_capillaries and its call are gone;
  nfl.lay is called after wire.prune_dead and wire.tie_bare_tips), beds.py (PARAMS["nfl"], role 11 "capillary between the nerve
  fibre bed and the superficial bed"), hashing.py (seven streams), wire.py (the links left standing on no way are remembered;
  comment), assemble.py (one sentence of the description).
- Run: work/try1.py 6001 (3 mm at the fovea). 14.4 s for the field at a load of 5 (unchanged prototype 17.3 s); the bed 1.9 s.
  Beds 1 to 3, the vessels between beds and the drawn pieces are piece for piece those of the build without bed 0
  (137,809 pieces both ways, 0 without a partner). New: 13,992 pieces of bed 0 and 7,025 pieces of links.
- The record of the bed (eye 6001, built box): 10,451 candidates in the padded box, 4,436 stay after the clash rule, 1,958 within
  reach of the built box. Of these 1,160 end before a drawn wall (59 %), 69 where the sheet is not present, 277 have no length.
  Joins: 4,331 places, 488 without a neighbour in reach, 726 one of two within 40 um, 71 on a landing that was taken, 40 through a
  drawn lumen, 2,992 made. Links: 5,141 points (3,362 ends), 416 without an edge in reach, 138 with every edge in reach behind a
  drawn lumen, 559 on a landing another link has, 4,028 made. Removal (bound 0.5 mm): 728 vessels, widest branch 0.48 mm; of the
  bed in what is saved 7.0 of 144 mm (4.9 %); left standing in what is saved 0 (949 pieces in the halo, at the edge of the box).
- HOW MUCH BED A MACULAR FIELD HOLDS (note 1 of the task), work/profile.py (mine): eye 6001, 3 mm, field proper, by bed label.
  Rule 2.2 by itself, from the layer model and the traits of the eye (density x density_bed 1.174, nfl_scale 1.105), on a grid of
  10 um: 9.56 mm/mm2 in the field, 7.55 in the ring 0.5 to 1.4 mm (nasal 9.3, temporal 3.2, superior 8.0, inferior 9.7); mean
  thickness of the layer in the ring 23.6 um, the bed present on 0.80 of it.
  THE DELIVERED BED (round 1's rule) by the same measure: 10.10 in the field, 7.59 in the ring (10.2 / 1.2 / 7.2 / 11.7).
  THE NEW BED: 7.44 in the field (+ 1.20 of links), 6.07 in the ring (8.1 / 2.5 / 5.5 / 8.1) + 0.96 of links.
  So the 'about 2' of the note is NOT what rule 2.2 gives in eye 6001: it gives 7.5 there, because that eye has a nerve fibre
  layer 10.5 % thicker than the mean eye and 17 % more capillaries, and the layer in the ring is only 5.7 um over the threshold
  of 17.9 um on average. The old bed was at the rule's level in the ring of this eye, not four times over it (to be held
  against the other seven eyes and a mean eye: next).
- Looked at the drawing of the bed (work/tmp/new6001_all.png, new6001_nasal.png; I am an AI vision model, weak evidence):
  long straight parallel capillaries along the fibres on the nasal side; joins as straight rungs at right angles (ladders);
  capillaries end in rows on both sides of every artery that lies in the thin layer.
- Started: 4 mm fields about (0.5, 0) of eyes 6001 to 6008 (the judge's window at 2 mm nasal).
