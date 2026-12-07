from pathlib import Path

path = Path("DEPARTURES.md")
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


swap(
    """UTC and passes now (`test_answers_to_the_reader.py`; on the code of before 14 of its 18 tests
fail, `../followup/mend/logs/new_harness_tests_on_the_code_of_before.log`; 3 pass, which are
of the new file `printed_by_the_maker.py` alone, and 1 is skipped in a copy, because it reads
the maker's number files). No queue was started, no cache was made, no test eye was read and
no score was printed.
""",
    """UTC and passes now (`test_answers_to_the_reader.py`; as it stood at 08:01 UTC, 14 of its 18
tests failed on the code of before, `../followup/mend/logs/new_harness_tests_on_the_code_of_before.log`;
3 passed, which are of the new file `printed_by_the_maker.py` alone, and 1 was skipped in a
copy, because it reads the maker's number files; the file has 20 tests since amendment A20 was
brought in). No queue was started, no cache was made, no test eye was read and no score was
printed.

Amendment A20 of the coordinator (07:51 UTC) decides the points that the reader left open. It
came while this pass ran and was read at 08:18 UTC; points 46, 49 and 50 below say what holds
after it, and the end of this part says what was run before and after.
""",
)
between(
    "46. **The coordinator's file is read, not only looked for**",
    "47. **A check that reads no pair of samples does not pass the gate**",
    """46. **The coordinator's file is read, not only looked for** (finding 4; amendment A12, point 3;
    amendment A20, point 1). As it stood, the cache maker and the gate asked only that
    `READY_FOR_THE_CACHE.md` exists. A20 decides: an addendum is in force from the moment its
    digest file stands (point 41, as built), and the cache may be made only when the
    coordinator's file names exactly the addenda that have digest files, each with its digest,
    and the digest of the protocol. Built in `places.ready_refusal`: the file holds the SHA-256
    of the protocol and of the text of every addendum with a digest file; it holds no other
    SHA-256 but those of the maker as it stands (its code, its table, the two together); it
    names no addendum by its number that has no digest file; and the maker's table names
    exactly the addenda with a digest file. `make_cache.py` refuses the whole cache otherwise,
    the gate's step 1 fails where the file stands and says anything else (step 3 of the whole
    gate too), `gate.json` holds the SHA-256 of the file, and the queue does not start where
    the file is refused or is not the one the gate saw. Readings (the builder's): "of the
    maker's table" is read as "the addenda that the maker's table names"; a digest of the
    maker as it stands may stand in the file beside them, and any other digest is refused,
    that of a gate's file too; an addendum is named by its digest, and its name alone is not
    enough. A20 gives this build to the stage that brings addendum 2 in, "with a planted
    case": it stands here already, and the planted cases are the tests
    `test_the_ready_file_names_exactly_the_addenda_in_force` (eight files that must be
    refused and two that must not), `test_the_ready_file_is_held_against_the_makers_table`,
    `test_the_gate_and_the_cache_maker_read_what_the_ready_file_names`; and `test_harness.py`,
    `test_the_start_of_the_queue_holds_what_stands_against_what_the_gate_saw`.
""",
)
swap(
    """    quotes it). For each the step says whether the lines that show it still name a test eye;
    of a line it takes nothing else. They are listed and are no fault of the step. Whether
    amendment A14's "a read other than the two above ... is a fault" reaches back to them, and
    the item of `../DISCLOSURES.md` that names them, are the coordinator's. Test:
    `test_the_gate_names_the_reads_of_a_test_eye_that_its_record_cannot_hold`.
""",
    """    quotes it). For each the step says whether the lines that show it still name a test eye;
    of a line it takes nothing else. They are listed and are no fault of the step: they are
    the reads that `../DISCLOSURES.md` lists as known in its item 12 (amendment A20, points 3
    and 6), and the step names that item. Test:
    `test_the_gate_names_the_reads_of_a_test_eye_that_its_record_cannot_hold`.
""",
)
between(
    "50. **What the gate prints from the maker** (findings 2, 3 and 10).",
    "Not built here, and why:",
    """50. **What the gate prints from the maker** (findings 2, 3 and 10; amendment A20, points 2
    and 4). New file `printed_by_the_maker.py` (instrument's Python; it refuses the test eyes
    by their number and runs under the guard of the role `train`), called by step 9; the step
    fails only where it could not be printed. (a) The count that 2.7 has the gate print and
    that was listed as not done: for each field with a truth file in the cache, how many
    voxels have a noise-free cell signal of half of free flow or more, and how many of them
    are class voxels. It is the count of the protocol's 3.3 by the same rule (the largest
    signal of a cell that overlaps the voxel's depths and is read in one of the two volumes);
    for eyes 6001 and 6006 it gives the numbers of that count (192,225 and 118,849; 175,590
    and 103,425), and a test holds eye 6006 to it. The test eyes are not counted: the gate
    opens none. (b) C1 to C4 by the maker's own checks, as its `run_checks.py` writes them
    (no L of a threshold), for every formed scan of the training eyes 6001 to 6005 and for
    every scan of a tube field that the cache holds; beside them the least room of each bound
    over these scans, with the scan that has it, and every scan that lies outside a bound.
    They are printed and not asked: the gate's verdict stays that of the scans of eye 6006
    and of the two scans with r = 0 (A20, point 4; A19, point 8). A20 asks for one scan of
    every tube field; every cached scan of a tube field is printed, because the one that the
    reader found outside part (c) of C2 is scan 1 of field 7001 and a first scan would not
    show it (0.8975 of the chain's mean in the outer zone; field 7006, scan 2, 0.9001;
    `../volumes/DEPARTURES.md`, point 34). On the whole cache that is 90 scans of the eyes
    and 36 of the tube fields, about 20 minutes. (c) The numbers that a scan draws from stream
    0 and uses (W, G, m, c, D, f, the composition, r, p), with the ten longest grains beside
    their fades. No file of an eye is opened for it. A20, point 4, has the gate print them
    for all 222 scans: it does so on the whole cache, and on a cache of a few volumes it
    leaves the 24 rows of the test eyes out, so that nothing of a test eye was drawn in this
    pass. No threshold marks a scan: the reader proposes "G above 38 um and a fade under
    30 um", and neither number is the protocol's. Tests: `test_strong_signal_on_planted_voxels`,
    `test_the_count_of_eye_6006_is_the_count_of_the_protocols_section_3_3`,
    `test_the_numbers_of_the_scans_without_the_test_eyes`,
    `test_the_numbers_of_all_222_scans_open_no_file_of_an_eye` (the draw itself made up),
    `test_the_least_room_of_each_bound_and_the_scans_outside_one`,
    `test_the_checks_are_printed_for_the_training_scans_and_asked_of_the_gates_only`.

""",
)
swap(
    """- The tests under pytest, 08:16 UTC: 102 passed in 20 s (the 84 of the second pass and the 18 of
  `test_answers_to_the_reader.py`). The self-test passes.
- `gate.py --few`, 08:09 to 08:16 UTC (422 s; `../gate/gate_few.json`; the file of 06:46 UTC is
  kept as `../followup/mend/gate_few_of_0646_before_the_mend.json`): it passes its 15 steps.
""",
    """- The tests under pytest, 08:16 UTC: 102 passed in 20 s (the 84 of the second pass and the 18 of
  `test_answers_to_the_reader.py` as it then was). The self-test passes.
- `gate.py --few`, 08:09 to 08:16 UTC, before amendment A20 was brought in (422 s; that file
  is kept as `../followup/mend/gate_few_of_0816_before_amendment_A20.json`, the one of 06:46
  UTC as `../followup/mend/gate_few_of_0646_before_the_mend.json`): it passes its 15 steps.
""",
)
swap(
    """  `printed_by_the_maker.py`: the count of 2.7 for eight fields (eyes 6001 to 6006: 192,225,""",
    """  `printed_by_the_maker.py` as it then was: the count of 2.7 for eight fields (eyes 6001 to 6006: 192,225,""",
)
path.write_text(text)

