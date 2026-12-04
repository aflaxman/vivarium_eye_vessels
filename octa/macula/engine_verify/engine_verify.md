# The engine study, checked

Written on 3 December 2026 between 22:03 and 23:06 UTC by one agent (an AI model) that had no part in the study.
Everything is under
`/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/engine_verify/`
(below: `engine_verify/`); the study under test is `octa/macula/engine/` (below: `engine/`). Nothing outside
`engine_verify/` was written (one stray copy of a file in `/tmp`, mine, was removed again). Every comparison and count below is by my own code (`code/`); the study's scripts
were read for their definitions and not run. The measuring harness and the package's own commands were used as
instruments. Every judgement of a picture is mine, an AI vision model's: weak evidence, and the first look
anyone has had at the best variant.

## 0. In short

**What stands.** The patch applies and is the study's copy. With every new parameter at its default the
patched engine grows the pinned engine's eyes to the last bit (18 of 18 eyes, state and node table; both eyes
that the tests pin; and the reading of the code says why). With the stage on, every invariant of the package
holds on 18 eyes, and an eye is the same in two processes and through Vivarium. Every count of the study near
the macula is reproduced to the last count in every eye, and both reports are reproduced in every number.
On two eyes the study did not use, the bright lines and the spokes of the outer circles of an OCTA picture
come down as the study says, and the closed look of the bed is not mended, as it says.

**What does not stand, or stands with a limit.**

