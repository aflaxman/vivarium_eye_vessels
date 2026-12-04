## 5. The judging eyes (2001 to 2012, 101 to 108, 0, 7): every table

Twenty-two eyes, grown once, with the rule and the numbers as they stood at 01:41 UTC (`plexus.py` of the
copy: sha256 c416561a...), closed under the six variants, measured by `code/measure.py`. Nothing of the rule
was changed afterwards (section 9 says what was). Per eye; then the mean, the SD between eyes, the worst eye
and the count of eyes beyond each stated limit. Every number of every eye: `results_judge.json`.

### 5.1 The invariants of the package, the rounds, two processes (item a)

{{judge:a_invariants}}

The checks are the check's own (`chk_invariants.py`: its `state_checks` and `table_checks`). One row of its
table is left out because it is no invariant: "the rows of sites carry the flow of the state". In every
node table, the unchanged eye's included, about one site row in twenty carries another flow than its site has
in the state (the geometry lets a side branch leave its trunk beside the site where it forks); the check's
own file shows 585 to 659 such rows per eye where its report says "exactly". Section 5.3 says what follows
from it here.

{{judge:a_stage}}

**The same eye in two processes, and through Vivarium.** One process is the copy-and-close of
`code/grow.py`; the other a whole run of the eye with the variant's parameters in a fresh process with
PYTHONHASHSEED 101 (`code/digest_eye.py`); compared are the digests of every leaf of the growth state (the
generator among them) and of the node table (`code/two_processes.py`). All thirty eyes for the three
bounded variants; the 22 judging eyes and two development eyes for S and S0:

{{file:work/two_processes.md}}

Through Vivarium (the node tables that the package's report kept, section 5.9, against the engine alone):

{{file:work/vivarium_same.md}}

### 5.2 The tail (item b)

{{judge:b1_nearest_40}}

{{judge:b2_nearest_60}}

{{judge:b3_widest_08}}

{{judge:b4_card_40}}

{{judge:b5_card_60}}

What the tables say:

- **The unchanged engine has this fault itself, in fewer eyes**: a row of 40 um and more within 0.6 mm in 1
  of 22 eyes (2011: a vein of 45 um along the lower rim of a large zone, 0.56 mm from the fovea) and within
  0.85 mm in 4; two eyes are more than two tolerances too near on the package's card (2011, 2001).
- **S**: within 0.6 mm in 4 of 22, within 0.85 mm in 8; the least is 0.39 mm (eye 0); a row of 60 um at
  0.60 mm (2001; U 1.49 mm) and 0.86 mm (0; U 2.88 mm); in 13 eyes the widest row within 0.8 mm is more than
  a tenth wider than in U (up to 60 um where U has 40); five eyes two tolerances too near with vessels
  over 40 um, and two (2001, 0) with vessels over 60 um, where no other variant has one. The check's
  finding holds on eyes it did not see: on its three eyes my numbers are its numbers (2001: 0.40 mm, 0:
  0.39 mm, 6008: 0.44 mm), and 2007 (1.37 -> 0.46 mm) and 2004 (1.17 -> 0.61 mm) are new.
- **S0 is worse than S in every count of the tail** (the least eye is the same, 0.40 mm): within 0.6 mm in
  5 eyes, within 0.85 mm in 11, a row of 40 um within 0.8 mm in 10 eyes, eight eyes two tolerances too
  near, a row of 60 um at 0.50 mm (2001). Taking the turn out of the thin template does not mend the wide
  vessel at the zone; it adds to it.
- **B- and B0 have the tail of U**, eye by eye: the nearest row of 40 um lies within 0.01 mm of where it
  lies in U in 22 of 22 eyes (largest difference 0.009 mm), the nearest of 60 um likewise (0.0005 mm), the
  widest row within 0.8 mm is U's (B0: 22.8 for 22.4 um in eye 2002, a thin row), the card differs by
  0.002 DFD at most. Every count beyond a limit is U's count. This is the claim "no trunk can grow at the zone", tested.
- **B\*** stays inside what its slack allows (the widest row within 0.8 mm is at most 8.4 % wider than in U,
  which is 1.3 to the power 1/3.25, the limit of a vein) and still moves the counts, because the counts
  have a threshold: in 8 eyes the nearest row of 40 um lies more than 0.05 mm nearer (2004: 1.17 -> 0.79 mm,
  a vein of 38.8 um that is 40.8 um now), two more eyes have such a row within 0.85 mm (6 against 4), none
  more within 0.6 mm, none more two tolerances too near (two more are one tolerance too near: 6 against 4).

### 5.3 The held vessels (item c)

"By construction" tested: the channels of 0.485 mm2 and more of the unchanged eye within 2.4 mm, one by one
in each variant (the trees of the state; a channel is a tissue site with the site through which it is
perfused).

{{judge:c_held_S}}

{{judge:c_held_S0}}

{{judge:c_held_Bm}}

{{judge:c_held_B0}}

{{judge:c_held_Bs}}

{{judge:c_held_largest_change}}

- **S**: every held channel keeps its parent through the stage; five of eye 2004 have another parent than
  in the unchanged eye at the end (the engine's closing step runs after the studied stage and moved a
  vein). 26.9 % fall below 0.485 mm2 and 6.9 % below 0.07 mm2 (the check: 28 % and 7.4 % on its 14 eyes;
  the worst eye here loses 14.2 % of them, eye 2004), 3.2 % keep their flow to within 1 %, and 1,390
  channels become photograph-wide that were not (63 an eye). The largest flow of a held channel is 8.4
  times what it was (eye 2001).
- **B- and B0**: 7,946 of 7,946 keep their parent, 7,946 their flow (to within 1 %, and to within 1e-9; in
  the whole eye 103,281 of 103,281, of which 98,321 and 99,198 are equal to the last bit; largest relative
  difference 5.6e-16); none falls below 0.485 mm2; none is added. In the whole eye no channel of any flow
  has another parent beyond 2.4 mm, and no row's flow is off by 1 % beyond 2.96 mm (thin channels of
  territories that straddle the reach).
