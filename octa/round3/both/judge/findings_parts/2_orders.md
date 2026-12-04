## 2. Both orders on eyes that no rule was shaped on

States: **D** the pattern as delivered (round 1's bed first and in the graph, bound 0.5 mm); **A** order after (the removal
with the bound 1.0 mm and no bed in its graph, the pattern's ties, the mended bed, `revive` off); **F** order first, the bed
stays in the graph; **G** order first, the bed's pieces may go; **H** = G with the bed's tip ties on the nerve head only (two
fields, section 4). Fields: 3 mm at the fovea, 4 mm about (0.5, 0), 6 mm at the fovea, 4.5 mm about the nerve head; margin
0.4 mm, halo 1.0 mm. ELEVEN EYES: five judging eyes of the earlier stages (6701, 6702, 6801, 6803, 6928) and six
fresh ones grown for this stage (7113 to 7118; no rule and no number was ever set on any of the eleven). 154 networks were
built in all under A, F, G and H (fields, halos and hash seeds counted singly; the holds of section 1b, the reference
eye 6001 and eye 6916, which are shaping eyes, among them) and 11 as delivered. The tables say which eyes are behind every row. All of it
was built by the queues of the first agent (`code/q1.sh` to `q5.sh`) and by my jobs (`code/jc_*.sh`), one process at a
time; a network was dropped when it was measured.

### 2.1 What is left on no way, blind ends, islands, bare tips (the second judge's rows, unchanged; field proper)

@@include work/tables_rows.md

- **A and G leave nothing**: no vessel on no way, no blind end, no island, no bare tip of a drawn vessel in the field proper
  of any macular field. (Not in the table: the 6 mm field under G, built by my jobs on eyes 6701, 6803 and 6916: nothing in
  a field proper; the 6 mm field of eye 7118 under A and F, named otherwise by its queue: nothing; H on two 4 mm fields:
  nothing.)
- **F does not keep rule A4.** Islands of the bed of the nerve fibre layer stand in the field proper of three eyes: 6803
  (0.226 mm, the same island in its 3, 4 and 6 mm field; no flow in it by the judges' solve), 6928 (four islands, 1.011 mm,
  4 mm field) and 6702 (0.315 mm, in its 4 and 6 mm field); and a drawn venule of eye 6701 ends bare in the field proper of its 3, 4 and
  6 mm field (section 5). The cause is one: the bed lands on what the removal then takes, its own pieces stay, and the last
  peel of the tables takes blind ends only.
- **The pattern as delivered** (D, eight 6 mm fields) leaves 29 vessels (3.0 mm) on no way in the field proper of two eyes,
  an island of 2.46 mm among them (eye 6701): what the mend of the removal was made for.
- The count "what is saved less a rim of 50 um" lists the same vessels under every order (in eye 6701 at 6 mm the same
  7 vessels, 0.488 mm, 60 to 110 um inside the saved edge, under A, F and G): the cut of the save box, as the removal's
  builder and its judge found. It is no difference between the orders.
- At the nerve head 11 to 26 tips of drawn vessels are bare in the field proper under every order (the known fault of the
  head, which the judge of the mended bed named); order first has 3 more in two of the four heads (A: 11, 17, 23, 20;
  F and G: 14, 17, 26, 20).
- **The last peel** (`assemble.tables`; `code/jb_peel.py`): under A it takes nothing, under G nothing, under F 265 pieces
  (2.56 mm; 125 pieces, 1.23 mm in what is saved: 67 of the bed, 58 links) in 54 rounds, on eye 6803 at 4 mm.
@@run jc_peelsum.py

### 2.2 What is taken, and what the bed is under each order (the records of the builds)

@@include work/tables_builds.md

The same fields in pairs (order after against order first, the bed as laid):

@@run jc_bedpairs.py

- Order A takes about twice as much as the other three: 0.84 to 1.03 % of the length that is not drawn (the means of the
  four kinds of field) against 0.42 to 0.49 % under F, 0.29 to 0.50 % under G (the bed is in the denominator there) and
  0.54 % in the pattern as delivered.
- Nothing is left standing on no way in what is saved, nor in the built box, under A, F or G in any build; the pattern as
  delivered leaves 231 pieces in what eight 6 mm fields save (16.2 mm in their built boxes).
- The removal's own check on a box 0.3 mm smaller: 0 pieces decided otherwise in every build of every state.
- Under order first the bed lands on parts that the removal then takes: 0.5 to 10.6 mm of the bed per built box (0 to
  6.5 mm in what a field saves) lie on no way after the removal (F) or are taken by it (G); the most in eye 6701 at 6 mm
  (1,024 pieces, 8.70 mm; 6.49 mm of it in what is saved), where the bed had landed on that eye's island.
- Order first makes 1 to 7 % more of the bed and up to 9 % more of its links than order after (it is made where order after has nothing
  for it to land on), and the bed then takes 23 to 59 terminals of a built box before the pattern ties any (decision 4),
  where it takes 0 to 12 under order after.

### 2.3 What one order holds and the other does not (piece by piece, what is saved)

@@include work/tables_diffs.md

- What F holds and A does not is superficial bed, bed of the nerve fibre layer and links in about equal parts: where the
  superficial bed goes under A, the bed that is laid afterwards finds nothing to land on and is not made either.
- It is many small parts and a few wide ones (the superficial parts that only order first holds, by their width;
  `code/jc_partsum.py` over the records of the blood):

@@run jc_partsum.py

- F and G hold the same superficial bed to the piece (0.00 mm either way in thirteen fields, but for the three pieces of the
  tie that the pattern gives the tip of eye 6701 under G); they differ in the dead pieces of the bed alone. Whatever is
  said below of the superficial bed under F holds for G.
- The pattern as delivered and order first hold the same amount of superficial bed in a 6 mm field to about a millimetre
  in the mean of eight eyes (859.4 and 860.6 mm; order after 848.1 mm; section 3, the first table): order first is, for
  that bed, the delivered pattern with its wide dead parts gone or carried.

### 2.4 The rules

**A1, the same tissue** (the second judge's `same_tissue.py` on what the smaller field saves, both ways; pairs that the
earlier stages did not use: the 3 mm field in the 4 mm field; a 3 mm field moved 0.7 mm onto the margin of the nerve head in
the nerve-head field; six fields of 2 mm laid over the 6 mm field of eye 7118; an odd 3 mm field and a 3 mm field in the
corner of that 6 mm field; three 3 mm fields cut through the patch of eye 6803, section 5, are listed there):

```
@@run jc_samesum.py
```

**A2, the same bytes**: eye 7114 at 3 mm from fresh processes with `PYTHONHASHSEED` 101, 202 and 0: the node table, the
segment table and the layer file have the same md5 under A, under F and under G (three, three and two processes). Fields that
a queue built and that a job of mine built again in a fresh process (the 6 mm field with another hash seed):
@@run jc_md5.py

**A3, the reach.** Neither order has a sum that holds at the halo of 1.0 mm (the text of the steps, "The reach, as a sum").
For A: the removal by itself holds with nothing to spare (bound 1.0 mm + one link of at most 0.08 mm against halo 1.0 mm +
the pad of 0.08 mm that growth is built beyond the box: the removal's judge); the bed laid afterwards reads the superficial
bed up to a link and an ear beyond what is saved, where a part that is dead only because the box ends may now have gone.
For G: the bed reads the grown bed first, then the removal reads a graph with the bed in it. MEASURED, the whole pattern
with another halo against the default, what is saved: the comparisons named `halo06` and `halo15` in the list above (eye
7116 at 3 mm with 0.6 and 1.5 mm under A, F and G; eye 7117 in the dense nasal field about (2.6, 0.5) with 0.6 and 1.5 mm
under A and F: ten comparisons, none with a difference, also where the halo is narrower than the bound). The first agent's
hypothesis "raising the bound took away room that the bed had" is not borne out by any of them, nor by the six small
fields laid over a 6 mm field; nobody has constructed a field in which a part is dead only because the box ends and reaches
the saved edge.

**A4**: 2.1. **A5, cost** (one process a build at nice 15, on a machine at a load of 4 to 5 with other jobs; every build of
this stage with the default halo and without the solve, `code/jc_cost.py`):

@@run jc_cost.py

Peak memory is under 1 GB in every build of every state (at most 772 MB, a 6 mm field); a 3 mm field takes 406 to 544 MB.
A 3 mm field takes 16 s in the mean under A and under F and 18 s under G; 7 of the 47 builds of a 3 mm field under the
three orders took 20 to 26 s at this load, as the one build of the pattern as delivered took 19 s: under 20 s is not kept
in every build on a loaded machine, and no order stands out. A 6 mm field: 34 s under each order and 680 to 700 MB,
against 28 s and 625 MB for the pattern as delivered: the mended bed costs 6 s and 60 to 75 MB, the order nothing that
can be told apart at this load. The removal reads 80,000 to 130,000 pieces of the bed more under order first.

**No generator with a state, no lumen from a solve, no order of handling**: the probe adds no draw (`nfl.py` and
`hashing.py` are the mended bed's files; the probe's lines in `wire.py` and `field.py` hold no hash and no generator); no
pressure and no flow is read (every network here was built without the solve; the ones built with it for the renderings
have the same geometry by construction of `assemble.make`, not checked by me byte for byte). One thing depends on an
order under order first and is a decision, not an accident: the bed's ties of bare tips are made before the pattern's
(decision 4).
