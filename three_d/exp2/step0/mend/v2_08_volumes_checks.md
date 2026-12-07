### 4.2 How a volume is made

By the unchanged maker: `volumes.open_eye(prefix, e)`, then `volumes.scan(eye, family, q)`, then
`volumes.save`. The preset is `angiovue_3mm`; the scan is taken without motion; the grid is that
of 0.2.

- An eye must be read through the door of the exchange format, as the package wrote it. The
  maker falls back to an adapter for old networks without saying so; the step looks at the scene
  (`legacy` must be false) and stops at an eye that went through the adapter.
- The maker refuses an eye whose inner surface is not a plane at depth 0. An eye that the maker
  refuses stops the step until the coordinator has decided in writing. Such an eye is not
  replaced: it says something about eyes of the package.
- The truth of a field is made once by `joined.truth_of(eye)`: five draws of the scratch raster
  put together into the 13 arrays of 3D-1's protocol, 12.4, and "the scan could show" from the
  instrument's cells.
- Files: `cache/volumes/<family>/field<e>_q<q>.npz` (`volume` as bytes of the shape
  (16, 304, 304), `tail_bits`, `physics`), `cache/truth/field<e>.npz`, `cache/index.csv` (one row
  a volume: set, family, field, q, file, SHA-256, bytes, the drawn numbers, the maker's digest),
  `cache/digests.json` (the SHA-256 of every file of the cache, the maker's digest, the
  digest of this text) and the mark `cache/volumes/held/NO_RULE_BEFORE_THE_PROTOCOL.md` (9.4).

### 4.3 What the checks C1 to C4 are run on

The checks are the maker's, with the bounds of the maker's table and of no other place:

| check | what it asks, with its bound |
|---|---|
| C1 | where the tail shows in two neighbouring samples, its grain correlates at most 0.95, in every pair of samples with 500 such voxels or more |
| C2 | the noise of two samples of a zone has a rank correlation of at most 0.85 between neighbours (a) and of at most 0.5 three samples apart (b), in every pair with 5,000 A-scans or more; the mean and the standard deviation of the largest noise over a zone lie within 10 % of those of the instrument's own zone noise of the same scan (c) |
| C3 | every sample has noise: at least a quarter of the share of the fullest inner sample (i); of the voxels below the zones at most a tenth have a noise of exactly 0 (ii) |
| C4 | the one-line rule "same value in the next sample" finds the tail label at a Dice below 0.5, and lifts the L of a plain threshold by less than 0.05 |

By which code (ruling 4; 4.4). A scan of a threshold eye or of a training eye goes through the
maker's `checks.run` as it is, which computes C1 to C4. A scan of a development eye goes through
`checks.c1`, `checks.c2` and `checks.c3` alone, with the arguments that `checks.run` forms: the
factor f of the scan, and whether C2 (c) is asked, by the noise family of the scan. C1 to C3
take no class of a voxel, so the truth of a development eye is not handed to its checks at all.

In the held family, whose noise is of another law, C2 (c) is printed and not asked (addendum 1,
B.6). A scan that is checked is made in memory with the instrument's own pictures of it, which
C2 (c) needs. The bytes of its volume must be those of the cached volume of that scan.

- **Asked**: the 24 scans of the two threshold eyes, 12 in the random and 12 in the held family
  (ruling 5), as 3D-1 asked the scans of its threshold eye. C1 to C4 are asked of each. In each
  of them C1 and C2 (a) and (b) must read at least one pair of samples; a check that reads
  nothing has checked nothing (addendum 2, 8.5).
- **What these scans draw is known, and how.** The numbers that a scan draws follow from its
  field, its number and its family alone; no eye is opened for them (`volumes.scan_numbers`). A
  reader of the draft worked them out for the fields of the step before this text was fixed,
  without the maker and without an eye, and they were made again for this text
  (`attack_validity/drawn_numbers.py`; its output `drawn_numbers.txt` has the SHA-256
  `@@SHA_DRAWN_TXT@@`). 3D-1 printed the
  drawn numbers of its scans in the same way (addendum 2, 8.6). What they say:
  - Of the 24 asked scans one draws a grain G above 37 um: eye 385001, random, scan 5 (G 39.4
    um, W 35.8 um, m 1.80, a fade over 1,463 um, r 0.52). No asked scan has a long grain with a
    short fade.
  - Each family has an asked scan whose noise is drawn anew (r = 0), as 3D-1 asked for one in
    each family (addendum 2, 8.4): random, eye 385001, scans 1 and 2; held, eye 385002, scan 3.
  - The largest r of an asked random scan is 0.841 (eye 385002, scan 4), then 0.836 (eye 385001,
    scan 4).
  - Of the 96 training scans four draw G above 37 um, two of them with a short fade: 558009,
    scan 0 (G 39.8 um, fade 32 um); 558013, scan 5 (39.0, 26); 558012, scan 4 (38.8, 786);
    558014, scan 5 (39.3, 91). Five draw r above 0.85, the largest 0.898 (558001, scan 5). Of
    the 16 development scans none draws G above 37 um, and two draw r above 0.85 (385004, scans
    0 and 3: 0.882 and 0.874).
- **The asked scans stay as they are** (ruling 5). The draft of this text named them before
  anybody had worked the numbers out: the scans of the two threshold eyes, which are the two
  lowest numbers of their range. The set was not changed after the numbers were known. No scan
  is taken out, added or drawn again because of what it draws.
- **If a threshold eye is replaced** by the rule of 3.3, its scans draw other numbers. They are
  worked out and written into `checks/drawn_numbers_of_a_replacing_eye.json` before its first
  scan is made. If a family then has no asked scan with r = 0, the checks are also asked of the
  first scan of that family with r = 0, in the order field, then scan: C1 to C4 among the
  training eyes for the random family, C1 to C3 among the development eyes for the held family.
  If there is none there either, the result says that no scan of that family with r = 0 was
  checked.
- **Printed and not asked** (as 3D-1 did for its training scans: addendum 2, 8.3): C1 to C4 for
  the 96 training scans, and C1 to C3 for the 16 development scans. The result gives the least
  room of each bound and names every scan that lies outside one. It names the four training
  scans with the long grain with their readings of C1, whatever they read: two of them lie at
  the corner where 3D-1 found the least room, a long grain with a short fade, and no asked scan
  does. No scan is drawn again, and no range and no bound is moved.
- **The control** (ruling 5). The six scans of eye 385001 in the family `as_built` are made in
  memory and never written. Each must fail C1, C2, C3 (by its second half) and C4, as the gate
  of 3D-1 asked of its threshold eye (addendum 2, 8.5). If the control passes a check in a scan,
  the checks have not been shown to tell a shortcut on eyes of the package: the step stops, no
  training starts, and the coordinator decides in writing.
- C5 (no label writes the input) is a property of the maker's code. The copy has the digest
  that the gate of 3D-1 checked, so C5 is not run again.

What follows from a failing asked scan stands in 7.1.

### 4.4 Check C4 and rule 2

C4 asks whether the one-line rule "same value in the next sample" finds the tails, and whether
that rule, added to a plain threshold, lifts the threshold's L. To answer, the maker's code
computes inside itself the L of the best plain threshold on the scan's signal: the best of 40
levels, held against the truth of that scan. The maker's table calls that threshold rule 1 of
3D-1. The code returns the number under two names: `l_of_the_best_threshold`, and
`l_of_the_best_threshold_with_the_rule` inside `forms`.

Rule 2 says that no rule of 3D-1 is scored on an eye of the package in this step. The step was
also decided with the checks of the maker in it. The coordinator has ruled where the two meet
(ruling 4): **C4 stays.**

- C4 is computed on threshold eyes and training eyes only, never on a development eye. A test
  holds that no development field reaches `checks.run` or `checks.c4`. So no score of a
  threshold exists, in memory or in a file, for an eye on which R is scored.
- Of C4 the step keeps pass or fail and the two numbers that addendum 2, 8.5, allows, the Dice
  on the tail label and the lift, with their two bounds: "Of C4 the maker's scripts write the
  Dice and the lift and not the L of a threshold". Everything else that `checks.c4` returns is
  dropped before anything is written or printed, the two names above among it. A test holds
  that neither name reaches a file.
- A test holds, on made-up arrays that are no eye, that the three calls of 4.3 give C1 to C3
  of `checks.run` to the bit. The same is held on every asked scan when the checks are run:
  `checks_step0.py` makes the three calls beside `checks.run`, and a difference stops the
  step (7.4).
