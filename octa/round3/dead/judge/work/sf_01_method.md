## 1. Who measured, what was built, how it was counted

**Two judges, one task.** The first judge of this stage worked from 11:56 to about 13:54 UTC and was cut with the
session; its queue ran on by itself to its end. I am the second judge and took over at 13:59 (coordinator's note of
13:57). Both are the same AI model; neither built the mend. What I measured or checked myself is said so; a number that
I took over from the first judge's records without measuring it again is marked "(first judge)". The records of both
are in one folder and were summed by one set of scripts, which I ran again at the end; every number below is read from
a record by a script, not typed from memory, except where a sentence says "by my reading".

**Nothing of the builder's was changed.** `judge/proto_0` is a copy of `octa/round3/combined/proto` (the prototype as
delivered), `judge/proto_m` a copy of `octa/round3/dead/build/proto` (the mended copy); both identical to their
sources by `diff` (first judge; again by me at 14:26 with `diff -rq`; the checksums are in `work/md5_proto_*.txt`). `judge/code_b` is the second judge of
round 3's measuring code, unchanged. Every compute was one process at a time under one lock, nice 15, one thread,
`( ulimit -v 4000000; timeout 900 ... )`.

**The states.** All of the stage's own states are WITHOUT a bed of the nerve fibre layer, as the task asks:

| name here | what it is | built by |
|---|---|---|
| BEFORE | the prototype as it is, bound 0.5 mm, no bed 0 | `proto_0` with one probe in the process: the function that lays round 1's bed lays nothing. The copy with `{"dead_wide": "leave"}` gives the same tables (held on three fields) |
| AFTER, also "order A" | the builder's frozen copy: bound 1.0 mm, no bed 0 | `proto_m` as it is |
| "order B" | round 1's bed laid first and staying in the graph of the removal, bound 1.0 mm | `proto_m` with `{"bed0": "before"}` (coordinator's note of 12:09) |
| DELIVERED | the prototype as delivered: round 1's bed in the graph, bound 0.5 mm | `proto_0` as it is |

**The eyes.** Judging eyes only for every number of sections 2 to 8: 6701, 6702, 6801 to 6804 (grown by earlier
judges, linked read-only) and 6921 to 6936 (grown by the first judge, one at a time, 9 to 12 s each). No number and no
rule was set by either judge on any eye. Shaping eyes were built only where a claim of the builder is about them
(section 9) and for the three delivered networks that the bytes are held against (section 7).

**How much of each eye was built** (the queues were cut to the clock; nobody should read more into a count):

| eyes | 3 mm at the fovea and 4 mm about (0.5, 0), BEFORE and AFTER | 6 mm at the fovea and 4.5 mm about the nerve head, BEFORE and AFTER | the 6 mm field DELIVERED and in order B; 3 and 4 mm in order B; gaps, holes, rows of the pattern | an odd 3 mm field about (0.137, -0.291) |
|---|---|---|---|---|
| 6701, 6702, 6801 to 6804 | yes | yes | yes | yes |
| 6921, 6922 | yes | yes | yes | no |
| 6923 to 6928 | yes | yes | no | no |
| 6929 to 6936 | yes | 6 mm: AFTER with the rows, BEFORE by the count on the built graph only (no file, no rows, no solve); the nerve head: NO | no | no |

**Three counts of "on no way", side by side. They are not the same thing.**

1. *The second judge of round 3's rows* (`r2wiring.both_sides`, `ends_and_islands`, called unchanged) on the saved
   files: vessels between junctions that are in no biconnected part with the tie between arteries and veins; a free end
   within 25 um of the edge of what is saved counts as joined to both sides. Counted in the field proper (the round's
   rule), and also over what is saved and over what is saved less a rim of 50 um.
2. *The judge's own count* (`code/own.py`, written by the first judge; read by me line by line): on the graph of the
   BUILT box as the build leaves it (after the removal and the ties of bare tips), with the last peel of blind ends done
   as the tables do it. Blocks by a search of its own (depth first without recursion, low points, a stack of edges; no
   graph library, none of the prototype's code). A piece counts for a region when its middle lies in it. The number of
   pieces of what is saved equals the rows of the file in every one of the builds (checked in every record). That
   search is held against the graph library by a second route: the first judge's function written from the amended
   text uses it and decides every piece as the copy does, which uses `networkx`, in every build where it was asked.
3. *By the solve* (the second judge of round 3's `flow_solve.py`, unchanged): vessels between junctions in the field
   proper that carry less than 1e-9 of the median flow of a capillary. No graph rule is in it. It does NOT see a part
   that hangs on drawn veins only: blood runs there from one venous place to another (section 2).

What the rows count "over what is saved" and my count on the built graph does not is in section 2.4.

**A fourth reading, of the rule itself** (`code/sj_left.py`, second judge, added at 15:36): a field is built as
always and the copy's own decision (`wire._decide`) is held in the process. Written down for every dead branch
wider than 0.5 mm in the built box: its width as the rule measures it (the diagonal of the box of a block with all
that hangs on it), what it hangs on, how much of it goes and how much is left standing; then the same function is
called again on the graph without the links that went, until nothing goes. No network is saved. This uses the
copy's own code on purpose: it says what the copy's rule measures and what it does when asked again, and nothing
else. «LEFT_N» builds: the 6 mm fields of «LEFT_F6N» judging eyes, the ten edge fields of section 8, and two fields
of shaping eye 6916 (the builder's own case). Table: `judge/work/sj_left.md`.
