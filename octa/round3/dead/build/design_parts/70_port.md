## 7. For the port (work package H1, `places.dead_branches`, after the checkpoint)

What the builder of that package has to know, beside the amended text (`spec_step11_amended.md`):

1. **The functions.** Nothing new. `places.dead_branches(n, a, b, may_go, stays, drawn_node, vtype, x, y, reach)` as
   specification 9.2 has it is the rule; the mend is its argument: `reach` = `prune_reach` = **1.0** (0.5 before). In
   the prototype that is `wire._no_blood(..., reach=1.0)`; in the mended copy `wire._decide` with `wide` "remove",
   which reads `wire.tree_of_blocks` (the same graph and the same tree of blocks, kept open) and decides
   `goes = not in the live block and across <= 1.0`. The two are the same decision: @@EQUAL@@
2. **The order among the steps.** dedupe (two vessels between the same two nodes: the first stays) -> **the removal**
   -> the ties of bare terminals -> **the bed of the nerve fibre layer**, with "revive" off. The removal is given no
   piece of bed 0 (`stays` empty). The bed then lands only on nodes on which a piece still stands. Round 1's bed, which
   the reference networks hold, was laid BEFORE the removal and stayed in its graph; that order is gone.
   **This order, and not the bound, is what changes the networks most** (points 5 and 6). If the owner chooses the
   other order after all (the bed first, staying in the graph), the function is the same with `stays` = the pieces of
   the bed, and the bound of 1.0 mm stands: section 6.4 has what that gives with round 1's bed.
3. **The record** (`meta["removed"]`): `reach_mm` 1.0; one entry more, `wide`: what goes on a branch wider than
   `prune_small` = 0.5 mm (strands, mm, by bed; in all and in what is saved), counted in `capillaries` from the widths
   that `dead_branches` returns for every strand (`across`; the function has them, the prototype's record only keeps
   the widest). In the copy the keys are `of_these_on_a_branch_wider_than_the_reach` and
   `taken_out_of_what_is_saved_on_a_branch_wider_than_the_reach`. The check on the smaller box is unchanged.
4. **The reach and the halo.** By its rule the removal reads 1.0 mm (0.5 before). `prune_reach` may not be above
   `halo`: the built box has to hold a dead branch whole (the copy does not refuse a smaller halo, so that the reach can
   be measured). Measured reach and room: section 5, A3: the removal alone reaches 0.81 mm of its 1.0 on cut graphs;
   with a halo of 1.5 mm in place of 1.0 mm the saved network is the same piece for piece in seven fields. Test 51 of
   the specification (the default halo against 1.5 mm, the same network to the last bit) guards it.
5. **What the reference networks lose** (the delivered prototype's networks against the same fields by the mended
   copy; lengths in the plane, what is saved; section 6.2 has the table):
   - all of bed 0 (it is laid afterwards, by another rule);
   - **what lay on a way only through round 1's bed 0**: 3.0 mm of the superficial bed per 3 mm field on average
     (0.9 to 5.8 mm in 24 fields), 6.3 mm per 4 mm field, 10.0 mm per 6 mm field, 5.0 mm per field at the nerve head.
     This is the larger loss by far, it is in EVERY field, and it comes from the order of point 2, not from the bound:
     with the bed laid afterwards these parts are dead when the removal runs, and at most 0.5 mm across, so the
     delivered bound takes them too;
   - **the dead parts between 0.5 and 1.0 mm across**: nothing in most fields; 0.14 to 6.2 mm of the superficial bed in
     3 of 24 fields of 3 mm, 4 of 24 of 4 mm, 7 of 24 of 6 mm (eyes 6002, 6004, 6005, 6904, 6906, 6911, 6912);
   - some ties of bare terminals land elsewhere or are new, where their node went; and more tips of drawn vessels
     are bare when the ties are made, because the bed that touched them is not there yet (section 5, A4): the bed
     that is laid afterwards has to take the tips that are its own, at the nerve head above all (39 to 44 bare tips
     in the field proper of four fields there, 18 to 25 in the delivered networks of the same fields);
   - everything else is piece for piece the delivered network: with the two switches back (`bed0` "before", `dead_wide`
     "leave") the copy builds the delivered networks of eye 6001 at 3 and 6 mm and of eye 6002 at 3 mm, every column of
     both tables equal (`rules/delivered_*.txt`).
   So the reference test of the port (specification 8.1) holds up to the checkpoint and cannot hold after it: after
   H1 the fixtures have to be made again, by the mended copy or by the package itself.
6. **What a picture shows of it** (section 6.3): the superficial bed gets holes where a part went, up to 0.28 mm
   across, in a place between drawn vessels; in most eyes the largest hole of a field is one that the order
   made. Seen through all beds the largest gap of a field does not change. The target H3 (at most 0.5 % of the length
   not drawn taken out of what is saved) is not met without a bed in the graph: 0.76 to 0.85 % (delivered: 0.42 to
   0.53 %).
7. **A count that will mislead** (section 5, A4): "vessels on no way over what is saved less a rim of 50 um" finds a
   few vessels in the margin of most fields, in the delivered networks as in the mended ones. They are the cut of the
   save box. The test of rule A4 belongs on the field proper, or on the built box before the cut (the record).
8. **Blocks without the graph library.** Unchanged from the specification: the port has its own search for the
   blocks; the copy uses networkx as the prototype does. `tree_of_blocks` in the copy returns per strand `alive`,
   `across`, `block`, and per block `parent`, `via` (the node by which it hangs), `top`: a second implementation to
   hold the port's function against, strand for strand.
9. **What is in the copy and is NOT to be carried**: `wire._joins`, `wire.POLICIES`, the switch `dead_wide` "join" with
   `join_policy`, `join_reach`, `join_tie_reach`, `join_every`, `join_only_saved`; the column `mended` of the segment
   table (0 everywhere under the chosen rule). They are the candidates that were measured and set aside (section 3).
10. **Numbers and the eyes they were set on.** `prune_reach` 1.0 mm: the 96 fields of eyes 6001 to 6008 and 6901 to
    6916 (nothing left from 0.75 mm on; the widest part 0.71 mm), with the judges' 0.69 and 0.76 mm read from their
    report and not checked by me; equal to `halo`. `prune_small` 0.5 mm: the delivered bound, kept for the record. No
    other number.
11. **Open, for whoever plans the solve (5.4; work package K):** section 6.5. The places where a part went are tissue
    that the growth engine feeds from the artery beside it, below vessel level; the pattern has no pathway there, and
    the two deeper beds are slow there in the delivered pattern too. The removal does not mend that.
