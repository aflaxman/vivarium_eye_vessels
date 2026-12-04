# The bounded variant of the engine's closing stage: check of the rule, the counts and the invariants

Written on 4 December 2026 between 02:45 and 03:53 UTC by one agent (an AI model), the independent checker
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

## 1. What I did, and on what

- **The code.** Read the patch of the rule against the study's copy line by line, and the functions it calls
  (section 2). Rebuilt the colleague's file from the pinned commit and the two patches (`cmp`).
- **The eyes.** Sixteen, fixed before anything was run: the six that nobody had used (3001 to 3006) and ten
  of the 22 judging eyes (0, 7, 2001, 2004, 2006, 2009, 2011, 103, 104, 108). Each under U, S, S0, B-, B0 and
  B\*, by WHOLE runs of the engine's public functions in a fresh process each (`code/vgrow.py`), 96 runs, and a
  second time in other processes with another hash seed (78 runs). Three copies of the engine were run
  for the identities: the pinned source taken from the commit, the study's copy, the colleague's copy.
- **The measures.** All mine (`code/vmeasure.py`; the anatomy card is the package's), written before I read
  the colleague's `measure.py`, and held against the colleague's per-eye results afterwards
  (`build/results_judge.json`) on the ten judging eyes. The definitions of the supplying vessels, of rows on
  circles and of straight rows I took from the study's `macstats.py` and the counter it calls, which I read
  first: my code for these three is my own and follows the same steps. A checker of the invariants of my own.
- **Probes that the answer does not have**: the bound after every single sweep; the bound under nine other
  settings of the stage; the stage at 80 and 120 rounds; the colleague's own digest function on my runs
  against the digests the colleague kept; the colleague's self-test and `measure.py` run again as copies;
  where a photographed row moves under the strict bound, and whether the last bit of a flow does it.
- **The times**: the colleague's log against the times of the files and the logs of the queues (section 6).

One process of mine at a time, at low priority (`code/queue.sh`; anything that grows or measures an eye
between two jobs through `code/gated.sh`). Not kept throughout: about twenty short Python commands of a second
or less (reading a file, changing a line of a script, a syntax check) ran beside a job of the queue between
02:53 and 03:32, and a waiting loop of mine with a wrong pattern slept eight minutes away (the log has
both). The folder held 290 MB at most and holds under 100 MB now. The copies of the colleague's code that I
ran write into my folder; no file of the
colleague, of the study or of the check was changed; nothing was left outside
`octa/macula/bounded/verify_counts/` (a stray line of a command of 02:49 copied the pinned source to `/tmp/_x`
and removed it in the same breath). I opened no picture: the looking, the report through Vivarium and the
OCTA step are not on my side and I say nothing about them (section 8).

## 2. The rule: the code against the words (item 1)

### 2.1 What was read, and that it is the file that was run

Three copies of the package source lie in `eng/`: `pin` (taken from the objects of commit c632059 with
`git archive`, which only reads the repository), `study` (a copy of the study's
`octa/macula/engine/src`) and `bounded` (a copy of the colleague's `build/src`). Between any two of them only
`retina/plexus.py` differs (`diff -rq`; 23 files each). `patch -p1` of the colleague's
`bounded_against_pinned.patch` on `pin` and of `bounded_against_study.patch` on `study` gives the colleague's
file byte for byte (`cmp`; sha256 c416561a584ab267...), and the study's own patch on the pinned file gives the
study's file (e04694ee...). The patches have 18 and 9 hunks and add 442 and 220 lines (22 and 8 removed) as
the answer says; with blank lines 464 / 23 and 234 / 9. Every run of mine prints the file it imported and
the checksum of its `plexus.py` into its record (`work/eyes/*.json`, `package_file`, `plexus_sha256`).

I read all nine hunks of the patch against the study's copy line by line, and with them the functions they
call (`_remodel`, `_update`, `_flows_and_pressures`, `_path_sum`, `_avoidance`, `shared_sites`, `_finish`).

### 2.2 What bounds the flow of a held channel, exactly

The words of the answer (section 1.2) and the code agree. In the code (line numbers of the colleague's
`plexus.py`):

1. **Who is held** (2244): `held = attached & (par >= 0) & (flow >= refine_below)`, taken once when `_refine`
   is entered. With `refine_bound` set, `_finish` calls `_refine` AFTER its own loop that takes venous vessels
   out of arterial edges (2171 to 2189), so `held` is taken on the eye that the unchanged engine leaves: same
   parents, same draws of the generator up to that point.
2. **Held channels never select** (2259 to 2264): `free = region & ~fixed & (flow < refine_below)` whenever
   `refine_hold or bound`; every sweep moves only `free & (flow < refine_below)` (2293, 2297), and the sweep
   that drives new vessels out of shared edges only `only & free` (2314). A held site therefore keeps its
   parent for the whole stage. The bound implies the hold: `refine_hold` 0 with `refine_bound` 2 grows the
   same eye (probe `P_nohold`, section 2.5).
3. **The label** (2329 to 2339, `_territories`): for every site the first site on its way to the root,
   itself included, that is held or has no parent. It is computed once, before the first sweep (2248).
4. **The one line** (1646 to 1647, `_remodel`): a neighbour whose label is not the site's own label is no
   candidate. The held site of a territory carries its own number as its label, so it is a candidate for the
   sites of its territory and for nobody else; a padded neighbour gets the label -1.
5. **Why that is a bound.** Before the first sweep every thin site has a parent with its own label (by the
   definition of the label). A move gives a thin site another parent with its own label. So after any number
   of sweeps the first held site on the way from a thin site to the root is the one it was: every territory
   is the same set of sites, and the flow of a held channel, which `_flows_and_pressures` sums again from
   `mesh["weight"]` after every sweep (1445 to 1452), is the sum of the same demands. Nothing but the order
   of the sum can change.
6. **The cap** (`refine_bound` 2; 2406 to 2410, `_take_back`): after every sweep, every site that moved in that
   sweep and has a channel on its way to the root (itself included) that is not held and carries
   `refine_below` goes back to the parent it had; repeated until there is no such channel. A sweep begins
   without one (the first by the definition of `held`, the later ones because the loop only ends so), and each
   pass takes back at least one move, so it ends; with no move left the channels are those of before the
   sweep. A mixture of old and new parents is a tree: `_remodel` lets a site take only a neighbour at a lower
   pressure of the field in which the sweep chooses (1645; with a look-ahead level the field of 1633), and
   the old parent lies lower in the same field because every edge has a cost above 0.
7. **With a slack** (2342 to 2374, 2411 to 2424): no label is used; the least and the most that every held
   channel may carry are fixed when the stage begins (`max(0.7 f, refine_below)` and `1.3 f`, each relaxed by
   1e-9); after every sweep the movers that came to hang on a held channel that carries too much, or left
   one that carries too little, go back, by an Euler tour of the tree of held sites. I checked that a mover to
   take back always exists when a limit is broken (the last site below an over-full held site on the present
   way of a newcomer whose own way did not pass it before is such a mover), so the loop cannot end in the
   `RuntimeError`, and it ends because the movers are finitely many.

**What is NOT bounded, by the same reading:** the flow of a thin channel (any regrouping inside its
territory; under `refine_bound` 2 below `refine_below`); thin channels beyond 2.4 mm whose bush reaches inside
(they keep their parent, their flow changes); and everything the geometry makes of the flows: the ROWS of the
node table (section 3.3).

### 2.3 Is there a path by which a photographed channel loses or gathers blood all the same?

| path | in the code | tested |
|---|---|---|
| a thin channel that hangs directly on a trunk | its label is that trunk site; the next trunk site has another label (its own), so it can go only to the trunk site it is on or into the bush at that site | section 3.2: no thin site on another held channel |
| a territory that straddles the reach | `free` is by the place of the site, the label by the tree: a site inside may take a neighbour outside with its own label, a site outside never moves | section 3.2: no site of the whole eye with another label, no site beyond 2.4 mm with another parent |
| the order of the rounds and of the systems, the draw of who may move | none of them enters the argument of point 5 | section 2.5: after every sweep |
| ties | `argmin` takes the first of equal candidates; all of them carry the site's label | - |
| the look-ahead sweep | the same line filters its candidates; the field it chooses in is its own, and the take-back argument of point 6 holds in it | section 2.5 |
| the take-back itself | gives a thin site a parent it had, which has its label | section 2.5 |
| the sweep for new vessels in shared edges (2302 to 2325) | goes through the same `sweep` with the same labels and `only & free`; with `refine_bound` 2 and `refine_below` = `q_vessel` it never has a site to move | not shown to act in any run of mine (its count is 0 in all 75 bounded runs, the probes without the cap and with `refine_below` 1.0 among them; in eye 3003 the one shared vessel is held and stays): code that my runs did not exercise |
| what `_finish` does after the stage | two `_update` calls: pressures, no parent | identity of the trees in two processes |
| a held channel at the floor, with a slack | a held channel of 15 macular sites (0.5196 mm2) may lose none: 14 sites are 0.48497 < 0.485 | section 3.2: none below 0.485 |

I found no such path under the strict bound, by reading or by test.

### 2.4 Three things the words do not say

1. **The bound is a bound on `refine_below`, not on "what a photograph shows".** `held` is `flow >=
   refine_below`; that this is the photograph's limit and the limit from which the two systems avoid each
   other (`q_vessel`) is a coincidence of two defaults (both 0.485) that nothing in the code holds together.
   With `refine_below` 1.0 and `refine_bound` 2 the channels between 0.485 and 1.0 mm2 are thin for the stage
   and regroup (probe `P_below1`, section 2.5).
2. **`refine_bound` and `refine_slack` are not validated.** `bool(...)`, `int(...)` and `>= 2` (2171, 2242,
   2272): 3 acts as 2, -1 acts as 1, a negative slack as none. `parameters()` checks the kind of a value, not
   its range.
3. **`refine_new_vessels_in_shared_edges`** (2307 to 2325) holds, when the loop runs out of its rounds, the
   count BEFORE the last sweep, not what is left after it. It is a diagnostic only, and
   `shared_edges_left`, which `_finish` computes again after the stage (2189), is right.

### 2.5 The bound tested where the answer did not test it

**After every sweep, not only at the end** (`code/vsweeps.py`, `work/sweeps.jsonl`). The colleague's engine is
run as it is; `_territories` and `_take_back` are wrapped from outside, so that the held set, the labels and
the flows of the beginning are kept and the trees are looked at each time the stage has finished a sweep. Eyes
3002 (fresh) and 2001, variants B-, B0 and B\*; 320 sweeps each (40 rounds, two systems, three sweeps and a
look-ahead sweep); the trees at the end are those of my whole runs, array for array.

| after every one of 320 sweeps | 3002 B- | 3002 B0 | 3002 B\* | 2001 B- | 2001 B0 | 2001 B\* |
|---|---|---|---|---|---|---|
| channels that are not held and carry 0.485 mm2 | 0 | 0 | 0 | 0 | 0 | 0 |
| held channels with another parent | 0 | 0 | 0 | 0 | 0 | 0 |
| sites of the eye with another label (strict bound) | 0 | 0 | - | 0 | 0 | - |
| held flows off by more than 1e-12 (strict bound) | 0 | 0 | - | 0 | 0 | - |
| held flows below 0.7 or above 1.3 of the beginning, or below 0.485 mm2 (slack) | - | - | 0 | - | - | 0 |
| largest relative change of a held flow at any sweep | 4.4e-16 | 4.4e-16 | 0.300 | 5.6e-16 | 4.4e-16 | 0.300 |
| sweeps in which the bound took moves back | 265 | 257 | 302 | 262 | 227 | 315 |
| moves taken back | 2,021 | 1,329 | 16,750 | 1,383 | 584 | 15,590 |

**Under other numbers of the stage** (`work/probe`, `tables/probes.md`; eyes 3001 and 2011; these runs are
mine and no part of the judging): is the bound a property of the rule or of the studied numbers?

| setting | eye | held channels of the eye that keep their parent | least / greatest flow of a held channel over what it was | photographed channels lost / new | thin sites within 2.4 mm on another held channel | invariants |
|---|---|---|---|---|---|---|
| the bound without the hold (`refine_hold` 0) | 3001 | 4524 of 4524 | 1 / 1 (to 1e-9) | 0 / 0 | 0 of 1982 | hold |
| the bound without the hold (`refine_hold` 0) | 2011 | 4586 of 4586 | 1 / 1 (to 1e-9) | 0 / 0 | 0 of 1951 | hold |
| the bound with the touch penalty (`refine_touch` 1) | 3001 | 4524 of 4524 | 1 / 1 (to 1e-9) | 0 / 0 | 0 of 1982 | hold |
| the bound with the touch penalty (`refine_touch` 1) | 2011 | 4586 of 4586 | 1 / 1 (to 1e-9) | 0 / 0 | 0 of 1951 | hold |
| the bound at `fine_gain` 6 and 120 rounds | 3001 | 4524 of 4524 | 1 / 1 (to 1e-9) | 0 / 0 | 0 of 1982 | hold |
| the bound at `fine_gain` 6 and 120 rounds | 2011 | 4586 of 4586 | 1 / 1 (to 1e-9) | 0 / 0 | 0 of 1951 | hold |
| the bound with `refine_below` 0.3 | 3001 | 4524 of 4524 | 1 / 1 (to 1e-9) | 0 / 0 | 0 of 1982 | hold |
| the bound with `refine_below` 0.3 | 2011 | 4586 of 4586 | 1 / 1 (to 1e-9) | 0 / 0 | 0 of 1951 | hold |
| no cap (`refine_bound` 1) | 3001 | 4524 of 4524 | 1 / 1 (to 1e-9) | 0 / 20 | 0 of 1982 | hold |
| no cap (`refine_bound` 1) | 2011 | 4586 of 4586 | 1 / 1 (to 1e-9) | 0 / 14 | 0 of 1951 | hold |
| slack 0.3 without the cap (`refine_bound` 1) | 3001 | 4524 of 4524 | 0.700 / 1.297 | 0 / 42 | 623 of 1982 | hold |
| slack 0.3 without the cap (`refine_bound` 1) | 2011 | 4586 of 4586 | 0.714 / 1.296 | 0 / 33 | 615 of 1951 | hold |
| slack 0.05, template 0 | 3001 | 4524 of 4524 | 0.950 / 1.050 | 0 / 0 | 114 of 1982 | hold |
| slack 0.05, template 0 | 2011 | 4586 of 4586 | 0.950 / 1.050 | 0 / 0 | 165 of 1951 | hold |
| slack 1.0 | 3001 | 4524 of 4524 | 0.533 / 1.688 | 0 / 0 | 626 of 1982 | hold |
| slack 1.0 | 2011 | 4586 of 4586 | 0.679 / 1.727 | 0 / 0 | 567 of 1951 | hold |
| the bound with `refine_below` 1.0 | 3001 | 4524 of 4524 | 0.133 / 1.556 | 14 / 35 | 173 of 1982 | hold |
| the bound with `refine_below` 1.0 | 2011 | 4586 of 4586 | 0.579 / 1.867 | 7 / 25 | 157 of 1951 | hold |

- The bound holds with the hold switched off (and then gives the eye of B- in every leaf but the one
  parameter: the bound implies the hold), with the touch penalty on, at four times the gain and three times
  the rounds, and with `refine_below` 0.3.
- Without the cap (`refine_bound` 1) every held channel still keeps parent and flow, and 20 and 14 channels of
  the eye become photograph-wide: the colleague's reason for the cap (15 to 23 an eye on the development eyes)
  repeats on two other eyes.
- With a slack of 1.0 no held channel is lost and none is added: "at no setting does it lose a photographed
  vessel" stands for the slack.
- With `refine_below` 1.0 the bound is a bound on other vessels: 14 and 7 photographed channels of the eye are
  no longer photograph-wide, 35 and 25 are new, a held flow falls to 0.13 of what it was (section 2.4, point 1).

**Is the eye of the bounded stage a property of the rule or of the round at which it is stopped?**
(`work/probe`, the runs `P_Bs_r80`, `P_Bs_r120`, `P_Bm_r120`; eyes 3001, 2011 and 2004.)

| eye | variant | rounds | last round with a move | sites within 2.4 mm with another parent than after 40 rounds | held channels of the eye whose flow is another than after 40 rounds (by over 1 % / over 10 %) | rows of held channels with another lumen than after 40 rounds (over 1 %) | nearest row of 40 um (mm): 40 rounds -> these | rows across 1.2 mm | supplying vessels | thin rows more than 60 degrees off the radius |
|---|---|---|---|---|---|---|---|---|---|---|
| 3001 | B* | 40 | 39 | - | - | - | 1.157 | 37 | 23 | 0.45 |
| 3001 | B* | 80 | 74 | 13 | 87 / 4 of 4524 | 17 of 352 | 1.157 -> 1.158 | 37 | 23 | 0.47 |
| 3001 | B* | 120 | 113 | 18 | 106 / 8 of 4524 | 38 of 352 | 1.157 -> 1.158 | 36 | 23 | 0.47 |
| 3001 | B- | 40 | 13 | - | - | - | 1.162 | 42 | 25 | 0.30 |
| 3001 | B- | 120 | 13 | 0 | 0 / 0 of 4524 | 0 of 352 | 1.162 -> 1.162 | 42 | 25 | 0.30 |
| 2011 | B* | 40 | 38 | - | - | - | 0.559 | 40 | 21 | 0.45 |
| 2011 | B* | 80 | 48 | 3 | 0 / 0 of 4586 | 0 of 319 | 0.559 -> 0.559 | 40 | 21 | 0.45 |
| 2011 | B* | 120 | 117 | 8 | 17 / 0 of 4586 | 3 of 319 | 0.559 -> 0.559 | 39 | 21 | 0.44 |
| 2011 | B- | 40 | 30 | - | - | - | 0.564 | 41 | 22 | 0.26 |
| 2011 | B- | 120 | 30 | 0 | 0 / 0 of 4586 | 0 of 319 | 0.564 -> 0.564 | 41 | 22 | 0.26 |
| 2004 | B* | 40 | 40 | - | - | - | 0.791 | 46 | 28 | 0.43 |
| 2004 | B* | 80 | 62 | 14 | 41 / 2 of 4643 | 8 of 353 | 0.791 -> 0.791 | 45 | 28 | 0.43 |
| 2004 | B* | 120 | 110 | 23 | 61 / 4 of 4643 | 20 of 353 | 0.791 -> 0.791 | 45 | 28 | 0.43 |
| 2004 | B- | 40 | 10 | - | - | - | 1.168 | 48 | 28 | 0.15 |
| 2004 | B- | 120 | 72 | 2 | 0 / 0 of 4643 | 0 of 353 | 1.168 -> 1.168 | 48 | 28 | 0.15 |

- **B- comes to rest, or nearly**: at 120 rounds eyes 3001 and 2011 are the eyes of 40 rounds (last move in
  rounds 13 and 30); in eye 2004 one more move comes in round 72 and two sites have another parent, no row
  another lumen. The colleague's "120 rounds change no row" (the means of the development eyes) holds eye by
  eye on these three.
- **B\* does not come to rest in 120 rounds in any of the three eyes** (last move in rounds 113, 117 and 110).
  What changes after round 40 is small and is not nothing: 18, 8 and 23 sites with another parent; 106, 17 and
  61 held channels of the eye whose flow differs by more than 1 % from the flow after 40 rounds (8, 0 and 4
  by more than 10 %); 38, 3 and 20 rows of held channels with another lumen. The nearest row of 40 um, the
  rows across 1.2 mm (37 -> 36, 40 -> 39, 46 -> 45), the supplying vessels and the direction of the thin rows
  stay. So under the slack the eye is the eye of its seed AND of `refine_rounds`; the answer says that the
  stage "ends by being stopped" (7 of 22 eyes still move in round 40; in my sixteen, 5 in round 40 and 15 in
  the last ten rounds) and had tried more rounds under the strict bound only.

### 2.6 The territories, counted again

`code/vterritories.py` (my walk), sixteen unchanged eyes, both systems (`tables/territories.md`). Within 2.4 mm
an eye has 296 to 424 held channels (46 to 67 of them tips), 1,817 to 2,304 thin sites in 254 to 346
territories; a territory that reaches into the 2.4 mm has 5 or 6 sites in the median, 16 to 18 at the 90th
percentile and 24 to 37 at most; 45 to 57 % of the thin sites hang on a tip, 20 to 22 % have a held parent, 8
to 18 % hang on a held site beyond 2.4 mm; none hangs on no held channel. The colleague's numbers of the
development eyes (324 to 385; 50 to 59; 1,851 to 2,119; 281 to 317; 5 to 7, 16 to 18, 24 to 33; half; 20 %;
12 %) are of the same kind on sixteen other eyes, a little wider at both ends; on the one eye that both of us
counted (2001) every number is the same (297 held, 50 tips, 1,817 thin sites, 254 territories, 6 / 18 / 26).
All sites within 2.4 mm have one demand, 0.034641016 mm2 (19,117 sites of sixteen eyes), as the answer says.
The stage costs 1.7 s of processor time in the median under B- and B0, 2.2 s under B\*, 1.2 s under S, beside
6.3 s for the growth (differences of whole runs in separate processes; the colleague: 1.7, 2.6, 1.1 and 6.1 s).

## 3. The counts again (item 2)

All with `code/vmeasure.py`, which imports nothing of the colleague's code or of the earlier check's (the
anatomy card is the package's own `read_network`, `fovea_clearance` and `targets`). The eyes are WHOLE runs of
the engine's public functions in fresh processes (`code/vgrow.py`: `plexus.run(seed, params)`,
`geometry.vessel_nodes(state)`), not the colleague's copy-and-close. Sixteen eyes, chosen before anything was
run: the six that nobody has used (3001 to 3006) and ten of the judging eyes (0, 7, 2001, 2004, 2006, 2009,
2011, 103, 104, 108: six that the answer names for something, four that it does not). Every table per eye:
`tables/fresh_all.md`, `tables/judge10_all.md`, `tables/all16.md` (64 tables each); pooled counts:
`tables/totals.md`.

### 3.1 Mine against the colleague's, on the ten judging eyes

| quantity (mine) | eye-variants compared | the same | largest difference | where | mine | the colleague's |
|---|---|---|---|---|---|---|
| tail/nearest_ge40_mm | 60 | 60 | 0 |  |  |  |
| tail/nearest_ge60_mm | 60 | 60 | 0 |  |  |  |
| tail/widest_within_0.8_um | 60 | 60 | 0 |  |  |  |
| card/fovea_to_vessel_gt40um_dfd | 60 | 60 | 0 |  |  |  |
| card/fovea_to_vessel_gt40um_dfd_tolerances | 60 | 60 | 0 |  |  |  |
| card/fovea_to_vessel_gt60um_dfd | 60 | 60 | 0 |  |  |  |
| held/within_2.4/channels | 50 | 50 | 0 |  |  |  |
| held/within_2.4/same_parent | 50 | 50 | 0 |  |  |  |
| held/within_2.4/within_1pct | 50 | 50 | 0 |  |  |  |
| held/within_2.4/within_10pct | 50 | 50 | 0 |  |  |  |
| held/within_2.4/below_photo | 50 | 50 | 0 |  |  |  |
| held/within_2.4/below_row | 50 | 50 | 0 |  |  |  |
| held/within_2.4/new_photo | 50 | 50 | 0 |  |  |  |
| held/whole_eye/channels | 50 | 50 | 0 |  |  |  |
| held/whole_eye/same_parent | 50 | 50 | 0 |  |  |  |
| held/whole_eye/flow_bit | 50 | 50 | 0 |  |  |  |
| held/whole_eye/new_photo | 50 | 50 | 0 |  |  |  |
| held/held_largest_relative_change | 50 | 50 | 0 |  |  |  |
| thin_directions/within_30 | 60 | 60 | 0 |  |  |  |
| thin_directions/beyond_60 | 60 | 60 | 0 |  |  |  |
| density/mm_per_mm2_0.8_to_1.5 | 60 | 60 | 0.047 | 0 U | 8.36923 | 8.32226 |
| density/mm_per_mm2_1.5_to_2.0 | 60 | 58 | 0.0541 | 7 S0 | 5.87426 | 5.82012 |
| density/bare_150um_0.8_to_1.5 | 60 | 60 | 0.00212 | 103 S | 0.0738236 | 0.0716999 |
| density/bare_150um_1.5_to_2.0 | 60 | 60 | 0.00203 | 2011 S0 | 0.0447916 | 0.0427636 |
| built_for/supplying | 60 | 60 | 0 |  |  |  |
| built_for/side_branches_per_mm | 60 | 60 | 0 |  |  |  |
| built_for/rows_on_0.8 | 60 | 60 | 0 |  |  |  |
| built_for/rows_on_1.0 | 60 | 60 | 0 |  |  |  |
| built_for/rows_on_1.2 | 60 | 60 | 0 |  |  |  |
| built_for/rows_on_1.2_ge15 | 60 | 60 | 0 |  |  |  |
| built_for/straight_radial_on_1.2 | 60 | 60 | 0 |  |  |  |
| invariants/rows_wider_than_parent | 60 | 60 | 0 |  |  |  |
| invariants/site_rows_with_other_flow_than_state | 60 | 60 | 0 |  |  |  |
| invariants/shared_edges_mine | 60 | 60 | 0 |  |  |  |
| nodes | 60 | 60 | 0 |  |  |  |

Sixty eye-variants (fifty where the unchanged eye has no counterpart). **Every quantity that has one
definition is the colleague's number, to the last digit**: the tail, the card, the held vessels, the
directions of the thin rows, the supplying vessels and their side branches, the rows across the circles, the
straight rows, the counts of the invariants, the number of rows of every table. Where my number is not the
colleague's, I know why:

- **Drawn length per area** (largest difference 0.054 mm/mm2, 0.9 %): I cut every row at the ring (pieces of
  5 um or less); the colleague's number is the check's `strange.from_table`, which gives a whole row to the
  ring its middle lies in.
- **Bare tissue** (largest difference 0.21 percentage points): my grid is 10 um and the rows are sampled every
  5 um; the check's `voids.measure` has a grid of 20 um and samples of 10 um. One count sits on the limit: eye
  2001 under B-, ring 0.8 to 1.5 mm, 3.01 % by my grid and 2.86 % by the colleague's (unchanged: 1.80 % and
  1.64 %), so "above 3 % in no eye" under B- is "in one eye of ten" by mine. The mean of B- is below the
  unchanged eye's by either grid.

That my implementation gives the same digits says that the definitions were unambiguous and that the
colleague's numbers are not an artefact of the copy-and-close or of the check's code; it does not say that
the definitions are the right ones.

### 3.2 The held vessels, channel by channel, and the territories

A held channel is a tissue site with a parent whose channel carries 0.485 mm2 or more in the UNCHANGED eye
(the state, both systems); "within 2.4 mm" is the place of the site. The territories are by my own walk
(`vmeasure.first_held`: for every site of the eye the first held site on its way to the root, in the unchanged
eye and in the variant, always with the held set of the unchanged eye).

**Pooled counts, all sixteen eyes** (both systems)

| | S | S0 | B- | B0 | B* |
|---|---|---|---|---|---|
| held channels within 2.4 mm | 5743 | 5743 | 5743 | 5743 | 5743 |
| ... keep their parent | 5738 | 5738 | 5743 | 5743 | 5743 |
| ... flow to within 1e-9 | 129 (2.2 %) | 178 (3.1 %) | 5743 (100.0 %) | 5743 (100.0 %) | 633 (11.0 %) |
| ... flow within 1 % | 155 (2.7 %) | 208 (3.6 %) | 5743 (100.0 %) | 5743 (100.0 %) | 721 (12.6 %) |
| ... flow within 10 % | 958 (16.7 %) | 1090 (19.0 %) | 5743 (100.0 %) | 5743 (100.0 %) | 2883 (50.2 %) |
| ... fallen below 0.485 mm2 | 1571 (27.4 %) | 1407 (24.5 %) | 0 (0.0 %) | 0 (0.0 %) | 0 (0.0 %) |
| ... fallen below 0.07 mm2 (no row) | 409 (7.1 %) | 317 (5.5 %) | 0 (0.0 %) | 0 (0.0 %) | 0 (0.0 %) |
| channels within 2.4 mm that became photograph-wide | 1052 | 1178 | 0 | 0 | 0 |
| held channels of the whole eye | 74634 | 74634 | 74634 | 74634 | 74634 |
| ... keep their parent | 74629 | 74629 | 74634 | 74634 | 74634 |
| ... flow equal to the last bit | 60517 (81.1 %) | 60574 (81.2 %) | 71071 (95.2 %) | 71659 (96.0 %) | 61399 (82.3 %) |
| ... no longer 0.485 mm2 | 1909 | 1731 | 0 | 0 | 0 |
| new channels of 0.485 mm2, whole eye | 1213 | 1367 | 0 | 0 | 0 |
| largest relative change of a held flow | 7.39 | 7.69 | 5.55e-16 | 4.44e-16 | 0.3 |
| thin sites within 2.4 mm | 32491 | 32491 | 32491 | 32491 | 32491 |
| ... on another held channel than in the unchanged eye | 18270 (56.2 %) | 15554 (47.9 %) | 0 (0.0 %) | 0 (0.0 %) | 9396 (28.9 %) |
| ... with another parent | 17953 (55.3 %) | 14953 (46.0 %) | 5178 (15.9 %) | 3307 (10.2 %) | 11148 (34.3 %) |
| sites of the whole eye whose held channel is another | 18390 | 15678 | 0 | 0 | 9432 |
| sites beyond 2.4 mm with another parent | 0 | 0 | 0 | 0 | 0 |
| rows of the held channels within 2.4 mm (node table) | 5743 | 5743 | 5743 | 5743 | 5743 |
| ... gone | 409 (7.1 %) | 317 (5.5 %) | 0 (0.0 %) | 0 (0.0 %) | 0 (0.0 %) |
| ... lumen more than 1 % off | 4961 (86.4 %) | 5049 (87.9 %) | 170 (3.0 %) | 116 (2.0 %) | 4539 (79.0 %) |
| ... lumen more than 10 % off | 2912 (50.7 %) | 2615 (45.5 %) | 57 (1.0 %) | 39 (0.7 %) | 102 (1.8 %) |
| ... largest change of lumen | 94 % | 100 % | 37 % | 37 % | 44 % |
| ... more than 10 um from where they lay | 2990 (52.1 %) | 2794 (48.7 %) | 243 (4.2 %) | 187 (3.3 %) | 1345 (23.4 %) |
| ... more than 50 um | 210 | 202 | 8 | 6 | 55 |
| ... more than 100 um | 14 | 20 | 3 | 3 | 6 |
| ... largest move (um) | 236 | 249 | 184 | 184 | 233 |
| ... largest move of a row of 30 um and more (um) | 236 | 249 | 127 | 127 | 233 |
| ... flow in the TABLE was 0.485 mm2 or more and is less | 1168 | 1096 | 26 | 15 | 50 |
| wide rows near the fovea (30 um and more, within 1.5 mm) | 713 | 713 | 713 | 713 | 713 |
| ... lumen more than 1 % off | 669 (93.8 %) | 661 (92.7 %) | 13 (1.8 %) | 5 (0.7 %) | 595 (83.5 %) |
| ... largest change of lumen | 67.5 % | 67.3 % | 9.1 % | 4.9 % | 18.5 % |
| ... were under 40 um and are 40 um or more | 124 | 117 | 1 | 0 | 38 |
| ... were 40 um or more and are under 40 um | 15 | 12 | 0 | 0 | 1 |

- **B- and B0, on the six fresh eyes as on the ten judging ones**: every held channel of the whole eye keeps
  its parent (74,634 of 74,634) and its flow (largest relative difference 5.6e-16; 95.2 % and 96.0 % equal to
  the last bit); none falls below 0.485 mm2, none is added anywhere in the eye; of 32,491 thin sites within
  2.4 mm none hangs on another held channel, and no site of the whole eye does; no site beyond 2.4 mm has
  another parent. What the stage does under the bound: 15.9 % (B-) and 10.2 % (B0) of the thin sites within
  2.4 mm take another parent inside their territory.
- **B\***: every parent kept, none below 0.485 mm2, none added; 12.6 % of the held flows within 1 % and 50.2 %
  within 10 %; the largest change 0.300 in every eye that reaches it; 28.9 % of the thin sites hang on another
  held channel.
- **S** on the fresh six: 24.4 % of the held channels fall below 0.485 mm2 and 5.8 % below 0.07 mm2, 2.1 % keep
  their flow to within 1 %, 339 channels become photograph-wide (56 an eye); on all sixteen 27.4 %, 7.1 %,
  2.7 % and 66 an eye. The colleague's numbers of the 22 judging eyes (26.9 %, 6.9 %, 3.2 %, 63) repeat on eyes
  nobody had used. Five held channels of eye 2004 have another parent under S and S0 (the engine's closing
  step after the studied stage), as the colleague says; in no other of my sixteen eyes.
- The territories themselves (`tables/territories.md`, sixteen unchanged eyes): the colleague's description
  repeats (section 2.6).

### 3.3 What the bound does not hold: the rows of the node table

The answer says it (its section 5.3, and point 9 of its summary): the flow of a channel is held, the row
that the geometry draws for it is not. My numbers of the same thing, on other eyes and by other code, are the
lower half of the table of section 3.2 (rows matched by site and type, unchanged table against the variant's;
pooled, all sixteen eyes; per eye in `tables/all16.md`): under B- and B0 none of 5,743 rows of held channels
is gone; 170 and 116 (3.0 % and 2.0 %) have another lumen by more than 1 %, 57 and 39 by more than 10 %, the
largest by 37 %; 243 and 187 (4.2 % and 3.3 %) lie more than 10 um from where they lay, 8 and 6 more than
50 um, 3 and 3 more than 100 um.

The colleague's shares for the strict bound (3.0 % and 2.1 % off by more than 1 %, 0.9 % and 0.7 % by more
than 10 %, largest 37 %, 4.3 % and 3.4 % moved by more than 10 um) repeat. Three things I add:

