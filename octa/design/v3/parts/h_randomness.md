
## 6. Randomness, independence of the field, variation between eyes

Three requirements stand over this section. They were the rules of the third round of
prototypes, and the pattern was accepted because it kept them in test; the port has to keep
them, and section 8 has a test for each.

- **R1. The same tissue in every field.** Where two fields of one eye overlap, no piece, no
  lumen and no label differs: field proper and saved margin; the same centre, another centre,
  an odd centre (1.2, rule 2).
- **R2. Randomness fixed in the tissue.** Every choice is a hash of whole numbers that name
  something in the tissue; no generator of random numbers is made; nothing is handled in an
  order that matters to the result (6.3); the same bytes come from fresh processes.
- **R3. A bounded reach.** Every rule reads the tissue within a distance that is stated by the
  rule or measured by building with less tissue round the field, and a field is built with
  room to spare beyond it (6.2).

### 6.1 Randomness fixed in the tissue (built; amended for the pattern)

- `seed_key(seed)`: the first 64-bit word of `numpy.random.SeedSequence(seed)`, so that seeds
  of any length are different eyes.
- `hash_u64(key, stream, *keys)`: h = mix(key xor mix(stream)); for each integer key k: h =
  mix(h xor mix(k)); mix is the finaliser of splitmix64 (z += 0x9E3779B97F4A7C15; z = (z xor (z
  >> 30)) x 0xBF58476D1CE4E5B9; z = (z xor (z >> 27)) x 0x94D049BB133111EB; z xor (z >> 31)).
  `hash01` = (h >> 11) / 2^53. `hash_normal` = the inverse normal distribution function
  (`scipy.special.ndtri`) of hash01 clipped to [2^-53, 1 - 2^-53]. `rehash(names)` = mix(names).
  `normal_of(names)` (new) is the normal number of unsigned 64-bit names as `hash_normal`
  makes it of a hash: the inverse normal distribution function of (name >> 11) / 2^53 held
  within [2^-53, 1 - 2^-53]; the number of a strand in 3.1, step 9f, is
  `normal_of(rehash(name))`. The key is the key of the eye, or a name that a hash made: a
  bed, a tip and a place of the second wave are keys of the numbers that belong to them; a
  key is one `np.uint64` or an array of the type uint64, which is broadcast with the whole
  numbers (amended: 1.1). Checked: for equal stream numbers the base's three functions
  return the prototype's numbers (`v3/checks`).
- Keys are identities of the tissue and nothing else: the indices of a lattice cell at absolute
  coordinates, a tissue site with the type of its vessel, the number of a node round the ring,
  the name of a tip or of a strand, the cell that holds a place. Never a row number as a key,
  of the node table or of the drawn table, and never a floating-point number. A terminal
  that has no tissue site (the tip of a stem that ends inside a segment of the node table)
  is named by the 1 um cell of the node of that segment (1.3).
- **A place is named by the cell that holds it**: its 1 um cell, (floor(x / 0.001), floor(y /
  0.001)). This is the pattern's way of giving a number to a node that growth made, and it is
  where the rule "never a floating-point number" is met by rounding: two computations of the
  same place that differ in a last digit name it alike unless a coordinate lies within that
  digit of a whole number of um (about one place in 1e12).
- A noise "of a to b mm" is sqrt(2 / 24) times the sum over 24 waves of cos(k . p + phi) at
  absolute coordinates, with direction and phase uniform and the wavelength log-uniform
  between a and b; `tissue.waves` makes the waves and `tissue.noise` sums them element by
  element, so that a place gives the same number wherever it stands in an array. A noise of
  the pattern is `waves(key, stream, (a, b), component=c)`, whose three numbers of wave n are
  hash(key, stream, c, n, 0) for the wavelength, (..., 1) for the direction, (..., 2) for the
  phase. A noise of the pattern for which no component is named has component 0 (the ripple
  of a lumen, the rim, the sleeve, the wave of the nerve fibre bed), and none is made
  without a component: `waves(..., component=None)` draws the keys of the layer model (n, 1
  to 3), which its noises keep with their streams.
  `waves` computes a wave vector as 2 pi / (a (b / a)^s) with the functions of the C
  library; the prototype computed exp(ln a + (ln b - ln a) s) and the direction with numpy's.
  The two are the same number but for their last digits, so a wave vector of the port can
  differ from the prototype's by about 1e-16 of its size (8.1).
