## 3. The reach (for 6.2): a sum, term by term

Nothing is removed after it is made, so there is no peel and its bound is 0. What decides a piece of the bed, and how far
from the piece each thing is read in the plane:

**A. The tissue alone (no reach inside the halo).** The layer model and the fibre axis; the wander (a noise at absolute
places); starting places, lengths, gaps and priorities (hashes of lattice cells); the rule of 1.3, which reads 1.75 mm and is
worked on the built box padded by 2.1 mm; tracing, which reads the fibre axis along the capillary (at most 0.35 mm each
way). All of it is the same in every box, exactly.

**B. The other beds** (what the bed reads of them is exact only as far as they are; their reach is the pattern's, 6.2).

| term | what is read | mm |
|---|---|---|
| the ear (1.10) | everything that makes a piece stand lies within the witness length along the bed, and every link of it within the debt in the plane | 0.45 (`ear`) |
| a link of that ear: a second link that touches it | the point of a link whose axis comes nearer than 2 w + g (10.4 um for a capillary lumen of 6.5 um) to it: both links are at most 0.12 mm long in the plane | 0.12 + 0.0104 + 0.12 = 0.2504 |
| the landing of that second link | nodes of the superficial bed within `link_reach` of its point | 0.12 |
| lumens about its way | a lumen of the superficial bed or between beds whose axis lies within its radius + w + g of the way | about 0.018 |
| **sum** | | **0.84** |

Every other reading of another bed is shorter and lies inside this sum: a capillary piece or a join against a vessel of
another bed (1.5b: the radius + w + g, about 0.02 mm); the 15 um that a landing keeps from the junctions of its vessel.
0.84 mm is at most the halo less 0.15 mm (0.85), which the interface asks of a generator. What the bed reads there is the
superficial bed AFTER its removal of dead branches, whose own rule reads 0.5 mm (6.2, `prune_reach`); the pattern holds
its beds by a measurement and not by a sum (6.2), and so the bed is held the same way: below.

**C. The drawn vessels** (the pattern hands the drawn pieces within 0.25 mm of the built box, that is 1.25 mm beyond what
is saved; they are not grown and are the same in every box that holds them).

| term | what is read | mm |
|---|---|---|
| a wall (1.5a), a drawn lumen about a join or a link | drawn pieces whose axis lies within r + 4 um (r + w + g) of the piece | r + 0.005, at most about 0.1 |
| the ear, where it hangs on ties | as in B; a tie counts next to nothing in the length of an ear | 0.45 |
| the pair of a place (1.8, item 2) | the other place of the stretch | 0.50 (`tie_pair`) |
| the roots that the other place finds | ends of drawn pieces within `tie_reach` | 0.18 |
| lumens about the way of that tie | a drawn lumen within r + w + g of the way | about 0.07 |
| **sum for a piece of a capillary or a join on the head** | | **1.20** |
| a piece of a tie, or of the tie of a tip: its own length on top | | 0.18 |
| **sum for a piece of a tie** | | **1.38** |

1.20 mm is inside the 1.25 mm that the pattern hands. 1.38 mm is not: FOR THE PIECES OF TIES THE SUM HOLDS ONLY IF THE
DRAWN PIECES ARE HANDED 0.40 MM BEYOND THE BUILT BOX (section 4, item 5). The worst case needs an ear of full length, a
pair at full distance and three ties at full length in one line; it was not met in a build (below).

**D. What has no bound and is said instead.** The flag "left standing on no way" of a vessel of another bed is the other
beds' and is read as it is given. A dead branch of another bed that is wider than the bound of their removal and that the
bed does not reach stays what the pattern made it (section 6, test 1 counts them).
