### What the numbers say

- **The formed families pass C1 to C4 in every scan made** (@@FORMED_SCANS@@ scans of `fixed`,
  `random` and `held`; scans that fail a check: @@FORMED_FAILS@@). The scans without tails
  (`random_notail`) pass as well; C1 has nothing to read in them.
- **The stack as built fails C1, C2, C3 and C4 in every scan made** (@@AS_BUILT_SCANS@@ scans;
  scans that pass a check: @@AS_BUILT_PASSES@@). It fails C3 by its second half in every scan
  (@@AS_BUILT_C3II@@ of the voxels below the zones have a noise of exactly 0, against a limit of
  0.10); the first half alone passes it in @@AS_BUILT_C3I@@ of the @@AS_BUILT_SCANS@@ scans, the
  six scans of the gate's eye 6006 among them. It fails C2 by all three parts: two samples
  wholly inside a zone hold the same value at every A-scan (1.000 between neighbours and three
  apart).
- C1 where the tail label is 1 in both samples lies between @@C1_ABOVE@@ above version 2's
  wording in the drawn scans of the formed families (the addendum expected 0.001 to 0.006 at
  G = 40 um; at the fixed family's numbers the difference is larger, @@C1_FIXED@@ against
  @@C1_FIXED_V2@@). The largest value of a drawn scan is @@C1_MOST@@ (eye 6003, scan 1,
  `random`, which drew G = 39.1 um; limit 0.95). At the nine corners with G = 40 um it reads
  @@C1_AT_G40@@: the room at the long end of the grain is @@C1_ROOM@@.
- C2 (a) reads at most @@C2A_MOST@@ in a drawn scan and @@C2A_CORNER@@ at the corners with
  r = 0.9 (limit 0.85); C2 (b) at most @@C2B_MOST@@ in a drawn scan and @@C2B_CORNER@@ at the
  corners (limit 0.5).
- C2 (c) in the families that are asked (`fixed`, `random`, the scans without tails): the mean
  of the largest noise over a zone is @@C2C_MEAN@@ of the chain's and its standard deviation
  @@C2C_SD@@ (within 10 % asked). With r above 0 the inner zone reads a few per cent above the
  chain's and the outer zone a few per cent below, in every scan alike; with r = 0 both read
  0.98 to 1.01. Both follow from B.5 and from the way B.6 reads (c), by the centre of a sample:
  the sample at the border of the two zones holds the larger of its two parts, which lifts what
  is read for the inner zone; and the sample that the lower border cuts may hold the outer
  zone's largest value while its centre lies below the border, where (c) does not read. At the
  corners the outer zone reads down to @@C2C_CORNER_LOW@@ of the chain's mean:
  @@C2C_CORNER_WORD@@
- **The two sets of samples, counted** (`c2c_which_samples.py`, file
  `numbers_addendum_1/c2c_which_samples_eyes_6001_6006_q0.json`; the noise of the fixed family
  with r, p = 0.6, 1.25 / 0.9, 1 / 0.9, 1.75; eyes 6001 and 6006, scan 0, seeds 600100 and
  600600; against the zone's own value of the same scan, so that no other field enters). The
  largest part of the outer zone lies in a sample whose centre is outside the zone at
  @@OUTER_OUT_6001@@ of the A-scans of eye 6001 and @@OUTER_OUT_6006@@ of eye 6006 (below the
  border: @@OUTER_BELOW_6001@@ and @@OUTER_BELOW_6006@@). C2 (c) then reads @@OUTER_READ_6001@@
  and @@OUTER_READ_6006@@ of the mean of the zone's own value; the zone's own parts over the
  samples by their centre give @@OUTER_OWN@@. For the inner zone the largest part lies outside
  at @@INNER_OUT@@ of the A-scans, its own parts by centre give @@INNER_OWN@@ of its value, and
  C2 (c) reads @@INNER_READ@@, because the border sample holds the larger of two parts. So the
  largest part over the samples that take part in a zone is the zone's value to the last bit (a
  test), and the largest noise that C2 (c) reads is not: **the two sets of samples are not the
  same in this build, which follows addendum 1 as it is fixed.** The coordinator's amendment
  A16, point 5, of 05:45 UTC asks that they be one set by construction and that addendum 2 name
  it; the maker is not yet built to that (`DEPARTURES.md`, part J, point 6).
- The count of a full sample below the outer zone is 1.372 in eye 6001 and 1.328 in eye 6006, at
  every A-scan (`volumes.zones`; a test holds the rule on eye 6001). B.5 quotes 1.38 for eye
  6006 as arithmetic that was not run.
