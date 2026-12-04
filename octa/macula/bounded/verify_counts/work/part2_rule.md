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
