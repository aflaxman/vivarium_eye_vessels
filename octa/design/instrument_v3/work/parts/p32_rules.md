
**The two rules for the count of looks (new in version 3; D17).** The formula above is the rule
`plus_one`: a lumen of height 2 h has 1 + 2 h / 5 looks under a fine pixel. A preset names its rule in
`looks_rule`, and every preset holds `plus_one`, with which the built core renders and with which every
number of every preset was set. The other rule, `at_least_one` (the continuity experiment's I1), gives a
lumen one look for every 5 um of its height and one at the least:

    phi  = h_k x max(1 / 5, 1 / (2 h))    if h > 10^-6,  else 1

so that the phi of the cells of a lumen sum to max(1, 2 h / 5): 1.3 looks for a capillary of 6.5 um where
`plus_one` has 2.3, 2.4 for a vessel of 12 um (3.4), 4 for 20 um (5), and 8 from 40 um on, where
`plus_one` reaches 8 at 35 um. One consequence was found by the continuity check and belongs to the
rule: with a limit of 8 looks, vessels of 35 to 40 um no longer stop the beam under `at_least_one`, and
under the axis of a vessel of 40 um a deeper slab can hold up to 0.74 V of in situ signal; T-A10 and
T-A19 are measured again for a preset that takes this rule. Everything else of this section is the same under both rules; `raster.
occupancy` takes the rule as `looks_rule` (package C), the scene passes the preset's, and with `plus_one`
every array is what it is today. Which rule is right is open, and 3.7 and 3.15 say what is known; a
preset moves from one to the other only through the fit of 4.3, because its speckle, its limit of looks
and its overlap constant were set with the rule it has.

**As built: pieces.** A vessel is drawn piece by piece, and where two pieces of one vessel meet, each
writes the cells under its end: `looks` takes the larger value in each cell, so under the axis of a
vessel made of pieces of 10 um the looks of its cells sum to a little more than 1 + 2 h / 5: 2.307 for
6.5 um (2.30), 5.2 for 20 um (5), 13.6 for 60 um (13), 21.8 for 100 um (21). T-R2 is therefore held on
vessels of one piece, and T-A9, which reads plateaus, on vessels of pieces of 10 um as a network has
them. A piece that stands upright (both ends at one place of the plane) is drawn as a disc at the depth
of its start.