1. **Under the strict bound a photographed vessel can be drawn a tenth of a millimetre from where it was.**
   Eye 3005 (fresh), B- and B0 alike: an artery of 40 um at 2.1 to 2.3 mm from the fovea (three rows of 39.7,
   41.2 and 39.9 um) lies 127, 104 and 80 um from its place in the unchanged table, and a vein of 29 um
   184 um; parents and flows are the same in state and table (`code/vinspect.py 3005 Bm`). The colleague's
   largest is 237 um (eye 2008). This is not a sliding foot: a foot moves at most 0.45 of its plexus edge
   (`slide_cap`; about 58 um where this artery runs), and these are rows of sites along a trunk. They lie 37,
   127 and 116 um from their own tissue sites in the unchanged table and 164, 68 and 105 um under B-: the
   geometry draws this stretch well off the plexus either way, and draws it elsewhere when the thin vessels
   round it are others. The answer names "a pair" or "a
   crossing" as the cause in one clause of its section 5.3 and shows nothing for it, and its summary names
   the sliding feet only. I did not trace which rule of `geometry.py` it is either. What I did show (`code/vbits.py 3005`, `work/bits.jsonl`): it is not the
   last bit of the held flows. B- drawn again with the held flows of the unchanged eye bit for bit (202 held
   channels of that eye differ in bits) is B- to within 3e-8 um; so it is the thin channels AROUND a held vessel
   that move its drawing. In all sixteen eyes 8 (B-) and 6 (B0) rows of 5,743 move by more than 50 um, six and
   five of them in eye 3005; in the other fifteen eyes no row of a held channel moves by 100 um.
