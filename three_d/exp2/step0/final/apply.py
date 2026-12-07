"""Bring the mended text of step 0 to the coordinator's rulings.

The text is made of one file and of nothing else: the mended text as it stood, kept to the
byte beside this script (``mended_text_of_step_0.md``), with the changes of the files
``edits_*.txt`` applied in their order. A change names its old words, which must stand in the
text exactly once, and its new words. Everything else of the mended text stays as it is, to
the byte.

Four things are not typed in the changes and are filled in here: the time of writing and the
free space of the disk, read from the clock and from ``df`` in this command, and the digests
of the mended text and of the two files of rulings, taken from the files. Every digest that
the text names is then held against its file, the commit of the grower against its checkout,
and the sentence that nothing of the step is built against the step's folder.

It reads files outside this folder only to hold digests against them. It writes two files in
this folder: the text, and ``applied.json`` with the list of the changes. It builds nothing of
the step.
"""

from __future__ import annotations

import hashlib
import importlib.metadata
import json
import re
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
STEP = HERE.parent
SCRATCH = STEP.parents[2]
EXP1 = SCRATCH / "three_d" / "exp1"
GROWER = SCRATCH / "wt" / "eyes_8afc4d2"
BASE = HERE / "mended_text_of_step_0.md"
OUT = HERE / "text_of_step_0.md"
SHA_OF_THE_MENDED_TEXT = "ab8e839b7c8809c6e13bc06890e8f2c99d0c184244f2bc1d6b66723133bde1dc"
DF_SENTENCE = "11.6 GB were free at 10:43:34 UTC on 6 December 2026"
NOT_BUILT = (
    "frozen",
    "harness",
    "networks",
    "eyes.json",
    "cache",
    "checks",
    "counts",
    "stops.json",
    "gate",
    "rehearsal",
    "run",
    "sealed",
    "moves",
    "result",
    "opened",
    "torch_processes.log",
    "LOG.md",
    "DISCLOSURES.md",
)
SOURCE_DIGEST = (
    "LC_ALL=C find vivarium_eye_vessels -type f | LC_ALL=C sort | "
    "LC_ALL=C xargs sha256sum | sha256sum"
)


def sha256_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def edits_of(path: Path) -> list[dict[str, str]]:
    """The changes of one file: its blocks EDIT, OLD, NEW, END."""
    edits: list[dict[str, str]] = []
    part: str | None = None
    current: dict[str, list[str] | str] = {}
    for line in path.read_text().split("\n"):
        if line.startswith("@@@ EDIT "):
            name, rulings, place = (piece.strip() for piece in line[9:].split("|"))
            current = {"id": name, "rulings": rulings, "place": place, "old": [], "new": []}
            part = None
        elif line == "@@@ OLD":
            part = "old"
        elif line == "@@@ NEW":
            part = "new"
        elif line == "@@@ END":
            edits.append(
                {
                    "id": str(current["id"]),
                    "rulings": str(current["rulings"]),
                    "place": str(current["place"]),
                    "old": "\n".join(current["old"]),
                    "new": "\n".join(current["new"]),
                }
            )
            part = None
        elif part is not None:
            lines = current[part]
            assert isinstance(lines, list)
            lines.append(line)
        elif line.strip():
            raise SystemExit(f"{path.name}: a line stands outside every block: {line!r}")
    return edits


def source_digest(folder: Path) -> str:
    made = subprocess.run(
        SOURCE_DIGEST, shell=True, cwd=folder, capture_output=True, text=True, check=True
    )
    return made.stdout.split()[0]


def git(*arguments: str) -> str:
    made = subprocess.run(
        ["git", "--no-optional-locks", "-C", str(GROWER), *arguments],
        capture_output=True,
        text=True,
        check=True,
    )
    return made.stdout.strip()


def held_digests() -> dict[str, str]:
    """Every digest that the text names, taken from its file now."""
    volumes = sha256_of(EXP1 / "volumes" / "volumes.py")
    families = sha256_of(EXP1 / "volumes" / "families.json")
    maker = hashlib.sha256(
        f"volumes.py:{volumes}\nfamilies.json:{families}\n".encode()
    ).hexdigest()
    page = SCRATCH / "for_the_owner" / "options_for_a_second_3d_test.md"
    memo = SCRATCH / "three_d" / "exp2_options" / "memo" / "options_for_the_owner.md"
    if page.read_bytes() != memo.read_bytes():
        raise SystemExit("The page that went to the owner and the memo's copy differ.")
    files = {
        "the draft": STEP / "draft" / "text_of_step_0.md",
        "the mended text": BASE,
        "rulings 1 to 15": STEP / "RULINGS_OF_THE_COORDINATOR_0959.md",
        "rulings 16 to 21": STEP / "RULINGS_OF_THE_COORDINATOR_1045.md",
        "the judged design": SCRATCH / "three_d" / "exp2_options" / "memo" / "judgement.md",
        "the page that went to the owner": page,
        "params.json": GROWER / "tests" / "reference" / "params.json",
        "layer_params.json": GROWER / "tests" / "reference" / "layer_params.json",
        "search_range.sh": SCRATCH / "three_d" / "seeds" / "register_work" / "search_range.sh",
        "drawn_numbers.txt": STEP / "attack_validity" / "drawn_numbers.txt",
        "protocol.md": EXP1 / "protocol" / "protocol.md",
        "addendum_1.md": EXP1 / "protocol" / "addendum_1.md",
        "addendum_2.md": EXP1 / "protocol" / "addendum_2.md",
        "checks.py": EXP1 / "volumes" / "checks.py",
        "joined.py": EXP1 / "volumes" / "joined.py",
        "field_truth.py": EXP1 / "volumes" / "field_truth.py",
        "tubes.py": EXP1 / "truth" / "tubes.py",
    }
    for name in (
        "nets.py",
        "data.py",
        "scores.py",
        "scores_second.py",
        "selftest.py",
        "places.py",
        "train.py",
        "evaluate.py",
        "make_cache.py",
    ):
        files[name] = EXP1 / "harness" / name
    digests = {name: sha256_of(path) for name, path in files.items()}
    digests["volumes.py"] = volumes
    digests["families.json"] = families
    digests["the maker's digest"] = maker
    digests["the source of the grower"] = source_digest(GROWER / "src")
    digests["the copy of the instrument"] = source_digest(EXP1 / "src_octa" / "src")
    return digests


