# The mended removal of what lies on no way (specification 3.2, step 11): findings of the judges

Stage "dead" of round 3, 4 December 2026. Judged: `octa/round3/dead/build/` (design.md, spec_step11_amended.md,
proto/, networks/). Two judges, the same AI model, neither of whom built the mend: the first from 11:56 to about
13:54 UTC, the second (who writes this) from 13:59. No real picture was opened; no ROSE data; no composite score:
every number stands by itself.

## 0. In short

**The mend is the prototype's own rule with one number changed: a dead branch goes when it is at most 1.0 mm across
(0.5 mm before); built without a bed of the nerve fibre layer in its graph. It does what it says on eyes that nobody
had built with it, and it is fit to carry over with the faults named below.**

1. **The fault** (section 2). Before the mend 7 of the 22 judging eyes hold vessels on no way in what one of their
   fields saves, in dead branches 0.51 to 0.76 mm across by the rule's own measure: 12 vessels (1.0 mm) in the field
   proper of 2 of 22 fields of 3 mm, 132 vessels (11.0 mm) in 5 of 22 of 4 mm, 256 vessels (21.5 mm) in 5 of 14 of
   6 mm by the rows; three islands at 6 mm (one of them at 3 and 4 mm too), no blind end. After the mend: 0 vessels
   on no way, 0 blind ends, 0 islands in the field proper of all 86 fields of the 22 eyes (3 mm, 4 mm about (0.5, 0),
   6 mm, the nerve head for 14 eyes, an odd field for 6) by the rows, and nothing in what is saved of any of
   177 builds by a count of the judges' own on the built graph. By the solve 8 vessels of 7 eyes carry nothing,
   the same before the mend: the solve's reading, not the network's (section 2.5).
2. **The rules** (section 3). A1 kept: 105 comparisons of two fields, each both ways, 11.2 million pieces, none
   without the same piece, lumen or label. A2 kept: the same bytes from fresh processes with other hash seeds, six
   fields. A3 kept at the halo of 1.0 mm, with no room to spare: the stated sum holds by 0 to 0.07 mm and rests on a
   pad that the text does not name. A4 kept in every field built, by a bound and not by the rule: the widest dead
   branch in what a field saves is 0.76 mm in the macular fields and 0.88 mm in a field at the edge of the fine
   tissue. A5 kept: a 3 mm field in 11.2 s and 365 MB in the median, a 6 mm field in 23.6 s and 578 MB; the mend adds nothing to either.
3. **What it costs** (sections 4 and 5). The bound takes the dead parts and nothing else: 7.5 / 18.8 / 29.4 mm of
   22 fields of 3 / 4 / 6 mm, in 5 / 6 / 7 of them, superficial bed but for 0.3 mm; no other piece, lumen or label
   moves; the two deeper beds are the same to the last digit. It adds three ties in 2 eyes (0.07 and 0.13 mm). It leaves holes in the
   superficial bed: in the two eyes with the widest parts the largest gap of the field (297 and 311 um across where
   8 and 29 um stood), in one of them two drawn venules alone in a strip of 0.9 by 0.3 mm. Seen through a device's
   slab the holes are not of the kind that the published numbers of healthy eyes exclude; seen in the superficial
   bed alone they are holes.
