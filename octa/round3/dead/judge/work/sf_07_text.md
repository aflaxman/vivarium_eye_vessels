## 7. The text against the code (task 4)

The whole table, statement by statement (32 rows, each with how it was held), is `judge/work/text_table.md`. What
follows is what matters for the port.

### 7.1 Built as written, do three fields have the delivered bytes? Yes, three of three (first judge; `rec/cols`)

The amended step 11 was written out as a function with the signature of specification 9.2
(`code/text_rule.py: dead_branches(n, a, b, may_go, stays, drawn_node, vtype, x, y, reach)`), from the amended text and
the specification's words for a junction and a strand, with a block search of its own and none of the prototype's
code. It was put in the place of the copy's decision (a probe) and three networks that the builder delivered were built
with it:

| field (the builder's network) | the copy as it is, fresh process, hash seed 7 | the function from the text | the UNCHANGED prototype, its own function at 1.0 mm, probe "no bed 0" |
|---|---|---|---|
| eye 6001, 3 mm at the fovea | the delivered bytes (md5 of node table, segment table, layer file) | the delivered bytes | node table and layer file the same bytes; segment table the same in every shared column (the copy has the column `mended` more) |
| eye 6002, 3 mm at the fovea | the delivered bytes | the delivered bytes | the same |
| eye 6001, 6 mm at the fovea | the delivered bytes | the delivered bytes | the same |

And with its two switches back (`bed0` "before", `dead_wide` "leave") the copy builds the prototype's network of eye
6002 at 3 mm (node table the same bytes, every shared column of the segment table equal). So the builder's claims "the
prototype's own rule with one number changed", "the same decision as `wire._no_blood` with reach 1.0" and "with its
two switches back the copy builds the delivered networks" ARE REPRODUCED. On every build of the judges where it was
asked, the function from the text decided every piece as the copy did (0 pieces otherwise, at the bound 0.5 and at 1.0).

### 7.2 One sentence of the amended text is not the code, and the rule is not a fixed point

The amendment adds to version 3's sentence ("A strand that is a loop on one node, or a ring without a junction, is a
branch by itself") the words "**or a strand with a free end** ..., with the box of its own nodes"; the builder's
design says the same (section 4, item 3). In the code a node with ONE piece is a junction (`sprout.chains`: "a node is
a junction when it has other than two pieces or is held"; read by both judges), so a strand with a free end has two
different ends, is an edge of the graph and a block of one edge. Its own branch is itself, so far the sentence holds;
**but it hangs on the block of its other end and its box widens that branch.**

- The first judge's hand-made graph (`rec/test31.json`): a net 0.95 mm across on one node, with a strand with a free
  end that reaches beyond 1.0 mm. By the copy and by the prototype's function at 1.0 mm **the net is left standing**
  and the strand goes; by the sentence both go.
- My own graph (`code/sj_fixed_point.py`, `rec/sj/fixed_point.json`): a loop 0.906 mm across on one node of a way,
  with a strand with a free end of 0.3 mm on it. First application of the copy's rule: the loop is left standing (its
  branch with the strand is 1.204 mm across), the strand goes. **Second application on what the first left: the loop
  goes.** The prototype's function gives the same. So what the rule leaves standing can be something that the same
  rule takes when asked again: the result is a function of the graph (no order of handling can change it), but it is
  not a fixed point of the rule.
- **On real graphs, at the bound of 1.0 mm** (second judge, `code/sj_left.py`, records in `rec/left/`). The strand
  with a free end is one case of something general: every smaller branch that hangs on a dead block widens the branch
  of that block, also when the rule takes the smaller branch in the same step. I held the copy's own decision in the
  process and asked it again on the graph without the links that had gone, in «LEFT_N» builds of the frozen copy (the
  6 mm fields of «LEFT_F6N» judging eyes, the ten edge fields of section 8, the builder's own case and a tile that
  holds its place). **In both builds in which the mended rule left anything standing, what it left is narrower than
  the bound, and the same rule asked a second time takes all of it:**

  | build | the branch with all that hangs on it | goes in the first application | left standing | asked again |
  |---|---|---|---|---|
  | eye 6922, 3 mm about (-8.8, 0): a judging eye, at the temporal rim of the finely meshed tissue | on 5 places of drawn veins only; 1.51 mm across, 4.24 mm of vessel | a branch on one node of it, 0.71 mm across: 1.60 mm | 2.64 mm, 0.81 mm across, 0.12 mm outside what the field saves | all of it goes (255 links); a third time nothing |
  | eye 6916, 6 mm at the fovea: a shaping eye, the builder's own case (section 9, row 14) | on 3 places of drawn veins only; 1.03 mm across, 2.67 mm | branches on it of up to 0.39 mm across: 0.76 mm | 1.91 mm, 0.77 mm across, in the halo | all of it goes (196 links); a third time nothing |

  In the other «LEFT_ZERO» builds nothing was left and a second application takes nothing. Under the OLD bound the
  same thing is why small dead parts stood in what is saved (eye 6927: branches of 0.60 and 0.51 mm, of which 0.14 and
  0.39 mm stood; section 2.3). The two readings of the amended sentence about the strand with a free end decide the
  same pieces in every build where the first judge held them against each other.

For the port this matters twice. The checkpoint holds bytes: the code is what the fixtures are made of, so **the
sentence has to go back to version 3's wording**, and test 31 should get one of the two hand-made graphs above (a net
under the bound with a strand with a free end beyond it: by the code the net stays and is counted), so that nobody
mends the function to the sentence. And the words "a branch wider than the bound is left standing" promise less than
a reader takes from them: what is left standing can be narrower than the bound (0.77 and 0.81 mm here), because the
rule measures a branch with the smaller branches that it takes in the same step. **Asking the rule again is not a
mend that the present halo carries** (by my reading of the rule; not measured): the second decision reads whether
the smaller branch went, and that hangs on tissue up to two bounds from the vessel (2.0 mm against a halo of
1.0 mm), so two fields could then disagree about a piece that both save. If the owner wants a cleaner rule (a branch that goes anyway should not save the net it hangs
on), that is a change of the rule, of its reach and possibly of bytes, and it belongs to its own decision. In 175 of
the 177 builds of the frozen copy nothing was left in the built box, so there it would have changed nothing; in the
two others it would have taken what stood in a halo.