2. **Under the strict bound the lumen of a wide row near the fovea can change by 9 %, and one crosses 40 um.**
   Of the 713 rows of 30 um and more within 1.5 mm, 13 (B-) and 5 (B0) have another lumen by more than 1 %,
   the largest 9.1 % (eye 2004, an artery at 1.38 mm: 31.3 -> 28.5 um); in the same eye a vein at 1.46 mm that
   was 38.2 um is 40.3 um under B-, and a vein 0.39 mm from the fovea is 34.8 um where it was 33.2 um
   (`code/vwide.py 2004 Bm`; in each the channel carries the same flow in both states, and one of the two
   tables draws its row at another flow). The count of the tail did not move in any of the sixteen eyes (section 5), so
   this is a threshold that was not met, not one that cannot be. The cause, traced in one case
   (`code/vwidest.py 3006 Bm`): the widest row within
   0.8 mm of eye 3006 is 28.9 um unchanged and 31.2 um under B-; its channel (artery, site 7311) carries
   1.6628 mm2 in both states and has the same three children by number; in the unchanged TABLE the row carries
   1.2471 mm2, because the foot of a bush of 0.416 mm2 lies before it, under B- that bush hangs on another
   child of the site and its foot lies behind. That is the colleague's explanation, and it is right for the
   lumens.