1. *"Nothing changes beyond 4 mm"* holds for parents only (none changes beyond 2.4 mm). Flows change up to the
   nerve head in every eye (35 to 171 arterial and 38 to 163 venous sites beyond 4 mm), lumens of rows there
   by up to 13 %, and in 5 of 14 eyes rows of the node table beyond 4 mm move by more than 10 um (in seed 2001
   by up to 0.19 mm, on the nerve head). A fundus drawing changes beyond 4 mm less than another labeller's hand
   changes it, and at 2.4 to 4 mm a little more than that (0.034 against 0.026 by the study's measure).
2. *"Every vessel that a photograph shows keeps its course"* is true of the parent of every such channel
   (73,867 of 73,867 through the stage) and not of the vessel: within 2.4 mm 28 % of them fall below
   0.485 mm2 (the study says a quarter) and **7.4 % fall below 0.07 mm2 and are no row of the node table any
   more** (10.7 % within 1.5 mm). The study does not say that held vessels vanish.
3. *"The fundus scorecards barely move"* is true of the eight seeds of the report and hides a fault that the
   same scorecard shows on other eyes (point 4).

**Faults found, the most serious first** (section 8).

4. **Wide vessels at the rim of the avascular zone.** Found by looking (eye 2001), then counted. On 14 eyes
   of the default plexus the package's own anatomy card puts the nearest vessel over 40 um more than two
   tolerances NEARER the fovea than real eyes have it in 5 eyes with the stage and in 1 without; in three of
   them it lies at 0.08 DFD (0.37 to 0.41 mm), where real eyes have 0.23 +- 0.04 DFD and the lowest of the
   fifteen 0.13. In the node tables:
   a vessel of 40 um and more within 0.6 mm of the fovea in 3 of 14 eyes (none without the stage): seed 2001,
   the first eye of the package's example dataset (50 um and more at 0.40 mm, up to 60 um within 0.6 mm),
   seed 0 (40 um at 0.39 mm, 55 um at 0.54 mm) and seed 6008 (40 um at 0.44 mm). The stage holds the trunks and lets the thin channels gather on whichever trunk is
   nearest: a trunk that already passes the zone takes the blood of everything round it. The study names the
   mean of this (vessels of 30 um at 0.58 instead of 0.81 mm), not its tail.
5. **The thin vessels turn from a sunburst into rings.** Of the length of rows under 15 um between 0.8 and
   1.5 mm, 47 % lie within 30 degrees of the radius without the stage and 11 % with it; 18 % and 65 % lie more
   than 60 degrees off it (33 % each would be no direction). The stage does not take the direction out of the
   thin vessels, it reverses it and makes it stronger. On drawings this reads as combs of short twigs at right
   angles to radial trunks. Whether real thin vessels lie so, nobody has measured here.
6. **The macula of the node table thins out**: 12 to 23 % less drawn length per area between 0.8 and 2 mm,
   and tissue farther than 150 um from any drawn vessel 0.8 % -> 3.1 % (0.8 to 1.5 mm) and 1.1 % -> 4.0 %
   (1.5 to 2 mm). The study's "the drawn length under 15 um is what it was" holds for the 3 mm field of the
   OCTA network only roughly (7.7 -> 7.2 mm/mm2 in my two eyes).
7. **Labels**: on my two OCTA eyes the kept length at the 15 um cut falls from 4.3 to 3.6 mm/mm2 and the
   artery-vein crossings among kept vessels from 23 to 9 and from 27 to 18; 9 is below the tolerance of the
   specification (10 to 28). On the node tables of the study's eight eyes the crossings fall from 20.8 to
   14.3, as it says, and the least eye has 10.
8. **The patch is not package code** and has traps: three independent switches (two of them act while the eye
   develops and are not part of the recommended stage); `refine_rounds: 40` alone switches on a variant that
   nobody measured, because the other defaults are not those of the best variant; the patched file fails
   `black --check`; and the development branch has moved twice since the pin (the patch still applies).

**My recommendation** (section 9): no to way B; way A is safe for the judged eyes, but not with this patch as
it stands and not with this variant as anybody's working default. Take the stage alone into the engine, off,
in package form; before any dataset is made with it, deal with the wide vessels at the zone (the variant the
study names and did not try, in which a thin channel may move only inside the territory of the photographed
vessel it hangs on, would keep every lumen a photograph shows and remove the fault by construction) and look
at thirty eyes for the tail, not the mean.

## 1. The patch

- `engine_verify/src` is a copy of `wt/engine_pin/src` (identical; the worktree is clean at c632059 and its
  `plexus.py` is the blob of that commit). `patch -p0 src/vivarium_eye_vessels/retina/plexus.py <
  engine/variants/engine_study.patch` applies cleanly: 17 hunks, no offset, no fuzz. The result is the study's
  copy byte for byte (`cmp`; sha256 e04694ee...), and the whole tree equals `engine/src` (`diff -r`).
- Size: 238 lines added (230 of them not empty, which is the study's "230"), 22 removed; one file;
  `plexus.py` 2,019 -> 2,235 lines.
- **Thirteen parameters** (124 -> 137), with their defaults: `fine_gain` 0, `fine_q` 0.25, `fine_power` 2,
  `fine_reach` (1.5, 2.4), `fine_during` 0, `refine_rounds` 0, `refine_below` 0.485, `refine_template` 1,
  `refine_carry` (0.1, 0.2, 0.4), `refine_touch` 1, `refine_hold` 0, `template_thin` 1, `template_q` 0.485.
  `ANY_LENGTH` gains `refine_carry`.
- **Three functions added**: `_foveal_log` (the foveal part of the template per edge), `_study_of` (hands the
  two new arguments to the gradient), `_refine` (the stage). **Five functions get optional arguments**
  (`_edge_gradient`, `_flows_and_pressures`, `_update`, `_attach`, `_remodel`); `build_plexus` keeps
  `mesh["foveal_log"]`; `_init_state` adds the state entries `study` and `study_closing`; `step` hands `study`
  through; `_finish` calls `_refine` first, before the engine's own closing step, and afterwards computes the
  pressures of both systems again under the rules of development. With the stage the state also gains
  `refine_moved`.

**Read closely.**

- *The code path when off is the old arithmetic.* `_edge_gradient` computes the same expression and binds it
  to a name; the two new factors sit behind `is not None`. Every other change hands `None` on. `_refine`
  returns at once when `study_closing` is None and draws no random number. No floating-point expression of
  the old path is reordered, so the identity of section 2 is by construction and not a matter of which eyes
  were tried, as long as `refine_rounds` <= 0, `template_thin` == 1 and not (`fine_during` and `fine_gain` >
  0). Two pieces of new code always run: `_foveal_log` in `build_plexus` (one more array of the mesh, no random
  number) and three lines of `_init_state`.
- *Three switches, not one.* `refine_rounds` > 0 (the stage); `template_thin` != 1 (acts while the eye
  develops); `fine_during` 1 with `fine_gain` > 0 (acts while the eye develops). Checked on the coarse pinned
  eye (`code/extras.py`): each of the three alone changes the eye; each of the other new parameters alone, and
  all of the best variant's but `refine_rounds`, leave it as it is (12 trials). A negative `fine_gain` is
  taken as none without a word.
- *A trap in the defaults.* The best variant is `fine_gain` 1.5, `refine_rounds` 40, `refine_template` -1,
  `refine_touch` 0, `refine_hold` 1. The patch's defaults for the last three and for the gain are those of
  "nothing", so `refine_rounds: 40` alone switches on a plain re-selection without the fine law, with the
  touch penalty and without the hold: a variant the study did not carry to its tables.
- *The generator.* The stage draws from the eye's own generator: `_remodel` draws one number per site at every
  call, whether anything moves or not, 4 calls per system and round, 320 calls in all. The number of draws is
  fixed, so the eye is determined by its seed (two processes with different hash seeds: equal, section 3).
  Nothing uses that generator after development (the geometry seeds its own from landmarks and sites), and
  the engine's closing step that follows selects every site (`p_switch` 1), so the draws of the stage do not
  change what it does.
- *The order.* Veins first in even rounds, arteries first in odd ones; within a sweep every chosen site moves
  at once on one pressure field and only to a neighbour of strictly lower pressure, which keeps a tree a tree
  (no cycle in 18 eyes). The result depends on the order, as development does; it is fixed.
- *The reach.* A site may select only if it lies within `fine_reach[1]` = 2.4 mm of the fovea (farthest site
  that moved in 18 eyes: 2.3999 mm). It may take a parent beyond that distance, and every flow up to the root
  follows: this is why flows and lumens change far outside (section 3).
- *The hold* is taken per system from the flows when the stage begins. The engine's own closing step comes
  AFTER the stage and may move a held venous vessel out of the edge of an arterial one; it did so once in 18
  eyes (seed 103, the vein it also moves in the unchanged eye).
- *Form.* Comments and docstrings say "ENGINE STUDY"; the state entries are called `study`; `_study_of` has
  no return type; `fine_during` and `refine_hold` are switches written 0 / 1 (no other of the 124 parameters is
  a switch); `black --check` fails in three places (line length 94); `isort` passes. A state made by the
  unpatched engine cannot be stepped by the patched one (`state["study"]`).
- *The branch has moved.* The patch was cut against c632059. The development branch was at 3c41a5f when I
  began and is at 6acab4b now (the capillary base was merged; `plexus.py` differs from the pin in 115 lines).
  The patch applies to it: 17 hunks, offsets of 2 to 79 lines, no fuzz (an export of that commit in my
  folder, deleted after its tests had run; the patched file is kept as
  `head_check/plexus_6acab4b_patched.py`).

## 2. Off is the same eye

`code/grow_one.py`, one eye per process; `code/common.py: digest` hashes every leaf of the growth state (arrays
by type, shape and bytes; floats in hexadecimal; the generator by its whole state) and of the node table
(index, every column, attrs); `work/off_identity.md`.

**Eighteen eyes, pinned engine against the patched copy at its defaults**: seed 11 on the coarse plexus and
with the defaults (the two eyes that the tests of the development branch pin: 201 steps, 40,173 nodes,
2,789.643841 mm, parent sums 5,567,835 / 5,513,037; 217 steps, 60,377 nodes, 3,396.986415 mm: the pinned
numbers), 103, 2001, 6001 to 6008, 0, seeds 7009 and 7008 (the smallest and the largest planned zone of the
seeds 7001 to 7020: 0.330 and 0.534 mm), the two coarse eyes of the tests that keep a shared edge (204, 68),
and seed 11 cut off by `max_steps` 60. In every one of the 18, every leaf of the pinned state is equal in the
patched state (520 to 581 leaves, 49 arrays, the generator among them), and all 49 leaves of the node table.
The patched state has 21 leaves more (`mesh/foveal_log`, `study`, `study_closing`, the 13 parameters).

**The tests.** The test file of the engine of commit c632059 (a copy, checksum equal to the blob) against the
patched copy: 31 passed; against the pinned engine: 31 passed, the same outcome test by test. Three more files
of that commit (`test_retina_network.py`, `test_vasculature_component.py`,
`test_shipped_specifications.py`): 153 passed against the patched copy. **No test counts the parameters.** The
two of the engine file that enumerate them (`test_a_list_of_another_length_than_its_default_is_refused`, which
walks `ANY_LENGTH`, and `test_lists_given_as_arrays_grow_and_draw_the_same_eye`, which walks the tuples of
`PARAMS`) and the two of the component (`test_defaults_are_the_parameters_of_the_engine`,
`test_every_parameter_of_the_engine_can_be_written_in_a_model_specification`) do it through `plexus.PARAMS`
and pass with the 13 new entries: `refine_carry` behaves as a list of free length should, and every new
parameter survives a configuration and a YAML file in its own form. The number 124 stands in documents only.

**The development branch as it is now** (6acab4b, exported into my folder, the study's patch applied to its
`plexus.py`), its own tests against that patched copy: the files that pin eyes or touch the engine's
parameters (`test_retina_engine.py` with `THE_EYE_OF_THE_SEED` and `THE_DEFAULT_EYE_OF_THE_SEED`, network,
component, shipped specifications, packaging) 206 passed; `test_retina_dataset.py` 100 passed; nine more
files (hemo, interchange, layers, tissue, capillary anatomy, pictures, report, panel, visualizer) 806 passed.
1,112 passed, none failed, none skipped. Not run: `test_vnv_anatomy.py`, `test_vnv_observation.py`,
`test_vnv_structure.py`.

## 3. On: the invariants of the package

`code/check_invariants.py`, `work/invariants.md`; 18 eyes (the 12 of the task's kind, the cut eye, 6004 to
6008), unchanged and best variant (the parameters read from `engine/variants/ref40_f15_tm1_nt_hold.json`).
"Held" is a channel that carries 0.485 mm2 when `_refine` is entered; I copy the trees there and where it
returns with a wrapper round the function (the source is not touched; the eye is the same with and without
the wrapper).

| invariant | result on 18 eyes with the stage on | holds |
|---|---|---|
| each system is one tree with one root (state: no cycle, every attached site reaches the root, every channel a mesh edge; table: one root per type, every row reaches it, parents of the same type) | 18 of 18, both systems | yes |
| the flow of a channel is the demand that hangs on it | against my own sum from the leaves: largest relative error 2.5e-15; the rows of sites carry the flow of the state exactly | yes |
| no vessel crosses a vessel of its own type | 0 proper crossings in 36 trees (my orientation test on every pair of near segments) | yes |
| no vessel wider than its parent | 0 rows | yes |
| within an eye the radius is a function of flow and type alone | one radius per flow and type, rising with the flow, in every eye | yes |
| no venous vessel in the plexus edge of an arterial one | my count = `shared_edges_left` in every eye: 0 in 16, 1 in the coarse eyes 204 and 68, as without the stage | yes (as unchanged) |
| the same eye from two fresh processes (PYTHONHASHSEED 101 and 20261203) | 13 of 13 eyes equal in every leaf of state and node table | yes |
| the same eye through Vivarium and through `network.generate` | seeds 101 to 104: the node tables of my report equal `generate(seed, best)` in every column; the description records 137 parameters | yes |
| development is untouched by the stage | the trees when `_finish` begins are equal with and without it, 18 of 18; the same number of steps | yes |
| held channels keep their parent | 73,867 of 73,867 when the stage ends; 73,866 at the end of development (the vein of seed 103 that the engine's own closing step moves, as in the unchanged eye). The study's two eyes: 9,307 of 9,307, as it says | yes, through the stage |
| sites beyond the reach keep their parent | no site beyond 2.4 mm has another parent than in the unchanged eye; farthest that moved 2.3999 mm | yes |
| sites beyond the reach keep flow and lumen | **no** (below) | **no** |

**Beyond the reach** (14 eyes of the default plexus). Flow: 997 to 1,340 sites per system carry another
flow than in the unchanged eye, 35 to 171 arterial and 38 to 163 venous ones beyond 4 mm; the farthest lies 4.7
to 6.1 mm from the fovea, on or beside the nerve head. Lumen of a row: changes by more than 10 % out to 3.5
to 4.5 mm, by more than 5 % out to 3.8 to 5.2 mm, by more than 1 % out to 4.1 to 6.1 mm; the largest change
beyond 4 mm is 13 %; just outside 2.4 mm single rows more than double. Node table: of about 9,900 rows of
sites beyond 4 mm 23 to 41 % lie where they lay to the last bit, 29 to 322 move by more than 1 um, and in 5 of 14
eyes 1 to 14 move by more than 10 um (seed 2001: 14 rows on the nerve head, up to 191 um; their flows are
unchanged, but a trunk beside them carries 1 % less and the geometry's removal of crossings sends other nodes
back: `uncrossed` 14 -> 36). 14 to 26 rows of sites beyond 2.4 mm are in the unchanged table only and 4 to 16 in the
variant's only.

**What "held" holds** (the channels of 0.485 mm2 and more of the unchanged eye, both systems, 14 eyes pooled;
for the study's two eyes my counts are its table 3.2 to the last count):

| distance from the fovea | such channels | same parent | still 0.485 mm2 and more | under half their flow | under 0.07 mm2: no row any more | lumen within 1 % | channels of 0.485 mm2 that only the variant has |
|---|---|---|---|---|---|---|---|
| within 1.5 mm | 1,549 | 1,549 | 1,148 (74 %) | 348 (22 %) | **165 (10.7 %)** | 37 (2.4 %) | 564 |
| 1.5 to 2.4 mm | 3,481 | 3,481 | 2,495 (72 %) | 1,000 (29 %) | **208 (6.0 %)** | 194 (5.6 %) | 358 |
| 2.4 to 4 mm | 7,028 | 7,028 | 6,751 (96 %) | 286 (4 %) | 6 | 3,916 (56 %) | 112 |
| beyond 4 mm | 53,637 | 53,637 | 53,637 | 0 | 0 | 53,186 (99.2 %) | 0 |

A held channel whose side branches leave it carries its own tissue site and nothing else. The least flow of a
held vessel is a twentieth of what it was (the study: "to a tenth"). On the drawings (`sheets/over_*.png`)
these are wide grey courses of the unchanged eye with nothing drawn over them.

**The rounds.** 698 to 991 channels of an eye move in the first round, none after round 23 (the study: none in
the fortieth). The stage adds 1.09 s to 6.38 s of growth (17 %; the study: 1.2 s).

## 4. The counts near the macula

`code/macula.py` (my code; the definitions are the study's where a row says so), eyes 6001 to 6008, unchanged
and best; `work/macula_table.md` has every row. **For every count that the study also has, my number equals
the study's in every one of the 16 eyes** (largest difference 0). SD is between the eight eyes (ddof 1); the
last columns say what it makes of the difference.

| quantity | unchanged: study / mine (SD) | best: study / mine (SD) | paired difference (SD of the 8) | eyes that fall / rise | over the SD between unchanged eyes |
|---|---|---|---|---|---|
| vessels of 20 um and more entering the 3 mm field | 23.4 / 23.4 (2.6) | 17.8 / 17.8 (1.2) | -5.6 (2.2) | 8 / 0 | -2.2 |
| of them arterial | 12.0 / 12.0 (1.4) | 8.5 / 8.5 (0.9) | -3.5 (1.3) | 8 / 0 | -2.5 |
| side branches per mm of a supplying vessel, pooled | 2.86 / 2.86 | 5.02 / 5.02 | per eye +2.17 (0.63) | 0 / 8 | +6.8 |
| the same, arterioles alone (mine) | 2.91 | 5.16 | per eye +2.27 (0.91) | 0 / 8 | +6.7 |
| rows across 0.6 mm: all / 15 / 20 / 25 um and more | 15.4 / 4.5 / 1.9 / 0.9 | 14.5 / 5.9 / 3.4 / 2.1 | -0.9 / +1.4 / +1.5 / +1.3 | 25 um: 1 / 6 | -0.3 / +0.6 / +1.1 / +1.5 |
| rows across 0.8 mm | 31.5 / 11.6 / 4.9 / 2.3 | 20.6 / 12.4 / 8.6 / 4.5 | -10.9 / +0.8 / +3.8 / +2.3 | all: 8 / 0; 20 and 25 um: 0 / 8 | -6.1 / +0.3 / +1.4 / +1.9 |
| rows across 1.0 mm | 37.5 / 21.0 / 12.0 / 5.0 | 23.9 / 14.3 / 11.1 / 8.4 | -13.6 / -6.8 / -0.9 / +3.4 | all, 15 um: 8 / 0; 25 um: 0 / 8 | -5.0 / -1.9 / -0.3 / +1.2 |
| rows across 1.2 mm | 48.0 / 25.4 / 16.9 / 9.3 | 28.5 / 17.0 / 14.1 / 10.5 | -19.5 / -8.4 / -2.8 / +1.3 | all, 15 um: 8 / 0 | -5.4 / -3.5 / -1.0 / +0.3 |
| straight rows aimed at the fovea on 0.8 / 1.0 / 1.2 mm | 8.1 / 11.9 / 14.9 | 3.3 / 6.8 / 7.1 | -4.9 / -5.1 / -7.8 | 8 / 0 each | -1.6 / -1.3 / -3.2 |
| the same by my second reading (3 um rms off a line) on 1.2 mm | 8.9 | 5.0 | -3.9 (2.5) | 8 / 0 | -1.5 |
| vessel of 20 um and more within 0.8 mm (mm per eye) / of it round the fovea | 1.38 / 0.39 | 2.36 / 0.65 | +0.98 (0.39) / +0.26 (0.22) | 0 / 8; 1 / 7 | +1.8 / +1.0 |
| the same at 0.8 to 1.5 mm | 12.93 / 1.36 | 12.03 / 2.12 | -0.91 (1.17) / +0.76 (0.72) | 5 / 3; 2 / 6 | -0.5 / +1.3 |
| nearest row of 25 um and more (mm) | 0.56 (0.14) | 0.49 (0.09) | -0.07 (0.13) | 5 / 3 | -0.5 |
| nearest row of 30 um and more | 0.81 (0.26) | 0.58 (0.11) | -0.24 (0.21) | 6 / 2 | -0.9 |
| nearest row of 40 um and more (mine) | 1.52 (0.32) | 1.13 (0.45) | -0.39 (0.24) | 7 / 1 | -1.2 |

What the SD between eyes makes of it: the falls of the supplying vessels, of the rows across 0.8 to 1.2 mm
and of the straight rows, and the rise of the side branches, are in 8 of 8 eyes and 2 to 7 SDs wide: they are
the stage and not the draw. The rows of 15 um and more on the two inner circles do not move (0.3 and 0.6
SD). Three things the study's summary does not carry are as firm as its gains: **the wide rows move inwards**
(rows of 25 um and more across 0.8 mm double, across 1.0 mm rise by two thirds, each in 8 of 8 eyes); the
length of all rows falls by 14 % at 0.8 to 1.5 mm and by 15 % at 1.5 to 2.4 mm (8 of 8); and the share of the
wide vessel between 0.8 and 1.5 mm that runs round the fovea rises from 10.5 % to 17.6 %. The nearest
approaches differ by about one SD between eyes in the mean; their tail is the matter of section 8.

Also measured (14 eyes; `work/strange_table.md`, `work/voids_table.md`): no terminal row of 20 um in either
variant (the widest end is 14 to 16 um in both), no course that doubles back in either, and arteries and
veins that follow each other LESS with the stage (plexus edges within 2.4 mm that hold a thin channel beside
a vessel of the other system: 19.4 -> 0.8 per eye; length of an artery of 15 um with a vein within 40 um and
30 degrees at 0.8 to 2 mm: 1.03 -> 0.37 mm per eye).

## 5. Fundus scale

**The reports** (`python -m vivarium_eye_vessels.vnv.report specs/{base,best}.yaml --seeds 101,...,108`,
through Vivarium with the patched copy; 1.9 and 2.5 minutes; `work/reports/`, `work/report_compare.md`). All
four tables of both of my reports equal the study's in every number. So its numbers stand as it gives them:
anatomy 32 / 13 / 4 -> 33 / 13 / 3 quantities within one / one to two / beyond two tolerances; no image
statistic with its mean outside the real range before or after; statistics outside the real range per eye
6.1 -> 5.4. The largest shifts: vessels over 40 um 0.251 -> 0.219 DFD from the fovea (-0.75 tolerances; 7 of
8 eyes fall), vessels over 60 um 0.481 -> 0.452, three counts on the circle round the disc by -0.34 to -0.42
tolerances, labelled centreline 10.78 -> 10.59 (8 of 8 eyes fall).

**The same card on fourteen other eyes** (`code/card_14.py`: `vnv.anatomy.anatomy_card` on the node tables
of 6001 to 6008, 7009, 7008, 103, 2001, 11, 0; `work/card_14.json`):

| quantity (target +- tolerance) | unchanged: mean (tolerances from target) | best | eyes more than two tolerances BELOW the target: unchanged -> best | least value: unchanged -> best |
|---|---|---|---|---|
| nearest vessel over 40 um, DFD (0.2295 +- 0.0425) | 0.284 (+1.29) | 0.203 (-0.62) | **1 -> 5 of 14** | 0.141 -> 0.077 |
| nearest vessel over 60 um, DFD (0.346 +- 0.066) | 0.543 (+2.99) | 0.486 (+2.12) | 0 -> 2 of 14 | 0.306 -> 0.121 |
| nearest vessel, DFD (0.104 +- 0.020) | 0.101 (-0.17) | 0.101 (-0.17) | 0 -> 0 | 0.077 -> 0.072 |

The means move towards the targets, as on the report's seeds; the eyes do not: 13 of 14 fall. Of the fifteen
real eyes one has 0.133 DFD and the others 0.199 to 0.326. Three staged eyes end below every real eye (6008
0.087, 2001 0.079, 0 0.077 DFD: 0.41, 0.38 and 0.37 mm) and two more below all but that one (6007 0.142, 11
0.139 DFD: 0.68 and 0.67 mm); unchanged, the least is 0.141 (seed 2001). Over 60 um the least real eye has
0.265 DFD; the staged eyes 2001 and 0 have 0.121 and 0.174 (0.57 and 0.83 mm, where the vessel lay at 1.46
and 2.85 mm). The eight seeds of the report are a draw in which this does not happen (least 0.171 before and
after). This is the
lesson of `docs/validation.md`, section 5, in small: the mean of a card was satisfied by eyes that are wrong
one by one.

**The drawings, pixel by pixel** (`code/render_compare.py`: the eight eyes of the reports, each drawn as the
report draws it, 584 x 876 pixels of 20.8 um; rings about the fovea; `work/render_compare.json`):

| | within 1.5 mm | 1.5 to 2.4 mm | 2.4 to 4 mm | beyond 4 mm |
|---|---|---|---|---|
| the study's measure (vessel pixels of either drawing with none of the other within 2 px, over those of the unchanged drawing): the study | 0.46 | 0.27 | 0.033 | 0.016 |
| the same, mine | 0.44 | 0.27 | 0.034 | 0.016 |
| the same for the UNCHANGED eye drawn twice, with another labeller seed (my floor) | 0.14 | 0.065 | 0.026 | 0.038 |
| vessel pixels of the unchanged drawing that have none of the other within 2 px | 19 % | 19 % | 2.4 % | 0.9 % |
| pixels that differ over pixels of either, exactly | 0.70 (floor 0.28) | 0.56 (0.21) | 0.22 (0.15) | 0.14 (0.16) |
| vessel pixels, best over unchanged | 1.16 (8 of 8 eyes more) | 0.91 (8 of 8 fewer) | 0.98 | 1.00 |

Within 2.4 mm a drawing changes three to four times as much as another hand changes it; at 2.4 to 4 mm a
little more than another hand; beyond 4 mm less. A drawing has a sixth more vessel within 1.5 mm of the
fovea and a tenth less between 1.5 and 2.4 mm.

## 6. Looking

I looked at all 38 sheets under `sheets/` (`code/draw_sheets.py`, `code/render_compare.py`): for six eyes
(6001, 6002, 7009, 7008, 103, 2001) the node table unchanged beside the best variant at 3.2 mm (`macula_`),
6.4 mm (`mid_`) and 12 mm (`pole_`), the rows of 20 um and more alone (`wide_`) and one table in grey under
the other (`over_`), lumens to scale; for four eyes (101 to 104) the fundus drawing by
`vnv.observation.render` in the frame the report gives it (`fundus_`) and its macula in colour with the
pixels that differ (`fundus_macula_`). I am an AI vision model. What I saw I then tried to count; where the
count did not bear me out I say so.

**In every eye.** Unchanged: a sunburst, thin and middle twigs of similar length aimed at the zone from all
sides. With the stage: the sunburst is gone; the trunks of the unchanged eye are there, fewer of them reach
the zone, they are wider and reach further in, and the thin vessels are short twigs at right angles to them,
often evenly spaced on both sides of a trunk (combs, fishbones; the spacing is that of the tissue sites). The
region within about 2 mm looks emptier than the retina around it, with larger meshes; there is no line where
the reach ends, the change fades between 1.5 and 2.4 mm. Beyond that the two panels are the same picture. I
saw no vessel that ends blind at a width, none that doubles back, and no ring round the fovea.

**Eye by eye, what a person might call strange.**

- **2001** (zone 0.38 mm): an artery of 50 to 60 um sweeps past the fovea 0.4 mm from its centre and forks into
  two thick branches that run on temporally, and a vein of about 35 um runs down the temporal side of the zone
  and crosses it; thick vessels bracket half the zone. In the unchanged eye the same artery is about 30 um
  there and ends at the zone. At 12 mm it reads as a wide artery from the disc running into the fovea. This
  is the clearest fault I saw. Measured: widest row within 0.6 mm 39 -> 60 um.
- **6001** (0.43 mm): above the zone a vein of 25 to 30 um runs along its rim for about a millimetre, 0.65 to
  0.9 mm from the centre, where the unchanged eye has a vein that comes down to the zone and ends; an artery
  and its branch cross that vein twice within 0.2 mm (a braid). Below the zone an artery runs along the rim at
  0.5 mm for about 0.8 mm (it does so, shorter and thinner, in the unchanged eye). The study saw the vein in
  the variant without the hold; the hold does not remove it.
- **7008** (0.53 mm, the largest zone): an artery (30 to 40 um) and a vein (about 30 um) run side by side,
  0.05 to 0.1 mm apart, down the temporal rim of the zone for about a millimetre, like rails; in the unchanged
  eye both are there, thinner, and side by side for a third of that.
- **6002** (0.51 mm): no wide vessel out of place. Above the zone a broad area without any drawn vessel, and a
  thin straight twig of 0.65 mm that runs along the lower temporal rim.
- **7009** (0.33 mm, the smallest zone): no wide vessel out of place; a band without drawn vessels from the
  fovea towards the disc; veins with eight or so even twigs on either side.
- **103** (0.47 mm): no wide vessel out of place; the zone reads larger and less round, with an arch of twigs
  over an empty area above it; a ladder of short twigs on an artery above the zone.
- **Fundus drawings.** 101: the fan of dashed twigs round the zone is thinner and less radial; an artery that
  forks into two long parallel prongs towards the zone. 102: thicker macular branches; a small hook of a vein
  about the tip of an artery at the rim. 103 (a sparse hand): hardly a difference. 104: the branch of a wide
  vein lies nearer above the fovea. In 102 and 104 the fan of dashed twigs between disc and macula, which the
  judges of panel 4 named as a mark of real tiles, is thinner. No drawing shows a fault as plain as eye 2001
  would; none of these four eyes is among the five of section 5.

**Where the count did not bear me out.** The zone looked larger to me in 6002, 7009 and 103. Measured in 72
directions, the nearest row lies as far from the fovea with the stage as without (0.60 -> 0.58 mm in the
mean of 14 eyes, 9 fall and 5 rise), and the tissue within 0.8 mm is as near to a drawn vessel as before.
What is larger is the emptiness between 0.8 and 2 mm (section 0, point 6). The longest corridor without any
row (5 degrees wide) reaches 1.0 to 2.0 mm beyond the planned outline in 6 of 14 eyes with the stage and in 2
without; in the mean it is 0.82 -> 1.03 mm, 9 eyes rise and 5 fall, which is within the spread.

## 7. OCTA scale

Two eyes that the study did not use (7001 and 7005; zones 0.40 and 0.41 mm), unchanged and best: the eye by
the patched copy, the 3 mm field at the fovea by the bed generator's snapshot (only read), the harness in
quick mode (AngioVue 3 mm, form VL, one acquisition, network part; `work/octa_table.md`). Rows at equal
length of line and counts on circles only; "real" is the harness's (ROSE-1 training folders, 30 scans). By the
harness one acquisition scatters by 1 to 3 per circle for lines, 0.5 to 1.6 for spokes and 0.010 to 0.023
for the closed share.

| row | real | 7001: unchanged -> best | 7005: unchanged -> best | the study's two eyes (mean) |
|---|---|---|---|---|
| bright lines at 0.50 of the plateau on 1.0 / 1.2 mm | 18.2 +- 3.8 / 20.0 +- 4.1 | 26 -> 17 / 29 -> 23 | 23 -> 16 / 33 -> 21 | 25.5 -> 18.5 / 45 -> 28 |
| the same on 0.6 mm | 9.5 +- 2.7 | 6 -> 12 | 7 -> 11 | 7.5 -> 10 |
| bright lines at 0.60 on 1.2 mm | 14.9 +- 2.8 | 21 -> 19 | 27 -> 18 | 28 -> 18 |
| spokes on 1.0 / 1.2 mm | 2.7 +- 1.9 / 4.0 +- 2.0 | 11 -> 3 / 14 -> 7 | 9 -> 4 / 12 -> 8 | 8 -> 8 / 12.5 -> 5.5 |
| straight radial lines on 1.0 / 1.2 mm | 1.6 +- 1.2 / 2.1 +- 1.6 | 7 -> 4 / 7 -> 5 | 6 -> 3 / 10 -> 3 | 5.5 -> 6 / 7.5 -> 5 |
| closed share at the cut that leaves 15 mm/mm2 of line | 0.089 +- 0.035 | 0.401 -> 0.289 | 0.314 -> 0.323 | 0.285 -> 0.314 |
| share of the line in links at 14 mm/mm2 | 0.312 +- 0.026 | 0.443 -> 0.375 | 0.443 -> 0.399 | 0.405 -> 0.400 |
| alignment between strands | 0.187 +- 0.105 | -0.092 -> -0.152 | -0.196 -> -0.146 | -0.195 -> -0.169 |
| network: drawn pieces across 1.2 mm; supplying vessels | | 55 -> 31; 25 -> 19 | 40 -> 32; 24 -> 17 | 51 -> 28.5; 23.5 -> 17.5 |
| labels at 15 um: kept length (mm/mm2) | 4.4 marked thick | 4.34 -> 3.57 | 4.24 -> 3.69 | 4.06 -> 3.51 |
| labels at 15 um: artery-vein crossings | 17.2 +- 8.4; specification 10 to 28 | 23 -> **9** | 27 -> 18 | 16 -> 15 |

The study's reading holds on other eyes: the bright lines and the spokes of the two outer circles come down
towards the real numbers in both eyes; on the innermost circle the bright lines rise (6 -> 12, 7 -> 11; real
9.5); the closed share at equal length stays three to four times the real one with no common direction in four
eyes (two fall, two rise); the alignment stays negative. In my two eyes the straight radial lines fall on
both outer circles; in the study's two they fell on the outermost only. The labels lose a sixth of their
length, and in one of four eyes the crossings fall below what the specification tolerates. On the node tables
of 6001 to 6008 my own count (`code/labels.py`) gives the study's label numbers exactly: kept length at the
15 um cut 4.13 -> 3.46 mm/mm2 (8 of 8 eyes fall), artery-vein crossings 20.8 -> 14.3 (7 of 8 fall; SD between
eyes 5.2; the least eye 10), at 20 um 2.42 -> 2.27 mm/mm2 and 4.0 -> 4.3 crossings.
Not judged: how bright a thin vessel looks (the instrument is being fitted again). The row "vessels that
stand out from the local bed" went 2 / 6 / 10 / 8 -> 12 / 19 / 16 / 21 in one eye and 12 / 15 / 28 / 34 ->
13 / 18 / 20 / 24 in the other; I read nothing from it.

## 8. The faults, the most serious first

1. **Wide vessels at the rim of the zone, in about a third of the eyes.** Seen: `sheets/wide_2001.png`,
   `sheets/macula_2001.png`, `sheets/pole_2001.png` (an artery of 50 to 60 um at 0.40 mm); `sheets/wide_7008.png`
   (rails along the rim); `sheets/wide_6001.png` (a vein along the rim). Counted on 14 eyes
   (`work/wide_near_fovea.json`, `work/card_14.json`): nearest row of 40 um and more 1.35 -> 0.97 mm in the
   mean (12 fall, 2 rise), least 0.69 -> 0.39 mm; such a row within 0.85 mm in 2 -> 7 eyes, within 0.6 mm in
   0 -> 3 (2001: 50 um and more at 0.40 mm and up to 60 um within 0.6 mm; 0: 40 um at 0.39 mm and 55 um at
   0.54 mm; 6008: 40 um at 0.44 mm); widest row within 0.8 mm
   31 -> 39 um in the mean (13 of 14 rise); by the package's card 1 -> 5 of 14 eyes more than two tolerances
   too near with vessels over 40 um. Where in the patch: `_refine` holds every channel of `refine_below` and
   lets every thinner one within 2.4 mm choose its way under the fine law, which makes a channel with
   gathered flow the cheap way everywhere; nothing bounds what a held trunk beside the zone may gather.
   `docs/validation.md`, section 3.4, already lists "a wide vessel near the fovea" among what is plainly
   wrong in single eyes of the unchanged engine (four of thirty eyes, 40 to 60 um at 0.84 to 1.1 mm); the
   stage makes it common and brings it to the rim.
2. **Held vessels vanish.** 7.4 % of the channels a photograph shows within 2.4 mm are no row of the table
   after the stage (373 of 5,030 in 14 eyes), 28 % are no longer photograph-wide, and 922 channels become
   photograph-wide that were not. Where: the hold in `_refine` is on the parent (`free` and `movable`), and
   the flow is what hangs on the channel. The claim of the variant's own description ("no vessel that a
   photograph shows changes its course") does not say this.
3. **Thin vessels run round the fovea.** Rows under 15 um at 0.8 to 1.5 mm: 65 % of their length more than
   60 degrees off the radius (unchanged 18 %; without direction 33 %); 56 % within 0.8 mm and at 1.5 to 2 mm.
   Where: `refine_template` -1 turns the foveal template for thin channels (`_edge_gradient`, the factor
   with `foveal_log`); with 0 they would have no direction (`tthin0` of the study acts while the eye develops;
   the stage with 0 was not run).
4. **The macula thins out**: drawn length per area 8.0 -> 7.0 (0.8 to 1.5 mm) and 8.2 -> 6.3 mm/mm2 (1.5 to
   2 mm), where the unchanged eye is densest; rows of 20 um and more -26 % at 1.5 to 2 mm, -14 % at 2 to
   2.4 mm and -6.5 % at 2.4 to 2.8 mm (14 of 14 eyes, outside the reach). In fundus drawings 9 % fewer vessel
   pixels at 1.5 to 2.4 mm; the fan of twigs between disc and macula thins.
5. **Artery and vein side by side along the zone** in one eye of six (7008), and a braid of an artery with a
   vein in one (6001). Counted over 14 eyes, arteries and veins follow each other less with the stage, so
   these are single places, not a rule.
6. **Label crossings below the specification's tolerance** in one of four OCTA eyes (7001: 23 -> 9).
7. **The node table is not local**: rows on the nerve head move by up to 0.19 mm in one of 14 eyes. Where:
   not in the patch but in `geometry.py`, which is a function of all flows.
8. **The patch as code**: the trap of the defaults, three switches, study names, a missing type, `black`.

## 9. What each way costs, and what I would do

### Way A: the stage in the engine, off by default

**Is "off" free of risk for the judged eyes?** As far as I can show, yes. The path taken when off is the old
code with `None` handed through, not new code with neutral numbers (section 1); 18 eyes are equal to the last
bit, the pins among them; the tests of the pinned commit pass; the tests of the development branch as it is
now pass against its patched copy, the two pinned eyes among them (1,112 tests). What remains: the two rules
that act while the eye develops are in the same patch behind their own switches, and a specification that
sets one of them grows other eyes from the first step; the description file of every saved network changes
although its eye does not; and `black`, which CI runs, fails on the patch as it stands.

**Everything that has to change even when the stage is off:**

- `retina/plexus.py`: the patch, rebased on the development branch as it is now (6acab4b; applies with
  offsets), reduced to the stage (without `template_thin` and `fine_during`: 11 parameters instead of 13, or
  fewer, since `fine_q`, `fine_power`, `fine_reach` and `refine_carry` were never varied by the study; the
  stage reaches the thin template through its own copy of `template_thin`, so this is a small rewrite and
  not two deletions), with the defaults of the dormant parameters set to the variant that was studied,
  package names instead of "study", a return type for
  `_study_of`, `black`; the module docstring (the stages of development) and `init_state`'s list of state
  entries.
- The count of parameters, by hand, because no test holds it: `CLAUDE.md` ("`PARAMS` holds its 124
  parameters"), `README.rst` ("it has 124"), `docs/model.md`, section 6 ("`plexus.PARAMS` has 124
  parameters"), `docs/comprehensive_review.md` ("124 and 42 parameters", a record of its time).
- The lists of free length: `CLAUDE.md` (engine interface: "all but `carry_levels` ... and `couple_waves`")
  and `docs/model.md`, section 6 ("Two lists may have another length"): `refine_carry` is a third.
- Generated configuration: `RetinalVasculature.CONFIGURATION_DEFAULTS` is built from `PARAMS`, so every
  `simulate run` has the new entries without a change to `components/vasculature.py`; `model_spec.yaml` needs
  none (a line `refine_rounds: 0` may be added; the test of the shipped specification allows it).
- What enumerates parameters in output: `network.provenance` writes `plexus_parameters` into the description
  of every network (`vessel_network_seed<seed>.json`, a dataset's `native/vessel_network.json`), the answer
  key of a blind panel records it, `vnv_report` reads it: 137 entries instead of 124 in every file written from
  then on, for the same eye.
- Documents: `docs/model.md` 4.7 (the end of development) and 6; `CLAUDE.md` (the architecture paragraph, and
  one sentence under Validation Rules: the eyes of the package are the judged ones as long as the stage is
  off); `CHANGELOG.rst`.
- Tests to write: with the stage off the two pinned eyes as they are (they exist: `THE_EYE_OF_THE_SEED`,
  `THE_DEFAULT_EYE_OF_THE_SEED`); with it on, the invariants of section 3 (my `code/check_invariants.py` has
  them), the hold, the reach of parents, two processes, Vivarium against `generate`, and a pinned eye of the
  stage; and a test that a dormant parameter alone changes nothing.
- No change: `geometry.py`, `network.py`, `dataset.py` (format version 1 stands: no column, unit or rule
  changes), the components, the reference data.

**What it gains**: one engine for fundus and OCTA work instead of a patched copy; the judged eyes untouched.
**What it costs beyond the list**: an option in the package that, switched on as studied, puts a wide vessel
at the zone in a third of the eyes; and two node tables per seed, so that a fundus drawing and an OCTA field
of "the same eye" show other vessels within 2.4 mm unless both are made from the staged eye, which no panel
has seen.

### Way B: on by default

What the study lists (its section 5): the two pinned eyes and the suite; the reports on eight and on thirty
seeds and the robustness of validation 3.4; the screens for a shared edge; the calibration of the spread
between eyes; a fifth panel; documents and figures; everything of the OCTA work measured on the eyes as they
are. I did not check these items one by one; the first is confirmed (both pinned eyes change to the numbers
the study gives).

**What it left out:**

- The fault of section 8.1 becomes a property of the package's eyes: validation 3.4's "a wide vessel near the
  fovea" in a third of the eyes instead of four of thirty, and nearer.
- The example dataset: seeds 2001 to 2012 are other eyes at the macula, and its first eye is the one with an
  artery of 50 to 60 um at the zone.
- Validation 3.4's statement that no vessel lies within the eye's own zone to within 0.07 mm, and every
  number of the node tables there (nodes, length), have to be measured again; so has the avascular zone that
  a dataset writes as an outline beside masks whose thin vessels now lie otherwise.
- The capillary base merged today (hemo, layers, tissue, interchange and their tests, and the anatomy of the
  capillary beds) was measured on the eyes as they are.
- Node tables change on the nerve head in some eyes although the stage is "at the macula".
- 17 % more time per eye.

### For the owner, in plain words

- **Shown**: switched off, the stage does not exist for the eyes (to the last bit, and by the code). Switched
  on, the engine's rules still hold. It does what it was built to do to the counts: fewer and wider vessels
  into the macula, twice the side branches, half the straight lines aimed at the fovea, in every eye tried; in
  OCTA pictures of four eyes the outer circles come down towards the real counts.
- **Also shown**: it puts wide vessels at the rim of the avascular zone in about a third of the eyes, which
  the report's eight seeds do not reveal; it lets one in fourteen of the vessels a photograph shows near the
  macula vanish while "holding" them; it turns the thin vessels into rings and combs; it thins the drawn
  macula; it costs the labels a sixth of their length and, in one eye of four, more crossings than the
  specification allows.
- **Not shown**: that a staged eye looks more like a real macula to anyone, at either scale. No person and no
  panel has seen one; the numbers of the stage were chosen on counts of eight eyes, not on pictures; the closed
  look of the bed, which is what gives the OCTA pictures away most, is untouched.
- **What I would do.** Not way B. Way A, in two steps and not with this patch as it stands. First, outside the
  package (the OCTA prototypes already run on a copy): try the stage with the thin channels bound to the
  territory of the photographed vessel they hang on, so that every lumen a photograph shows stays and no trunk
  can grow at the zone, and with `refine_template` 0 beside -1; judge it on thirty eyes by the tail (the
  nearest vessel of 40 and of 60 um in each eye, not their means) and by looking. Then take the stage alone
  into the engine, off by default, in package form, with the tests above. If the owner wants the hook in the
  engine now, the reduced patch can go in without risk to the judged eyes; I would then keep the studied
  parameter set out of every specification and document until the fault is dealt with.

## 10. Not done, and what I pass on unchecked

- The thirty seeds of the documents; a panel; a person's look.
- More than two eyes, more than one acquisition, any device but AngioVue, any flow row, at OCTA scale.
- The other variants of the study (only the best one and the unchanged engine were run), its section 1 (why
  the macula is a sunburst), its table 2.1 and its rows on Strahler orders and on the crookedness of rows.
- The real numbers beside the counts (14 to 18 supplying vessels, the lines of real pictures, the graders'
  crossings) are the study's and the harness's; I did not check them.
- The stage on other processors (a node table is not the same on every processor; all of this ran on one).
- The variant I recommend trying was not built or run by me: no number of the stage was changed.
- Three test files of the development branch against its patched copy (`test_vnv_anatomy.py`,
  `test_vnv_observation.py`, `test_vnv_structure.py`; they do not touch the engine's parameters), and the
  lint and the wheel of CI as CI runs them.

## 11. Files

All under `engine_verify/`.

| what | where |
|---|---|
| this report; the running log | `engine_verify.md`; `log.md` |
| the patched copy; the scripts that run one process with it, with the pinned engine, with the design kit | `src/`; `pyv.sh`, `pyp.sh`, `pyk.sh` |
| eyes, digests, the off table | `code/common.py`, `code/grow_one.py`, `code/compare_digests.py`, `code/off_table.py`; `work/digests/`, `work/off_identity.md` |
| invariants | `code/check_invariants.py`, `code/invariants_table.py`; `work/invariants/`, `work/invariants.md` |
| counts near the macula; rings, ends, voids; wide vessels near the fovea; labels | `code/macula.py`, `code/macula_run.py`, `code/macula_table.py`, `code/strange.py`, `code/strange_table.py`, `code/voids.py`, `code/labels.py`; `work/macula_table.md`, `work/strange_table.md`, `work/voids_table.md`, `work/wide_near_fovea.json`, `work/labels.json` |
| reports, their comparison, the drawings pixel by pixel, the card on 14 eyes | `specs/`, `code/mkspec.py`, `code/report_compare.py`, `code/render_compare.py`, `code/card_14.py`; `work/reports/`, `work/report_compare.md`, `work/render_compare.json`, `work/card_14.json` |
| pins, dormant parameters, Vivarium against generate, seconds | `code/extras.py`; `work/extras.json` |
| OCTA step | `code/octa_eye.py`, `code/octa_field.py`, `code/octa_step.sh`; `work/octa/out/`, `work/octa_table.md` |
| the tests of c632059 and of the development branch; the development branch's `plexus.py` with the patch | `tests_pin/`, `code/chain2.sh`, `code/chain3.sh`; `work/tests_*.log`; `head_check/` |
| the sheets (38) | `code/draw_sheets.py`; `sheets/` |
| the queues (one process at a time, each waiting for the one before by process number) | `code/chain*.sh`, `code/after.sh`; `work/chain*.log` |

**Disk.** The folder held 344 MB at its largest and holds 25 MB now. Deleted after measuring: the growth
states and node tables of the 18 eyes, the eyes and networks of the OCTA step, the node tables inside the two
reports, and the two exports of the development branch; each is made again by the script named beside it
(about 20 minutes of one process for everything). The sheets (18 MB), the digests, the tables and the logs are
kept. The machine has 11 GB free.