4. **The text is not the code in one sentence and in four entries of the record** (section 7). Built as written,
   three fields have the delivered bytes. But "a strand with a free end is a branch by itself" is not what the code
   does (it widens the branch it hangs on), and the rule is not a fixed point: in both builds in which it left
   anything standing (the halo of an edge field; the builder's own case) what it left is narrower than the bound
   (0.81 and 0.77 mm across) and the same rule asked again takes all of it. The record says `reach_mm` 0.5, has no
   widest branch, and the port is told to count from widths that the function does not return.
5. **New faults** (section 10), the first of them the one that matters: the rule is a bound; of a branch that is
   wider than 1.0 mm with all that hangs on it a part stays and is only counted; one field at the rim of the fine
   tissue holds such a branch (1.51 mm) 0.12 mm outside what it saves, one of 0.88 mm lies in what an edge field
   saves, and nothing refuses a field whose record says that something is left. The builder's own case of a part
   left standing is the edge of a box: a field that holds the place leaves nothing there.
6. **The two orders** (section 6, for the coordinator's note of 12:09): both leave nothing on no way; the frozen
   order takes 0.3 % of the superficial bed of a 3 mm field and 1.3 % of a 6 mm field that round 1's bed carried;
   half of that length runs below a tenth of its bed's speed when it is kept (one of the two wide parts runs like
   its bed, the other at 0.3 of it). With the bed that is to come the other order is not on offer: its pieces stand
   only between vessels that already lie on a way. Order A, as frozen.
7. **Not checked**: section 12. Above all: nothing was built with the mended bed.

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
else. 34 builds: the 6 mm fields of 22 judging eyes, the ten edge fields of section 8, and two fields
of shaping eye 6916 (the builder's own case). Table: `judge/work/sj_left.md`.

## 2. The fault, before and after the mend, without the bed of the nerve fibre layer (task 1)

BEFORE: the prototype as it is, bound 0.5 mm. AFTER: the builder's frozen copy, bound 1.0 mm. "Rows": the wiring
rows of the second judge of round 3, in the field proper. "Count on the built graph": the judge's own count (section
1). "Without flow": by the solve. A dash: not measured (for eyes 6929 to 6936 the 6 mm field before the mend has no
file, so no rows and no solve). Per eye: `judge/work/fault_tables.md` and `judge/work/tables.md`.

**3 mm at the fovea**

| eyes | fields | BEFORE: rows, field proper: fields with a vessel on no way; vessels; mm | BEFORE: count on the built graph, what is saved: fields; pieces; mm | BEFORE: islands with length in the field proper; blind ends; vessels without flow (solve) | AFTER: rows, field proper: vessels; mm; blind ends; islands with length in the field proper | AFTER: count on the built graph: pieces in the field proper / in what is saved / in the built box | AFTER: vessels without flow (solve) |
|---|---|---|---|---|---|---|---|
| 6701 | 1 | 1; 9; 0.672 | 1; 147; 1.535 | 1; 0; 9 | 0; 0.000; 0; 0 | 0 / 0 / 0 | 0 |
| 6801 | 1 | 0; 0; 0.000 | 1; 34; 0.386 | 0; 0; 0 | 0; 0.000; 0; 0 | 0 / 0 / 0 | 0 |
| 6803 | 1 | 0; 0; 0.000 | 1; 37; 0.423 | 0; 0; 0 | 0; 0.000; 0; 0 | 0 / 0 / 0 | 0 |
| 6702, 6802, 6804 | 3 | 0; 0; 0.000 | 0; 0; 0.000 | 0; 0; 0 | 0; 0.000; 0; 0 | 0 / 0 / 0 | 0 |
| 6921 to 6928 | 8 | 1; 3; 0.338 | 2; 504; 5.150 | 0; 0; 0 | 0; 0.000; 0; 0 | 0 / 0 / 0 | 0 |
| 6929 to 6936 | 8 | 0; 0; 0.000 | 0; 0; 0.000 | 0; 0; 1 | 0; 0.000; 0; 0 | 0 / 0 / 0 | 1 |
| **ALL** | 22 | 2; 12; 1.010 | 5; 722; 7.494 | 1; 0; 10 | 0; 0.000; 0; 0 | 0 / 0 / 0 | 1 |

**4 mm about (0.5, 0)**

| eyes | fields | BEFORE: rows, field proper: fields with a vessel on no way; vessels; mm | BEFORE: count on the built graph, what is saved: fields; pieces; mm | BEFORE: islands with length in the field proper; blind ends; vessels without flow (solve) | AFTER: rows, field proper: vessels; mm; blind ends; islands with length in the field proper | AFTER: count on the built graph: pieces in the field proper / in what is saved / in the built box | AFTER: vessels without flow (solve) |
|---|---|---|---|---|---|---|---|
| 6701 | 1 | 1; 15; 1.535 | 1; 147; 1.535 | 1; 0; 15 | 0; 0.000; 0; 0 | 0 / 0 / 0 | 0 |
| 6801 | 1 | 1; 17; 1.126 | 1; 442; 4.651 | 0; 0; 17 | 0; 0.000; 0; 0 | 0 / 0 / 0 | 0 |
| 6803 | 1 | 1; 34; 2.774 | 1; 558; 5.878 | 0; 0; 0 | 0; 0.000; 0; 0 | 0 / 0 / 0 | 0 |
| 6702, 6802, 6804 | 3 | 0; 0; 0.000 | 0; 0; 0.000 | 0; 0; 0 | 0; 0.000; 0; 0 | 0 / 0 / 0 | 0 |
| 6921 to 6928 | 8 | 2; 66; 5.574 | 2; 583; 5.996 | 0; 0; 33 | 0; 0.000; 0; 0 | 0 / 0 / 0 | 1 |
| 6929 to 6936 | 8 | 0; 0; 0.000 | 1; 70; 0.774 | 0; 0; 3 | 0; 0.000; 0; 0 | 0 / 0 / 0 | 3 |
| **ALL** | 22 | 5; 132; 11.009 | 6; 1800; 18.834 | 1; 0; 68 | 0; 0.000; 0; 0 | 0 / 0 / 0 | 4 |

**6 mm at the fovea**

| eyes | fields | BEFORE: rows, field proper: fields with a vessel on no way; vessels; mm | BEFORE: count on the built graph, what is saved: fields; pieces; mm | BEFORE: islands with length in the field proper; blind ends; vessels without flow (solve) | AFTER: rows, field proper: vessels; mm; blind ends; islands with length in the field proper | AFTER: count on the built graph: pieces in the field proper / in what is saved / in the built box | AFTER: vessels without flow (solve) |
|---|---|---|---|---|---|---|---|
| 6701 | 1 | 1; 15; 1.535 | 1; 147; 1.535 | 1; 0; 15 | 0; 0.000; 0; 0 | 0 / 0 / 0 | 0 |
| 6801 | 1 | 1; 59; 4.651 | 1; 442; 4.651 | 0; 0; 59 | 0; 0.000; 0; 0 | 0 / 0 / 0 | 0 |
| 6803 | 1 | 1; 77; 5.878 | 1; 558; 5.878 | 0; 0; 0 | 0; 0.000; 0; 0 | 0 / 0 / 0 | 0 |
| 6702, 6802, 6804 | 3 | 0; 0; 0.000 | 0; 0; 0.000 | 0; 0; 0 | 0; 0.000; 0; 0 | 0 / 0 / 0 | 0 |
| 6921 to 6928 | 8 | 2; 105; 9.411 | 2; 908; 9.411 | 2; 0; 74 | 0; 0.000; 0; 0 | 0 / 0 / 0 | 3 |
| 6929 to 6936 | 8 | - | 2; 745; 7.951 | -; -; - | 0; 0.000; 0; 0 | 0 / 0 / 0 | - |
| **ALL** | 22 | 5; 256; 21.475 | 7; 2800; 29.426 | 3; 0; 148 | 0; 0.000; 0; 0 | 0 / 0 / 0 | 3 |

**4.5 mm about the nerve head**

| eyes | fields | BEFORE: rows, field proper: fields with a vessel on no way; vessels; mm | BEFORE: count on the built graph, what is saved: fields; pieces; mm | BEFORE: islands with length in the field proper; blind ends; vessels without flow (solve) | AFTER: rows, field proper: vessels; mm; blind ends; islands with length in the field proper | AFTER: count on the built graph: pieces in the field proper / in what is saved / in the built box | AFTER: vessels without flow (solve) |
|---|---|---|---|---|---|---|---|
| 6701 | 1 | 0; 0; 0.000 | 0; 0; 0.000 | 0; 0; 0 | 0; 0.000; 0; 0 | 0 / 0 / 0 | 0 |
| 6801 | 1 | 0; 0; 0.000 | 0; 0; 0.000 | 0; 0; 0 | 0; 0.000; 0; 0 | 0 / 0 / 0 | 0 |
| 6803 | 1 | 0; 0; 0.000 | 1; 220; 2.288 | 0; 0; 0 | 0; 0.000; 0; 0 | 0 / 0 / 0 | 0 |
| 6702, 6802, 6804 | 3 | 0; 0; 0.000 | 0; 0; 0.000 | 0; 0; 0 | 0; 0.000; 0; 0 | 0 / 0 / 0 | 0 |
| 6921 to 6928 | 8 | 0; 0; 0.000 | 0; 0; 0.000 | 0; 0; 2 | 0; 0.000; 0; 0 | 0 / 0 / 0 | 2 |
| **ALL** | 14 | 0; 0; 0.000 | 1; 220; 2.288 | 0; 0; 2 | 0; 0.000; 0; 0 | 0 / 0 / 0 | 2 |

**an odd 3 mm field about (0.137, -0.291)**

| eyes | fields | BEFORE: rows, field proper: fields with a vessel on no way; vessels; mm | BEFORE: count on the built graph, what is saved: fields; pieces; mm | BEFORE: islands with length in the field proper; blind ends; vessels without flow (solve) | AFTER: rows, field proper: vessels; mm; blind ends; islands with length in the field proper | AFTER: count on the built graph: pieces in the field proper / in what is saved / in the built box | AFTER: vessels without flow (solve) |
|---|---|---|---|---|---|---|---|
| 6701 | 1 | - | - | - | 0; 0.000; 0; 0 | 0 / 0 / 0 | - |
| 6801 | 1 | - | - | - | 0; 0.000; 0; 0 | 0 / 0 / 0 | - |
| 6803 | 1 | - | - | - | 0; 0.000; 0; 0 | 0 / 0 / 0 | - |
| 6702, 6802, 6804 | 3 | - | - | - | 0; 0.000; 0; 0 | 0 / 0 / 0 | - |
| **ALL** | 6 | - | - | - | 0; 0.000; 0; 0 | 0 / 0 / 0 | - |

### 2.1 Before: the fault is in seven of the 22 judging eyes, and it is larger in larger fields

- **3 mm at the fovea:** by the rows 12 vessels, 1.01 mm on no way in the field proper of 2 of 22 fields (eye 6701:
  9 vessels, 0.67 mm, the island; eye 6927: 3 vessels, 0.34 mm); by the count on the built graph 722 pieces, 7.49 mm
  in what 5 of 22 fields save (eyes 6701, 6801, 6803, 6927, 6928).
- **4 mm about (0.5, 0):** 132 vessels, 11.01 mm in the field proper of 5 of 22 fields (6701: 15 vessels, 1.54 mm;
  6801: 17, 1.13; 6803: 34, 2.77; 6927: 3, 0.34; 6928: 63, 5.24); 1800 pieces, 18.83 mm in what 6 fields save (those
  five and eye 6935). The numbers of the judge of the mended bed for eyes 6801 and 6803 (17 vessels and 1.13 mm; 34
  and 2.77 mm) are reproduced to the digit.
- **6 mm at the fovea:** by the rows 256 vessels, 21.48 mm on no way in the field proper of 5 of the 14 eyes whose 6 mm field was saved before the mend (6701: 15 vessels, 1.54 mm; 6801: 59, 4.65; 6803: 77, 5.88; 6927 and 6928 together: 105, 9.41); by the count on the built graph 2800 pieces, 29.43 mm in what 7 of 22 fields save (those five, and eyes 6931 and 6935 with 3.22 and 4.73 mm). Eye 6928 holds three parts there, 7.88 mm together, one of them an island 0.53 mm across that its smaller fields do not reach.
- **4.5 mm about the nerve head:** nothing in a field proper in 14 fields; in what is saved one field (eye 6803: 220
  pieces, 2.29 mm of the wide part in the margin).
- **Islands, blind ends, one-sided parts:** three islands with length in a field proper, all three in the 6 mm
  field: eye 6701 (1.54 mm; the only one that the 3 and 4 mm fields hold in their field proper), eye 6927 (1.19 mm;
  in the saved margin of its 4 mm field) and eye 6928 (2.65 mm). No blind end in any field, before or after: the
  last peel takes them. One-sided parts with length in a field proper: the islands and the parts on drawn veins only
  (section 2.3).
- **How common:** 7 of 22 judging eyes hold something on no way in what one of their fields saves (6701, 6801, 6803,
  6927, 6928, 6931, 6935): 3 of the 6 that earlier judges had built and 4 of the 16 that nobody had. In two of the
  seven (6931, 6935) only the 6 mm field shows it in its field proper. The builder's "8 of 24 shaping eyes" and the
  task's "about one judging eye in four" are both borne out: it is about one eye in three.
- **How wide:** by the rule's own measure (the diagonal of the box of a block with all that hangs on it; second
  judge, `code/sj_left.py`: the copy's own decision held in the process, 6 mm fields of 22 judging eyes) the
  whole dead branches wider than 0.5 mm with a piece in what the field saves are 0.51 to 0.76 mm across: 12 branches in 7 of 22 eyes
  (eye 6701: 0.561 (an island; 1.42 mm); eye 6801: 0.683 (one node of a live vessel; 4.68 mm), 0.608 (one node of a live vessel; 2.28 mm); eye 6803: 0.760 (12 places of drawn veins only; 5.27 mm); eye 6927: 0.597 (2 places of drawn veins only; 2.16 mm), 0.509 (an island; 1.27 mm); eye 6928: 0.647 (4 places of drawn veins only; 3.04 mm), 0.550 (one node of a live vessel; 2.58 mm), 0.533 (an island; 2.46 mm); eye 6931: 0.717 (one node of a live vessel; 2.97 mm); eye 6935: 0.733 (one node of a live vessel; 4.16 mm), 0.633 (one node of a live vessel; 2.16 mm); the mm are of its vessels in what is saved, as straight links). What stood of such a branch under
  the old bound was the branch less the smaller branches on it, which the old rule took (of one of the twelve, the
  second of eye 6801, nothing stood in the network). The widest in what a
  macular field saves is 0.760 mm (eye 6803); in a field at the edge of the fine tissue one of
  0.879 mm lies in what the field saves (eye 6802, section 8). The builder's shaping eyes: 0.54 to 0.71 mm.

### 2.2 After: nothing, in every field that was built

- **By the rows:** 0 vessels on no way, 0 blind ends, 0 islands with length in the field proper, in every field: 22 of 3 mm, 22 of 4 mm, 22 of 6 mm, 14 at the nerve head, 6 odd fields of 3 mm: 86 fields of 22 eyes. (One ring of 0.113 mm in the saved MARGIN of eye 6803's 3 mm field and one island in the margin of a nerve-head field are counted by the rows before and after alike; section 2.4).
- **By the count on the built graph:** 0 pieces on no way in the field proper and in what is saved of every one of
  the 177 builds of the frozen copy (these fields, the fields of the rule tests and of the tries of section 8);
  0 in the whole built box of all but two: an edge field of eye 6922 (section 8) and the builder's own case on
  shaping eye 6916 (section 9). In both, what is left lies in a halo, is narrower than the bound, and goes when the
  same rule is asked again (section 7.2).
- **By the solve:** 8 vessels in 7 eyes carry nothing after the mend, each of them there before the mend too; before it 148 vessels in the 6 mm fields, 68 in the 4 mm fields and 10 in the 3 mm fields did (section 2.5).
- **Bare tips of drawn vessels in a field proper:** 0 before and 0 after in every macular field; at the nerve head
  34 to 57 per field, the same tips before and after (the bed of the nerve fibre layer, which is not laid here, has to
  take them).

### 2.3 What the dead parts are, and a kind that the builder's cases do not have

What stood before the mend, by the count on the built graph, which says what every part hangs on (that count is
of what the OLD rule left, and it splits a part at drawn nodes), and the whole branch by the rule's own measure
(`code/sj_left.py`; parts that share a drawn node are one block there):

| eye | what stood before the mend: mm across, length in what the widest field saves | the whole dead branch by the rule's measure, mm across | hangs on |
|---|---|---|---|
| 6701 | 0.56, 1.54 mm | 0.561 | nothing: an island (in a strip between two arteries that run side by side) |
| 6801 | 0.68, 4.65 mm | 0.683 | one node of a live vessel (a cell between arteries that holds a drawn arterial twig whose vessels go down to the deeper beds only) |
| 6803 | three pieces of 0.48, 0.40 and 0.11, together 5.88 mm | 0.760 | **places of drawn veins only** (12 of them in the graph of the removal; a strip between two arteries in which a drawn vein forks) |
| 6927 | 0.14, 0.34 mm | 0.597 | **places of drawn veins only** (2) |
| 6927 | 0.39, 1.19 mm (in the margin of the 4 mm field, in the field proper at 6 mm) | 0.509 | nothing: an island |
| 6928 | 0.55, 2.73 mm | 0.550 | one node of a live vessel |
| 6928 | 0.48, 2.50 mm | 0.647 | **places of drawn veins only** (4) |
| 6928 (6 mm only) | 0.53, 2.65 mm | 0.533 | nothing: an island |
| 6931 (6 mm only) | 0.72, 3.22 mm, 0.06 mm of it intermediate bed | 0.717 | one node of a live vessel |
| 6935 | 0.73, 4.53 mm, 0.21 mm of it intermediate bed (and 0.19 mm that stood of a second branch) | 0.733 (the second: 0.633) | one node of a live vessel |
| 6802, nasal edge field about (8.8, 0) | 0.86, 2.73 mm | 0.879 | **places of drawn veins only** (7) |

So four of these eleven parts hang on one node of a live vessel, three are islands, and four hang on drawn venules
and on no artery at all. The builder's nine cases have none of that
kind ("no case holds a node of a drawn vein"), and its account of why (the sleeves of arteries cut a piece of the bed
off; "not a missing pathway") was made without them. By the solve such a part is NOT without flow: blood runs from one
venous place to another, in eye 6803 at 0.084 mm/s in the mean where its bed has 1.69, with 90 % of its length below
a tenth of the bed's mean (first judge; 4 mm field). The count "vessels without flow" therefore misses it (0 for eye
6803 in the table above, where the rows have 34 to 77 vessels); the graph rule does not.

Why two parts far under 0.5 mm stood under the old bound (eye 6927: 0.14 and 0.39 mm across): the whole branch was
wider than 0.5 mm (0.60 and 0.51 mm) with the smaller branches and the strands with a free end that hang on it; the
old rule took those and left the rest (section 7.2). The same happens at the new bound, in a halo (section 8).

### 2.4 The count that misleads, and why the three counts differ after the mend

After the mend the rows of the second judge of round 3 find, OVER WHAT IS SAVED, 1 to 18 vessels "on no way" in the
margin of most fields (3 mm: 42 vessels, 4.51 mm in 11 of 22 fields; less the rim 25 vessels, 2.00 mm in 10; 4 mm: 65 vessels, 7.54 mm in 15 of 22; less the rim 40 vessels, 3.81 mm in 14; 6 mm: 101 vessels in 15 of 22; less the rim 47 vessels in 13), and over what is saved less a rim of 50 um still
some; the count on the built graph finds none in any field. The builder calls the count over the rim "a count that
misleads" and puts it down to the cut of the save box. That is right, and it holds for more than the rim:

- The deepest such vessels lie 0.25 mm inside the saved edge (eye 6921, 4 mm field: four vessels of the deep bed,
  0.70 mm, about (-0.48, -2.25)). The same place lies in the field proper of the 6 mm field of that eye, where the
  rows find nothing on no way, and the two fields hold the same pieces there (A1: 200,350 pieces of what the 4 mm
  field saves, 0 without the same piece). So those vessels lie on a way that leaves what the 4 mm field saves.
- The same holds for the small fields of all 22 eyes: what a 3 mm or a 4 mm field saves lies inside the field proper
  of the 6 mm field, and that holds nothing on no way after the mend in any of the 22 eyes (the pieces of the small
  field were held against those of the 6 mm field for 14 eyes at 3 mm and for 8 at 4 mm: the same, section 3).
- One "certain island" (0.113 mm, a ring) stands in the saved margin of eye 6803's 3 mm field by the rows, before
  and after the mend alike, none in its 6 mm field: a ring whose junction lies just outside what is saved.

So rule A4 is to be tested on the field proper by the rows and, for what is saved, on the built graph before the cut
(the removal's record, or a count like the judge's). The rows over the margin count the cut.

### 2.5 The vessels without flow that are left after the mend are the solve's, not the network's

By the solve, 8 vessels in the field proper carry nothing after the mend (eyes 6922, 6923, 6924, 6927, 6928, 6933 one each, eye 6931 two; 0.08 to 0.37 mm each; counted once though some show in two fields of an eye); they are the
same before it, and the mend took and added nothing in those fields. Looked at in one field (second judge; eye 6931
at 4 mm, `code/sj_roots.py`): both vessels are capillaries of the superficial bed that hang alone on a place of a
drawn artery; the solve of the second judge of round 3 hands the demand of the tissue to the arterial roots on a
grid of 20 um, each point to its nearest root, and these two roots, of 588, receive no point, because another root
lies 9 to 10 um from each (the median root has its nearest neighbour at 23 um). No inflow, no flow. It is the reading
that the judges added to the solve, not a vessel on no way, and not this mend's doing. The other such vessels were not
looked at.

## 3. The rules A1 to A5 on the judging eyes (task 2)

All with the frozen copy as it is, no bed 0.

### A1, the same tissue in every field: KEPT

The second judge of round 3's `same_tissue.py`, unchanged: a piece of one network has the same piece in the other
(two ends to 1 nm), the same lumen and the same kind, bed and role; every comparison is made BOTH WAYS (the small
field in the large one and back); "pieces" below are those of the region in the smaller field, counted once.

| pairs of fields | region | comparisons | pieces | without the same piece | another lumen | another label |
|---|---|---|---|---|---|---|
| 3 mm at the fovea in 4 mm about (0.5, 0) (shifted), all 22 eyes | what the 3 mm field saves | 22 | 2,828,541 | 0 | 0 | 0 |
| the same | its field proper | 22 | 1,776,164 | 0 | 0 | 0 |
| 3 mm in 6 mm (concentric), 4 mm in 6 mm (shifted), 4.5 mm about the nerve head in 6 mm (overlapping), 14, 8 and 14 eyes; an odd 3 mm field about (0.137, -0.291) in 6 mm, 6 eyes | what the smaller field saves (for the nerve head: what both save) | 42 | 4,943,987 | 0 | 0 | 0 |
| fields whose edge cuts a dead part, against a 5 mm field (section 8) | what the smaller saves | 8 | 808,550 | 0 | 0 | 0 |
| the fovea at the edge and in the corner of a field, against a 5 mm field | what the smaller saves | 6 | 682,111 | 0 | 0 | 0 |
| four tiles of 6 mm of a 12 mm field, the strips that two tiles both save | both | 5 | 152,438 | 0 | 0 | 0 |

No piece of any pair was without its partner, in the superficial, the intermediate or the deep bed, among the vessels
between beds or among the drawn vessels. The field proper is a part of what is saved, so 0 in what is saved is 0 in
the field proper; it was counted by itself for the 22 shifted pairs.

### A2, the same bytes from fresh processes with other hash seeds: KEPT (first judge)

Six fields, each built in fresh processes: eye 6701 at 3 mm, eye 6803 at 4 mm and eye 6921 at 3 mm with
`PYTHONHASHSEED` 0, 1 and 4242; eye 6801 at 4 mm with 1, 4242 and one not set (random); eye 6702 at 6 mm and eye 6802
at the nerve head with 1 and 4242. Node table, segment table and layer file the same bytes (md5) in all six. And the
three networks of the builder that were built again here have the delivered bytes (section 7.1).

### A3, a bounded reach, stated as a sum and measured with smaller halos: KEPT AT THE HALO OF 1.0 mm, WITH NO ROOM TO SPARE

*Measured* (first judge; four fields: eye 6701 at 3 mm, eyes 6801 and 6803 at 4 mm, which hold the two widest dead
parts, eye 6921 at 3 mm; each built with another halo and held against its default build in what is saved):

| halo | result |
|---|---|
| 1.5 mm | the same piece for piece and lumen for lumen, four of four (650,900 pieces) |
| 0.8 mm | the same, four of four |
| 0.6 mm | the two fields with the wide dead parts the same; eye 6701: 5 lumens of the deep bed differ (0.03 um), up to 47 um inside what is saved; eye 6921: 11 and 15 pieces of the deep bed without the same piece and 15 lumens (1.4 um), up to 74 um inside what is saved; nothing in a field proper. Built again with the DELIVERED bound (the prototype without bed 0, bound 0.5 mm; first judge's queue, C3), the same two fields differ from their default build in the same pieces and the same lumens to the digit (5 lumens; 11 and 15 pieces and 15 lumens): it is growth's reach that a halo of 0.6 mm cuts, not the removal's |
| the removal ALONE, on graphs cut inside a box built with a halo of 1.5 mm (the copy's own check, five cuts) | 0 pieces of what is saved decided otherwise with a halo of 1.2, 1.0, 0.8, 0.6 and 0.4 mm left, in all four fields |
| the removal's own check on a box 0.3 mm smaller, every build with the default halo | 0 pieces in every one of the builds; 1, 9 and 1 pieces in three builds with a halo of 0.6 mm |

*The stated sum against the code.* The text: "with `prune_reach` <= `halo` the removal cannot take out of what is saved
a part that a larger field would keep". By the code this holds, and only just: a part that is dead only because the
box ends holds a node within one link of the edge to which growth is built; growth is built to 0.08 mm beyond the
built box (`field.py`, `pad_box`), what is saved begins 1.08 mm inside that edge, and a link is at most 0.08 mm (a
growth step, a capillary between beds of up to 0.06 mm, a tie of up to 0.08 mm). So the sum that holds is
*bound + one link <= halo + 0.08 mm*, with 0 to 0.07 mm to spare, and it rests on a pad that the text does not name
(first judge's reading; I read `field.py` for the pad and agree). Three things the sentence does not cover:

1. The copy does not refuse `prune_reach` > `halo`; the text asks for the rule, the code has none.
2. The other way round (a small field KEEPS what a large one takes): a dead part that the cut turns into an island
   wider than the bound keeps its small twigs, which the large field takes. Found by reading; it needs a dead part
   wider than the bound that reaches what is saved, which no field had.
3. Beyond the rim of the finely meshed tissue the halo holds tissue of another kind, and there a part of a branch
   that is wider than the bound stood 0.12 mm outside what one field saves (section 8).
4. What the rule leaves standing is not a fixed point of the rule (section 7.2). That does not touch the sum: the
   rule is applied once, and its one decision reads tissue within the bound. Applied a second time it would read
   tissue up to two bounds away, which a halo of 1.0 mm does not hold.

The reach of the pattern as a whole is growth's, as before; nothing here adds to it.

### A4, every vessel on a way, no blind end, no island, in every field: KEPT IN EVERY FIELD BUILT; NOT A PROPERTY OF THE RULE

Section 2: 86 fields of 22 judging eyes after the mend; nothing on no way in a field proper by the
rows, nothing in what is saved by the count on the built graph, no blind end, no island with length in a field
proper. It is kept by a bound, not by the rule: the widest dead branch with a piece in what a field saves is
0.760 mm across in the macular fields and 0.879 mm in a field at the edge of the fine tissue
(0.12 mm under the bound); of a branch that is wider with all that hangs on it a part stays and is counted, and
nothing refuses the field (sections 8 and 10).

### A5, cost: KEPT

Seconds of the build alone and peak memory of the process, every build of the frozen copy with the default halo
in the queues up to 15:28 (161 builds; the one built with the prototype's own solve left out), under a load of 3 to
8 on four processors (so the seconds are an upper reading):

| field | builds | seconds, median (most) | peak memory MB, median (most) | the removal itself with its check, seconds, median (most) |
|---|---|---|---|---|
| 3 mm | 81 | 11.2 (32.8) | 365 (462) | 1.3 (3.1) |
| 4 mm | 29 | 16.1 (28.1) | 466 (497) | 2.5 (5.4) |
| 4.5 mm at the nerve head | 16 | 16.3 (21.6) | 468 (498) | 2.3 (3.3) |
| 6 mm | 35 | 23.6 (61.1) | 578 (636) | 3.3 (7.3) |

A 3 mm field takes 11.2 s in the median and stays under 1 GB in every build (462 MB at most). 76 of the 81 builds
took less than 20 s; the five that did not (20.9 to 32.8 s) ran while the machine carried a load of 6 to 8 on its four
processors. A 6 mm field costs 23.6 s and 578 MB in the median (636 MB at most; 61 s in one build under a load of 8).
The mend itself adds nothing that can be told from the scatter of the load: built in the same queues, the prototype
as it is without bed 0 took 12.5 s against 12.6 s after the mend at 3 mm (22 pairs, medians), 16.5 against 16.5 s at
4 mm, 25.1 against 27.1 s at 6 mm (14 pairs), with the same memory (383 and 374 MB; 465 and 467; 580 and 583). The
delivered pattern, with round 1's bed, takes about 60 MB more at 6 mm (638 MB in the median).

### The three further rules: KEPT

No generator and no hash is in the removal; it reads no pressure and no flow; blocks, cut nodes and boxes are
properties of the graph, and the same bytes come from every hash seed. (That its result is a function of the graph
does not make it a fixed point of itself: section 7.2.)

## 4. What the mend costs (task 3)

"The mend" here is the bound alone: AFTER against BEFORE, both without a bed of the nerve fibre layer. What the
absence of that bed in the graph costs beside the delivered pattern is section 6; the holes are section 5.

### 4.1 What it takes out and what it adds, piece by piece

The same field built before and after and held against each other piece by piece (first judge, `code/jd_diff.py`;
for the 6 mm fields of eyes 6929 to 6936 the removal's own record, second judge):

| field | fields with before and after | fields in which the mend took something | taken out of what is saved: pieces; mm (of it in a field proper) | by bed | parts wider than 0.5 mm among it: the box of what was taken, mm across (first judge, from the two networks; the whole branches by the rule's own measure: section 2.1) | added |
|---|---|---|---|---|---|---|
| 3 mm at the fovea | 22 | 5 (eyes 6701, 6801, 6803, 6927, 6928) | 722; 7.49 (0.94) | all superficial | 0.539 (6928), 0.566 (6701) | 12 pieces, 0.134 mm (eye 6927) |
| 4 mm about (0.5, 0) | 22 | 6 (those five and 6935) | 1800; 18.83 (11.10) | all superficial | 0.543 (6928), 0.566 (6701), 0.691 (6801), 0.758 (6803) | 6 pieces, 0.066 mm (eye 6803); 12 pieces, 0.134 mm (eye 6927) |
| 6 mm at the fovea | 22 (14 by files, 8 by the records) | 7 (eyes 6701, 6801, 6803, 6927, 6928; 6931, 6935) | 2055 pieces, 21.48 mm in the 14 fields held piece by piece (all of it in a field proper); 2.97 and 4.63 mm in eyes 6931 and 6935 by the removal's record | superficial, but for 0.06 mm (eye 6931) and 0.21 mm (eye 6935) of the intermediate bed and 0.002 mm between beds | 0.566 (6701), 0.691 (6801), 0.758 (6803), 0.543 and 0.530 (6928); eyes 6931 and 6935: 0.72 and 0.73 by my count | 6 pieces, 0.066 mm (eye 6803); 12 pieces, 0.134 mm (eye 6927) |
| 4.5 mm about the nerve head | 14 | 1 (eye 6803) | 220; 2.29 (0), in the margin | all superficial | none | 3 pieces, 0.033 mm (eye 6803: the part of its tie that this field saves) |

- **Nothing else moves.** No lumen and no label of any other piece changed, no drawn piece changed, in any field.
- **All of it is superficial bed, but for a third of a millimetre in two eyes**: where a part of the intermediate bed
  and a vessel between beds hung on the dead part (eye 6931: 0.06 mm; eye 6935: 0.21 mm).
- **What is added are ties.** When a part goes, a tip of a drawn venule that only it touched is bare when the ties of
  bare tips are made, and gets its tie to the nearest node that stands: in eye 6803 an ascending venule of 0.066 mm
  to the intermediate bed (lumen 9.8 um), in eye 6927 two postcapillary venules of the superficial bed, 0.134 mm
  together (9.7 um). The builder's "adds nothing" is true of the removal and not of the network. Over all the fields
  the ties hardly move: in the built boxes of the 22 fields of 3 mm, 1384 drawn tips are bare when the ties are made
  before the mend and 1385 after; 33 and 35 are left bare.
- **Taken out of what is saved by the removal's own record, % of the length not drawn** (the specification's target
  H3: at most 0.5 %): 3 mm 0.81 before and 0.84 after (0.36 to 1.30; 22 eyes); 4 mm 0.86 and 0.91 (0.49 to 1.46);
  6 mm 0.86 and 0.90 (0.58 to 1.29; 14 eyes); the nerve head 0.75 and 0.76 (0.45 to 1.14; 14 eyes). The delivered pattern, with round 1's bed in the graph: 0.56 (0.41 to 0.73; 6 mm, 8 eyes). The target is not met, before or after; the bound adds 0.03 to 0.09 points to what the absence of a bed
  in the graph costs.

### 4.2 The rows of the pattern beside the prototype's

The rows of the second judge of round 3 (`measure_net.py`, unchanged) on the 6 mm fields of 8 eyes (6701, 6702,
6801 to 6804, 6921, 6922), mean of the eyes; `judge/work/mnet_tables.md`:

| row | delivered | order B | BEFORE (no bed 0, bound 0.5) | AFTER | the bound alone: mean change (largest of one eye) |
|---|---|---|---|---|---|
| superficial bed, ring 0.5 to 1.4 mm, mm/mm2 | 25.93 | 25.93 | 25.85 | 25.84 | -0.004 (-0.035, eye 6701) |
| intermediate bed, ring, mm/mm2 | 25.89 | 25.89 | 25.89 | 25.89 | 0 |
| deep bed, ring, mm/mm2 | 24.59 | 24.59 | 24.59 | 24.59 | 0 |
| vessels between beds, ring, mm/mm2 | 1.323 | 1.323 | 1.323 | 1.323 | 0 |
| superficial bed over tiles of 0.3 mm of the field: mean mm/mm2 | 23.69 | 23.68 | 23.40 | 23.35 | -0.04 (-0.16, eye 6803) |
| the same: SD over mean | 0.397 | 0.397 | 0.416 | 0.419 | +0.003 (+0.011, eye 6803) |
| the same: the emptiest tile, mm/mm2 | 0.80 | 0.80 | 0.22 | 0 | -0.22 (-1.73, eye 6801) |
| three beds over tiles of 0.3 mm: SD over mean | 0.152 | 0.152 | 0.157 | 0.157 | +0.001 |
| loops of the superficial bed at 2 mm nasal (3 eyes): mean area um2; closedness | - | - | 2933; 0.311 | 2933; 0.311 | 0 (nothing of the mend lies in that window in these eyes) |
| share of the superficial bed in its largest connected part, field proper (rows of the wiring) | - | - | 0.954 / 0.934 / 0.885 (3 / 4 / 6 mm) | 0.954 / 0.935 / 0.886 | +0.000 to +0.001 |
| bare tips of drawn vessels in the field proper | - | - | 0 in every macular field; 34 to 57 per field at the nerve head | the same, tip for tip | 0 |

The two deeper beds do not move at all. The amount of the superficial bed moves in the fourth digit by the bound and
in the third by the absence of a bed in the graph; what moves is how evenly it lies (the tiles), which is section 5.
Loop area and closedness were measured before and after the bound only, in three eyes; the delivered pattern was not
measured by that row here.

### 4.3 Blood

**The frozen rule makes nothing live**, so there is no blood "in what was made live" to measure. Three things were
measured instead (the solve of the second judge of round 3, unchanged):

- *The beds do not notice the mend.* Field proper, 22 eyes, 3 mm: mean speed of the red cells in the superficial bed
  1.500 mm/s before and after, the share of its length below a tenth of that mean 0.152 before and after; the same to
  the third digit for the intermediate and the deep bed, and at 4 mm.
- *The ties that it adds carry blood*: the ascending venule of eye 6803 at 1.56 mm/s (the intermediate bed of the
  field: 0.80); the two ties of eye 6927 at 0.46 mm/s (the superficial bed: 1.68); none of their length without flow.
- *Vessels without flow*: before the mend 10 in the 3 mm fields, 68 in the 4 mm fields, 148 in the 6 mm fields (14 eyes) and 2 at the nerve head carry nothing; after it 1, 4, 3 and 2, which are 8 vessels of 7 eyes, every one of them there before the mend. What is left after the mend is the solve's reading (section 2.5).

### 4.4 A join, on judging eyes: the candidate that was set aside, and what a join looks like

The frozen rule makes no join. The task asks what a join looks like and how its blood runs, so the builder's switch
`dead_wide` "join" was run by me on the three parts that the judges had found (6 mm fields, so that no part is cut by
the edge of what is saved; `rec/flowstat/sj*.json`, drawings in `judge/pictures/sj/`):

| eye, part | policy: joins in the built box (kinds) | the part: mean speed mm/s (median by length) | its bed, mean mm/s | share of the part's length below a tenth of the bed's mean (below a hundredth) | the bed's own share below a tenth of its mean |
|---|---|---|---|---|---|
| 6801, 4.5 mm on one node of a live vessel | "lack": 7 (5 to another bed, 1 under an artery, 1 to a vein) | 0.180 (0.117) | 1.776 | 0.62 (0.12) | 0.180 |
| | "both": 11 | 0.037 (0.026) | 1.775 | 0.996 (0.40) | 0.181 |
| | "feed": 17 (8 from the artery) | 7.54 (5.15) | 1.798 | 0.01 (0.00) | 0.180 |
| 6803, 5.9 mm on places of drawn veins only | "lack": 5 | 1.136 (0.135) | 1.601 | 0.53 (0.14) | 0.175 |
| | "both": 10 | 0.696 (0.130) | 1.598 | 0.55 (0.14) | 0.174 |
| | "feed": 13 (7 from the artery) | 3.64 (2.40) | 1.599 | 0.15 (0.02) | 0.173 |
| 6701, the island, 1.7 mm | "lack": 2 (both under an artery) | 0.310 (0.318) | 1.580 | 0.18 (0.06) | 0.193 |

So the builder's reasons hold on eyes it did not shape on: joined to their own or another bed, the two wide parts lie
on a way and more than half of their length all but stands; fed from the artery beside them they run at 2.3 and 4.2
times their bed's speed. The island runs, at a fifth of its bed's speed.

**What a join looks like in a drawing of the graph** (my look; I am an AI vision model; every piece drawn as wide as
its lumen): in eye 6701 the two joins are capillaries of 0.17 mm that pass under an artery with a wandering course
and read as capillaries of their bed; in eye 6801 the part hangs on two short stubs that do not stand out from the
pattern's own short vessels between beds; in eye 6803 the one join in view is a ruler-straight piece of 0.1 mm under
the artery and reads as a mend. What gives a joined part away in all three is not the join but the part: a net of
twenty to thirty loops that hangs on one or two threads. **The ties that the frozen rule adds** are of the kind that
the pattern makes at every bare tip (about sixty in a 3 mm field): short, nearly straight, of venule calibre. In eye 6803 the
tie is a stub to the intermediate bed like its neighbours; in eye 6927 one tie crosses the edge of the drawn artery
to the bed beyond and the other runs back beside its own venule to a capillary 0.03 mm away, a hairpin that reads as a
patch at the tip. **And what the removal leaves** shows more than either: in eye 6801 a cell between arteries of
about 0.5 by 0.6 mm with no superficial capillary in it, in eye 6803 two drawn venules that stand alone in a strip of
about 0.9 by 0.3 mm (`pictures/sj/part_e6803_wide.png`, `joins_e6801_lack_plain.png`).

## 5. The holes (coordinator's notes of 10:35, 11:16, 12:34 and 12:49)

Measured by the first judge on the eight eyes that were built in all four states (6701, 6702, 6801 to 6804, 6921,
6922), 6 mm at the fovea; summed again by me; one number checked by a raster of my own (below). Full tables:
`judge/work/gaps_tables.md`, `judge/work/holes_tables.md`. No real picture was opened. The papers' numbers are those of
the coordinator's notes; neither judge read a paper. EVERY NUMBER OF THE MODEL HERE IS OF A GRAPH or of a mask drawn
from it (every vessel 15 um wider than its lumen, "as a picture would show it"): no instrument, no noise, no capillary
left out for slow blood. A graph measured so is more complete than any picture, and the comparison says so.

### 5.1 One definition of a gap, and what makes the largest

*Definition (first judge; `code/jd_gaps.py`):* the largest circle with its centre in a window that holds no vessel of
the view, no place inside the declared outline of the avascular zone and none on the nerve head. THE SLEEVES OF
ARTERIES ARE NOT BARRED (the builder barred them; these gaps are larger for it).

| superficial bed alone (with the drawn vessels): the largest gap, um across, median of 8 eyes (least to most) | delivered | order B | BEFORE (no bed 0, bound 0.5) | AFTER = order A |
|---|---|---|---|---|
| 6 mm at the fovea | 237 (200 to 284) | 237 (200 to 284) | 280 (256 to 332) | 301 (256 to 332) |
| 4 mm about (0.5, 0) | 206 (176 to 276) | 206 (176 to 276) | 259 (235 to 306) | 276 (235 to 311) |
| 3 mm at the fovea | 177 (158 to 233) | 179 (168 to 233) | 179 (158 to 276) | 182 (168 to 276) |
| all beds of the inner retina, 6 mm | 98 (86 to 131) | 98 (86 to 131) | 98 (86 to 131) | 101 (86 to 131) |

- **Who made the largest gap of the 6 mm field after the mend:** the bound in 2 eyes of 8 (6801 and 6803: the two wide
  parts), the absence of a bed in the graph in 3, the pattern itself in 3. In the 4 mm field: 2, 5 and 1. The builder's
  "the bound makes it in none" is not what these eyes show.
- **How many holes per 6 mm field.** The bound (BEFORE to AFTER) empties 0 or 1 place per field, and a gap wider than
  150 um stands about it in 3 eyes of 8, wider than 250 um in 2. The absence of a bed in the graph (order B to order
  A) empties 24.5 places per field in the median (21 to 38); a gap wider than 150 um stands about 10.5 of them (5 to
  14), wider than 200 um about 5.5 (2 to 8), wider than 250 um about 2 (0 to 4; in 6 eyes of 8).
- **Through all beds nothing changes:** 98 um before and 101 um after in the median; no gap wider than 150 um stands
  about any place that was emptied, in any eye.
- **Over tiles of 0.3 mm** (the rows of the second judge of round 3, 6 mm): after the mend every one of the 8 eyes has
  a tile without a single superficial capillary (the emptiest tile: 0.80 mm/mm2 delivered, 0.22 before the mend, mean
  of the eyes); the
  SD over the mean of the superficial bed over the tiles goes from 0.397 to 0.419; of the three beds together from
  0.152 to 0.157.

### 5.2 The papers' measures on the networks (the coordinator's notes of 11:16 and 12:34)

**Which vessels a view holds, by depth** (first judge, from the layer file of each network): the intermediate bed lies
ON the boundary of the inner plexiform and the inner nuclear layer (47 to 49 % of its length above it, 98 to 100 %
above a line 15 um deeper). So a device's superficial slab to that boundary holds the bed of the nerve fibre layer,
the superficial bed, the drawn vessels AND HALF OF THE INTERMEDIATE BED; the slab of Krawitz and others, 15 um
deeper, nearly all of it. "The superficial bed alone" is not what any such slab shows. Order A as built has no bed of
the nerve fibre layer at all, so each slab is also given with round 1's bed laid over the order-A network (a PROBE,
no model: an upper limit of what a bed laid afterwards could add).

**Share of the tissue farther than 30 um from the nearest centre line** (Chen and others 2021; Jeremic and others
2025), mean of 8 eyes (least to most), on the graph:

| | the papers (pictures of a superficial slab) | delivered | order B | order A, no bed 0 | order A + round 1's bed laid over (probe) |
|---|---|---|---|---|---|
| superficial bed ALONE, the 6 x 6 mm field | 8.1 +- 1.9 % (Chen); 9.85 % (Jeremic) | 11.97 (7.04 to 15.50) | 12.00 | 13.04 (7.69 to 16.51) | - |
| superficial bed alone, ring 0.5 to 1.5 mm (`jd_gaps.py`) | 3.8 +- 1.1 % (Chen) | 7.71 +- 2.25 | 7.76 | 8.06 +- 2.28 | - |
| SLAB to the boundary of IPL and INL, 6 x 6 mm | the same papers | 3.06 (2.01 to 3.91) | 3.07 | 4.85 (2.69 to 6.04) | 3.15 (2.05 to 4.01) |
| slab, outer ring inferior / superior / nasal / temporal | 3.83 / 4.62 / 0.68 / 18.58 % (Jeremic) | 1.74 / 1.55 / 0.90 / 3.84 | 1.77 / 1.55 / 0.90 / 3.84 | 4.36 / 4.37 / 3.62 / 3.95 | 1.94 / 1.70 / 0.99 / 3.85 |
| slab, mean of the ten largest deficits, outer ring inferior / superior / nasal / temporal, um2 | 8,524 / 9,904 / 2,248 / 28,235 | 4,169 / 3,757 / 2,615 / 7,327 | 4,275 / 3,757 / 2,615 / 7,327 | 9,137 / 9,501 / 7,784 / 7,412 | 4,605 / 4,054 / 2,927 / 7,327 |
| superficial bed alone, mean of the ten largest deficits, the same four rings, um2 | the same | 25,426 / 24,957 / 24,193 / 27,037 | 26,030 / 24,957 / 24,193 / 27,037 | 36,143 / 35,795 / 31,128 / 27,884 | - |
| all beds in one projection, 6 mm field | 2.7 +- 0.7 % (Chen, full retina, parafoveal ring) | 0.13 +- 0.06 | 0.13 | 0.14 +- 0.06 | - |

*A check of mine on the first judge's number* (`code/sj_far30.py`: my own raster of 4 um and distance transform, none
of the first judge's code; eye 6801, 6 mm, after the mend): superficial bed alone 11.445 % (first judge 11.426 %), the
slab 4.402 % (4.382 %).

**Closed spaces** (first judge; mask "as a picture would show it"):

| | the papers | delivered | order B | order A | order A + bed 0 (probe) |
|---|---|---|---|---|---|
| within 1 mm of the fovea, the slab: spaces above 0.03 mm2 per eye (Terada and others 2022: "none in at least half of the control eyes, 3 or 4 in about a quarter") | see left | 0.5 (0 to 2); 3 eyes of 8 with one | the same | the same | the same |
| the same, the superficial bed alone | - | 2.8 (0 to 5); 6 eyes of 8 | the same | the same | - |
| within 0.75 mm, all beds projected: mean of the ten largest, mm2 (Schottenhamml and others 2016: 0.027, SD 0.007) | see left | 0.0065 (0.0042 to 0.0098) | the same | the same | the same |
| slab + 15 um, 600 to 1000 um from the margin of the zone: mean area um2 / width um (Krawitz and others 2018: about 1,830 to 1,950 / 35) | see left | 491 / 15 | 491 / 15 | 521 / 15 | 492 / 15 |
| the 6 mm field, the slab: spaces above 0.03 mm2 per field (no paper gives this) | - | 8.5 (5 to 13) | 8.6 | 24.2 (11 to 37) | 9.5 (5 to 14) |
| the 6 mm field, the slab: the largest space, mm2 | - | 0.068 (0.048 to 0.090) | 0.068 | 0.117 (0.078 to 0.178) | 0.068 (0.048 to 0.090) |
| the 6 mm field, the superficial bed alone: spaces above 0.03 mm2; the largest, mm2 | - | 69.9; 0.148 | 69.9; 0.152 | 71.6; 0.192 (0.128 to 0.263) | - |

By a rule made after Krawitz and others as the note gives it (a space whose area AND width are 2 SD or more above
the mean of its ring of 100 um; yardstick: the delivered networks of all the eyes pooled), 27 % of the area of the
spaces within 300 um of the zone lies in spaces over the rule (10 per eye) in every state, and 28.7 % within 1000 um
as delivered against 29.6 % in order A; the paper's own controls have 2.09 % and 3.10 % by their own yardstick.

### 5.3 The plain answers

1. **Within 1 mm of the fovea the removal changes nothing** in these eight eyes: every number of the centre and of
   the inner region is the same to the last digit in all states. Where the published rules for nonperfusion were made
   (Terada: the central 2 mm; Krawitz: within 1 mm of the margin of the zone), the mend adds no hole.
2. **Seen as a device's superficial slab, with a bed of the nerve fibre layer over it, the holes that the removal
   makes are not of the kind that these papers' numbers single out.** The share beyond 30 um goes from 3.06 to 3.15 %
   of the 6 mm field where the pictures of healthy eyes have 8 to 10 %; the ten largest deficits of the inferior and
   the superior outer ring stay at about half of the pictures' (4,605 and 4,054 um2 against 8,524 and 9,904), of the
   temporal ring at a quarter; one space above 0.03 mm2 more per 6 mm field (8.5 to 9.5); the largest space is
   unchanged. The one region where the model has MORE than the pictures is the outer nasal ring (0.90 to 0.99 %
   against 0.68 %; ten largest 2,615 to 2,927 um2 against 2,248), as delivered already.
3. **Seen in the superficial bed alone, which no device shows but a label map of that bed would, they are holes**:
   about two per 6 mm field wider than 250 um (0 to 4), five or six wider than 200 um, each in a place between drawn
   vessels, most of them beyond 1.5 mm from the fovea (the share beyond 30 um rises by 0.35 points in the ring of
   0.5 to 1.5 mm and by 1.5 points in the ring of 1.5 to 3.0 mm). A circle of 301 um without a vessel is a region beyond 30 um of about 46,000 um2, a circle of 332 um
   one of 58,000 um2; the paper's outer temporal ring has 28,235 um2 as the mean of its ten largest. The pattern AS
   DELIVERED already has, in that view, ten largest deficits of 24,000 to 27,000 um2 in all four outer rings, which is
   what the pictures show in the temporal ring only; the removal raises three of the four by 29 to 43 %.
4. **So the answer hangs on what is rendered.** A picture and a label of a slab from the inner limiting membrane to
   the boundary of the inner plexiform and the inner nuclear layer, with the mended bed in it, will not show holes
   that a published rule for healthy eyes excludes, by these measures; a label of "the superficial plexus" drawn from
   bed 1 alone will, in the outer macula, and did before this mend.
5. **What these measures say of the pattern itself, apart from the mend** (as delivered and after alike): the graph is
   several times more complete than the pictures in every slab (3 % beyond 30 um against 8 to 10 %; all beds 0.13 %
   against 2.7 %; the ten largest spaces of the projection a quarter of the pictures'), which is what a graph is and an
   instrument has to take away again; the sizes of its spaces near the zone are far more unequal than the paper's
   controls by the rule above (27 % against 2 %); and its deficits do not differ between the nasal and the temporal
   side as the pictures' do (outer rings 0.90 against 3.84 % in the slab; the pictures 0.68 against 18.58 %).

The look through the instrument model that the coordinator's note of 12:49 offers: taken up by the first judge's queue for one eye (6701, 6 mm, both orders, the preset `plex_6mm`, one scan each, the networks built with the prototype's own solve so that slow blood shows more weakly) and looked at by me in two crops of 1.6 mm (`pictures/render/e6701_crops.png`; I am an AI vision model). At 12 um a pixel and with the noise of that preset the capillaries lie near the noise in both pictures. The place of the largest gap of order A reads a little darker than the same place in order B, and I could not tell it from the other cells between vessels; the place of the island reads the same in both. One eye, one scan, unfinished code: a look, and nothing is concluded from it.

## 6. The two orders (coordinator's note of 12:09)

Built by the first judge on EIGHT judging eyes (6701, 6702, 6801 to 6804, 6921, 6922), each in the 3 mm, the 4 mm and
the 6 mm field: **A** as frozen (no bed in the graph of the removal, bound 1.0 mm); **B** round 1's bed laid first
and staying in the graph, bound 1.0 mm (`{"bed0": "before"}`); and the delivered pattern as the yardstick at 6 mm.
Summed again by me; table per eye: `judge/work/order_tables.md`. Round 1's bed stands for "a bed in the graph"; it
is the bed that is to be replaced.

| | 3 mm at the fovea | 4 mm about (0.5, 0) | 6 mm at the fovea |
|---|---|---|---|
| 1. left on no way, A: vessels in the field proper (rows) / pieces in what is saved (count on the built graph) / blind ends | 0 / 0 / 0 in 8 of 8 | 0 / 0 / 0 in 8 of 8 | 0 / 0 / 0 in 8 of 8 |
| the same, B | 0 / 0 / 0 in 8 of 8 | 0 / 0 / 0 in 8 of 8 | 0 / 0 / 0 in 8 of 8 |
| the same, the delivered pattern | - | - | 24 vessels, 2.46 mm in one eye of 8 (6701: the island and round 1's capillaries on it) |
| 2. superficial bed that A takes and B keeps, field proper: mm, median (least to most) | 0.71 (0.00 to 4.03) | 5.46 (3.32 to 8.43) | 10.92 (6.19 to 18.88) |
| as a share of the superficial bed of the field, % | 0.26 (0.00 to 1.59) | 1.12 (0.82 to 1.88) | 1.28 (0.72 to 2.02) |
| taken out of what is saved by the removal, % of the length not drawn: A | 0.80 (0.36 to 1.23) | 0.93 (0.64 to 1.46) | 0.94 (0.74 to 1.29) |
| the same, B | 0.53 (0.30 to 0.76) | 0.50 (0.38 to 0.77) | 0.54 (0.41 to 0.77) |
| 3. the holes | section 5.1: the largest gap of the superficial bed 182 um in A, 179 in B | 276 in A, 206 in B | 301 in A, 237 in B; 24.5 places emptied per field, a gap wider than 200 um about 5.5 of them |
| 4. blood in what B keeps and A takes, in network B: its mean speed over its bed's, by eye | (too little to say) | 0.38 (0.13 to 1.22) | 0.51 (0.23 to 0.84) |
| share of its length below a tenth of the bed's mean speed | - | 0.53 (0.44 to 0.67) | 0.50 (0.33 to 0.59) |
| the same share for the superficial bed around it | - | 0.15 (0.14 to 0.17) | 0.16 (0.15 to 0.18) |
| share of its length without any flow | - | 0.08 (0.00 to 0.24) | 0.02 (0.00 to 0.14) |
| 5. the same tissue in two fields (A1), what the smaller field saves, each comparison both ways | A, these eight eyes: 74 comparisons, 8,425,802 pieces of the smaller fields: 0 without the same piece, 0 other lumen, 0 other label | B: 24 comparisons (3 in 4, 3 in 6, 4 in 6; 8 eyes), 3,977,572 pieces, 332,617 of them of round 1's bed: 0, 0, 0 | |
| seconds / MB of a build, median: A; B | 11.9 / 369; 12.4 / 408 | 15.8 / 468; 15.1 / 496 | 24.8 / 581; 27.1 / 645 |

**1. Both orders leave nothing on no way** in what is saved, in 24 fields each. B keeps the wide parts of eyes 6801 and
6803 (0.69 and 0.76 mm across: round 1's capillaries carry them) and takes the island of eye 6701.

**2 and 3. What A costs over B** is 1.3 % of the superficial bed of a 6 mm field (0.7 to 2.0 %), 0.3 % of a 3 mm
field (0 to 1.6 %), in about two dozen places per 6 mm field, and with it the holes of section 5: in the superficial
bed alone, not in a slab that holds half of the intermediate bed.

**4. Is what B keeps a quiet capillary that a real bed might have, or blood that stands? Half and half.** It runs at
half of its bed's mean speed, and HALF OF ITS LENGTH RUNS BELOW A TENTH of that mean, where a sixth of the bed around
it does. So about half of what B keeps looks like its bed and about half all but stands; 2 % of it (up to 14 % in one
eye; 8 % and up to 24 % in the 4 mm field) has no flow at all in the saved network, because the capillary of round
1's bed that carries it is cut by the edge of what is saved. In the two wide parts by themselves, under order B, by the same solve in the 6 mm field: the part of eye 6801 (4.5 mm, on one node of a live vessel) runs at 1.395 mm/s where its bed has 1.633, with 11 % of its length below a tenth of the bed's mean (the bed itself: 16 %) and none below a hundredth: carried by round 1's capillaries it runs like its bed. The part of eye 6803 (5.9 mm, on drawn veins only) runs at 0.417 mm/s where its bed has 1.440, with 40 % of its length below a tenth and 8 % below a hundredth: slow, and two fifths of it all but standing. (The mended bed with "revive" carried the same two parts at 0.024 and 0.157 mm/s by its judge's report; joins left them at 0.180 and 1.136 mm/s in the mean, 0.117 and 0.135 in the median: section 4.4.).

**5. Does B keep the same tissue at the halo of 1.0 mm? On these fields, yes**: 24 comparisons, 0 differences, round
1's bed among the pieces. Three things do not carry over from A, though (all read from the records of the same
builds): under B the last peel of blind ends, which has no bound, has work in nearly every build (links taken in 23
of 24, 78 in the median), where under A it takes none in any build; under B small dead twigs stand in the halo after
the removal (3 of 24 builds: 24, 55 and 75 pieces; none in what is saved), because the long capillaries of the bed
never go and widen the branch that a twig hangs on; and whether a part that the bed carries has flow in a saved
network hangs on where the field is cut.

### 6.1 Which order for a first data set of macular fields: A, as frozen

Said plainly, with what each costs:

- **A costs holes in the superficial bed**: nothing to speak of in a 3 mm field (0.3 % of the bed, the largest gap
  182 um against 179), 1.3 % of the bed and about two gaps wider than 250 um in a 6 mm field. Picture and label stay
  at one: what is drawn carries blood.
- **B costs labels on blood that stands**: about half of the 5 to 11 mm per field that it keeps runs below a tenth of
  its bed's speed, and some of it has no flow at all in the saved network. That is the fault this stage was opened
  for (a capillary without signal, drawn and labelled), kept by the count and not in substance. And B does it with a
  bed that is to be replaced. It is not all hollow, and that has to be said: of the two wide parts, round 1's long
  capillaries carry the one of eye 6801 at 0.85 of its bed's speed, with less of it slow than of the bed around it;
  the one of eye 6803 at 0.29, with two fifths all but standing. Such a cell is not beyond perfusion; what it lacks is
  a connection across the sleeves, and a few long capillaries of another layer gave one of the two that.
- **With the bed that is to come, B is not on offer.** Read in the mended bed's code and design
  (`octa/round3/nfl2/build/proto/nfl.py`, `design.md` 2.1; nothing built by me): that bed is laid "after
  `wire.prune_dead` and `wire.tie_bare_tips`" and READS what the removal left standing; a piece of it is made only on
  an ear between two feet on vessels that lie on a way. So (i) to lay it first, the pattern would have to know which
  vessels lie on a way before the removal has run: the block search would have to run twice; (ii) with "revive" off,
  no piece of it touches a dead part, so a removal after it decides beds 1 to 3 exactly as without it: B with the
  mended bed IS A; (iii) with "revive" on, it carries the dead parts it can reach, and its judge measured what that
  gives in the two wide parts of eyes 6803 and 6801: 0.157 and 0.024 mm/s where the bed around has 0.667 and 0.690,
  47 % and 91 % of the length below a tenth of the bed's mean (that judge's numbers, read from its report, not checked
  by me). So the superficial bed that A takes and round 1's bed carried, 3 to 19 mm per field, is not what the choice
  of an order can bring back once round 1's bed is gone.
- **What I cannot say without building it:** how much of those 3 to 19 mm the mended bed with "revive" on would
  reach if the removal ran after it (its record in the stage before was made with the removal already run at 0.5 mm,
  so it shows only the wide parts); whether a removal with the mended bed in its graph keeps the rule of the same
  tissue at a halo of 1.0 mm (its ears have a bound of 0.45 mm, so the sum would grow by that); and what either does
  outside the macula, where that bed is not judged fit.

So: order A, the bound of 1.0 mm, the mended bed laid afterwards with "revive" off; 3 mm fields first, where the cost
is small; 6 mm fields with the holes named and the slab of the instrument checked against section 5.3. The cells that
lose their superficial bed are a matter for the plan of an eye and the solve (section 11, point 10), not for an order
of two steps.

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
  process and asked it again on the graph without the links that had gone, in 34 builds of the frozen copy (the
  6 mm fields of 22 judging eyes, the ten edge fields of section 8, the builder's own case and a tile that
  holds its place). **In both builds in which the mended rule left anything standing, what it left is narrower than
  the bound, and the same rule asked a second time takes all of it:**

  | build | the branch with all that hangs on it | goes in the first application | left standing | asked again |
  |---|---|---|---|---|
  | eye 6922, 3 mm about (-8.8, 0): a judging eye, at the temporal rim of the finely meshed tissue | on 5 places of drawn veins only; 1.51 mm across, 4.24 mm of vessel | a branch on one node of it, 0.71 mm across: 1.60 mm | 2.64 mm, 0.81 mm across, 0.12 mm outside what the field saves | all of it goes (255 links); a third time nothing |
  | eye 6916, 6 mm at the fovea: a shaping eye, the builder's own case (section 9, row 14) | on 3 places of drawn veins only; 1.03 mm across, 2.67 mm | branches on it of up to 0.39 mm across: 0.76 mm | 1.91 mm, 0.77 mm across, in the halo | all of it goes (196 links); a third time nothing |

  In the other 32 builds nothing was left and a second application takes nothing. Under the OLD bound the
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

## 8. Tries to break it (task 5)

All with the frozen copy as it is; "0 / 0 / 0" is vessels on no way, blind ends and islands in the field proper by
the second judge of round 3's rows, and "nothing in what is saved" is the count on the built graph.

| try | fields | result |
|---|---|---|
| **The edge of a field through a dead part** (first judge, C2 a). The two wide parts of eyes 6801 and 6803: the edge of the field proper, of what is saved and of the built box through the middle of the part, and the part just inside the built box; from two sides and from above; each held against a 5 mm field that holds them all | 2 references of 5 mm, 14 fields of 3 mm | 0 / 0 / 0 in all 16; nothing in what is saved; the same tissue as the reference in what the small field saves, 8 pairs, 808,550 pieces, 0 without the same piece, 0 other lumen, 0 other label. The part goes in every field that holds it or a piece of it |
| **A large and a small avascular zone at the edge and in the corner of a field** (first judge, C2 b): eye 6927 (zone 0.33 to 0.47 mm, the largest of the 22) and eye 6702 (0.14 to 0.23 mm, the smallest); the fovea on the edge of what is saved, 0.7 mm outside it, and on the edge of the built box | 2 references, 6 fields | 0 / 0 / 0; the same tissue in 6 pairs (682,111 pieces, 0 differences). Where the built box cuts the zone, the removal takes 19 to 34 pieces of the ring about it, every one at least a halo outside what is saved |
| **The mid-periphery** (first judge's fields "edge", C2 c: 3 mm about (-4.3, 0), (0.8, 4.0), (0.8, -4.0), (-3.6, 3.2), eye 6802). They are NOT at the edge of the tissue: the finely meshed ellipse of the engine has semi-axes of 11.2 and 8.8 mm | 4 | 0 / 0 / 0; nothing in what is saved; the mend takes nothing there that the old bound left |
| **The edge of the finely meshed tissue** (second judge, queue sj2): 3 mm fields at the limit of what the specification's `check_field` accepts, superior (0, 6.5), inferior (0, -6.5), temporal (-8.8, 0), nasal beyond the nerve head (8.8, 0), and the specification's "temporal field" (-4.24, 4.24); eyes 6802 and 6922 | 10 | 0 / 0 / 0 in all ten; nothing in what is saved. BEFORE the mend the nasal field of eye 6802 holds 2.73 mm of the superficial bed on no way in what is saved (1.08 mm in the field proper), a part on 7 places of drawn veins only; the mend takes it. **ONE FIELD KEEPS A DEAD PART IN ITS HALO AFTER THE MEND**: eye 6922 about (-8.8, 0): 17 vessels, 2.64 mm by the removal's own record, superficial bed, on places of drawn veins only, at x -11.24 to -10.82, at the rim of the ellipse, 0.12 mm outside what the field saves. The whole branch is 1.51 mm across; what is left of it is 0.81 mm across, and the same rule asked again takes it (section 7.2). It is one of two builds of the frozen copy, of 177, with anything on no way in its built box; the other is the builder's own case, two rows down |
| **That part, nearer** (second judge, queue sj4): two fields of 1.5 mm that `check_field` accepts and whose saved corner comes nearest to it; and a probe, a field about the part itself | 2 (+1 that does not build) | 0 / 0 / 0, nothing in what is saved, nothing left in the built box: there the same tissue of the halo is decided otherwise. The probe field (about (-10.9, -1.1), outside what `check_field` accepts) stops the prototype with `ValueError: zero-size array` where it grows the intermediate bed: no refusal by name. The prototype's, not the mend's |
| **The builder's own case, in a field that holds its place** (second judge, queue sj7). The 6 mm field of shaping eye 6916 leaves 1.91 mm standing in its halo, about (4.9, 4.3) (the builder's claim 14; built again here: section 9). The tile of 6 mm about (3, 3) of a 12 mm field has that place in its field proper | 1 | 0 / 0 / 0; nothing on no way in what is saved or in the built box, and no dead branch wider than 0.5 mm at that place at all (before the mend neither). In the 6 mm field all of that part lies at x 4.63 to 5.08, OUTSIDE the box in which that build grows its beds (the built box with its pad ends at x 4.48): vessels that hang on drawn veins beyond that box. The builder's one case of "a part wider than the bound" is the edge of a box, not tissue |
| **How wide the dead branches are, by the rule's own measure** (second judge, queue sj6: the copy's decision held in the process; records only) | 34 | 6 mm at the fovea: in the built boxes of the 6 mm fields of 22 judging eyes there are 90 dead branches wider than 0.5 mm (1 to 8 per eye), 12 of them with a piece in what the field saves, in 7 eyes; 4 are wider than 0.75 mm (1 with a piece in what is saved) and none is wider than 1.0 mm; the widest is 0.902 mm (an island, in the halo of eye 6927). Of the 78 that lie in the halos alone, 76 reach to within 0.1 mm of the edge of the built box or beyond it: they are the cut of the box, not tissue (a field that holds the place grows its beds there). The edge of the fine tissue: in the built boxes of the 10 edge fields there are 25 dead branches wider than 0.5 mm (1 to 5 per field), 2 with a piece in what the field saves; 5 are wider than 0.75 mm and 1 wider than 1.0 mm; the widest: 1.51 (eye 6922, 5 places of drawn veins only, in the halo, 0.29 mm inside the built box), 0.91 (eye 6922, one place of a drawn vein, at the edge of the built box), 0.88 (eye 6922, one node of a live vessel, at the edge of the built box), 0.88 (eye 6802, 7 places of drawn veins only, in what is saved); of the 23 in the halos alone, 18 reach to within 0.1 mm of the edge of the built box or beyond it. A branch in a halo can be the cut of the box (the row above), so the widths that count are those with a piece in what a field saves: 0.760 mm at most in the macular fields, 0.879 mm in the nasal edge field of eye 6802 |
| **A 12 mm field in tiles** (first judge, C2 d): eye 6803, four tiles of 6 mm about (+-3, +-3) | 4 | 0 / 0 / 0 in every tile; nothing in what is saved; the strips that two tiles both save are the same piece for piece: 5 pairs, 152,438 pieces, 0 differences |
| **Fields away from the macula** (first judge, C3: 3 mm about (-3.0, 2.0) and (2.6, 3.0), the six judged eyes) | 12 | 0 / 0 / 0 in all twelve; nothing in what is saved or in the built box |
| **A halo below the bound** (first judge, C1): 0.6 and 0.8 mm in place of 1.0 | 8 | section 3, A3 |
| **A second application of the rule** (second judge; a graph drawn by hand, and 34 builds in which the copy's own decision was asked again) | 34 | section 7.2: the rule is not a fixed point. In the two builds in which it left anything standing, asked again it takes all that it left; in the other 32 it takes nothing more. Nothing of it in what any field saves |

**What this bears.** In no field that the specification accepts did the mended removal leave anything on no way in
what is saved, and no pair of fields disagreed about a piece that both save. It was not broken where it was tried.
What the tries do show is where it CAN break, and that nothing guards the place:

1. **At the rim of the finely meshed tissue a dead branch wider than the bound exists** (one of ten edge fields:
   1.51 mm with all that hangs on it), and the rule left 2.64 mm of it standing 0.12 mm outside what is saved.
   `check_field` tests the field with its margin against the ellipse and says of itself that "the halo is not
   tested". Two accepted fields that come nearest hold nothing of it; a third layout might. The rule is a bound, not
   a proof.
2. **The bound has less room at the edge of the fine tissue than in the macula.** With a piece in what a field
   saves, the widest dead branch of the macular fields is 0.760 mm across by the rule's own
   measure (eye 6803; then 0.733, eye 6935, and 0.717, eye 6931; the builder gives 0.71 for its shaping eyes):
   0.24 mm under the bound. In the nasal edge field of eye 6802 it is 0.879 mm: 0.12 mm under the bound. That is 22
   eyes in the macula, the builder's 24 beside them, and two eyes at the edge. A data set of
   some hundred eyes will meet a branch wider than 1.0 mm sooner or later; the removal then leaves a part of it
   standing, which can be narrower than the bound, and says so in its record, and NOTHING reads that record: no step
   of the pattern and no writer of a data set refuses a field whose record says that something on no way is left in
   what is saved (section 10).
3. **What is left standing is not what the words say.** "A branch wider than the bound stays" reads as if a wide
   dead net stayed whole. In both builds where anything stayed, the rule had taken the smaller branches on it and
   left a net of 0.77 and 0.81 mm, which the same rule takes when it is asked again (section 7.2). And one of the two
   cases, the builder's own, is no dead tissue at all but the cut of the built box.

## 9. The builder's claims, one by one

"Reproduced" means: measured here on eyes that the builder did not build, or on the builder's own networks by bytes.

| # | claim of the summary | held how | verdict |
|---|---|---|---|
| 1 | The pattern as it is leaves a dead part wider than 0.5 mm in what is saved in 8 of 24 shaping eyes, 17 of 96 fields; nine parts of 0.54 to 0.71 mm; all superficial bed | not built again on the shaping eyes but for two spot checks (eye 6911 at 4 mm and eye 6916 at 6 mm, before and after: both as the builder says; row 14). On the 22 judging eyes: section 2.1 | reproduced in kind: 6 of 22 judging eyes hold something on no way in what the 3 or 4 mm field saves (7 of 22 at 6 mm), every one in a dead branch wider than 0.5 mm by the rule's own measure, all superficial bed but for 0.3 mm |
| 2 | "eight hang on one node, one on one place of a drawn artery"; "no case holds a node of a drawn vein" | the judge's count gives what every part hangs on (section 2.3) | NOT the judging eyes: of their eleven parts, four hang on one node of a live vessel, three are islands, and FOUR hang on places of drawn veins only (eyes 6803, 6927, 6928 and the nasal edge of 6802). The builder's reading "not a missing pathway" rests on a sample without that kind |
| 3 | "From 0.75 mm on nothing is left in any of the 96 fields"; the bound "a third above the widest part seen" | widths by the rule's own measure, the copy's decision held in the process (section 2.1) | NOT the judging eyes: the branch of eye 6803 is 0.760 mm across, and one of 0.879 mm lies in what an edge field of eye 6802 saves. A bound of 0.75 mm would have left a part of both standing. The bound of 1.0 mm has 0.24 mm of room over the widest branch in what a macular field saves and 0.12 mm at the edge of the fine tissue |
| 4 | Why: the seam (the sleeves of arteries); built without sleeves every one of the nine is gone | first judge's probe on the three judged parts, the prototype without sleeves (the 4 mm fields of eyes 6801, 6803 and 6701 built with `sleeve_scale` 0, no bed 0, bound 0.5 mm; records only) | reproduced on three parts of other kinds: without sleeves nothing lies on no way in what is saved or in the built box of any of the three fields (with sleeves: 442, 558 and 147 pieces), the part on drawn veins only and the island among them; the length not drawn in what is saved grows by 10 to 14 % |
| 5 | Candidate (a), the bound: nothing left in what is saved in any field; nothing added | sections 2 and 4 | reproduced on 22 eyes, but for "nothing added": the ties of bare tips that the removal leaves bare are new vessels (2 eyes of 22: 6 and 12 pieces) |
| 6 | Candidate (b), a join: on a way by the graph; blood all but stands in three of the four large parts; 58 % of the length made live below a tenth of its bed's mean | second judge, the copy's switch "join" on eyes 6801, 6803 and 6701, the solve of the second judge of round 3 (section 4.4) | reproduced: 62 % and 53 % of the length of the two wide parts below a tenth of the bed's mean (policy "lack"), 99.6 % and 55 % (policy "both"); the island of eye 6701 runs at a fifth of its bed's speed and stands no more than its bed |
| 7 | Candidate (c), the hashed capillary under an artery: removes six of nine | not built | not checked |
| 8 | Candidate (d), a feed from the artery: blood runs 3 to 12 times too fast | second judge, policy "feed" on eyes 6801 and 6803 | reproduced in kind: 4.2 and 2.3 times the bed's mean speed |
| 9 | The rule is the prototype's function with one number changed; with its switches back the copy builds the delivered networks | bytes (section 7.1) | reproduced |
| 10 | A1: 15,617,458 pieces, 0 differences | the same script on the judging eyes (section 3) | reproduced on other eyes: 11,191,791 pieces in 105 comparisons, each both ways pieces, 0 differences |
| 11 | A2: the same bytes with hash seeds 1 and 4242, three fields | six fields of the judging eyes, seeds 0, 1, 4242 and one not set | reproduced |
| 12 | A3: "the removal alone reaches 0.81 mm"; with 0.5 mm of halo left the bound decides 195 pieces otherwise in two fields | four boxes built with a halo of 1.5 mm and cut (first judge) | not seen: 0 pieces decided otherwise down to a halo of 0.4 mm in all four. The builder's fields were not built again |
| 13 | A3: with a halo of 0.8 mm the deep bed moves 10 and 13 lumens in two fields near the nerve head; growth reaches 0.93 mm | four macular fields with halos of 0.8 and 0.6 mm (section 3) | not seen at 0.8 mm (four of four the same); at 0.6 mm two of four differ in the deep bed, up to 74 um inside what is saved. Built again with the DELIVERED bound (the prototype without bed 0, bound 0.5 mm; first judge's queue, C3), the same two fields differ from their default build in the same pieces and the same lumens to the digit (5 lumens; 11 and 15 pieces and 15 lumens): it is growth's reach that a halo of 0.6 mm cuts, not the removal's The fields near the nerve head were not built |
| 14 | A4: one dead part wider than the bound stays in the halo of one field of 96 (eye 6916, 6 mm) | spot check (the 6 mm field of eye 6916 built before and after the mend) | reproduced to the digit as a count: 11 vessels, 1.913 mm left standing in the built box by the removal's record (240 pieces, 2.49 mm by the judge's count; on 3 places of drawn veins only, about (4.9, 4.3)), none of it in what is saved. NOT as a reading: the part is wider than the bound (1.03 mm) only with smaller branches that the rule takes in the same step; what stands is 0.77 mm across and the same rule asked again takes it; and all of it lies outside the box to which the 6 mm field grows its beds: the tile of 6 mm about (3, 3), which has the place in its field proper, holds no dead branch there (sections 7.2 and 8). And eye 6911 at 4 mm holds the two parts that the builder names (0.572 and 0.622 mm across, 3.69 and 3.09 mm, each on one node of a live vessel) before the mend and nothing after it |
| 15 | A5: 3 mm in 8.9 to 12.0 s and 357 to 379 MB; 6 mm in 20.5 to 36.2 s and 567 to 592 MB | every build of the judges (section 3) | reproduced: 3 mm 11.2 (32.8) s in the median (the most) and 365 (462) MB, under a load of 3 to 8; 6 mm 23.6 (61.1) s and 578 (636) MB |
| 16 | Taken out of what is saved: 0.79 / 0.84 / 0.85 % of the length not drawn in fields of 3 / 4 / 6 mm; target H3 (0.5 %) not met | the removal's own record on the judging eyes (section 4.1) | reproduced, and more on these eyes: 0.84 / 0.91 / 0.90 % (22, 22 and 14 eyes) |
| 17 | The two deeper beds do not move; superficial amount, loop area, closedness move in the third digit | the rows of the second judge of round 3 on the 6 mm fields (section 4.2) | reproduced for the amounts; loops at 2 mm nasal were measured before and after the bound only (no change in three eyes) |
| 18 | Mean speeds up 7 to 10 % in all beds, "which is the absence of bed 0 in the solved network" | order A against order B, 6 mm (section 6) | reproduced in kind for the superficial bed |
| 19 | Gaps: the largest gap of a 6 mm field 201 (165 to 273) um delivered, 231 (186 to 283) um mended; the largest is the order's in 19 eyes, the bound's in 0 | another definition (the sleeves not barred), 8 judging eyes (section 5) | the sizes are larger by my definition; "the bound's in 0" is NOT the judging eyes: the bound made the largest gap of the field in 2 of 8 |
| 20 | Through all beds the largest gap does not change | section 5 | reproduced: 98 um before the mend and 101 um after in the median of 8 eyes (6 mm); 98 um delivered |
| 21 | The other order (round 1's bed first, bound 1.0): nothing left in 96 fields; 1.1 mm more taken than delivered in all 96 together | built on 8 judging eyes (section 6) | reproduced in kind: nothing left in what is saved; order B takes 2.46 mm that the delivered pattern keeps in one eye of 8 (the island of eye 6701 with 0.92 mm of round 1's bed on it), nothing in the others  |
| 22 | In the delivered networks the parts that the order takes ran at 0.2 to 0.8 of their bed's mean speed, 45 % of their length below a tenth of it | order B on 8 judging eyes (section 6) | reproduced: at 0.51 of the bed's mean speed in the median of 8 eyes (0.23 to 0.84), 50 % of the length below a tenth of it (0.33 to 0.59); 6 mm fields |
| 23 | "Nothing of it is built with the mended bed" | - | true, and the same holds here |
| 24 | The root: in the engine's own tree the sites of the nine places hang on the arteries that bound them (62 to 100 % of their demand); the pattern has no pathway there | not checked | not checked |

## 10. Faults that are new, or that the builder's account does not carry, the most serious first

"New" means: not in the builder's summary, design or amended text.

1. **A bound is not rule A4, what it leaves is not what its words say, and nothing reads the record.** After the
   mend, of a dead branch that is wider than 1.0 mm with all that hangs on it a part stays. With a piece in what a
   field saves, the widest branch is 0.76 mm in the macular fields of 22 eyes and 0.88 mm in one of ten fields at the
   edge of the fine tissue (0.12 mm under the bound); one edge field holds a branch of 1.51 mm in its halo, of which
   2.64 mm stood (section 8). The removal counts what it leaves in what is saved, and no step refuses a field for it:
   the prototype saves the network, and the specification has no test and no refusal on that entry. For a data set
   that is to train methods, "left standing in what is saved" has to be 0 or the field is not written. *From:* the
   rule itself (old and new), and the amended text, which keeps "stays where it is and is counted".
2. **Parts that hang on places of drawn veins only: a kind that the builder's nine cases do not have, and what the
   removal leaves of them.** Eyes 6803 (5.88 mm, on 12 venous places), 6927, 6928 and the nasal edge field of eye 6802
   hold such parts (section 2.3); the builder: "no case holds a node of a drawn vein". Two things follow. The judges'
   count "vessels without flow" does not see them (blood runs from one venous place to another: 0.084 mm/s in the
   mean in eye 6803, 90 % of the length below a tenth of the bed's mean; first judge), only the graph rule does. And
   when the part goes, **the drawn venules that it hung on stand alone in a place without superficial capillaries**
   (eye 6803: two venules in a strip of about 0.9 by 0.3 mm), each tied to another bed by a tie of 0.03 to 0.07 mm. A
   reader of a picture of the superficial bed sees venules that drain nothing.
3. **The rule as coded is not a fixed point, on real graphs at the bound of 1.0 mm too, and the amended text says
   the opposite of the code about one kind of strand that makes it so** (section 7.2). Shown on two hand-made graphs,
   one of each judge. Under the old bound it left small parts standing in what a real eye's field saves (6927). At
   1.0 mm, in both builds in which the rule left anything (each in a halo), what it left was narrower than the bound
   (0.77 and 0.81 mm) and the same rule asked again took all of it; in 32 other builds there was nothing to
   take. Asking it again is no mend at the present halo: the second decision reads tissue up to two bounds away.
   And the builder's own case of "a dead part wider than the bound in a halo" (eye 6916) is the cut of the built
   box: the tile that holds the place has no dead branch there (section 8).
4. **The record of the copy is not the record of the text** (section 7.3): `reach_mm` 0.5 where the text says 1.0; no
   entry for the widest branch taken out; no place and width of what is left; and the text and the note for the port
   tell the port to count "from the widths that the function returns" where the function of specification 9.2
   returns none.
5. **`prune_reach` <= `halo` is a sentence, not a check**, and the sum behind it holds by 0 to 0.07 mm, on a pad of
   0.08 mm that the text does not name (section 3, A3). Two cases that the sentence does not cover, both the other
   way round (a small field keeps what a large one takes), were found by reading and not seen: a dead part that the
   cut of the box turns into an island wider than the bound keeps its small twigs.
6. **The bound makes the largest hole of the field in the two eyes with the widest parts** (eyes 6801 and 6803, 6 mm:
   circles of 297 and 311 um without a superficial capillary, where 8 and 29 um stood before; my
   definition, in which the sleeves are not barred). The builder: "the bound makes it in none" (24 shaping eyes, the
   sleeves barred). Section 5.
7. **The cost that the builder puts down to "the order" is the cost of round 1's bed as a carrier, and the mended bed
   cannot pay it in either order** (section 6): its pieces stand only between feet on vessels that lie on a way, so
   laid first with "revive" off it changes nothing in what the removal decides, and with "revive" on it carries the
   parts with blood that stands (its judge's measurement, not checked by me). The builder's text offers the other
   order as "the same step with `stays` = the pieces of the bed"; with the bed that is to come, that is not so.
8. **Under order B** (not the frozen rule; said because the builder offers it): small dead parts stand in the halo
   after the removal, because the long capillaries of round 1's bed never go and widen the branch that a dead twig
   hangs on (3 of 24 builds: 24, 55 and 75 pieces; none in what is saved); the last peel of blind ends, which has no
   bound, takes links in 23 of 24 builds (78 in the median), where under order A it takes none in any build; and a
   part that round 1's bed carries stands without any flow where that bed's capillary is cut by the edge of what is
   saved (0 to 24 % of the length that order B keeps and order A takes, by field).
9. **The measures, not the mend:** (a) the rows of the second judge of round 3 call a ring of 0.113 mm in the saved
   margin of eye 6803's 3 mm field a "certain island", before and after the mend alike; on the built graph it is
   joined through a junction just outside what is saved. "Certain" is not certain within a few um of the saved edge.
   (b) "Vessels on no way over what is saved" finds 1 to 11 vessels in the margin of most fields after the mend, up
   to 0.25 mm inside the saved edge (section 2.4); every one that could be held against a larger field lies on a way
   there. The builder says this of the rim count; it holds for the whole margin. (c) Eight vessels "without flow" after
   the mend (seven eyes, the same before): in the one field looked at they are capillaries on an
   arterial root that the solve gives no inflow, because another root lies 10 um away and the solve hands out the
   demand on a grid of 20 um (section 2.5).
10. **The prototype stops with a numpy error, not a refusal, on a field without an intermediate bed** (a 1.5 mm
    field about (-10.9, -1.1), beyond the finely meshed tissue). Delivered and mended alike; the port has `check_field`.

## 11. What the port (work package H1) should take from this, beside the builder's note

In the order in which they would bite.

1. **Carry the rule as the code has it: `places.dead_branches(..., reach = 1.0)`, called before the bed of the nerve
   fibre layer, `stays` empty.** That much of the builder's note is right and is held by bytes (section 7.1).
2. **Put version 3's sentence back**: "A strand that is a loop on one node, or a ring without a junction, is a branch
   by itself." A strand with a free end is an edge of the graph; it hangs on the block of its other end and widens that
   branch. Add to test 31 a graph that tells the two readings apart (a net under the bound on one node, with a strand
   with a free end that reaches beyond the bound: the net stays and is counted, the strand goes). Both judges' graphs
   are in `judge/code` (`jd_test31.py`, `sj_fixed_point.py`).
3. **Say in the step that the rule is applied once, and what that leaves.** Applied once (the code) it leaves
   standing what a second application takes: all of what it left in both builds where it left anything (section
   7.2). "Until nothing goes" is another rule: its second decision reads tissue up to two bounds from the vessel,
   which a halo of 1.0 mm does not hold, so the rule of the same tissue would have to be measured again with a halo
   of 2 mm or a bound of 0.5 mm. So: write "once" into the step, keep the bytes, and write that what is left standing
   can be narrower than the bound. Not a matter for the port's builder to settle alone.
4. **Give the record what the text promises, and one thing more**: `reach_mm` = the bound (1.0); the widest branch
   taken out; for what is left in what is saved, the place and the width of every branch; the part beyond
   `prune_small` counted by a second call at 0.5 mm (or a width per piece added to the return of 9.2, said in 9.2).
5. **Refuse, by name, a field that leaves something on no way in what is saved** (`left` with a piece whose middle
   lies in the save box): a `ValueError` in `capillaries.network`, or at the least a flag that the data set command
   refuses. Until then every data set made with the pattern can hold labelled vessels without blood, and the rule A4
   reads "in every field".
6. **Refuse `prune_reach` > `halo`**, and say in 6.2 what the sum rests on: growth is built 0.08 mm beyond the box and
   no link is longer than that.
7. **Test A4 where it can be tested**: on the field proper by the rows, and for what is saved on the built graph
   before the cut (the record). Not on the saved files over the margin: there a cut junction reads as a dead end up to
   0.25 mm inside the edge (section 2.4).
8. **`check_field` and the halo.** The check holds field and margin inside the finely meshed tissue, not the halo.
   One edge field of ten kept 2.64 mm of a dead branch wider than the bound 0.12 mm outside what it saves, and in
   another a branch of 0.88 mm lay in what is saved, 0.12 mm under the bound. Either the inset grows (0.2 mm today)
   or test 60 gets fields at the limit of the check, with the record of the removal held to 0.
9. **The fixtures.** As the builder says: the reference test holds to the checkpoint and cannot hold after H1. What
   the reference networks lose with round 1's bed out of the graph is in every field (section 4.1); it is not the
   bound's doing, and it does not come back with the mended bed in either order (section 6).
10. **For the plan of the solve (work package K), unchanged from the builder's 6.5 and not checked by me**: the cells
    whose superficial bed goes have no feeding pathway in the pattern. Two things seen on the judging eyes belong
    there: a cell can hold a drawn arterial twig whose pathway goes down to the deeper beds only (eye 6801), and a
    cell can hold drawn venules and no arterial place at all (eye 6803). A third is a measurement: carried by a few
    long capillaries of round 1's bed that cross the sleeves, the part of eye 6801 ran at 0.85 of its bed's speed in
    the same solve in which short joins to its own or another bed left it at a tenth, and a feed from the artery
    drove it at four times (sections 4.4 and 6). So what such a cell needs may be a way across, not a root. And a
    solve that hands the demand out on a grid has to give every root a share, however near its neighbour (section
    2.5).

## 12. Not checked, and what the counts do not bear

- **Nothing was built with the mended bed of the nerve fibre layer.** Every bed 0 here is round 1's. What section 6
  says of the mended bed is read in its code and in its judge's report.
- **How much of each eye was built** is the table of section 1: all 22 judging eyes at 3, 4 and 6 mm after the mend;
  before the mend at 6 mm the eyes 6929 to 6936 by the count on the built graph only (no file, no rows, no solve); the
  nerve head for 14 eyes; both orders, the gaps, the holes and the rows of the pattern for 8 eyes; the odd field for
  6 eyes; a 12 mm field in tiles for one eye; the edge of the tissue for two eyes.
- **The builder's census of the shaping eyes** (96 fields) was not built again but for two spot checks; the builder's
  nine cases, its built-without-sleeves probes on them, its candidate (c), its fields near the nerve head with
  smaller halos and its reading of the growth engine's own tree (the root) were not checked.
- **The solve is the second judge of round 3's reading** of specification 5.4 (the demand of the nearest tissue to
  every arterial root, on a grid of 20 um; no flow through the cut of what is saved). Every speed here is by that
  reading. The plan of the solve of the package does not exist yet.
- **No real picture was opened and no paper was read by either judge.** The published numbers are the coordinator's
  notes'. The comparison of section 5 is of a graph, and of a mask drawn from it, with pictures of instruments.
- **Every look at a drawing is that of an AI vision model** (the two judges are the same model), on drawings of
  simulated networks only.
- **The look through the instrument model** (coordinator's note of 12:49): one eye (6701), one scan in each order, two crops; a look and no measurement (section 5.3).
- **The rule applied until nothing goes**, the alternative of section 7.2: no network was built with it and its
  reach was not measured. What a second application would take was asked in 34 builds (section 7.2); in the
  other builds of the frozen copy nothing was left in the built box, so there it takes nothing.
- **Whether a field that the specification accepts can save a piece of what the removal leaves standing** at the rim
  of the tissue: one such part was found in a halo; two fields were tried and held nothing of it; no search was made.
- **The widths by the rule's own measure** (section 2.1) are of the 6 mm fields of 22 of the 22 judging eyes
  and of the ten edge fields; the 3 mm, 4 mm and nerve-head fields were not built again for it.
- **The eight vessels without flow after the mend**: two looked at (one field); the other six not.
- **A field of 12 mm built in one piece** (the specification accepts one at the fovea; by the memory of the 6 mm
  builds it would come near the limit of 2 GB for one process here), **fields outside the finely meshed tissue** and
  **margins other than 0.4 mm**: not built.

## 13. Files

All under `/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/dead/judge/`.

- `findings.md` (this file); `log.md` (both judges, by the clock).
- `work/`: the tables made from the records: `sj_fault.md` and `fault_tables.md` (the fault by field and eye),
  `tables.md` (every field), `c_tables.md` (rule tests, tries to break it, spot checks), `order_tables.md` (the two
  orders), `gaps_tables.md`, `holes_tables.md`, `mnet_tables.md` (rows of the pattern), `text_table.md` (the text
  against the code, 32 rows), `sj_digest.txt` (the second judge's digest), `sj_left.md` (the branches by the rule's own measure and the rule asked
  again, build by build), and the same numbers as JSON.
- `rec/`: one record per build, per measurement and per comparison (`build`, `rows`, `diff`, `flow`, `flowstat`,
  `same`, `cols`, `gaps`, `holes`, `mnet`, `sj`, `left`, `render`, `test31.json`).
- `code/`: the first judge's tools (`own.py`, `text_rule.py`, `jd_*.py`, `q*.sh`) and the second judge's (`sj_*.py`,
  `sj1.sh` to `sj7.sh`); `code_b/`: the second judge of round 3's measuring code, unchanged.
- `pictures/gaps/` (first judge: the largest gaps of eight eyes, three states, superficial bed and all beds) and
  `pictures/sj/` (second judge: the ties, the joins, the wide part of eye 6803): drawings of simulated networks only.
- `proto_0/`, `proto_m/`: the copies that were run. `cache/`: the grown eyes 6921 to 6936 (11 MB each) and links to
  the earlier judges' eyes.
- No network is delivered by a judge; every one can be built again by `code/jd_build.py` with the arguments that its
  record names. The folder holds 235 MB at 16:01 UTC, 190 MB of them the grown eyes of the cache; no network is kept in it.
