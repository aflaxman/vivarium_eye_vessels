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

{{file|tables/probes_short.md}}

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

@@ROUNDS@@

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