path = Path("README.md")
text = path.read_text()
between(
    "| `printed_by_the_maker.py` | ",
    "| `run_queue.py`, `start_queue.sh` | ",
    "| `printed_by_the_maker.py` | what the gate prints from the volume maker beside its checks, with no rule reading it: for each field the voxels with a noise-free cell signal of half of free flow or more and how many of them are class voxels (protocol, 2.7); C1 to C4 for every formed scan of the training eyes and every scan of a tube field in the cache, with the least room of each bound and every scan outside one (printed and not asked: amendment A20, point 4); the numbers that the 222 scans draw (on a cache of a few volumes without the rows of the test eyes). It opens no file of a test eye. Instrument's Python |\n",
)
swap(
    """The whole cache is made only where `../protocol/READY_FOR_THE_CACHE.md` stands and names, each
by the SHA-256 of its text, exactly the addenda that have a digest file beside the protocol and
that the maker's table names (`places.ready_refusal`; amendment A12, point 3). The gate and the
start of the queue ask the same.
""",
    """The whole cache is made only where `../protocol/READY_FOR_THE_CACHE.md` stands and names, each
by the SHA-256 of its text, the protocol and exactly the addenda that have a digest file beside
the protocol and that the maker's table names; the file may hold the digests of the maker as it
stands, and no other digest (`places.ready_refusal`; amendments A12, point 3, and A20, point
1). The gate and the start of the queue ask the same.
""",
)
swap(
    """`test_answers_to_the_reader.py` (18 tests) holds what was mended: no cut by hand and no late
budget; the coordinator's file against the addenda in force and the maker's table; a formed
family whose check reads no pair of samples; the tests with PyTorch as step 2b of the gate; the
reads of a test eye that the record of processes cannot hold; and what the gate prints from
the maker (`printed_by_the_maker.py`). The gate has 15 steps since. What was run after these
changes stands at the end of `DEPARTURES.md`, part N.
""",
    """`test_answers_to_the_reader.py` (20 tests) holds what was mended: no cut by hand and no late
budget; the coordinator's file against the protocol, the addenda in force and the maker's
table; a formed family whose check reads no pair of samples; the tests with PyTorch as step 2b
of the gate; the reads of a test eye that the record of processes cannot hold; and what the
gate prints from the maker (`printed_by_the_maker.py`: the count of 2.7, the checks of the
training scans with their least room, the drawn numbers). The gate has 15 steps since. What
was run after these changes stands at the end of `DEPARTURES.md`, part N.
""",
)
path.write_text(text)