- Counts: the tail label covers @@TAIL_FIXED@@ of the voxels in `fixed` and @@TAIL_RANDOM@@ in
  `random`; @@BYTE0_RANDOM@@ of the bytes of a random volume are 0 (the addendum's entry 5 quotes
  0.067 to 0.095 from version 2's forms); @@NOPIECE_FIXED@@ of the gathered signal of the fixed
  family lies in sources without a piece in reach (0.106 to 0.109 with version 2's W of 18 um).
- A scan takes @@SECONDS_FURTHER@@ s once the cells of its field are made (the first scan of a
  field @@SECONDS_FIRST@@ s), and a process that opens an eye and makes two scans peaks at
  @@PEAK@@ MB. A volume file weighs @@FILE_BYTES@@ bytes in the new forms. By the mean weight
  of each family on eye 6001 and the mix of the 222 volumes (40 as built, 40 fixed, 76 random,
  48 held, 18 without tails) the volumes of the cache weigh @@CACHE_MB@@ MB; the first gate
  counted 343 MB for the whole cache with 222 volumes of 1.24 MB from version 2's forms, which
  is 275 MB of volumes, so the whole cache comes to about @@CACHE_WHOLE@@ MB. Tube fields were
  not weighed. The same eye, family and scan gave the same file, the same volume and the same
  noise-free tail in two processes for every family: @@SAME_BYTES@@.

## 6. Tests

`test_checks.py` (27 tests, no eye): for each check and each of its parts one planted case that
fails and one that passes. C1: one picture against a grain of its own; one picture where the
tail shows against one picture under the flow only; pairs below 500 voxels; no tail. C2: one
pattern against new noise (a); noise alike as real noise is, too much alike, and alike three
samples apart (a, b); pairs below 5,000 A-scans; the largest noise of a zone, a factor f, a law
that is not asked (c). C3: a sample without noise (i); exact zeros below the zones while every
sample has noise (ii); the bound of a tenth; fewer than 500 voxels below. C4: copies against a
tail with a grain of its own; copies that only one form of the rule finds; no tail. C5: six
ways to import the truth; an import by a name made at run time; a module loaded from the truth;
a file opened in it; other digests.

`test_volumes.py` (48 tests): the table against the numbers of the protocol that no addendum
changed, and against addendum 1's table E.2 row by row; the table names exactly the addenda
that have digest files, with their digests; no number of a family or a check in the code; the
eleven numbers of a scan in the addendum's order, by a second derivation; **a scan draws the
same first seven uniform numbers as before** (288 scans, against the copy of the old maker, and
with version 2's ranges the seven numbers themselves to the bit); the ranges over 600 scans a
family; the scan without tails; the forms on planted numbers, the tail weight with its scale
and its cap (the addendum's own numbers: 0.42 under a capillary in the fixed family, the cap
from 17, 24, 30 and 31 um, 0.04 to 0.64 under a capillary over the ranges); the mixing along
depth at four pairs of r and p, and its refusals; the per-cell flow against the chain's
projection; what a scan could show; the calibre map; zones; **the counts of the noise by the
rule of B.5 with its three mends**; `as_built` against the per-cell values; **the largest part
over a zone is the zone's value, to the last bit, at three pairs of r and p and both noise
laws**; the value below the outer zone by a second computation; **with r = 0 the noise is the
old maker's**, and **a scan with r = 0 and version 2's numbers has the bytes of the copy of the
old maker** (as built, fixed, random twice, held); the scan without tails has the flow and the
noise of the random scan; the digests of code and table in `physics`; the same bytes from a
newly opened eye, from the physics of a file, under a numpy that raises, and **from another
process in a copy of the maker without the truth, in all five families**.

`test_joined.py` (8 tests): as before; the fixed family passes C1 to C4 on eye 6001 with the
truth of the field.

`test_trial_eyes.py` (4 tests): the test eyes are refused by their number, and `measure.py`,
`run_checks.py` and `corners.py`, handed a test eye, stop before a file of it is opened.

@@PYTEST@@

## 7. What was checked, and what was not

Checked: section 6; the numbers of section 5, each made by the script named there on the eyes
and seeds named there; the folder against addendum 1's E.1, E.2 and E.3 line by line, and the
noise rule against B.5 sentence by sentence.

Not checked:

- **The test eyes, in any way.** Nothing here opened eye 6007 or 6008.
- The gate's own run: C1 to C5 by the gate's code on the six scans of eye 6006, and C5 in the
  gate's copy of the directories. The six scans were made and checked here by `run_checks.py`.
- The formed families on eyes 6002 and 6004, and the scans 2 to 5 of any eye but 6006.
- The corners on any eye but 6001, any scan but 0, and any corner but the twelve of section 5.
  No corner holds r between 0 and 0.9, or the low ends of r with the high ends of p.
- The tube fields of arm N: no tube field was made or scanned with the maker as it stands.
- Whether the harness makes its cache and its gate with the maker as it stands: its code was
  read for what it calls, not run (`DEPARTURES.md`, part I).
- The same bytes on another machine or with another numerical library. Two processes on this
  machine agree. The mixing along depth is done sample by sample in a fixed order, so it does
  not depend on the number of threads; the Cholesky factor comes from the numerical library.
- **Amendment A16, point 5 (one set of samples for the zone's largest value and for C2 (c)) is
  not built**: it came while this pass ran, and addendum 2, which is to name the set, was not
  fixed. The maker follows addendum 1 as it is fixed.
- The noise three and four samples apart, and the brightness of a single sample by its place in
  a zone, were not measured on a made volume; the addendum gives them from its probes.
- Whether any form resembles a device: stage S reads nothing real, and every form of section 3
  is assumed.
- Time on a free machine: other runs shared the processors (load 1 to 2 while these ran).
- `write_numbers_addendum_1.py` has 16 lines of text of 95 to 97 characters that black leaves as
  they are.
