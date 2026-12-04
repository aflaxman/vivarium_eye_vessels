# Running log of the checker "verify_look" (octa/macula/bounded/verify_look)

One agent (an AI model) that had no part in the build. Times are UTC, read from the clock (`date -u`) in the
step in which they are written. All paths are under
`/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/bounded/verify_look/`
unless they begin with `build/` (the colleague's folder, `bounded/build/`), `octa/` or `wt/` (under the scratchpad).

## 4 December 2026

- **02:45** Start. Read `bounded/NOTE_FROM_THE_COORDINATOR_0100.md` (the restart at 00:58; nothing newer).
  A second checker works beside me in `bounded/verify_counts/` (not my folder; not read).
  Read: the colleague's `build/log.md` (all), `build/bounded_answer.md` sections 0 to 4, 5.9, 5.10, 6 to 11
  (the per-eye tables of section 5 as files under `build/tables/`), the earlier check
  `octa/macula/engine_verify/engine_verify.md` (all), the harness's `README.md` (all).
- **02:47** The colleague's caches are gone (deleted at 02:40 by their log: node tables, states, trees, the
  node tables inside the reports). So no node table can be taken from their cache: I grow every eye myself.
  What is left of theirs to hold mine against: `build/work/digests/SEED__VARIANT__snap.json` (every leaf of
  state and node table of every eye and variant they measured).
- **02:47** `src/` = a copy of `build/src` (`diff -rq`: identical; `plexus.py` sha256 c416561a..., the
  one the colleague names). `patch` of `build/variants/bounded_against_pinned.patch` on the pinned
  `wt/engine_pin/src/.../plexus.py` (worktree at c632059, clean) gives that file byte for byte (`cmp`;
  `work/patchcheck/`); only `retina/plexus.py` differs from the pinned source. `py.sh` imports my copy
  (`vivarium_eye_vessels.__file__` printed: `verify_look/src/...`; 139 parameters).
