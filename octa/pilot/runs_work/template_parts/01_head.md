# Pilot of the pre-training test: the prototype sets on the real development parts

Run on 3 December 2026 (08:21 to {{END}} UTC) on eight of the 18 sets that `pilot/sets.md` describes and
`pilot/check.md` checked. Written {{now}} by `pilot/runs_work/write_report.py` from `pilot/results.json`:
every table, and every number in the text, is filled in from the run records when the file is written;
none is typed. The trail of the work, with every hypothesis and what came of it: `pilot/runs_log.md`.

What this run is. Since the sets were made, both instrument prototypes have been judged and superseded
(the thin volume draws capillaries too dim, the picture plane draws every capillary bright), and the
capillary patterns are being redesigned. So this run chooses nothing between designs or instruments.
It takes the whole path once (set, harness, report, check) and leaves a "before" measurement that later
sets are held against. The coordinator set the queue (section 1); everything outside it is listed in
section 11 as not run. Everything here is the development mode: real training and validation parts,
no test image, no few-label run.

Names: `physics` is the thin-volume instrument, `export` the picture-plane instrument; `svc` the
superficial slab, `dvc` the deep complex; `units` and `mesh` are capillary designs, `trees` the drawn
arterioles and venules alone, `meshnotwigs` the design mesh on trees without the twigs under 12 um.
A "point" is 0.01 of a score.