- **B\***: every parent kept, none below 0.485 mm2, none added; 12.8 % keep their flow to within 1 % and
  50.1 % to within 10 %; the largest change is 30.0 %, as set.
- **The territories themselves** (`code/territories.py`, `work/territories.json`: the held channel on which
  every thin site hangs, in the unchanged eye and in the variant): of the 43,992 thin sites within 2.4 mm of
  the 22 eyes, under B- and under B0 NONE hangs on another held channel than in the unchanged eye; under S
  24,780 do (56 %; 48 to 68 % in an eye), under S0 49 %, under B* 29 % (25 to 34 %).

**The rows of the node table are not the channels of the state.** The same question asked of the node table
(`code/held_rows.py`: the rows of the sites of these channels, lumen and place against the unchanged table):

{{judge:c_held_rows}}

Under the strict bound no photographed row is lost and 96.6 % (B-) and 97.6 % (B0) have the lumen they had;
but 3.0 % and 2.1 % are off by more than 1 %, 73 and 54 rows of 7,946 (up to five in an eye) by more than
10 %, the largest by 37 %, and 4.3 % and 3.4 % of the rows lie more than 10 um from where they lay (the
largest move 237 um, eye 2008). The flows of the state are what they were; the geometry draws a side branch
as leaving its trunk a little beside the fork of the plexus, so when a thin branch at a held site is another
branch, the pieces of trunk beside it carry its flow or do not, and where two vessels are drawn as a pair or
freed from a crossing the path moves. This is a property of `geometry.py`, the same that puts 6.2 % of the
photographed rows of the UNCHANGED eye at another flow than their site has in the state, and no rule of the
growth engine can take it out. "Every lumen a photograph shows stays" is therefore true of every channel and
of 97 rows in 100, not of every row.

### 5.4 The direction of thin rows (item d)

{{judge:d1_thin_radial}}

{{judge:d2_thin_round}}

S turns the thin rows round the fovea in 22 of 22 eyes (0.62 of their length more than 60 degrees off the
radius; the check: 0.65 on its eyes). S0 does what it was thought to do in this one row (0.25 / 0.42, near
no direction) at the price of section 5.2. B- and B0 leave the thin rows nearly as radial as U (0.42 and
0.47 within 30 degrees, U 0.50): inside a territory there is little room to turn. B* comes out near no
direction (0.30 / 0.41) with the template of -1.

### 5.5 The drawn macula (item e)

{{judge:e1_density_inner}}

