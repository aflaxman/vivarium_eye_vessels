## 3. The candidates, each measured before one was chosen (task 3)

All on the graph without bed 0. The fields: the 96 of the census for (a); for (b), (c) and (d) the nine cases, each in
a field that holds it whole with at least 1.2 mm round it (3 mm about its own middle, `code/q_caseflow.sh`,
`caseflow/`), because a case at the edge of what is saved has its blood cut by the solve (below). Blood is the second
judge's solve, run unchanged (`flow_solve.py`): red-cell speed per piece, by length.

### (a) A larger reach

The prototype's rule with another bound, computed in the census run itself from one tree of blocks per field
(`code/cand_a_table.py`, `work/cand_a.json`):

| bound mm | fields of 96 with something left in what is saved | left: vessels; mm | taken out of what is saved, sum of 24 fields of 3 / 4 / 6 mm / disc (mm) | of it more than with 0.5 mm | saved pieces decided otherwise with the graph cut 0.3 mm inside the built box (a halo of 0.7 mm) | cut 0.5 mm inside (a halo of 0.5 mm) |
|---|---|---|---|---|---|---|
| 0.35 | 66 | 824; 77.6 | 187.7 / 322.2 / 626.6 / 270.1 | -9.3 / -11.3 / -24.5 / -4.8 | 0 in every field | 0 in every field |
| 0.5 (as delivered) | 17 | 333; 27.6 | 197.1 / 333.5 / 651.1 / 274.9 | | 0 | 0 |
| 0.75 | 0 | 0; 0 | 201.2 / 341.0 / 661.5 / 280.5 | 4.1 / 7.5 / 10.4 / 5.6, all but 0.2 mm of the superficial bed | 0 | 52 pieces in one disc field, up to 0.14 mm inside what is saved |
| 1.0, 1.5, 2.0, none | 0 | 0; 0 | the same | the same | 0 | 143 pieces in one 3 mm field (0.31 mm inside) and the 52 |

- **Left on no way:** nothing in any of the 96 fields from 0.75 mm on.
- **Taken out:** 27.6 mm more in 96 fields than now (the nine branches as far as each field holds them), 0.016 % of the
  length not drawn in what is saved. Nothing is added.
- **Blood:** nothing is made live, so nothing new can stand.
- **The reach as a sum:** the rule reads a branch of at most the bound, the node it hangs on and the fact that nothing
  else joins it: the bound, and nothing beyond it. A part that is dead only because the graph ends holds a place where
  the graph ends, so with a bound b it lies within b of the edge of the graph: with b at most the halo it cannot lie in
  what is saved. Measured on the graph cut inside the built box: with 0.7 mm of halo left no piece of what is saved is
  decided otherwise in 96 fields, whatever the bound, also with none; with 0.5 mm left a bound of 0.75 mm decides 52
  pieces otherwise in one field, 0.64 mm from the edge of the graph, and a bound of 1.0 mm or none 143 more in another,
  0.81 mm from it. So the rule with a bound of 1.0 mm is seen to reach 0.81 mm of its 1.0 (the delivered bound: 0.3
  to 0.4 mm of its 0.5, by the specification). Section 5 has the builds with smaller halos.
- **A1, cost:** section 5, on real builds; the cost is that of the delivered rule (one tree of blocks).

### (b) A join to a live vessel on the missing side