- No generator of `numpy.random` is made or used, in any module of this work.

**The streams.** `tissue.STREAMS` holds these names with these numbers. The numbers of the
pattern are those under which it was built and measured, so that the tissue of the package is
the tissue that was judged; the five of the layer model keep the numbers of the base; the
others are new. K is the name of a tip, B the key of a bed, E the key of the eye; "cell" is a
1 um cell.

| Name | Number | Key, and the whole numbers | Used for | In the prototype |
|---|---|---|---|---|
| `traits` | 0 | E; index | the traits (2.3) | a generator |
| `ring_noise` | 1 | E; wave, draw | the wobble of the outlines (2.4) | a generator |
| `depth_noise_1`, `_2`, `_3` | 8, 14, 20 | E; wave, draw | the depth of beds 1 to 3 (2.2) | a generator |
| `bed` | 777 | E; label | the key of a bed | the number 777 |
| `seeds_1`, `_2`, `_3` | 51001 to 51003 | B; i, j, draw: 0, 1 the point; 2 kept; 3 rank; 5 heading; 6 a third tip; 7 its side; 8 its angle; 10 + arm the name of a tip | seeds (3.1, steps 2, 3) | `seeds_svp`, `_icp`, `_dcp` |
| `place` | 51010 | B; cell, number: the name of a tip of a place. B; cell: the rank of a fixed node. E; cell, draw: 8 the order of landings; 15 a vein that takes capillaries; 19, 20, 21 the tips of a place on a twig; 31, 32, 36 the points beside a terminal; 41 to 45 and (41 to 45, k + 1) the arms | places (3.1, 5.1) | `place` |
| `wobble` | 51011 | K; 7 the gain; K; knot: the own turn; K; age, 9: the side on which a barred tip tries | a tip (3.1, 7.3, 7.4) | `wobble` |
| `branch` | 51012 | K; 77 the life; K; k, 0 to 3: when branch k is due, its side, its angle, its name; name of a place of the second wave; 0 or 1, 5: its two tips | a tip (3.1) | `branch` |
| `rank` | 51013 | K; 1: the rank of a tip. B; cell: the rank of a piece in the regression | 3.1 | `prune` |
| `lumen` | 51014 | B; cell: the name of a piece. E; cell, 11, 12, 13, 16: a capillary between beds | 3.1 step 9f; 5.2 | `lumen` |
| `bridge` | 51016 | E; cell, 11 to 15 | which nodes get a capillary between beds (5.2) | `bridge` |
| `axis` | 51020 | E; six components | the tissue's own orientation (3.2, step 6) | `axis` |
| `swirl` | 51021 | E; cell | the swirl of a collecting venule | `swirl` |
| `ripple` | 51022 | B; component 0 | the ripple of a lumen | `lumen_noise` |
| `patch` | 51023 | E; three components | the patchiness of a bed | `density_noise` |
| `collecting` | 51024 | E; cell, 4 | the bow of a collecting venule | `vortex` |
| `edge` | 51025 | E; two components | the ragged inner edges | `edge` |
| `second_wave` | 51026 | B; i, j, draw: 0, 1 the point; 3 rank; 5 heading; 9 name | 3.1, step 5 | `wave2` |
| `rim` | 51027 | E; component 0 | where the pull along the zone acts | `rim` |
| `sleeve` | 51030 | E; component 0 | the clearance along an artery | `sleeve` |
| `ring` | 51031 | E; arc: its lumen; E; k, 1 to 3: a vessel that leaves the ring | 3.2, step 4 | `ring_lumen` |
| `levels` | 51032 | E; cell, 22: a junction; E; name of a strand, 21: a strand | 3.2, step 8 | `planes` |
| `pathway_kind` | 52001 | E; the name of the terminal (1.3): vessel type, site; or vessel type and the two indices of the 1 um cell of the node of its segment | the kind of a pathway (4) | a generator, one number per site; by the row number where there is no site |
| `collecting_begin` | 52002 | E; the name of the terminal, 1 or 2 | where a collecting venule begins (4) | a generator, likewise |
| `crossing` | 52003 | E; the cell of 20 um | which vessel is on top (3.4) | a sine of the place |
| `course` | 52004 | E; cell, 1 to 4 | bow and swing of a course | a sine of the place |
| `warp_x`, `warp_y` | 52005, 52006 | E; wave, draw | the waviness of the tissue | a generator |
| `strand` | 52007 | E; role, two cells | the name of a vessel between beds (1.3) | a count |
| `pathway` | 52008 | E; the name of the terminal | the name of a pathway (1.3) | a count |
| `nfl_points`, `nfl_capillary`, `nfl_wave` | 52010 to 52012 | `nfl_points`: E; i, j, 0 the number of points of a tile; E; i, j, k + 1, 1 to 3 place and mark of its point k. `nfl_capillary`: E; i, j, k, draw: 1 to 3 length, level, lumen; 4 + e the name of the join or tie at its end e; 10 + m the name of its piece m. `nfl_wave`: E; component 0 | the rule of 3.6 that is carried | generators and a sine of the place; no names |

