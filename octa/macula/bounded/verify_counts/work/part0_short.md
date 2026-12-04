# The bounded variant of the engine's closing stage: check of the rule, the counts and the invariants

Written on 4 December 2026 between 02:45 and @@END@@ UTC by one agent (an AI model), the independent checker
of the answer `octa/macula/bounded/build/bounded_answer.md` on one side of it: the rule, the counts, the
invariants. Everything is under
`/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/bounded/verify_counts/`.
Nothing went into the repository, the package or a document of the package; no file of the colleague, of the
study or of the earlier check was changed. Nobody has checked this check. I opened no picture.

Names: U the unchanged engine; S the studied stage; S0 the same with `refine_template` 0; B- and B0 the
bounded rule (`refine_bound` 2) with template -1 and 0; B\* the bound with a slack of 0.3. A *held channel* is
a tissue site with its parent whose channel carries 0.485 mm2 or more in the unchanged eye; a *row* is a row
of the node table.

## 0. In short

**Verdict, from the side of the counts: fit with changes.** The rule is what the answer says it is, the
answer's numbers are right, and nothing I found forbids the bounded stage as an option that is off by
default; but the patch as it stands is not what could go in (fault 3), two sentences that carry the
recommendation say more than the construction gives (faults 1 and 4), and the eye under the slack depends on
where the stage is stopped (fault 2). Whether the option is worth having, the counts do not say: the strict
bound gains nothing on fresh eyes either, and the slack has not been judged on a picture.

What stands:

1. **The code does what the words say** (section 2). A held channel never selects; a thin site may take only
   a neighbour that hangs on the same held site as itself; so the sites behind every held channel are the
   same sites and its flow the same sum. I found no path by which a held channel loses or gathers blood, by
   reading or by test: after every one of 320 sweeps, on two eyes under the three bounded variants, no held
   channel had moved, no site had another label, no held flow was off (strict) or outside 0.7 to 1.3 (slack),
   no other channel carried 0.485 mm2. The bound holds under eight of nine other settings of the stage that I
   tried; the ninth unties it from the photograph (`refine_below` 1.0).
2. **Off is the same eye** (section 4.4). On eyes 3001, 2004 and 103 the copy at its defaults is the pinned
   engine in every leaf of state and node table but three lists of keys; with the bound off it is the study's
   copy (U, S, S0 on the three eyes, the stage without the hold, a rule that acts while the eye develops).
3. **The colleague's counts are the counts** (section 3.1). On ten of the judging eyes, grown again by whole
   runs of my own and measured by code of my own: the tail, the card, the held vessels, the directions of thin
   rows, the supplying vessels, side branches, rows across circles and straight rows are the colleague's
   numbers to the last digit in 60 of 60 eye-variants; drawn length within 0.9 % and bare tissue within 0.21
   percentage points, for reasons I name. My runs equal the digests the colleague kept of those eyes leaf for
   leaf (42 of 42). The summary follows from the colleague's per-eye results.
4. **The invariants hold** by a checker of my own in 96 of 96 eye-variants (sixteen eyes, six variants): one
   tree with one root in state and table, flow the demand that hangs on a channel (1.2e-15), no crossing of a
   vessel of its own type, no row wider than its parent, the radius a function of flow and type, my count of
   shared edges the engine's, in an eye that has one (3003) as in those that have none. The same eye in two
   processes with different hash seeds: 78 of 78 runs, leaf for leaf.
5. **On the six eyes nobody had used** (3001 to 3006; section 5):

   | | U | S | S0 | B- | B0 | B\* |
   |---|---|---|---|---|---|---|
   | eyes with a row of 40 um and more within 0.6 mm | 0 | 1 | 0 | 0 | 0 | 0 |
   | within 0.85 mm | 1 | 3 | 3 | 1 | 1 | 1 |
   | worst eye: nearest such row (mm) | 3004: 0.665 | 3004: 0.548 | 3004: 0.614 | 3004: 0.666 | 3004: 0.665 | 3004: 0.673 |
   | card: eyes more than two / more than one tolerance too near | 1 / 1 | 1 / 4 | 1 / 4 | 1 / 1 | 1 / 1 | 1 / 2 |
   | held channels within 2.4 mm that keep parent and flow, the flow to 1e-9 (of 2,121) | | 33 | 54 | 2,121 | 2,121 | 219 |
   | ... fallen below 0.485 mm2 / below 0.07 mm2 | | 518 / 122 | 469 / 100 | 0 / 0 | 0 / 0 | 0 / 0 |
   | thin sites within 2.4 mm on another held channel (of 12,159) | | 6,667 | 5,589 | 0 | 0 | 3,523 |

   Under B- and B0 the nearest row of 40 um lies within 0.002 mm of the unchanged eye's in six of six (sixteen
   of sixteen with the judging eyes). S repeats its fault. The unchanged engine has the fault itself in one
   fresh eye of six (3004). B\* moves no count of the tail on the six and moves the rows under them (the
   nearest row of 40 um more than 0.1 mm nearer in two eyes).
6. **The strict bound gains nothing on fresh eyes either**: supplying vessels 24.2 -> 24.7 and 24.5 (S 17.0),
   side branches 3.17 -> 2.93 and 3.06 per mm (S 5.02), rows across 1.2 mm 49.5 -> 45.5 and 46.8 (S 29.5),
   straight rows 15.5 -> 15.7 and 15.5 (S 7.7). B\*: rows 38.0, straight rows 11.7.
7. **The rule stood before the judging eyes** (section 6): the engine's file was last written at 01:35:14,
   the judging eyes were grown from 01:41 and measured once; no trial variant was ever run on them.

What does not stand, or says more than its numbers bear (section 7 has each with evidence and remedy):

1. **What the strict bound keeps is true of the channels and is said of the vessels** (B). In the node table
   a photographed vessel can lie 0.1 to 0.2 mm from its place under B- and B0 (eye 3005: an artery of 40 um
   over three rows by 80 to 127 um), 2 to 3 rows of held channels in 100 have another lumen (a wide row near
   the fovea by up to 9 %, one across 40 um), though no channel changed. The answer has the shares in its section
   5.3; its summary names the sliding feet as the cause, which explains the lumens and not the moves. I showed
   that it is not the last bit of a flow; which rule of the geometry it is, nobody has traced.
2. **Under the slack the eye depends on the round at which the stage is stopped** (B): B\* still moves in
   rounds 110 to 117 of 120 in three of three eyes; 8 to 23 sites and 17 to 106 held flows of an eye differ
   between 40 and 120 rounds. The strict bound does rest.
3. **The patch is not what would go in** (B): it carries the unbounded stage one parameter away; the bound is
   tied to the photograph by two defaults that happen to be equal; two parameters are not validated; one is
   dead; no test has the option on; `black` fails.
4. **"Safe in the tail by construction" is more than the construction gives for B\*** (B): by construction
   the flow of a channel; the tail by test, and threshold counts move.
5. The record (C): "39 of 39" is recorded as a crash after nine checks (it passes now); the development eyes
   were measured by the file of before the fix (no number of eye 6001 differs); the limits of the tables
   cannot be dated but for the tail's; four statements are the 22 eyes and not the rule.
