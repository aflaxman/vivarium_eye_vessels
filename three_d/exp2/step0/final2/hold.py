"""Hold the mended text of step 0 against the files that it names.

This script changes nothing of the text and is no part of how the text is made (``apply.py``
makes it from the copy and the named changes alone). It reads files outside this folder, each
by its path, to take their digests: every SHA-256 that the text names must be the digest of its
file as it stands, and every file that the text holds by digest must stand in the text. It
also holds the commit and the tree of the grower, that its tree is clean, the version that
``/opt/vev`` has installed, and the sentence that nothing of the step is built. It opens no
closed folder. It writes ``held.json`` beside itself, with the time read from the clock.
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
TEXT = HERE / "text_of_step_0.md"
NOT_BUILT = (
    "frozen",
    "harness",
    "networks",
    "scratch",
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
OF_3D_1 = {
    "2.2": (
        "volumes/volumes.py",
        "volumes/families.json",
        "volumes/checks.py",
        "volumes/joined.py",
        "volumes/field_truth.py",
        "truth/tubes.py",
    ),
    "2.3, the byte copies": (
        "harness/nets.py",
        "harness/data.py",
        "harness/scores.py",
        "harness/scores_second.py",
        "harness/selftest.py",
    ),
    "2.3, the originals of the changed copies": (
        "harness/places.py",
        "harness/train.py",
        "harness/evaluate.py",
        "harness/make_cache.py",
    ),
    "2.5": (
        "protocol/protocol.md",
        "protocol/addendum_1.md",
        "protocol/addendum_2.md",
    ),
}


def sha256_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source_digest(folder: Path) -> tuple[str, list[str]]:
    made = subprocess.run(
        SOURCE_DIGEST, shell=True, cwd=folder, capture_output=True, text=True, check=True
    )
    listed = subprocess.run(
        "LC_ALL=C find vivarium_eye_vessels -type f | LC_ALL=C sort",
        shell=True,
        cwd=folder,
        capture_output=True,
        text=True,
        check=True,
    )
    return made.stdout.split()[0], listed.stdout.split("\n")[:-1]


def git(*arguments: str) -> str:
    made = subprocess.run(
        ["git", "--no-optional-locks", "-C", str(GROWER), *arguments],
        capture_output=True,
        text=True,
        check=True,
    )
    return made.stdout.strip()


def main() -> int:
    text = TEXT.read_text()
    built = [name for name in NOT_BUILT if (STEP / name).exists()]
    if built:
        raise SystemExit(f"Something of the step stands already: {built}")

    page = SCRATCH / "for_the_owner" / "options_for_a_second_3d_test.md"
    memo = SCRATCH / "three_d" / "exp2_options" / "memo" / "options_for_the_owner.md"
    if page.read_bytes() != memo.read_bytes():
        raise SystemExit("The page that went to the owner and the memo's copy differ.")
    files = {
        "the draft": STEP / "draft" / "text_of_step_0.md",
        "the mended text": STEP / "final" / "mended_text_of_step_0.md",
        "the text that carried rulings 1 to 21": STEP / "final" / "text_of_step_0.md",
        "rulings 1 to 15": STEP / "RULINGS_OF_THE_COORDINATOR_0959.md",
        "rulings 16 to 21": STEP / "RULINGS_OF_THE_COORDINATOR_1045.md",
        "rulings 22 to 33": STEP / "RULINGS_OF_THE_COORDINATOR_1207.md",
        "rulings 34 to 38": STEP / "RULINGS_OF_THE_COORDINATOR_1402.md",
        "the judged design": SCRATCH / "three_d" / "exp2_options" / "memo" / "judgement.md",
        "the page that went to the owner": page,
        "params.json": GROWER / "tests" / "reference" / "params.json",
        "layer_params.json": GROWER / "tests" / "reference" / "layer_params.json",
        "search_range.sh": SCRATCH / "three_d" / "seeds" / "register_work" / "search_range.sh",
        "drawn_numbers.txt": STEP / "attack_validity" / "drawn_numbers.txt",
    }
    opened_of_3d_1 = []
    for names in OF_3D_1.values():
        for name in names:
            files[name] = EXP1 / name
            opened_of_3d_1.append(f"three_d/exp1/{name}")
    digests = {name: sha256_of(path) for name, path in files.items()}
    maker = hashlib.sha256(
        f"volumes.py:{digests['volumes/volumes.py']}\n"
        f"families.json:{digests['volumes/families.json']}\n".encode()
    ).hexdigest()
    digests["the maker's digest"] = maker
    digests["the source of the grower"], of_the_grower = source_digest(GROWER / "src")
    digests["the copy of the instrument"], of_the_instrument = source_digest(
        EXP1 / "src_octa" / "src"
    )
    opened_of_3d_1 += [f"three_d/exp1/src_octa/src/{name}" for name in of_the_instrument]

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
    if len(of_the_grower) != 52 or len(of_the_instrument) != 43:
        raise SystemExit("The source of the grower or of the instrument has another count.")

    held = {
        "written_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "text": str(TEXT),
        "sha256_of_the_text": sha256_of(TEXT),
        "digests_in_the_text": len(in_the_text),
        "digests_held_against_their_files": dict(sorted(digests.items())),
        "the_grower": {"commit": commit, "tree": tree, "clean": True, "files": 52},
        "installed_in_opt_vev": installed,
        "nothing_of_the_step_is_built": True,
        "files_under_exp1_that_the_step_opens_to_read": opened_of_3d_1,
        "by_section": {
            **{key: [f"three_d/exp1/{name}" for name in names] for key, names in OF_3D_1.items()},
            "2.2, the 43 files of the instrument": [
                f"three_d/exp1/src_octa/src/{name}" for name in of_the_instrument
            ],
        },
    }
    (HERE / "held.json").write_text(json.dumps(held, indent=1) + "\n")
    print(
        json.dumps(
            {
                "written_utc": held["written_utc"],
                "sha256_of_the_text": held["sha256_of_the_text"],
                "digests_in_the_text": held["digests_in_the_text"],
                "files_under_exp1": len(opened_of_3d_1),
                "installed": installed,
            }
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
