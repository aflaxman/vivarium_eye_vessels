# The new deep bed: is a field the same tissue from every box, and how far do its rules read

## In short

1. **Which vessels stand where: the same from every box that I tried.** No piece is missing on either side in 13 fields built with two halos, in 6 pairs of overlapping fields and in 27 small fields held against a large one. The old bed had 16 other pieces in 1 of its 12 fields.
2. **How wide the vessels of the deep bed are: not always the same, near the border of what is saved.** A few have another lumen in 2 of the 13 fields (eye 12 at (-6.5, 5.0), eye 2003 at (-9.3, 0.5)) and in 5 of the 27 small ones, all five far from the fovea. They lie in the saved margin, at most 0.27 mm inside its border. None lies in a field proper, which begins 0.4 mm inside, and none nearer than 5 mm to the fovea.
3. **`_THE_DRAINAGE_READS` = 1.3 mm does not stand as its comment says it.** With 1.3 mm of the new bed about them 16 of 905 squares of 0.4 mm hold a vessel with another factor, by up to 13 %, one of them near the fovea (3.5 %). With 1.5 mm it is none of 388 near the fovea and 2 of 517 elsewhere.
4. **How far a line reads: up to 0.62 to 1.28 mm** inside the border of the box in which the lines are laid (deep bed, twelve fields), its lumen before the factors up to 0.69 to 1.57 mm, the factor for what drains up to 1.03 to 1.86 mm. What a field saves begins 1.58 mm inside. With the border at another place it was more in the one field where I moved it: 1.53, 1.87 and 2.16 mm. None of these is a bound, and the default halo has little to spare.

## 1. Twelve fields, halo 1.5 mm against 2.0 mm

A piece is its two ends (x, y, depth to 1e-9 mm), kind, bed and role. Every field was built once with each halo. "Inside" is the distance from the border of the saved square, which is the field and 0.4 mm of margin.

| Field | Pieces saved, with either halo | Pieces that the other has not | Same piece, another lumen | How far inside |
|---|---|---|---|---|
| eye 12, (0.6137, -0.4051), 1.5 mm | 46,335 | 0 and 0 | 0 | - |
| eye 12, (-9.4, 0), 1 mm | 14,397 | 0 and 0 | 0 | - |
| eye 12, (0, 7.2), 1 mm | 20,807 | 0 and 0 | 0 | - |
| eye 12, (4.5, 0.4), 2 mm | 57,389 | 0 and 0 | 0 | - |
| eye 12, (-6.5, 5), 1 mm | 16,837 | 0 and 0 | 2, by up to 0.12 % (0.014 um); 0 by more than 1 % | 0.013 mm |
| eye 12, (0, 0), 1.5 mm | 43,588 | 0 and 0 | 0 | - |
| eye 2003, (-2.4, 1.7), 1.5 mm | 64,914 | 0 and 0 | 0 | - |
| eye 2003, (4.6, 0.4), 2 mm | 73,312 | 0 and 0 | 0 | - |
| eye 2003, (0, 0), 1.5 mm | 57,505 | 0 and 0 | 0 | - |
| eye 2003, (-9.3, 0.5), 1 mm | 18,280 | 0 and 0 | 84, by up to 2.3 % (0.25 um); 45 by more than 1 % | 0.268 mm |
| eye 2003, (0, -7.2), 1 mm | 22,704 | 0 and 0 | 0 | - |
| eye 2003, (8.8, -3), 1 mm | 19,907 | 0 and 0 | 0 | - |

- In the ten other fields the node table, the segment table (strands and pathways too) and the layer grid are the same. In these two only the radius of 2 and of 84 rows differs, all of the deep bed: eye 12 at (-5.613, 5.209) and (-5.603, 5.207); eye 2003 from (-8.67, 0.40) to (-8.45, 0.64), the most at (-8.447, 0.644).
- `interchange.validate` takes all 24 networks. `without_a_way` finds no blind end, no island and nothing on no way in the field proper of any (427 to 4,506 vessels), and the removal left nothing standing in what is saved.
- Added: the field of 3 mm at the fovea of eye 12, the kind that `octa_dataset` renders by default. Its 147,020 pieces are the same with both halos, lumens too.

