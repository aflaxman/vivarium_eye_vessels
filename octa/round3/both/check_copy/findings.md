# The copy and the rules: a check of the probe with both mends, from outside the stage

Check `check_copy` (octa/round3/both/check_copy), 4 December 2026, 15:08 to 16:05 UTC. I did not make the probe and wrote
none of its measuring scripts; I used none of them and none of an earlier judge's. Everything below was counted with code of
my own (`check_copy/code/`), on a copy of the probe (`check_copy/proto`, the same bytes as `both/judge/proto`), on simulated
eyes only. No real picture was opened, no ROSE data used, no picture was judged. There is no composite score: every number
stands by itself. Nothing went into the package or the repository.

Hard limit kept: `nfl.py`, `assemble.py` and the mended bed's `design.md` were not opened in full or in long stretches. Of
`nfl.py` I read the list of its functions, single lines found by `grep`, and seven short stretches (72 lines in all: the
two places that read `revive`, the lines of `standing_interface` that read the flag, `left_standing`, `drawn_interface`,
`_drawn_ends`, the seven lines that count bare tips); of `assemble.py` the list of its functions, the head of `make`
(8 lines) and single lines found by `grep`. No tool and no service refused
anything.

Eyes: for my own runs the judging eyes 6929, 6930, 6931, 6932, 6933, 6934, 6802, 6804 (grown by an earlier stage, read
from its cache through links) and the fresh eye 7122 (grown by me), none of which any stage had built with the probe; for
the hold against the three stages the shaping eyes 6001 to 6004 and 6007; for order F the stage's eyes 6701, 6803, 6928.
52 builds in all. One process at a time, every compute behind one lock, but for about half a minute at 15:28 UTC, when a
queue that I stopped and started again (to put it behind the lock) left its first build running beside the last count of
the queue before it.

## In short

1. **The probe's own lines are right** (section 1): the flag by counting what `nfl.lay` appended, the two `stays` lines
   and the record, each by a test that fails if the line is wrong; and a fourth line that acts in order A and that
   ordinary fields cannot show, the flag "left standing" after the mended removal, by a test with a lowered bound.
2. **The probe is the three stages when it is switched to be** (section 2): eight builds, six fields that the stage had
   not used, bytes or every shared column.
3. **Order A keeps the rules in everything I built** (section 3). A4: nothing on no way, no blind end, no island, no bare
   tip in the field proper of 15 fields of nine eyes, and not one dead piece or free end anywhere in their built boxes.
   A1: eight pairs of fields, 0.93 million pieces, none without its partner, among them two fields whose box ends exactly
   where a search found the deepest part that a box edge kills. A2: the same bytes from five processes. A3: no sum
   holds, as the stage says; measured with halos of 1.5, 0.6, 0.3 mm and none, everything that a box edge changes lies
   within 0.68 mm of it (growth's reach, as before the mends) and what the two steps of the order touch within 0.41 mm.
   **The case nobody had constructed, I could not construct either**: in 384 cuts through the 6 mm fields of three eyes
   the deepest part that is dead only because a box ends stops 0.39 mm outside what the smaller field would save (the
   superficial bed: 0.57 mm), and no cut leaves a part standing.
4. **What rules order F out is what the findings say, and the cause is the one given** (section 4), with one thing
   sharper: the bed's pieces that end on no way were laid on no way.
5. **The text of the steps is the code for order A**, sentence by sentence, but for four places where it says less than
   the code does or otherwise (two sentences, one list, the step numbers), and six things that the code does and the text
   does not say (section 5).

**Against order A for a first data set of macular fields I found nothing.** What I found is about its edges: the rule
of the removal is a bound and nothing refuses a field in which something wider is left (the removal's judge says the
same); the reach is measured, not bounded; and a builder who works from the text alone lacks part of what the bed is
handed.

## 1. The probe's own lines

**How I found them.** Not from the stage's account: a three-way merge of my own (`git merge-file`) of the removal's
frozen copy (`dead/build/proto`) and the mended bed's copy (`nfl2/build/proto`) over the pattern as delivered
(`combined/proto`), then `diff` of that merge against the probe (`check_copy/merge/`).

| file | what the probe is | lines of its own |
|---|---|---|
| `nfl.py`, `hashing.py` | the mended bed's files, the same bytes (md5 `51768745…`, `901e304e…`) | 0 |
| `assemble.py` | exactly the clean merge of the two stages (0 lines differ) | 0 (not opened but for the lines named above) |
| 17 other `.py` files | the same bytes in all three copies | 0 |
| `grow.py` | the stages' file + 2 lines: a broken link into another stage's cache raises instead of being written through | 2 |
| `beds.py` | both stages' parameter blocks (the one merge conflict, resolved by keeping both, the removal's first) + 4 parameters: `bed0` "mended", `bed0_order` "after", `bed0_in_graph` "stays", `nfl.revive` False | 4 (+ comments) |
| `field.py` | the removal's file + `import nfl`, the flag `net.bed0_made`, the call of `nfl.lay` in two places (the same ten arguments as in the mended bed's `field.py`), two more arguments of `wire.prune_dead`, the record `grow_stats["bed0"]` | 18 |
| `wire.py` | the clean merge + the flag in `tie_bare_tips` (2 lines), the two `stays` lines with their `made0` lines, `left_on_no_way` and `bed0_made` after the mended removal (4 lines), two pass-through arguments, `_bed0_record` (26 lines) | 53 |

No line of the probe's own holds a hash, a generator, a pressure or a flow. I ran only a copy (`check_copy/proto`, md5 of
all 25 files equal to `judge/proto`), with hooks of my own laid around the probe's functions at run time
(`code/cc_probe.py`; the hooks copy what is handed over and change nothing).

**(a) `net.bed0_made` by counting what `nfl.lay` appended (order first only): RIGHT.** The test: every column of the
pieces that stood before the call must be the same bytes in the same rows afterwards, and the nodes likewise; it fails if
`nfl.lay` reorders, inserts, deletes or rewrites a piece.

| build (eye not built by the stage) | pieces before -> after | the 11 columns of the old rows, and x, y, z of the old nodes | appended, by (bed, role): |
|---|---|---|---|
| F and G, eye 6929, 3 mm | 257,634 -> 332,132 | the same bytes | 49,317 (0, 9); 25,047 (4, 11); 15 (4, 1) and 119 (4, 2) ties: 74,498 = the bed's own count of its pieces |
| G, eye 6930, 4.5 mm about the nerve head | 326,935 -> 504,278 | the same bytes | 123,821 (0, 9); 47,614 (4, 11); 2,896 (4, 1) and 3,012 (4, 2) |
| A (bed laid last), eyes 6929, 6931, 6802, 6932, 6804, 6933, 6934, 6701, 7122 and the fields below | e.g. 253,428 -> 325,747 | the same bytes in every build (`lay ok` in every record) | (0, 9) and (4, 11); ties only where a tip was left bare near the bed |

