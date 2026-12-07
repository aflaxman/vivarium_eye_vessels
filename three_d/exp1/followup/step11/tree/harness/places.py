"""Where everything of the harness of experiment 3D-1 lies, the numbers of the protocol
that the harness reads, and the guard on what a process may open.

The protocol is ``../protocol/protocol.md`` (sections 2.1 to 2.3, 4, 6 and 12) with its
addendum 1 (``../protocol/addendum_1.md``, E.1 and E.4: arm R0 and its 18 volumes without
tails) and its addendum 2 (``../protocol/addendum_2.md``, 6.2: an addendum is in force
from the time its digest file stands; section 4: the file that fixes the reading). The
form of that file is read here, by one function, and the bytes of the cache are held
against the cache's own list here (amendment A22, points 2 and 3). The bounds on the
disk (amendment A15) stand here and nowhere else. Nothing here is random and nothing
here loads PyTorch or the instrument.
"""

from __future__ import annotations

import atexit
import hashlib
import json
import os
import re
import shutil
import sys
import time
from pathlib import Path
from typing import Any

HARNESS = Path(__file__).resolve().parent
EXP = HARNESS.parent
SCRATCH = EXP.parents[1]
PROTOCOL = EXP / "protocol" / "protocol.md"
PROTOCOL_SHA256 = "6350e1276309ecc5f6e6af3c09d350fd52dddf910607eca6fa13faa300df6ba4"
READY = EXP / "protocol" / "READY_FOR_THE_CACHE.md"
# Addendum 2, section 4, point 3: the SHA-256 of both makings of the reading of the scores
# and of their made-up records, written with the time before the first job on the test
# eyes starts. Amendment A22, point 2: the file names every file of both makings and of
# the made-up records by its path below ``READING_ROOT``, and says which file is run as
# the first making and which as the second (``reading_names``).
READING = HARNESS / "reading.sha256"
READING_ROOT = EXP
MAKINGS = (1, 2)
HELPERS = {
    "depth_over_width.py": "e9e9c650976f1ab1b37ba4e9cd76057388fa03ccb30b30a6e99ae432bc12cee9",
    "power_of_the_rule.py": "f1b6694ca34946f36c2c6237df4a1899cc91cffe4cc344845f2979b610dc485e",
}
NETWORKS = SCRATCH / "octa" / "round3" / "combined" / "networks"
VOLUMES_CODE = EXP / "volumes"
TRUTH_CODE = EXP / "truth"
INSTRUMENT_SRC = EXP / "src_octa" / "src"
PYTHON_INSTRUMENT = "/opt/vev/bin/python"
PYTHON_TORCH = str(SCRATCH / "octa" / "eval" / "venv" / "bin" / "python")
MODELS_2D = SCRATCH / "octa" / "eval" / "code" / "models.py"
TORCH_LOG = EXP / "torch_processes.log"
GATE = EXP / "gate"

# Protocol, 2.1 and 2.8.
EYES_TRAIN = (6001, 6002, 6003, 6004, 6005)
EYE_THRESHOLD = 6006
EYES_TEST = (6007, 6008)
TUBES_TRAIN = (7001, 7002, 7003, 7004, 7005)
TUBE_THRESHOLD = 7006
SCANS = (0, 1, 2, 3, 4, 5)
OWN_FAMILY_SCANS = (0, 1)
FAMILIES = ("as_built", "fixed", "random", "held")
TEST_FAMILY = "held"
# Addendum 1, E.1: the scans q = 1, 3, 5 of the random family with the tail weight 0
# (m = 0), every other number as drawn, for arm R0; in paths ``random_notail``.
NO_TAIL = "random_notail"
NO_TAIL_SCANS = (1, 3, 5)
CACHE_FAMILIES = FAMILIES + (NO_TAIL,)

# Protocol, 2.2.
SAMPLES, A_SCANS = 16, 304
SAMPLE_UM, PITCH_UM = 12.5, 3000.0 / 304

