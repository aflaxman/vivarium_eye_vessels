from pathlib import Path

path = Path("places.py")
text = path.read_text()
start = text.index("def ready_refusal() -> str | None:")
end = text.index("def maker_digest() -> dict[str, str]:")
new = '''def ready_refusal() -> str | None:
    """Why ``protocol/READY_FOR_THE_CACHE.md`` does not open the cache, or None.

    An addendum is in force from the moment its digest file stands
    (``addenda_in_force``). The cache may be made only when the coordinator's file names
    exactly the addenda that have digest files, each with its digest, and the digest of
    the protocol, and the maker's table names the same addenda (amendment A12, point 3;
    amendment A20, point 1). So the file holds the SHA-256 of the protocol and of the
    text of every addendum with a digest file; it holds no other SHA-256 but those of
    the maker as it stands (its code, its table, the two together); it names no addendum
    by its number that has no digest file; and the maker's table names exactly the
    addenda with a digest file. A file that says anything else is refused."""
    named = ready_names()
    if named is None:
        return f"{READY} does not exist: the coordinator has not said which addenda hold."
    in_force = addenda_in_force()
    torn = [entry["file"] for entry in in_force if entry["digest_file_agrees"] != "True"]
    if torn:
        return f"the digest file of {torn} does not name the SHA-256 of its text."
    if PROTOCOL_SHA256 not in named["digests"]:
        return f"{READY.name} does not name the protocol by the SHA-256 of its text."
    lacking = [entry["file"] for entry in in_force if entry["sha256"] not in named["digests"]]
    if lacking:
        return (
            f"{READY.name} does not name {lacking} by the SHA-256 of its text, though its "
            "digest file stands beside the protocol."
        )
    numbers = sorted(int(re.sub(r"\\D", "", entry["file"]) or 0) for entry in in_force)
    others = [number for number in named["addenda"] if number not in numbers]
    if others:
        return (
            f"{READY.name} names addendum {others}, which has no digest file beside the "
            "protocol."
        )
    of_addenda = {entry["sha256"] for entry in in_force}
    known = of_addenda | {PROTOCOL_SHA256} | set(maker_digest().values())
    strange = [digest for digest in named["digests"] if digest not in known]
    if strange:
        return (
            f"{READY.name} names the digest {[digest[:12] + '...' for digest in strange]}, "
            "which is the SHA-256 of neither the protocol, nor an addendum with a digest "
            "file, nor the volume maker as it stands."
        )
    not_in_the_table = addenda_the_table_does_not_name()
    if not_in_the_table:
        return f"the table of the volume maker does not name {not_in_the_table}."
    table = json.loads((VOLUMES_CODE / "families.json").read_text())
    by_the_table = {entry.get("sha256") for entry in table.get("addenda_in_force", [])}
    if by_the_table != of_addenda:
        return (
            "the table of the volume maker names an addendum that has no digest file "
            "beside the protocol."
        )
    return None


'''
path.write_text(text[:start] + new + text[end:])

path = Path("gate.py")
text = path.read_text()


def swap(old: str, new: str) -> None:
    global text
    assert text.count(old) == 1, (text.count(old), old[:80])
    text = text.replace(old, new)


swap(
    """1. the protocol, its helper files and its addenda have the digests that are fixed, and
   where ``protocol/READY_FOR_THE_CACHE.md`` stands it names exactly the addenda that
   have a digest file and that the maker's table names (amendment A12, point 3);
""",
    """1. the protocol, its helper files and its addenda have the digests that are fixed, and
   where ``protocol/READY_FOR_THE_CACHE.md`` stands it names exactly the addenda that
   have a digest file and that the maker's table names, each with its digest, and the
   digest of the protocol (amendment A12, point 3; amendment A20, point 1);
""",
)
swap(
    """   A14; the gate runs before the queue's own step on the test eyes). That record holds
   the processes that load PyTorch and no other: the reads of a test eye that it cannot
   hold and that are known are named beside it;
""",
    """   A14; the gate runs before the queue's own step on the test eyes). That record holds
   the processes that load PyTorch and no other: the reads of a test eye that it cannot
   hold and that ``DISCLOSURES.md`` lists as known (its item 12) are named beside it;
""",
)
swap(
    """   and by ``printed_by_the_maker.py``: for each field how many voxels have a noise-free
   cell signal of half of free flow or more and how many of them are class voxels
   (protocol, 2.7), part (c) of C2 on every scan of a tube field in the cache (printed
   and not asked there: amendment A19, point 8), and the numbers that every scan draws
   from stream 0, test eyes left out.
""",
    """   and by ``printed_by_the_maker.py``: for each field how many voxels have a noise-free
   cell signal of half of free flow or more and how many of them are class voxels
   (protocol, 2.7); C1 to C4 for every formed scan of the training eyes 6001 to 6005 and
   for every scan of a tube field in the cache, with the least room of each bound and
   every scan outside a bound, printed and not asked (amendment A20, point 4; A19, point
   8); and the numbers that all 222 scans draw from stream 0, for which no file of an
   eye is opened (``--few``: without the rows of the test eyes).
""",
)
swap(
    """# Reads of a test eye that the record of processes cannot hold, because their processes
# loaded no PyTorch: found by the reader of the code in logs and scripts (its finding 8).
# All three are of before amendment A14 (04:07 UTC on 5 December 2026) and none is a score
# of a method. Each names where it shows: a file and the lines of it that name the eye.
""",
    """# Reads of a test eye that the record of processes cannot hold, because their processes
# loaded no PyTorch: found by the reader of the code in logs and scripts (its finding 8)
# and listed as known in ``DISCLOSURES.md``, item 12. All three are of before amendment
# A14 (04:07 UTC on 5 December 2026) and none is a score of a method. Each names where
# it shows: a file and the lines of it that name the eye.
""",
)
swap(
    """        "known_reads_that_the_record_cannot_hold": known_reads_outside_the_record(),
""",
    """        "known_reads_that_the_record_cannot_hold": known_reads_outside_the_record(),
        "they_are_listed_in": "DISCLOSURES.md, item 12",
""",
)
swap(
    """    \"\"\"What ``printed_by_the_maker.py`` prints with the instrument's Python: the count of
    voxels with a noise-free cell signal of half of free flow or more for each field of
    the cache (protocol, 2.7), part (c) of C2 on every scan of a tube field in the cache
    (amendment A19, point 8) and the numbers that every scan draws; no test eye.\"\"\"
""",
    """    \"\"\"What ``printed_by_the_maker.py`` prints with the instrument's Python: the count of
    voxels with a noise-free cell signal of half of free flow or more for each field of
    the cache (protocol, 2.7), C1 to C4 for every formed scan of the training eyes and
    of the tube fields in the cache (printed and not asked: amendment A20, point 4) and
    the numbers that the scans draw. No file of a test eye is opened.\"\"\"
""",
)
path.write_text(text)