Every appended piece has at least one new node (none can double an older piece), no piece with role 9 or 11 and no
piece with the label bed 0 exists before the call. So "the appended rows" are the bed's pieces and nothing else, and the
text's list of labels (capillaries and joins bed 0 / role 9, links bed 4 / role 11, ties bed 4 / roles 1 and 2) is what
the code makes.

**(b) The two `stays` lines: RIGHT.** The test: the masks that the removal's decision (`wire._decide`) is actually handed,
against masks that I compute from the flag and the labels; and after the removal, every flag still on its own piece (the
rows that are left are found in order among the rows before, by all columns).

| build | `stays` | flagged pieces in `stays` / among what may go | after the removal |
|---|---|---|---|
| F, eye 6929, 3 mm | 74,498 = not drawn & (bed 0 or flagged) | 74,498 / 0 | 74,498 flagged, 0 taken, each flag on its piece |
| G, eye 6929, 3 mm | empty | 0 / 74,498 | 74,428 flagged, 70 taken = the record's 70 |
| G, eye 6930, nerve head | empty | 0 / 177,343 | 225 taken = the record's 225 |
| A, every build | empty; what may go = every piece that is not drawn (e.g. 232,231) | no flag, no piece with label bed 0 | - |
| D and N (no flagged piece) with `bed0_in_graph` "may_go" instead of "stays", eyes 6003 and 6002, 3 mm | - | - | the delivered pattern's and the removal stage's bytes again (section 2) |

A flag that was out of step with the rows, or the two branches of the line exchanged, fails this test (under F `stays`
would then hold pieces with the label bed 0 that are not flagged, and its size would not be the number of flagged pieces).

**(c) `wire._bed0_record`: RIGHT** (a record; nothing is decided by it). The test: from the arguments that the probe
handed to it (caught by the hook) I count again with a rule of my own (`code/cc_recount.py`: the vessels between
junctions and the graph built by me, blocks by networkx; and a second method without blocks: random conductances, one
sparse solve, a vessel is on a way when it carries a current).

| build | record: of the bed on no way after the removal (pieces, mm; in what is saved; widest) | my recount | by currents |
|---|---|---|---|
| F, eye 6929, 3 mm | 70, 0.56578 mm; 47, 0.36178 mm; 0.14935 mm | the same to 1e-9 | 0 pieces decided otherwise |
| G, eye 6929, 3 mm | taken 70 (47 in what is saved); left 0 | the same | 0 |
| F, eye 6803, 3 mm | 242, 2.0592 mm; 149 in what is saved | the same | - |
| F, eye 6701, 6 mm | 1,024, 8.6955 mm; 792 in what is saved | the same | - |
| F, eye 6928, 4 mm about (0.5, 0) | 666, 5.2201 mm; 636 in what is saved | the same | - |

**A fourth place that no hold against the stages can show, and that acts in order A: `net.left_on_no_way` after the
MENDED removal** (`wire.py`, `net.left_on_no_way = np.r_[left[keep], …]`; the mended bed's stage set the flag in the
delivered function only). With the bound 1.0 mm the flag is False for every piece of every field I built under order A,
so a fault in that line would be invisible there. Tested with a low bound (section 5, the test of `revive`): of 229,811
pieces that the removal left, the 1,839 that it flagged are exactly the 1,839 that lie on no way by my own count. RIGHT.

**Two things about the rule itself that I met while testing** (not faults of the probe; the delivered removal has them):

- *A way may pass through a place on a drawn vessel.* My first version of the second method (every arterial place at one
  pressure, every venous place at another) decided 873 pieces of the built box of one 3 mm field otherwise (of 303,000):
  a part that joins two places of ONE kind counts as "on a way" by the rule of blocks as soon as one of those places also
  carries a live vessel. With the places as unknowns of the solve the two methods agree to the piece. The docstring's "a
  branch joined at places of arteries only [is dead]" holds only when none of those places carries anything else. Rule A4
  as the pattern keeps it is this rule, not "carries blood between an artery and a vein at given pressures".
- The width of a branch is the DIAGONAL of the box of the piece's own block with all that hangs on it, in the plane of the
  nodes as built (before the tables give the vessels their courses), and a branch goes when it is `<=` the bound.

## 2. The probe is the two stages when it is switched to be

Eight builds with my own driver (`code/cc_build.py`), each a fresh process with a hash seed of its own (411 to 418), on
fields that the stage did not use; compared by my own code (`code/cc_same_files.py`: md5 of the three data files, then
every column of both tables value by value with its dtype, NaN equal to NaN, and every array of the layer file).

| settings of the probe | field | held against | nodes | segments | layers |
|---|---|---|---|---|---|
| D `{"bed0": "before", "dead_wide": "leave"}` | eye 6003, 3 mm at the fovea | `combined/networks/eye6003_3mm_fovea` | the same bytes | 138,471 rows, the 10 columns that both have equal (the probe has `mended` more: 0 in every row) | the same bytes |
| D | eye 6007, 3 mm | `combined/networks/eye6007_3mm_fovea` | the same bytes | 134,128 rows, 10 columns equal | the same bytes |
| N `{"bed0": "none"}` | eye 6002, 3 mm | `dead/build/networks/eye6002_3mm_fovea` | the same bytes | the same bytes (127,655 rows, 11 columns) | the same bytes |
| N | eye 6001, 6 mm | `dead/build/networks/eye6001_6mm_fovea` | the same bytes | the same bytes (404,912 rows) | the same bytes |
| M `{"bed0": "mended", "bed0_order": "after", "dead_wide": "leave", "nfl": {"revive": true}}` | eye 6004, 3 mm | `nfl2/build/networks/eye6004_3mm_fovea` | the same bytes | 137,783 rows, 10 columns equal | the same bytes |
| M | eye 6001, 4.5 mm about the nerve head | `nfl2/build/networks/eye6001_4p5mm_disc` | the same bytes | 312,880 rows, 10 columns equal | the same bytes |
| D with `bed0_in_graph` "may_go" | eye 6003, 3 mm | the same as row 1 | the same bytes | 10 columns equal | the same bytes |
| N with `bed0_in_graph` "may_go" | eye 6002, 3 mm | the same as row 3 | the same bytes | the same bytes | the same bytes |