3. **"No photographed row is lost" is true of the rows; 26 of them (B-) are no longer photograph-wide in
   the table.** Rows of held channels whose flow in the table was 0.485 mm2 or more and is less: 26 (B-), 15
   (B0), 50 (B\*) of 5,743, against 1,168 under S. The length of rows within 2.4 mm that are photograph-wide in
   the table is 99.9 % of the unchanged eye's under B- and B0 in the mean (least eye 98.9 %), 99.5 % under B\*,
   89.8 % under S.

By the way, and not a matter of the variant: the UNCHANGED eye 3005 drawn again with every flow replaced by
the correctly rounded sum of the same demands (3,646 flows differ in their last bit) moves six rows of sites
by more than 1 um and one by 10 um (`work/bits.jsonl`). The geometry decides something on a comparison of
flows that a last bit can turn. CLAUDE.md says that a node table is not the same on every processor; this is
the same thing on one processor.

### 3.4 The direction of thin rows, the drawn length, the bare tissue

Rows under 15 um whose middle lies 0.8 to 1.5 mm from the fovea; shares of their length. Fresh eyes:

**Thin rows (under 15 um, 0.8 to 1.5 mm): share of their length within 30 degrees of the radius**

| eye | U | S | S0 | B- | B0 | B* |
|---|---|---|---|---|---|---|
| 3001 | 0.51 | 0.08 | 0.24 | 0.38 | 0.46 | 0.27 |
| 3002 | 0.46 | 0.12 | 0.21 | 0.41 | 0.45 | 0.25 |
| 3003 | 0.58 | 0.13 | 0.31 | 0.47 | 0.52 | 0.33 |
| 3004 | 0.56 | 0.10 | 0.30 | 0.49 | 0.54 | 0.26 |
| 3005 | 0.45 | 0.07 | 0.12 | 0.41 | 0.43 | 0.25 |
| 3006 | 0.49 | 0.17 | 0.33 | 0.44 | 0.49 | 0.28 |
| mean | 0.51 | 0.11 | 0.25 | 0.43 | 0.48 | 0.27 |

**Thin rows (under 15 um, 0.8 to 1.5 mm): share of their length more than 60 degrees off the radius**

| eye | U | S | S0 | B- | B0 | B* |
|---|---|---|---|---|---|---|
| 3001 | 0.17 | 0.67 | 0.37 | 0.30 | 0.20 | 0.45 |
| 3002 | 0.21 | 0.64 | 0.47 | 0.24 | 0.24 | 0.45 |
| 3003 | 0.16 | 0.61 | 0.33 | 0.23 | 0.20 | 0.35 |
| 3004 | 0.18 | 0.63 | 0.39 | 0.24 | 0.22 | 0.42 |
| 3005 | 0.21 | 0.75 | 0.60 | 0.35 | 0.30 | 0.48 |
| 3006 | 0.17 | 0.48 | 0.36 | 0.23 | 0.20 | 0.40 |
| mean | 0.18 | 0.63 | 0.42 | 0.26 | 0.23 | 0.43 |
| worst eye (greatest) | 0.21 (3002) | 0.75 (3005) | 0.60 (3005) | 0.35 (3005) | 0.30 (3005) | 0.48 (3005) |
| eyes above 0.50 | 0 of 6 | 5 of 6 | 1 of 6 | 0 of 6 | 0 of 6 | 0 of 6 |

On all sixteen: within 30 degrees of the radius / more than 60 degrees off: U 0.50 / 0.19, S 0.11 / 0.63 (more
than 0.50 round the fovea in 15 of 16 eyes; the sixteenth, 3006, has 0.48), S0 0.25 / 0.42 (3 eyes above 0.50),
B- 0.42 / 0.25, B0 0.47 / 0.22, B\* 0.29 / 0.42 (no eye above 0.50; greatest 0.49). The colleague's means of 22
(0.50 / 0.18, 0.11 / 0.62, 0.25 / 0.42, 0.42 / 0.24, 0.47 / 0.21, 0.30 / 0.41) repeat.

**Drawn length per area, 0.8 to 1.5 mm (mm/mm2)**

| eye | U | S | S0 | B- | B0 | B* |
|---|---|---|---|---|---|---|
| 3001 | 8.29 | 6.93 | 6.46 | 8.01 | 7.98 | 7.29 |
| 3002 | 8.05 | 7.99 | 7.27 | 7.77 | 7.79 | 7.80 |
| 3003 | 8.63 | 7.28 | 6.87 | 8.15 | 8.30 | 7.76 |
| 3004 | 8.48 | 7.38 | 6.81 | 8.10 | 8.12 | 7.47 |
| 3005 | 7.86 | 7.07 | 6.34 | 7.54 | 7.63 | 7.14 |
| 3006 | 7.98 | 6.62 | 6.42 | 7.57 | 7.65 | 6.77 |
| mean | 8.22 | 7.21 | 6.70 | 7.86 | 7.91 | 7.37 |
| worst eye (least) | 7.86 (3005) | 6.62 (3006) | 6.34 (3005) | 7.54 (3005) | 7.63 (3005) | 6.77 (3006) |
| eyes more than 10 % below the unchanged eye | 0 of 6 | 5 of 6 | 5 of 6 | 0 of 6 | 0 of 6 | 4 of 6 |

**Drawn length per area, 1.5 to 2 mm (mm/mm2)**

| eye | U | S | S0 | B- | B0 | B* |
|---|---|---|---|---|---|---|
| 3001 | 7.96 | 5.99 | 6.01 | 7.82 | 7.96 | 6.48 |
| 3002 | 8.10 | 6.55 | 6.10 | 8.08 | 7.98 | 6.72 |
| 3003 | 7.81 | 5.62 | 5.77 | 7.40 | 7.35 | 6.16 |
| 3004 | 7.90 | 6.23 | 5.78 | 7.68 | 7.78 | 6.72 |
| 3005 | 8.26 | 6.98 | 6.47 | 7.92 | 7.89 | 6.98 |
| 3006 | 7.16 | 5.97 | 5.44 | 6.82 | 6.88 | 6.04 |
| mean | 7.87 | 6.22 | 5.93 | 7.62 | 7.64 | 6.52 |
| worst eye (least) | 7.16 (3006) | 5.62 (3003) | 5.44 (3006) | 6.82 (3006) | 6.88 (3006) | 6.04 (3006) |
| eyes more than 10 % below the unchanged eye | 0 of 6 | 6 of 6 | 6 of 6 | 0 of 6 | 0 of 6 | 6 of 6 |

**Tissue farther than 150 um from the axis of any drawn vessel, 0.8 to 1.5 mm (per cent)**

| eye | U | S | S0 | B- | B0 | B* |
|---|---|---|---|---|---|---|
| 3001 | 1.16 | 3.69 | 3.11 | 0.58 | 0.73 | 1.56 |
| 3002 | 0.39 | 0.71 | 1.46 | 0.19 | 0.23 | 0.85 |
| 3003 | 0.12 | 3.27 | 2.20 | 0.14 | 0.29 | 0.31 |
| 3004 | 0.25 | 3.15 | 3.40 | 0.09 | 0.16 | 1.86 |
| 3005 | 0.60 | 2.29 | 4.97 | 0.97 | 0.62 | 1.64 |
| 3006 | 0.78 | 3.71 | 4.31 | 0.76 | 0.81 | 2.97 |
| mean | 0.55 | 2.80 | 3.24 | 0.46 | 0.47 | 1.53 |
| worst eye (greatest) | 1.16 (3001) | 3.71 (3006) | 4.97 (3005) | 0.97 (3005) | 0.81 (3006) | 2.97 (3006) |
| eyes above 3 % | 0 of 6 | 4 of 6 | 4 of 6 | 0 of 6 | 0 of 6 | 0 of 6 |

**Tissue farther than 150 um from the axis of any drawn vessel, 1.5 to 2 mm (per cent)**

