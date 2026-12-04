## 5. Tries to break it

**A field in which an order leaves something on no way.**

- **F is broken in four eyes of the eleven built under it** (found in the rows of the queues, then looked at): the island of the bed
  in eye 6803 (0.226 mm, in the field proper of the 3, 4 and 6 mm field), four islands in eye 6928 at 4 mm (1.011 mm; the
  eye in which the removal's judge found the widest dead parts among its fresh eyes), an island in eye 6702 (0.315 mm, in its 4 and
  6 mm field), and A BARE TIP: in eye 6701 a drawn venule of 10.9 um ends at (0.079, -1.233) mm with nothing at it (21.6 um
  of drawn vessel beyond its last junction), in the field proper of its 3, 4 and 6 mm field. `code/jc_baretip.py`: under A the pattern's own tie holds that tip (three pieces, 20 um, to the superficial
  bed). The mechanism, from the code and the two networks: under order first the bed ties the tip to one of its points;
  the point hung on that eye's island (0.57 mm across), which the removal then takes; under F the bed's tail stays, so
  the tip is "not bare" when the pattern ties, and the last peel then takes the tail back to the drawn node, tie and all.
- **G on the same eyes**: nothing on no way, no island, no bare tip, no blind end in any field proper (eyes 6803, 6928 and
  6701 at 4 mm by the queues; eye 6701 at 6 mm built for this by me: the removal takes 8.70 mm of the bed there, 1,024
  pieces, and the tip is tied by the pattern as under A; eye 6803 at 6 mm and in three cut fields, below; eye 6702 at 4 mm by the
  queues, not at 6 mm).
- **A**: nothing in any field.

**An eye with a wide dead branch; a dead part wider than the bound; a pair of fields with other tissue** (`code/jc_break.sh`,
`code/jc_revive.sh`; `code/jc_breaksum.py` prints the records of `rec/break/`). Eye 6916 is a SHAPING eye of the removal
(its one field of 96 with a dead part wider than the bound in the halo); it is used here only to break something. The
cuts: three 3 mm fields whose built box cuts through the patch of eye 6803 that the bed carries under order first (about
(1.5, 2.0), 0.78 mm across), ends just behind it, or holds it at the side, each held against the 6 mm field of the same
state on what the small field saves.

@@run jc_breaksum.py

Read: (a) **Eye 6916**: order A leaves the wide part standing in the halo (11 vessels, 1.91 mm in the built box, none in
what is saved), and the bed, with `revive` off, does not touch it; order G leaves nothing standing anywhere: with the bed
in the graph that part lies on a way. Nothing on no way in the field proper under either. (b) **The cuts**: the same
tissue under G and under A, three of three each; a part that the bed carries is carried alike in the small field and in
the large one. (c) **`revive` on under order A**: not a byte changes where nothing is left standing (eye 6803). In eye 6916
the bed then lands on the part in the halo (119 of its 196 pieces come onto an ear) and makes 122 pieces more in the built
box, none of them in what is saved: the node table is the same bytes, the segment table has the same number of rows and
the same lengths of the bed, and another md5 (I did not look which column; the names of vessels are numbered through
the built box). So the switch decides something exactly where a dead part is wider than the bound, as the text says, and
`revive` off is the setting under which a part in the halo cannot reach into what is saved.

**A field at the nerve head**: four heads in A, F and G (section 2.1): nothing on no way, no island, no blind end; the bare
tips of the head under every order, three more in two heads under order first; the same tissue in a 3 mm field moved onto
the margin of the head in two eyes under A, F and G. The judge of the mended bed found it not fit to be fixed in the
specification at the nerve head; nothing here changes that, and nothing here was done to test the head beyond these rows.

**A hole that only one order has**: section 3 (19 of the 24 largest circles of the superficial bed of eight eyes under A;
none under F). **The largest hole by a count of my own** (`code/jc_owncircle.py`: points every 2 um along every piece, no
code of either judge, the zone left out as a circle of 0.5 mm), eye 6803 at 6 mm:
@@run jc_owncirclesum.py
  Under A both counts put the largest hole of that eye into the same strip (my centre is that of `jb_holes.py`'s second
  circle, 293 um at (1.71, 2.02) mm); mine is the wider by 12 to 30 um because it takes the wall of a drawn vessel from
  the nearest point of a centre line, which lets a circle reach a little into a wide vessel that stands beside a thin
  one. Under G neither count has a hole there.

**What I could not break**: order A and order G, by any field built. What I did not try is in section 8.