With the stage's nine fields: fifteen fields, three paths, nothing differs. What this does NOT show: anything about
the paths that only the probe has (order A with the mended removal AND the mended bed; order first). Those have nothing
to be held against; sections 1, 3 and 4 are about them.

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

## 4. What rules order F out

Three builds under F (`{"bed0_order": "first"}`) with my hooks, counted with my own counters (`code/cc_a4.py` on the
saved files; `code/cc_cause.py` on the list of pieces before the removal and at the end of `field.build`), not with the
earlier judges' rows.

| eye, field | the findings say | my count on what is saved, field proper |
|---|---|---|
| 6803, 3 mm at the fovea | an island of the bed, 0.226 mm | ONE island: 24 pieces, 0.2261 mm, about (0.638, 1.377) mm, all with the label bed 0 / role 9; no blind end, no bare tip |
| 6928, 4 mm about (0.5, 0) | four islands, 1.011 mm | FOUR islands: 0.3122 + 0.2830 + 0.2610 + 0.1550 = 1.0112 mm (105 pieces), about (1.315, 1.919), (0.464, -1.954), (0.178, -1.917), (0.052, -1.717) mm, all bed 0 / role 9 |
| 6701, 6 mm at the fovea | a drawn venule of 10.9 um ends bare at about (0.079, -1.233) mm | ONE bare tip of 398 drawn tips: a vein, lumen 10.88 um, at (0.0793, -1.2326) mm; no island in the field proper |

**They are what the findings say.** (Eye 6702 was not built by me.)

**The cause is the one given, and it can be said more sharply.** At the end of `field.build` the three built boxes hold
242 / 666 / 1,024 pieces on no way (2.06 / 5.22 / 8.70 mm) in 6 / 14 / 20 connected parts, and

- every one of these pieces was made by the bed (the flag), none by another bed;
- every part was on no way ALREADY BEFORE the removal, in the graph with everything in it: the bed, laid first, hangs
  pieces on parts of the superficial bed that lie on no way even with the bed's pieces counted; it did not become dead
  by the removal;
- every part touched, before the removal, capillaries that are not the bed's (role 3) and that the removal then took
  (28 / 82 / 113 pieces in all); the parts that end as islands touched nothing else;
- a peel of free ends of my own (a piece on a node that is not drawn and carries nothing else goes, again and again)
  takes 218 / 561 / 901 of the pieces in 54 / 36 / 54 rounds and leaves exactly what the files hold as islands:
  24 pieces, 0.2261 mm (eye 6803); 105 pieces, 1.0112 mm (eye 6928); in eye 6701 123 pieces, all outside the field proper;
- the tip of eye 6701: before the removal its only piece that is not drawn is a tie made by the bed (role 2, label
  "between beds"), already on no way; the part it belongs to (109 pieces, 0.91 mm: 53 of the bed's capillaries, 40
  links, 16 pieces of ties) touches no other drawn node, and its 10 neighbours were taken by the removal. The tie stays
  (F), so the tip counts as tied when the pattern ties bare tips; my peel then takes the part whole, tie and all, and the
  tip is bare in the file. Under order A the same tip (3 mm field of the eye) carries one tie of the pattern (role 2,
  label superficial bed), and nothing in that field lies on no way.

**Under G on the same three fields** (built by me as well) the removal takes exactly the pieces of the bed that F leaves
on no way (242, 666 and 1,024, the same lengths to the last digit), and my counters find nothing: no piece on no way, no
blind end, no island, no bare tip in the field proper (0 of 150, 221 and 398 drawn tips; the tip of eye 6701 is bare when
the pattern ties tips, and is tied), and no dead piece or free end anywhere in the built box. On an eye of my own (6929,
3 mm) G takes the 70 pieces that F leaves; at the nerve head of eye 6930 it takes 225. Under F on eye 6929 the 47 dead pieces in what is saved
happen to have free ends, the peel takes them all, and the file is clean: F breaks the rule only where a dead part of
the bed holds a loop or hangs on a drawn tip, which is why it shows in four eyes of eleven and not in all.

## 5. The text is the code, for order A

`spec_steps_probe.md` against `field.py` (from `net.finish()` to the `return`), `wire.py` (read in full), `beds.py`
(`Net.finish`, the parameter blocks), and for the bed what its call is handed and hands back (from the call, from short
searches of single lines, and from running it under my hooks). I did not open `nfl.py` or `assemble.py` beyond single
lines found by `grep`.

**Sentences that the code bears** (each tested or read):

