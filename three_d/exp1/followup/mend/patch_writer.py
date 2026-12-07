from pathlib import Path

E = Path(__file__).resolve().parents[2]
path = E / "followup" / "mend" / "write_mend.py"
text = path.read_text()


def between(first: str, last: str, new: str) -> None:
    global text
    start, end = text.index(first), text.index(last)
    assert 0 <= start < end, (first[:40], last[:40])
    text = text[:start] + new + text[end:]


def swap(old: str, new: str) -> None:
    global text
    assert text.count(old) == 1, (text.count(old), old[:80])
    text = text.replace(old, new)


between(
    "for_the_coordinator = [",
    "result = {",
    '''for_the_coordinator = [
    {
        "point": 1,
        "of_finding": 2,
        "what": "C2 (c) on a drawn scan of a tube field.",
        "reading_a": "The letter of B.6: 'A family whose drawn scan fails a check is a fault of the range': tube field 7001, scan 1 (0.8975 against 0.90), would be a fault of a range, to be mended by an addendum before the gate.",
        "reading_b": "Amendments A19, point 8, and A20, point 4: the checks are asked of the scans that the gate reads and printed, not asked, for the training scans; in a tube field the flat lower border of the outer zone lies 1.1 um into the last sample.",
        "state": "The coordinator has chosen b. Addendum 2 has to say it, with 0.8975 (tube field 7001, scan 1, seed 700101) and 0.9001 (tube field 7006, scan 2, seed 700602). Built: the gate prints C1 to C4 for every formed training scan of the eyes and every tube-field scan of the cache, with the least room of each bound and every scan outside one. Nothing was drawn again.",
    },
    {
        "point": 2,
        "of_finding": 1,
        "what": "The budget, as built to A19, point 5.",
        "reading_a": "The hours of budget.txt run from the queue's first start (built). 'Refused' means that the queue stops before the next job and says why, until the file is as it was (built).",
        "reading_b": "The hours run from the job before which the file was first seen (as it was). 'Refused' means that the late file is passed over and the queue goes on.",
        "state": "Built as a. One sentence of addendum 2: no cut by hand, the budget stands at the first start or not at all.",
    },
    {
        "point": 3,
        "of_finding": 3,
        "what": "The numbers that the scans of the test eyes draw, and an erratum.",
        "reading_a": "Drawing the numbers of a scan opens no eye and is no read: the rows of eyes 6007 and 6008 may be printed before step 9.",
        "reading_b": "Amendment A14 keeps every trial, self-test, timing and check off the test eyes in any family: nothing of their scans is printed before step 9.",
        "state": "Amendment A20, point 4, chooses a: the gate prints the drawn numbers of all 222 scans. Built so that the gate on the whole cache does it; on a cache of a few volumes the 24 rows of the test eyes are left out, and nothing of a test eye was drawn in this pass. Erratum of B.6's 'the room at the long end of G is 0.01 to 0.03' for addendum 2: at G 40, D 15, W 9 um, m 0.3 eye 6005, scan 5, reads 0.9482 (the reader: 0.9365 to 0.9482 on ten scans of five eyes). No threshold marks a scan in the gate's print: the reader's 38 um and 30 um are in no text.",
    },
    {
        "point": 4,
        "of_finding": 4,
        "what": "The coordinator's file, as built to A20, point 1.",
        "reading_a": "'Exactly those of the digest files and of the maker's table' means the addenda that the maker's table names (built). A digest of the maker as it stands (its code, its table, the two together) may stand in the file; any other SHA-256 in it is refused, that of a gate's file too (built).",
        "reading_b": "The SHA-256 of the maker's table itself has to stand in the file. Or: digests that stand in no line with an addendum are not judged.",
        "state": "Built as a, by this pass and not by the stage that brings addendum 2 in, to which A20 gives it: that stage finds it there with its planted cases. The coordinator's file has to hold the SHA-256 of the protocol and of the text of each addendum with a digest file, and no digest of anything else but the maker.",
    },
    {
        "point": 5,
        "of_finding": 5,
        "what": "C4, 'the same value to within 2 %', and the chain's zone noise at the pit.",
        "reading_a": "2 % of the voxel's own value (built; B.6 confirms the builder's reading in general). The chain's zone noise is compose.static_noise on the zone as a slab (built).",
        "reading_b": "2 % of the larger of the two, as rule 5 of 4.4 has the same rule. At an A-scan without inner zone the outer zone's value without the inner zone's.",
        "state": "Kept as built. Eye 6006, scan 0, fixed: 78,445 against 79,181 voxels marked, Dice on the tail label 0.1519 against 0.1533 (limit 0.5). No verdict moves. One sentence of addendum 2.",
    },
    {
        "point": 6,
        "of_finding": 8,
        "what": "Three reads of a test eye before amendment A14.",
        "reading_a": "-",
        "reading_b": "-",
        "state": "Settled by A20, point 6: DISCLOSURES.md has them as item 12, and the gate's step 6b names them and that item. Left for addendum 2: the erratum of A.17's sentence 'No volume of these eyes existed'.",
    },
    {
        "point": 7,
        "of_finding": 9,
        "what": "A least number of voxels for C4.",
        "reading_a": "E.2: checks.least_voxels is 'for C1, for C3 (ii) and for C4'.",
        "reading_b": "C4 as built and as B.6 confirms it asks no count; a scan without tails reads a Dice of 0 and passes.",
        "state": "As built (b). One sentence of addendum 2.",
    },
    {
        "point": 8,
        "of_finding": 10,
        "what": "The count of 2.7 'for each field'.",
        "reading_a": "For each of the 14 fields, the test eyes among them.",
        "reading_b": "For each field that the gate may open: the test eyes' counts stand in the protocol's 3.3, made before any training, and the gate opens no test eye (A14).",
        "state": "Built as b (A20, point 2: built, not dropped).",
    },
    {
        "point": 9,
        "of_finding": 12,
        "what": "The old share of A.9.",
        "reading_a": "Printed for the L marks only.",
        "reading_b": "Printed for the marks of each score, L and U (built by the harness's second pass).",
        "state": "One sentence of addendum 2. No reading changes.",
    },
    {
        "point": 10,
        "of_finding": 13,
        "what": "A check that reads no pair of samples.",
        "reading_a": "B.6: it passes (C1 'in every pair of samples with 500 such voxels or more').",
        "reading_b": "The gate asks that C1 and C2 (a), (b) read at least one pair in every scan of its eye in the three formed families.",
        "state": "Built as b in the gate, which A20, point 3, takes; the checks themselves are as B.6 has them. One sentence of addendum 2. No verdict changes today (12 to 14 pairs for C1, 18 and 13 for C2 on eye 6006).",
    },
    {
        "point": 11,
        "of_finding": None,
        "what": "One scan of every tube field, or every scan (A20, point 4).",
        "reading_a": "A20 asks C1 to C4 for one scan of every tube field.",
        "reading_b": "Every cached scan of every tube field is printed (built): the scan that the reader found outside part (c) of C2 is scan 1 of field 7001, and a first scan would not show it.",
        "state": "Built as b: on the whole cache 90 scans of the eyes and 36 of the tube fields, about 20 minutes of the gate (11 to 13 s a scan on the few volumes at a load of 3). The coordinator may ask for one scan only.",
    },
    {
        "point": 12,
        "of_finding": None,
        "what": "What follows if the stack as built passes one check in one scan of eye 6006 (the reader's last point for addendum 2).",
        "reading_a": "The gate does not pass (as built: 'as built fails' is asked in every scan).",
        "reading_b": "A sentence of addendum 2 that says what then follows.",
        "state": "Not changed here.",
    },
    {
        "point": 13,
        "of_finding": None,
        "what": "Amendment A17, point 1: C2 (c) at the corner r = 0.9, p = 1.75 on eyes 6002 to 6005.",
        "reading_a": "-",
        "reading_b": "-",
        "state": "Read by the reader of the code (followup/reader.json; fixed numbers otherwise, scan 0, instrument seeds 600200 to 600500, generators [e, 0, 1, stream]); not made again by me. Outer zone, mean over the chain's: eye 6002 0.9631, eye 6003 0.9328, eye 6004 0.9517, eye 6005 0.9645; inner zone 1.0261, 1.0302, 1.0275, 1.0263. All inside the 10 %.",
    },
    {
        "point": 14,
        "of_finding": None,
        "what": "What waits for addendum 2 and was not built here.",
        "reading_a": "-",
        "reading_b": "-",
        "state": "The corrected rate e, K2 without the largest vessel, equal answers as one step, the reading with its digest before step 9, the two scorers held against each other before step 9, the 2D references taught at every pixel, the rate e sample by sample (amendments A16, A18, A19); the sentences of addendum 2 that A20 names. gate.py changed in this pass (15 steps now, and step 9 makes scans): whoever gates reads harness/DEPARTURES.md, part N, first.",
    },
    {
        "point": 15,
        "of_finding": None,
        "what": "Amendment A20 came at 07:51 UTC, six minutes after this pass began, and was read at 08:18 UTC.",
        "reading_a": "-",
        "reading_b": "-",
        "state": "Until then the READY check judged only digests in a line with an addendum and did not ask for the protocol's digest, the gate printed part (c) of C2 for tube fields only, and the test eyes' rows were held back for the coordinator's word. All three were brought to A20 after 08:18 UTC, the tests and the gate on the few volumes were run again, and the files of the first run are kept under followup/mend.",
    },
]

''',
)
between(
    '''        "the_gate_on_the_few_volumes": {''',
    '''        "the_queues_dry_run": {''',
    '''        "the_gate_on_the_few_volumes": {
            "file": str(EXP / "gate" / "gate_few.json"),
            "written": gate_few.get("written"),
            "passes": gate_few.get("passes"),
            "seconds": gate_few.get("seconds"),
            "steps": gate_steps,
            "step_8_scans_of_eye_6006": step_8.get("scans_of_eye_6006"),
            "step_6b_reads_of_a_test_eye_in_the_record": len(step_6b.get("reads_of_a_test_eye", [])),
            "step_6b_faults": step_6b.get("faults"),
            "step_9_training_scans_printed": (step_9.get("by_the_maker") or {})
            .get("C1_to_C4_of_the_training_scans_printed_and_not_asked", {})
            .get("scans"),
            "step_9_scans_outside_a_bound": (step_9.get("by_the_maker") or {})
            .get("C1_to_C4_of_the_training_scans_printed_and_not_asked", {})
            .get("scans_outside_a_bound"),
            "step_9_least_room_of_each_bound": (step_9.get("by_the_maker") or {})
            .get("C1_to_C4_of_the_training_scans_printed_and_not_asked", {})
            .get("least_room_of_each_bound"),
            "step_9_rows_of_drawn_numbers": (step_9.get("by_the_maker") or {})
            .get("numbers_drawn_from_stream_0", {})
            .get("scans"),
            "last_lines": last_lines(LOGS / "gate_few_again.log", 3),
            "the_run_before_amendment_A20_was_brought_in": {
                "file": str(HERE / "gate_few_of_0816_before_amendment_A20.json"),
                "written": gate_before_a20.get("written"),
                "passes": gate_before_a20.get("passes"),
                "seconds": gate_before_a20.get("seconds"),
                "steps": len(gate_before_a20.get("steps", {})),
            },
            "the_file_of_the_harnesss_second_pass": str(HERE / "gate_few_of_0646_before_the_mend.json"),
        },
''',
)
swap(
    '''        "the_harnesss_tests_under_pytest": "08:16:13 to 08:16:34 UTC, after the last change of a file of the harness (08:10:58 UTC): "
        + last_lines(LOGS / "tests_harness.log"),''',
    '''        "the_harnesss_tests_under_pytest": "08:16 UTC, before amendment A20 was brought in: "
        + last_lines(LOGS / "tests_harness.log")
        + ". After it, with the files of the harness as they stand: "
        + last_lines(LOGS / "tests_harness_last.log", 3),''',
)
swap(
    '''            **{k: step_2b.get(k) for k in ("passes", "passed", "failed", "skipped", "last_line", "seconds")},''',
    '''            **{k: step_2b.get(k) for k in ("passes", "passed", "failed", "skipped", "last_line", "seconds")},
            "in_the_run_before_amendment_A20": "12 passed, 0 failed, 0 skipped (55.6 s)",''',
)
swap(
    '''    "in_three_sentences": "All 13 findings of the reader are real and were made again; none breaks a reading. Nine are mended in the harness or guarded by new tests in the maker, each with a test that fails on the code of before and passes now; four stand as built with a line in DEPARTURES.md, because their mend is a sentence of the protocol. The maker's code and table and the four scoring files are byte for byte what they were, so the maker's digest did not move.",''',
    '''    "in_three_sentences": "All 13 findings of the reader are real and were made again; none breaks a reading. Nine are mended in the harness or guarded by new tests in the maker, each with a test that fails on the code of before and passes now; four stand as built with a line in DEPARTURES.md, because their mend is a sentence of the protocol. The maker's code and table and the four scoring files are byte for byte what they were, so the maker's digest did not move; amendment A20 of the coordinator, which came while this pass ran, is brought into the harness as far as it speaks of the gate, the cache maker and the queue.",''',
)
swap(
    '''    "readme_and_departures": "volumes/DEPARTURES.md, part K (points 27 to 34), and volumes/README.md, section 8; harness/DEPARTURES.md, part N (points 45 to 50, with the sentence on the four scoring files), and harness/README.md (files, how to run, tests). The files as they stood are in followup/mend/before.",''',
    '''    "readme_and_departures": "volumes/DEPARTURES.md, part K (points 27 to 34, and what was run), and volumes/README.md, section 8; harness/DEPARTURES.md, part N (points 45 to 50, the sentence on the four scoring files, what was run before and after amendment A20), and harness/README.md (files, how to run, tests). The four files as they stood at 08:05 UTC are in followup/mend/before.",
    "amendment_A20": {
        "came": "07:51 UTC, while this pass ran; read at 08:18 UTC",
        "point_1_the_coordinators_file": "built (finding 4), with the protocol's digest asked and no digest allowed but the protocol's, the addenda's and the maker's",
        "point_2_the_count_of_2_7": "built (finding 10)",
        "point_3_the_gate": "the tests with PyTorch as step 2b, one pair or more for C1 and C2 (a), (b), and step 6b with DISCLOSURES.md item 12: built (findings 11, 13, 8)",
        "point_4_printed_and_not_asked": "C1 to C4 for every formed scan of eyes 6001 to 6005 and every cached scan of a tube field, the least room of each bound, every scan outside one, and the drawn numbers of all 222 scans on the whole cache: built in harness/printed_by_the_maker.py and run on the few volumes (7 scans). Not built: nothing of the report. The two sentences of addendum 2 are the fixer's.",
        "point_5_the_makers_table": "both tests built (findings 6 and 7), before the table next changes",
        "point_6_disclosures": "item 12 stands (the coordinator's); the erratum of A.17 is addendum 2's",
    },''',
)
swap(
    '''        "The whole cache and the whole gate: there is none, and READY_FOR_THE_CACHE.md does not exist. gate.py without --few was not run; its step 3 and the READY check were run on made-up files only.",''',
    '''        "The whole cache and the whole gate: there is none, and READY_FOR_THE_CACHE.md does not exist. gate.py without --few was not run; its step 3 and the READY check were run on made-up files only. The gate's print of the checks was run on 7 scans of the few volumes, not on the 126 of the whole cache, and the rows of the test eyes' drawn numbers were never made.",''',
)
path.write_text(text)
print("patched")
