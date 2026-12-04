## 3. Order A keeps the rules, by counters of my own

Order A = the probe's defaults (`{}`): the removal with the bound 1.0 mm and no bed in its graph, the pattern's ties of
bare terminals, then the mended bed with `revive` off. Eyes: seven judging eyes that no stage had built with the probe
(6929, 6931, 6802, 6804, 6932, 6933, 6934) and one fresh eye that I grew (7122); eye 6701 once, for section 4.

### A4: nothing on no way, no blind end, no island, no bare tip. KEPT in every field built

Two counters, both mine (`code/cc_a4.py`, `code/cc_lib.py`): on the FILES (the graph of what is saved: pieces on no way,
told apart by whether their dead part hangs on the cut of the save box; nodes that are not drawn with one piece; connected
parts without a drawn piece; ends of drawn vessels without a piece that is not drawn), and on the BUILT BOX as
`field.build` leaves it (every piece, before the tables). "On a way" by blocks on a graph that I build, checked on three
built boxes by currents (0 pieces decided otherwise each time).

| field | eyes | what is saved, field proper: on no way / blind ends / islands / bare tips of drawn tips | built box, everywhere: on no way / blind ends / flagged as left standing |
|---|---|---|---|
| 3 mm at the fovea | 6929, 6931, 6802, 6933, 7122 (and 6701) | 0 / 0 / 0 / 0 of 136 to 173 | 0 / 0 / 0 |
| 3 mm about (1.2, 0.9) | 6933 | 0 / 0 / 0 / 0 of 114 | 0 / 0 / 0 |
| 4 mm about (-0.6, 0.7); about (0.8, -0.5) | 6932; 6804 | 0 / 0 / 0 / 0 of 264; of 198 | 0 / 0 / 0 |
| 6 mm at the fovea | 6933, 6934, 7122 | 0 / 0 / 0 / 0 of 475, 427, 423 | 0 / 0 / 0 |
| 2 mm about (-2.0, 1.0) and (1.0, 2.0); 2.37 mm about (-0.83, 1.31) | 6933; 6934 | 0 / 0 / 0 / 0 of 74, 35, 76 | 0 / 0 / 0 |
| 3 mm at the fovea with a halo of 1.5, 0.6, 0.3 mm and none | 6931 | 0 / 0 / 0 / 0 of 143, each | 0 / 0 / 0 |

Fifteen fields of nine eyes with the default halo, four more with another halo. In none of them does the built box hold a
single piece on no way or a single free end anywhere, also not in the halo: the last peel of the tables has nothing to
take (my own peel takes 0 pieces), and no piece is flagged as left standing, so `revive` decides nothing in them.

The limit is the one that the removal's judge names: the rule is a bound. A dead part wider than 1.0 mm stays, is
flagged, and nothing refuses the field. I met none. No field at the nerve head and none at the rim of the tissue was
built under A by me.

The counters can fail: under F the same counters find the islands and the bare tip of section 4.

### A1: the same tissue. KEPT in every pair built; the case I was asked to construct could not be constructed

My own comparison (`code/cc_same_tissue.py`): every piece whose middle lies in the box that both fields save must be in
both, with the same two ends (x, y, depth to 1 nm), the same lumen (bits), kind, bed, role and direction. (It can fail:
with a halo too small it reports thousands of pieces, below.)

| pair (order A, default halo) | eye | pieces in what both save | without partner | another lumen, label, direction |
|---|---|---|---|---|
| 3 mm at the fovea in 6 mm (concentric) | 6933 | 151,929 | 0 | 0 |
| 3 mm about (1.2, 0.9) in 6 mm (shifted) | 6933 | 163,357 | 0 | 0 |
| the two 3 mm fields, where both save | 6933 | 80,450 | 0 | 0 |
| 2.37 mm about (-0.83, 1.31) in 6 mm (odd) | 6934 | 99,727 | 0 | 0 |
| 3 mm at the fovea in 6 mm | 7122 | 142,201 | 0 | 0 |
| **c1**: 2 mm about (-2.0, 1.0) in 6 mm; its built box ends at y = 3.4, the line that kills the deepest superficial part found | 6933 | 73,878 | 0 | 0 |
| **c2**: 2 mm about (1.0, 2.0) in 6 mm; its built box ends at x = -1.4, the third deepest | 6933 | 92,112 | 0 | 0 |
| 3 mm with a halo of 1.5 mm against the default | 6931 | 127,228 | 0 | 0 |

**The search for a part that is dead only because the built box ends, near the saved edge** (`code/cc_search.py`,
`cc_search2.py`). From the list of pieces of a 6 mm field BEFORE the removal (caught by my hook), the graph is cut along
a straight line, as the edge of the built box of a smaller field would cut it, and the removal's own rule
(`wire.tree_of_blocks`: the rule itself, used to search, not to measure) is run on the cut graph. A smaller field saves
what lies more than 1.0 mm (its halo) from its edge.