### 7.3 The record, the names and the note for the port

- **`reach_mm`.** The text (1.3): "`reach_mm` is 1.0". The description of every network of the copy, the eight
  delivered ones among them, says `"reach_mm": 0.5, "wide_reach_mm": 1.0, "rule": "remove"` (read by both judges).
  Whoever reads `reach_mm` of a delivered network reads the old bound.
- **The names are the other way round between text and copy**: the text's `prune_reach` (1.0, the bound) is the copy's
  `dead_wide_reach`; the copy's `prune_reach` (0.5) is the text's `prune_small`. The text says so in its head; a port
  that copies `prune_reach = 0.5` out of the copy's parameters gets the old rule.
- **"the widest branch among them"** (text; and the function of 9.2 returns `widest_branch_mm`): the copy's record
  has no such entry (the prototype's `widest_branch_taken_out_mm` is gone from it). So no network of the copy says how
  near the bound its widest dead part came, which is the one number a reader of a bound wants.
- **"for what is saved the place and the width of every branch" left standing**: not in the copy's record (pieces, mm,
  by bed only), nor was it in the prototype's.
- **"counts the part beyond `prune_small` from the widths that the function returns"** (text; note for the port,
  point 3: "from the widths that `dead_branches` returns for every strand"): the function of 9.2 returns `strands`,
  `widest_branch_mm`, `left`, `left_length_mm`. It returns no width per strand or piece (specification 9.2, read by
  both judges). The port's builder, working from the two texts alone, cannot do what they say. Two ways that are
  exact: call the function twice on the same graph (reach 1.0 and reach 0.5) and take what goes in the first and not in
  the second (in the copy `small = dead & (was_across <= reach)` is exactly "what goes at 0.5"); or add the width of
  the branch per piece to the record of the function and say so in 9.2.
- **`prune_reach` <= `halo`**: the text makes it a rule of the parameters; the copy has no check (the builder says
  so). The port has to refuse the other case. And the sentence behind it ("with `prune_reach` <= `halo` the removal
  cannot take out of what is saved a part that a larger field would keep") holds only with room that the text does not
  name: section 3, A3.
- **Two sets of numbers for one thing in one text**: "Taken out of what is saved: 0.85 % ... 0.87 % ... 0.85 %" (the
  62 fields built) and, under 7.1, "0.79 % ... 0.84 % ... 0.85 % ... 0.76 %" (the census of 96). Both are said to be
  what they are; a reader of the amended step alone sees only the first.
- **What the note for the port does not say**: that the sentence of 7.2 is not the code; that the description's
  `reach_mm` is 0.5; that there is a third kind of dead part beside "on one node" and "on one place of an artery"
  (parts that hang on places of drawn veins only: section 2), which the removal now takes and which leaves drawn
  venules standing in a place without superficial capillaries; that a field can still hold a part wider than the
  bound, and that nothing in the pattern or in a data set refuses such a field (section 10).
