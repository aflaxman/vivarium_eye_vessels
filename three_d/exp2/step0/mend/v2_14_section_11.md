## 11. What has to be built, and the gate

### 11.1 To build

Every script runs with `-B`, is started by the runner of point 2 under the guard of
`places_step0.py`, and writes a record with the time and the files that Python opened.

1. `frozen/` with `COPIES.json` (2.6).
2. `run_step0.py`, the runner. It starts every process of the step and sets for it what the
   queue of 3D-1 set for each of its jobs (`run_queue.py`, which is not copied):
   `OMP_NUM_THREADS` and `MKL_NUM_THREADS` at 2; the file under `opened/` for the list of opened
   files; the path of 2.4; the niceness, 5 for the two runs and for the rehearsal runs A and
   C and 15 for everything else (10.3); and `harness/` of the step's folder as the working
   folder. Every record holds these settings. The guard does not start without the file for
   its list (2.3), so a script that is started by hand without these settings stops at once.
3. `places_step0.py`: the three lists of eyes and nothing else as a field; every function that
   makes a path refuses a field that is not in the lists; the roles of 2.3, with `sealed/` open
   to two of them alone; the guard refuses every path whose name holds `eye` or `field` before
   a number from 444001 to 444999, every open for writing under `S/three_d/exp1` or under the
   grower, and every closed place: every path under `S/octa` but the Python of 2.4 with its
   libraries, the real data, the sealed folders of 3D-1, and the three files of 7.1 that hold
   a number of C4 (ruling 3).
4. `grow_step0.py`: one eye a process (3.3), its entry in `eyes.json` (3.5), the second growth
   with its comparison (3.4), and the six networks with every row drawn.
5. `make_cache_step0.py` (2.3, 4.2).
6. `checks_step0.py`: `checks.run` on a scan of a threshold or training eye, of which C4 keeps
   only what 4.4 names; `checks.c1`, `c2` and `c3` on a scan of a development eye (4.3), and
   beside `checks.run` on every asked scan (4.4); the asked scans, the printed scans, the
   control; `checks.json`.
7. `count_step0.py` (5.1, 5.2).
8. `stops_step0.py`: reads `checks.json` and `counts.json`, writes `stops.json` with the fixed
   sentences (section 7).
9. `train_step0.py` (2.3, 6.1, 6.3, 6.4).
10. `looks_step0.py`, with the call of the second scorer; both write their scores and marks into
    `sealed/` (6.2, 6.5).
11. `moves_step0.py`, the one program that forms the differences: it holds the two scorers
    against each other, writes the moves, reads the rule of section 8, and writes the digests of
    the sealed files (6.5).
12. `start_run.sh` and the watcher that writes `beside.log` (10.3).
13. `gate_step0.py` (11.2), with its first call before any eye is grown.
14. `result_step0.py`: reads the files of the step outside `sealed/` and nothing else; writes
    the result with the fixed sentences (9.2, 9.3).
15. Tests. Each changed copy and each new script has tests. Among them, on made-up input:
    - a field of the closed range is refused before any file is opened;
    - a scan that fails a check stops the step in `stops.json`, and an asked scan without a
      record stops it too;
    - a median of the base on either side of 2,225, and three eyes below 500;
    - the three cases of 8.2 from made-up scores;
    - no development field reaches `checks.run` or `checks.c4`; the three calls `checks.c1`,
      `c2` and `c3` give C1 to C3 of `checks.run` to the bit, on made-up arrays that are no
      eye; of C4 neither L of a threshold reaches a file;
    - the list of what a look and the program of the moves may write outside `sealed/`: no
      name of a score that a scorer gives stands in a file outside it, and no score of the
      threshold search reaches any file; every role but `look` and `moves` is refused a path
      under `sealed/`;
    - a process in the role of a training is refused every file of a threshold or development
      eye, and a look is refused a held volume of a threshold eye;
    - a run with N = 100 keeps weights after the steps 100 and 200; the digest of the weights is
      the same for one set of weights saved under two names;
    - the search of the gate (11.2, point 12) on planted files: a count of voxels inside the
      closed thousand is listed and stops nothing; a file name, a command line, a column `field`
      and a key `seed` with such a number each stop the step;
    - the counts of section 5 on a planted field whose counts are known by construction.

    The self-test of the two scorers passes with the copies.
16. `harness/CHANGES.md`, `LOG.md`, `DISCLOSURES.md`.

Before the first call of the gate, every changed copy and every new script is read by someone
who did not write it, against the table of 2.3 and against this text, line by line for the
changed copies. That reading also holds the arguments of the three calls of point 6 against
lines 474 to 499 of `checks.py`. A doubt about this text is raised then, while an addendum can
still be written.

### 11.2 The gate

