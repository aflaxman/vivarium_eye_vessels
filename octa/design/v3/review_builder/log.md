# Log: review of version 3 of the capillary specification, as a builder

Times are UTC, read from the clock (`date -u`).

## 3 December

- 21:56 Started. Folder `design/v3/review_builder` made. Read the one note of the coordinator
  in `design/v3` (`NOTE_FROM_THE_COORDINATOR_2053.md`: what the fix of the base's two reviews
  changed, commit 6acab4b). Read the log of the authors of version 3. The specification under
  review: `capillaries_spec_v3.md`, 3,779 lines, md5 700ee0730affff89d3b136c343b90dda (taken
  at 21:56); `port_map.md`, md5 f1113e1ea59bc15af8ccc9576e536230.
  Machine: load 8.3 on four cores, 11 GB of disk free.
  Order of work: (1) the text once, without the prototype's code; (2) every name of the base
  that the text uses, against the base's code; (3) the list of guesses per work package;
  (4) only then the prototype, to say which reading the code has; (5) the plan as a plan
  (files per wave, the parameter dictionary, `interchange.validate` on a delivered network,
  existing outputs).
- 22:14 The text read once in full (3,779 lines), without the prototype's code; `port_map.md`
  and the authors' log read too (both are text of the plan). The base read against the text:
  `retina/tissue.py`, `hemo.py`, `layers.py`, `interchange.py`, `retina/__init__.py` in full;
  of `plexus.py` the entries that the text names (`eye_anatomy`, `site_demand`,
  `avascular_zone_radius`, `parameters`, `fine_axes`, where the fine ellipse is centred); of
  `vnv/capillary_anatomy.py` the names, the role constants, `Target`, and the functions that
  read roles or the description (`first_beds`, `deep_bed_inflow`, `collecting_venules`,
  `removed_share`, `places_far`, `pressures`, `capillary_flow`, `ring_speed`); what the
  base's tests pin of streams, roles and targets. The base is at commit 6acab4b with nothing
  uncommitted (`git status --short` empty at 21:58).
  A second note of the coordinator has arrived (`NOTE_FROM_THE_COORDINATOR_2204.md`, read at
  22:15): the judge of the two designs for the thin vessels has answered (the drawn table of
  the design "dissolve" goes into section 4, as a layer on the snapshot of the generator); the
  engine study proposes a closing stage that is not decided. The note is addressed to the
  writers of version 3; the specification on disk is unchanged since 21:56 (same md5), so
  this review is of the text without that note worked in. What it means for the review: the
  interface of section 4 is held against what the judge's text needs (below, when read).
  Next: the list of guesses, written down before the prototype is opened
  (`first_pass_guesses.md`).
- 22:16 `first_pass_guesses.md` written (the list per work package, before the prototype).
  Then the prototype opened: `README.txt`, `hashing.py`, `grow.py`, `sprout.py`, `bedgrow.py`,
  `field.py`, `plan.py`, `wire.py`, `tissue.py` in full; of `assemble.py` the courses, the
  tables, `make`, `save_layers`; of `beds.py` the roles, `Net`, `_hash01`, `fibre_direction`,
  `icp_density`; the parameters in force from the authors' `checks/prototype_params.json`
  (the values by bed of appendix A.2 agree with it). Of the second measurement:
  `code/flow_solve.py` (what package K ports) and how its row 37 decides that the ring is
  closed (by vessels that touch the zone, not by role).
