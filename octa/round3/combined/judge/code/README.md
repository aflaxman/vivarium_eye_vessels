# The anatomy judge of round 2: how to run it on a design

A design is a folder with `networks/` (prefixes in the exchange format) and `proto/` (its prototype with
`assemble.make`). Add it to `FOLDERS` in `manifest.py` if it is not `units`, `lobules`, `sprouts` or `fitted`.
Everything goes through one lock (`work/.lock`): one process at a time. Every step can be started again;
what is there is not done again. Do not edit a queue script while a shell runs it.

    D=fitted
    mkdir -p ../build/$D && cp -r <design folder>/proto ../build/$D/proto && ln -sfn $PWD/../build/cache_shared ../build/$D/cache
    ./queue_builds.sh $D        # fields the judge builds with the copy: eye 6001 twice (two hash seeds), 4 mm fields
                                # of the eight eyes, unseen eyes 6101 to 6104, 6 mm of 6101 and 6001   (10 to 20 min)
    ./build.sh $D 6102 6.0 6102_fovea6
    ./queue_reach.sh $D         # 3 mm of eye 6001 with halo 0, 0.3, 0.6 mm (a prototype with a halo parameter), or
    ./queue_reach_margin.sh $D [MODULE.CONSTANT]   # saved with margin 0 and 0.3, and with the constant that holds
                                # the tissue built beyond what is saved at 0 (fitted: field.BUILD_PAD)
    ./queue_odd_field.sh $D     # 3 mm about (0.137, -0.291) of eye 6001 against the 6 mm field
    ./queue_measures.sh $D      # all measurements of all networks (80 s to 4 min per 3 mm network)
    ./run1.sh flow_solve.py $D 6001_fovea3 <prefix of its 3 mm field of eye 6001> ../work/flow/${D}_6001_fovea3.json --eye-cache ../build/cache_shared
    ./queue_rules.sh $D         # same tissue with one centre (6001, 6101, 6102; field proper and with the margin)
    ./queue_same_shifted.sh $D  # same tissue with another centre: 3 mm at the fovea against 4 mm about (0.5, 0), eight eyes
    ./queue_reach_compare.sh $D # the builds with less tissue round them against the default build
    ./run1.sh collect.py units lobules sprouts $D         # work/table.md, work/table.json
    ./run1.sh rules_summary.py units lobules sprouts $D   # work/rules.json: bytes, pieces, reach, cost, unseen eyes
    ./run1.sh build_report.py   # report.md, report.json from the two and from the texts in ../report_parts

Tests of the measures themselves: `./run1.sh selftest_r2.py`, `./run1.sh selftest_flow.py`.

To save disk, the files of built networks whose comparison is recorded were deleted (the builds of eye 6001
at 3 and 6 mm, which equal the delivered ones byte for byte; the 6 mm fields of 6101 and 6102; the builds with
less tissue; the field with an odd centre). Their records of cost and their checksums stay
(`../nets/<design>/*.build.json`); `build.sh` builds a network again when its files are gone, and the
prototypes give the same bytes again.

Files: `netlib.py`, `fovea.py`, `crossings.py`, `flowgraph.py`, `wiring.py`, `synthetic.py` are round 1's
(`design/judging/anatomy_code`; netlib reads a network by its prefix); `r2free.py` is round 1's
`m6_free_zone.py` with the raw rings kept. New in round 2: `r2graph.py`, `r2fields.py`, `r2zone.py`,
`r2deep.py`, `r2wiring.py`, `measure_net.py`, `flow_solve.py`, `same_tissue.py`, `build_one.py`,
`manifest.py`, `collect.py`, `rules_summary.py`, `build_report.py`, `look_crossings.py`, `look_place.py`,
`look_shift.py` (which pieces differ between two networks), `check_dead_against_flow.py`. `after_main.sh`,
`fitted_builds.sh`, `more_rules.sh`, `queue_fixups.sh` are the order in which this run was done.
Definitions are in the docstrings of the modules; `measure_net.py` lists the parts.
