## 5. The rules A1 to A5 after the mend, measured (task 4)

All with the frozen copy (no bed 0, bound 1.0 mm). The builds: `code/full_eye.sh` (the 3 mm, the 4 mm and the 6 mm
field of an eye, an odd 3 mm field about (0.137, -0.291) for ten eyes; on each the second judge's wiring rows and
solve, unchanged; `same_tissue.py` on the pairs), `code/q_rules.sh`, `code/q_extra.sh`, `code/q_last.sh`; records in
`full/`, `rules/`; summed by `code/summ.py` into `work/summ.json`.

**What was built, said plainly.** @@BUILT@@

### A4: every vessel on a way from an artery to a vein, in every field

@@A4_TABLE@@

- **Nothing is left standing on no way in what is saved, in any field built**, and by the census scan in none of the
  96 fields. Before the mend the same graphs left a branch wider than 0.5 mm in what is saved in 17 of the 96 census
  fields (8 of 24 eyes).
- **In the built box, outside what is saved, one field of 96 holds a dead part wider than the bound**: eye 6916 at
  6 mm, 11 vessels, 1.9 mm (three beds), in the corner of the halo and partly beyond the built box (its box reaches
  0.74 mm past the edge), hanging on places of drawn veins only. It is dead because the box ends, which is what the
  bound is there for; none of it is saved. (With 0.5 mm, 94 of the 96 built boxes held such parts, 268 mm in all.)
- **By the second judge's rows the field proper holds no vessel on no way, no blind end, no island and no bare tip
  of a drawn vessel in any macular field.** In the four fields at the nerve head: 39 to 44 bare tips of drawn vessels
  in the field proper (eyes 6001, 6003, 6005, 6904), where the delivered networks of the same fields have 18 to 25 and
  the order alone gives the same 39 to 44: tips on the nerve head that only round 1's bed 0 touched; the bed that is
  laid afterwards has to take them.
- **Parts joined to one side only:** one each in two fields (eye 6005 at 4 mm, eye 6906 at 3 mm), of no length in the
  field proper, and the same part in the delivered networks: the save box cuts them.
- **The count over what is saved LESS A RIM OF 50 um** (the way of the judge of the mended bed) has a few vessels in
  the margins: @@RIM@@ They are the cut of the save box, not dead parts: by the copy's record no piece of what is saved
  is on no way in the graph of the built box, of which what is saved is a part; and shown on eye 6001: a 7 mm field holds all that the 6 mm field
  saves inside its field proper, the judge's row there is 0, and what the 6 mm field saves is piece for piece in it
  (404,912 pieces held against each other, 0 without the same piece; `rules/wide7_e6001*.json`). A junction near the
  edge loses an arm whose middle lies outside, and no end is left that the count could read as cut. A judge who counts
  this way will find these; the delivered networks have as many.
- **Tips of drawn vessels left bare in the built box** (the ties of 5.2, item 4, run after the removal): @@TIPS@@

### A1: the same tissue in every field

The second judge's `same_tissue.py`, unchanged: every piece of what the smaller field saves is looked for in the larger
field and the reverse (place of both ends, lumen, kind, bed, role).

@@A1_TABLE@@

No piece without the same piece, no other lumen, no other label, in any pair. The removal's own check (the rule on the
graph of a box smaller by 0.3 mm on every side) decides no piece of what is saved otherwise in any field built.

### A2: the same bytes from two fresh processes

Eye 6001 at 3 mm, eye 6003 at 3 mm, eye 6911 at 4 mm (the eye with the most to remove), each built twice in fresh
processes with PYTHONHASHSEED 1 and 4242: the node table, the segment table and the layer file are the same bytes
(md5), and the description is the same but for its clock and its memory (`rules/bytes_*.txt`).

### A3: a bounded reach