# Protocol, 12.6: the number of an arm, its family, the fields it trains on and the
# field that sets its thresholds.
ARMS: dict[str, dict[str, Any]] = {
    "R": {"number": 0, "family": "random", "fields": EYES_TRAIN, "threshold": EYE_THRESHOLD},
    "N": {
        "number": 1,
        "family": "random",
        "fields": TUBES_TRAIN,
        "threshold": TUBE_THRESHOLD,
    },
    "X": {"number": 2, "family": "fixed", "fields": EYES_TRAIN, "threshold": EYE_THRESHOLD},
    "Z": {
        "number": 3,
        "family": "as_built",
        "fields": EYES_TRAIN,
        "threshold": EYE_THRESHOLD,
    },
    "H": {"number": 4, "family": "held", "fields": EYES_TRAIN, "threshold": EYE_THRESHOLD},
    "2D-V": {
        "number": 5,
        "family": "random",
        "fields": EYES_TRAIN,
        "threshold": EYE_THRESHOLD,
    },
    "2D-P": {
        "number": 6,
        "family": "random",
        "fields": EYES_TRAIN,
        "threshold": EYE_THRESHOLD,
    },
    "R0": {"number": 7, "family": "random", "fields": EYES_TRAIN, "threshold": EYE_THRESHOLD},
}
ARMS_3D = ("R", "N", "X", "Z", "H", "R0")
ARMS_2D = ("2D-V", "2D-P")
# Every reading of the protocol's section 5 with the arms that enter it. By addendum 1
# S3 also reads X (A.9), and S4-K and S5 are read against 2D-V, with 2D-P printed beside
# (A.10). Arm R0 enters no reading of stage S.
READINGS = {
    "S1": ("R", "H"),
    "S2": ("H", "R"),
    "S2x": ("R", "X"),
    "S3": ("R", "Z", "X"),
    "S4": ("R", "N"),
    "S4-K": ("R", "N", "2D-V"),
    "S5": ("R", "2D-V"),
}

THRESHOLDS = tuple(round(0.05 * i, 2) for i in range(1, 20))
THRESHOLD_TIE = 0.002

# Amendment A15, point 1: the bounds on the disk, in this one place. The experiment may
# hold 1.0 GB; the queue stops before a job when its folder holds more than 950 MB or
# when the disk has less than 8.1 GB free; whoever is about to write more than 50 MB
# (the cache) stops when less than 8.3 GB are free. The machine's floor is 8 GB.
MOST_MEGABYTES = 950.0
LEAST_FREE_GB_BEFORE_A_JOB = 8.1
LEAST_FREE_GB_TO_WRITE = 8.3

ROLE = "none"
_OPENED: dict[str, int] = {}
# Amendment A14: the test eyes are read by one command only, step 9 of the queue. A job
# of the queue itself carries this mark in ``EXP3D_JOB``; a trial queue and a command run
# by hand do not, and are refused every file of a test eye.
QUEUE_JOB = "queue: "


def cache_root() -> Path:
    """The cache of scans, truth files, pictures and tube fields that ``make_cache.py``
    fills: ``harness/cache``, or the directory that ``EXP3D_CACHE`` names (the tests and
    a gate on a few volumes use one of their own)."""
    return Path(os.environ.get("EXP3D_CACHE", str(HARNESS / "cache")))


def runs_root() -> Path:
    """Where the records of trainings and rules lie: ``harness/runs``, or ``EXP3D_RUNS``."""
    return Path(os.environ.get("EXP3D_RUNS", str(HARNESS / "runs")))


def family_of(arm: str, q: int) -> str:
    """The family of scan ``q`` in the training and threshold volumes of an arm: the
    arm's family, and for arm R0 the scans without tails at q = 1, 3 and 5."""
    return NO_TAIL if arm == "R0" and q in NO_TAIL_SCANS else ARMS[arm]["family"]


