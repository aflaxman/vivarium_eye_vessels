## 11. What the port (work package H1) should take from this, beside the builder's note

In the order in which they would bite.

1. **Carry the rule as the code has it: `places.dead_branches(..., reach = 1.0)`, called before the bed of the nerve
   fibre layer, `stays` empty.** That much of the builder's note is right and is held by bytes (section 7.1).
2. **Put version 3's sentence back**: "A strand that is a loop on one node, or a ring without a junction, is a branch
   by itself." A strand with a free end is an edge of the graph; it hangs on the block of its other end and widens that
   branch. Add to test 31 a graph that tells the two readings apart (a net under the bound on one node, with a strand
   with a free end that reaches beyond the bound: the net stays and is counted, the strand goes). Both judges' graphs
   are in `judge/code` (`jd_test31.py`, `sj_fixed_point.py`).
3. **Say in the step that the rule is applied once, and what that leaves.** Applied once (the code) it leaves
   standing what a second application takes: all of what it left in both builds where it left anything (section
   7.2). "Until nothing goes" is another rule: its second decision reads tissue up to two bounds from the vessel,
   which a halo of 1.0 mm does not hold, so the rule of the same tissue would have to be measured again with a halo
   of 2 mm or a bound of 0.5 mm. So: write "once" into the step, keep the bytes, and write that what is left standing
   can be narrower than the bound. Not a matter for the port's builder to settle alone.
4. **Give the record what the text promises, and one thing more**: `reach_mm` = the bound (1.0); the widest branch
   taken out; for what is left in what is saved, the place and the width of every branch; the part beyond
   `prune_small` counted by a second call at 0.5 mm (or a width per piece added to the return of 9.2, said in 9.2).
5. **Refuse, by name, a field that leaves something on no way in what is saved** (`left` with a piece whose middle
   lies in the save box): a `ValueError` in `capillaries.network`, or at the least a flag that the data set command
   refuses. Until then every data set made with the pattern can hold labelled vessels without blood, and the rule A4
   reads "in every field".
6. **Refuse `prune_reach` > `halo`**, and say in 6.2 what the sum rests on: growth is built 0.08 mm beyond the box and
   no link is longer than that.
7. **Test A4 where it can be tested**: on the field proper by the rows, and for what is saved on the built graph
   before the cut (the record). Not on the saved files over the margin: there a cut junction reads as a dead end up to
   0.25 mm inside the edge (section 2.4).
8. **`check_field` and the halo.** The check holds field and margin inside the finely meshed tissue, not the halo.
   One edge field of ten kept 2.64 mm of a dead branch wider than the bound 0.12 mm outside what it saves, and in
   another a branch of 0.88 mm lay in what is saved, 0.12 mm under the bound. Either the inset grows (0.2 mm today)
   or test 60 gets fields at the limit of the check, with the record of the removal held to 0.
9. **The fixtures.** As the builder says: the reference test holds to the checkpoint and cannot hold after H1. What
   the reference networks lose with round 1's bed out of the graph is in every field (section 4.1); it is not the
   bound's doing, and it does not come back with the mended bed in either order (section 6).
10. **For the plan of the solve (work package K), unchanged from the builder's 6.5 and not checked by me**: the cells
    whose superficial bed goes have no feeding pathway in the pattern. Two things seen on the judging eyes belong
    there: a cell can hold a drawn arterial twig whose pathway goes down to the deeper beds only (eye 6801), and a
    cell can hold drawn venules and no arterial place at all (eye 6803). A third is a measurement: carried by a few
    long capillaries of round 1's bed that cross the sleeves, the part of eye 6801 ran at 0.85 of its bed's speed in
    the same solve in which short joins to its own or another bed left it at a tenth, and a feed from the artery
    drove it at four times (sections 4.4 and 6). So what such a cell needs may be a way across, not a root. And a
    solve that hands the demand out on a grid has to give every root a share, however near its neighbour (section
    2.5).