**Why the two differ.** Lines up to 1.0 mm (eye 12) and 1.2 mm (eye 2003) inside the box of the lines are others. They move the watershed between two feet by a few pieces, 1.3 to 1.5 mm inside that box and 0.3 to 0.5 mm from the vessels in question. So another length of bed drains through these: at (-8.447, 0.644) of eye 2003 3.35 mm with a halo of 1.5 mm and 3.15 mm with 2.0.

**What helps.** A halo of 2.0 mm, not one that is a little wider. At (-9.3, 0.5) of eye 2003 1.8 mm saves the same 84 other lumens as 1.5 mm, and 2.0 mm saves what 2.5 mm saves (tried on this field alone). At (-6.5, 5.0) of eye 12 1.8 mm saves what 2.0 mm saves. Over the twelve fields 2.0 mm took 25 % more time (678 s against 541, on a plan that was there, on a shared machine) and at most 0.92 GB. Telling the lines of feet farther away does not help: with the crowns of feet 1.5 mm farther than the package tells (an experiment in a copy) both fields save the same 2 and 84 other lumens.

## 2. Six pairs of overlapping fields, halo 1.5 mm

| Pair | Pieces saved | Both save | Pieces in it | Alone | Two lumens |
|---|---|---|---|---|---|
| eye 12, (-8.97, 1.4) and (-8.97, 2.3), 1 mm | 15,219 and 14,778 | 1.80 by 0.90 mm | 7,400 and 7,400 | 0 and 0 | 0 |
| eye 12, (9.53, -0.6) and (9.53, 0.3), 1 mm | 15,264 and 15,162 | 1.80 by 0.90 mm | 7,712 and 7,712 | 0 and 0 | 0 |
| eye 12, (0.6137, -0.4051) and (1.7637, -0.4051), 1.5 mm | 46,335 and 59,865 | 1.15 by 2.30 mm | 28,958 and 28,958 | 0 and 0 | 0 |
| eye 2003, (-2.4, 1.7) and (-2.4, 2.85), 1.5 mm | 64,914 and 60,250 | 2.30 by 1.15 mm | 32,145 and 32,145 | 0 and 0 | 0 |
| eye 2001, (-7.6, -2) and (-7.6, -1.1), 1 mm | 17,985 and 19,235 | 1.80 by 0.90 mm | 9,406 and 9,406 | 0 and 0 | 0 |
| eye 2005, (2, 4) and (3.15, 4), 1.5 mm | 58,308 and 57,131 | 1.15 by 2.30 mm | 29,660 and 29,660 | 0 and 0 | 0 |

Every field was built once. Nothing differs, in the margins as in the fields proper. (In the last pair one piece whose middle lies on the border of the common square was left out on both sides.)

**27 small fields, added.** Fields of 0.2 mm of eye 12 (1.0 mm with the margin) with the default halo, each built once and held against a large field of that eye about it.

- 8 about the fovea, at (±1.3, 0), (0, ±1.3) and (±1.3, ±1.3), against the field of 3 mm built with a halo of 2.0 mm: nothing differs in any (10,496 to 12,542 pieces each).
- 19 lie 5.3 to 8.7 mm from the fovea, against a field of 6 mm at (-6.7, 0): 12 on an even grid (x -8.6, -7.6, -6.6, -5.6; y -1.6, 0, 1.6) and 7 where a square of the large field needed the most bed about it (part 3). No piece stands in the one alone. In five a few lumens of the deep bed differ, all in the margin:

| Centre, eye 12 | Pieces | With another lumen | By up to | Up to so far inside |
|---|---|---|---|---|
| (-8.6, -1.6), grid | 4,622 | 78 | 19 % (0.56 um) | 0.060 mm |
| (-8.6, 0), grid | 5,044 | 3 | 2.1 % | 0.008 mm |
| (-5.6, 0), grid | 8,169 | 13 | 0.86 % | 0.113 mm |
| (-8.515, 0.454), placed | 5,281 | 12 | 3.9 % | 0.093 mm |
| (-5.555, 0.17), placed | 8,340 | 18 | 0.88 % | 0.158 mm |

