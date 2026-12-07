"""Part B: the two newer trees of the package (capillary port, truth volume) and the cache."""

from mk import CACHE, E, MP, write

T = MP + "/tests"
entries = [
    E(
        "2001 to 2008",
        2001,
        2008,
        "eye",
        "grown with the capillary beds of the port (fields of 3 mm at the fovea, 4 mm at (0.5, 0), far fields of 2001 and 2002) and measured by the capillary report; pictures of their slabs written; used for development or validation; published as the defaults of the command vnv_capillary_report in the merge tree",
        "the eight eyes of the capillary report of the port (wt/merge_port, not yet on the development branch)",
        [
            (MP + "/src/vivarium_eye_vessels/vnv/capillary_report.py", 131, "DEFAULT_SEEDS = tuple(range(2001, 2009))"),
            (MP + "/src/vivarium_eye_vessels/vnv/capillary_report.py", 3, "vnv_capillary_report                                    # eight eyes, seeds 2001 to 2008"),
            (CACHE + "/capillary_report/eight_eyes_halo_1.5_2026-12-05/made_of.txt", 5, "45 networks of the package: the eyes 2001 to 2008 as 3 mm at the fovea and 4 mm at (0.5, 0) under both rules; the far fields of the eyes 2001 and 2002 under both rules; the thick field of eye 2001."),
            (CACHE + "/capillary_report/eight_eyes_2026-12-04/pictures/eye2001_3_mm_at_the_fovea_every_row_drawn_superficial.png", 0, "eye2001_3_mm_at_the_fovea_every_row_drawn_superficial.png"),
            (CACHE + "/capillary_report/eight_eyes_merged_2026-12-05/networks/eye_2008_4_mm_at_0.5_0_kept_segments_and_stems.json", 0, "eye_2008_4_mm_at_0.5_0_kept_segments_and_stems.json"),
        ],
        "three runs of the report lie in the cache directory (folders eight_eyes_2026-12-04, eight_eyes_merged_2026-12-05, eight_eyes_halo_1.5_2026-12-05). These are package eyes: the fundus trees of the seeds 2001 to 2008 with the capillaries of the port.",
    ),
    E(
        "2001 to 2004; 11, 12",
        11,
        2004,
        "eye",
        "published (examples of command lines in the module text of the capillary report); no source found that says these lines were run",
        "example seeds of vnv_capillary_report",
        [
            (MP + "/src/vivarium_eye_vessels/vnv/capillary_report.py", 4, "vnv_capillary_report --seeds 2001-2004 --no-far-fields --output-dir out/four"),
            (MP + "/src/vivarium_eye_vessels/vnv/capillary_report.py", 5, "vnv_capillary_report --seeds 11,12 --field 0,0,1.2 --no-far-fields   # one small field"),
        ],
    ),
    E(
        "12",
        12,
        12,
        "eye",
        "grown with the defaults of the engine and with the capillaries of the port; held in tests of the merge tree as the fixed example (the capillary eye of a test session); its fields of 6 mm were solved for the report's notes",
        "the capillary eye of the tests of the port (CAPILLARY_EYE_SEED)",
        [
            (T + "/conftest.py", 71, "CAPILLARY_EYE_SEED = 12"),
            (CACHE + "/capillary_report/eight_eyes_merged_2026-12-05/roots_of_6_mm_fields/roots_12_6mm.log", 0, "roots_12_6mm.log"),
        ],
        "the run notes say why 12 and not 11: 'fixture eye is seed 12 (seed 11's ring chain has 173 nodes ...)' (RUNS.md:1893).",
    ),
    E(
        "11, 12, 13",
        11,
        13,
        "eye",
        "grown; held in tests of the merge tree (the wiring of the capillary beds)",
        "grown eyes of tests/test_retina_wiring.py",
        [(T + "/test_retina_wiring.py", 39, "GROWN_SEEDS = (11, 12, 13)"), (T + "/conftest.py", 69, "DEFAULT_EYE_SEED = 11")],
    ),
    E(
        "6001 to 6008",
        6001,
        6008,
        "eye",
        "grown by the prototype generator of capillary beds (round 3, 'combined'); their networks are the reference of the port: held in tests of the merge tree by checksums, read by the capillary report as 'another maker'; looked at and used for development throughout (see the entries of the experiments)",
        "the reference networks of the capillary port: fields of 3 mm at the fovea of 6001 to 6008 and of 6 mm of 6001",
        [
            (T + "/reference/sources.py", 110, "EYES = tuple(range(6001, 6009))"),
            (T + "/reference/sources.py", 111, "REFERENCE_EYES = (6001, 6002, 6003)"),
            (T + "/reference/sources.py", 114, 'FIELD, WIDE_FIELD, WIDE_EYE = "3mm_fovea", "6mm_fovea", 6001'),
            (T + "/reference/checksums.json", 47, '"networks/eye6008_3mm_fovea.json"'),
            (T + "/reference/remake.py", 18, "the generator's own run for the eyes 6001 to 6008 as fields of 3 mm at the fovea"),
            (CACHE + "/capillary_reference/networks/eye6007_3mm_fovea.json", 0, "eye6007_3mm_fovea.json"),
            (CACHE + "/capillary_reference/networks/eye6008_3mm_fovea.json", 0, "eye6008_3mm_fovea.json"),
            (CACHE + "/capillary_report/eight_eyes_2026-12-04/networks/another_maker_eye6007_3mm_fovea.json", 0, "another_maker_eye6007_3mm_fovea.json"),
            (MP + "/src/vivarium_eye_vessels/vnv/capillary_report.py", 824, "`seed_c` and `density_noise` (eyes 6001 to 6008)"),
        ],
        "THE TEST EYES OF 3D-1, 6007 AND 6008, ARE AMONG THE REFERENCE NETWORKS: their networks lie in the cache directory, are held by checksum in tests of the port and were measured by every run of the capillary report (as networks, before and apart from 3D-1). The growth states of 6001 to 6003 are cached as well (cache/eye6001.pkl to eye6003.pkl).",
    ),
    E(
        "6104",
        6104,
        6104,
        "eye",
        "grown by a prototype of the capillary beds and looked at (a fault seen in it set a parameter of the beds); published in the text of the capillary report of the merge tree",
        "an eye in which a fault of the deep bed was seen during design",
        [(MP + "/src/vivarium_eye_vessels/vnv/capillary_report.py", 837, '"after a fault seen in eye 6104)",')],
    ),
    E(
        "31337",
        31337,
        31337,
        "eye",
        "grown as a package eye and given the capillaries of the port for a field of 1.5 mm, once with numpy's AVX-512 code and once without (a measurement of the merge tree's docs/model.md); the command of the reference tests names it as its example",
        "an eye built in two numerical environments (tests/reference/other_environment.py)",
        [
            (T + "/reference/other_environment.py", 13, "python -m reference.other_environment --eye 31337"),
            (MP + "/docs/model.md", 2879, "at (0.6137, -0.4051) of eye 31337, grown and built with numpy's AVX-512 code and without"),
        ],
        "31337 was also grown by a candidate engine of the fundus tournament and by the final review of the package's engine (see the entries of the fundus records).",
    ),
    E(
        "2001",
        2001,
        2001,
        "eye",
        "grown with the capillary worktree and with the merge commit (field of 3 mm at the fovea), the volume maker of 3D-1 and two truth rules run on it; used for development ('a development eye'); numbers only, network deleted afterwards",
        "the contact runs of the options for the second 3D experiment on a package eye",
        [
            ("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/exp2_options/package/contact_a.py", 20, "SEED = 2001"),
            ("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/exp2_options/package/contact_a.json", 3, '"seed": 2001,'),
        ],
    ),
]

write("part_b.json", entries)
