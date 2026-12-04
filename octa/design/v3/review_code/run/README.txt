Scripts of the review of version 3 of the capillary specification against the prototype's code (3 December 2026).
Every script is run through env.sh (the pinned engine, the interchange kit and the prototype on the path; one thread; nice 15):

    . run/env.sh; cd work; $PY ../run/<script> <arguments>

The built fields and the cache of grown eyes were deleted after the checks (disk). To run a check again:
    run/ref_two.sh                      the 3 mm field of eye 6001 in two fresh processes -> work/ref/p1_*, p2_* (the reference of
                                        c01, c05, c09; the cache of grown eyes is made in work/cache)
    run/make_variants.py PROTO work/variants      the three variants of sprout.py and bedgrow.py (C5, C8, C33)
    run/c01_parameters_unread.py        C1 to C4          run/c05_variant.py NAME        C5, C8, C33
    run/c06_courses_and_ring.py SEEDS   C6, C7            run/c09_fields.sh              C9, C10, C16
    run/c27_outlines.py SEEDS           C27               run/c31_pathway_names.py SEEDS C31
    run/c32_crossings_left.py SEEDS     C32               run/k06_reference_test.py SEED NETWORKS   K6
    run/k01_reference_files.py, k05_ring_role.py NETWORKS EYES    read the delivered files only
    run/k02_port_map.py PROTO PORT_MAP, run/k03_params.py PROTO
Outputs: ../out. Nothing here writes outside review_code; the prototype, the judges' folders and the base are only read.