- 22:34 (clock read 22:34:18; the prototype was opened at 22:16:23, the checks ran between
  the two readings) Checks run (scripts in `review_builder/checks/`, one process at nice 15 each,
  nothing written outside this folder; the base imported with PYTHONDONTWRITEBYTECODE=1):
  - `r01_plan_names.py 6001 6002 6003`: no terminal without a site in three cached eyes
    (3,623 / 3,482 / 3,630 terminals), no name shared; the two readings of "twig" differ by
    one row per twig (33,459 against 29,836 rows on twigs in eye 6001).
  - `r02_delivered.py 6001`: columns, description keys, grid and order of a delivered
    network; `avascular_zone_outline_mm` has 59 points (the declared outline, not the chain).
  - `r03_ring.py`, `r06_ring_strays.py`: the pieces with the role of the ring in the nine
    delivered networks. One closed chain in six eyes; in eyes 6006 and 6007 (declared outline
    0.245 and 0.236 mm in the mean) 28 and 19 grown capillaries carry the role of the ring,
    up to 80 and 85 um outside the outline. Chain nodes up to 3.93 / 4.11 / 3.95 um from the
    declared outline (test 44 asks 4 um).
  - `r04_validate.py 6001`: `interchange.load` and `validate` of the base refuse the
    delivered files at the description. Turned into the tables of the format by a converter
    without rules, with the twelve roles of 1.3 put in place of the base's in the process:
    ACCEPTED (147,930 nodes, 155,275 pieces; every group of rules kept).
  - `r05_inner_edge.py 0 100`: the rule of 2.4, item 3, on the base's `Layers`: the line of
    2 um lies inside the declared outline somewhere in 89 of 100 eyes (19 of the first 20),
    the line of 32 um inside that of 2 um in 13 (1 of the first 20). Test 5 cannot hold.
  - `r07_sizes.py`: lines and lines of code of the base and of the prototype.
  - `r08_numpy_raises.py`: one small field of the prototype (0.5 mm at (0.6, -0.4)) builds
    the same tables with numpy set to raise as without (6.5 and 4.5 s; the eye read from the
    prototype's cache through a link in `review_builder/cache`, nothing written there).
  The judge's text for section 4 read (`octa/macula/judge/judge_answer.md`, section 11), to
  hold the interface of section 4 against it.
- 22:42 (clock read 22:42:56) `review.md` written, and three more checks run between 22:34
  and this reading:
  - `r09_provenance.py`: what `network.provenance` and `nodes.attrs["metadata"]` hold has a
    tuple (`plexus_parameters["macula_dense_rho"]`), which the description of the format
    may not hold; `nodes.attrs["anat"]`, `Layers.describe()` and `Layers.traits` are what a
    JSON file gives back; the cached state has `seed`; 0.085 / 0.010 is 8.5 and rounds to 8.
  - `r10_demand.py`: the sum of the demands of all sites is the flow of the node table at
    the arterial roots (570.1635 / 553.7087 / 572.6022 in eyes 6001 to 6003; ratio
    1.000000); one to three rows per eye carry less than their children by at most 1.8e-15.
  - `r11_cut_links.py` (one field of 0.5 mm of the prototype, built in memory, nothing
    written): the courses cut in two 6,536 of 33,958 vessels of the superficial bed that
    are not drawn, 5,162 of 30,403 of the intermediate, 2,238 of 28,336 of the deep bed.
  Two sentences of the report did not stand against these counts and were corrected before
  anything was handed on: the pieces with the role of the ring in eyes 6006 and 6007 are 25
  and 20 connected parts (not "49 and 39 parts"; 51 and 39 are their open ends), and the
  courses cut one grown vessel in six (not "a quarter more pieces"). The list of rows of
  7.2 without a measuring function in the base was completed by E7.
- 22:53 (clock read 22:53:16) The report read once more against its evidence, and the
  cited lines of the prototype printed again (`sprout.py` 78 to 79, 106 to 107, 333, 575,
  632; `bedgrow.py` 204, 273, 336, 341 to 342; `field.py` 99, 599; `plan.py` 93): they
  stand as cited. Three more checks, each under 15 s:
  - `r03_ring.py` once more: the chain has 169 nodes by rule in eyes 6006 and 6007 and 196
    to 261 in the six others. Step 9h has 720 bins and four samples per piece of the chain,
    so a chain of fewer than 180 nodes leaves bins without a sample of it.
  - `r12_small_zones.py 0 300`: with the traits that the package gives an eye (the rule of
    2.4, item 3, on the base's `Layers`, eyes not grown) the chain has fewer than 180 nodes
    in 97 of 300 eyes, fewer than 150 in 32 (least 103, median 201, most 327). The same
    script shows that the package's eyes 6001 to 6008 are other eyes than the prototype's
    (other traits of the layers, which 8.1 says and feeds in for the reference test).
  - `r13_ring_distance.py`: test 44 by two readings of the distance: along the direction
    from the fovea the largest is 4.11 um (eye 6002); as the shortest distance to the
    polygon with straight sides 4.07 um (eyes 6001 and 6007). Either way 4 um is passed.
  Looked for notes of the coordinator again at 22:47 and 22:53: none after the two that
  were read (20:53 and 22:04). The specification on disk is unchanged since 21:56 (md5
  700ee0730affff89d3b136c343b90dda), so the review is of the text before the note of 22:04
  was worked in; the finding D4 says what that note asks of the interface of section 4.
  The worktree of the base is as it was (commit 6acab4b, `git status --short` empty);
  nothing was written outside `review_builder`. Disk: 11 GB free.
- 23:00 (clock read 23:00:59) One proposal of the report was held against the code before
  it was handed on: "step 9h is not run in the superficial bed" (finding E1). The doubt:
  the chain of the ring has more pieces in the files than the rule lays nodes (240 against
  211 in eye 6001), and if growth had put pieces of its own into the chain, only 9h could
  have given them the role, and the proposal would break the chain in the reference eyes.
  - `r14_ring_extra_nodes.py`: the extra nodes lie between two laid nodes and have two
    pieces in the whole network: they are the middles that the courses make of pieces
    longer than 12.5 um. Two short pieces (1.98 um in eye 6002, 1.38 um in eye 6003) are
    parts of a laid piece that a crossing cut.
  - `r15_ring_relabel.py`: the prototype run on the field of 3 mm of eyes 6001, 6002, 6003
    and 6006 (one process each, one after the other, 22:57 to 23:00, about 15 s and under
    700 MB each) with a copy of `bedgrow.py` that records what 9h marks. In the three
    reference eyes 9h marks 211 / 261 / 234 pieces in the superficial bed, all fixed
    capillaries of the chain, and gives no grown piece the role. In eye 6006 it marks 196,
    of which 27 are grown capillaries (28 in the file: one is cut by its course). The copy
    stood in `review_builder/checks/tmp_proto` and is deleted; the two lines that were
    added to it are in the head of the check. Nothing in the prototype's folder or its
    cache was written (no file there is newer than this review's first file).
  So the proposal stands, and the report says on what. One sentence of finding E2 was
  made exact with what the same look showed: a node that a crossing made on a fixed vessel
  is a grown node, and in eye 6003 a capillary between beds stands on such a node of the
  ring.
  - `r16_smooth_lines.py 0 100` (23:03): the test that the report proposes in the place of
    test 5 holds on the base: the smooth lines `zone_radius(theta, 0 / 2 / 32)` are nested
    in 720 directions of the eyes of the seeds 0 to 99 (by at least 4.5 um and 67 um), and
    none is NaN.
  - 23:05 (clock read 23:05:15) One guess of the first pass had no entry in the report
    (C3: the places at which the vessel on top and the numbers of a course are drawn). Read
    in the code (`field.py`, line 151; `assemble.py`, `courses`) and entered with its text.
    The wave table, the lines of the work packages C, D, H1, H2, K, I, J and the tests 21,
    22, 28 to 35, 42 to 44, 47, 50, 54, 63 to 65 read once more against what the report
    says of them: it stands.
  Looked for notes of the coordinator once more at 23:00 and 23:05: none new. The specification is
  unchanged (same md5). `review_builder/cache` holds four links (eyes 6001, 6002, 6003,
  6006) and no data. The result is handed back as the structured answer; the report is
  `review_builder/review.md`.