def needed_volumes() -> list[dict[str, Any]]:
    """The 222 volumes of the experiment, one row each, in the order of making: set,
    family, field and q. 204 are those of the protocol's table 2.3; 18 are the scans
    without tails of arm R0 (addendum 1, E.1), whose set is that of their field."""
    rows: list[dict[str, Any]] = []

    def add(name: str, fields: tuple[int, ...], families: tuple[str, ...], scans) -> None:
        for field in fields:
            for family in families:
                for q in scans:
                    rows.append({"set": name, "family": family, "field": field, "q": q})

    add("training", EYES_TRAIN, ("random", "fixed", "as_built", "held"), SCANS)
    add("training", EYES_TRAIN, (NO_TAIL,), NO_TAIL_SCANS)
    add("training of N", TUBES_TRAIN, ("random",), SCANS)
    add("threshold", (EYE_THRESHOLD,), ("random", "fixed", "as_built", "held"), SCANS)
    add("threshold", (EYE_THRESHOLD,), (NO_TAIL,), NO_TAIL_SCANS)
    add("threshold of N", (TUBE_THRESHOLD,), ("random",), SCANS)
    add("test, main", EYES_TEST, (TEST_FAMILY,), SCANS)
    add("test, own family", EYES_TEST, ("random", "fixed", "as_built"), OWN_FAMILY_SCANS)
    return rows


def is_a_job_of_the_queue() -> bool:
    """Whether this process was started by the queue itself as one of its jobs."""
    return os.environ.get("EXP3D_JOB", "").startswith(QUEUE_JOB)


def is_tube_field(field: int) -> bool:
    return field in TUBES_TRAIN or field == TUBE_THRESHOLD


def volume_path(field: int, family: str, q: int, root: Path | None = None) -> Path:
    return (root or cache_root()) / "volumes" / family / f"field{field}_q{q}.npz"


def truth_path(field: int, root: Path | None = None) -> Path:
    return (root or cache_root()) / "truth" / f"field{field}.npz"


def picture_path(field: int, q: int, root: Path | None = None) -> Path:
    return (root or cache_root()) / "pictures" / f"field{field}_q{q}.npy"


def network_prefix(field: int, root: Path | None = None) -> Path:
    """The prefix of the four network files of a field: an eye of the prototype
    networks, or a tube field of the cache."""
    if is_tube_field(field):
        return (root or cache_root()) / "tubes" / f"field{field}"
    return NETWORKS / f"eye{field}_3mm_fovea"


