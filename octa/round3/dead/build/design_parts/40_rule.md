## 4. The rule that was built (task 4)

In the copy `proto/` (the prototype's files; four of them changed: `wire.py`, `field.py`, `assemble.py`, `beds.py`).
The frozen choice is the last block of `proto/beds.py`:

| parameter of the copy | value | what it is |
|---|---|---|
| `bed0` | "none" | round 1's bed of the nerve fibre layer is not laid; so no piece of bed 0 is in the graph of the removal ("before": as delivered) |
| `dead_wide` | "remove" | the rule below ("leave": the delivered rule by the delivered code; "join": the candidates of section 3 (b) and (d), set aside) |
| `dead_wide_reach` | 1.0 mm | THE BOUND of the removal |
| `prune_reach` | 0.5 mm | the delivered bound; read by the record only (what goes on a branch wider than this is counted by itself) |
| `prune_check_shrink` | (0.3,) mm | unchanged: the rule run again on the graph of a box smaller by this on every side |

**Built without bed 0.** The task leaves the choice ("without bed 0, or with round 1's bed as the prototype has it");
the copy lays none, because that is the graph the removal will see in the package, where the mended bed is laid after
it with "revive" off. Everything in sections 4 to 6 is of networks without a bed of the nerve fibre layer.

**The rule, from the code** (`wire.prune_dead` -> `wire._decide` -> `wire.tree_of_blocks`):

1. *The graph.* Every link of the built box that is not drawn (`role != tree_role`); bed 0 would stay and never go
   (`stays`), and there is none. Vessels between junctions are found by `sprout.chains` (a node with three or more
   links, or a node of a drawn vessel, is a junction). A vessel with two different junctions is an edge. One node more,
   the source, is joined to every junction that is a node of a drawn artery, one, the sink, to every junction on a
   drawn vein, and an edge joins source and sink.
2. *The live block* is the biconnected part that holds the edge between source and sink. A vessel is on a way without
   a repeated node from a drawn artery to a drawn vein exactly when it is in that block.
3. *The tree of blocks.* From the live block outwards, a block hangs on its parent at one cut node (`via`). The box of
   a block is the smallest rectangle along the axes that holds the end nodes of the links of its vessels; the box of
   its *branch* is that of the block and of all blocks that hang on it, seen from the live block. Blocks that the live
   block does not reach are islands; the branch of each is the whole island. A vessel that is in no block (a loop on
   one node, a ring without a junction, a vessel with a free end) is a branch by itself, with the box of its own
   links.
4. *The decision.* `goes = not in the live block and diagonal of the box of its branch <= dead_wide_reach` (1.0 mm).
   A dead vessel on a wider branch is left standing and counted (`left_standing_on_no_way_in_the_built_box`, and
   `..._in_what_is_saved` for the links both of whose ends lie in the save box).
5. *The record* (`growth.wiring` of the description): the rule and its numbers; vessels taken out, their length, by
   bed; of these, those the delivered bound takes and those on a branch wider than 0.5 mm (in all, and of what is
   saved); pieces of the ring taken out; left standing (built box, what is saved); the length taken out of what is
   saved and its share of the length not drawn there; and the links of what is saved that the rule decides otherwise
   on the graph of a box smaller by 0.3 mm on every side.

Nothing is drawn: no hash, no generator. Nothing is read of a pressure or a flow. Every step is a property of the
graph (blocks, cut nodes, boxes), so no order of handling can change the result; rule A2 is measured in section 5.

**It is the prototype's function with one number changed.** `_decide` with "remove" and the prototype's own
`_no_blood` with `prune_reach` = 1.0 give the same network, every column of both tables, in the three fields held
against each other (eye 6911 at 4 mm, eye 6002 at 3 mm, eye 6904 in a 3 mm field about its case:
`rules/equal_*.txt`). And with its two switches back (`bed0` "before", `dead_wide` "leave") the copy builds the
delivered networks: eye 6001 at 3 mm and at 6 mm, eye 6002 at 3 mm, every shared column of both tables equal
(`rules/delivered_*.txt`; the copy's segment table has one column more, `mended`, 0 in every row under the chosen rule).

**What else is in the copy, and is not the rule:** `wire._joins`, `wire.POLICIES` and the switch `dead_wide` "join"
(the candidates (b) and (d) of section 3), with `join_reach`, `join_tie_reach`, `join_policy`, `join_every`,
`join_only_saved`; they are not run by the frozen copy. `wire.prune_dead_as_delivered` is the prototype's function
under another name.