| sentence of the text | how checked | result |
|---|---|---|
| "a piece of the bed is every piece that `nfl.lay` made: capillaries and joins (bed 0, role 9), links (bed 4, role 11), ties (bed 4, role 1 or 2)" | what the call appends, by label, 3 mm, 4 mm, 6 mm fields and a nerve head | borne |
| step 8, `net.finish`: of two vessels between the same two nodes the first stays; a vessel from a node to itself goes; nothing of the bed exists yet | read (`beds.py`); hook: no piece with role 9 or 11 or label bed 0 before the removal | borne |
| the removal: the rule of the tree of blocks with the bound 1.0 mm; a wider dead branch is left standing and flagged per piece | read; the flag tested with a low bound (the test below the tables) | borne |
| order after, 9: "its graph is every piece that is not drawn … every piece may go; `stays` is empty" | the masks handed to the decision, every build under A | borne |
| "then the ties of bare terminals, on what the removal left"; "then the bed" | the order of the three calls, caught by the hooks: removal, ties, bed, in every build under A | borne |
| the ties: a bare tip gets one vessel to the nearest node on which a piece still stands, superficial bed within 0.08 mm, else intermediate, else deep, else it stays bare | read (`wire.tie_bare_tips`) | borne |
| "the bed's ties of bare tips take the tips that the pattern's ties left bare" | the pattern's count of tips left bare against the bed's count of bare tips: equal in 14 of 19 builds under A (e.g. 3 = 3); in the 5 whose built box reaches the nerve head the bed counts fewer (4 to 16 where the pattern left 14 to 26): the line that counts leaves out the tips in `roots_used` (by its name the tips that the bed's ties on the nerve head already used; I did not read further). Eye 6804 at 4 mm, counted from the list: all 23 tips that the pattern left bare are ends of drawn pieces, none lies in what is saved (the nearest 0.48 mm outside), 10 lie in the pad beyond the built box | borne; the text does not say that the bed's ties on the head come first |
| "it changes no piece of another bed" | every older row and node the same bytes after the call, every build | borne |
| 10: "with `revive` False no link lands on a node of a vessel that is flagged, and no flagged piece is handed to the ears" | the two lines that read the switch (found by `grep`), and the test below the tables | borne |
| "with the bound 1.0 mm a flagged piece … was not seen"; "the switch decides something only where a dead branch is wider than 1.0 mm" | 0 flagged pieces in the whole built box of every field under A that I built; eye 6931 at 3 mm built with `revive` on: the same bytes as with it off | borne |
| 11: "the last peel finds nothing to take" | COUNTED: no node that is not drawn carries exactly one piece anywhere in the built box at the end of `field.build`, every build under A; my own peel takes 0 pieces | borne, and stronger than the text says |
| the tables: "what hangs on one node that is not of a drawn vessel goes … then the cut to what is saved" | the lines of the peel found by `grep` (`loose = (degree == 1) & ~of_tree`); the order, by the files: in two saved networks every node that is not drawn and has one piece (564; 1,344) lies within 0.009 mm of the cut of the save box, so the cut is made after the peel | borne |
| "every draw is a hash; the probe adds none; no pressure and no flow is read" | the probe's own lines, all read | borne |


**The test of `revive` and of the flag** (`code/cc_revive.py`; eye 6929, 3 mm, order A with the bound of the removal
lowered to 0.2 mm, so that dead parts are left standing; the bed with `revive` off and on). With the bound 1.0 mm no
piece is flagged in any field, so neither the sentence nor the probe's own line that sets `net.left_on_no_way` after the
mended removal can be seen at work there.

| | flagged by the removal | on no way by my own count, on the graph that the removal left | flagged and on a way / on no way and not flagged | link pieces of the bed that land on a node of a flagged piece | flagged pieces handed to the ears (the bed's record) |
|---|---|---|---|---|---|
| `revive` off | 1,839 pieces, 18.596 mm (= the removal's record) | 1,839 | 0 / 0 | 0 of 24,322 | 0 |
| `revive` on | 1,839 | 1,839 | 0 / 0 | 27 of 24,415 | 1,839, of which 314 (3.2 mm) brought onto an ear |

The flag is on exactly the pieces that lie on no way (the probe's line is right), with `revive` off the bed touches none
of them, and the test can fail: with `revive` on it does.

**Sentences that the code does not bear, or bears only in part:**

1. "The two flags that the probe carries per piece are kept in step with every change of the list of pieces." Not so
   under order A for `bed0_made` (the stage's own addendum says it: 253,428 flags for 325,747 pieces on eye 6929). And
   a third per-piece array, the removal's `net.mended`, is never extended either; the tables pad it with 0 and so rely
   on "what is appended comes last".
2. "Order after: a part that is dead only because the built box ends lies within the bound (1.0 mm) of the edge of the
   built box and goes; in a larger field it stands." True for the parts that go. The code has a second case that the text
   does not name: a piece that is dead only because the box ends and whose branch is WIDER than the bound is left
   standing and FLAGGED, wherever it lies, also inside what is saved, and with `revive` off the bed does not land on it
   while in a larger field it would. That reach has no bound in the text or in the code. Measured: none of 84 lines cut through
   the 6 mm fields of three eyes left such a part (section 3).
3. "What a builder of the package needs, order after: … the request to the bed carries that flag, the nodes of the
   superficial bed as written, the lumens …, the drawn pieces with their tips, and which tips are bare after the
   pattern's ties." The call hands the bed more and other things: the WHOLE list of pieces and nodes (all beds, the
   ties), the eye and its key, every parameter, the built box AND the save box, the number of drawn nodes, which drawn
   nodes are tips, and the superficial bed's node table as growth made it (`bed_nodes["svp"]`, with the lean of its
   nodes; growth's table, not what the removal left). Which tips are bare is not handed over; the bed works it out from
   the pieces. And the bed hands back more than "pieces with role, bed and kind": new nodes with depth and `warp`, eleven
   columns per piece (`unit`, `before`, `after`, `side`, `strand` among them), a higher `net.strands`, the flag
   `left_on_no_way` made longer, and its record.
4. The step numbers 8, 9, 10 are the removal stage's; specification version 3 numbers the same steps otherwise (the
   addendum says so). A builder should go by the names.

**What the code does under order A and the text does not say** (a builder who wants the probe's bytes needs each):

1. *The names of vessels.* The tables name an unnamed piece `net.strands` + its row in the list of the built box.
   `nfl.lay` raises `net.strands` by the number of its own vessels (36,052 -> 43,458 on eye 6929), so under order A the
   column `link` of every unnamed piece of the OTHER beds moves with the number of vessels the bed made anywhere in the
   built box. The column is no property of the tissue: with a halo of 1.5 mm the node table of eye 6931 has the same
   bytes and the segment table another md5, with every piece, lumen and label the same. Reference networks compared by
   bytes must be built with the same halo, and a comparison of tissue must leave `link` out.
2. *The removal runs its decision twice in every build*: once on the built box, once on a box 0.3 mm smaller
   (`prune_check_shrink`), for a record (`what_is_saved_decided_otherwise_with_a_box_smaller_by_mm`, 0 pieces in every
   build of mine with the default halo). It costs a second tree of blocks.
3. *The record of the removal* says `reach_mm` 0.5 while the bound that decides is `wide_reach_mm` 1.0 (0.5 only sorts
   what is taken into "as the prototype takes them" and "on a wider branch"); under A it carries
   `bed0_in_the_graph: {"pieces_of_the_mended_bed": 0}`; the description gets `growth.bed0` (bed, order, revive).
4. *What a branch is*: the block of a piece with all that hangs on it, its width the diagonal of its box in the plane of
   the nodes as built, `<=` the bound; a way may pass through a place on a drawn vessel (section 1). The text sends the
   reader to the removal stage's text for the rule; the removal's judge found one sentence of that text not to be the
   code (a strand with a free end widens the branch it hangs on).
5. *The ties of bare terminals*: "a piece still stands" is read once, before any tie is made (a node that carries only a
   tie made in the same pass is no target; two tips may take the same node); of equal distances (rounded to 1e-9 mm) the
   smaller x, then y; the tie runs from an arterial tip to the bed and from the bed to a venous tip; labels: superficial
   bed -> role 1 or 2 with the label of the superficial bed, intermediate and deep -> role 6 or 7 with the label "between
   beds"; lumen = half the capillary lumen times `a1` or `v1`; no name, no unit; the intermediate bed is looked up under
   the name `icp2`; the drawn role is written as the number 0 in this function, not passed. The tips are the drawn nodes
   without a child in the plan, in the whole built box.
6. *The bed is never passed through `net.finish`*: nothing takes a doubled vessel out among the bed's pieces. In every
   build each appended piece has at least one new node, so none doubles an older piece.

## 6. Faults, the most serious first (none of class A against order A)

| class | fault | evidence | remedy |
|---|---|---|---|
| B | Under order A nothing bounds, and nothing refuses, a part that a box edge (or the tissue) leaves standing: a piece on no way on a branch wider than 1.0 mm stays, is flagged, and with `revive` off the bed does not land on it; a larger field in which it lies on a way lands on it. Then the two fields differ, and the smaller holds vessels on no way, without any message. | The code (`wire._decide`, the two lines of `nfl.py` that read `revive`); the test with a lowered bound shows the mechanism at work (1,839 flagged pieces; 27 links of the bed and 314 pieces on ears differ between `revive` on and off). NOT MET at the bound 1.0 mm: 0 flagged pieces in 20 built boxes, 0 pieces left by a cut in 84 lines of three eyes. | In the port: the removal returns "left standing" per piece (the stage says so too) AND a field whose record holds a flagged piece within the bed's reach of what is saved is refused or marked; a test on a graph drawn by hand in which a cut leaves a wide branch. |
| B | The reach under order A is measured, not bounded, and the measure is of three eyes. | Section 3, A3: no sum; farthest change 0.68 mm from the edge (halo 0.3 mm, eye 6802, a lumen of the deep bed); 0.41 mm for the superficial bed, the nerve fibre bed and its links (no halo, eye 6931). | State it as measured, with the halo of 1.0 mm holding by about 0.3 mm on these eyes; keep the test "the same field with a halo of 1.5 mm" in the port's checks. |
| B | A builder who works from the text of the steps alone cannot reproduce the probe: the list of what the bed is handed and hands back says less than the call does, and the second case of "dead only because the box ends" (left standing and flagged) is not in it. | Section 5, sentences 2 and 3. | Amend the text by section 5 before it is handed to a builder. |
| C | The column `link` (the name of a vessel) of every unnamed piece depends on how many vessels the bed made in the whole built box, so it changes with the halo while the tissue does not. | Eye 6931, halo 1.5 mm against 1.0 mm: node table the same bytes, every piece, lumen and label the same, segment table another md5. | Reference networks are compared by bytes only when built with the same halo; a comparison of tissue leaves `link` out; say so in the note for the port. |
| C | Two per-piece arrays are not kept in step under order A (`bed0_made`; the removal's `mended`); the tables rely on "appended comes last". | Eye 6929: 253,428 flags for 325,747 pieces; `assemble.py`, one line found by `grep` (`mended[: len(given)] = given`). | In the port: extend both where pieces are appended, or drop `bed0_made` under order A. |
| C | The record of the removal says `reach_mm` 0.5 while 1.0 mm decides. | Every record of my builds. (The removal's judge names it too.) | Record the bound that decides. |
| C | "On a way" in the rule's sense lets a way pass through a place on a drawn vessel: a part between two places of one kind counts as on a way when one of them also carries a live vessel. | 873 pieces of the built box of one 3 mm field (eye 6929, of 303,000) carry no current when every arterial place is at one pressure and every venous place at another, and all lie on a way by the rule. | None for the mend. For the plan of the blood solve and for whoever reads rule A4 as "carries blood". |
| C | With a halo of 0.6 mm (not the default) two pieces of the deep bed at the very rim of what is saved differ on eye 6931, where the stage found "none" on its eyes. | Section 3, A3. Growth's reach; the removal's judge saw the same with the delivered bound. | None at the default halo. The sentence "no difference with a halo of 0.6 mm" should name its eyes. |

## 7. Not checked

- No field at the nerve head under order A (one under G, eye 6930: nothing on no way, 21 bare tips of 187, the known fault
  of the head), none at the rim of the tissue, no 12 mm field.
- The case "a part dead only because the box ends, at the saved edge": searched with straight cuts through three eyes (384
  lines), not found; no proof that it does not exist. The search cuts at the line itself; a real field is grown 0.08 mm
  beyond its box (the pad that the removal's judge names), so the two fields built at the worst lines are the test, not
  the search.
- Order G beyond five fields (eyes 6929 and 6803 at 3 mm, 6928 at 4 mm, 6701 at 6 mm, eye 6930 at the nerve head); eye 6702
  under F; rule A1 under F or G.
- The numbers of the stage about what the orders cost (lengths taken, holes, blood): the other checker's task. By-product
  only: on eye 6929 at 3 mm the removal takes 6.67 mm out of what is saved under A and 3.00 mm under F (its own record).
- Rule A5 (cost): my builds ran with hooks that copy the list of pieces, at a load of 4.5 to 7; a 3 mm field took 15 to
  37 s and 440 to 560 MB with hooks (400 MB without), a 6 mm field 33 to 68 s and 785 to 824 MB with hooks. No statement.
- The inside of `nfl.lay` beyond what its call is handed, what it appends, and the lines named above; `assemble.tables`
  beyond the lines of the peel. The ties of bare terminals by reading only, no count of my own.
- The findings of the removal's judge: read (sections 0 and 3) when they appeared at about 15:32; they are about the
  removal without the bed and change nothing above. Its halo runs and its sum for the removal agree with mine.
- The other checker's folder (`check_numbers/`): not read, as told.

## 8. Files

- `check_copy/findings.md` (this), `check_copy/log.md` (every hypothesis, what was run, what came out, by the clock).
- `check_copy/code/`: `cc_build.py`, `cc_probe.py` (builds; the second with hooks), `cc_lib.py` (my counters: blocks and
  currents), `cc_a4.py`, `cc_same_tissue.py`, `cc_same_files.py`, `cc_recount.py`, `cc_cause.py`, `cc_revive.py`,
  `cc_peelcut.py`, `cc_tips.py`, `cc_search.py`, `cc_search2.py`, `cc_sum.py`; the queues `q_*.sh` with `qlib.sh`; `run1.sh`
  and `py.sh` (one process at a time, my copy of the probe).
- `check_copy/rec/`: every row (`a4_*.json`, `same_*.json`, `recount_*.json`, `cause_*.json`, `revive_6929_3.json`,
  `search*_A_*_6.jsonl`), `check_copy/nets/*.cc.json` (the record of every build with the tests of section 1),
  `check_copy/merge/` (the three-way merge), `check_copy/parts/` (the sections of this file).
- No network is kept. The folder holds 13 MB (11 MB of it the grown eye 7122).

## Appendix: the rows as my scripts print them (`code/cc_sum.py`)

```
A4 (my counters). saved = the files; built = the built box as field.build leaves it. fp = field proper.
| build | eye | field | saved fp: on no way (not on the cut / on the cut) | blind ends fp | islands fp (mm) | bare tips fp / tips | saved, off the cut: on no way, blind | built: on no way (in what is saved; in fp) | built: blind ends, box / fp | flagged left (box / saved) | second method |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A_6802_3 | 6802 | 3 mm at (0.00, 0.00) | 0 (0 / 0) | 0 | 0 (0.0000) | 0 / 141 | 0, 0 | 0 (0; 0) | 0 / 0 | 0 / 0 | - |
| A_6804_m4 | 6804 | 4 mm at (0.80, -0.50) | 0 (0 / 0) | 0 | 0 (0.0000) | 0 / 198 | 0, 0 | 0 (0; 0) | 0 / 0 | 0 / 0 | - |
| A_6931_3 | 6931 | 3 mm at (0.00, 0.00) | 0 (0 / 0) | 0 | 0 (0.0000) | 0 / 143 | 0, 0 | 0 (0; 0) | 0 / 0 | 0 / 0 | 0 otherwise |
| A_6931_3_h00 | 6931 | 3 mm at (0.00, 0.00) | 0 (0 / 0) | 0 | 0 (0.0000) | 0 / 143 | 0, 0 | 0 (0; 0) | 0 / 0 | 0 / 0 | - |
| A_6931_3_h03 | 6931 | 3 mm at (0.00, 0.00) | 0 (0 / 0) | 0 | 0 (0.0000) | 0 / 143 | 0, 0 | 0 (0; 0) | 0 / 0 | 0 / 0 | - |
| A_6931_3_h06 | 6931 | 3 mm at (0.00, 0.00) | 0 (0 / 0) | 0 | 0 (0.0000) | 0 / 143 | 0, 0 | 0 (0; 0) | 0 / 0 | 0 / 0 | - |
| A_6931_3_h15 | 6931 | 3 mm at (0.00, 0.00) | 0 (0 / 0) | 0 | 0 (0.0000) | 0 / 143 | 0, 0 | 0 (0; 0) | 0 / 0 | 0 / 0 | - |
| A_6932_m4 | 6932 | 4 mm at (-0.60, 0.70) | 0 (0 / 0) | 0 | 0 (0.0000) | 0 / 264 | 0, 0 | 0 (0; 0) | 0 / 0 | 0 / 0 | - |
| A_6933_3 | 6933 | 3 mm at (0.00, 0.00) | 0 (0 / 0) | 0 | 0 (0.0000) | 0 / 173 | 0, 0 | 0 (0; 0) | 0 / 0 | 0 / 0 | - |
| A_6933_6 | 6933 | 6 mm at (0.00, 0.00) | 0 (0 / 0) | 0 | 0 (0.0000) | 0 / 475 | 0, 0 | 0 (0; 0) | 0 / 0 | 0 / 0 | - |
| A_6933_s3 | 6933 | 3 mm at (1.20, 0.90) | 0 (0 / 0) | 0 | 0 (0.0000) | 0 / 114 | 0, 0 | 0 (0; 0) | 0 / 0 | 0 / 0 | - |
| A_6934_6 | 6934 | 6 mm at (0.00, 0.00) | 0 (0 / 0) | 0 | 0 (0.0000) | 0 / 427 | 0, 0 | 0 (0; 0) | 0 / 0 | 0 / 0 | - |
| A_6934_odd | 6934 | 2.37 mm at (-0.83, 1.31) | 0 (0 / 0) | 0 | 0 (0.0000) | 0 / 76 | 0, 0 | 0 (0; 0) | 0 / 0 | 0 / 0 | - |
| A_7122_3 | 7122 | 3 mm at (0.00, 0.00) | 0 (0 / 0) | 0 | 0 (0.0000) | 0 / 159 | 0, 0 | 0 (0; 0) | 0 / 0 | 0 / 0 | - |
| A_7122_6 | 7122 | 6 mm at (0.00, 0.00) | 0 (0 / 0) | 0 | 0 (0.0000) | 0 / 423 | 0, 0 | 0 (0; 0) | 0 / 0 | 0 / 0 | - |
| G_6701_6 | 6701 | 6 mm at (0.00, 0.00) | 0 (0 / 0) | 0 | 0 (0.0000) | 0 / 398 | 0, 0 | 0 (0; 0) | 0 / 0 | 0 / 0 | - |
| G_6803_3 | 6803 | 3 mm at (0.00, 0.00) | 0 (0 / 0) | 0 | 0 (0.0000) | 0 / 150 | 0, 0 | 0 (0; 0) | 0 / 0 | 0 / 0 | - |
| G_6928_m4 | 6928 | 4 mm at (0.50, 0.00) | 0 (0 / 0) | 0 | 0 (0.0000) | 0 / 221 | 0, 0 | 0 (0; 0) | 0 / 0 | 0 / 0 | - |
| c1_6933 | 6933 | 2 mm at (-2.00, 1.00) | 0 (0 / 0) | 0 | 0 (0.0000) | 0 / 74 | 0, 0 | 0 (0; 0) | 0 / 0 | 0 / 0 | - |
| c2_6933 | 6933 | 2 mm at (1.00, 2.00) | 0 (0 / 0) | 0 | 0 (0.0000) | 0 / 35 | 0, 0 | 0 (0; 0) | 0 / 0 | 0 / 0 | - |
| p1_A_6929_3 | 6929 | 3 mm at (0.00, 0.00) | 0 (0 / 0) | 0 | 0 (0.0000) | 0 / 144 | 0, 0 | 0 (0; 0) | - / 0 | 0 / 0 | 0 otherwise |
| p1_F_6929_3 | 6929 | 3 mm at (0.00, 0.00) | 0 (0 / 0) | 0 | 0 (0.0000) | 0 / 144 | 0, 0 | 70 (47; 47) | - / 3 | 0 / 0 | 873 otherwise |
| p1_G_6929_3 | 6929 | 3 mm at (0.00, 0.00) | 0 (0 / 0) | 0 | 0 (0.0000) | 0 / 144 | 0, 0 | 0 (0; 0) | - / 0 | 0 / 0 | 873 otherwise |
| p1_G_6930_disc | 6930 | 4.5 mm at (4.94, 0.26) | 0 (0 / 0) | 0 | 0 (0.0000) | 21 / 187 | 0, 0 | 0 (0; 0) | 0 / 0 | 0 / 0 | - |
| p4_A_6701_3 | 6701 | 3 mm at (0.00, 0.00) | 0 (0 / 0) | 0 | 0 (0.0000) | 0 / 136 | 0, 0 | 0 (0; 0) | 0 / 0 | 0 / 0 | - |
| p4_F_6701_6 | 6701 | 6 mm at (0.00, 0.00) | 0 (0 / 0) | 0 | 0 (0.0000) | 1 / 398 | 0, 0 | 1024 (792; 781) | - / 49 | 0 / 0 | - |
| p4_F_6803_3 | 6803 | 3 mm at (0.00, 0.00) | 24 (24 / 0) | 0 | 1 (0.2261) | 0 / 150 | 24, 0 | 242 (149; 149) | - / 8 | 0 / 0 | - |
| p4_F_6928_m4 | 6928 | 4 mm at (0.50, 0.00) | 105 (105 / 0) | 0 | 4 (1.0112) | 0 / 221 | 105, 0 | 666 (636; 587) | 43 / 37 | 0 / 0 | - |

A1 / A3 (my comparison): pieces in the box that both save; only in one / only in two (farthest from the rim, mm); another lumen, label, direction
A_6931_3 vs A_6931_3_h00 (halos [1.0, 0.0]): [127228, 126849] in both 120014; only 7214 (0.5971) / 6835 (0.6473); lumen 1388 (3.79 um), label 54, direction 937, unit 0; field proper {'only_in_one': 119, 'only_in_two': 113}; NOT THE SAME
A_6931_3 vs A_6931_3_h03 (halos [1.0, 0.3]): [127228, 127171] in both 126975; only 253 (0.1842) / 196 (0.2276); lumen 109 (2.3 um), label 2, direction 31, unit 0; field proper {'only_in_one': 0, 'only_in_two': 0}; NOT THE SAME
A_6931_3 vs A_6931_3_h06 (halos [1.0, 0.6]): [127228, 127228] in both 127226; only 2 (0.008) / 2 (0.0076); lumen 3 (0.0558 um), label 0, direction 0, unit 0; field proper {'only_in_one': 0, 'only_in_two': 0}; NOT THE SAME
A_6931_3 vs A_6931_3_h15 (halos [1.0, 1.5]): [127228, 127228] in both 127228; only 0 (None) / 0 (None); lumen 0 (0 um), label 0, direction 0, unit 0; field proper {'only_in_one': 0, 'only_in_two': 0}; THE SAME
A_6933_3 vs A_6933_6 (halos [1.0, 1.0]): [151929, 151929] in both 151929; only 0 (None) / 0 (None); lumen 0 (0 um), label 0, direction 0, unit 0; field proper {'only_in_one': 0, 'only_in_two': 0}; THE SAME
A_6933_3 vs A_6933_s3 (halos [1.0, 1.0]): [80450, 80450] in both 80450; only 0 (None) / 0 (None); lumen 0 (0 um), label 0, direction 0, unit 0; field proper {'only_in_one': 0, 'only_in_two': 0}; THE SAME
A_6933_s3 vs A_6933_6 (halos [1.0, 1.0]): [163357, 163357] in both 163357; only 0 (None) / 0 (None); lumen 0 (0 um), label 0, direction 0, unit 0; field proper {'only_in_one': 0, 'only_in_two': 0}; THE SAME
A_6934_odd vs A_6934_6 (halos [1.0, 1.0]): [99727, 99727] in both 99727; only 0 (None) / 0 (None); lumen 0 (0 um), label 0, direction 0, unit 0; field proper {'only_in_one': 0, 'only_in_two': 0}; THE SAME
A_7122_3 vs A_7122_6 (halos [1.0, 1.0]): [142201, 142201] in both 142201; only 0 (None) / 0 (None); lumen 0 (0 um), label 0, direction 0, unit 0; field proper {'only_in_one': 0, 'only_in_two': 0}; THE SAME
R_6802_3 vs R_6802_3_h00 (halos [1.0, 0.0]): [136889, 136437] in both 130847; only 6042 (0.4468) / 5590 (0.4685); lumen 1248 (2.71 um), label 24, direction 793, unit 0; field proper {'only_in_one': 13, 'only_in_two': 27}; NOT THE SAME
R_6802_3 vs R_6802_3_h03 (halos [1.0, 0.3]): [136889, 136761] in both 136143; only 746 (0.3323) / 618 (0.3056); lumen 226 (2.43 um), label 0, direction 52, unit 0; field proper {'only_in_one': 0, 'only_in_two': 0}; NOT THE SAME
R_6929_3 vs R_6929_3_h00 (halos [1.0, 0.0]): [144283, 143860] in both 137775; only 6508 (0.4668) / 6085 (0.467); lumen 1370 (4.1 um), label 60, direction 937, unit 0; field proper {'only_in_one': 2, 'only_in_two': 18}; NOT THE SAME
R_6929_3 vs R_6929_3_h03 (halos [1.0, 0.3]): [144283, 144274] in both 143545; only 738 (0.3029) / 729 (0.2904); lumen 308 (3.21 um), label 6, direction 65, unit 0; field proper {'only_in_one': 0, 'only_in_two': 0}; NOT THE SAME
R_6931_3 vs R_6931_3_h00 (halos [1.0, 0.0]): [127228, 126849] in both 120014; only 7214 (0.5971) / 6835 (0.6473); lumen 1388 (3.79 um), label 54, direction 937, unit 0; field proper {'only_in_one': 119, 'only_in_two': 113}; NOT THE SAME
R_6931_3 vs R_6931_3_h03 (halos [1.0, 0.3]): [127228, 127171] in both 126975; only 253 (0.1842) / 196 (0.2276); lumen 109 (2.3 um), label 2, direction 31, unit 0; field proper {'only_in_one': 0, 'only_in_two': 0}; NOT THE SAME
c1_6933 vs A_6933_6 (halos [1.0, 1.0]): [73878, 73878] in both 73878; only 0 (None) / 0 (None); lumen 0 (0 um), label 0, direction 0, unit 0; field proper {'only_in_one': 0, 'only_in_two': 0}; THE SAME
c2_6933 vs A_6933_6 (halos [1.0, 1.0]): [92112, 92112] in both 92112; only 0 (None) / 0 (None); lumen 0 (0 um), label 0, direction 0, unit 0; field proper {'only_in_one': 0, 'only_in_two': 0}; THE SAME

builds (my drivers): name, eye, halo, hash seed, s, MB, md5 nodes/segments/layers
A_6802_3 6802 1.0 434 14.67 453.1 98c177f3 80d323cd 36254721 | removal left standing flagged: 0 | lay ok: True
A_6804_m4 6804 1.0 436 29.58 610.6 dcc65406 3d99b4f9 bf70183f | removal left standing flagged: 0 | lay ok: True
A_6931_3 6931 1.0 431 21.23 442.5 25dd5c63 e306f725 5b902963 | removal left standing flagged: 0 | lay ok: True
A_6931_3_h00 6931 0.0 452 11.4 311.3 f4efc137 4049438f 434efa2e | removal left standing flagged: 0 | lay ok: True
A_6931_3_h03 6931 0.3 451 12.45 347.6 8fdecf38 b985ec91 9224a8e6 | removal left standing flagged: 0 | lay ok: True
A_6931_3_h06 6931 0.6 432 19.05 387.7 841eecfb ce2fd020 0995b83c | removal left standing flagged: 0 | lay ok: True
A_6931_3_h15 6931 1.5 433 35.94 524.7 25dd5c63 13c6e404 8281756c | removal left standing flagged: 0 | lay ok: True
A_6931_3_revive_on 6931 1.0 511 25.49 402.4 25dd5c63 e306f725 5b902963 | removal left standing flagged: None | lay ok: None
A_6931_3b 6931 1.0 777 22.97 402.9 25dd5c63 e306f725 5b902963 | removal left standing flagged: None | lay ok: None
A_6932_m4 6932 1.0 435 30.63 627.2 72d8e692 5664c41b 4adcb823 | removal left standing flagged: 0 | lay ok: True
A_6933_3 6933 1.0 438 24.9 529.7 9cc0a64d cae34f40 3f1e4e0a | removal left standing flagged: 0 | lay ok: True
A_6933_6 6933 1.0 437 68.06 817.2 8838007a 81323fd7 a1632fdf | removal left standing flagged: 0 | lay ok: True
A_6933_s3 6933 1.0 439 30.38 557.4 82b1771e ea3b017e 45d43935 | removal left standing flagged: 0 | lay ok: True
A_6934_6 6934 1.0 440 65.14 823.9 1aa5e16e d2a3a781 af5b231d | removal left standing flagged: 0 | lay ok: True
A_6934_odd 6934 1.0 441 31.19 408.8 77c50fa6 52695cf3 2458dbdd | removal left standing flagged: 0 | lay ok: True
A_7122_3 7122 1.0 455 18.29 511.9 199efef8 3b2391e3 4996d4bc | removal left standing flagged: 0 | lay ok: True
A_7122_6 7122 1.0 456 32.69 785.0 563347dd 060f1b95 a737953c | removal left standing flagged: 0 | lay ok: True
G_6701_6 6701 1.0 504 56.55 715.6 91447266 b8b79c8a 081edc97 | removal left standing flagged: 0 | lay ok: True
G_6803_3 6803 1.0 501 29.08 499.6 46024e1c 0cdca2b5 97accd56 | removal left standing flagged: 0 | lay ok: True
G_6928_m4 6928 1.0 502 41.36 557.1 1dd91dfc a7d2f132 b17cf2c0 | removal left standing flagged: 0 | lay ok: True
R_6802_3 6802 1.0 472 14.73 412.3 98c177f3 80d323cd 36254721 | removal left standing flagged: None | lay ok: None
R_6802_3_h00 6802 0.0 482 8.28 308.0 1e8aee7a 8d800cbd c5b3f98d | removal left standing flagged: None | lay ok: None
R_6802_3_h03 6802 0.3 492 10.15 334.2 fc01dfde d3fbd697 f26ccb74 | removal left standing flagged: None | lay ok: None
R_6929_3 6929 1.0 479 14.12 479.8 84c0ce99 b84c0866 94261b5b | removal left standing flagged: None | lay ok: None
R_6929_3_h00 6929 0.0 489 8.0 360.0 cb450554 6b627383 96e279db | removal left standing flagged: None | lay ok: None
R_6929_3_h03 6929 0.3 499 10.49 392.5 4ce0621a bca29e13 861440ec | removal left standing flagged: None | lay ok: None
R_6931_3 6931 1.0 471 18.84 400.6 25dd5c63 e306f725 5b902963 | removal left standing flagged: None | lay ok: None
R_6931_3_h00 6931 0.0 481 7.18 294.5 f4efc137 4049438f 434efa2e | removal left standing flagged: None | lay ok: None
R_6931_3_h03 6931 0.3 491 7.74 324.2 8fdecf38 b985ec91 9224a8e6 | removal left standing flagged: None | lay ok: None
S_7122_6 7122 1.0 503 67.87 783.9 563347dd 060f1b95 a737953c | removal left standing flagged: 0 | lay ok: True
c1_6933 6933 1.0 461 24.06 361.6 77b40bd3 d251c560 e1c774f3 | removal left standing flagged: 0 | lay ok: True
c2_6933 6933 1.0 462 17.21 420.4 991a9f40 3e2467ca f5ffd3bb | removal left standing flagged: 0 | lay ok: True
p1_A_6929_3 6929 1.0 423 36.74 518.8 84c0ce99 b84c0866 94261b5b | removal left standing flagged: 0 | lay ok: True
p1_F_6929_3 6929 1.0 421 27.1 485.3 2453ac41 c93c388c 94261b5b | removal left standing flagged: 0 | lay ok: True
p1_G_6929_3 6929 1.0 422 37.05 488.6 2453ac41 9e786f49 94261b5b | removal left standing flagged: 0 | lay ok: True
p1_G_6930_disc 6930 1.0 428 66.43 695.2 ea1bea2a c573181a 0c6e99ef | removal left standing flagged: 0 | lay ok: True
p4_A_6701_3 6701 1.0 427 35.31 506.8 c575bd37 b04625e3 34335f06 | removal left standing flagged: 0 | lay ok: True
p4_F_6701_6 6701 1.0 425 63.3 724.6 a79d9dee a3d44aab 081edc97 | removal left standing flagged: 0 | lay ok: True
p4_F_6803_3 6803 1.0 424 42.99 499.6 5691a9b5 ec6436ee 97accd56 | removal left standing flagged: 0 | lay ok: True
p4_F_6928_m4 6928 1.0 426 52.25 549.2 e1f3a5bb 3c5d66b8 b17cf2c0 | removal left standing flagged: 0 | lay ok: True
rv_off_6929_3 6929 1.0 453 17.14 521.0 b35492e8 0adcad4c 94261b5b | removal left standing flagged: 1839 | lay ok: True
rv_on_6929_3 6929 1.0 454 23.94 522.1 f3f5798e 80c506d7 94261b5b | removal left standing flagged: 1839 | lay ok: True
```
