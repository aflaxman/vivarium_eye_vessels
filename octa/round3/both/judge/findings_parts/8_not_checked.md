## 8. What was not checked, what was cut, and what is taken over

**Not checked.**

- NO COPY OF A COLLEAGUE WAS JUDGED: none exists (`octa/round3/both/build/` holds two entries of a log). Everything here is
  of a probe that this stage made itself; nobody outside the stage has read it.
- The judge of the removal had not reported when this was written (its `findings.md` did not exist at any time I
  looked); nothing of its verdict is in here. Its log to 14:00 is: its numbers for ROUND 1's bed in "order B" (the parts
  run at 0.34 to 0.71 of their bed's mean with 33 to 58 % of their length below a tenth) agree in kind with mine for the
  mended bed.
- Order G in 6 mm fields: rows on three eyes only (6701, 6803, 6916), and a fourth (7118) built for the six tiles; its holes
  were not measured (its superficial bed is F's to the piece in the thirteen fields compared; F's holes are given as G's).
- The judging eyes 6921 to 6936 but 6928, and 6802 and 6804: not built. Fresh eyes 7119 to 7124: not grown. So: ELEVEN
  eyes that no rule was shaped on (five of the earlier stages' judging eyes, six fresh), eight of them in the 3 mm and the
  6 mm field under A and F, nine in the 4 mm field under A, F and G, four at the nerve head. The 4 mm field
  is the one about (0.5, 0) throughout; odd fields are the tiles of eye 7118 and the cuts of eye 6803.
- Holes on a rendered picture: none measured (one attempt given up); two holes of one eye looked at.
- The published numbers: taken from the coordinator's note of 12:34 as checked there; I read no paper.
- Blood by the second judge's solve only; not by the prototype's own solve, not by the package's.
- Rule A1 under order A next to a part that is dead only because the built box ends (the bound is now as wide as the
  halo): no such field was constructed; the same for G next to a chain of carried parts.
- The alternative of decision 4 "the bed's tip ties after the pattern's" (it needs `nfl.lay` cut in two); H stands in for it
  on two fields.
- Whether a pattern's tie passes through a piece of the bed under order first (addendum, item 9): the wiring rows of two
  fields show no vessel of the bed through another vessel; not counted over more fields.
- The nerve head beyond the rows of four fields; nothing of a 12 mm field; nothing at the edge of the tissue.
- Cost at an idle machine: every time here was taken at a load of about 4.
- The geometry of a network built with the solve against one built without it, byte for byte.

**Cut for time** (the coordinator's order of what is kept, note 4 of the task): (a) the copy held against the two stages:
done, nine fields; (b) both orders in the 3 mm and the 6 mm field: done on the eyes named in the tables, not on twelve;
(c) the blood: done; (d) the published measures: done on the graph and on the drawn mask, not on a rendered picture;
(e) the 4 mm and the nerve-head fields: done on the eyes named; (f) "the other twelve eyes": not done.

**Taken over from the first agent of this stage without measuring it again** (its log, 12:58 to 13:47, and the records of
its queues, which ran on by themselves until they ended):

- the three holds of the probe against the two stages on eye 6001 (3 mm, two paths) and eye 6003 (nerve head);
- that the seeds 7101 to 7124 were named nowhere in the scratchpad when it looked;
- every record under `rec/build`, `rec/rows`, `rec/diff`, `rec/flow`, `rec/flowstat`, `rec/same`, `rec/holes` and
  `rec/render`: built and measured by its queues with its scripts (`code/jb_*.py`, `code/q*.sh`), which I read in part
  (`jb_build.py`, `jb_peel.py`, `jb_holes.py`, `jb_flowstat.py`, the rule of two standard deviations in `jb_holesum.py`)
  and did not rewrite; the tables of sections 2 to 4 are made again from these records by its table scripts;
- the peel counts of A and F on eye 6803 (G is mine);
- the brightness of the rendered scans (4.4) and the measure on a rendered picture that was given up;
- the reading of the drawing of eye 7113 in its log (I looked at the drawings of eyes 6803 and 7115 and at the
  rendered scans of eye 7113 myself).

**Mine** (built or measured by my own jobs): the six holds of section 1b; the text held against the code; the peel under G
and on the further fields; eye 6701 at 6 mm under G and the bare tip; the blood part by part (from the records); the bed in
pairs (from the records); the rows of the pattern in four states on two eyes; H; eye 6916; the cuts at the patch of eye
6803; `revive` on; the holes eye by eye and by place (from the records).