The third and the fifth are nearly one place, and the second and the fourth overlap. The 19 % are of capillaries at the very beginning of a way, through which 4 to 15 um of bed drain: the watershed moved by a piece or two. With a halo of 2.0 mm that field saves what the large one does, lumens too.

**The two pairs of eye 12 no longer test what a field is told of the feet outside its box**, for which 12.11 names them. I built them again in a copy, told nothing of these feet, and told the feet with no crowns about them. Both pairs still hold the same pieces and lumens where both save tissue. Of the four fields one then saves something else than the package does: at (9.53, -0.6) 56 of 15,264 pieces have another lumen, by up to 1.1 %, up to 0.30 mm inside its border. So the telling still counts, but these pairs do not show it. (Their old counts are of eye 12 as it was before the template leaned, as 12.11 says, so the eye is another one too.)

## 3. How far what drains through a vessel is read

I caught the deep bed that `capillaries.py` hands to `drains`, cut it to a square with some bed about it, and held the factor of every piece in the square against that in the whole built bed (whose factors I got back to 1e-12). 14 beds, each built once with a halo of 2.0 mm: the twelve, the 3 mm at the fovea of eye 12 and 2 mm at (-4.24, 4.24) of eye 2001 (the paragraph does not say where its field of that eye lay). Every square has 1.5 mm or more of the box about it. The table has the squares in which a factor differs, and by how much at the most.

| Beds | Square | 1.0 mm | 1.2 mm | 1.3 mm | 1.5 mm |
|---|---|---|---|---|---|
| five within 3 mm of the fovea | 0.8 mm | 6 of 100, 11 % | 0 of 100 | 0 of 100 | 0 of 100 |
| five within 3 mm of the fovea | 0.4 mm | 11 of 388, 11 % | 1 of 388, 3.5 % | 1 of 388, 3.5 % | 0 of 388 |
| two on the nerve head | 0.8 mm | 3 of 31, 26 % | 0 of 31 | 0 of 31 | 0 of 31 |
| two on the nerve head | 0.4 mm | 10 of 142, 60 % | 4 of 142, 4.1 % | 4 of 142, 2.9 % | 1 of 142, 0.83 % |
| seven 6 mm and more from the fovea | 0.8 mm | 16 of 70, 37 % | 8 of 70, 23 % | 4 of 70, 12 % | 2 of 70, 1.2 % |
| seven 6 mm and more from the fovea | 0.4 mm | 56 of 375, 220 % | 16 of 375, 15 % | 11 of 375, 13 % | 1 of 375, 1.5 % |
| all fourteen | 0.8 mm | 25 of 201, 37 % | 8 of 201, 23 % | 4 of 201, 12 % | 2 of 201, 1.2 % |
| all fourteen | 0.4 mm | 77 of 905, 220 % | 21 of 905, 15 % | 16 of 905, 13 % | 2 of 905, 1.5 % |

- On the last two beds alone, the kinds that the paragraph cut: with 1.0 mm 5 of 52 squares of 0.8 mm, by up to 37 % (the paragraph: 4 of 80, 13 %); with 1.2 mm 7 of 221 of 0.4 mm, by up to 13 % (1 of 222, 0.3 %); with 1.3 mm 5 of 221, by up to 13 % (none); with 1.5 mm none (none). All with 1.2 mm and more are of eye 2001.
- In steps of 0.05 mm, the least width that is enough where the most is needed: near the fovea 1.35 mm (eye 2003 at (0.42, -1.2)); beside the nerve head 1.75 mm (eye 12 at (5.71, 1.00)); far out 1.65 mm (eye 2003 at (-1.03, -8.40)) and 1.55 mm (eye 2003 at (9.4, -3.8)).
- The 220 % are of a cut that holds no foot any more.

**Does 1.3 mm stand?** No. "None with 1.3 mm" is not so on the new bed, near the fovea or elsewhere. Of the four widths 1.5 mm is the first with which nothing differed on the five beds near the fovea, and with none of them did nothing differ on the nerve head or far out. Before it is changed:

- With the default numbers it never decides. `check_parameters` refuses a halo below 1.4 mm for `side_tree_farthest` and one below 1.478 mm for the crowns.
- A cut is kinder than a box, because the lines beside a cut stay what they are. No number that is read on cuts bounds a halo; part 4 has the two together.

## 4. How far a line of the deep bed reads

The beds as `lines.lay` returns them, with a halo of 1.5 and of 2.0 mm, so in a box 0.5 mm wider on every side; for all twelve fields and not only two or three, each once. The numbers are how far inside the border of the narrower box of the lines (the built box and 0.08 mm) the innermost place lies that differs, in mm.

| Field | Lines, superficial / intermediate / deep | Their lumens before the factors | Factor for what drains |
|---|---|---|---|
| eye 12, (0.6137, -0.4051), 1.5 mm | 0.48 / 0.95 / 0.90 | 0.59 / 1.03 / 1.06 | 1.13 |
| eye 12, (-9.4, 0), 1 mm | 0.54 / 0.67 / 0.81 | 0.57 / 0.27 / 0.95 | 1.35 |
| eye 12, (0, 7.2), 1 mm | 0.57 / 1.07 / 1.05 | 0.81 / 1.08 / 1.11 | 1.03 |
| eye 12, (4.5, 0.4), 2 mm | 0.43 / 0.99 / 0.94 | 0.45 / 1.12 / 1.03 | 1.11 |
| eye 12, (-6.5, 5), 1 mm | 0.64 / 1.11 / 1.01 | 0.53 / 1.17 / 1.21 | 1.59 |
| eye 12, (0, 0), 1.5 mm | 0.54 / 1.03 / 1.05 | 0.52 / 1.05 / 0.98 | 1.36 |
| eye 2003, (-2.4, 1.7), 1.5 mm | 0.46 / 1.08 / 1.18 | 0.51 / 1.08 / 1.14 | 1.51 |
| eye 2003, (4.6, 0.4), 2 mm | 0.48 / 1.04 / 1.04 | 0.53 / 1.06 / 1.09 | 1.41 |
| eye 2003, (0, 0), 1.5 mm | 0.47 / 1.08 / 1.05 | 0.49 / 1.19 / 1.21 | 1.36 |
| eye 2003, (-9.3, 0.5), 1 mm | 0.70 / 1.16 / 1.23 | 0.82 / 0.82 / 1.57 | 1.86 |
| eye 2003, (0, -7.2), 1 mm | 0.45 / 0.65 / 0.62 | 0.51 / 0.89 / 0.69 | 1.33 |
| eye 2003, (8.8, -3), 1 mm | 0.57 / 1.24 / 1.28 | 0.63 / 1.39 / 1.36 | 1.36 |

- Deep lines: 0.62 to 1.28 mm (eye 12: 0.81 to 1.05). Their lumens before the factors: 0.69 to 1.57 mm (eye 12: 0.95 to 1.21, for the three beds together too; the paragraph has 0.83 to 1.59 for five fields of that eye); by more than 0.1 % 0.69 to 1.36. The factor: 1.03 to 1.86 mm, beyond the 1.58 in 2 of 12, the two fields of part 1. The added 3 mm at the fovea of eye 12: 0.87, 1.01 and 1.41.
- That is one place of the border for each field. At (-9.3, 0.5) of eye 2003 I moved it. With a halo of 1.8 against 2.5 mm the lines change up to 1.53 mm inside, their lumens up to 1.87 and the factor up to 2.16, where what is saved begins 1.88 inside; with 2.0 against 2.5 mm up to 1.37, 1.84 and 2.05, where it begins 2.08 inside. So 2.0 mm holds that field by 0.03 mm.
- The lattice covers whole tiles of 0.8 mm. Where it goes 0.5 mm or more beyond the narrower box, the wider one has the same lattice on that side and the trial says less. So it is on all four sides at (0, 7.2) and (4.5, 0.4) of eye 12 and (0, -7.2) of eye 2003, and on no side in the two fields at the fovea and at (-9.3, 0.5).

