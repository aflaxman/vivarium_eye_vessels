### 4.2 One part by hand: eye 6803, the patch about (1.5, 2.0) mm

Built by me: eye 6803, 4 mm about (0.5, 0), under G and under A (the stage's field for this part). My matching gives the stage's part: 5.9937 mm of superficial bed in 568 pieces, centre of length (1.495, 2.014) mm, bounding box 0.7781 mm in the diagonal (0.69 mm across), 2.22 mm from the fovea at its nearest.

**Which pieces join it to the rest under G** (every piece that touches one of its nodes and is not one of its own):

| kind of piece | pieces | lumen | what the solve gives them |
|---|---|---|---|
| links of the mended bed (role 11, "capillary between the nerve fibre bed and the superficial bed", labelled between beds) | 39 | 5.4 to 9.0 um | 31 carry blood INTO the patch, 271.8 pL/s together (the largest two 41.6 and 40.9 pL/s); 8 carry blood OUT, 20.5 pL/s together. The pressure across a link is 0.001 to 0.25 mmHg |
| pieces of a DRAWN VENULE (role 0, vein) at 12 of its nodes | 23 | 11.7 to 15.3 um | not in the solve; they are where the blood leaves: 271.8 - 20.5 = 251.3 pL/s go into the venule at the nodes of the patch, which hold the venous pressure (22.5 mmHg; the patch lies at 22.5 to 33.4 mmHg, median 24.5) |
| pieces of its own bed that both orders hold, pieces of bed 0, anything else | 0 | - | - |

So the blood has to pass: drawn artery, the bed of the nerve fibre layer, a link, the patch, the drawn venule on whose twigs the patch sits. The patch is not a loop that hangs off the bed and returns to it: it is the superficial bed about a venule with no way from an artery except down through the links. Without the bed it has venous roots and no arterial one, which is why the removal takes it under A (the removal's judge lists the same part as hanging "on places of drawn veins only").

**What the solves give the patch:**

| | bed's mean speed, mm/s | the patch over the bed's mean | of its length below a tenth of the bed's mean | blood through it, pL/s | median flow of a superficial capillary, pL/s |
|---|---|---|---|---|---|
| the second judge's solve (its saved flows, read by my code) | 1.411 | 0.241 | 0.429 | 271.8 in | 11.9 |
| my solve, T1 (the same treatment, my own program) | 1.411 | 0.241 | 0.429 | 271.8 in (20.5 out through links, the rest into the venule) | 11.9 |
| my solve, T2 (pressure of the arterial tree given at the arterial roots, no inflow given) | 1.152 | 0.254 | 0.405 | 232.2 in (16.5 out through links) | 10.0 |
| the stage's findings | - | 0.24 (0.2418) | 0.4291 | - | - |

The two programs agree in every piece that is not drawn of this field (correlation of the logarithm of the flow 1.0000, median of the ratio 1.0000; the 39 links to four digits each). They were written apart from the same description of the law and of the boundary, so this says that the second judge's solve does what its head says; it does not say that the boundary is right. Quantiles of the speed of the patch's pieces over the bed's mean (T1): 5 % 0.011, 25 % 0.046, median 0.137, 75 % 0.30, 95 % 0.76.

**What I make of it.** The stage's numbers for this part stand (0.24 of the bed's mean, 43 % of its length below a tenth, 39 links, no piece of its own bed). Its words do not quite: the patch does not hang "on links and nothing else", it hangs on links AND on its own drawn venule, into which nine tenths of its blood leave; the script does not look at drawn vessels (4.1, point 4). And "all but stands" is true of two fifths of its length, not of the patch: it carries 272 pL/s, the flow of about 23 median superficial capillaries, in 6 mm of bed.