| eye | U | S | S0 | B- | B0 | B* |
|---|---|---|---|---|---|---|
| 3001 | 0.28 | 2.91 | 2.03 | 0.27 | 0.26 | 1.83 |
| 3002 | 0.77 | 4.11 | 3.92 | 0.61 | 0.51 | 1.67 |
| 3003 | 1.33 | 5.48 | 3.55 | 1.36 | 1.45 | 5.05 |
| 3004 | 0.17 | 2.50 | 4.56 | 0.36 | 0.38 | 2.16 |
| 3005 | 1.72 | 5.41 | 3.52 | 2.12 | 1.71 | 4.32 |
| 3006 | 1.41 | 6.27 | 5.66 | 1.55 | 1.70 | 3.82 |
| mean | 0.95 | 4.45 | 3.87 | 1.05 | 1.00 | 3.14 |
| worst eye (greatest) | 1.72 (3005) | 6.27 (3006) | 5.66 (3006) | 2.12 (3005) | 1.71 (3005) | 5.05 (3003) |
| eyes above 3 % | 0 of 6 | 4 of 6 | 5 of 6 | 0 of 6 | 0 of 6 | 3 of 6 |

Fresh six, inner / outer ring: S thins the drawn macula by 12 % and 21 %, S0 by 18 % and 25 %, B- by 4 % and
3 %, B0 by 4 % and 3 %, B\* by 10 % and 17 %; more than a tenth below the unchanged eye in the outer ring: S 6
of 6, B\* 6 of 6, B- and B0 none. Bare tissue above 3 % in the outer ring: U none, S 4 of 6, B\* 3 of 6 (3003:
5.1 %, where the unchanged eye has 1.3 %), B- and B0 none. All as the colleague found on the judging eyes.

### 3.5 Three, and a fourth, of the quantities the stage was built for

Fresh eyes; the definitions are the study's (vessels of 20 um and more whose row crosses the 1.5 mm circle
inwards; their side branches over 1.2 mm along the child of the larger flow; rows that hit a circle; straight
and aimed: within 20 degrees of the radius and at most 1.03 times the chord over 200 um), the code is mine.

**Vessels of 20 um and more into the 3 mm field (across the 1.5 mm circle inwards)**

| eye | U | S | S0 | B- | B0 | B* |
|---|---|---|---|---|---|---|
| 3001 | 25 | 15 | 19 | 25 | 26 | 23 |
| 3002 | 24 | 17 | 19 | 24 | 24 | 22 |
| 3003 | 20 | 14 | 16 | 21 | 20 | 19 |
| 3004 | 26 | 20 | 20 | 27 | 26 | 23 |
| 3005 | 29 | 20 | 24 | 30 | 30 | 28 |
| 3006 | 21 | 16 | 18 | 21 | 21 | 18 |
| mean | 24 | 17 | 19 | 25 | 24 | 22 |
| eyes within 14 to 18 | 0 of 6 | 4 of 6 | 2 of 6 | 0 of 6 | 0 of 6 | 1 of 6 |
| eyes with fewer than in U | 0 of 6 | 6 of 6 | 6 of 6 | 0 of 6 | 0 of 6 | 6 of 6 |

**Side branches per mm of a supplying vessel**

| eye | U | S | S0 | B- | B0 | B* |
|---|---|---|---|---|---|---|
| 3001 | 3.63 | 5.00 | 3.97 | 3.35 | 3.28 | 2.93 |
| 3002 | 2.77 | 5.21 | 4.75 | 2.55 | 2.93 | 3.52 |
| 3003 | 3.79 | 4.99 | 4.50 | 3.47 | 3.75 | 3.63 |
| 3004 | 3.16 | 5.31 | 4.12 | 3.09 | 3.08 | 3.68 |
| 3005 | 2.67 | 5.19 | 3.92 | 2.39 | 2.41 | 3.32 |
| 3006 | 3.00 | 4.39 | 4.22 | 2.73 | 2.93 | 4.03 |
| mean | 3.17 | 5.02 | 4.25 | 2.93 | 3.06 | 3.52 |
| eyes with more than in U | 0 of 6 | 6 of 6 | 6 of 6 | 0 of 6 | 1 of 6 | 4 of 6 |

**Rows across the 1.2 mm circle**

| eye | U | S | S0 | B- | B0 | B* |
|---|---|---|---|---|---|---|
| 3001 | 53 | 30 | 33 | 42 | 46 | 37 |
| 3002 | 52 | 29 | 32 | 47 | 48 | 39 |
| 3003 | 52 | 30 | 31 | 47 | 50 | 40 |
| 3004 | 51 | 32 | 34 | 53 | 51 | 40 |
| 3005 | 39 | 27 | 33 | 39 | 38 | 36 |
| 3006 | 50 | 29 | 36 | 45 | 48 | 36 |
| mean | 50 | 30 | 33 | 46 | 47 | 38 |
| eyes with fewer than in U | 0 of 6 | 6 of 6 | 6 of 6 | 4 of 6 | 5 of 6 | 6 of 6 |

**Straight rows aimed at the fovea on the 1.2 mm circle**

| eye | U | S | S0 | B- | B0 | B* |
|---|---|---|---|---|---|---|
| 3001 | 11 | 7 | 9 | 12 | 12 | 12 |
| 3002 | 10 | 6 | 11 | 9 | 9 | 8 |
| 3003 | 15 | 6 | 10 | 12 | 12 | 12 |
| 3004 | 24 | 8 | 9 | 24 | 23 | 11 |
| 3005 | 20 | 10 | 11 | 21 | 22 | 17 |
| 3006 | 13 | 9 | 11 | 16 | 15 | 10 |
| mean | 16 | 8 | 10 | 16 | 16 | 12 |
| eyes with fewer than in U | 0 of 6 | 6 of 6 | 5 of 6 | 2 of 6 | 3 of 6 | 5 of 6 |

- **S does what it was built for on eyes nobody had used**: fewer supplying vessels in 6 of 6 (24.2 -> 17.0),
  more side branches in 6 of 6 (3.17 -> 5.02 per mm), fewer rows across 1.2 mm in 6 of 6 (49.5 -> 29.5),
  fewer straight rows in 6 of 6 (15.5 -> 7.7).
- **The strict bound gains none of it**, as the colleague says: supplying vessels 24.2 -> 24.7 (B-) and 24.5
  (B0), side branches 3.17 -> 2.93 and 3.06 per mm (fewer under B- in 6 of 6), rows across 1.2 mm 49.5 -> 45.5
  and 46.8, straight rows 15.5 -> 15.7 and 15.5.
- **B\***: rows across 1.2 mm 49.5 -> 38.0 (S 29.5), straight rows 15.5 -> 11.7 (S 7.7): about half of S's fall,
  as on the judging eyes. One difference in size from the answer: on the fresh six B\* has fewer supplying
  vessels than the unchanged eye in 6 of 6 (24.2 -> 22.2), where the 22 judging eyes had 24.1 -> 24.2 (fewer
  in 4, more in 10). On my ten judging eyes it is 23.8 -> 23.1 (fewer in 3, more in 2). "Nothing of the
  supplying vessels" is the judging eyes; over all 28 eyes that either of us measured it is fewer in 10 and
  more in 10, by a few vessels either way (eye 2009: 34 -> 27). No count of this size carries a statement
  about B\* and the trunks in either direction.

## 4. The invariants of the package, two processes, and the colleague's own eyes (item 3)

### 4.1 The invariants, by a checker of my own