{{judge:e2_density_outer}}

{{judge:e3_void_inner}}

{{judge:e4_void_outer}}

S thins the drawn macula by 13 % (0.8 to 1.5 mm) and 23 % (1.5 to 2 mm) and leaves three to four times the
tissue without a drawn vessel within 150 um; the bounded forms by 5 % and 3 % with the voids of U; B* by
11 % and 17 % with voids between.

### 5.6 What the stage was built for (item f)

{{judge:f1_supplying}}

{{judge:f2_branches}}

{{judge:f3_rows_0.8}}

{{judge:f3_rows_1.0}}

{{judge:f3_rows_1.2}}

{{judge:f4_rows15_0.8}}

{{judge:f4_rows15_1.0}}

{{judge:f4_rows15_1.2}}

{{judge:f5_straight}}

{{judge:f6_crooked_thin}}

{{judge:f7_crooked_15to20}}

Real values beside the rows are the study's and the harness's, as they give them (14 to 18 supplying vessels
"described", two abstracts; about 8 side branches per mm by one reading of Yu et al. 2010; vessels that stand
out in real pictures and spokes: `harness/real_reference.json`, ROSE-1 training folders, Ma et al. 2021); a
count of rows of a node table is not a count of lines in a picture. I did not check them.

- **S does what it was built for on eyes it was not built on**: 24.1 -> 16.8 supplying vessels (16 of 22 eyes
  within 14 to 18), 3.09 -> 5.30 side branches per mm, 48.6 -> 29.0 rows across the 1.2 mm circle, 15.7 -> 7.1
  straight rows aimed at the fovea, each in 22 of 22 eyes or 21.
- **The strict bound gains almost none of it.** Supplying vessels: 25.8 and 25.0 against 24.1, fewer than in
  U in 1 eye of 22 (thin twigs gather to 20 um inside their territories and none of the photographed ones
  may go). Side branches per mm: 2.64 and 2.77 against 3.09, more than in U in no eye (two twigs at a held
  site become one). Rows across 1.2 mm: 44.5 and 45.9 against 48.6, fewer than in U in 20 and 19 eyes, a
  fifth fewer in none. Straight rows: 14.8 and 14.9 against 15.7. The thin rows are hardly more crooked
  (under 15 um 4.3 -> 4.7 and 4.5 um rms; at 15 to 20 um 3.7 in all three).
- **B\* gains a part**: rows across 1.2 mm 38.9 (a fifth fewer than in U in 12 of 22 eyes; S: 20), across
  1.0 mm 32.5, straight rows 13.3 (two thirds of U or fewer in 1 eye; S: 21), side branches 3.16 per mm,
  supplying vessels 24.2: half of what S does to the rows on the outer circle, a quarter of what it does to
  the straight rows, nothing of the rest.

### 5.7 Beyond the reach (item g)

{{judge:g_moves_S}}

{{judge:g_moves_S0}}

{{judge:g_moves_Bm}}

{{judge:g_moves_B0}}

{{judge:g_moves_Bs}}

Under S rows beyond 4 mm move by more than 1 um in 22 of 22 eyes and by more than 10 um in 11 (the check: 5
of 14; the largest here is its 191 um on the nerve head of eye 2001), out to 7.4 mm from the fovea. Under
the strict bound no row beyond 4 mm moves by more than 0.1 um in any eye, and the farthest row that moves by
1 um lies 3.12 mm from the fovea: between 2.4 and 3.1 mm the rows of territories that straddle the reach
move (by up to 73 um). B* loses this again: its limits let the trunks beyond the reach carry up to 30 %
more or less, and rows beyond 4 mm move by more than 10 um in 5 of 22 eyes (up to 104 um).

### 5.8 Labels (item h)

{{judge:h1_crossings}}

{{judge:h2_kept_length}}

The check's fault 5 holds on these eyes: under S three eyes of 22 fall below the 10 crossings that the
capillary specification tolerates (7 in eye 2003), under S0 four (5 in eye 2005), and the kept length falls
by more than a tenth in 20 eyes. The bounded forms keep the crossings (12 and 14 at least) and the length;
B* loses 3.5 crossings in the mean (11 at least) and 7 % of the length. The unchanged engine has two eyes
ABOVE 28 crossings; B- has one, B0 none, B* one.