Built in the copy (`proto/wire.py`: `_joins`, `_decide`, `POLICIES`; `dead_wide` "join"). A dead branch wider than 0.5
mm and at most 1.0 mm gets a join at every end of its core (the vessels that the old rule would leave standing), at
the node farthest from where it hangs, and further joins while a node is 0.3 mm from every join made; what is still on
no way after that goes. Four kinds of join were measured. Every one of them puts all nine cases on a way by the graph
(judge B's rows: 0 vessels on no way in the field proper in every one of the nine fields under every policy). The
question was the blood.

First on eye 6911 (4 mm and 6 mm fields; the bed's mean speed there is 1.6 to 2.1 mm/s):

| what the join leads to | the first part (it hangs by a capillary between beds) | the second part (it hangs on a junction of its own bed) |
|---|---|---|
| "other": a capillary to a live node of ANOTHER BED | 0.05 mm/s in both together, all of their length below a tenth of the bed's mean | |
| "sides": a vessel from the DRAWN ARTERY beside it (wall within 80 um) | 18.8 mm/s (quartiles 7.6, 13.6, 26.6); 32 mm/s in the join | cut by the edge of what is saved in that field |
| "under": ITS OWN BED, by the prototype's capillary under an artery made at the end of the part | 1.83 mm/s (0.55, 1.35, 2.60); 11 % below 0.2 mm/s | 0.035 mm/s; with three such joins 0.013 mm/s |
| "vein": a vessel to the DRAWN VEIN that crosses it | 0.17 mm/s | 0.092 mm/s |

Then policy "lack" (the bed that the branch lacks: its own bed under the artery if it hangs on another bed, another bed
if it hangs on its own) on all nine cases:

@@joins_lack@@

Policy "both" (a join to its own bed AND a capillary to another bed at every end): 6002 0.45, 6003 0.004, 6004 1.14,
6005 4.5, 6904 0.20, 6906 0.25, 6911 1.16 and 0.061, 6912 3.8 mm/s; the same 58 % of the length below a tenth
(`design_parts/joins_both.md`).

- **Left on no way:** nothing, by the graph.
- **Added:** 2 to 5 capillaries per case, 0.03 to 0.21 mm each; made live 14.3 mm in the nine cases.
- **Blood: it runs in five parts and all but stands in three of the four large ones** (eye 6003, eye 6904, the second
  of eye 6911: 0.07, 0.2, 0.06 mm/s where their bed has 1.6 to 2.3). 58 % of all that was made live runs below a tenth
  of its bed's mean. That is the fault of "revive" over again: on a way by the rule, and no blood.
- **Why:** a part that sleeves cut off lies in tissue that no feeding pathway enters. In the box of the second part of
  eye 6911 the intermediate and the deep bed of the DELIVERED pattern run at 0.16 and 0.11 mm/s (their beds: 0.83 and
  0.75), under eye 6003 at 0.22 and 0.20: the cell is quiet in all three beds, and every place a capillary can lead to
  has nearly the pressure of the place where the part hangs. Where the part hangs on one bed and the join leads to
  another that is fed from elsewhere (the first part of eye 6911) blood runs like the bed's.
- **A1:** the rule's own check (the same rule on the graph cut 0.3 mm inside) has 0 pieces and 0 joins decided
  otherwise in every case field. Not held against another field with `same_tissue.py`: set aside before that.
- **Reach as a sum:** the bound of the branch (1.0 mm), the join (sleeve up to 0.2 mm, 12 um beyond it, 50 um to the
  nearest node: 0.26 mm), and the liveness of the node it lands on.
- **Cost:** one more tree of blocks per round of joins (two or three rounds): 14 to 22 s for the 4 mm field of eye
  6911 where the delivered rule takes 14 s.

### (c) A mend of the step that makes such branches

The step is the seam. The prototype has a switch for it, off as delivered: `under_artery_every`, one capillary of the
superficial bed under an artery with a sleeve at hashed nodes, about one per 0.8 mm. Each case built with it (last but
one column of the table of section 2): **six of nine are no longer wider than 0.5 mm** (0 to 1.2 mm of the case's box
stay on no way and go as small branches), **three stay as they are** (eye 6002 and both parts of eye 6911, 2.0, 3.3
and 2.9 mm). A hashed rule lowers the number of cases; it cannot keep a rule that says "every". The builders of the
pattern set this switch aside for two other rows (the bed held together no better; 0.102 of the plateau within 20 um
of the wall of arteries of 20 to 30 um, where at most 0.10 is asked: the combined design, section 0); I did not
measure those again. Made only where the removal finds a dead part, the same capillary is the join "under" of (b).

### (d) What the cases suggest besides: a feed from the artery

The cases are cells without a feeding pathway. Policy "feed": vessels from the drawn artery beside the part (wall
within 80 um), one at every end and one more every 0.15 mm, and capillaries to another bed:

@@joins_feed015@@

Blood runs in all nine and stands nowhere, and it runs 3 to 12 times too fast; the beds below are carried along (under
the second part of eye 6911 the intermediate bed goes from 0.16 to 1.42 mm/s, the deep from 0.11 to 1.24; under eye
6904 from 0.68 and 0.77 to 2.2 and 2.6). The reason is the solve's reading, not anatomy: it gives every arterial root
the demand of all tissue nearer to it than to another root, and a root where the pattern has none takes a wide cell
(770 pL/s through one precapillary arteriole in eye 6911). Whether such a cell should have a pathway, and how much
blood it gets, is a question for the plan of the solve (specification 5.4, which is owed) and for the rule "no place
inside a sleeve". It is not built further here.

### The choice

**(a) with a bound of 1.0 mm.** It is the only candidate that keeps rule A4 and leaves no vessel standing without
blood that it put there; it adds nothing; it is one number in a function that the port carries anyway. Joins of
capillaries (b) keep the rule by the graph and fail it in substance in three of the four large cases; feeds from the
artery (d) bring blood at several times the speed of the bed and change what the solve is given; the hashed switch
(c) leaves three of nine. What (a) costs is said in section 6: the dead parts go, and with them 2.0 to 3.3 mm of the
superficial bed in a place between arteries (written before the gaps were measured: section 6.3 and 6.4 show that
the larger cost is the order in which the bed of the nerve fibre layer is laid, and that round 1's bed did carry
blood into the two wide parts of eye 6911).

**Why 1.0 mm.** Set on the 96 fields of eyes 6001 to 6008 and 6901 to 6916: the widest dead branch with a piece in
what is saved is 0.71 mm, and from 0.75 mm on nothing is left; the two of the judges' eyes are 0.69 and 0.76 mm (read
from their report; I did not build those eyes, so this is unverified by me). 0.75 mm would leave the next eye's 0.8 mm standing; the tail falls about threefold per
0.1 mm, so about one field in a thousand should hold a branch wider than 1.0 mm (an extrapolation from 21 branches
between 0.5 and 0.8 mm in 96 fields, not a measurement). And 1.0 mm is the halo: a dead branch that reaches what is
saved and is at most as wide as the halo lies whole in the built box; a wider bound would let the rule take out parts
that the box cuts.
