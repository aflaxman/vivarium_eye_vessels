## 6. What a builder of the package needs under each order

Both orders need these three things, which neither stage's copy has (section 1): the mended removal has to hand on, per
piece that is left, "left standing on no way" (the mended bed's stage set it in the delivered function only); a piece of
the bed has to be recognisable by more than its label (its links and ties carry the label "between beds"); and the
removal's record needs an entry for the bed if the bed is in its graph.

**Order after (A).**

| | |
|---|---|
| the order among the steps (3.0 as the removal stage amended it) | 8 doubled vessels; 9 the removal (bound 1.0 mm), then the pattern's ties of bare terminals; 10 the bed (rule 3.6 as amended, `revive` off); 11 courses; 12 the last peel, the cut, the tables |
| what the removal is given as staying | nothing: every piece that is not drawn may go |
| what the bed is handed | the layer model and the traits; the drawn pieces with their tips; the nodes on capillaries of the superficial bed as they stand AFTER the removal and the pattern's ties (place as written, depth, whether a link may land, lean, whether their vessel was left standing); the lumens of the superficial bed and of the vessels between beds, the pattern's ties among them. With the bound 1.0 mm no piece was left standing in what is saved in any field built here (section 2): the bed can be handed "what stands on a way" and needs no list of dead pieces |
| what the bed hands back | its pieces with role, bed, kind, lumen and the name of their vessel; its record. Nothing of it is changed afterwards: the last peel took nothing in the fields counted (section 2), so names and record are those of the tables |
| the records | `wiring` of the removal (taken, left standing, the check on the smaller box), the tips (the pattern's: bare, tied, left; the bed's), `growth.nfl` |
| what the reference networks lose (against the networks of the pattern as delivered) | every field changes (round 1's bed is replaced: section 2 has the lengths). Of the superficial bed a 6 mm field loses the parts of section 2.3 (against the delivered pattern 13.6 mm, 1.1 % of that bed in what is saved, in the mean of eight eyes; a 3 mm field 5 mm, 1.3 %, against order first); the intermediate bed 0.01 mm; the deep bed nothing. The two earlier paths stay reproducible to the byte by switch (N, D: section 1) |

**Order first with the bed among what may go (G).** (F, the bed staying, does not keep rule A4: section 2.)

| | |
|---|---|
| the order among the steps | 8 doubled vessels; 9' the bed on the grown beds, its ties of bare tips included (or not: decision 4); 10' the removal with the bed in its graph, then the pattern's ties; 11 courses; 12 the last peel, the cut, the tables |
| what the removal is given as staying | nothing. Under G the flag "made by the bed" decides nothing in the removal: its graph is every piece that is not drawn and every one of them may go. The delivered line `stays = (bed == 0)` has to go, not to be widened. The flag is needed for the record only |
| what the bed is handed | the same as under A, read BEFORE the removal and before the pattern's ties: every vessel of the superficial bed that growth left, dead parts included; no flag exists; the pattern's ties are not among the lumens that the bed keeps clear of (addendum to the text, item 9) |
| what the bed hands back | its pieces; and AFTER the removal its vessel names and its record have to be made again or declared "as laid": the removal took 0.5 to 10.6 mm of the bed per built box (section 2.2) |
| the tips | decision 4 has to be taken: as built, the bed takes 23 to 59 terminals of a built box before the pattern can (section 2.2). The variant "the bed takes tips on the nerve head only" (H) was built on two fields (section 4); "the bed's tip ties after the pattern's" needs `nfl.lay` cut in two and was not built |
| the records | the same, and `wiring.bed0_in_the_graph` (pieces of the bed, how many the removal took, in what is saved); the bed's own check of ways is no statement about the end |
| what the reference networks lose | the bed is 1 to 7 % longer than under A, and 97 to 727 pieces per field that both orders hold have another lumen (the bed's vessels end at other junctions); the superficial bed is the delivered pattern's to about a millimetre per 6 mm field in the mean (section 2.3) |
| cost | no more time than A that can be told apart at the load of this machine, 10 to 25 MB less (section 2.4) |

**What a reference network of the delivered pattern loses, measured** (eye 6001, the port's reference eye and a shaping eye,
built under A and under G and held piece by piece against `combined/networks`; `code/jc_ref.sh`, `code/jc_refsum.py`):

@@run jc_refsum.py

