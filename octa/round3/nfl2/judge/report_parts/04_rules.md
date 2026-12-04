## 4. The rules of the round for the whole prototype with the mended bed

Eyes 6001 to 6008, 6101 to 6104, 6701, 6702 and 6801 to 6804. Rule A4 is section 3, "the other beds piece for piece" is
section 5.

### 4.1 A1: the same tissue in two fields

Judge B's `same_tissue.py`, unchanged, both ways (every piece of the smaller field in the larger and the reverse; place,
lumen, kind, bed, role), over what both save and over the field proper.

@@include work/same_tissue.md@@

**Kept.** One pair is not the same: the 3 mm field on the head of eye 6003 in its disc field, over what is saved: 2
pieces of the DEEP bed carry another lumen (by 0.028 um); no piece is missing; the builder found it and says so. A PROBE
of both fields without the bed has the same 2 pieces with the same difference (`work/same/probe_no_bed0_6003_hs3_in_
disc45_saved.json`), so it is the pattern's deep bed and not this bed. Nothing of the bed, its links or its ties differs
in any comparison.

### 4.2 A2: the same bytes from fresh processes under different PYTHONHASHSEED

- **My builds against the delivered networks**: the fourteen delivered fields (eyes 6001 to 6008 at 3 mm, 6001 and 6005
  at 6 mm, the disc fields of 6001 to 6004), each built here in a fresh process under a hash seed of my own (9101 to 9125;
  the builder used the seed and 7 x seed + 13): the md5 of the node table, the segment table and the layer file are the
  delivered ones in 14 of 14 (`work/bytes_vs_delivered.json`). The descriptions differ in seconds and memory only.
- **A field built twice or more here under different hash seeds**: BYTES_TWICE.

**Kept.**

### 4.3 A3: a bounded reach, stated as a sum that holds and measured with smaller halos

**Measured.** The same field built with another halo, what is saved held piece by piece against the build with the
default halo of 1.0 mm (`jm_other.py`, `same_tissue.py`); 35 builds on eight fields: the fovea of eyes 6002, 6003,
6005, 6801; the dense nasal field of eyes 6005 and 6804; the disc fields of eyes 6003 and 6802. Seven of them are fields
the builder did not use for this; the fovea of eye 6003 is the one on which the builder reports a difference:

@@include work/reach.md@@

- With 0.2 mm the bed or its links differ in seven fields of eight (the builder: in one of five, "only with 0.2 mm in
  eye 6003"; the builder's numbers for that eye are mine: 6 lumens, 20 pieces of links, 121 um inside).
- **With 0.4 mm they still differ in one: the disc field of the judging eye 6802: 18 pieces of the bed and 13 of links
  are not made, up to 185 um inside the saved edge**, while the superficial bed there is the same piece for piece.
- With 0.6 mm and more the bed and its links are the same in 19 builds of 19, and with 0.8 and 1.5 mm every piece of every
  bed (12 of 12).
- A ninth field, made to try the statement at its weakest place (the saved edge 0.04 mm from the dead patch of eye 6003
  that the bed revives; halos of 0.2 to 1.0 against 1.5 mm): with 0.2 mm 77 pieces of the bed and 29 of links differ;
  with 0.4 mm and more nothing of the bed or its links.

So the measured reach of the bed lies between 0.4 and 0.6 mm, well inside the default halo. **Kept as measured.**

**Stated.** The amended text (section 3) states 0.84 mm for what the bed reads of the other beds, 1.20 mm of drawn
vessels for a piece of a capillary on the head and 1.38 mm for a piece of a tie, against 1.25 mm of drawn pieces that
the pattern hands; the builder marks the rule not kept for the last. Read against the code, the sum is better than the
first rebuild's (no peel of the bed, one step for the links' competition, a landing that reads 15 um of its vessel and
not the whole vessel), and it still does not hold as a sum:

1. **An ear may run through pieces that the other beds left standing, at a ten-thousandth of their length**
   (`nfl._ears`: `weight = np.where((what == TIE) | (what == STANDING), LIGHT * (flat + 1e-3), flat)`). Neither the
   witness length nor the debt counts such a piece more, so an ear of 0.45 mm "along the bed" spans, in the plane, 0.45
   mm plus whatever dead patch it crosses; such a patch is wider than 0.5 mm by definition, and the widest I measured
   brought onto ears is 0.76 mm across (eye 6803). The term "the ear: 0.45" of the sum is therefore not a bound where
   revive acts. The text says the flag "left standing" has no bound and is read as given; it does not say that the EAR
   has none either. The one build made to show it did not show it (above).
