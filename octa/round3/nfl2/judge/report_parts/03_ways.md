## 3. Rule A4 in every field I built: vessels on no way, blind ends, islands

**Three counts beside each other, on every field.**

- **Judge B's rows** (`jm_wiring3.py`, which calls judge B's `r2wiring.py` unchanged; the round's rule): on the graph of
  vessels between junctions, a vessel that is not drawn lies on a way when it is in the biconnected block of the tie
  between "artery" and "vein", every node of a drawn artery being tied to the one, every node of a drawn vein to the
  other, and a cut end (degree 1 within 25 um of the saved edge) to both. Counted on the field proper.
- **The same rows over what is saved less a rim of 50 um** (`jm_saved_wiring.py`, the first judge's), because the first
  rebuild's fault in the 6 mm field of eye 6005 lay in the margin.
- **A count of my own** (`code/jw_own.py`, with a self-test on a network drawn by hand whose answer is known: a way, a
  dead branch, a loop that hangs on one node, a branch between two arteries, two islands, a cut end;
  `code/jw_own_selftest.py`): the same rule worked on single pieces with another library (networkx), with its own
  search for blind ends, bare tips and islands, and in two further readings that are stricter: a cut end counts as
  nothing ("strict"), and a way may not pass a node of a drawn vessel. It separates the bed, its links and its ties
  from the other beds, and the field proper from what is saved.

My first writing of that count was wrong (I drew every node of the drawn arteries together into one node, so that no way
could pass a drawn node; it found 328 pieces on no way in eye 6001 where judge B's row has none). I found it by holding the
two counts against each other, mended it, and kept the wrong reading as the named third, stricter one. Where judge B's
rows and my count differ below, the difference is one of counting pieces against vessels and of the rim, never of the
answer.

@@include work/wiring_summary.md@@

**Read.**

1. **Nothing of the bed, of its links or of its ties lies on no way in the field proper of any field, by either count**,
   and nothing of it ends blind or stands as an island: the eight 3 mm fields of the development eyes and their 4 mm and 6
   mm fields; the twelve 6 mm fields of the first judge (eyes 6001 to 6008, 6101, 6102, 6701, 6702); the disc fields of
   eyes 6001 to 6004 and of the four eyes nobody had built there (6801 to 6804); fields moved on the head, fields whose
   edge cuts the head through its centre or at its lower edge, 6 mm fields beside the head; the dense nasal field; odd
   fields; fields at and beyond the temporal edge; the four tiles of a 12 mm field.
2. **The three cases of the first judge are gone**: the disc field of eye 6003 (first rebuild: 34 vessels, 3.17 mm on no
   way): 0 by both counts; the disc field of eye 6002 (an island of 0.28 mm): 0; the 6 mm field of eye 6005 (44 pieces of
   the bed in the margin, one link in the field proper): 0 in the field proper and 0 in what is saved.
3. **Over what is saved less the rim, three fields have pieces of the bed on no way by the count, all within 80 um of
   the saved edge, and I withdraw all three as artefacts of counting on a cut graph.** The 6 mm field of eye 6701 (13
   pieces of the bed and 7 of links by mine; 0.273 mm by judge B's row over all that is saved): a loop of 37 pieces that
   hangs on one node 1.3 um from the saved edge; the vessel that feeds that node is cut at its junction and leaves no cut
   end for the rule to tie; a control field of 3 mm about (2.45, 3.35), which holds the same 535 pieces well inside, has
   0 dead pieces of the bed. The odd 3 mm field of eye 6804 (5 pieces, 50 to 77 um inside the edge): the 4 mm field of
   that eye holds the place in its field proper and has none. The south-west tile of eye 6801's 12 mm field (6 pieces
   and 4 of links, 57 to 65 um inside): the north-west tile holds the place 0.74 mm inside and has none.
4. **What is on no way in a field proper is the pattern's**: the island of the superficial bed of eye 6701 (3 mm: 9
   vessels, 0.672 mm by judge B's rows, 60 pieces, 0.606 mm by mine; 6 mm: 15 vessels, 1.535 mm, 147 pieces), which the
   PROBE without the bed holds too. The builder states it. One part of the superficial bed of eye 6101's 6 mm field that
   touches "veins only" lies 16 um inside the saved edge and has no length in the field proper; I do not count it.
5. **Over what is saved less the rim**, pieces of the deep, the intermediate and the superficial bed lie on no way in
   many fields (0.02 to 0.5 mm per field; the same without the bed): the pattern's bounded removal again, at the cut edge
   of the built box.
6. **Crossings at one depth with the bed in the pair** (judge B's row): 0 in every field.
7. **In two judging eyes the field proper is clean only because the bed carries a dead patch of the superficial bed**
   (eyes 6801 and 6803, 4 mm fields: 1.13 and 2.77 mm on no way without the bed). Section 5 has it; it is the most
   important thing this report adds to the builder's account of this rule.

**The build's own check** (`nfl._check_ways`) has 0 pieces of the bed and 0 of links and ties on no way in the BUILT box
of every one of my builds with the mended prototype (the first judge found such parts outside what is saved in 11 fields
of the first rebuild, up to 237 pieces). That check is the builder's and is weaker than its name (section 8): it ties
every node at which a vessel on a way stands to both sides. I did not count the built box with the judges' rows: the
tables hold only what is saved.
