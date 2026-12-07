"""Write ``harness/reading.sha256``, the file that fixes the reading of experiment 3D-1.

    write_the_digest_file.py            # builds the text and holds it; writes nothing
    write_the_digest_file.py --write    # the same, and then writes the file, once

The form is the one that ``places.reading_names`` of the harness reads (harness README,
section 9): a line that begins with ``#`` is a comment; every other line is the SHA-256 of
one file, two spaces and its path below ``three_d/exp1``, as ``sha256sum`` prints it when
it is run there, or ``making 1: <path>`` or ``making 2: <path>`` for the two files that
are run. Named, each once and in this order: every file of the first making
(``reading/a``), every file of the second making (``reading/b``), the frozen helper that
both call (``protocol/power_of_the_rule.py``; COORDINATOR.md, A26, point 15) and every file
of the made-up records (``reading/records``).

Before anything is written the text is held here against what ``places.reading_refusal``
asks, by code of this file's own: the form of every line, two makings that are two files
with two digests, each named with its SHA-256, at least one file more, every path below
``three_d/exp1`` and every file standing with the SHA-256 that the text names. A file of
the three folders that is none of those expected (a folder left by a test, bytecode) stops
the writing. The file is never written over: where it stands already, nothing is done. It
appears whole or not at all (it is written beside this file and then given its name in
the harness in one step).
"""

from __future__ import annotations

import datetime
import os
import re
import sys
from pathlib import Path

import tools

TARGET = tools.EXPERIMENT / "harness" / "reading.sha256"
WRITTEN_HERE = tools.FIX / "reading.sha256.as_written"
HELPER = "protocol/power_of_the_rule.py"
MAKINGS = {1: "reading/a/read.py", 2: "reading/b/read.py"}
BESIDE_A_MAKING = {
    "reading/a": {
        "read.py",
        "test_read.py",
        "conftest.py",
        "try_the_cases.py",
        "SILENCES.md",
    },
    "reading/b": {"read.py", "test_read.py", "SILENCES.md"},
}
OF_THE_RECORDS = {
    "CHANGED_BY_A26.md",
    "FORMAT.md",
    "SILENCES.md",
    "cases.json",
    "conftest.py",
    "digests_of_the_cases.json",
    "make_records.py",
    "test_records.py",
    "write_cases.py",
}
FILE = re.compile(r"([0-9a-fA-F]{64})  (\S(?:.*\S)?)")
MAKING = re.compile(r"making ([12]): (\S(?:.*\S)?)")


def files_of(folder: str) -> dict[str, str]:
    """Every file of a folder below three_d/exp1, by its path below three_d/exp1."""
    held = tools.digests(tools.EXPERIMENT / folder)
    return {f"{folder}/{below}": digest for below, digest in held.items()}


def not_expected() -> list[str]:
    """Files of the three folders that are none of those a making or the records hold."""
    cases = set(tools.cases(tools.READING / "records"))
    found = []
    for folder, beside in BESIDE_A_MAKING.items():
        for path in files_of(folder):
            below = path[len(folder) + 1 :]
            kept_output = below.startswith("out/") and below[4:-5] in cases
            if below not in beside and not (kept_output and below.endswith(".json")):
                found.append(path)
        found += [
            f"{folder}/{name} (missing)"
            for name in beside
            if f"{folder}/{name}" not in files_of(folder)
        ]
    answers = {f"answers/{case}.json" for case in cases} | {
        "answers/WORKED.md",
        "answers/work.py",
    }
    held = {path[len("reading/records/") :] for path in files_of("reading/records")}
    found += [f"reading/records/{below}" for below in sorted(held - OF_THE_RECORDS - answers)]
    found += [
        f"reading/records/{below} (missing)"
        for below in sorted((OF_THE_RECORDS | answers) - held)
    ]
    return found