*By its rule* the removal reads the tissue within **1.0 mm** of a vessel (the bound; 0.5 mm before): a branch of at
most the bound, the node it hangs on, and the fact that nothing else joins it. *As a sum:* a part that is dead only
because the graph ends holds a place where the graph ends; with the bound b it lies within b of the edge of the built
box; what is saved begins `halo` = 1.0 mm inside that edge; so with b <= halo the removal cannot take out of what is
saved a part that a larger box would show to be live. That sum holds for the removal on a graph that is the tissue.
**It is not a sum for the whole pattern**: the graph near the edge of the built box is not the tissue (growth has a
measured reach of 0.73 to 0.87 mm and no proven bound: specification 6.2), and by rule the two reaches add to more
than the halo, as they did with 0.5 mm. What holds the pattern is the measurement, as before:

- *The removal alone, on the census graphs cut inside the built box* (96 fields, section 3 (a)): with 0.7 mm of halo
  left no piece of what is saved is decided otherwise, whatever the bound; with 0.5 mm left the bound of 1.0 mm
  decides 195 pieces otherwise in two fields, the farthest 0.81 mm from the edge of the graph. So the removal with the
  bound of 1.0 mm is seen to reach 0.81 mm of its 1.0 (with 0.5 mm: 0.3 to 0.4 of 0.5, by the specification).
- *The whole pattern built with another halo* (`same_tissue.py` against the default build, what the field saves):

@@A3_TABLE@@

  **With 1.5 mm in place of 1.0 mm the saved network is the default build piece for piece, lumen for lumen, in all
  seven fields.** With 0.8 mm every piece is there in all seven; in the two fields near the nerve head (3 mm about the
  cases of eyes 6003 and 6904) 10 and 13 pieces of the deep bed have another lumen (by up to 2.7 um), 0.06 and 0.13 mm
  inside what is saved. With 0.6 mm four fields differ in pieces of the deep and the intermediate bed up to 0.17 mm
  inside what is saved, none in a field proper.
  **None of it is the removal's.** In the four fields where it was asked (eyes 6001 and 6007 at 0.6 mm; the fields
  about the cases of eyes 6003 and 6904 at 0.8 mm) the same pieces differ in the same way when the removal is the
  delivered one (bound 0.5 mm; `rules/halo_old_*`). It is growth's reach, which the specification has.
- **Seen on the way, and not the mend's: growth reaches farther than the specification measured.** The lumens that
  move with a halo of 0.8 mm in the field of eye 6904 lie 0.13 mm inside what is saved, which is 0.93 mm from the edge
  of the built box (eye 6003: 0.86 mm). The specification's largest was 0.87 mm, with "room to spare 0.13 mm of 1.0",
  and it names a reach above 0.9 mm as the reason to raise `halo`. That field lies near the nerve head (about (3.3,
  -0.8) mm); whether the specification's measurement had a field there I did not check. With 1.0 mm against 1.5 mm
  nothing moves in it. The room to spare is 0.07 mm by this one field.

### A5: cost and peak memory, beside the delivered prototype

Each build in a process of its own, the delivered prototype (`proto0`, with its bed 0) and the mended copy in turn,
twice, on a machine with a load of about 5 on four cores (`rules/cost_*.json`):

| field | delivered: seconds; peak MB | mended: seconds; peak MB | the removal itself, both |
|---|---|---|---|
| 3 mm (eyes 6001, 6002, 6911) | 11.0 to 13.2; 435 to 449 | 8.9 to 12.0; 357 to 379 | 0.8 to 1.2 s |
| 6 mm (eyes 6001, 6911) | 25.7 to 34.5; 626 to 683 | 20.5 to 36.2; 567 to 592 | 2.3 to 4.9 s |

The mended copy is no slower and needs less memory, because it lays no bed 0; the removal costs what it cost (one
tree of blocks, and one more for its check on the smaller box). A 3 mm field stays under 20 s and under 1 GB; a 6 mm
field costs 21 to 36 s and under 0.6 GB (a 7 mm field of eye 6001: 24 s, 641 MB). Over all fields built:
@@COST@@