## 5. Is it as independent of its box as the paragraph claims for the old bed

- **Which vessels stand where: yes, and more so.** 12 of 12 fields where it was 11 of 12, and 6 of 6 pairs as before. It is measured, not proven: the farthest that I saw a line change is 1.53 mm inside the box, and what the default halo saves begins at 1.58.
- **How wide they are: no, not every one.** The fields in which it is not, with the default halo: eye 12 at (-6.5, 5.0), 1 mm, 2 pieces by 0.12 %; eye 2003 at (-9.3, 0.5), 1 mm, 84 pieces by up to 2.3 %; eye 12, 0.2 mm, at the five places of part 2, 3 to 78 pieces by up to 0.86 to 19 %. The paragraph tells the like of the old bed (3 of 9 small fields, five pieces by 14 to 16 %).
- Where I traced it (both fields and the small one that differs the most) it is what drains through the vessels, not a line. Near the fovea that comes within 0.07 mm of what is saved (eye 2003 at (-2.4, 1.7), 1.51 mm inside).
- By the rule what drains weighs more than before: with `deep_drain_power` 0.18 in the place of 0.10 the same change of it changes a lumen about 1.8 times as much. I did not build the old bed to compare.
- So the documents can say "the same pieces" and have to name the lumens of the deep bed in the margin; or a field with side trees gets a halo of 2.0 mm, with which I found no difference that is left, on the one field where I could tell.

## 6. Sentences that have to change

- `docs/model.md` 12.15, the paragraph. The twelfth field with 16 other pieces is of the old bed; now all twelve save the same pieces, and two of them 2 of 16,837 and 84 of 18,280 with another lumen (part 1). The counts of the cut beds are those of part 3, the small fields those of part 2, the reach of the lines that of part 4. "Far from the fovea, where feet are few, that way is longer than the halo is wide" stands, and it is so beside the nerve head too. It still says that a line of the deep bed reads its direction "from that of a crown within `deep_line_sight`", which 12.11 has right by now.
- 12.11. "Eleven save ... and one has 16 other pieces near its border" is of the old bed. "No reach was measured" is no longer so for the lines. 58 and 63 of 8,100 and 76 and 79 of 6,400 pieces are of the old bed and are not found on the new one.
- The comment above `_THE_DRAINAGE_READS` in `capillaries.py`; "one below 1.3 mm" in 12.15; "below 1.3 mm" in `CHANGELOG.rst`; a case with a halo of 1.3 in `tests/test_retina_capillaries_side_trees.py`.

## 7. How it was run, and what I did not do

- One machine with 4 shared cores, one heavy process at a time (`nice -n 5`, one thread; short readings of stored results beside it), 17:50 to 18:54 UTC. Python 3.11, numpy 2.4.6, scipy 1.16.3. Eyes 12, 2001, 2003 and 2005 alone.
- The scripts read the package from a copy of `wt/src` of 17:52 (`src_as_read`). Meanwhile `capillaries.py`, `crowns.py` and `lines.py` were changed in the worktree, in docstrings and comments alone (their syntax trees are the same), and `octa/dataset.py` in a list of prefixes. So it was at 18:54 UTC, when I looked last.
- The comparison was tried first on a network with planted faults (7 nodes moved by 2 nm, 11 lumens changed by 1e-12, 5 pieces taken out). It found all of them, and nothing in a network against itself.
- Not done: no build was repeated, in another process or on another machine. The old bed was not built. Part 1 is of two eyes; the small fields and the pairs told nothing are of one. No pair lies on the nerve head. I ran no test and wrote none.
- Nothing outside this folder was changed, and no git command that changes anything was run.

Scripts, logs and results are in `SCRATCH/agents/boxes`: `build_all.py`, `compare.py`, `part1.py`, `part2.py`, `part3.py`, `part3_wide.py`, `one_square.py`, `part4.py`, `reach_of_halos.py`, `other_halos.py`, `small_fields.py`, `small_fields_near.py`, `small_pair.py`, `why.py`, `controls.py`, `more_feet.py`; `part1.json` to `part4.json`; the built fields in `out/`.