Where one use needs several numbers of one name, the number of the draw is the last key. A new
use gets a new name and a new number. The 42 names that the base carries for the honeycomb
(`cells_1`, `ring_cells`, `places`, `place_move` and the others) are struck; where a name of
this table is one of them (`lumen`, `edge`, `crossing`, `warp_x`, `warp_y`, `strand`,
`pathway`), it takes the number given here. Three streams of the prototype are not carried
because nothing reads them in the pattern that stands: `inlet` (51015), `tie` (51033) and the
draws of options that are switched off.

**What the prototype drew otherwise, and what follows.** Its layer model, its plan and its bed
of the nerve fibre layer came from the first round with generators seeded by the eye and a
stream (the traits; the noises of depth, of the outline and of the waviness; the kinds of
pathways and the beginnings of the collecting venules, one number per tissue site; the
candidates of the nerve fibre bed, tile by tile), and five choices were the number
mod(sin(127.1 x + 311.7 y + 74.7 s) x 43758.5453123, 1) of a floating-point place: which
vessel is on top at a crossing (s = 3), the bow, the turns, the size and the phase of the
swing of a course (31 to 34), and the length, the level and the lumen of a radial capillary
(21 to 23). Both measurers counted the generators as kept within R2, because each is a
function of whole numbers and gives the same bytes; the sine is a function of a last digit
(a change of x by 1e-13 mm moves it by 6e-7) and is what version 2's rule against hashing a
floating-point number was written for. In the package every one of them is a hash of this
table. Three things follow: the eye of a seed is another eye than the prototype's (2.3); the
pattern, which is everything of the rows from `bed` to `levels`, is the prototype's hash for
hash; and the reference test has to feed the prototype's numbers in (8.1).

### 6.2 Independence of the field, and the reach of a rule

- **Per eye and independent of any field by construction**: traits, layers, the three edges,
  the plan (the drawn table, pathways and their kinds, the beginnings of the collecting
  venules, flows), the distance rho of the rules of the fovea.
- **Per field**: the drawn pieces of the box in depth, the places, the three beds, the vessels
  between them, the bed of the nerve fibre layer, the removal, courses, the solve.
- **What is built and what is saved.** The network is built on field + margin (0.4 mm) + halo
  (`halo` = 1.0 mm) and saved on field + margin. A network saved for a small field is, piece
  for piece, the part of the network of a larger field (R1). What stands in the halo is not
  the tissue of a larger box: nothing holds a tip inside the padded box, a node beyond it is
  entered into the border cell of the occupancy, and the length asked and the axis of a
  place beyond it are read in the border cell of their lattice (3.1). None of that is
  saved, and the stage records of 8.1 hold the halo as the prototype makes it.
- **The reach of each rule**, as far as the rule itself bounds it:

  | Rule | Reads the tissue within | Bounded by |
  |---|---|---|
  | the seeds of a bed | half the sum of the gaps of two candidates, gap = `hard` / sqrt(seeds asked per mm2): 0.03 / 0.07 / 0.09 mm on the plateaus of the three beds, 0.3 to 0.5 mm where a bed is asked for least about the fovea | the rule; **the gap has no upper limit** (below) |
  | a round of growth | 0.034 mm (filopodia 0.024 + step 0.010) where no branch is asked; 0.064 to 0.124 mm where one is (rounds 0 to 13: the step, the room clip(`room` / D, 0.02, 0.08) and two cells of the occupancy beyond the last probe, 0.034 mm; 0.067 / 0.109 / 0.124 mm on the plateaus of the three beds) | the rule |
  | the 24 rounds of one bed | 1.3 / 1.9 / 2.1 mm (14 rounds with a branch and 10 without) | the rule |
  | the second wave | the distance `far` of a place, 0.04 to 0.4 mm, within the rounds | the rule |
  | a way (the factor of a lumen, the lean) | 0.30 mm | the limit of the search (`gather_reach`) |
  | the removal of dead branches | 0.5 mm | the rule (`prune_reach`); 0.3 to 0.4 mm by its own check |
  | a sleeve | 0.2 mm | the search for the nearest node |
  | the axis to a collecting venule; from artery to vein | 0.50 mm; 0.3 mm | the searches |
  | drawn vessels: pieces, lowering at crossings | 0.25 mm beyond the box; 0.3 mm | the searches |
  | places on a twig kept apart; a tie of a bare terminal; a capillary between beds | 0.10 mm; 0.08 mm; 0.06 mm | the searches |
  | the rule of 3.6 that is carried | 0.69 mm by its rules | not bounded: an end joins a node that growth made |
  | the solve | what is saved | the cut (5.4) |