`vmeasure.invariants` and `vmeasure.crossings_of_own_type` (mine; the colleague's table is made by the earlier
check's code, so this is a third hand). On every one of the 96 eye-variants (sixteen eyes, six variants):

| invariant | how I test it | result |
|---|---|---|
| each system one tree with one root, in the state | one attached site without a parent and it is the root; no unattached site has a parent; every parent is attached and is the mesh neighbour that `pk` names; every attached site reaches the root by pointer jumping | holds in 96 of 96 |
| the same in the node table | one row without a parent per type; every parent of the same type; every row reaches its root | holds in 96 of 96 |
| the flow of a channel is the demand that hangs on it | my own sum from the leaves up, each sum with `math.fsum`, against `tree.flow` of every attached site | largest relative error 1.2e-15 |
| no vessel crosses a vessel of its own type | every pair of rows of one type without a common node, candidates from a grid of 80 um, proper crossing by four orientations (strict) | 0 crossings in 96 of 96; no pair that only touches |
| no row wider than its parent | radius of every row against the radius of the row that ends in its parent | 0 rows in 96 of 96 |
| the radius a function of flow and type alone, rising with the flow | rows of one type sorted by the flow of the table: equal flow, equal radius; radius never falls | holds in 96 of 96 |
| venous vessels in the plexus edge of an arterial vessel | my count of plexus edges that hold a channel of 0.485 mm2 and more of both systems against `state["shared_edges_left"]` | equal in 96 of 96 |

Two things the colleague's thirty eyes did not hold:

- **An eye in which the unchanged engine leaves a venous vessel in an arterial edge**: eye 3003,
  `shared_edges_left` 1 (CLAUDE.md: about one eye in a hundred). Under every variant it stays 1, by the engine's
  count and by mine: under the bound the vessel is held and the sweep for new vessels in shared edges has
  nothing free to move (section 2.3). The answer's "(0 in every eye)" is its eyes.
- **Arteries and veins that are drawn in one plexus edge** (channels of 0.07 mm2 and more of both systems in
  the same edge, both ends within 2.4 mm; no invariant of the package, but something a stage without a touch
  penalty, `refine_touch` 0, could make more of). Sixteen eyes together: 1,173 such edges unchanged, 903 under
  S, 677 under S0, 905 under B-, 919 under B0, 730 under B\* (a single eye has a few more than unchanged under
  B- in two cases, under S, S0 and B0 in one each). Of them the edges in which one of the two is a vessel of a
  photograph: 293 unchanged, 9 and 8 under S and S0, 55, 58 and 50 under B-, B0 and B\*, and in no eye more
  than unchanged. The stage makes fewer of them under every variant: thin channels that select again leave
  the edges along a vessel of the other system.

The row "the rows of sites carry the flow of the state" that the colleague took out of the invariants is
rightly out: in my sixteen unchanged eyes 9,964 of 196,891 rows of sites (5.1 %) carry another flow in the
table than their site has in the state, 9,952 of them by more than 1e-9.

### 4.2 The same eye in two processes

Pass 1 is the whole run of every eye-variant in a fresh process with PYTHONHASHSEED 1 (the eyes that were
measured); pass 2 a whole run again in a fresh process with PYTHONHASHSEED 20261204. Compared: my digest of
every leaf of the growth state (the generator's state among them) and of the node table, the type of every
leaf included (`code/vgrow.py`, `code/videntity.py --two`, `tables/two_processes.md`).

| | B- | B0 | B\* | S | S0 | U |
|---|---|---|---|---|---|---|
| eyes run a second time | 16 | 16 | 16 | 10 | 10 | 10 |
| equal in every leaf of state and node table | 16 | 16 | 16 | 10 | 10 | 10 |

78 of 78 runs are the same eye in the two processes, leaf for leaf (534 to 781 leaves of the state and 49 of
the node table per run): the three bounded variants on all sixteen eyes; S, S0 and U on the six fresh eyes
and on 2001, 2004, 0 and 2011. The colleague's finding (30 of 30 and 24 of 24, copy-and-close against a whole
run) repeats with whole runs on both sides and on the fresh eyes.

### 4.3 My runs against the digests the colleague kept

The colleague's `build/work/digests/SEED__VARIANT__snap.json` are the digests of the copy-and-close eyes that
the answer's numbers were measured on. In pass 2 my whole runs were digested a second time with the
colleague's own digest function (a copy of `build/code/common.py`, unchanged) and held against those files
leaf for leaf (`code/vtheirdigest.py`, `tables/mine_against_their_digests.md`).

42 of 42 eye-variants are equal in every leaf of the colleague's digest (579 to 810 leaves each): B-, B0 and
B\* on the ten judging eyes, S, S0 and U on 2001, 2004, 0 and 2011. I did not make this comparison for the
other twelve judging eyes or for the development eyes.

So the eyes the answer measured are the eyes that `plexus.run(seed, params)` and `geometry.vessel_nodes`
give with the colleague's file: the copy-and-close is a whole run, as the answer says, on eyes and by a route
that are not the colleague's.

### 4.4 Off is the same eye (the second half of item 1)

| reference run -> other run | leaves of the reference (state + node table) | equal | lists of keys that differ | other leaves that differ | leaves only in the reference | leaves only in the other |
|---|---|---|---|---|---|---|
| pinned U -> copy U, eye 3001 | 586 + 49 | 632 | 3 (state, /'params', /'mesh') | 0 | 0 | 23 |
| pinned U -> copy U, eye 2004 | 511 + 49 | 557 | 3 (state, /'params', /'mesh') | 0 | 0 | 23 |
| pinned U -> copy U, eye 103 | 535 + 49 | 581 | 3 (state, /'params', /'mesh') | 0 | 0 | 23 |
| study's copy U -> copy U, eye 3001 | 607 + 49 | 655 | 1 (/'params') | 0 | 0 | 2 |
| study's copy U -> copy U, eye 2004 | 532 + 49 | 580 | 1 (/'params') | 0 | 0 | 2 |
| study's copy U -> copy U, eye 103 | 556 + 49 | 604 | 1 (/'params') | 0 | 0 | 2 |
| study's copy S -> copy S (bound off), eye 3001 | 693 + 49 | 741 | 1 (/'params') | 0 | 0 | 2 |
| study's copy S -> copy S (bound off), eye 2004 | 618 + 49 | 666 | 1 (/'params') | 0 | 0 | 2 |
| study's copy S -> copy S (bound off), eye 103 | 642 + 49 | 690 | 1 (/'params') | 0 | 0 | 2 |
| study's copy S0 -> copy S0 (bound off), eye 3001 | 693 + 49 | 741 | 1 (/'params') | 0 | 0 | 2 |
| study's copy S0 -> copy S0 (bound off), eye 2004 | 618 + 49 | 666 | 1 (/'params') | 0 | 0 | 2 |
| study's copy S0 -> copy S0 (bound off), eye 103 | 642 + 49 | 690 | 1 (/'params') | 0 | 0 | 2 |
| study's copy, stage without the hold -> copy, eye 3001 | 693 + 49 | 741 | 1 (/'params') | 0 | 0 | 2 |
| study's copy, rules while the eye develops -> copy, eye 103 | 558 + 49 | 606 | 1 (/'params') | 0 | 0 | 2 |
| copy U -> copy with refine_bound 2 and refine_slack 0.3 but no stage, eye 3001 | 609 + 49 | 656 | 0 () | 2 (state/'params'/'refine_bound', state/'params'/'refine_slack') | 0 | 0 |

- leaves only in the other run, pinned U -> copy U: state/'mesh'/'foveal_log', state/'params'/'fine_during', state/'params'/'fine_gain', state/'params'/'fine_power', state/'params'/'fine_q', state/'params'/'fine_reach'/#len, state/'params'/'fine_reach'[0], state/'params'/'fine_reach'[1], state/'params'/'refine_below', state/'params'/'refine_bound', state/'params'/'refine_carry'/#len, state/'params'/'refine_carry'[0], state/'params'/'refine_carry'[1], state/'params'/'refine_carry'[2], state/'params'/'refine_hold', state/'params'/'refine_rounds', state/'params'/'refine_slack', state/'params'/'refine_template', state/'params'/'refine_touch', state/'params'/'template_q', state/'params'/'template_thin', state/'study', state/'study_closing'
- leaves only in the other run, study's copy U -> copy U: state/'params'/'refine_bound', state/'params'/'refine_slack'
- leaves only in the other run, study's copy S -> copy S (bound off): state/'params'/'refine_bound', state/'params'/'refine_slack'
- leaves only in the other run, study's copy S0 -> copy S0 (bound off): state/'params'/'refine_bound', state/'params'/'refine_slack'
- leaves only in the other run, study's copy: state/'params'/'refine_bound', state/'params'/'refine_slack'

- **At all defaults the copy is the pinned engine**, on three eyes other than the colleague's (6001, 6002,
  11): 3001 (fresh), 2004, and 103, which CLAUDE.md names as an eye in which a vein leaves an arterial edge in
  the engine's closing step, so that the loop of the changed `_finish` is on its path. Every leaf of the pinned
  run (state with the generator, and node table) is equal in the copy; the three leaves that differ are the
  lists of keys of the state, of the parameters and of the mesh; the copy has 23 leaves more (15 parameters,
  the lengths and entries of two tuples, `mesh/foveal_log`, the two entries of the study).
- **With the bound off the copy is the study's copy**: U, S and S0 on the three eyes, the stage without the
  hold on 3001, and one of the study's rules that act while the eye develops (`fine_during` 1, `template_thin`
  -1) on 103: every leaf equal but the list of parameter names (the copy has `refine_bound` and
  `refine_slack` more).
- **The bound without a stage is nothing**: `refine_bound` 2 and `refine_slack` 0.3 with `refine_rounds` 0 on
  eye 3001 is the unchanged eye in every leaf but the two numbers themselves.
- By the code, as the answer says: with `refine_bound` 0 `_remodel` gets a label array of None and skips one
  `if`; `_finish` calls `_refine` where the study's patch calls it; `_refine` builds two dictionaries of None
  and calls the same two functions in the same order with the same arguments, so the generator is drawn from
  as before.

Not rerun by me: the tests of the pinned commit against the copy (the colleague's logs say 31 and 153 passed:
`build/work/logs/tests_engine.log`, `tests_others.log`), and the run through Vivarium.

## 5. The fresh eyes: the test of the tail (item 4)