def sha256_of(path: str | Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def addenda_in_force() -> list[dict[str, str]]:
    """Every ``protocol/addendum_N.md`` that has a digest file beside it, in order, with
    the SHA-256 of its text and whether the digest file names that digest."""
    found = []
    for path in sorted(
        (EXP / "protocol").glob("addendum_*.md"),
        key=lambda p: int(re.sub(r"\D", "", p.stem) or 0),
    ):
        beside = path.with_suffix(".sha256")
        if not beside.exists():
            continue
        digest = sha256_of(path)
        found.append(
            {
                "file": path.name,
                "sha256": digest,
                "digest_file_agrees": str(digest in beside.read_text()),
            }
        )
    return found


def addenda_the_table_does_not_name() -> list[str]:
    """The addenda in force whose digest the table of the volume maker
    (``volumes/families.json``, ``addenda_in_force``) does not name (addendum 1, E)."""
    table = json.loads((VOLUMES_CODE / "families.json").read_text())
    named = json.dumps(table.get("addenda_in_force", []))
    return [entry["file"] for entry in addenda_in_force() if entry["sha256"] not in named]


_SHA256 = re.compile(r"(?<![0-9a-f])[0-9a-f]{64}(?![0-9a-f])")
_ADDENDUM_NAMED = re.compile(r"addendum[ _](\d+)", re.IGNORECASE)


def ready_names() -> dict[str, Any] | None:
    """What ``protocol/READY_FOR_THE_CACHE.md`` names, or None where it does not exist:
    the numbers of the addenda that it names by their name (``addendum 1``,
    ``addendum_1.md``), every SHA-256 in its text, and those that stand in a line that
    names an addendum."""
    if not READY.exists():
        return None
    text = READY.read_text()
    lines = text.splitlines()
    return {
        "addenda": sorted({int(number) for number in _ADDENDUM_NAMED.findall(text)}),
        "digests": sorted(set(_SHA256.findall(text.lower()))),
        "digests_beside_an_addendum": sorted(
            {
                digest
                for line in lines
                if _ADDENDUM_NAMED.search(line)
                for digest in _SHA256.findall(line.lower())
            }
        ),
    }


def ready_refusal() -> str | None:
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
    numbers = sorted(int(re.sub(r"\D", "", entry["file"]) or 0) for entry in in_force)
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


_FILE_OF_THE_READING = re.compile(r"([0-9a-fA-F]{64})  (\S(?:.*\S)?)")
_MAKING_OF_THE_READING = re.compile(r"making ([12]): (\S(?:.*\S)?)")


def reading_names() -> dict[str, Any] | None:
    """What ``harness/reading.sha256`` names, or None where it does not stand. This is
    the one function that reads the form of that file (amendments A22, point 2, and A23,
    point 2), for the queue before the test eyes, for the freeze and for the command
    that prints scores.

    The form, line by line: a line that begins with ``#`` is a comment; an empty line
    says nothing; ``<SHA-256>  <path>`` (64 hexadecimal digits, two spaces, a path below
    ``three_d/exp1``) names one file of a making or of the made-up records; and
    ``making 1: <path>`` and ``making 2: <path>`` say which file is run as the first
    making and which as the second. Returned: ``files`` (path to digest, in the order
    of the lines), ``makings`` (1 and 2 to their paths) and ``faults`` (every line that
    is none of these, a path named twice, a making named twice)."""
    if not READING.exists():
        return None
    files: dict[str, str] = {}
    makings: dict[int, str] = {}
    faults: list[str] = []
    for number, line in enumerate(READING.read_text().splitlines(), 1):
        line = line.rstrip()
        if not line or line.startswith("#"):
            continue
        of_file = _FILE_OF_THE_READING.fullmatch(line)
        of_making = _MAKING_OF_THE_READING.fullmatch(line)
        if of_file:
            if of_file.group(2) in files:
                faults.append(f"line {number} names {of_file.group(2)} a second time")
            files[of_file.group(2)] = of_file.group(1).lower()
        elif of_making:
            if int(of_making.group(1)) in makings:
                faults.append(
                    f"line {number} names making {of_making.group(1)} a second time"
                )
            makings[int(of_making.group(1))] = of_making.group(2)
        else:
            faults.append(
                f"line {number} is neither a comment, nor a SHA-256 with two spaces and a "
                "path, nor 'making 1: <path>' or 'making 2: <path>'"
            )
    return {"files": files, "makings": makings, "faults": faults}


def reading_file(path: str) -> Path | None:
    """The file that a path of ``harness/reading.sha256`` names, below ``READING_ROOT``;
    None for a path that is not one below it (it begins at the root of the disk, or it
    leaves the folder)."""
    if os.path.isabs(path):
        return None
    root = READING_ROOT.resolve()
    target = (root / path).resolve()
    return target if root in target.parents else None


def reading_refusal() -> str | None:
    """Why the reading of the scores is not fixed, or None (addendum 2, section 4, point
    3; amendment A22, point 2). ``harness/reading.sha256`` stands and is of its form
    (``reading_names``); it says which file is run as the first making and which as the
    second, two files with two digests, each named with its SHA-256; it names at least
    one file more, the made-up records; and every file that it names stands below
    ``three_d/exp1`` with the SHA-256 that it names. The queue asks this before every
    job on the test eyes, the freeze when it takes the digest of the file, and the
    command that prints scores before it runs a making (amendment A23, point 2)."""
    named = reading_names()
    if named is None:
        return (
            f"{READING} does not stand: the reading of the scores is fixed before the "
            "test eyes are read (addendum 2, section 4, point 3)."
        )
    form = (
        "its form is one line a file (its SHA-256, two spaces, its path below "
        "three_d/exp1), 'making 1: <path>', 'making 2: <path>', and comments that begin "
        "with '#' (amendment A22, point 2)"
    )
    if named["faults"]:
        more = len(named["faults"]) - 1
        return (
            f"{READING.name} is not of its form: {named['faults'][0]}"
            + (f" (and {more} more)" if more else "")
            + f"; {form}."
        )
    files, makings = named["files"], named["makings"]
    for number in MAKINGS:
        if number not in makings:
            return f"{READING.name} has no line 'making {number}: <path>'; {form}."
        if makings[number] not in files:
            return (
                f"{READING.name} names {makings[number]} as making {number} and gives no "
                f"SHA-256 for it; {form}."
            )
    if makings[1] == makings[2] or files[makings[1]] == files[makings[2]]:
        return (
            f"{READING.name} names one file as both makings: the reading is made twice, "
            "by two makers who share no code (addendum 2, section 4, point 1)."
        )
    if len(files) < len(MAKINGS) + 1:
        return (
            f"{READING.name} names no file beside the two that are run: the made-up "
            f"records are named too; {form}."
        )
    not_below, missing, other = [], [], []
    for path, digest in files.items():
        target = reading_file(path)
        if target is None:
            not_below.append(path)
        elif not target.is_file():
            missing.append(path)
        elif sha256_of(target) != digest:
            other.append(path)
    if not_below:
        return (
            f"{READING.name} names {not_below}, which is no path below three_d/exp1; {form}."
        )
    if missing or other:
        return (
            f"what {READING.name} names does not stand as it names it: "
            + "; ".join(
                f"{what}: {', '.join(paths)}"
                for what, paths in (
                    ("missing", missing),
                    ("with another SHA-256 than it names", other),
                )
                if paths
            )
            + ". Neither making and no record is changed once the file is written "
            "(addendum 2, section 4, point 3)."
        )
    return None


def reading_sha256() -> str | None:
    """The SHA-256 of ``harness/reading.sha256`` as it stands, or None without it."""
    return sha256_of(READING) if READING.exists() else None


def maker_digest() -> dict[str, str]:
    """What ties a volume to the maker that made it, from the maker's two files as they
    stand: the SHA-256 of ``volumes/volumes.py``, that of ``volumes/families.json`` and
    one digest of the two together, as ``volumes.maker_digest()`` forms it (the SHA-256
    of the text ``volumes.py:<digest>`` and ``families.json:<digest>``, one a line). A
    test holds this against the maker's own function."""
    code = sha256_of(VOLUMES_CODE / "volumes.py")
    table = sha256_of(VOLUMES_CODE / "families.json")
    both = f"volumes.py:{code}\nfamilies.json:{table}\n"
    return {
        "code_sha256": code,
        "table_sha256": table,
        "maker_sha256": hashlib.sha256(both.encode()).hexdigest(),
    }


# Amendment A22, point 3: the files of the cache that its own list does not name. The list
# and the index are held by the digests that the gate took of them; the counts of a tube
# field are written beside its network and read by the gate alone.
NOT_IN_THE_LIST_OF_THE_CACHE = ("digests.json", "index.csv")
_COUNTS_OF_A_TUBE_FIELD = re.compile(r"tubes/field\d+_counts\.json")
MOST_FILES_NAMED_IN_A_REFUSAL = 8


def cache_held(with_the_test_eyes: bool) -> dict[str, Any]:
    """The bytes of the cache held against the cache's own list, ``digests.json``
    (amendment A22, point 3): the SHA-256 of every file that the list names is taken
    again, and every file under the cache is looked for in the list. ``refused_because``
    names each file that has another digest, that is missing or that the list does not
    name (but the list itself, the index and the counts of a tube field), or is None.

    A file of a test eye is opened by the cache maker, by the gate and the freeze, which
    take digests of bytes, and by the jobs on the test eyes (addendum 2, section 7). The
    freeze holds every file (``with_the_test_eyes``). The start of the queue is none of
    these: without ``with_the_test_eyes`` the files of the test eyes are looked for by
    their names and not opened, and their number is given."""
    root = cache_root()
    listed = root / "digests.json"
    found: dict[str, Any] = {
        "cache": str(root),
        "list_sha256": sha256_of(listed) if listed.exists() else None,
        "files_listed": 0,
        "files_whose_bytes_were_held": 0,
        "files_of_the_test_eyes_not_opened": 0,
    }
    if not listed.exists():
        found["refused_because"] = (
            f"{listed} does not exist: the cache has no list of its files."
        )
        return found
    try:
        files = json.loads(listed.read_text()).get("files")
    except (ValueError, AttributeError):
        files = None
    if not isinstance(files, dict) or not files:
        found["refused_because"] = (
            f"{listed} names no file: nothing holds the bytes of the cache."
        )
        return found
    found["files_listed"] = len(files)
    other, missing = [], []
    for name in sorted(files):
        path = root / name
        if not path.is_file():
            missing.append(name)
        elif not with_the_test_eyes and _TEST_FILE.search(path.name):
            found["files_of_the_test_eyes_not_opened"] += 1
        else:
            found["files_whose_bytes_were_held"] += 1
            if sha256_of(path) != files[name]:
                other.append(name)
    not_named = sorted(
        name
        for name in (
            path.relative_to(root).as_posix() for path in root.rglob("*") if path.is_file()
        )
        if name not in files
        and name not in NOT_IN_THE_LIST_OF_THE_CACHE
        and not _COUNTS_OF_A_TUBE_FIELD.fullmatch(name)
    )

    def names(of: list[str]) -> str:
        more = len(of) - MOST_FILES_NAMED_IN_A_REFUSAL
        return ", ".join(of[:MOST_FILES_NAMED_IN_A_REFUSAL]) + (
            f" and {more} more" if more > 0 else ""
        )

    said = [
        f"{what}: {names(of)}"
        for what, of in (
            ("with another SHA-256 than the list names", other),
            ("missing", missing),
            ("not named by the list", not_named),
        )
        if of
    ]
    found["refused_because"] = (
        "the cache is not as its own list (digests.json) has it (amendment A22, point "
        "3); " + "; ".join(said) + "."
        if said
        else None
    )
    return found


def cache_refusal(with_the_test_eyes: bool) -> str | None:
    """Why the cache is not as its own list has it, or None (``cache_held``)."""
    return cache_held(with_the_test_eyes)["refused_because"]


def megabytes(folder: Path) -> float:
    """The weight of every file under a folder, in MB. A file or a folder that another
    process removes while the walk is under way is left out and ends nothing."""
    total = 0
    for directory, _, names in os.walk(folder, onerror=lambda error: None):
        for name in names:
            try:
                total += os.lstat(os.path.join(directory, name)).st_size
            except OSError:
                continue
    return total / 1e6


def free_gb(path: Path) -> float:
    """The free space of the disk that holds ``path``, in GB."""
    return shutil.disk_usage(path).free / 1e9


def utc() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def log_torch(what: str) -> None:
    """One line in ``torch_processes.log`` before a process that loads PyTorch computes:
    the time by the clock, the process number and what it is (amendment A11)."""
    with open(TORCH_LOG, "a") as handle:
        handle.write(f"{utc()} pid {os.getpid()} {what}\n")


# ----------------------------------------------------------------------------
# what a process may open
# ----------------------------------------------------------------------------
_OCTA = str(SCRATCH / "octa") + os.sep
_ALLOWED_UNDER_OCTA = (
    str(NETWORKS) + os.sep,
    str(SCRATCH / "octa" / "eval" / "venv") + os.sep,
    str(MODELS_2D),
    str(MODELS_2D.parent / "__pycache__" / "models."),
)
_CLOSED_ELSEWHERE = (
    str(SCRATCH / "three_d" / "depth_forms") + os.sep,
    str(Path.home() / ".cache" / "vivarium_eye_vessels") + os.sep,
)
# Amendment A14: the outputs of the trial of 03:58 UTC on 5 December 2026, in which the
# scoring code was tried on a scan of test eye 6007, and the inputs of that trial. They are
# kept as they are and opened by nobody again.
_TRIAL_OF_0358 = (
    str(HARNESS / "runs_trial") + os.sep,
    str(HARNESS / "rules_trial.log"),
    str(HARNESS / "kept_for_the_record") + os.sep,
)
_TEST_FILE = re.compile(r"(field|eye)(%s)(_|\.)" % "|".join(str(eye) for eye in EYES_TEST))
ROLES_THAT_SCORE = ("score", "make", "gate")


def refusal(path: str, role: str) -> str | None:
    """Why a process of this role may not open the path, or None where it may.

    Of everything under ``octa/`` only the prototype networks, the environment that
    holds PyTorch and the file of the 2D network are open: the records, results and
    caches of the 2D experiments, the real data sets and the round 3 folder ``nfl2``
    are closed. So are the outputs and inputs of the trial of 03:58 UTC (A14). A file of
    a test eye is opened by the scoring code only (and by the maker of the cache and the
    digests of the gate)."""
    if path.startswith(_OCTA) and not path.startswith(_ALLOWED_UNDER_OCTA):
        return "a closed place of the 2D experiments or of the real data sets"
    data_dir = os.environ.get("VEV_DATA_DIR")
    closed = _CLOSED_ELSEWHERE + ((os.path.abspath(data_dir) + os.sep,) if data_dir else ())
    if path.startswith(closed):
        return "a place of real data"
    if path.startswith(_TRIAL_OF_0358):
        return "an output or input of the trial of 03:58 UTC, which nobody opens again (A14)"
    if role not in ROLES_THAT_SCORE and _TEST_FILE.search(os.path.basename(path)):
        return "a file of a test eye, which the scoring code alone reads"
    return None


def _hook(event: str, args: tuple[Any, ...]) -> None:
    if event != "open" or not args or not isinstance(args[0], (str, bytes, os.PathLike)):
        return
    path = os.path.abspath(os.fsdecode(args[0]))
    if path.startswith(str(SCRATCH)):
        path = os.path.realpath(path)
    why = refusal(path, ROLE)
    if why is None and ROLE == "score" and not is_a_job_of_the_queue():
        if _TEST_FILE.search(os.path.basename(path)):
            why = "a file of a test eye, which step 9 of the queue alone reads (A14)"
    if why:
        raise PermissionError(f"{path}: {why} (role {ROLE!r}).")
    _OPENED[path] = _OPENED.get(path, 0) + 1


def _write_opened(path: str) -> None:
    kept = {
        "role": ROLE,
        "argv": sys.argv,
        "opened": {name: _OPENED[name] for name in sorted(_OPENED)},
    }
    with open(path, "w") as handle:
        json.dump(kept, handle, indent=1)


def guard(role: str) -> None:
    """Hold this process to what its role may open, from now until it ends.

    ``role`` is ``train`` (trainings, thresholds, the search of the rules), ``score``
    (the scoring of the test eyes), ``make`` (the cache) or ``gate``. Every file that is
    opened afterwards is noted, and written as a JSON file at the end of the process
    where ``EXP3D_OPENED`` names one. A refused path raises ``PermissionError``."""
    global ROLE
    if role not in ("train", "score", "make", "gate"):
        raise ValueError(f"A role is train, score, make or gate; got {role!r}.")
    first = ROLE == "none"
    ROLE = role
    if first:
        sys.addaudithook(_hook)
        log = os.environ.get("EXP3D_OPENED")
        if log:
            atexit.register(_write_opened, log)


def opened() -> dict[str, int]:
    """The files that this process has opened since ``guard``, with their counts."""
    return dict(_OPENED)
