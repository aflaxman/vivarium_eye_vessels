## 1. What was built, and how it was counted

**Nothing of the builder's was changed.** `judge/proto_0` is a copy of `octa/round3/combined/proto` (the prototype as
delivered; identical by `diff`), `judge/proto_m` a copy of `octa/round3/dead/build/proto` (the mended copy; identical by
`diff`). `judge/code_b` is the second judge's code (`octa/round3/judging/anatomy_b/code`), unchanged. My own tools are in
`judge/code`. Every build is one process (`( ulimit -v 4000000; timeout 900 nice -n 15 ... )`, one at a time under one
lock, one thread).

**The states.** All of the stage's own states are WITHOUT a bed of the nerve fibre layer:

| name here | what it is | built by |
|---|---|---|
| BEFORE | the prototype as it is, bound 0.5 mm, no bed 0 | `proto_0` with ONE probe in the process: the function that lays round 1's bed (`field._radial_capillaries`) lays nothing. (The copy with `{"dead_wide": "leave"}` gives the same tables: held on three fields.) |
| AFTER, also "order A" | the builder's frozen copy: bound 1.0 mm, no bed 0 | `proto_m` as it is |
| "order B" | round 1's bed laid first and staying in the graph of the removal, bound 1.0 mm | `proto_m` with `{"bed0": "before"}` (coordinator's note of 12:09) |
| DELIVERED | the prototype as delivered: round 1's bed in the graph, bound 0.5 mm | `proto_0` as it is |

**The eyes.** Judging eyes only for every number of sections 2 to 8: 6701, 6702, 6801 to 6804 (grown by earlier judges,
linked read-only) and 6921 to 6936 (grown here, one at a time, 9 to 12 s each). No rule and no number was set by me on any
eye: I shaped nothing. Shaping eyes were built only where the builder's own claim is about them (section 9) and for the
three delivered networks that the bytes are held against (section 7).

**How much of each eye was built (said plainly, because the queues were cut to the clock):**

| eyes | 3 mm at the fovea and 4 mm about (0.5, 0), BEFORE and AFTER | 6 mm at the fovea and 4.5 mm about the nerve head, BEFORE and AFTER | the 6 mm field DELIVERED and in order B; 3 mm and 4 mm in order B; gaps, holes, rows of the pattern | an odd 3 mm field about (0.137, -0.291) |
|---|---|---|---|---|
| 6701, 6702, 6801 to 6804 | yes | yes | yes | yes |
| 6921, 6922 | yes | yes | yes | no |
| 6923 to 6928 | yes | yes | no | no |
| 6929 to 6936 | yes | NO | no | no |

**Three counts of "on no way", beside each other, and they are not the same thing.**

1. *The second judge's rows* (`r2wiring.both_sides`, `ends_and_islands`, called unchanged from `code/jd_rows.py`) on the
   saved files: vessels between junctions that are in no biconnected part with the tie between arteries and veins; a cut
   end at the edge of what is saved counts as joined to both sides. Counted in the field proper (the round's rule), and
   also over what is saved and over what is saved less a rim of 50 um (the way of the judge of the mended bed).
2. *My own count* (`code/own.py`): on the graph of the BUILT box as the build leaves it (after the removal and the ties
   of bare tips), with the last peel of blind ends done as `assemble.tables` does it, so that what is counted is what a
   file can hold. Blocks by a search of my own (depth first without recursion, low points, a stack of edges; parallel
   edges told apart by their numbers); no graph library and none of the prototype's code. A piece counts for a region
   when its middle lies in it, as the tables are cut; the number of pieces of what is saved equals the rows of the file in
   every build (checked in every record). A self-test on a graph drawn by hand passes. This count has no cut ends: it
   knows what the built box holds beyond the saved edge.
3. *By the solve* (`code/jd_flowstat.py` on the second judge's `flow_solve.py`, unchanged, its case A): vessels between
   junctions in the field proper that carry less than 1e-9 of the median flow of a capillary. This needs no graph rule.
   It does NOT see a part that hangs on drawn veins only: blood runs there from one venous place to another (section 2.3).

A correction of my own on the way (log, 12:13): my first hand-made graph expected a strand between two places of arteries
to be dead when one of the places also carries a live vessel. By the rule it lies on a way (a way may pass a drawn node),
and my search said so; the expectation was wrong and was corrected before any count was made.