Seeds 3001 to 3006, which the task gives as eyes that nobody has used (`grep` finds them in no code, parameter
file, log or answer of the study, of its check or of the colleague). Grown once, with the colleague's final file and the six parameter files as
they are (my `vgrow.VARIANTS` equal the colleague's `variants/*.json`, entry for entry). Nothing of the rule
could be chosen after seeing them, and nothing of my measures was: the probes of sections 2.5 and 3.3 that
look at single eyes (3005, 3006) were chosen after seeing their tables and are said to be so here.

**Nearest row of 40 um and more to the fovea (mm)**

| eye | U | S | S0 | B- | B0 | B* |
|---|---|---|---|---|---|---|
| 3001 | 1.162 | 1.142 | 1.153 | 1.162 | 1.162 | 1.157 |
| 3002 | 1.003 | 0.878 | 0.870 | 1.002 | 1.001 | 0.899 |
| 3003 | 1.240 | 0.712 | 0.705 | 1.239 | 1.240 | 1.065 |
| 3004 | 0.665 | 0.548 | 0.614 | 0.666 | 0.665 | 0.673 |
| 3005 | 1.198 | 0.742 | 0.742 | 1.198 | 1.198 | 1.196 |
| 3006 | 1.252 | 1.238 | 1.245 | 1.252 | 1.252 | 1.247 |
| mean | 1.087 | 0.877 | 0.888 | 1.086 | 1.086 | 1.040 |
| worst eye (least) | 0.665 (3004) | 0.548 (3004) | 0.614 (3004) | 0.666 (3004) | 0.665 (3004) | 0.673 (3004) |
| eyes with such a row within 0.6 mm | 0 of 6 | 1 of 6 | 0 of 6 | 0 of 6 | 0 of 6 | 0 of 6 |
| eyes with such a row within 0.85 mm | 1 of 6 | 3 of 6 | 3 of 6 | 1 of 6 | 1 of 6 | 1 of 6 |
| eyes where it lies more than 0.01 mm from U's | 0 of 6 | 6 of 6 | 4 of 6 | 0 of 6 | 0 of 6 | 2 of 6 |

**Nearest row of 60 um and more to the fovea (mm)**

| eye | U | S | S0 | B- | B0 | B* |
|---|---|---|---|---|---|---|
| 3001 | 2.298 | 2.298 | 2.294 | 2.298 | 2.298 | 2.294 |
| 3002 | 2.373 | 2.228 | 2.372 | 2.373 | 2.373 | 2.226 |
| 3003 | 2.674 | 2.515 | 2.373 | 2.674 | 2.674 | 2.674 |
| 3004 | 1.938 | 1.698 | 1.705 | 1.938 | 1.938 | 1.888 |
| 3005 | 1.990 | 1.969 | 1.998 | 1.991 | 1.991 | 1.993 |
| 3006 | 2.363 | 2.367 | 2.365 | 2.363 | 2.363 | 2.364 |
| mean | 2.273 | 2.179 | 2.184 | 2.273 | 2.273 | 2.240 |
| worst eye (least) | 1.938 (3004) | 1.698 (3004) | 1.705 (3004) | 1.938 (3004) | 1.938 (3004) | 1.888 (3004) |
| eyes with such a row within 0.6 mm | 0 of 6 | 0 of 6 | 0 of 6 | 0 of 6 | 0 of 6 | 0 of 6 |
| eyes with such a row within 0.85 mm | 0 of 6 | 0 of 6 | 0 of 6 | 0 of 6 | 0 of 6 | 0 of 6 |

**Widest row with a point within 0.8 mm of the fovea (um)**

| eye | U | S | S0 | B- | B0 | B* |
|---|---|---|---|---|---|---|
| 3001 | 25.7 | 35.4 | 29.6 | 25.7 | 25.7 | 27.4 |
| 3002 | 31.1 | 36.6 | 35.1 | 31.1 | 31.1 | 32.2 |
| 3003 | 37.1 | 45.3 | 45.9 | 37.1 | 37.1 | 38.2 |
| 3004 | 45.7 | 51.1 | 48.1 | 45.7 | 45.7 | 46.7 |
| 3005 | 34.5 | 41.6 | 42.9 | 34.5 | 34.5 | 35.9 |
| 3006 | 28.9 | 29.9 | 30.3 | 31.2 | 28.9 | 30.9 |
| mean | 33.8 | 40.0 | 38.6 | 34.2 | 33.8 | 35.2 |
| worst eye (greatest) | 45.7 (3004) | 51.1 (3004) | 48.1 (3004) | 45.7 (3004) | 45.7 (3004) | 46.7 (3004) |
| eyes with a row of 40 um and more within 0.8 mm | 1 of 6 | 3 of 6 | 3 of 6 | 1 of 6 | 1 of 6 | 1 of 6 |
| eyes in which it is more than 10 % wider than in U | 0 of 6 | 5 of 6 | 4 of 6 | 0 of 6 | 0 of 6 | 0 of 6 |

**The package's card: fovea to the nearest vessel whose label is wider than 40 um, tolerances from the target**

| eye | U | S | S0 | B- | B0 | B* |
|---|---|---|---|---|---|---|
| 3001 | 0.12 | 0.03 | 0.08 | 0.12 | 0.12 | 0.10 |
| 3002 | -0.55 | -1.17 | -1.22 | -0.55 | -0.56 | -1.06 |
| 3003 | 0.99 | -1.77 | -1.81 | 0.99 | 0.99 | 0.10 |
| 3004 | -2.07 | -2.67 | -2.32 | -2.07 | -2.07 | -2.03 |
| 3005 | 1.03 | -1.46 | -1.46 | 1.03 | 1.03 | 1.01 |
| 3006 | 0.45 | 0.38 | 0.41 | 0.45 | 0.45 | 0.42 |
| mean | -0.00 | -1.11 | -1.05 | -0.01 | -0.01 | -0.24 |
| worst eye (least) | -2.07 (3004) | -2.67 (3004) | -2.32 (3004) | -2.07 (3004) | -2.07 (3004) | -2.03 (3004) |
| eyes more than two tolerances too near | 1 of 6 | 1 of 6 | 1 of 6 | 1 of 6 | 1 of 6 | 1 of 6 |
| eyes more than one tolerance too near | 1 of 6 | 4 of 6 | 4 of 6 | 1 of 6 | 1 of 6 | 2 of 6 |

| six fresh eyes | U | S | S0 | B- | B0 | B\* |
|---|---|---|---|---|---|---|
| eyes with a row of 40 um and more within 0.6 mm | 0 | 1 | 0 | 0 | 0 | 0 |
| eyes with such a row within 0.85 mm | 1 | 3 | 3 | 1 | 1 | 1 |
| the worst eye and its distance (mm) | 3004, 0.665 | 3004, 0.548 | 3004, 0.614 | 3004, 0.666 | 3004, 0.665 | 3004, 0.673 |
| eyes with a row of 60 um and more within 0.85 mm | 0 | 0 | 0 | 0 | 0 | 0 |
| eyes with a row of 40 um and more whose nearest point is within 0.8 mm | 1 | 3 | 3 | 1 | 1 | 1 |
| eyes in which the widest row within 0.8 mm is more than a tenth wider than unchanged | - | 5 | 4 | 0 | 0 | 0 |
| card (labels wider than 40 um): eyes more than two tolerances too near | 1 | 1 | 1 | 1 | 1 | 1 |
| card: eyes more than one tolerance too near | 1 | 4 | 4 | 1 | 1 | 2 |
| eyes in which the nearest row of 40 um lies more than 0.01 mm from the unchanged eye's | - | 6 | 4 | 0 | 0 | 2 |

**What the fresh eyes say.**

- **B- and B0 have the tail of the unchanged eye in every one of the six**: the nearest row of 40 um lies
  within 0.002 mm of the unchanged eye's (largest difference: 3002 under B0, 1.003 and 1.001 mm), the nearest
  of 60 um within 0.002 mm, every count is the unchanged eye's count, the card differs by 0.01 tolerances at
  most. With the ten judging eyes that I grew again: sixteen of sixteen, largest difference 0.002 mm. The
  colleague's "22 of 22" stands and repeats. One number of the tail is not the unchanged eye's: the widest row
  within 0.8 mm of eye 3006 is 31.2 um under B- and 28.9 um unchanged (8 % wider, more than under B\*; the
  channel carries what it carried, the row of the table does not: section 3.3). It is the only one of
  sixteen eyes, and it is far from 40 um.
- **The unchanged engine has the fault itself in one fresh eye of six**: eye 3004 has a row of 40 um and more
  0.665 mm from the fovea and a row of 45.7 um within 0.8 mm, and is 2.07 tolerances too near on the package's
  card before any stage. The colleague's "1 to 2 eyes of 22" is one of six here. No variant that holds the
  photographed vessels mends it (B-, B0 and B\* leave it at 0.666, 0.665 and 0.673 mm).
- **S repeats its fault on eyes nobody had used**: a row of 40 um within 0.6 mm in one eye (3004: 0.665 ->
  0.548 mm) and within 0.85 mm in three (3003: 1.240 -> 0.712 mm; 3005: 1.198 -> 0.742 mm), four eyes more
  than one tolerance too near on the card against one, the widest row within 0.8 mm more than a tenth wider in
  five of six (3003: 37 -> 45 um; 3005: 35 -> 42 um). No fresh eye is more than two tolerances too near that
  was not so before (3004 is, and goes from -2.07 to -2.67), and no row of 60 um comes within 0.85 mm: the
  worst of the judging eyes (0.39 mm; a row of 60 um at 0.60 mm) is not among these six.
- **S0 is not worse than S in every count here**: no eye within 0.6 mm (S: one), three within 0.85 mm (three),
  four more than one tolerance too near (four). On the judging eyes it was worse in every count. Both have the
  fault; which is worse depends on the eyes.
- **B\* moves no count of the tail on the fresh six** (0 and 1 eyes within 0.6 and 0.85 mm, one eye two
  tolerances too near: all the unchanged eye's), and it moves the rows under the counts: in two eyes the
  nearest row of 40 um comes nearer by more than 0.1 mm (3002: 1.003 -> 0.899 mm; 3003: 1.240 -> 1.065 mm),
  one eye more is one tolerance too near on the card (3002: -0.55 -> -1.06), and of the 243 rows of 30 um and
  more within 1.5 mm, nine that were under 40 um are 40 um or more (section 3.3). The widest row within 0.8 mm
  is at most 6.9 % wider than unchanged (3006). This is the colleague's finding on the judging eyes (6 eyes
  against 4 within 0.85 mm) in a draw where no threshold happened to be crossed.

## 6. Was anything shaped on the judging eyes that the answer does not own up to? (item 5)

What I held against each other: the colleague's log, the times of the files (`stat`: when a file was last
written as a whole and when it was last changed), the logs of the queues (`build/work/logs/`), and the names
and times of the result files.

| what | time (UTC) | source |
|---|---|---|
| `plexus.py` of the copy, last written (sha256 c416561a..., the file I ran) | 01:35:14 | `stat`; my checksum |
| `variants/Bm.json`, `B0.json`, `Bs.json` (B* with its 0.3) | 01:35:32 | `stat` |
| the development eyes measured under the six final variants | 01:36:04 to 01:38:58 | `build/work/measure/600*__*.json` |
| the self-test: 9 checks passed, then a crash in `measure.held` | 01:39:00 | `build/work/logs/selftest.log`, `queue4.log` |
| `measure.py` changed in place | 01:39:43 | `stat` |
| queue 4 ends; queue 5 (the judging eyes) starts | 01:41:19 | `queue4.log` |
| the judging eyes grown and measured, once, six variants | 01:42:08 to 01:53:20 | `build/work/measure/`, `queue5.log` |
| the tables and the summary of the judging eyes first printed | 01:53:21, 01:53:22 | `tables_judge.log`, `judge_summary.txt` |
| `held_rows.py` written | 01:55:33 | `stat` |
| `tables.py` (written 01:28:45) changed in place | 01:59:13 | `stat` |
| `territories.py` written again | 02:23:31 | `stat` |

**What stands.**

- The rule and its numbers stood before a judging eye was grown: the file of the engine was last written at
  01:35:14, six minutes before queue 5 started, and the judging numbers come from that file: on the ten
  judging eyes that I grew again with it, by whole runs of my own, every count that has one definition is the
  colleague's (section 3.1), and my runs equal the digests the colleague kept of them leaf for leaf
  (section 4.3).
- The judging eyes were measured once. `build/work/measure/` holds the six final variants for every judging
  seed and nothing else, each file written once between 01:42 and 01:53; the trial variants were measured on
  the seeds 6001 to 6008 only. The later runs of judging eyes (queue 8, from 02:16) are the whole runs of the
  two-process test, with the same six parameter files.
- The limits of the tail (0.6 mm, 0.85 mm, two tolerances of the card) are older than the judging eyes:
  `summary.py`, which counts them, was written at 01:24:29 and never changed, and the log names them at 01:25
  to 01:35 as the grounds for the slack.
- The answer owns up to `held_rows.py`, to the bounded variants in `territories.py`, to the row taken out of
  the invariants, to the choice of the eyes of the sheets and of the OCTA step, and (section 9, point 6) to
  the change of `measure.py` before the judging eyes.

**What the files do not bear, or the answer does not say.**

1. **"39 of 39" has no record.** The only record of the self-test is of a run that crashed after nine checks
   (`selftest.log`, 01:39:00: `ValueError: zero-size array to reduction operation maximum`, `measure.py` line
   171; `queue4.log` repeats the line). The colleague's log says "`code/selftest.py`: 39 of 39" for 01:35 to
   01:41 and nothing of a crash. I ran a copy of the self-test with `measure.py` as it now stands: 39 of 39,
   "all tests passed" (`work/their_selftest_now.log`). So the statement is true of the final file, was not true
   of the file that measured the development eyes, and the one log on disk shows a crash where the answer
   reports a pass (the answer names no log for it).
2. **The development eyes were measured by another `measure.py` than the judging eyes** (the file of before
   01:39:43). The answer says so in its section 9 and calls the change a guard for a system without a
   photographed channel; its section 4 says "by the same code as the judging eyes". I tested the guard's
   harmlessness on one eye: copies of the colleague's `grow.py` and `measure.py` as they now stand, on the
   development eye 6001 under the six variants, give 2,937 of the 2,942 leaves of the colleague's stored
   records; the five others are seconds of processor time (`work/their_measure_6001.log`). The other seven
   development eyes I did not run again.
3. **The limits of the tables other than the tail's cannot be dated.** "Above 3 %" of bare tissue, "more than
   10 % below the unchanged eye", "above 0.50" of the thin length round the fovea, "more than 10 % wider",
   "a fifth fewer" stand in `tables.py` only. That file was written at 01:28:45, before the judging eyes, and
   changed in place at 01:59:13, six minutes after their tables had first been printed. The change fits what
   the log reports for 01:55 (the row taken out of the invariants), and the number of tables is the same
   before and after (37); whether a limit was touched in it, no file can show. The answer's sentence that the
   limits of the tables "stood before the first judging eye was grown" is the colleague's word, not a record.
   No count of the tail depends on it.

I found nothing of the rule, of its numbers or of the choice of variants that was made after the judging
eyes were seen.

## 7. The faults, the most serious first

Severity: A, a claim of substance that is false or a defect that forbids the use; B, a claim that says more
than the numbers bear, or something that has to change before the option could go into the engine; C, the
record or the wording. I found no fault of severity A.

