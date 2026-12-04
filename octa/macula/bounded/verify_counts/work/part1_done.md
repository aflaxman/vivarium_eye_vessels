## 1. What I did, and on what

- **The code.** Read the patch of the rule against the study's copy line by line, and the functions it calls
  (section 2). Rebuilt the colleague's file from the pinned commit and the two patches (`cmp`).
- **The eyes.** Sixteen, fixed before anything was run: the six that nobody had used (3001 to 3006) and ten
  of the 22 judging eyes (0, 7, 2001, 2004, 2006, 2009, 2011, 103, 104, 108). Each under U, S, S0, B-, B0 and
  B\*, by WHOLE runs of the engine's public functions in a fresh process each (`code/vgrow.py`), 96 runs, and a
  second time in other processes with another hash seed (78 runs). Three copies of the engine were run
  for the identities: the pinned source taken from the commit, the study's copy, the colleague's copy.
- **The measures.** All mine (`code/vmeasure.py`; the anatomy card is the package's), written before I read
  the colleague's `measure.py`, and held against the colleague's per-eye results afterwards
  (`build/results_judge.json`) on the ten judging eyes. The definitions of the supplying vessels, of rows on
  circles and of straight rows I took from the study's `macstats.py` and the counter it calls, which I read
  first: my code for these three is my own and follows the same steps. A checker of the invariants of my own.
- **Probes that the answer does not have**: the bound after every single sweep; the bound under nine other
  settings of the stage; the stage at 80 and 120 rounds; the colleague's own digest function on my runs
  against the digests the colleague kept; the colleague's self-test and `measure.py` run again as copies;
  where a photographed row moves under the strict bound, and whether the last bit of a flow does it.
- **The times**: the colleague's log against the times of the files and the logs of the queues (section 6).

One process of mine at a time, at low priority (`code/queue.sh`; anything that grows or measures an eye
between two jobs through `code/gated.sh`). Not kept throughout: about twenty short Python commands of a second
or less (reading a file, changing a line of a script, a syntax check) ran beside a job of the queue between
02:53 and 03:32, and a waiting loop of mine with a wrong pattern slept eight minutes away (the log has
both). The folder held 290 MB at most and holds under 100 MB now. The copies of the colleague's code that I
ran write into my folder; no file of the
colleague, of the study or of the check was changed; nothing was left outside
`octa/macula/bounded/verify_counts/` (a stray line of a command of 02:49 copied the pinned source to `/tmp/_x`
and removed it in the same breath). I opened no picture: the looking, the report through Vivarium and the
OCTA step are not on my side and I say nothing about them (section 8).