| search | lines | pieces that stand in the 6 mm field and would go because of the line: deepest from the line | of the superficial bed | pieces that would be LEFT STANDING because of the line (a branch wider than 1.0 mm) |
|---|---|---|---|---|
| eye 6933, the whole half plane behind the line | 28 (0.2 mm apart, all four sides) | 0.48 mm (2,000 to 3,000 pieces, 21 to 32 mm, per line) | 0.38 mm | 0 in every line |
| eye 6934, the same | 28 | 0.43 mm | 0.32 mm | 0 in every line |
| eye 6933, a strip of 2.2 mm behind the line | 100 (0.1 mm apart) | 0.58 mm | 0.38 mm (median of the lines 0.20) | not counted in a strip |
| eye 6934, the same | 100 | 0.61 mm | 0.375 mm (median 0.20) | not counted in a strip |
| eye 7122 (fresh), the whole half plane | 28 | 0.46 mm | 0.36 mm | 0 in every line |
| eye 7122, a strip | 100 | 0.46 mm | 0.435 mm (median 0.21) | not counted in a strip |

In these three eyes a box edge kills a great many small parts (it must: every capillary that it cuts leaves a stump), but
the deepest of them ends 0.39 mm outside what the smaller field saves, the deepest of the superficial bed (the bed on
which the nerve fibre bed lands) 0.57 mm outside, and no cut made a dead branch wider than the bound. **I could not
find a field in which such a part reaches the saved edge.** The two fields whose box ends at the worst lines of eye 6933
(c1, c2) save the same tissue as the 6 mm field, piece for piece. This is a search of 384 lines in three eyes with one
rule of thumb (straight cuts through one large field); it is no proof that the case does not exist, and by the code it
can (section 5, the second sentence that the code does not bear): what I can say is that it is rare enough not to show
in three eyes, and where the search found the nearest thing to it, the rule held.

### A2: the same bytes. KEPT

Eye 6931, 3 mm at the fovea, order A: four fresh processes with `PYTHONHASHSEED` 431, 431, 777 and 471, two with my
hooks and two without: node table `25dd5c63…`, segment table `e306f725…`, layer file `5b902963…`, the same md5 in all
four (and in a fifth, hash seed 511, with `revive` ON: where nothing is flagged the switch changes no byte). The same
field with a halo of 0.3 mm (hash seeds 451, 491) and with none (452, 481): the same md5 each. Eye 7122, 6 mm, hash
seeds 456 and 503: the same md5 of all three files.

### A3: no sum for the reach holds under A; measured, the halo of 1.0 mm has 0.3 mm to spare

**As a sum.** Growth has a reach that is measured and not proven (the specification: 0.87 mm). The removal by itself
holds exactly at the halo (bound 1.0 mm + one link against halo 1.0 mm + the pad of 0.08 mm: the removal's judge; my
reading of `wire.py` agrees on the mechanism: a piece that is dead only because the box ends has the cut end in its own
branch, so it goes only within the bound of the edge). The bed is laid afterwards on a superficial bed that, anywhere in
the halo, may lack what a box edge killed, and reaches on from there by its own reach (0.84 mm by its builder's sum,
which its judge did not accept as a bound; taken over). 1.0 + 0.84 is more than the halo. And a piece that the edge
leaves on a branch wider than the bound is flagged wherever it lies, with no bound at all. So: no sum, as the stage says.

**Measured**, with my own comparison, the whole pattern under A with another halo against the default, in what is saved
(3 mm at the fovea; "farthest" is how far inside the rim of what is saved the farthest piece without partner lies;
reach = halo + farthest):

| halo | eye | pieces without partner (one way + the other) | which beds | farthest inside what is saved | in the field proper |
|---|---|---|---|---|---|
| 1.5 mm | 6931 | 0 | - | - | 0 |
| 0.6 mm | 6931 | 2 + 2, and 3 lumens (0.06 um) | deep bed | 0.008 mm (reach 0.61) | 0 |
| 0.3 mm | 6931 | 253 + 196 | deep bed, vessels between beds | 0.23 mm (reach 0.53) | 0 |
| 0.3 mm | 6802 | 746 + 618 | deep, between beds, 2 + 2 pieces of the superficial bed (0.02 mm) | 0.33 mm (reach 0.63; lumens 0.38: 0.68) | 0 |
| 0.3 mm | 6929 | 738 + 729 | deep, between beds | 0.30 mm (reach 0.60) | 0 |
| none | 6931 | 7,214 + 6,835 (72 + 69 mm) | all | deep 0.65; between beds 0.45; links of the nerve fibre bed 0.41; superficial 0.375; nerve fibre bed 0.37; intermediate 0.33 mm | 119 + 113 |
| none | 6802 | 6,042 + 5,590 | all | deep 0.46; between beds 0.47; intermediate 0.32; superficial 0.17; links 0.08; nerve fibre bed 0.03 mm | 13 + 27 |
| none | 6929 | 6,508 + 6,085 | all | deep 0.47; between beds 0.46; intermediate 0.31; nerve fibre bed 0.27; superficial 0.25; links 0.22 mm | 2 + 18 |

Everything that the edge of a built box changes lies within 0.68 mm of it in these seven comparisons of three eyes (the
deep bed and the lumens: growth's reach, as before the mends), and what the two steps of the order touch (the
superficial bed, the bed of the nerve fibre layer and its links) within 0.41 mm, also when the box ends at the edge of
what is saved. That agrees with the search (a box edge kills superficial parts up to 0.44 mm deep). The stage's sentence
"no difference with halos of 0.6 and 1.5 mm" is true of its eyes; on mine a halo of 0.6 mm moves two pieces of the deep
bed at the very rim, which is growth's reach and not the order's (the removal's judge saw the same on two of its eyes,
with the delivered bound too).