The gate is called twice. **Before the first eye is grown** it holds points 1 to 5 and point 9,
and writes `gate/design_in_writing.md` (9.3). **Before the first training**, the rehearsal
included, it holds every point but the rehearsal's own, and the two runs start only when that
point holds too. The gate writes each point with its numbers.

1. **This text.** It has the SHA-256 of its digest file. The register holds the entries of 3.2,
   with this digest and the commit of the grower. The gate also writes whether the search of the
   register for these numbers was run in the folders that were closed to the register, and what
   it found; that line does not stop the step, which has no test eye.
2. **The grower** (2.1): the commit; the clean tree, by
   `git --no-optional-locks status --porcelain`; the digest of its source; no compiled file.
   Before the trainings also: every eye recorded the same version of the package in its first
   growth and in its second (3.4).
3. **The copies and the texts** (2.2, 2.3, 2.5, 2.6): every digest, on both sides. The maker's
   digest is `da11a0ae...3a2c` as written out in 2.2.
4. **The lines and the design in writing** (9.3): `gate/design_in_writing.md` stands, with its
   time and its digest, and it was written before the first eye was grown.
5. **The changed copies**: the diffs stand in `CHANGES.md`; the reading of 11.1 is written, with
   what it found.
6. **The eyes**: 22 entries; each grown twice with the same four digests; each read through the
   door of the format; and the six networks with every row drawn, each grown twice with the
   same digests.
7. **The cache**: 136 volumes and 22 truth files by the table of 4.1; every file has the digest
   of the cache's list; every volume names the maker's digest; every seed of a scan is 100 e + q
   of a field of the lists; the mark of 9.4 stands.
8. **The checks and the counts**: `checks.json` holds a record for each of the 24 asked scans,
   for a scan that 4.3 adds, for the 96 and the 16 printed scans and for the 6 scans of the
   control, each with its seed; the gate counts them, and an asked scan without a record stops
   the step. `stops.json` stands and says that 7.1 did not stop the step, or names the word
   that let it go on, and that 7.2 did not end the plan; the control failed as asked; both
   second makings of section 5 agree.
9. **The tests** of 11.1 pass.
10. **The processes** (2.4): every record names the files from which its modules were loaded;
    none lies outside the step's folder but the package of the grower, for growing; `places`
    was `places_step0.py` in every process; nothing under `S/three_d/exp1` was written.
11. **The rehearsal** (6.4): the three digests of the weights are the same; both looks of run A
    were made; the loss on the fixed windows at the end of run A is the loss of its look at 200
    steps; the program of the moves says that the two scorers agree; no score was printed.
12. **No seed of the test range was touched.** Shown by four things.
    - The lists of `places_step0.py`, and the test that the guard refuses the range.
    - The lists of opened files and the command lines of every process of the step, searched.
      What such a list does not hold stands in section 13, point 12.
    - Every field and every seed of a scan in `index.csv` and `eyes.json`.
    - A search of every file name under the step's folder, and of every text file outside
      `sealed/`, for a number from 444001 to 444999 and for a seed of a scan from 44400100 to
      44499999, with the pattern of the register's own search (2.5), written out in the gate.
      That pattern takes a number that stands by itself or is glued to `eye`, `seed`, `e` or
      `_`, and not one that follows a point, a digit or another letter.

    What a hit means (ruling 11). A number of the range is a seed where it stands in the name of
    a file or of a folder; in a command line; in the column `field` or `instrument_seed` of
    `index.csv`; or in a record under a key that names a seed: `seed`, `field`, `e`, `eye`,
    `instrument_seed` or `generator_seed`. One such hit stops the step (7.4). Every other hit
    stops nothing. It is listed with its file, its line and its key, and with what the number
    is: a count of voxels, a size, a part of a digest, or a line that names the range as closed.
    The step writes hundreds of counts of six digits, and one of them may fall into that
    thousand by chance. The files that were written before the step was built name the range as
    closed or speak of it (9.1); they are listed as such.

    What this cannot show is a command that was typed outside the step's scripts.
13. **The disk** (10.4): at least 8.1 GB free, the folder below 600 MB.
14. **The machine** (10.3): the list of processes; no other training; the coordinator's line.

### 11.3 The order

1. The text is fixed, and the seeds of 3.2 are entered into the register with what is done on
   which eyes.
2. The copies; the runner, the changed copies and the new scripts; their tests; their reading.
3. The first call of the gate: the lines and the design are written down (9.3).
4. The 22 eyes, each grown twice, and the six networks with every row drawn. From the first
   growth on no addendum is written.
5. The cache.
6. The checks with the control, and the counts.
7. `stops.json`. If 7.1 stops the step, it goes to the coordinator here. If 7.2 ends the plan,
   the step ends here with its result.
8. The second call of the gate, with the rehearsal inside it.
9. The short run, then the long run.
10. The sixteen looks of the long run and the end of the short run, by both scorers, into
    `sealed/`.
11. The moves, and the rule of section 8.
12. The result.
