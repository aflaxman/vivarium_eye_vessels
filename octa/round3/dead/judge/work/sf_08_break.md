## 8. Tries to break it (task 5)

All with the frozen copy as it is; "0 / 0 / 0" is vessels on no way, blind ends and islands in the field proper by
the second judge of round 3's rows, and "nothing in what is saved" is the count on the built graph.

| try | fields | result |
|---|---|---|
| **The edge of a field through a dead part** (first judge, C2 a). The two wide parts of eyes 6801 and 6803: the edge of the field proper, of what is saved and of the built box through the middle of the part, and the part just inside the built box; from two sides and from above; each held against a 5 mm field that holds them all | 2 references of 5 mm, 14 fields of 3 mm | 0 / 0 / 0 in all 16; nothing in what is saved; the same tissue as the reference in what the small field saves, 8 pairs, 808,550 pieces, 0 without the same piece, 0 other lumen, 0 other label. The part goes in every field that holds it or a piece of it |
| **A large and a small avascular zone at the edge and in the corner of a field** (first judge, C2 b): eye 6927 (zone 0.33 to 0.47 mm, the largest of the 22) and eye 6702 (0.14 to 0.23 mm, the smallest); the fovea on the edge of what is saved, 0.7 mm outside it, and on the edge of the built box | 2 references, 6 fields | 0 / 0 / 0; the same tissue in 6 pairs (682,111 pieces, 0 differences). Where the built box cuts the zone, the removal takes 19 to 34 pieces of the ring about it, every one at least a halo outside what is saved |
| **The mid-periphery** (first judge's fields "edge", C2 c: 3 mm about (-4.3, 0), (0.8, 4.0), (0.8, -4.0), (-3.6, 3.2), eye 6802). They are NOT at the edge of the tissue: the finely meshed ellipse of the engine has semi-axes of 11.2 and 8.8 mm | 4 | 0 / 0 / 0; nothing in what is saved; the mend takes nothing there that the old bound left |
| **The edge of the finely meshed tissue** (second judge, queue sj2): 3 mm fields at the limit of what the specification's `check_field` accepts, superior (0, 6.5), inferior (0, -6.5), temporal (-8.8, 0), nasal beyond the nerve head (8.8, 0), and the specification's "temporal field" (-4.24, 4.24); eyes 6802 and 6922 | 10 | 0 / 0 / 0 in all ten; nothing in what is saved. BEFORE the mend the nasal field of eye 6802 holds 2.73 mm of the superficial bed on no way in what is saved (1.08 mm in the field proper), a part on 7 places of drawn veins only; the mend takes it. **ONE FIELD KEEPS A DEAD PART IN ITS HALO AFTER THE MEND**: eye 6922 about (-8.8, 0): 17 vessels, 2.64 mm by the removal's own record, superficial bed, on places of drawn veins only, at x -11.24 to -10.82, at the rim of the ellipse, 0.12 mm outside what the field saves. The whole branch is 1.51 mm across; what is left of it is 0.81 mm across, and the same rule asked again takes it (section 7.2). It is one of two builds of the frozen copy, of 177, with anything on no way in its built box; the other is the builder's own case, two rows down |
| **That part, nearer** (second judge, queue sj4): two fields of 1.5 mm that `check_field` accepts and whose saved corner comes nearest to it; and a probe, a field about the part itself | 2 (+1 that does not build) | 0 / 0 / 0, nothing in what is saved, nothing left in the built box: there the same tissue of the halo is decided otherwise. The probe field (about (-10.9, -1.1), outside what `check_field` accepts) stops the prototype with `ValueError: zero-size array` where it grows the intermediate bed: no refusal by name. The prototype's, not the mend's |
| **The builder's own case, in a field that holds its place** (second judge, queue sj7). The 6 mm field of shaping eye 6916 leaves 1.91 mm standing in its halo, about (4.9, 4.3) (the builder's claim 14; built again here: section 9). The tile of 6 mm about (3, 3) of a 12 mm field has that place in its field proper | 1 | 0 / 0 / 0; nothing on no way in what is saved or in the built box, and no dead branch wider than 0.5 mm at that place at all (before the mend neither). In the 6 mm field all of that part lies at x 4.63 to 5.08, OUTSIDE the box in which that build grows its beds (the built box with its pad ends at x 4.48): vessels that hang on drawn veins beyond that box. The builder's one case of "a part wider than the bound" is the edge of a box, not tissue |
| **How wide the dead branches are, by the rule's own measure** (second judge, queue sj6: the copy's decision held in the process; records only) | «LEFT_N» | 6 mm at the fovea: «CENSUS_F6». The edge of the fine tissue: «CENSUS_EDGE». A branch in a halo can be the cut of the box (the row above), so the widths that count are those with a piece in what a field saves: «CENSUS_F6_WIDEST_SAVED» mm at most in the macular fields, 0.879 mm in the nasal edge field of eye 6802 |
| **A 12 mm field in tiles** (first judge, C2 d): eye 6803, four tiles of 6 mm about (+-3, +-3) | 4 | 0 / 0 / 0 in every tile; nothing in what is saved; the strips that two tiles both save are the same piece for piece: 5 pairs, 152,438 pieces, 0 differences |
| **Fields away from the macula** (first judge, C3: 3 mm about (-3.0, 2.0) and (2.6, 3.0), the six judged eyes) | «FAR_N» | «FAR_RESULT» |
| **A halo below the bound** (first judge, C1): 0.6 and 0.8 mm in place of 1.0 | 8 | section 3, A3 |
| **A second application of the rule** (second judge; a graph drawn by hand, and «LEFT_N» builds in which the copy's own decision was asked again) | «LEFT_N» | section 7.2: the rule is not a fixed point. In the two builds in which it left anything standing, asked again it takes all that it left; in the other «LEFT_ZERO» it takes nothing more. Nothing of it in what any field saves |

**What this bears.** In no field that the specification accepts did the mended removal leave anything on no way in
what is saved, and no pair of fields disagreed about a piece that both save. It was not broken where it was tried.
What the tries do show is where it CAN break, and that nothing guards the place:

1. **At the rim of the finely meshed tissue a dead branch wider than the bound exists** (one of ten edge fields:
   1.51 mm with all that hangs on it), and the rule left 2.64 mm of it standing 0.12 mm outside what is saved.
   `check_field` tests the field with its margin against the ellipse and says of itself that "the halo is not
   tested". Two accepted fields that come nearest hold nothing of it; a third layout might. The rule is a bound, not
   a proof.
2. **The bound has less room at the edge of the fine tissue than in the macula.** With a piece in what a field
   saves, the widest dead branch of the macular fields is «CENSUS_F6_WIDEST_SAVED» mm across by the rule's own
   measure (eye 6803; then 0.733, eye 6935, and 0.717, eye 6931; the builder gives 0.71 for its shaping eyes):
   0.24 mm under the bound. In the nasal edge field of eye 6802 it is 0.879 mm: 0.12 mm under the bound. That is 22
   eyes in the macula, the builder's 24 beside them, and two eyes at the edge. A data set of
   some hundred eyes will meet a branch wider than 1.0 mm sooner or later; the removal then leaves a part of it
   standing, which can be narrower than the bound, and says so in its record, and NOTHING reads that record: no step
   of the pattern and no writer of a data set refuses a field whose record says that something on no way is left in
   what is saved (section 10).
3. **What is left standing is not what the words say.** "A branch wider than the bound stays" reads as if a wide
   dead net stayed whole. In both builds where anything stayed, the rule had taken the smaller branches on it and
   left a net of 0.77 and 0.81 mm, which the same rule takes when it is asked again (section 7.2). And one of the two
   cases, the builder's own, is no dead tissue at all but the cut of the built box.