| | severity | fault | evidence | remedy |
|---|---|---|---|---|
| 1 | B | **What the strict bound keeps is said of the vessels and is true of the channels.** Under B- and B0 a photographed vessel can be DRAWN 0.1 to 0.2 mm from its place and with another lumen, though its channel keeps parent and flow: in eye 3005 an artery of 40 um along three rows by 80 to 127 um and a vein of 29 um by 184 um; of the wide rows near the fovea 13 of 713 (B-) have another lumen by more than 1 %, the largest by 9 %, and one row that was under 40 um is 40 um or more (eye 2004); 26 rows of held channels are no longer photograph-wide in the table. The answer has the shares (97 rows in 100; 237 um in eye 2008) in its section 5.3 and not in the sentences that carry the conclusion ("It keeps what it was built to keep, by construction and by test"; "every vessel of middle and large width lies where it lies in U with its width"), and the cause it names in its summary, the sliding feet, explains the lumens (shown in one case, section 3.3) and not the moves over 0.1 mm, whose cause nobody has traced. | `tables/all16.md` and `tables/totals_all16.md` (rows of the held channels; wide rows near the fovea); `code/vinspect.py 3005 Bm`; `code/vbits.py 3005` -> `work/bits.jsonl` (it is the thin channels round the vessel, not the last bit of a flow); `code/vwidest.py 3006 Bm`; the colleague's `build/tables/judge_c_held_rows.md` | State the bound as what it is (parent and flow of every channel of 0.485 mm2 and more) and put the numbers of the rows beside every "keeps"; trace the moves over 0.1 mm to a rule of `geometry.py` before anyone pairs a drawing of the unchanged eye with a field of the bounded one as "the same vessels"; of the tail say "by test, in 22 + 6 eyes". |
| 2 | B | **The eye of the stage with a slack depends on the round at which it is stopped, and 120 rounds do not end it.** B\* still moves in round 110 to 117 of 120 in three of three eyes; between 40 and 120 rounds 8 to 23 sites take another parent and 17 to 106 held flows of an eye move by more than 1 %. The answer says the stage is stopped, not at rest, and tried more rounds under the strict bound only (where it does rest: 0, 0 and 2 sites). No count of the summary moved by more than one. | `tables/rounds.md` (`work/probe`, runs `P_Bs_r80`, `P_Bs_r120`, `P_Bm_r120`); `tables/all16.md` (last round with a move: B\* in rounds 31 to 40 in 15 of 16 eyes) | Either a stop that is a property of the rule (end when a round moves nothing, with a ceiling; or let a sweep keep the moves that fit and take back only the surplus, so that refused moves are not proposed again for ever), or `refine_rounds` named as part of what defines the eye, with a pinned eye in a test. |
| 3 | B | **The patch is not what would go into the engine, in more than its style.** (a) It carries the studied stage without a bound (S, S0), which the check and this answer both call not fit, one parameter away (`refine_rounds` 40 with `refine_bound` 0). (b) The bound is tied to the photograph by a coincidence of two defaults (`refine_below` = `q_vessel` = 0.485): with `refine_below` 1.0 and `refine_bound` 2, 14 and 7 photographed channels of an eye are lost and 35 and 25 are new. (c) `refine_bound` and `refine_slack` are not validated (3 acts as 2, -1 as 1, a negative slack as none). (d) `refine_hold` is dead under the bound (the eye without it is the eye of B-, leaf for leaf). (e) `refine_new_vessels_in_shared_edges` holds the count before the last sweep when its loop runs out. (f) No test has the option on. The answer says the first part itself (study names, switches 0/1/2, `black --check` fails, which CI runs). | section 2.4; `tables/probes_short.md` (`P_below1`, `P_nohold`); the patch, lines 2171, 2242, 2272, 2307 to 2325 of the colleague's `plexus.py` | If it goes in: the bounded stage only; one switch and one number (off / strict / slack); the held flow taken from `q_vessel` or checked against it; range checks in `parameters()`; package names and `black`; tests: off, the two pinned eyes; on, parents and flows of the held channels and the property after every sweep (`code/vsweeps.py` is such a test), two processes, a pinned eye. |
| 4 | B | **B\* as "the only form that is safe in the tail by construction" (the recommendation) is more than the construction gives.** By construction the FLOW of a held channel stays within 30 % (its lumen by its flow within 8.4 %). The tail is a count on rows with thresholds: under B\* the nearest row of 40 um comes more than 0.05 mm nearer in 7 of my 16 eyes (8 of the colleague's 22), by 0.38 mm in eye 2004; 38 of 713 wide rows near the fovea that were under 40 um are 40 um or more; the lumen of a wide row changes by up to 18.5 % (eye 2001). The answer says most of this in its list of what B\* still does wrong; the sentence that recommends does not. On the fresh six no count of the tail moved. | `tables/all16.md`, `tables/totals_all16.md`, section 5 | "Bounded in the flow of every held channel by construction; in the tail by test: no eye more within 0.6 mm and none more two tolerances too near in 28 eyes; the counts at 0.85 mm and at one tolerance move." |
| 5 | C | **"39 of 39" has no record; the record shows a crash.** The only log of the self-test ends in a `ValueError` after nine checks; `measure.py` was changed 43 s later; the colleague's log reports 39 of 39 for that time and no crash. With the file as it now stands a copy of the self-test passes 39 of 39. | `build/work/logs/selftest.log`, `build/work/logs/queue4.log`; `stat` of `build/code/measure.py`; `work/their_selftest_now.log` | Run the self-test into its log again; say in the log that the first run crashed and what was changed. |
| 6 | C | **The development eyes were not measured "by the same code as the judging eyes"** (the answer's section 4; its section 9 says the opposite). The change was a guard; on eye 6001 the present code gives the stored records in 2,937 of 2,942 leaves (the others are seconds). | section 6; `work/their_measure_6001.log` | Correct the sentence, or measure the eight development eyes again (a minute). |
| 7 | C | **That the limits of the tables "stood before the first judging eye was grown" is not a record** for the limits that are not the tail's: `tables.py` was changed in place at 01:59:13, six minutes after the judging tables were first printed. | section 6; `stat` of `build/code/tables.py`; `build/work/logs/tables_judge.log` | Say what the change of 01:59 was; keep the build folder under version control, so that "stood before" can be shown. |
| 8 | C | **Four statements that are the 22 eyes and not the rule.** "S0 is worse than S in every count of the tail": on the fresh six S0 has no eye within 0.6 mm (S: one) and the same counts otherwise. "B\* gains nothing of the supplying vessels": on the fresh six it has fewer in 6 of 6 (24.2 -> 22.2). "(0 in every eye)" of the venous vessels left in arterial edges: fresh eye 3003 has one, unchanged and under every variant. "Bare tissue above 3 % in no eye under B-": 3.01 % in eye 2001 by a grid of 10 um (2.86 % by the colleague's 20 um; unchanged 1.80 %). | sections 3.1, 3.5, 4.1, 5 | Word them as counts of the 22 judging eyes. None changes a conclusion. |

## 8. Not checked, and what I pass on as it was given

- **Every picture and every judgement of a picture.** I opened none. The answer's section 6 ("Looking") is
  the reading of an AI vision model of drawings of node tables, as it says; nobody has checked it here. My
  numbers bear on one sentence of it (fault 1): under the strict bound a vessel of 40 um can lie a tenth of a
  millimetre from its place.
- **The fundus scale and the OCTA scale**: the package's report through Vivarium on the seeds 101 to 108, the
  four eyes of the OCTA step, the bed generator, the harness, the real numbers beside the counts (14 to 18
  supplying vessels, about 8 side branches per mm, the vessels that stand out and the spokes of real pictures,
  the tolerance of 10 to 28 crossings, the numbers of the ROSE-1 training folders): not run, not recomputed,
  passed on unverified as the answer gives them. I opened no ROSE picture and no test part of a real label
  set.
- **Labels**: the artery-vein crossings of the labels and the kept length at the 15 um cut; how crooked thin
  rows are; rows beyond 4 mm that move. Not recomputed.
- **Twelve of the 22 judging eyes** (2002, 2003, 2005, 2007, 2008, 2010, 2012, 101, 102, 105, 106, 107) were
  not grown again by me. What I can say of them is that the summary follows from the colleague's own per-eye
  results (`tables/their_summary_recomputed.txt`); the results themselves I checked on ten other eyes only.
- **The development eyes**: one of eight run again (6001), by copies of the colleague's code. The choices
  made on them (the cap, the order, the slack of 0.3, the trials of other numbers) I did not test; the
  parameter files of the trials I did not run, except that my probes of `refine_bound` 1 on two other eyes
  give what the colleague gives for it.
- **The tests of the package** against the copy: not rerun (the colleague's logs: 31 and 153 passed, the
  bounded option off in all). No test exists in which the option is on.
- **The geometry.** Which rule of `geometry.py` moves a held vessel by 0.1 to 0.2 mm when the thin vessels
  round it are others: not traced (fault 1). I showed only what it is not.
- **Other settings of the stage** than the ones of `tables/probes.md`, and those on two eyes only; the coarse
  plexus; the two eyes that the tests pin, under a variant; a `time.step_size` other than a day.
- **Another processor.** Everything ran on one machine. CLAUDE.md says a node table is not the same on every
  processor; section 3.3 shows a row of the unchanged eye that a last bit moves by 10 um on this one.
- **Whether the stage is worth having.** The counts say what the strict bound and the slack do and do not do
  to node tables. Whether a picture made from a B\* eye is nearer to a real one, nobody has looked.

## 9. Files

All under
`/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/bounded/verify_counts/`.

| file | what |
|---|---|
| `verify_counts.md` | this report (assembled by `code/vassemble.py` from `report_src.md` and the tables) |
| `log.md` | the running log, with the times and the mistakes |
| `eng/pin/src`, `eng/study/src`, `eng/bounded/src` | the three copies of the package source that were run: commit c632059 from the repository's objects, the study's copy, the colleague's copy |
| `code/vgrow.py` | one whole run of one eye under one variant in a fresh process; digest of every leaf; the variants and the probes |
| `code/vmeasure.py` | every measure of this report and my checker of the invariants |
| `code/vtables.py`, `code/vtotals.py` | the tables per eye, the comparison with the colleague's results, the pooled counts |
| `code/videntity.py`, `code/vtheirdigest.py` | leaf by leaf: off is the same eye; two processes; my runs against the colleague's kept digests |
| `code/vsweeps.py`, `code/vprobe.py`, `code/vterritories.py` | the bound after every sweep; the probes of other settings and of the stopping round; the territories |
| `code/vinspect.py`, `code/vwidest.py`, `code/vbits.py` | single rows that move or change lumen under the strict bound, and whether the last bit of a flow does it |
| `code/vsummary_theirs.py` | the colleague's summary recomputed from the colleague's own per-eye results |
| `code/queue.sh`, `code/gated.sh`, `code/run_*.sh` | one process at a time |
| `tables/fresh_all.md`, `tables/judge10_all.md`, `tables/all16.md` | every table per eye (64 each): six fresh eyes, ten judging eyes, all sixteen |
| `tables/totals.md` (and `totals_fresh.md`, `totals_judge10.md`, `totals_all16.md`) | pooled counts |
| `tables/mine_against_theirs.md`, `work/compare.json` | my numbers against the colleague's on the ten judging eyes |
| `tables/identity.md`, `tables/two_processes.md`, `tables/mine_against_their_digests.md` | the identities |
| `tables/probes.md`, `tables/probes_short.md`, `tables/rounds.md`, `tables/territories.md` | probes, stopping round, territories |
| `tables/their_summary_recomputed.txt` | the colleague's summary from the colleague's per-eye results |
| `work/measure/SEED.json` | every number of every eye and variant (sixteen files) |
| `work/sweeps.jsonl`, `work/bits.jsonl`, `work/probes.json`, `work/territories.json` | results of the probes |
| `work/their_selftest_now.log`, `work/their_measure_6001.log`, `work/theirs_code/`, `work/theirs/` | the copies of the colleague's self-test, `grow.py` and `measure.py` that I ran, and what they printed |
| `work/logs/q1.log`, `q2.log`, `q3.log` | every job of the three queues with its times |
| `work/ident/*.json`, `work/second/*.json`, `work/eyes/*.json`, `work/probe/*.json` | the record and the digest of every run (the arrays of the eyes, 2 MB each, are deleted; `code/vgrow.py ENGINE SEED VARIANT DIR` makes any of them again in ten seconds) |
