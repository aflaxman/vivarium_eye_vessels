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

@@TWO@@

### 4.3 My runs against the digests the colleague kept

The colleague's `build/work/digests/SEED__VARIANT__snap.json` are the digests of the copy-and-close eyes that
the answer's numbers were measured on. In pass 2 my whole runs were digested a second time with the
colleague's own digest function (a copy of `build/code/common.py`, unchanged) and held against those files
leaf for leaf (`code/vtheirdigest.py`, `tables/mine_against_their_digests.md`).

@@THEIRS@@

So the eyes the answer measured are the eyes that `plexus.run(seed, params)` and `geometry.vessel_nodes`
give with the colleague's file: the copy-and-close is a whole run, as the answer says, on eyes and by a route
that are not the colleague's.

### 4.4 Off is the same eye (the second half of item 1)

{{file|tables/identity.md}}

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
