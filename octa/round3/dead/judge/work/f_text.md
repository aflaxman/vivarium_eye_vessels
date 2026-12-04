## 7. The text against the code (task 4)

### 7.1 Built as written, do three fields have the delivered bytes? Yes, three of three

The amended step 11 was written out by me as a function with the signature of specification 9.2
(`code/text_rule.py: dead_branches(n, a, b, may_go, stays, drawn_node, vtype, x, y, reach)`), from the amended text and
from the specification's words for a junction and a strand (3.1, step e), with my own block search and none of the
prototype's code. It was put in the place of the copy's decision (a probe: `wire._decide` returns my pieces) and three
fields that the builder delivered were built with it (`rec/cols`, `work/c_tables.md`):

| field (the builder's network) | the copy as it is, fresh process, hash seed 7 | my function from the text, reading "edge" | my function, reading "alone" (the amended sentence) | the UNCHANGED prototype, its own function at 1.0 mm, my probe "no bed 0" |
|---|---|---|---|---|
| eye 6001, 3 mm at the fovea | the delivered bytes (md5 of node table, segment table, layer file) | the delivered bytes | the delivered bytes | node table and layer file the same bytes; segment table the same in every shared column (the copy has the column `mended` more) |
| eye 6002, 3 mm at the fovea | the delivered bytes | the delivered bytes | the delivered bytes | the same |
| eye 6001, 6 mm at the fovea | the delivered bytes | the delivered bytes | the delivered bytes | the same |

And on every one of the 88 builds of phase A and the builds of phase B where it was asked, the decision was made a second
and a third time on the same graph by my function and held against the copy's piece by piece (section 7.2).

So the builder's claims "the prototype's own rule with one number changed", "the same decision as `wire._no_blood` with
reach 1.0" and "with its two switches back the copy builds the delivered networks" (held here on eye 6002 at 3 mm against
the prototype as delivered: node table the same bytes, every shared column of the segment table equal) ARE REPRODUCED.

### 7.2 One sentence of the amended text is not the code: "a strand with a free end is a branch by itself"

The amendment adds to the sentence of version 3 ("A strand that is a loop on one node, or a ring without a junction, is a
branch by itself") the words "**or a strand with a free end** ..., with the box of its own nodes". In the code
(`sprout.chains`, which the removal calls) a node with one piece is an end of its strand, so a strand with a free end has
two different ends, is an edge of the graph and a block of one edge; its own branch is itself (so far the sentence
holds), **but it hangs on the block of its other end and its box widens that branch**. What follows from it:

- A hand-made graph (`code/jd_test31.py`, `rec/test31.json`): a net 0.95 mm across that hangs on one node, with a strand
  with a free end that reaches 0.3 mm beyond it. By the copy's `_decide` and by the prototype's `_no_blood` at 1.0 mm
  **the net is left standing** (its branch is wider than the bound) **and the strand goes**; what is left is a dead net
  of 0.95 mm. By the sentence as written both go. (The two graphs that the amendment adds to test 31, a net of 0.8 mm and
  one of 1.2 mm with a small net on it, come out as the text says, by all four: the copy, the prototype's function, and
  my function in both readings.)
- On real graphs, piece by piece on the same graph (my function in the reading "edge": 0 pieces decided otherwise in
  every build; in the reading "alone", pieces decided otherwise): see the table of section 7.4.
- It is also WHY SMALL DEAD PARTS STOOD under the old bound: a part of 0.14 mm on three places of drawn veins and an
  island of 0.39 mm in eye 6927, both far under 0.5 mm. Their branches were wider than 0.5 mm with their strands with a
  free end, were left standing with them, and the last peel of the tables then took those strands. The same can leave a
  dead part of under 1.0 mm standing after the mend; I did not see it at 1.0 mm in any field.

For the port this matters because the checkpoint holds bytes: the code is what the fixtures are made of, so **the
sentence has to go back to version 3's wording**, and test 31 should get the graph above (a net under the bound with a
strand with a free end beyond it: by the code the net stays), so that nobody "mends" the function to the sentence. If the
owner wants the sentence instead (it is the cleaner rule: a twig that goes anyway should not save the net it hangs on),
that is a change of the rule and of the bytes, and it belongs to its own decision.

### 7.3 The record and the port's note

- **`reach_mm`.** The text (1.3): "`reach_mm` is 1.0". The description of every network of the copy, the eight delivered
  ones among them, says `"reach_mm": 0.5, "wide_reach_mm": 1.0, "rule": "remove"`. Whoever reads `reach_mm` of a
  delivered network reads the old bound.
- **The names are the other way round between text and copy**: the text's `prune_reach` (1.0, the bound) is the copy's
  `dead_wide_reach`; the copy's `prune_reach` (0.5) is the text's `prune_small`. The text says so in its head; a port
  that copies `prune_reach = 0.5` out of `beds.PARAMS` of the copy gets the old rule. A.2 of the amendment is right.
- **"the widest branch among them"** (text, and the function of 9.2 returns it): the copy's record has no such entry
  (`widest_branch_taken_out_mm` of the prototype is gone).
- **"for what is saved the place and the width of every branch" left standing**: not in the copy's record (pieces, mm,
  by bed only); it was not in the prototype's either.
- **"counts the part beyond `prune_small` from the widths that the function returns"** (text, and the builder's note for
  the port, point 3: "from the per-strand widths the function returns"): the function of 9.2 returns `strands`,
  `widest_branch_mm`, `left`, `left_length_mm`. It returns no width per strand or piece. The port's builder, working
  from the two texts alone, cannot do what they say. Two ways that need no new return value, both exact: call the
  function twice on the same graph (reach 1.0 and reach 0.5) and take what goes in the first and not in the second (in
  the copy `small = dead & (was_across <= reach)` is exactly "what goes at 0.5"); or add the width of the branch per
  piece to the record of the function and say so in 9.2.
- **`prune_reach` <= `halo`**: the text makes it a rule of the parameters; the copy has no check (the builder says so).
  The port has to refuse the other case.
- **What the note for the port does not say**: that the sentence of 7.2 is not the code; that the description's
  `reach_mm` is 0.5; that there is a third kind of dead part beside "on one node" and "on one place of an artery": parts
  that hang on places of drawn veins only (section 2.3), which the removal now takes and which leave drawn venules
  standing in a place without superficial capillaries.