def main() -> int:
    if sha256_of(BASE) != SHA_OF_THE_MENDED_TEXT:
        raise SystemExit("The copy of the mended text does not have its digest.")
    built = [name for name in NOT_BUILT if (STEP / name).exists()]
    if built:
        raise SystemExit(f"Something of the step stands already: {built}")

    text = BASE.read_text().rstrip("\n")
    applied = []
    for path in sorted(HERE.glob("edits_*.txt")):
        for edit in edits_of(path):
            found = text.count(edit["old"])
            if found != 1:
                raise SystemExit(
                    f"{edit['id']} ({path.name}): its old words stand {found} times in the text."
                )
            text = text.replace(edit["old"], edit["new"])
            applied.append({key: edit[key] for key in ("id", "rulings", "place")})

    digests = held_digests()
    free_mb = int(
        subprocess.run(
            ["df", "-BM", "--output=avail", "/"], capture_output=True, text=True, check=True
        )
        .stdout.split()[-1]
        .rstrip("M")
    )
    now = time.gmtime()
    values = {
        "WRITTEN": time.strftime("%Y-%m-%d %H:%M:%S", now),
        "SHA_MENDED": digests["the mended text"],
        "SHA_RULINGS_0959": digests["rulings 1 to 15"],
        "SHA_RULINGS_1045": digests["rulings 16 to 21"],
    }
    disk = f"{free_mb / 1000:.1f} GB were free at " + time.strftime(
        "%H:%M:%S UTC on %-d %B %Y", now
    )
    if text.count(DF_SENTENCE) != 1:
        raise SystemExit("The sentence on the free disk does not stand once in the text.")
    text = text.replace(DF_SENTENCE, disk)
    for name, value in values.items():
        if f"@@{name}@@" not in text:
            raise SystemExit(f"Nothing asks for {name}.")
        text = text.replace(f"@@{name}@@", value)
    left = sorted(set(re.findall(r"@@+[A-Za-z_0-9 ]*", text)))
    if left:
        raise SystemExit(f"Not filled: {left}")

    # every digest of the text is the digest of its file, and no file is missing from the text
    in_the_text = set(re.findall(r"\b[0-9a-f]{64}\b", text))
    of_the_files = set(digests.values())
    if in_the_text != of_the_files:
        names = {value: name for name, value in digests.items()}
        raise SystemExit(
            "The digests of the text are not those of the files.\n"
            f"  in the text alone: {sorted(in_the_text - of_the_files)}\n"
            f"  of a file alone: {sorted(names[v] for v in of_the_files - in_the_text)}"
        )
    commit = git("rev-parse", "HEAD")
    tree = git("rev-parse", "HEAD^{tree}")
    if commit not in text or tree not in text:
        raise SystemExit("The commit or the tree of the grower is not the one of the text.")
    if git("status", "--porcelain"):
        raise SystemExit("The tree of the grower is not clean.")
    if list((GROWER / "src").rglob("__pycache__")):
        raise SystemExit("A compiled file stands in the source of the grower.")
    installed = importlib.metadata.version("vivarium_eye_vessels")
    if f"version `{installed}` when this text was written" not in " ".join(text.split()):
        raise SystemExit(f"/opt/vev holds version {installed}, which the text does not name.")

    OUT.write_text(text + "\n")
    long_lines = [
        number
        for number, line in enumerate(text.split("\n"), 1)
        if len(line) > 96 and not line.startswith(("|", "    ", "`")) and "](" not in line
    ]
    summary = {
        "written_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", now),
        "text": str(OUT),
        "sha256_of_the_text": sha256_of(OUT),
        "words": len(text.split()),
        "lines": text.count("\n") + 1,
        "made_of": {"file": str(BASE), "sha256": digests["the mended text"]},
        "filled_in_here": values | {"the free disk": disk},
        "digests_held_against_their_files": dict(sorted(digests.items())),
        "the_grower": {"commit": commit, "tree": tree, "clean": True},
        "installed_in_opt_vev": installed,
        "changes": applied,
        "lines_longer_than_96_that_are_no_table_and_no_code": long_lines,
    }
    (HERE / "applied.json").write_text(json.dumps(summary, indent=1) + "\n")
    print(json.dumps({k: summary[k] for k in ("written_utc", "sha256_of_the_text", "words", "lines")}))
    print("changes applied:", len(applied), "| the free disk:", disk)
    print("long lines:", long_lines)
    return 0


if __name__ == "__main__":
    sys.exit(main())