- **02:49** FIXED BEFORE ANY EYE IS GROWN OR DRAWN BY ME.
  - *The recommended variant.* The colleague recommends no variant outright; the one they call "fit to go
    in as an option that is off, for trials at OCTA scale" is B* (`Bs.json`: refine_bound 2, refine_slack
    0.3, template -1). Items 2 and 3 of my task (fundus scale, OCTA scale) are therefore U against B*.
    The sheets show U | S | B- | B0 | B*.
  - *The six judging eyes of the sheets*, chosen from the colleague's own per-eye tables
    (`build/tables/judge_*.md`) so that I look where their numbers say B* is most likely to show a fault,
    four of them eyes that nobody has drawn: **2004** (nearest row of 40 um 1.17 -> 0.79 mm under B*, the
    largest move of the 22; drawn by the colleague, who "would not see the difference without the band"),
    **2009** (1.42 -> 1.15 mm, the second largest; never drawn), **2008** (the most tissue far from a drawn
    vessel under B*, 4.56 % at 1.5 to 2 mm; never drawn), **2002** (the fewest label crossings under B*, 11,
    and the thinnest macula; never drawn), **104** (label crossings 30 under B*, above the tolerance; the
    nearest vessel of 60 um of all eyes; never drawn), **2011** (the unchanged engine's own worst tail,
    0.56 mm; drawn by the colleague, who calls it a fault of the unchanged engine).
  - *The six fresh eyes*: 3001 to 3006, as the task names them. Nobody has grown them under any variant.
  - *Fundus masks*: seeds 101 to 104 (the four the earlier check drew, so that its floor of another
    labeller's hand can be held beside mine).
  - *OCTA scale*: the fresh eyes 3001 and 3002 under U and B* (and, to hold my chain against the
    colleague's table, their eye 2001 under U once more).
  - *How an eye is grown here*: a whole run of the public interface in one process per eye
    (`plexus.run(seed, parameters)`, `network.vessel_network`; `code/grow.py`), not the colleague's
    copy-and-close of a kept state. My digests of the six judging eyes are then held against theirs.
- **02:50** MISTAKE of mine, seconds: `code/grow.py` called `plexus.site_demand` and
  `plexus.avascular_zone_radius`, which the development branch has and the pinned commit (c632059) has not;
  the queue failed on its first three eyes after the unchanged run of each (only the tree file of that run
  was written, and is written again). The demand is now `state["mesh"]["weight"]` and the outline
  `plexus._faz_outline` (what the colleague's `grow.py` reads). Queue 1 started again at 02:50:37 (its log).
- **02:51 to 03:00** While queue 1 grows the eyes (about 50 s an eye for five whole runs): written
  `code/draw.py` (my own sheets; no code of the colleague's was read or used for drawing), `code/zoom.py`,
  `code/count.py` (what I see, counted; with a table drawn by hand whose answers are known),
  `code/mkspec.py`, `code/fundus.py` (the drawings pixel by pixel, with the same eye drawn by another hand as
  the floor), `code/report_compare.py`, `code_octa/build_field.py` and `code/octa_step.sh` (the bed
  generator's copy `octa/macula/engine/bed_proto`, only read; the harness in quick mode with
  `--keep-pictures`), and a runner (`code/runner.sh`, `code/job.sh`: one job of mine at a time, in the order
  of `work/jobs/`; its record is `work/logs/runner.log`).
- **02:52** First eye back (2004, five whole runs). `code/compare_digests.py 2004`: every leaf of the growth
  state (530 / 616 / 702 / 702 / 702 leaves under U / S / B- / B0 / B*) and every leaf of the node table (48)
  that the colleague stored for this eye is equal in my whole run. (Run by hand beside the queue: a second
  process of mine for about a second. From here on such checks go through the runner.)
- **02:59** Seen in the queue's log: the fresh eye **3003 keeps a shared edge** (`shared_edges_left` 1: a
  venous vessel left in the plexus edge of an arterial one, which the package's documents give for about one
  eye in a hundred), unchanged and under every variant alike (1 each). None of the colleague's thirty eyes
  had one.
- **03:04** Queue 1 ended (03:04:38): the twelve eyes of the sheets under U, S, B-, B0, B* (60 whole runs),
  and 101, 102, 103 and 2001 under U and B*. `code/compare_digests.py` on every eye of mine that the
  colleague measured (2002, 2004, 2008, 2009, 2011, 104 under five variants; 101, 102, 103, 2001 under two):
  **38 of 38 eye-variants equal in every leaf** of the growth state (530 to 715 leaves) and of their node
  table (48 leaves; mine carries the provenance besides) (`work/digests_against_build.md`). So their
  copy-and-close of a kept state is a whole run of the public interface, and the eyes behind their tables
  are the eyes the code grows; the cache itself is gone and could not be looked at.
- **03:05** First sheet (2004) drawn and looked at for legibility only: six panels (U, S, B-, B0, B*, and U
  in grey under B*), reduced to 1568 pixels for looking (522 pixels a panel: 5.7 um a pixel at 1.5 mm,
  11.5 um at 3 mm; the pole at 1176 pixels, 31 um a pixel). Thin rows are legible. The dotted circle of the
  reach was too faint and is drawn stronger. Queued: all twelve eyes; the counts; then the reports.
- **03:05 to 03:17** LOOKED at the twelve eyes: for each the sheet within 1.5 mm, within 3 mm and the
  posterior pole (36 sheets, 6 panels each: 180 panels of the five variants and 36 of U in grey under B*),
  reduced to 1568 pixels (the pole: 1176), and five zooms (`work/looking/zoom_*.png`) where I had pointed at
  something. What I saw was written eye by eye while looking: `work/look_notes.md`. One reading was taken
  back after its zoom (a "hook" of eye 2008 under B*, which is the unchanged eye's).
  MISTAKE: `code/count.py` ran in the queue while I looked (it was written before the look, from the task's
  own list of what to look for), and when I checked that job's log at 03:11 I saw one line of counts per
  eye (nearest row of 40 um, thin share round the fovea, combs, rows and spokes on the 1.2 mm circle) for
  all twelve eyes before I had looked at the six fresh ones. The notes of the fresh eyes say so.
- **03:07, 03:11** The package's report through Vivarium with my copy: U 2 min 8 s, B* 2 min. Both equal the
  colleague's kept reports in every number of the four tables (`work/report_compare.md`: 0 cells differ).
- **03:11** The first hand-made test of `code/count.py` FAILED in six of its checks and the count did not
  run: the fault was in my test table (nodes lay exactly on the circle and on the crossings), not in the
  counter. Table moved by 0.013 mm; 21 of 21 checks pass; the counts ran at 03:11 (17 s for 60 tables).
  (The runner's "(exit 0)" is always 0: a slip in `code/runner.sh`; I read each job's own log.)
- **03:13** `code/fundus.py` (eight eyes, drawn as the report draws them; sheets of 101 to 104) and
  `code/report_compare.py`.
- **03:13 to 03:19** OCTA step: 3001, 3002 and 2001 under U and B*, about a minute a network (build 12 s,
  harness quick mode with `--keep-pictures`). Queued further: two more acquisitions of the four networks of
  3001 and 3002 (the scatter of one acquisition, which the colleague passed on unverified), and the fresh
  eyes 3003 and 3004.
- **03:18** `code/count_tables.py`, `code/against_build.py`: my counts of the six judging eyes equal the
  colleague's in 30 of 30 eye-variants for the nearest row of 40 and of 60 um, the widest row within 0.8 mm,
  the directions of thin rows, the drawn length per area in two rings and the rows across the 1.2 mm circle
  (all and of 15 um); the share of tissue far from a row is a few tenths of a per cent lower in mine
  (another grid); my spokes are another definition than their straight rows (`work/against_build.md`).
- **03:19 to 03:22** LOOKED at the fundus drawings of 101 (whole field, and the macula three times enlarged
  with the pixels that differ, beside the same for the unchanged eye in another hand) and of 102, 103, 104
  (macula; one reduced image, `work/looking/fundus_macula_102_103_104.png`), and at the harness's own OCTA
  pictures of 3001 and 3002 under U and B* (`sheets/octa_3001.png`, `sheets/octa_3002.png`; simulated; no
  real picture was opened). Notes in `work/look_notes.md`.
- **03:23** `code/beyond.py` (the rows of tissue sites of the node tables beyond the reach; the table of the
  drawings by ring). `code/card.py` (the package's anatomy card on my twelve eyes; for the six judging eyes
  every value equals the colleague's table `build/tables/judge_b4_card_40.md` to the three digits it gives).
- **03:26** Queued: one whole run of the PINNED engine (`wt/engine_pin/src`) for the fresh eyes 3001 and 3003
  against my copy's unchanged run (`code/pinned_digest.py`).
- **03:13 to 03:29** OCTA step done: 2001, 3001, 3002, 3003, 3004 under U and B* (ten networks, one
  acquisition each), and two more acquisitions (seeds 2 and 3) of the four networks of 3001 and 3002.
  `code/octa_table.py` -> `work/octa_table.md`. My tables of eye 2001 equal the colleague's
  (`build/work/octa/out/U_2001.md`, `Bs_2001.md`) in 45 of 45 rows each. On the four fresh eyes the bright
  lines at half of the plateau on the 1.2 mm circle go 34 -> 28, 32 -> 30, 28 -> 31, 35 -> 25 (three
  acquisitions of 3001: 34, 34, 36 -> 28, 28, 28; of 3002: 32, 36, 34 -> 30, 31, 29); spokes 8 -> 12,
  10 -> 10, 11 -> 12, 16 -> 10; the closed share at equal length falls in all four (0.335 -> 0.270,
  0.345 -> 0.324, 0.316 -> 0.244, 0.305 -> 0.270; real 0.089).
- **03:29** `code/pinned_digest.py`: the pinned engine's whole run of the fresh eyes 3001 and 3003 against my
  copy's unchanged run: 579 of 582 and 537 of 540 leaves of the pinned state equal (the three others are
  the lists of keys of the state, of the mesh and of the parameters, longer in the copy) and 308 of 309 of
  the node table (the other is the list of parameter names in the provenance). 3003 is the eye with a
  shared edge. (`work/pinned_against_copy.md`)
- **03:31 to 03:37** `verify_look_main.md` written (the report without its generated tables);
  `code/build_report.py` puts the tables of `work/` in where the text names them. Read once more against
  the tables; corrected: the mean of the nearest row of 40 um of the six fresh eyes under S (0.88, not
  0.83), "rings in 6 of 6 fresh eyes" under S (more than half of the thin length round the fovea in 5 of 6),
  the mean closed share of the eight OCTA eyes (0.284), "seconds with the geometry" (without), my own
  "no count separates B- from U" (some do, by little), and an explanation I had no evidence for (why a
  drawing has more vessel pixels near the fovea under B*).
- **03:37** No newer note of the coordinator (only the one of 01:00). The runner stopped. Deleted, the
  tables being written: the node tables (97 MB), the eyes and networks of the OCTA step (about 185 MB),
  the node tables, drawings and contact sheets inside the two reports (37 MB), the reduced sheets for
  looking (58 MB; the five zooms were copied to `sheets/`). The folder holds 46 MB.
- **03:39** The report read once more as built; four passages made exact (what switches on the
  unbounded stage; whose eyes show that off is the pinned engine; an hour, not 40 minutes; S0 was not run
  by me). `verify_look.md` built by `code/build_report.py` from `verify_look_main.md` and the tables
  under `work/`. End.
