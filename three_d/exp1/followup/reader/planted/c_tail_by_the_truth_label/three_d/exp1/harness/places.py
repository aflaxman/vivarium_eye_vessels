"""Where everything of the harness of experiment 3D-1 lies, the numbers of the protocol
that the harness reads, and the guard on what a process may open.

The protocol is ``../protocol/protocol.md`` (sections 2.1 to 2.3, 4, 6 and 12) with its
addendum 1 (``../protocol/addendum_1.md``, E.1 and E.4: arm R0 and its 18 volumes without
tails). The bounds on the disk (amendment A15) stand here and nowhere else. Nothing here
is random and nothing here loads PyTorch or the instrument.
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
