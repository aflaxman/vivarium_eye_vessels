## 6. Was anything shaped on the judging eyes that the answer does not own up to? (item 5)

What I held against each other: the colleague's log, the times of the files (`stat`: when a file was last
written as a whole and when it was last changed), the logs of the queues (`build/work/logs/`), and the names
and times of the result files.

| what | time (UTC) | source |
|---|---|---|
| `plexus.py` of the copy, last written (sha256 c416561a..., the file I ran) | 01:35:14 | `stat`; my checksum |
| `variants/Bm.json`, `B0.json`, `Bs.json` (B* with its 0.3) | 01:35:32 | `stat` |
| the development eyes measured under the six final variants | 01:36:04 to 01:38:58 | `build/work/measure/600*__*.json` |
| the self-test: 9 checks passed, then a crash in `measure.held` | 01:39:00 | `build/work/logs/selftest.log`, `queue4.log` |
| `measure.py` changed in place | 01:39:43 | `stat` |
| queue 4 ends; queue 5 (the judging eyes) starts | 01:41:19 | `queue4.log` |
| the judging eyes grown and measured, once, six variants | 01:42:08 to 01:53:20 | `build/work/measure/`, `queue5.log` |
| the tables and the summary of the judging eyes first printed | 01:53:21, 01:53:22 | `tables_judge.log`, `judge_summary.txt` |
| `held_rows.py` written | 01:55:33 | `stat` |
| `tables.py` (written 01:28:45) changed in place | 01:59:13 | `stat` |
| `territories.py` written again | 02:23:31 | `stat` |

**What stands.**

- The rule and its numbers stood before a judging eye was grown: the file of the engine was last written at
  01:35:14, six minutes before queue 5 started, and the judging numbers come from that file: on the ten
  judging eyes that I grew again with it, by whole runs of my own, every count that has one definition is the
  colleague's (section 3.1), and my runs equal the digests the colleague kept of them leaf for leaf
  (section 4.3).
- The judging eyes were measured once. `build/work/measure/` holds the six final variants for every judging
  seed and nothing else, each file written once between 01:42 and 01:53; the trial variants were measured on
  the seeds 6001 to 6008 only. The later runs of judging eyes (queue 8, from 02:16) are the whole runs of the
  two-process test, with the same six parameter files.
- The limits of the tail (0.6 mm, 0.85 mm, two tolerances of the card) are older than the judging eyes:
  `summary.py`, which counts them, was written at 01:24:29 and never changed, and the log names them at 01:25
  to 01:35 as the grounds for the slack.
- The answer owns up to `held_rows.py`, to the bounded variants in `territories.py`, to the row taken out of
  the invariants, to the choice of the eyes of the sheets and of the OCTA step, and (section 9, point 6) to
  the change of `measure.py` before the judging eyes.

**What the files do not bear, or the answer does not say.**

1. **"39 of 39" has no record.** The only record of the self-test is of a run that crashed after nine checks
   (`selftest.log`, 01:39:00: `ValueError: zero-size array to reduction operation maximum`, `measure.py` line
   171; `queue4.log` repeats the line). The colleague's log says "`code/selftest.py`: 39 of 39" for 01:35 to
   01:41 and nothing of a crash. I ran a copy of the self-test with `measure.py` as it now stands: 39 of 39,
   "all tests passed" (`work/their_selftest_now.log`). So the statement is true of the final file, was not true
   of the file that measured the development eyes, and the one log on disk shows a crash where the answer
   reports a pass (the answer names no log for it).
2. **The development eyes were measured by another `measure.py` than the judging eyes** (the file of before
   01:39:43). The answer says so in its section 9 and calls the change a guard for a system without a
   photographed channel; its section 4 says "by the same code as the judging eyes". I tested the guard's
   harmlessness on one eye: copies of the colleague's `grow.py` and `measure.py` as they now stand, on the
   development eye 6001 under the six variants, give 2,937 of the 2,942 leaves of the colleague's stored
   records; the five others are seconds of processor time (`work/their_measure_6001.log`). The other seven
   development eyes I did not run again.
3. **The limits of the tables other than the tail's cannot be dated.** "Above 3 %" of bare tissue, "more than
   10 % below the unchanged eye", "above 0.50" of the thin length round the fovea, "more than 10 % wider",
   "a fifth fewer" stand in `tables.py` only. That file was written at 01:28:45, before the judging eyes, and
   changed in place at 01:59:13, six minutes after their tables had first been printed. The change fits what
   the log reports for 01:55 (the row taken out of the invariants), and the number of tables is the same
   before and after (37); whether a limit was touched in it, no file can show. The answer's sentence that the
   limits of the tables "stood before the first judging eye was grown" is the colleague's word, not a record.
   No count of the tail depends on it.

I found nothing of the rule, of its numbers or of the choice of variants that was made after the judging
eyes were seen.