- **Growth has a measured reach and no proven bound below what is built.** The three beds are
  grown one after the other and each reads the one before (3.0), so by rule their reaches
  add: 1.3, 1.9 and 2.1 mm and a way of 0.30 mm, about 5.5 mm for a lumen of the deep bed.
  That bound is of no use: it is more than five times what is built. What holds the pattern
  is a measurement. Built with less tissue round the field and compared with the default build
  (second measurement, seven builds of three eyes): with a halo of 0.6 mm the grown beds
  change up to 0.73 mm (pieces) and 0.87 mm (lumens, the deep bed of eye 6007) from the edge
  of the built box, the bed of the nerve fibre layer up to 0.77 mm; with 0.8 mm one eye loses
  six pieces of the bed of the nerve fibre layer 0.85 mm from that edge and another nothing;
  with 0.9 mm nothing; with 1.5 mm in place of 1.0 mm what is saved is the default build piece
  for piece (two eyes; the builders: 1.2 mm, eight eyes, the same). The builders found 0.87
  and 0.85 mm in 17 builds of 11 eyes, and 0.72 mm in their first seven: more builds may find
  more. **The room to spare is 0.13 mm of 1.0 mm, and it is a measurement of at most twenty
  eyes.**
- **A reach that grows where a bed thins out** (computed from the rule; no such field has
  been built). A candidate for a seed keeps others away as far as its gap, and its gap grows
  as the length asked for falls (3.1, step 2): 0.54 mm where the intermediate bed is asked
  for 7.4 mm/mm2 (the temporal field), 2.8 mm where it is asked for 3 mm/mm2 (about 7.5 mm
  from the fovea). Such a candidate is rare there (0.04 per mm2 at 3 mm/mm2), but it decides
  on seeds 1.4 mm and more from it, which is beyond the halo. In a field at the fovea the
  largest gap is about 0.5 mm by the same computation, inside the zone of a sparse eye, and
  the measured reach includes it. A limit on the gap would bound the rule; it would also change the
  tissue wherever a gap is above the limit, so it is a change of the pattern and not part of
  the port (10, risk 3). Test 51 runs on the temporal fixture too and shows whether the halo
  holds there.
- **The test that guards it** (8.2, test 51): for the eyes of the test, the field built with
  the default halo and with a halo of 1.5 mm must save the same network to the last bit. It
  fails as soon as a reach beyond 1.0 mm is met in one of them. The report of work package I
  measures the reach itself (halo 0.6 mm against the default) on every eye that it builds,
  and prints the largest; a reach above 0.9 mm in any eye is a reason to raise `halo`, which
  costs time by the area of the built box (10.5 s for 3 mm with 1.0 mm; about 12 s with 1.2
  mm).
- **Three things that the halo does not bound, each reported or refused instead of
  hidden**: a dead branch wider than 0.5 mm, which stays (`meta["removed"]`: one vessel of
  0.22 mm in one field of 50, on a branch wider than the bound); the innermost vessels of a
  bed, which are marked only when the fovea lies in the
  built box (3.2, step 1): `network` refuses, with `ValueError`, a field whose saved square
  comes nearer to the fovea than the largest radius of R_3 + `ring_depth` while its built box
  does not hold the fovea, which can happen only with a halo below that number (0.74 mm in
  the widest of the eyes 6001 to 6003); and the flow of a piece near the edge of what is
  saved (5.4).

### 6.3 Order: where it enters, and why the result is the same in every field