def text_of_the_file(now: str) -> str:
    parts = [
        (
            "The first making (reading/a): the file that is run, its tests, its list of silences "
            "and the outputs that its maker kept of its own tries.",
            files_of("reading/a"),
        ),
        (
            "The second making (reading/b): the file that is run, its tests, its list of silences "
            "and the outputs that its maker kept of its own tries.",
            files_of("reading/b"),
        ),
        (
            "The helper that both makings call, frozen with the protocol (COORDINATOR.md, A26, "
            "point 15).",
            {HELPER: tools.sha256_of(tools.EXPERIMENT / HELPER)},
        ),
        (
            "The made-up records (reading/records): the generator, the cases, the answers by "
            "construction, the format, the lists of silences and of changes, and the tests.",
            files_of("reading/records"),
        ),
    ]
    count = sum(len(files) for _, files in parts)
    lines = [
        "# harness/reading.sha256",
        "# The reading of the scores of experiment 3D-1, stage S, is fixed by this file",
        "# (protocol, addendum 2, section 4, point 3; COORDINATOR.md, A22, point 2).",
        f"# Written {now} (UTC; the clock was read in the step that wrote this file).",
        "# A line that is no comment is the SHA-256 of one file, two spaces and its path below",
        "# three_d/exp1, as sha256sum prints it when it is run there, or names the file that is",
        f"# run as a making. {count} files are named, each once.",
        "# Neither making and no record is changed from now on. What the digests cover, how a",
        "# making is called and how the two are held against each other: reading/README.md.",
        "",
        f"making 1: {MAKINGS[1]}",
        f"making 2: {MAKINGS[2]}",
    ]
    for heading, files in parts:
        lines += ["", f"# {heading}"]
        lines += [f"{digest}  {path}" for path, digest in files.items()]
    return "\n".join(lines) + "\n"


def refusal(text: str) -> str | None:
    """Why the harness would not take this text, or None; after ``places.reading_names``
    and ``places.reading_refusal``, read in the harness's code and written again here."""
    files: dict[str, str] = {}
    makings: dict[int, str] = {}
    for number, line in enumerate(text.splitlines(), 1):
        line = line.rstrip()
        if not line or line.startswith("#"):
            continue
        of_file, of_making = FILE.fullmatch(line), MAKING.fullmatch(line)
        if of_file:
            if of_file.group(2) in files:
                return f"line {number} names {of_file.group(2)} a second time"
            files[of_file.group(2)] = of_file.group(1).lower()
        elif of_making:
            if int(of_making.group(1)) in makings:
                return f"line {number} names making {of_making.group(1)} a second time"
            makings[int(of_making.group(1))] = of_making.group(2)
        else:
            return f"line {number} is of no form"
    for number in (1, 2):
        if number not in makings:
            return f"no line 'making {number}: <path>'"
        if makings[number] not in files:
            return f"no SHA-256 for making {number}"
    if makings[1] == makings[2] or files[makings[1]] == files[makings[2]]:
        return "one file as both makings"
    if len(files) < 3:
        return "no file beside the two that are run"
    root = tools.EXPERIMENT.resolve()
    for path, digest in files.items():
        target = (root / path).resolve()
        if os.path.isabs(path) or root not in target.parents:
            return f"{path} is no path below three_d/exp1"
        if not target.is_file():
            return f"{path} is missing"
        if tools.sha256_of(target) != digest:
            return f"{path} has another SHA-256"
    return None


def main() -> int:
    if TARGET.exists():
        print(f"{TARGET} stands already: nothing is written.")
        return 2
    strange = not_expected()
    if strange:
        print(f"files that are not expected, or missing: {strange}")
        return 3
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    text = text_of_the_file(now)
    why = refusal(text)
    named = sum(1 for line in text.splitlines() if FILE.fullmatch(line))
    print(f"{named} files named; {len(text.encode())} bytes; time {now}; held here: {why}")
    if why:
        return 4
    if "--write" not in sys.argv[1:]:
        return 0
    WRITTEN_HERE.write_text(text)
    with open(WRITTEN_HERE, "rb") as handle:
        os.fsync(handle.fileno())
    # one step: the name appears in the harness with the whole text, or not at all, and
    # an error is raised where a file of that name stands
    os.link(WRITTEN_HERE, TARGET)
    os.unlink(WRITTEN_HERE)
    WRITTEN_HERE.write_bytes(TARGET.read_bytes())
    print(f"written: {TARGET}, SHA-256 {tools.sha256_of(TARGET)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