2. **The pattern has an unbounded step after the bed**: when the tables are written, every vessel that is not drawn and
   ends blind is peeled back to its junction over the whole built box (`assemble.tables`). It is the pattern's, it takes
   out the twig that the bed's revive had kept (the 15 pieces of eye 6005), and no sum counts it.
3. **Pieces of ties: 1.38 mm against 1.25 mm handed** (the builder's own statement; not met in a build of the builder's or of mine).

**Not kept as a statement**, as the builder marks it, and for one reason more than the builder gives.

### 4.4 A5: cost and peak memory

Pairs built one after the other at one load (3.9 to 4.4), the delivered refined prototype with round 1's bed against the
mended prototype, each twice:

@@include work/cost_pairs.md@@

Over all my builds with the mended prototype at the default halo: COST_ALL. No build went above 1 GB; no process of this
judging went above 2 GB; none hit its limit of time or memory. **Kept**: a 3 mm field costs 0.8 to 2.8 s and 31 to 81 MB
more than with round 1's bed and stays under 20 s and 1 GB; the bed itself takes 1.6 to 3.0 s of a 3 mm build, 4.3 to
7.5 s of a 6 mm one and 4.3 to 7.2 s of a disc field (its own record).

### 4.5 What the code may not do (read: `nfl.py` whole, `hashing.py`, the call in `field.py`, `assemble.tables`)

- **No generator with a state.** Every choice of the bed is a hash of the eye's key, a stream (51040 to 51045, 51047,
  51050; 51048 and 51049 only in switches that are off) and whole numbers that name a sheet, a lattice cell, the number
  of a point or the cell of a place. No `set`, no `hash()` of Python decides an order. **One thing the builder does not
  say:** `nfl.standing_interface` calls `tissue.Noise(seed, STREAMS["warp"], ...)`, and that class makes
  `np.random.default_rng([seed, stream])` to draw the waves of the pattern's waviness field. The builder's statement "the syntax
  tree of `nfl.py` holds no name of a generator" is true and beside the point: the generator is made in a module that
  `nfl.py` calls. It is seeded by the eye and the stream alone, is the same in every box, and no choice of the bed is
  drawn from it, so no result can depend on an order; but it is a generator with a state inside the bed's work, and the
  package's `tissue.py` forbids itself exactly that. In the port the field has to come from `tissue.noise` (a hash) or
  be handed to the bed. **Kept in effect, with that remark.**
- **No order of handling that can change a result.** Every list is put in the order of names (lexsorts by sheet, cell
  and number), rules that could depend on an order are worked in one step from the state before the step, and equal
  ways are parted by hashed lengths under a picometre. I found no place where the order of a container decides. **Kept.**
- **No pressure, flow or solve read by geometry.** `nfl.py` reads of the field only pieces (ends, bed, kind, lumen, role),
  places, the waviness, the count of nodes, the flag "left standing" and the strand labels; of the eye its density
  traits, the disc and the lumen; of the layers their functions. A lumen is a hash of the least name of the pieces of
  its vessel (a tie: 1.22 or v1 times a capillary lumen). **Kept.**

### 4.6 Numbers set: on which eye, and when

The builder lists fifteen numbers and switches with the eye each was set on (eyes 6001 to 6005 and the heads of 6002
and 6003). Held against the times of the builder's build records: of 301 records under `build/work/nets`, 296 are of eyes 6001 to
6008 and 5 of other eyes (the 6 mm fields of eyes 6101, 6102, 6701, 6702 at 05:38 to 05:39 and a probe of eye 6701 at
05:41), all after the second freeze of the code at 04:57; `proto/` has not changed since (md5 of `nfl.py` 51768745...,
the one the amended text names). Neither `proto/` nor the builder's scripts name ROSE, OCTA-500 or a tracing. **Kept**: no number
was set on a judging eye or on a test part. Two things I note beside it: the wander and the shift of the joins were
chosen by rows of the judges' own code on three development eyes, which is what development eyes are for; and `tie_reach`
was chosen "by an AI vision look at a drawing of that head (ties a hairball at 0.30)", which is a judgement of a picture
by the builder's own eye, said as such.