Arrays are filled in an order, and in several places a rule needs "the first". R1 and R2 hold
because every such order is an order of the tissue. **The order of creation** of a bed is: the
places in the order in which the field lists them (5.1), then the seeds in the order of their
cells (i, then j); the tips of step 6 of 3.1 in the order given there; then round by round:
the two tips of every far place of the second wave (all along their headings, then all
against, each in the order of the cells), and the branches in the order of the tips that
made them; the nodes of a round in the order of their tips; the pieces of a round in the
order: fusions of 7.1, fusions at a seam, fusions of barred tips, steps, each in the order of
the tips.

*The order of creation of any two things of a bed is the same in every box that holds both.*
For the places: the field lists them in an order of the eye (rows of the drawn table; the
nodes of the box, which are rows in the order of their numbers and then the points between,
segment after segment; the nodes of the ring by their number). For the seeds and the places
of the second wave: the order of lattice cells. For everything made in a round, by induction:
it is ordered by the tip that made it, and the order of two tips follows from when and by
what they were made, not from which other tips a box holds.

Where an order is used, and why it is harmless:

1. *A round*: what the filopodia find (7.1), the turn (7.3) and the step (7.4) are functions
   of the nodes of earlier rounds. Within the round the sequence is fixed (7.1 fusions, 7.2,
   7.4 seam, 7.4 barred, steps, 7.5, 7.6), and a later part reads of an earlier one which
   tips have ended and, in 7.6, the occupancy with the new nodes of the round: the room for
   a branch is probed after the steps of all tips are entered, so the new node of another
   tip counts there. The batch is entered by rank (item 2), so this too is a rule on sets.
2. *One occupancy cell, several nodes of a batch*: the highest rank, a hash. *Several tips
   that join one tip*: by rank. *Seeds and far places that clash*: by rank, in one pass; the
   rule is a rule on sets.
3. *The nearest of two nodes at one distance*: the first in the order of the occupancy cells,
   which lie at absolute coordinates.
4. *Equal nodes, doubled pieces, crossings*: the first in the order of creation.
5. *Regression*: the longest strand, lengths rounded to 1e-9 mm, then the least hash.
6. *Junctions of four*: in the order of (x, y), places of the tissue. A junction waits when a
   neighbour that shares a piece with it was handled first, so the result at a junction can
   depend on a chain of such neighbours; the chain is as long as junctions of four that touch
   each other, and three passes handle what waited.
7. *The removal*: blocks of a graph; no order.
8. *Ties and joins*: the nearest node, then the smaller coordinates (bare terminals; the ends
   of radial capillaries); the largest lean, then the order of creation (inlets of the deep
   bed).
9. *The plan*: the order of the rows of the drawn table, twice: the rule of cover for the deep
   bed (4, "What the plan makes of the drawn table", item 4) and the hand-over of flow to a
   terminal (item 3). The node table of an eye is made once and nothing renumbers it, and
   the drawn table is made of it once, in an order that follows from its rows alone (4, "The
   rule, step by step", item 6). No choice is keyed by a row number of either (test 73).
   (Version 2 asked that a node table with its rows in another order give the same plan; the
   pattern does not keep that, and the test is struck.)

Where the result is **not** shown to be independent of an order, each without a case in 144
records of two fields compared: two ways of exactly one length to a draining place (which
one the search takes depends on the numbering of the nodes; the lengths are sums of
floating-point lengths of pieces); two nodes of another bed at exactly one distance from a
node that gets a capillary between beds (the search structure decides); and, at the border
of the built box only, the distance of a far place to the nearest supplied cell, which is
cut off by the edge of the occupancy.

### 6.4 Variation between eyes

From the engine: landmarks, the zone it keeps free, calibres, the demand of the macula. From
2.3: the pit and its floor, the critical thickness, the scale of the layers and of the nerve
fibre layer, capillary density overall and per bed, capillary lumen, the clearance beside
arteries, total flow, the phase of the outlines. From the tissue: every pattern. A wider zone
is asked for through layer parameters (*t_crit*); the zone can widen without the layers
changing. A local change that no number expresses is asked for with a subclass of `Layers`
(1.1). Measured between the eight eyes of the prototype: SD over mean of the length per area
0.11 / 0.06 / 0.09 in the three beds and 0.08 for their sum (0.10 in vivo, Pinhas 2014), with
a density trait of SD 0.08 where the package has 0.10.
